"""从实测 CAD 图纸（.dwg，经 LibreDWG 转 .dxf）提取黄场坑弯曲河道轴线、控制点与桥涵标注。

开源参考项目：
- LibreDWG/libredwg (https://github.com/LibreDWG/libredwg, GPL-3.0): 命令行 `dwg2dxf` / `dwgread` 解码 AC1018/AC1021 DWG。
- mozman/ezdxf (https://github.com/mozman/ezdxf, MIT): 纯 Python DXF 实体、图层、多段线与文字解析。

本脚本仅供远端 CI 或离线提取原始测量坐标使用，不参与常规交付物生成。
"""

from __future__ import annotations

import json
import math
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path
from typing import Any

import ezdxf
from ezdxf.tools.text import plain_text

# CGCS2000 椭球与 3 度带高斯-克吕格反算参数（中央子午线 114°E）
CGCS2000_A = 6378137.0
CGCS2000_F = 1.0 / 298.257222101
CENTRAL_MERIDIAN_DEG = 114.0
FALSE_EASTING_M = 500000.0

# 测量报告 T9~T13 基准控制点（Northing X, Easting Y, 高程 H）
KNOWN_CONTROL_POINTS: dict[str, tuple[float, float, float]] = {
    "T9": (2613102.184, 453761.043, 43.155),
    "T10": (2613623.193, 453770.438, 43.563),
    "T11": (2614000.432, 453778.742, 46.523),
    "T12": (2614421.304, 453826.184, 48.244),
    "T13": (2614785.678, 453599.535, 48.589),
}

KEYWORD_REGEX = re.compile(
    r"HCK|K\d\+|(?<!\d)\d\+\d{2,3}|T9|T10|T11|T12|T13|ZK\d|"
    r"桥|涵|排水|排口|出水|沟|箱涵|管涵|圆管|白岗|白坑|黄场坑|村庄|起点|终点|桩号|护岸|挡墙|格宾|仿木|河道|中线|轴线|清淤|清疏|水闸|陂|堰",
    re.IGNORECASE,
)


def cgcs2000_gk3_to_wgs84(
    northing_x: float,
    easting_y: float,
    central_meridian_deg: float = CENTRAL_MERIDIAN_DEG,
) -> tuple[float, float]:
    """CGCS2000 3度带高斯-克吕格平面坐标（北坐标X, 东坐标Y）反算大地经纬度 (lat, lon)。"""
    e2 = 2.0 * CGCS2000_F - CGCS2000_F * CGCS2000_F
    ep2 = e2 / (1.0 - e2)
    y0 = easting_y - FALSE_EASTING_M

    sqrt_1_e2 = math.sqrt(1.0 - e2)
    e1 = (1.0 - sqrt_1_e2) / (1.0 + sqrt_1_e2)
    m_scale = CGCS2000_A * (1.0 - e2 / 4.0 - 3.0 * e2**2 / 64.0 - 5.0 * e2**3 / 256.0)
    mu = northing_x / m_scale

    bf = (
        mu
        + (3.0 * e1 / 2.0 - 27.0 * e1**3 / 32.0) * math.sin(2.0 * mu)
        + (21.0 * e1**2 / 16.0 - 55.0 * e1**4 / 32.0) * math.sin(4.0 * mu)
        + (151.0 * e1**3 / 96.0) * math.sin(6.0 * mu)
        + (1097.0 * e1**4 / 512.0) * math.sin(8.0 * mu)
    )

    sin_b = math.sin(bf)
    cos_b = math.cos(bf)
    tan_b = math.tan(bf)
    t2 = tan_b * tan_b
    nf = CGCS2000_A / math.sqrt(1.0 - e2 * sin_b * sin_b)
    rf = CGCS2000_A * (1.0 - e2) / ((1.0 - e2 * sin_b * sin_b) ** 1.5)
    eta2 = ep2 * cos_b * cos_b
    d = y0 / nf

    lat_rad = bf - (nf * tan_b / rf) * (
        d**2 / 2.0
        - (5.0 + 3.0 * t2 + eta2 - 9.0 * eta2 * t2) * d**4 / 24.0
        + (61.0 + 90.0 * t2 + 45.0 * t2**2) * d**6 / 720.0
    )
    lon_rad = math.radians(central_meridian_deg) + (
        d
        - (1.0 + 2.0 * t2 + eta2) * d**3 / 6.0
        + (5.0 + 28.0 * t2 + 24.0 * t2**2 + 6.0 * eta2 + 8.0 * eta2 * t2) * d**5 / 120.0
    ) / cos_b
    return round(math.degrees(lat_rad), 7), round(math.degrees(lon_rad), 7)


def decode_cad_text(raw: str) -> str:
    """清理 DXF MTEXT/TEXT 转义码、恢复 surrogateescape 字节并统一为干净 UTF-8。"""
    if not raw:
        return ""
    # 若字符串包含 surrogateescape 字节（如 UTF-8/GB18030 混编），先还原原始字节再按 UTF-8 / GB18030 解码
    if any(0xDC80 <= ord(ch) <= 0xDCFF for ch in raw):
        raw_bytes = raw.encode("utf-8", errors="surrogateescape")
        try:
            raw = raw_bytes.decode("utf-8")
        except UnicodeDecodeError:
            raw = raw_bytes.decode("gb18030", errors="replace")
    s = plain_text(raw)
    # 处理 \U+XXXX
    s = re.sub(r"\\U\+([0-9A-Fa-f]{4})", lambda m: chr(int(m.group(1), 16)), s)
    # 处理 \M+1XXXX (AutoCAD MIF GBK/CP936 双字节)
    def _mif_sub(m: re.Match[str]) -> str:
        hex_str = m.group(1)
        try:
            return bytes.fromhex(hex_str).decode("gb18030", errors="replace")
        except Exception:
            return m.group(0)

    s = re.sub(r"\\M\+[1-5]([0-9A-Fa-f]{4})", _mif_sub, s)
    s = s.replace("%%c", "φ").replace("%%C", "φ").replace("%%d", "°").replace("%%p", "±")
    # 彻底剔除任何残留孤立代理项，保证 UTF-8 落盘绝不报错
    s = s.encode("utf-8", errors="replace").decode("utf-8", errors="replace")
    return re.sub(r"\s+", " ", s).strip()


def normalize_surveying_xy(cx: float, cy: float) -> tuple[float, float, bool]:
    """将 AutoCAD 坐标 (cx, cy) 自动识别为测量坐标 (Northing X, Easting Y)。

    南方 CASS 通常 CAD_X = 东坐标 Y (~453xxx), CAD_Y = 北坐标 X (~2613xxx)。
    """
    if 2_500_000 <= cy <= 2_700_000 and 400_000 <= cx <= 520_000:
        return cy, cx, True
    if 2_500_000 <= cx <= 2_700_000 and 400_000 <= cy <= 520_000:
        return cx, cy, True
    return cy, cx, False


def polyline_length(pts: list[tuple[float, float]]) -> float:
    return sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:]))


def convert_dwg_to_dxf(dwg_path: Path, work_dir: Path) -> Path | None:
    out_dxf = work_dir / f"{dwg_path.stem}.dxf"
    cmd = ["dwg2dxf", "-y", "-o", str(out_dxf), str(dwg_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    print(f"[dwg2dxf] {dwg_path.name}: rc={proc.returncode}, size={out_dxf.stat().st_size if out_dxf.exists() else 0}")
    if proc.stderr:
        print("  stderr tail:", proc.stderr.splitlines()[-5:])
    if out_dxf.exists() and out_dxf.stat().st_size > 1000:
        return out_dxf
    return None


def convert_dwg_to_json(dwg_path: Path, work_dir: Path) -> Path | None:
    out_json = work_dir / f"{dwg_path.stem}.libredwg.json"
    cmd = ["dwgread", "-O", "JSON", "-o", str(out_json), str(dwg_path)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    print(f"[dwgread JSON] {dwg_path.name}: rc={proc.returncode}, size={out_json.stat().st_size if out_json.exists() else 0}")
    if out_json.exists() and out_json.stat().st_size > 1000:
        return out_json
    return None


def _extract_poly_pts(ent: Any) -> list[tuple[float, float]]:
    dxftype = ent.dxftype()
    if dxftype == "LWPOLYLINE":
        return [(float(p[0]), float(p[1])) for p in ent.get_points("xy")]
    if dxftype == "POLYLINE":
        return [(float(v.dxf.location.x), float(v.dxf.location.y)) for v in ent.vertices]
    if dxftype == "SPLINE":
        try:
            pts = list(ent.flattening(1.0))
            return [(float(p.x), float(p.y)) for p in pts]
        except Exception:
            return [(float(p[0]), float(p[1])) for p in ent.control_points]
    return []


def analyze_dxf(dxf_path: Path, is_plan: bool) -> dict[str, Any]:
    try:
        doc = ezdxf.readfile(str(dxf_path), encoding="utf-8", errors="surrogateescape")
    except Exception:
        doc = ezdxf.readfile(str(dxf_path), encoding="gb18030", errors="surrogateescape")
    msp = doc.modelspace()

    entity_counts: Counter[str] = Counter()
    layer_entity_counts: dict[str, Counter[str]] = {}
    keyword_texts: list[dict[str, Any]] = []
    all_chinese_texts: list[dict[str, Any]] = []
    polylines: list[dict[str, Any]] = []

    def record_text(raw_text: str, layer: str, cx: float, cy: float, kind: str) -> None:
        txt = decode_cad_text(raw_text)
        if not txt:
            return
        nx, ey, in_cgcs = normalize_surveying_xy(cx, cy)
        item: dict[str, Any] = {
            "text": txt,
            "layer": layer,
            "kind": kind,
            "cad_x": round(cx, 3),
            "cad_y": round(cy, 3),
        }
        if in_cgcs:
            lat, lon = cgcs2000_gk3_to_wgs84(nx, ey)
            item.update(
                {
                    "cgcs_x": round(nx, 3),
                    "cgcs_y": round(ey, 3),
                    "lat": lat,
                    "lon": lon,
                }
            )
        if KEYWORD_REGEX.search(txt):
            keyword_texts.append(item)
        if re.search(r"[\u4e00-\u9fff]", txt):
            all_chinese_texts.append(item)

    for ent in msp:
        etype = ent.dxftype()
        layer = decode_cad_text(getattr(ent.dxf, "layer", "0"))
        entity_counts[etype] += 1
        layer_entity_counts.setdefault(layer, Counter())[etype] += 1

        if etype == "TEXT":
            ins = ent.dxf.insert
            record_text(ent.dxf.text, layer, float(ins.x), float(ins.y), "TEXT")
        elif etype == "MTEXT":
            ins = ent.dxf.insert
            record_text(ent.text, layer, float(ins.x), float(ins.y), "MTEXT")
        elif etype == "INSERT":
            ins = ent.dxf.insert
            bname = decode_cad_text(ent.dxf.name)
            if KEYWORD_REGEX.search(bname):
                record_text(f"[BLOCK:{bname}]", layer, float(ins.x), float(ins.y), "INSERT")
            for attrib in getattr(ent, "attribs", []):
                ains = attrib.dxf.insert
                record_text(attrib.dxf.text, layer, float(ains.x), float(ains.y), "ATTRIB")
        elif etype in ("LWPOLYLINE", "POLYLINE", "SPLINE") and is_plan:
            pts = _extract_poly_pts(ent)
            if len(pts) < 2:
                continue
            length = polyline_length(pts)
            if length >= 150.0:
                nx0, ey0, ok0 = normalize_surveying_xy(pts[0][0], pts[0][1])
                nx1, ey1, ok1 = normalize_surveying_xy(pts[-1][0], pts[-1][1])
                entry: dict[str, Any] = {
                    "layer": layer,
                    "type": etype,
                    "vertex_count": len(pts),
                    "length_m": round(length, 2),
                    "in_cgcs": ok0 and ok1,
                    "start_cgcs": [round(nx0, 3), round(ey0, 3)],
                    "end_cgcs": [round(nx1, 3), round(ey1, 3)],
                }
                if ok0 and ok1:
                    lat0, lon0 = cgcs2000_gk3_to_wgs84(nx0, ey0)
                    lat1, lon1 = cgcs2000_gk3_to_wgs84(nx1, ey1)
                    entry["start_wgs84"] = [lat0, lon0]
                    entry["end_wgs84"] = [lat1, lon1]
                    entry["dist_start_to_T9_m"] = round(
                        math.hypot(nx0 - KNOWN_CONTROL_POINTS["T9"][0], ey0 - KNOWN_CONTROL_POINTS["T9"][1]), 2
                    )
                    entry["dist_end_to_T13_m"] = round(
                        math.hypot(nx1 - KNOWN_CONTROL_POINTS["T13"][0], ey1 - KNOWN_CONTROL_POINTS["T13"][1]), 2
                    )
                    entry["dist_start_to_T13_m"] = round(
                        math.hypot(nx0 - KNOWN_CONTROL_POINTS["T13"][0], ey0 - KNOWN_CONTROL_POINTS["T13"][1]), 2
                    )
                    entry["dist_end_to_T9_m"] = round(
                        math.hypot(nx1 - KNOWN_CONTROL_POINTS["T9"][0], ey1 - KNOWN_CONTROL_POINTS["T9"][1]), 2
                    )
                    # 保存完整坐标列（若长度在 500m 以上供直接取用）
                    if length >= 500.0:
                        wgs_pts = []
                        cgcs_pts = []
                        for px, py in pts:
                            pnx, pey, _ = normalize_surveying_xy(px, py)
                            plat, plon = cgcs2000_gk3_to_wgs84(pnx, pey)
                            cgcs_pts.append([round(pnx, 3), round(pey, 3)])
                            wgs_pts.append([plat, plon])
                        entry["cgcs_vertices"] = cgcs_pts
                        entry["wgs84_vertices"] = wgs_pts
                polylines.append(entry)

    # 也检查各块定义内部的文字（有些图纸把桥涵名或桩号放在块里）
    block_texts: list[dict[str, Any]] = []
    for blk in doc.blocks:
        if blk.name.startswith("*"):
            continue
        for ent in blk:
            if ent.dxftype() in ("TEXT", "MTEXT"):
                raw = ent.dxf.text if ent.dxftype() == "TEXT" else ent.text
                txt = decode_cad_text(raw)
                if txt and KEYWORD_REGEX.search(txt):
                    block_texts.append({"block": decode_cad_text(blk.name), "text": txt})

    polylines.sort(key=lambda p: p["length_m"], reverse=True)

    # 汇总中文字样去重频次
    cn_counter = Counter(t["text"] for t in all_chinese_texts)

    return {
        "file": dxf_path.name,
        "entity_counts": dict(entity_counts),
        "layers": {k: dict(v) for k, v in sorted(layer_entity_counts.items())},
        "top_polylines_count": len(polylines),
        "polylines": polylines[:60],
        "keyword_texts_count": len(keyword_texts),
        "keyword_texts": keyword_texts,
        "chinese_text_top120": cn_counter.most_common(120),
        "block_keyword_texts": block_texts[:200],
    }


def fallback_scan_libredwg_json(json_path: Path) -> dict[str, Any]:
    """若 DXF 转换遗漏（如 AC1021），直接扫描 LibreDWG JSON 里的文字与多段线。"""
    data = json.loads(json_path.read_text(encoding="utf-8", errors="replace"))
    objs = data.get("OBJECTS", [])
    type_counts: Counter[str] = Counter()
    texts: list[dict[str, Any]] = []
    long_polys: list[dict[str, Any]] = []
    for obj in objs:
        ot = obj.get("object", "")
        type_counts[ot] += 1
        if ot in ("TEXT", "MTEXT", "ATTRIB"):
            raw = obj.get("text_value") or obj.get("text") or ""
            txt = decode_cad_text(str(raw))
            pt = obj.get("insertion_pt") or obj.get("ins_pt") or [0.0, 0.0]
            if txt and (KEYWORD_REGEX.search(txt) or re.search(r"[\u4e00-\u9fff]", txt)):
                cx, cy = float(pt[0]), float(pt[1])
                nx, ey, in_cgcs = normalize_surveying_xy(cx, cy)
                item: dict[str, Any] = {"type": ot, "text": txt, "cad_x": round(cx, 3), "cad_y": round(cy, 3)}
                if in_cgcs:
                    lat, lon = cgcs2000_gk3_to_wgs84(nx, ey)
                    item.update({"cgcs_x": round(nx, 3), "cgcs_y": round(ey, 3), "lat": lat, "lon": lon})
                texts.append(item)
        elif ot == "LWPOLYLINE":
            pts_raw = obj.get("points") or []
            if len(pts_raw) >= 2:
                pts = [(float(p[0]), float(p[1])) for p in pts_raw]
                length = polyline_length(pts)
                if length >= 500.0:
                    nx0, ey0, ok0 = normalize_surveying_xy(pts[0][0], pts[0][1])
                    nx1, ey1, ok1 = normalize_surveying_xy(pts[-1][0], pts[-1][1])
                    item = {
                        "type": ot,
                        "vertex_count": len(pts),
                        "length_m": round(length, 2),
                        "in_cgcs": ok0 and ok1,
                        "start_cgcs": [round(nx0, 3), round(ey0, 3)],
                        "end_cgcs": [round(nx1, 3), round(ey1, 3)],
                    }
                    if ok0 and ok1:
                        item["wgs84_vertices"] = [
                            list(cgcs2000_gk3_to_wgs84(*normalize_surveying_xy(px, py)[:2]))
                            for px, py in pts
                        ]
                        item["cgcs_vertices"] = [
                            [round(normalize_surveying_xy(px, py)[0], 3), round(normalize_surveying_xy(px, py)[1], 3)]
                            for px, py in pts
                        ]
                    long_polys.append(item)
    long_polys.sort(key=lambda p: p["length_m"], reverse=True)
    return {
        "file": json_path.name,
        "object_counts": dict(type_counts.most_common(40)),
        "texts_count": len(texts),
        "texts": texts[:800],
        "long_polylines": long_polys[:30],
    }


def main() -> None:
    repo_root = Path(__file__).resolve().parents[2]
    base = repo_root / "毕业设计" / "毕业设计指导书-24水工4班-2026.11.21" / "3-地勘报告-测量报告"
    dwgs = [
        ("topo_plan", base / "广州市从化区城郊街黄场坑治理工程测量报告" / "广州市从化区城郊街黄场坑治理工程现状地形图.dwg", True),
        ("geo_plan", base / "06从化区黄场坑治理工程-地勘报告" / "04工程地质图-黄场坑现状地形图钻孔图.dwg", True),
        ("sections", base / "广州市从化区城郊街黄场坑治理工程测量报告" / "广州市从化区城郊街黄场坑治理工程断面图.dwg", False),
    ]

    out_dir = Path(__file__).resolve().parent / "cad_extract_out"
    out_dir.mkdir(parents=True, exist_ok=True)

    # 先验证 CGCS2000 反算公式与 T9~T13 的一致性
    cp_check = {}
    for code, (nx, ey, h) in KNOWN_CONTROL_POINTS.items():
        lat, lon = cgcs2000_gk3_to_wgs84(nx, ey)
        cp_check[code] = {"cgcs_x": nx, "cgcs_y": ey, "h": h, "lat": lat, "lon": lon}

    summary_lines = [
        "# CAD 实测图纸远端提取报告",
        "",
        "## 1. CGCS2000 3度带（114°E）→ WGS84 反算校验（T9～T13）",
        "",
    ]
    for code, info in cp_check.items():
        summary_lines.append(
            f"- {code}: X={info['cgcs_x']:.3f}, Y={info['cgcs_y']:.3f}, H={info['h']:.3f} → lat={info['lat']:.6f}, lon={info['lon']:.6f}"
        )

    for tag, dwg_path, is_plan in dwgs:
        summary_lines.extend(["", f"## 2. 图纸：{tag} (`{dwg_path.name}`)", ""])
        if not dwg_path.is_file():
            summary_lines.append(f"- 文件不存在：{dwg_path}")
            continue

        dxf_path = convert_dwg_to_dxf(dwg_path, out_dir)
        result: dict[str, Any] = {}
        if dxf_path is not None:
            try:
                result = analyze_dxf(dxf_path, is_plan=is_plan)
            except Exception as exc:
                summary_lines.append(f"- ezdxf 解析失败：{exc!r}")

        # 同时在 DXF 失败或对 geo_plan/topo_plan 做 dwgread JSON 兜底扫描
        if not result or result.get("keyword_texts_count", 0) == 0 or tag == "geo_plan":
            jpath = convert_dwg_to_json(dwg_path, out_dir)
            if jpath is not None:
                try:
                    fb = fallback_scan_libredwg_json(jpath)
                    (out_dir / f"{tag}_libredwg_scan.json").write_text(
                        json.dumps(fb, ensure_ascii=False, indent=2), encoding="utf-8", errors="replace"
                    )
                    summary_lines.append(
                        f"- LibreDWG JSON 扫描：texts={fb['texts_count']}, long_polys={len(fb['long_polylines'])}"
                    )
                except Exception as exc:
                    summary_lines.append(f"- LibreDWG JSON 扫描异常：{exc!r}")
                finally:
                    # 删掉超大原始 JSON 防 artifact 膨胀
                    jpath.unlink(missing_ok=True)

        if dxf_path is not None:
            dxf_path.unlink(missing_ok=True)

        if result:
            # 拆出不含大坐标数组的轻量摘要，大坐标另存
            polys_full = result.pop("polylines", [])
            polys_meta = [
                {k: v for k, v in p.items() if k not in ("cgcs_vertices", "wgs84_vertices")}
                for p in polys_full
            ]
            result["polylines_meta"] = polys_meta
            (out_dir / f"{tag}_summary.json").write_text(
                json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8", errors="replace"
            )
            polys_with_verts = [p for p in polys_full if "wgs84_vertices" in p]
            if polys_with_verts:
                (out_dir / f"{tag}_polylines_vertices.json").write_text(
                    json.dumps(polys_with_verts[:15], ensure_ascii=False, indent=2), encoding="utf-8", errors="replace"
                )

            summary_lines.append(f"- 实体统计：`{result['entity_counts']}`")
            summary_lines.append(f"- 关键词标注数：`{result['keyword_texts_count']}`，长多段线数（≥150m）：`{result['top_polylines_count']}`")
            if polys_meta:
                summary_lines.append("- Top 15 长多段线：")
                for p in polys_meta[:15]:
                    summary_lines.append(
                        f"  - layer=`{p['layer']}` type={p['type']} len={p['length_m']}m pts={p['vertex_count']} "
                        f"cgcs={p['start_cgcs']}→{p['end_cgcs']} "
                        f"d(s,T9)={p.get('dist_start_to_T9_m')} d(e,T13)={p.get('dist_end_to_T13_m')} "
                        f"d(s,T13)={p.get('dist_start_to_T13_m')} d(e,T9)={p.get('dist_end_to_T9_m')}"
                    )
            culvert_hits = [
                t for t in result["keyword_texts"]
                if re.search(r"涵|排水|排口|出水|沟|箱涵|管涵|圆管", t["text"])
            ]
            bridge_hits = [
                t for t in result["keyword_texts"]
                if re.search(r"桥", t["text"])
            ]
            station_hits = [
                t for t in result["keyword_texts"]
                if re.search(r"HCK|K\d\+|(?<!\d)\d\+\d{2,3}", t["text"], re.IGNORECASE)
            ]
            summary_lines.append(f"- 涵洞/排水类命中（{len(culvert_hits)}条）：")
            for h in culvert_hits[:40]:
                summary_lines.append(f"  - `{h['text']}` layer=`{h['layer']}` cgcs=({h.get('cgcs_x')},{h.get('cgcs_y')}) wgs=({h.get('lat')},{h.get('lon')})")
            summary_lines.append(f"- 桥梁类命中（{len(bridge_hits)}条）：")
            for h in bridge_hits[:30]:
                summary_lines.append(f"  - `{h['text']}` layer=`{h['layer']}` cgcs=({h.get('cgcs_x')},{h.get('cgcs_y')}) wgs=({h.get('lat')},{h.get('lon')})")
            summary_lines.append(f"- 桩号类命中（{len(station_hits)}条，展示前40条）：")
            for h in station_hits[:40]:
                summary_lines.append(f"  - `{h['text']}` layer=`{h['layer']}` cgcs=({h.get('cgcs_x')},{h.get('cgcs_y')}) wgs=({h.get('lat')},{h.get('lon')})")

    (out_dir / "summary.md").write_text("\n".join(summary_lines) + "\n", encoding="utf-8", errors="replace")
    print(f"[OK] Wrote extraction summary to {out_dir / 'summary.md'}")


if __name__ == "__main__":
    main()
