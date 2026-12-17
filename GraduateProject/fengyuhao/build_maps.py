"""从化区城郊街黄场坑治理工程高清地理位置图与配套工程图表生成模块（300 DPI）。

借鉴的开源项目与设计思路：
- matplotlib/matplotlib (https://github.com/matplotlib/matplotlib):
  离线 Agg 后端 300 DPI 矢量出图、GridSpec 复合工程图幅布局、局部等距投影、
  imshow 外部底图叠加与 patheffects 高对比度文字描边。
- geopandas/contextily (https://github.com/geopandas/contextily, BSD-3-Clause):
  Web Mercator（EPSG:3857）卫星瓦片拼接架构与 Esri World Imagery 原生 WGS84 无偏移底图接入思路。
- mapbox/mercantile (https://github.com/mapbox/mercantile, BSD-3-Clause):
  Slippy Map 经纬度↔瓦片 (z, x, y) 精确换算与边界反算公式（标准库 urllib + Pillow 零新增依赖实现）。
- ppinard/matplotlib-scalebar (https://github.com/ppinard/matplotlib-scalebar):
  工程比例尺 1/2/5×10^n 自动取整策略与黑白交替分段刻度条绘制范式（纯 matplotlib 实现，零新增依赖）。
- notofonts/noto-cjk (https://github.com/notofonts/noto-cjk):
  Ubuntu 无头环境 Noto Sans/Serif CJK SC 字体探测、TTC 路径扫描注册与负号兼容策略。
"""

from __future__ import annotations

import argparse
from concurrent.futures import ThreadPoolExecutor
import glob
import io
import math
from pathlib import Path
import sys
import time
from typing import Any
import urllib.error
import urllib.request

import matplotlib

matplotlib.use("Agg")  # 必须在导入 pyplot 之前锁定无头后端

import matplotlib.pyplot as plt
from matplotlib import font_manager, gridspec, lines, patches, patheffects, ticker
from PIL import Image

try:
    from project_data import (
        BUDGET_TABLE,
        DREDGING_SCHEME_META,
        DREDGING_TABLE_1,
        GEOLOGY_DATA,
        HYDROLOGY_DATA,
        OUTPUT_DIR,
        OUTPUT_FILES,
        PROJECT_META,
        REVETMENT_TABLE_2,
        STUDENT_INFO,
        SURVEY_CONTROL_POINTS,
        validate_project_data,
    )
except ImportError:
    from .project_data import (
        BUDGET_TABLE,
        DREDGING_SCHEME_META,
        DREDGING_TABLE_1,
        GEOLOGY_DATA,
        HYDROLOGY_DATA,
        OUTPUT_DIR,
        OUTPUT_FILES,
        PROJECT_META,
        REVETMENT_TABLE_2,
        STUDENT_INFO,
        SURVEY_CONTROL_POINTS,
        validate_project_data,
    )

METERS_PER_DEG_LAT = 111320.0
EXPORT_DPI = 300

# CGCS2000 3度带高斯-克吕格反算常量（中央子午线 114°E），用于将地勘钻孔 ZK1~ZK6 平面坐标转 WGS84
CGCS2000_A = 6378137.0
CGCS2000_F = 1.0 / 298.257222101
CENTRAL_MERIDIAN_DEG = 114.0
FALSE_EASTING_M = 500000.0

# Esri World Imagery 原生 WGS84（Web Mercator EPSG:3857）高清卫星瓦片服务
ESRI_WORLD_IMAGERY_TILE_URL = (
    "https://server.arcgisonline.com/ArcGIS/rest/services/"
    "World_Imagery/MapServer/tile/{z}/{y}/{x}"
)
ESRI_DEFAULT_ZOOM = 17  # ~1.1 m/px，兼顾清晰度、瓦片数与 CI 稳定性
ESRI_TILE_SIZE_PX = 256
ESRI_REQUEST_TIMEOUT_S = 10.0
ESRI_REQUEST_RETRIES = 3
ESRI_MAX_WORKERS = 8
ESRI_USER_AGENT = "HuangchangkengHydroMap/1.0 (+https://github.com/geopandas/contextily)"

# 同进程内缓存已拼接卫星瓦片（避免生成与测试阶段重复拉取相同范围）
_TILE_MOSAIC_CACHE: dict[
    tuple[int, int, int, int, int],
    tuple[Image.Image, tuple[float, float, float, float]],
] = {}

CJK_FONT_CANDIDATES: tuple[str, ...] = (
    "Noto Sans CJK SC",
    "Noto Serif CJK SC",
    "Source Han Sans SC",
    "SimHei",
    "SimSun",
    "PingFang SC",
    "Hiragino Sans GB",
    "Microsoft YaHei",
    "WenQuanYi Zen Hei",
    "Noto Sans CJK JP",
    "Noto Serif CJK JP",
)

CJK_FONT_FILE_PATTERNS: tuple[str, ...] = (
    "/usr/share/fonts/**/NotoSansCJK*.ttc",
    "/usr/share/fonts/**/NotoSerifCJK*.ttc",
    "/usr/share/fonts/**/Noto*CJK*.otf",
    "/usr/share/fonts/**/wqy*.ttc",
    "/System/Library/Fonts/PingFang.ttc",
    "/System/Library/Fonts/STHeiti*.ttc",
)

# 统一水利工程视觉色板
PALETTE: dict[str, str] = {
    "navy": "#1B365D",
    "blue": "#2B6CB0",
    "sky": "#63B3ED",
    "cyan_sat": "#00C8FF",
    "cyan_offline": "#0284C7",
    "corridor": "#BEE3F8",
    "bg_tint": "#F4F7F5",
    "teal": "#0F766E",
    "green": "#16A34A",
    "emerald_sat": "#22C55E",
    "amber": "#D97706",
    "orange": "#EA580C",
    "red": "#DC2626",
    "purple": "#9333EA",
    "gold": "#FDE047",
    "brown": "#6B4423",
    "bed_fill": "#EDE3D5",
    "ink": "#1A202C",
    "muted": "#4A5568",
    "grid": "#CBD5E0",
    "panel_bg": "#F8FAFC",
    "village_fill": "#FEEBC8",
    "village_edge": "#D97706",
}

# 广州与从化区简化示意轮廓（lon, lat），仅用于离线二级区位缩略图地理方位示意
_GUANGZHOU_OUTLINE: tuple[tuple[float, float], ...] = (
    (113.02, 23.02),
    (113.18, 22.92),
    (113.48, 22.94),
    (113.78, 23.16),
    (113.98, 23.46),
    (114.03, 23.76),
    (113.84, 23.92),
    (113.52, 23.91),
    (113.28, 23.72),
    (113.08, 23.48),
    (112.98, 23.22),
)

_CONGHUA_OUTLINE: tuple[tuple[float, float], ...] = (
    (113.30, 23.48),
    (113.54, 23.38),
    (113.84, 23.45),
    (114.01, 23.66),
    (113.92, 23.88),
    (113.62, 23.90),
    (113.38, 23.76),
)


def build_maps(
    output_dir: Path | None = None,
    basemap: Path | None = None,
) -> dict[str, Path]:
    """统一入口：校验单一数据源并生成 3 张 300 DPI 高清工程图。"""
    validated = validate_project_data()
    _configure_matplotlib_cjk()

    target_dir = Path(output_dir) if output_dir is not None else OUTPUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    basemap_path = Path(basemap) if basemap is not None else None

    outputs = {
        "location_map_png": target_dir / OUTPUT_FILES["location_map_png"].filename,
        "waterline_chart_png": target_dir / OUTPUT_FILES["waterline_chart_png"].filename,
        "budget_chart_png": target_dir / OUTPUT_FILES["budget_chart_png"].filename,
    }

    _draw_location_map(outputs["location_map_png"], basemap_path)
    _draw_waterline_chart(outputs["waterline_chart_png"])
    _draw_budget_and_revetment_chart(outputs["budget_chart_png"], validated)
    return outputs


def main(argv: list[str] | None = None) -> None:
    """命令行入口：支持指定输出目录与可选外部奥维卫星底图路径。"""
    parser = argparse.ArgumentParser(
        description="生成黄场坑治理工程地理位置图及配套工程图表（300 DPI PNG）"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="输出目录（默认写入 project_data.OUTPUT_DIR）",
    )
    parser.add_argument(
        "--basemap",
        type=Path,
        default=None,
        help="可选外部奥维卫星底图图片路径（提供时优先覆写自动拉取的 Esri World Imagery 卫星底图）",
    )
    args = parser.parse_args(argv)
    generated = build_maps(output_dir=args.output_dir, basemap=args.basemap)
    for key, path in generated.items():
        print(f"[build_maps] {key}: {path}")


def _configure_matplotlib_cjk() -> str:
    """按优先级探测并绑定 CJK 字体，避免无头 Linux 渲染中文方块与负号异常。"""
    available = {f.name for f in font_manager.fontManager.ttflist}
    chosen = next((name for name in CJK_FONT_CANDIDATES if name in available), None)

    if chosen is None:
        for pattern in CJK_FONT_FILE_PATTERNS:
            hits = sorted(glob.glob(pattern, recursive=True))
            if hits:
                font_manager.fontManager.addfont(hits[0])
                chosen = font_manager.FontProperties(fname=hits[0]).get_name()
                break

    if chosen is None:
        raise RuntimeError("未检测到可用中文字体，请安装 fonts-noto-cjk 或 SimHei/PingFang SC")

    plt.rcParams["font.family"] = "sans-serif"
    plt.rcParams["font.sans-serif"] = [chosen, "DejaVu Sans"]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["savefig.dpi"] = EXPORT_DPI
    return chosen


def _cgcs2000_gk3_to_wgs84(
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
    return math.degrees(lat_rad), math.degrees(lon_rad)


def _latlon_to_local_m(
    lat: float, lon: float, ref_lat: float, ref_lon: float
) -> tuple[float, float]:
    """局部等距投影：按 cos(ref_lat) 校正经度方向米制比例。"""
    x_m = (lon - ref_lon) * METERS_PER_DEG_LAT * math.cos(math.radians(ref_lat))
    y_m = (lat - ref_lat) * METERS_PER_DEG_LAT
    return x_m, y_m


def _local_m_to_latlon(
    x_m: float, y_m: float, ref_lat: float, ref_lon: float
) -> tuple[float, float]:
    lat = ref_lat + y_m / METERS_PER_DEG_LAT
    lon = ref_lon + x_m / (METERS_PER_DEG_LAT * math.cos(math.radians(ref_lat)))
    return lat, lon


def _wgs84_to_tile_xy(lat_deg: float, lon_deg: float, zoom: int) -> tuple[int, int]:
    """借鉴 mapbox/mercantile：WGS84 经纬度转 Web Mercator（EPSG:3857）瓦片编号 (x, y)。"""
    n = 1 << zoom
    lat_clamped = max(-85.05112878, min(85.05112878, lat_deg))
    lat_rad = math.radians(lat_clamped)
    tx = int(math.floor((lon_deg + 180.0) / 360.0 * n))
    ty = int(math.floor((1.0 - math.asinh(math.tan(lat_rad)) / math.pi) / 2.0 * n))
    return max(0, min(n - 1, tx)), max(0, min(n - 1, ty))


def _tile_nw_to_wgs84(tx: int, ty: int, zoom: int) -> tuple[float, float]:
    """借鉴 mapbox/mercantile：返回瓦片 (tx, ty, zoom) 西北角的 WGS84 (lat, lon)。"""
    n = 1 << zoom
    lon_deg = tx / n * 360.0 - 180.0
    lat_rad = math.atan(math.sinh(math.pi * (1.0 - 2.0 * ty / n)))
    return math.degrees(lat_rad), lon_deg


def _download_single_tile(zoom: int, tx: int, ty: int) -> Image.Image:
    """下载单张 Esri World Imagery 瓦片（注意 ArcGIS REST URL 顺序为 {z}/{y}/{x}）。"""
    url = ESRI_WORLD_IMAGERY_TILE_URL.format(z=zoom, y=ty, x=tx)
    last_exc: Exception | None = None
    for attempt in range(1, ESRI_REQUEST_RETRIES + 1):
        req = urllib.request.Request(url, headers={"User-Agent": ESRI_USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=ESRI_REQUEST_TIMEOUT_S) as resp:
                raw = resp.read()
            with Image.open(io.BytesIO(raw)) as tile_img:
                return tile_img.convert("RGBA")
        except (urllib.error.URLError, TimeoutError, OSError) as exc:
            last_exc = exc
            if attempt < ESRI_REQUEST_RETRIES:
                time.sleep(0.35 * attempt)
    raise RuntimeError(f"瓦片 ({zoom}/{ty}/{tx}) 下载失败：{last_exc}") from last_exc


def _fetch_esri_satellite_mosaic(
    south_lat: float,
    north_lat: float,
    west_lon: float,
    east_lon: float,
    zoom: int = ESRI_DEFAULT_ZOOM,
) -> tuple[Image.Image, tuple[float, float, float, float]]:
    """借鉴 geopandas/contextily：并发拉取并拼接覆盖研究区的 Esri World Imagery 卫星底图。

    返回 `(mosaic_rgba, (west_lon_exact, east_lon_exact, south_lat_exact, north_lat_exact))`。
    """
    x_min, y_min = _wgs84_to_tile_xy(north_lat, west_lon, zoom)
    x_max, y_max = _wgs84_to_tile_xy(south_lat, east_lon, zoom)
    cache_key = (zoom, x_min, x_max, y_min, y_max)
    if cache_key in _TILE_MOSAIC_CACHE:
        return _TILE_MOSAIC_CACHE[cache_key]

    coords = [
        (tx, ty)
        for ty in range(y_min, y_max + 1)
        for tx in range(x_min, x_max + 1)
    ]
    tiles: dict[tuple[int, int], Image.Image] = {}
    with ThreadPoolExecutor(max_workers=ESRI_MAX_WORKERS) as pool:
        future_map = {
            pool.submit(_download_single_tile, zoom, tx, ty): (tx, ty)
            for tx, ty in coords
        }
        for fut, coord in future_map.items():
            tiles[coord] = fut.result()

    mosaic_w = (x_max - x_min + 1) * ESRI_TILE_SIZE_PX
    mosaic_h = (y_max - y_min + 1) * ESRI_TILE_SIZE_PX
    mosaic = Image.new("RGBA", (mosaic_w, mosaic_h))
    for (tx, ty), tile_img in tiles.items():
        px = (tx - x_min) * ESRI_TILE_SIZE_PX
        py = (ty - y_min) * ESRI_TILE_SIZE_PX
        mosaic.paste(tile_img, (px, py))

    north_exact, west_exact = _tile_nw_to_wgs84(x_min, y_min, zoom)
    south_exact, east_exact = _tile_nw_to_wgs84(x_max + 1, y_max + 1, zoom)
    bounds_wgs84 = (west_exact, east_exact, south_exact, north_exact)
    _TILE_MOSAIC_CACHE[cache_key] = (mosaic, bounds_wgs84)
    return mosaic, bounds_wgs84


def _format_dms(deg: float, pos_hemi: str, neg_hemi: str) -> str:
    hemi = pos_hemi if deg >= 0 else neg_hemi
    abs_deg = abs(deg)
    d = int(abs_deg)
    rem_m = (abs_deg - d) * 60.0
    m = int(rem_m)
    s = (rem_m - m) * 60.0
    if s >= 59.95:
        s = 0.0
        m += 1
    if m >= 60:
        m = 0
        d += 1
    return f"{d}°{m:02d}'{s:04.1f}\"{hemi}"


def _format_chainage(value_m: float, _pos: Any = None) -> str:
    iv = int(round(value_m))
    return f"HCK{iv // 1000}+{iv % 1000:03d}"


def _text_halo(
    linewidth: float = 2.8, foreground: str = "white"
) -> list[patheffects.AbstractPathEffect]:
    return [patheffects.withStroke(linewidth=linewidth, foreground=foreground)]


def _pick_nice_scale_length_m(target_m: float) -> float:
    """借鉴 matplotlib-scalebar：按 1/2/5×10^n 自动取整比例尺总长。"""
    exponent = math.floor(math.log10(max(target_m, 1.0)))
    base = 10.0**exponent
    candidates = [mult * base for mult in (1.0, 2.0, 5.0, 10.0)]
    return min(candidates, key=lambda c: abs(c - target_m))


def _draw_location_map(output_path: Path, basemap_path: Path | None) -> None:
    """图 1：高清工程地理位置图（Esri卫星底图 + 376顶点实测弯曲河道 + 局部放大A + 二级区位图 + 图例 + 图签）。"""
    control_points = SURVEY_CONTROL_POINTS["control_points"]
    river_features = SURVEY_CONTROL_POINTS["river_features"]
    centerline_wgs84 = SURVEY_CONTROL_POINTS["river_centerline_wgs84"]
    boreholes = GEOLOGY_DATA["boreholes_table_1_2"]
    feature_by_key = {pt.key: pt for pt in river_features}

    all_lats = (
        [p.lat_wgs84 for p in control_points]
        + [p.lat_wgs84 for p in river_features]
        + [lat for lat, _ in centerline_wgs84]
    )
    all_lons = (
        [p.lon_wgs84 for p in control_points]
        + [p.lon_wgs84 for p in river_features]
        + [lon for _, lon in centerline_wgs84]
    )
    ref_lat = (min(all_lats) + max(all_lats)) / 2.0
    ref_lon = (min(all_lons) + max(all_lons)) / 2.0

    cp_xy = {
        cp.code: _latlon_to_local_m(cp.lat_wgs84, cp.lon_wgs84, ref_lat, ref_lon)
        for cp in control_points
    }
    feat_xy = {
        ft.key: _latlon_to_local_m(ft.lat_wgs84, ft.lon_wgs84, ref_lat, ref_lon)
        for ft in river_features
    }
    centerline_xy = [
        _latlon_to_local_m(lat, lon, ref_lat, ref_lon) for lat, lon in centerline_wgs84
    ]
    borehole_xy = {
        bh.code: _latlon_to_local_m(
            *_cgcs2000_gk3_to_wgs84(bh.cgcs_x_m, bh.cgcs_y_m), ref_lat, ref_lon
        )
        for bh in boreholes
    }

    fig = plt.figure(figsize=(15.8, 10.9), facecolor="white")
    outer_gs = gridspec.GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.72, 1.0],
        left=0.062,
        right=0.976,
        top=0.874,
        bottom=0.064,
        wspace=0.052,
    )
    ax_map = fig.add_subplot(outer_gs[0, 0])
    right_gs = gridspec.GridSpecFromSubplotSpec(
        3,
        1,
        subplot_spec=outer_gs[0, 1],
        height_ratios=[1.12, 1.02, 1.08],
        hspace=0.13,
    )
    ax_inset = fig.add_subplot(right_gs[0, 0])
    ax_legend = fig.add_subplot(right_gs[1, 0])
    ax_title_block = fig.add_subplot(right_gs[2, 0])

    # 主图顶标题与外图框
    fig.text(
        0.52,
        0.963,
        f"{PROJECT_META['project_name']}地理位置图",
        ha="center",
        va="center",
        fontsize=17,
        fontweight="bold",
        color=PALETTE["navy"],
    )
    fig.text(
        0.52,
        0.931,
        (
            f"治理范围：HCK0+000～HCK2+313（实测CAD弯曲河道全长 {PROJECT_META['governed_length_km']:.3f} km）  |  "
            f"承泄河道：{PROJECT_META['receiving_river']}  |  "
            f"坐标系：CGCS2000 / {SURVEY_CONTROL_POINTS['elevation_datum']}"
        ),
        ha="center",
        va="center",
        fontsize=9.3,
        color=PALETTE["muted"],
    )
    fig.patches.append(
        patches.Rectangle(
            (0.012, 0.015),
            0.976,
            0.970,
            transform=fig.transFigure,
            fill=False,
            edgecolor=PALETTE["navy"],
            linewidth=1.8,
        )
    )

    x_lim = (-1160.0, 1140.0)
    y_lim = (-1210.0, 1190.0)
    ax_map.set_xlim(*x_lim)
    ax_map.set_ylim(*y_lim)
    ax_map.set_aspect("equal", adjustable="box")

    basemap_mode, basemap_img, basemap_extent = _overlay_basemap(
        ax_map, basemap_path, x_lim, y_lim, ref_lat, ref_lon
    )
    has_satellite = basemap_mode in ("esri_satellite", "local_custom")
    if not has_satellite:
        _draw_offline_terrain_backdrop(ax_map, centerline_xy, x_lim, y_lim)

    # 网格与真实 WGS84 经纬度图框刻度
    ax_map.set_xticks([-1000.0, -500.0, 0.0, 500.0, 1000.0])
    ax_map.set_yticks([-1000.0, -500.0, 0.0, 500.0, 1000.0])
    ax_map.xaxis.set_major_formatter(
        ticker.FuncFormatter(
            lambda x, _: _format_dms(_local_m_to_latlon(x, 0.0, ref_lat, ref_lon)[1], "E", "W")
        )
    )
    ax_map.yaxis.set_major_formatter(
        ticker.FuncFormatter(
            lambda y, _: _format_dms(_local_m_to_latlon(0.0, y, ref_lat, ref_lon)[0], "N", "S")
        )
    )
    ax_map.tick_params(labelsize=8.1, colors=PALETTE["ink"], length=4)
    ax_map.grid(
        True,
        linestyle="--",
        linewidth=0.6,
        color="white" if has_satellite else PALETTE["grid"],
        alpha=0.45 if has_satellite else 0.85,
        zorder=1,
    )
    for spine in ax_map.spines.values():
        spine.set_edgecolor(PALETTE["navy"])
        spine.set_linewidth(1.4)

    # 承泄河道（白岗水）示意带与流向
    _draw_baigang_river(ax_map, feat_xy["baigang_confluence"], has_satellite)

    # 实测 376 顶点 CAD 弯曲河道轴线 + 下游接顺段 + 河道流向箭头
    _draw_surveyed_river_channel(
        ax_map,
        centerline_xy,
        feat_xy["baigang_confluence"],
        feat_xy["start_hck0"],
        has_satellite,
    )

    # 0+700 右岸村庄防护重点区高亮多边形
    vx, vy = feat_xy["village_0700"]
    ax_map.add_patch(
        patches.FancyBboxPatch(
            (vx - 26.0, vy - 56.0),
            106.0,
            116.0,
            boxstyle="round,pad=10.0,rounding_size=18.0",
            facecolor=PALETTE["village_fill"],
            edgecolor=PALETTE["village_edge"],
            linewidth=1.8,
            linestyle="--",
            alpha=0.42 if has_satellite else 0.80,
            zorder=3.5,
        )
    )

    # 绘制各类工程要素点位（严格 zorder 分层，确保 T10/T11 绝不被桥3/桥5遮挡）
    _plot_map_markers(ax_map, river_features, feat_xy, control_points, cp_xy, boreholes, borehole_xy, has_satellite)

    # 左右双列无交叉引线标注（桥3 向东/右侧引出，T10 向西/左侧引出；起终点与 T9/T13 显式区分）
    _draw_map_callouts(ax_map, feature_by_key, feat_xy, control_points, cp_xy)

    # 局部放大详图 A（桥3—T10—0+700村庄—排水涵2，彻底展现 10.6 m 真实间距零遮挡）
    _draw_bridge3_t10_zoom_inset(
        ax_map,
        centerline_xy,
        feat_xy,
        cp_xy,
        basemap_img,
        basemap_extent,
        has_satellite,
    )

    # 指北针与黑白分段工程比例尺
    _draw_north_arrow(ax_map, center_x=-1040.0, base_y=900.0, height_m=175.0)
    scale_len_m = _pick_nice_scale_length_m((x_lim[1] - x_lim[0]) * 0.22)
    _draw_scalebar(ax_map, origin_x=-1100.0, origin_y=-1140.0, total_m=scale_len_m)

    # 右侧栏：二级区位图、规范图例、标准工程图签栏
    _draw_regional_inset(ax_inset)
    _draw_location_legend(ax_legend, control_points, river_features, boreholes, has_satellite)
    _draw_title_block(ax_title_block, scale_len_m, basemap_mode)

    fig.savefig(output_path, dpi=EXPORT_DPI, facecolor="white")
    plt.close(fig)


def _overlay_basemap(
    ax: plt.Axes,
    basemap_path: Path | None,
    x_lim: tuple[float, float],
    y_lim: tuple[float, float],
    ref_lat: float,
    ref_lon: float,
) -> tuple[str, Image.Image | None, tuple[float, float, float, float] | None]:
    """优先使用 `--basemap` 本地奥维高清截图；否则自动拉取 Esri World Imagery（z=17）；离线优雅降级。"""
    if basemap_path is not None and basemap_path.is_file():
        with Image.open(basemap_path) as img:
            rgba = img.convert("RGBA")
        extent = (x_lim[0], x_lim[1], y_lim[0], y_lim[1])
        ax.imshow(rgba, extent=extent, origin="upper", alpha=0.95, zorder=0)
        return "local_custom", rgba, extent

    south_lat, west_lon = _local_m_to_latlon(x_lim[0], y_lim[0], ref_lat, ref_lon)
    north_lat, east_lon = _local_m_to_latlon(x_lim[1], y_lim[1], ref_lat, ref_lon)
    try:
        mosaic, (w_lon, e_lon, s_lat, n_lat) = _fetch_esri_satellite_mosaic(
            south_lat=south_lat,
            north_lat=north_lat,
            west_lon=west_lon,
            east_lon=east_lon,
            zoom=ESRI_DEFAULT_ZOOM,
        )
        x_west, y_south = _latlon_to_local_m(s_lat, w_lon, ref_lat, ref_lon)
        x_east, y_north = _latlon_to_local_m(n_lat, e_lon, ref_lat, ref_lon)
        extent = (x_west, x_east, y_south, y_north)
        ax.imshow(mosaic, extent=extent, origin="upper", alpha=0.96, zorder=0)
        return "esri_satellite", mosaic, extent
    except Exception as exc:
        print(
            f"[build_maps] 警告：自动拉取 Esri World Imagery 卫星底图失败（{exc}），已优雅降级为离线地形示意底图。",
            file=sys.stderr,
        )
        return "offline_schematic", None, None


def _draw_offline_terrain_backdrop(
    ax: plt.Axes,
    centerline_xy: list[tuple[float, float]],
    x_lim: tuple[float, float],
    y_lim: tuple[float, float],
) -> None:
    """无网络环境下的干净地形示意底图（浅绿丘陵基底 + 淡蓝河谷廊道缓冲带）。"""
    ax.set_facecolor(PALETTE["bg_tint"])
    cx = [p[0] for p in centerline_xy]
    cy = [p[1] for p in centerline_xy]
    ax.plot(
        cx,
        cy,
        color="#DCEFE3",
        linewidth=58.0,
        solid_capstyle="round",
        solid_joinstyle="round",
        alpha=0.75,
        zorder=0.4,
    )
    ax.plot(
        cx,
        cy,
        color=PALETTE["corridor"],
        linewidth=18.0,
        solid_capstyle="round",
        solid_joinstyle="round",
        alpha=0.65,
        zorder=0.8,
    )
    # 浅色等高线示意带（仅作离线地形纹理，不干扰主要素）
    for offset_x in (-680.0, -420.0, 420.0, 700.0):
        ys = [y_lim[0] + 60.0 + k * 220.0 for k in range(11)]
        xs = [offset_x + 48.0 * math.sin((y - y_lim[0]) / 360.0) for y in ys]
        ax.plot(xs, ys, color="#D4E2D9", linewidth=0.9, linestyle="-", alpha=0.75, zorder=0.5)


def _draw_baigang_river(
    ax: plt.Axes, confluence_xy: tuple[float, float], has_satellite: bool
) -> None:
    conf_x, conf_y = confluence_xy
    bg_xs = [conf_x - 760.0, conf_x - 320.0, conf_x, conf_x + 360.0, conf_x + 760.0]
    bg_ys = [conf_y - 115.0, conf_y - 45.0, conf_y, conf_y + 38.0, conf_y + 92.0]
    ax.plot(
        bg_xs,
        bg_ys,
        color="#38BDF8" if has_satellite else "#90CDF4",
        linewidth=10.5,
        solid_capstyle="round",
        alpha=0.42 if has_satellite else 0.72,
        zorder=2,
    )
    ax.plot(
        bg_xs,
        bg_ys,
        color="#00C8FF" if has_satellite else PALETTE["blue"],
        linewidth=2.3,
        linestyle="-",
        path_effects=_text_halo(4.0, "white"),
        zorder=3,
    )
    ax.annotate(
        "",
        xy=(conf_x - 360.0, conf_y - 52.0),
        xytext=(conf_x - 120.0, conf_y - 16.0),
        arrowprops=dict(arrowstyle="-|>", color="white" if has_satellite else PALETTE["navy"], lw=1.8),
        zorder=5,
    )
    ax.text(
        conf_x + 430.0,
        conf_y - 32.0,
        f"{PROJECT_META['receiving_river']}（承泄河道）",
        fontsize=8.8,
        fontweight="bold",
        color=PALETTE["navy"],
        ha="center",
        va="top",
        path_effects=_text_halo(3.2, "white"),
        zorder=8,
    )


def _draw_surveyed_river_channel(
    ax: plt.Axes,
    centerline_xy: list[tuple[float, float]],
    confluence_xy: tuple[float, float],
    start_xy: tuple[float, float],
    has_satellite: bool,
) -> None:
    """绘制 376 顶点实测 CAD 弯曲河道轴线（亮青/亮蓝加粗实线 + 白色外描边）及下游接顺段。"""
    cl_xs = [p[0] for p in centerline_xy]
    cl_ys = [p[1] for p in centerline_xy]
    river_color = PALETTE["cyan_sat"] if has_satellite else PALETTE["cyan_offline"]

    # 下游接顺段（白岗水汇入口至治理起点 HCK0+000）
    ax.plot(
        [confluence_xy[0], start_xy[0]],
        [confluence_xy[1], start_xy[1]],
        color="#38BDF8" if has_satellite else PALETTE["blue"],
        linewidth=2.5,
        linestyle="--",
        path_effects=_text_halo(4.6, "white"),
        zorder=4,
    )

    # 376 顶点实测弯曲河道轴线（白色外描边 + 高对比亮青实线）
    ax.plot(
        cl_xs,
        cl_ys,
        color=river_color,
        linewidth=3.2,
        solid_capstyle="round",
        solid_joinstyle="round",
        path_effects=_text_halo(5.8, "white"),
        zorder=5,
    )

    # 水流方向箭头（由上游 HCK2+313 向南流至下游 HCK0+000 汇入白岗水）
    n_pts = len(centerline_xy)
    for idx_up, idx_dn in ((325, 312), (218, 205), (55, 42)):
        if idx_up < n_pts and idx_dn >= 0:
            ax.annotate(
                "",
                xy=centerline_xy[idx_dn],
                xytext=centerline_xy[idx_up],
                arrowprops=dict(
                    arrowstyle="-|>",
                    color="#0C4A6E" if has_satellite else PALETTE["navy"],
                    lw=1.7,
                    shrinkA=2,
                    shrinkB=2,
                ),
                zorder=6,
            )


def _plot_map_markers(
    ax: plt.Axes,
    river_features: tuple[Any, ...],
    feat_xy: dict[str, tuple[float, float]],
    control_points: tuple[Any, ...],
    cp_xy: dict[str, tuple[float, float]],
    boreholes: tuple[Any, ...],
    borehole_xy: dict[str, tuple[float, float]],
    has_satellite: bool,
) -> None:
    """按差异化图标尺寸与明确 zorder 分层绘制全部工程点位（含 6 个勘察钻孔）。"""
    # 1. 6 个勘察钻孔（ZK1～ZK6）及避让微偏移标签
    bh_label_offsets: dict[str, tuple[float, float, str, str]] = {
        "ZK1": (-26.0, 0.0, "right", "center"),
        "ZK2": (-22.0, 22.0, "right", "bottom"),
        "ZK3": (-24.0, 0.0, "right", "center"),
        "ZK4": (24.0, 0.0, "left", "center"),
        "ZK5": (22.0, 12.0, "left", "bottom"),
        "ZK6": (0.0, 26.0, "center", "bottom"),
    }
    for bh in boreholes:
        bx, by = borehole_xy[bh.code]
        ax.scatter(
            bx,
            by,
            s=46,
            marker="o",
            c=PALETTE["gold"],
            edgecolors=PALETTE["ink"],
            linewidths=1.2,
            zorder=7.5,
        )
        dx, dy, ha, va = bh_label_offsets.get(bh.code, (20.0, 0.0, "left", "center"))
        ax.text(
            bx + dx,
            by + dy,
            bh.code,
            fontsize=7.3,
            fontweight="bold",
            color=PALETTE["ink"],
            ha=ha,
            va=va,
            path_effects=_text_halo(2.6, "white"),
            zorder=8.2,
        )

    # 2. 河道起终点、汇入口、桥梁、4 座排水涵、村庄防洪段
    for ft in river_features:
        px, py = feat_xy[ft.key]
        if ft.kind == "endpoint":
            ax.scatter(
                px,
                py,
                s=102,
                marker="o",
                c=PALETTE["navy"],
                edgecolors=PALETTE["gold"] if has_satellite else "white",
                linewidths=1.8,
                zorder=9.0,
            )
        elif ft.kind == "confluence":
            ax.scatter(
                px,
                py,
                s=92,
                marker="o",
                c=PALETTE["teal"],
                edgecolors="white",
                linewidths=1.5,
                zorder=8.5,
            )
        elif ft.kind == "bridge_rebuild":
            ax.scatter(
                px,
                py,
                s=115,
                marker="D",
                c=PALETTE["red"],
                edgecolors="white",
                linewidths=1.6,
                zorder=9.6,
            )
        elif ft.kind == "bridge":
            ax.scatter(
                px,
                py,
                s=74,
                marker="s",
                c=PALETTE["amber"],
                edgecolors="white",
                linewidths=1.3,
                zorder=8.4,
            )
        elif ft.kind == "culvert":
            ax.scatter(
                px,
                py,
                s=80,
                marker="o",
                c=PALETTE["emerald_sat"] if has_satellite else PALETTE["green"],
                edgecolors="white",
                linewidths=1.6,
                zorder=8.8,
            )
        elif ft.kind == "village":
            ax.scatter(
                px,
                py,
                s=102,
                marker="h",
                c=PALETTE["orange"],
                edgecolors="white",
                linewidths=1.4,
                zorder=8.6,
            )

    # 3. T9～T13 测量控制点置顶（zorder=11），确保 T10 不被相距 10.6 m 的桥3 图标吞没
    for cp in control_points:
        cx, cy = cp_xy[cp.code]
        ax.scatter(
            cx,
            cy,
            s=66,
            marker="^",
            c=PALETTE["purple"],
            edgecolors="white",
            linewidths=1.4,
            zorder=11.0,
        )


def _draw_map_callouts(
    ax: plt.Axes,
    feature_by_key: dict[str, Any],
    feat_xy: dict[str, tuple[float, float]],
    control_points: tuple[Any, ...],
    cp_xy: dict[str, tuple[float, float]],
) -> None:
    """严格按地理左右方位与纵坐标单调错排双列引线，零交叉、零遮挡。

    关键避让：
    - `T10`（西侧）向西/左侧引出，`桥3`（东侧，距 T10 仅 10.6 m）向东/右侧引出；
    - `HCK0+000` 起点（西侧）向左侧引出，`T9`（东侧，距起点 14.3 m）向右侧引出；
    - `HCK2+313` 终点（西侧）向左侧引出，`T13`（东侧，距终点 20.8 m）向右侧引出；
    - `桥5`（西侧）向左侧引出，`T11`（东侧）向右侧引出。
    """
    b3_info = next(b for b in HYDROLOGY_DATA["bridges_table_5"] if "重建" in b.action)
    cp_by_code = {cp.code: cp for cp in control_points}
    b3_t10_dist = SURVEY_CONTROL_POINTS["bridge3_to_t10_distance_m"]

    left_callouts: tuple[tuple[tuple[float, float], float, str, str, str, str, bool, str], ...] = (
        (
            feat_xy["end_hck2313"],
            1025.0,
            "治理终点 HCK2+313（实测终点，距T13 20.8 m）",
            PALETTE["navy"],
            "#EDF2F7",
            PALETTE["navy"],
            True,
            "-|>",
        ),
        (
            feat_xy["culvert_4"],
            805.0,
            f"拟重建排水涵(4/4) {feature_by_key['culvert_4'].station}",
            PALETTE["green"],
            "#F0FDF4",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            feat_xy["bridge_5"],
            305.0,
            f"{feature_by_key['bridge_5'].label}（保留）",
            PALETTE["amber"],
            "white",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            feat_xy["bridge_4"],
            80.0,
            f"{feature_by_key['bridge_4'].label}（保留）",
            PALETTE["amber"],
            "white",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            cp_xy["T10"],
            -135.0,
            f"控制点 T10（H={cp_by_code['T10'].elev_m:.3f} m）\n距桥3仅{b3_t10_dist:.1f} m（向西避让引出）",
            PALETTE["purple"],
            "#FAF5FF",
            PALETTE["purple"],
            True,
            "-|>",
        ),
        (
            feat_xy["bridge_1"],
            -345.0,
            f"{feature_by_key['bridge_1'].label}（保留）",
            PALETTE["amber"],
            "white",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            feat_xy["culvert_1"],
            -515.0,
            f"拟重建排水涵(1/4) {feature_by_key['culvert_1'].station}",
            PALETTE["green"],
            "#F0FDF4",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            feat_xy["start_hck0"],
            -685.0,
            "治理起点 HCK0+000（涵洞1上游，距T9 14.3 m）",
            PALETTE["navy"],
            "#EDF2F7",
            PALETTE["navy"],
            True,
            "-|>",
        ),
        (
            feat_xy["baigang_confluence"],
            -885.0,
            f"{feature_by_key['baigang_confluence'].label}",
            PALETTE["teal"],
            "white",
            PALETTE["ink"],
            False,
            "-",
        ),
    )

    for xy, y_text, text, edge_c, face_c, text_c, bold, arrow_style in left_callouts:
        _add_map_callout(
            ax,
            xy=xy,
            xytext=(-265.0, y_text),
            text=text,
            ha="right",
            edge_color=edge_c,
            face_color=face_c,
            text_color=text_c,
            bold=bold,
            arrow_style=arrow_style,
        )

    right_callouts: tuple[tuple[tuple[float, float], float, str, str, str, str, bool, str], ...] = (
        (
            cp_xy["T13"],
            1025.0,
            f"控制点 T13（H={cp_by_code['T13'].elev_m:.3f} m）",
            PALETTE["purple"],
            "white",
            PALETTE["ink"],
            False,
            "-|>",
        ),
        (
            cp_xy["T12"],
            675.0,
            f"控制点 T12（H={cp_by_code['T12'].elev_m:.3f} m）",
            PALETTE["purple"],
            "white",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            feat_xy["culvert_3"],
            455.0,
            f"拟重建排水涵(3/4) {feature_by_key['culvert_3'].station}",
            PALETTE["green"],
            "#F0FDF4",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            cp_xy["T11"],
            245.0,
            f"控制点 T11（H={cp_by_code['T11'].elev_m:.3f} m）",
            PALETTE["purple"],
            "white",
            PALETTE["ink"],
            False,
            "-|>",
        ),
        (
            feat_xy["village_0700"],
            10.0,
            f"{feature_by_key['village_0700'].label}\n5年一遇（P=20%）设防重点段",
            PALETTE["village_edge"],
            "#FFFAF0",
            PALETTE["amber"],
            True,
            "-|>",
        ),
        (
            feat_xy["bridge_3"],
            -215.0,
            (
                f"【拆除重建】{b3_info.name}/机耕桥（{b3_info.station}）\n"
                f"{PROJECT_META['bridge_rebuild_old_size']} → {PROJECT_META['bridge_rebuild_new_size']}"
            ),
            PALETTE["red"],
            "#FFF5F5",
            PALETTE["red"],
            True,
            "-|>",
        ),
        (
            feat_xy["culvert_2"],
            -415.0,
            f"拟重建排水涵(2/4) {feature_by_key['culvert_2'].station}",
            PALETTE["green"],
            "#F0FDF4",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            feat_xy["bridge_2"],
            -575.0,
            f"{feature_by_key['bridge_2'].label}（保留）",
            PALETTE["amber"],
            "white",
            PALETTE["ink"],
            False,
            "-",
        ),
        (
            cp_xy["T9"],
            -745.0,
            f"控制点 T9（H={cp_by_code['T9'].elev_m:.3f} m）",
            PALETTE["purple"],
            "white",
            PALETTE["ink"],
            False,
            "-|>",
        ),
    )

    for xy, y_text, text, edge_c, face_c, text_c, bold, arrow_style in right_callouts:
        _add_map_callout(
            ax,
            xy=xy,
            xytext=(245.0, y_text),
            text=text,
            ha="left",
            edge_color=edge_c,
            face_color=face_c,
            text_color=text_c,
            bold=bold,
            arrow_style=arrow_style,
        )


def _draw_bridge3_t10_zoom_inset(
    ax_map: plt.Axes,
    centerline_xy: list[tuple[float, float]],
    feat_xy: dict[str, tuple[float, float]],
    cp_xy: dict[str, tuple[float, float]],
    basemap_img: Image.Image | None,
    basemap_extent: tuple[float, float, float, float] | None,
    has_satellite: bool,
) -> None:
    """在主图左中空白区叠加 桥3—T10—0+700村庄—排水涵2 局部放大详图，直观展现 10.6 m 间距零遮挡。"""
    t10_xy = cp_xy["T10"]
    b3_xy = feat_xy["bridge_3"]
    v_xy = feat_xy["village_0700"]
    c2_xy = feat_xy["culvert_2"]

    cx_mid = (t10_xy[0] + b3_xy[0]) / 2.0
    cy_mid = (t10_xy[1] + b3_xy[1]) / 2.0
    zx_min, zx_max = cx_mid - 56.0, cx_mid + 68.0
    zy_min, zy_max = cy_mid - 36.0, cy_mid + 34.0

    # 主图上标注局部放大区 A 的范围框
    ax_map.add_patch(
        patches.Rectangle(
            (zx_min, zy_min),
            zx_max - zx_min,
            zy_max - zy_min,
            fill=False,
            edgecolor=PALETTE["gold"] if has_satellite else PALETTE["red"],
            linewidth=1.2,
            linestyle="--",
            zorder=7.2,
        )
    )
    ax_map.text(
        zx_min - 6.0,
        zy_max + 8.0,
        "A",
        fontsize=8.2,
        fontweight="bold",
        color=PALETTE["red"],
        ha="right",
        va="bottom",
        path_effects=_text_halo(2.5, "white"),
        zorder=11.5,
    )

    ax_zoom = ax_map.inset_axes([0.022, 0.662, 0.270, 0.145])
    ax_zoom.set_xlim(zx_min, zx_max)
    ax_zoom.set_ylim(zy_min, zy_max)
    ax_zoom.set_aspect("equal", adjustable="box")

    if basemap_img is not None and basemap_extent is not None:
        ax_zoom.imshow(basemap_img, extent=basemap_extent, origin="upper", alpha=0.96, zorder=0)
    else:
        ax_zoom.set_facecolor(PALETTE["bg_tint"])

    cl_xs = [p[0] for p in centerline_xy]
    cl_ys = [p[1] for p in centerline_xy]
    ax_zoom.plot(
        cl_xs,
        cl_ys,
        color=PALETTE["cyan_sat"] if has_satellite else PALETTE["cyan_offline"],
        linewidth=2.6,
        solid_capstyle="round",
        path_effects=_text_halo(4.8, "white"),
        zorder=4,
    )

    ax_zoom.scatter(*c2_xy, s=60, marker="o", c=PALETTE["emerald_sat"], edgecolors="white", linewidths=1.3, zorder=8)
    ax_zoom.scatter(*v_xy, s=70, marker="h", c=PALETTE["orange"], edgecolors="white", linewidths=1.3, zorder=8)
    ax_zoom.scatter(*b3_xy, s=86, marker="D", c=PALETTE["red"], edgecolors="white", linewidths=1.4, zorder=9)
    ax_zoom.scatter(*t10_xy, s=66, marker="^", c=PALETTE["purple"], edgecolors="white", linewidths=1.3, zorder=10)

    zoom_notes = (
        (t10_xy, (cx_mid - 19.0, cy_mid + 6.0), "T10", "right", PALETTE["purple"]),
        (b3_xy, (cx_mid + 22.0, cy_mid - 12.0), "桥3（重建）", "left", PALETTE["red"]),
        (v_xy, (cx_mid + 28.0, cy_mid + 12.0), "0+700村庄段", "left", PALETTE["amber"]),
        (c2_xy, (cx_mid - 17.0, cy_mid - 22.0), "排水涵(2/4)", "right", PALETTE["green"]),
    )
    for xy, xytext, txt, ha, color in zoom_notes:
        ax_zoom.annotate(
            txt,
            xy=xy,
            xytext=xytext,
            ha=ha,
            va="center",
            fontsize=7.0,
            fontweight="bold",
            color=color,
            bbox=dict(boxstyle="round,pad=0.18", facecolor="white", edgecolor=color, lw=0.85, alpha=0.95),
            arrowprops=dict(arrowstyle="-|>", color=color, lw=0.95, shrinkA=1, shrinkB=4),
            zorder=11,
        )

    # 详图内标题条与 20 m 简易比例尺
    ax_zoom.text(
        0.5,
        0.96,
        f"局部放大 A：桥3与T10（间距 {SURVEY_CONTROL_POINTS['bridge3_to_t10_distance_m']:.1f} m）",
        transform=ax_zoom.transAxes,
        ha="center",
        va="top",
        fontsize=7.2,
        fontweight="bold",
        color="white",
        bbox=dict(boxstyle="square,pad=0.22", facecolor=PALETTE["navy"], edgecolor="none", alpha=0.90),
        zorder=12,
    )
    sb_x0, sb_x1 = zx_max - 26.0, zx_max - 6.0
    sb_y = zy_min + 7.0
    ax_zoom.plot([sb_x0, sb_x1], [sb_y, sb_y], color="white", lw=3.2, zorder=11)
    ax_zoom.plot([sb_x0, sb_x1], [sb_y, sb_y], color=PALETTE["navy"], lw=1.6, zorder=12)
    ax_zoom.text(
        (sb_x0 + sb_x1) / 2.0,
        sb_y + 2.5,
        "20 m",
        ha="center",
        va="bottom",
        fontsize=6.6,
        fontweight="bold",
        color=PALETTE["ink"],
        path_effects=_text_halo(2.2, "white"),
        zorder=12,
    )

    ax_zoom.set_xticks([])
    ax_zoom.set_yticks([])
    for spine in ax_zoom.spines.values():
        spine.set_edgecolor(PALETTE["gold"] if has_satellite else PALETTE["navy"])
        spine.set_linewidth(1.6)


def _add_map_callout(
    ax: plt.Axes,
    xy: tuple[float, float],
    xytext: tuple[float, float],
    text: str,
    ha: str,
    edge_color: str,
    face_color: str,
    text_color: str,
    bold: bool = False,
    arrow_style: str = "-",
) -> None:
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        ha=ha,
        va="center",
        fontsize=7.9 if not bold else 8.1,
        fontweight="bold" if bold else "normal",
        color=text_color,
        bbox=dict(
            boxstyle="round,pad=0.27",
            facecolor=face_color,
            edgecolor=edge_color,
            linewidth=1.2 if bold else 0.85,
            alpha=0.95,
        ),
        arrowprops=dict(
            arrowstyle=arrow_style,
            color=edge_color if bold else PALETTE["navy"],
            lw=1.25 if bold else 0.9,
            shrinkA=2,
            shrinkB=5,
        ),
        zorder=10.5 if bold else 9.8,
    )


def _draw_north_arrow(
    ax: plt.Axes, center_x: float, base_y: float, height_m: float
) -> None:
    half_w = height_m * 0.25
    tip_y = base_y + height_m
    notch_y = base_y + height_m * 0.28

    # 浅白半透明底卡片保证深色卫星影像上指北针清晰可见
    ax.add_patch(
        patches.FancyBboxPatch(
            (center_x - half_w - 22.0, base_y - 18.0),
            (half_w + 22.0) * 2.0,
            height_m + 84.0,
            boxstyle="round,pad=4.0,rounding_size=14.0",
            facecolor="white",
            edgecolor=PALETTE["navy"],
            linewidth=0.9,
            alpha=0.90,
            zorder=10.5,
        )
    )
    left_tri = patches.Polygon(
        [(center_x, tip_y), (center_x - half_w, base_y), (center_x, notch_y)],
        closed=True,
        facecolor=PALETTE["navy"],
        edgecolor=PALETTE["navy"],
        linewidth=1.0,
        zorder=11,
    )
    right_tri = patches.Polygon(
        [(center_x, tip_y), (center_x + half_w, base_y), (center_x, notch_y)],
        closed=True,
        facecolor="white",
        edgecolor=PALETTE["navy"],
        linewidth=1.0,
        zorder=11,
    )
    ax.add_patch(left_tri)
    ax.add_patch(right_tri)
    ax.text(
        center_x,
        tip_y + height_m * 0.10,
        "N",
        ha="center",
        va="bottom",
        fontsize=11.5,
        fontweight="bold",
        color=PALETTE["navy"],
        zorder=12,
    )


def _draw_scalebar(
    ax: plt.Axes, origin_x: float, origin_y: float, total_m: float
) -> None:
    seg_count = 4
    seg_w = total_m / seg_count
    bar_h = 26.0

    bg_pad_x = 42.0
    bg_box = patches.FancyBboxPatch(
        (origin_x - bg_pad_x, origin_y - 48.0),
        total_m + bg_pad_x * 2.0,
        bar_h + 108.0,
        boxstyle="round,pad=4.0,rounding_size=14.0",
        facecolor="white",
        edgecolor=PALETTE["navy"],
        linewidth=0.9,
        alpha=0.94,
        zorder=10,
    )
    ax.add_patch(bg_box)

    for idx in range(seg_count):
        fill_color = PALETTE["navy"] if idx % 2 == 0 else "white"
        ax.add_patch(
            patches.Rectangle(
                (origin_x + idx * seg_w, origin_y),
                seg_w,
                bar_h,
                facecolor=fill_color,
                edgecolor=PALETTE["navy"],
                linewidth=0.9,
                zorder=11,
            )
        )

    mid_m = total_m / 2.0
    for offset_x, label in (
        (0.0, "0"),
        (mid_m, f"{int(round(mid_m))}"),
        (total_m, f"{int(round(total_m))} m"),
    ):
        ax.text(
            origin_x + offset_x,
            origin_y - 11.0,
            label,
            ha="center",
            va="top",
            fontsize=8.0,
            fontweight="bold",
            color=PALETTE["ink"],
            zorder=12,
        )

    ax.text(
        origin_x + total_m / 2.0,
        origin_y + bar_h + 14.0,
        "工程比例尺（局部等距米制）",
        ha="center",
        va="bottom",
        fontsize=7.8,
        fontweight="bold",
        color=PALETTE["navy"],
        zorder=12,
    )


def _draw_regional_inset(ax: plt.Axes) -> None:
    """右上角二级区位缩略图：广州中心 → 从化街口 → 城郊街道 → 黄场坑治理工程。"""
    anchors = SURVEY_CONTROL_POINTS["regional_anchors"]
    gz_lat, gz_lon = anchors["guangzhou_center"]
    jk_lat, jk_lon = anchors["conghua_jiekou"]
    cj_lat, cj_lon = anchors["chengjiao_street"]
    hck_lat, hck_lon = anchors["huangchangkeng_center"]

    ax.set_facecolor("#F0F7FF")
    ax.set_xlim(112.94, 114.08)
    ax.set_ylim(22.90, 23.98)
    ax.set_aspect(1.0 / math.cos(math.radians(23.5)), adjustable="box")

    ax.add_patch(
        patches.Polygon(
            _GUANGZHOU_OUTLINE,
            closed=True,
            facecolor="#E2E8F0",
            edgecolor="#718096",
            linewidth=1.0,
            alpha=0.85,
            zorder=1,
        )
    )
    ax.add_patch(
        patches.Polygon(
            _CONGHUA_OUTLINE,
            closed=True,
            facecolor="#D6EAF8",
            edgecolor=PALETTE["blue"],
            linewidth=1.2,
            alpha=0.90,
            zorder=2,
        )
    )
    ax.text(113.15, 23.33, "广州市\n（示意轮廓）", fontsize=7.5, color=PALETTE["muted"], ha="center", zorder=3)
    ax.text(113.84, 23.73, "从化区", fontsize=8.0, fontweight="bold", color=PALETTE["blue"], ha="center", zorder=3)

    route_lons = [gz_lon, jk_lon, cj_lon, hck_lon]
    route_lats = [gz_lat, jk_lat, cj_lat, hck_lat]
    ax.plot(route_lons, route_lats, color=PALETTE["navy"], linestyle="--", linewidth=1.25, zorder=4)

    ax.scatter([gz_lon], [gz_lat], s=48, marker="s", c=PALETTE["navy"], edgecolors="white", linewidths=0.9, zorder=6)
    ax.scatter([jk_lon], [jk_lat], s=42, marker="o", c=PALETTE["blue"], edgecolors="white", linewidths=0.9, zorder=6)
    ax.scatter([cj_lon], [cj_lat], s=42, marker="o", c=PALETTE["teal"], edgecolors="white", linewidths=0.9, zorder=6)
    ax.scatter([hck_lon], [hck_lat], s=135, marker="*", c=PALETTE["red"], edgecolors="white", linewidths=0.8, zorder=7)

    inset_labels = (
        ((gz_lon, gz_lat), (113.42, 23.04), "广州中心", "left", PALETTE["ink"], False),
        ((jk_lon, jk_lat), (113.73, 23.43), "从化街口", "left", PALETTE["navy"], False),
        ((cj_lon, cj_lat), (113.34, 23.56), "城郊街道", "right", PALETTE["teal"], False),
        ((hck_lon, hck_lat), (113.52, 23.84), "黄场坑治理工程", "center", PALETTE["red"], True),
    )
    for xy, xytext, text, ha, color, bold in inset_labels:
        ax.annotate(
            text,
            xy=xy,
            xytext=xytext,
            ha=ha,
            va="center",
            fontsize=7.9 if not bold else 8.4,
            fontweight="bold" if bold else "normal",
            color=color,
            bbox=dict(
                boxstyle="round,pad=0.22",
                facecolor="#FFF5F5" if bold else "white",
                edgecolor=PALETTE["red"] if bold else PALETTE["grid"],
                linewidth=1.0 if bold else 0.7,
                alpha=0.93,
            ),
            arrowprops=dict(arrowstyle="->", color=color, lw=0.95, shrinkA=2, shrinkB=4),
            zorder=8,
        )

    ax.set_title("区域位置示意图（广州→从化→城郊→工程区）", fontsize=9.4, fontweight="bold", color=PALETTE["navy"], pad=5)
    ax.set_xticks([113.0, 113.5, 114.0])
    ax.set_yticks([23.0, 23.5, 23.9])
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:.1f}°E"))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:.1f}°N"))
    ax.tick_params(labelsize=7.4, colors=PALETTE["muted"], length=3)
    for spine in ax.spines.values():
        spine.set_edgecolor(PALETTE["navy"])
        spine.set_linewidth(1.2)


def _draw_location_legend(
    ax: plt.Axes,
    control_points: tuple[Any, ...],
    river_features: tuple[Any, ...],
    boreholes: tuple[Any, ...],
    has_satellite: bool,
) -> None:
    """中右面板：规范工程图例框（实标 4 座拟重建排水涵、5 座桥梁、控制点与 6 个勘察钻孔）。"""
    ax.set_axis_off()
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)

    ax.add_patch(
        patches.Rectangle(
            (0.0, 0.0),
            1.0,
            1.0,
            facecolor=PALETTE["panel_bg"],
            edgecolor=PALETTE["navy"],
            linewidth=1.2,
        )
    )
    ax.add_patch(
        patches.Rectangle(
            (0.0, 0.85),
            1.0,
            0.15,
            facecolor=PALETTE["navy"],
            edgecolor=PALETTE["navy"],
            linewidth=1.0,
        )
    )
    ax.text(0.5, 0.925, "图    例", ha="center", va="center", fontsize=10.0, fontweight="bold", color="white")

    keep_bridge_count = sum(1 for ft in river_features if ft.kind == "bridge")
    cp_range = f"{control_points[0].code}～{control_points[-1].code}"
    bh_range = f"{boreholes[0].code}～{boreholes[-1].code}"
    river_col = PALETTE["cyan_sat"] if has_satellite else PALETTE["cyan_offline"]
    culvert_col = PALETTE["emerald_sat"] if has_satellite else PALETTE["green"]

    handles = [
        lines.Line2D([], [], color=river_col, lw=3.0, label=f"实测治理河道（{PROJECT_META['governed_length_km']:.3f} km）"),
        lines.Line2D([], [], color="#38BDF8" if has_satellite else PALETTE["blue"], lw=2.2, ls="--", label=f"下游接顺段（至{PROJECT_META['receiving_river']}）"),
        lines.Line2D([], [], color="#90CDF4", lw=5.5, label=f"承泄河道（{PROJECT_META['receiving_river']}）"),
        patches.Patch(facecolor=PALETTE["village_fill"], edgecolor=PALETTE["village_edge"], ls="--", lw=1.2, label="0+700 村庄防洪重点段"),
        lines.Line2D([], [], color="none", marker="o", markersize=7.8, markerfacecolor=PALETTE["navy"], markeredgecolor=PALETTE["gold"] if has_satellite else "white", markeredgewidth=1.3, label="工程起终点（HCK0+000/2+313）"),
        lines.Line2D([], [], color="none", marker="D", markersize=8.0, markerfacecolor=PALETTE["red"], markeredgecolor="white", label=f"拟拆除重建桥（桥3，{PROJECT_META['bridge_rebuild_count']}座）"),
        lines.Line2D([], [], color="none", marker="s", markersize=6.8, markerfacecolor=PALETTE["amber"], markeredgecolor="white", label=f"现状保留桥梁（{keep_bridge_count}座）"),
        lines.Line2D([], [], color="none", marker="o", markersize=7.2, markerfacecolor=culvert_col, markeredgecolor="white", label=f"拟重建排水涵（{PROJECT_META['culvert_rebuild_count']}座）"),
        lines.Line2D([], [], color="none", marker="^", markersize=7.2, markerfacecolor=PALETTE["purple"], markeredgecolor="white", label=f"测量控制点（{cp_range}）"),
        lines.Line2D([], [], color="none", marker="o", markersize=6.2, markerfacecolor=PALETTE["gold"], markeredgecolor=PALETTE["ink"], label=f"勘察钻孔（{bh_range}，6孔）"),
    ]
    ax.legend(
        handles=handles,
        loc="center",
        bbox_to_anchor=(0.5, 0.425),
        ncol=2,
        frameon=False,
        fontsize=7.6,
        columnspacing=0.75,
        handlelength=1.7,
        handletextpad=0.45,
        labelspacing=0.68,
    )


def _draw_title_block(ax: plt.Axes, scale_len_m: float, basemap_mode: str) -> None:
    """右下角规范水利工程图签栏（注明卫星底图与实测 CAD 河道轴线来源）。"""
    ax.set_axis_off()
    ax.set_xlim(0.0, 1.0)
    ax.set_ylim(0.0, 1.0)

    ax.add_patch(
        patches.Rectangle(
            (0.0, 0.0),
            1.0,
            1.0,
            facecolor="white",
            edgecolor=PALETTE["navy"],
            linewidth=1.4,
        )
    )
    ax.add_patch(
        patches.Rectangle(
            (0.0, 0.84),
            1.0,
            0.16,
            facecolor=PALETTE["navy"],
            edgecolor=PALETTE["navy"],
            linewidth=1.0,
        )
    )
    ax.text(
        0.5,
        0.92,
        f"{STUDENT_INFO.school} · {STUDENT_INFO.college}",
        ha="center",
        va="center",
        fontsize=8.6,
        fontweight="bold",
        color="white",
    )

    basemap_note_map = {
        "esri_satellite": "Esri World Imagery（WGS84，支持奥维覆写）",
        "local_custom": "本地奥维高清卫星底图（覆写 Esri 影像）",
        "offline_schematic": "离线地形示意（在线拉取Esri/支持奥维覆写）",
    }
    basemap_note = basemap_note_map.get(basemap_mode, basemap_note_map["esri_satellite"])
    base_scale = SURVEY_CONTROL_POINTS["map_scale"].split("（")[0]
    n_verts = len(SURVEY_CONTROL_POINTS["river_centerline_wgs84"])
    arc_m = SURVEY_CONTROL_POINTS["river_centerline_arc_length_m"]

    rows: tuple[tuple[str, str], ...] = (
        ("工程名称", PROJECT_META["project_name"]),
        ("图    名", "黄场坑治理工程地理位置图（图号：01）"),
        ("坐标高程", f"CGCS2000（3°带114°E） / {SURVEY_CONTROL_POINTS['elevation_datum']}"),
        ("卫星底图", basemap_note),
        ("河道轴线", f"实测CAD地形图（{n_verts}顶点，弧长{arc_m:.2f} m）"),
        ("比例/原图", f"图示比例尺（0～{int(round(scale_len_m))} m）；原地形图{base_scale}"),
        ("制    图", f"{STUDENT_INFO.name}（{STUDENT_INFO.student_id}）  |  指导：{STUDENT_INFO.advisor_name}"),
        ("专业班级", f"{STUDENT_INFO.major} / {STUDENT_INFO.class_name}（{STUDENT_INFO.graduation_year}）"),
        ("设计阶段", f"初步设计（毕业设计）  |  日期：{PROJECT_META['report_date']}"),
    )
    n_rows = len(rows)
    row_h = 0.84 / n_rows
    split_x = 0.24

    ax.plot([split_x, split_x], [0.0, 0.84], color=PALETTE["navy"], linewidth=0.9)
    for idx, (label, value) in enumerate(rows):
        y_top = 0.84 - idx * row_h
        y_mid = y_top - row_h / 2.0
        if idx > 0:
            ax.plot([0.0, 1.0], [y_top, y_top], color=PALETTE["grid"], linewidth=0.75)
        ax.text(
            split_x / 2.0,
            y_mid,
            label,
            ha="center",
            va="center",
            fontsize=7.8,
            fontweight="bold",
            color=PALETTE["navy"],
        )
        ax.text(
            split_x + 0.022,
            y_mid,
            value,
            ha="left",
            va="center",
            fontsize=7.4,
            color=PALETTE["ink"],
        )


def _draw_waterline_chart(output_path: Path) -> None:
    """图 2：治理前后水面线及罗焕恒13断面正式设计河底对比图（上：漫滩表7参考+13断面原表设计河底；下：归槽表6降幅）。"""
    fp_rows = HYDROLOGY_DATA["waterline_floodplain_table_7"]
    ch_rows = HYDROLOGY_DATA["waterline_channel_table_6"]
    summary = HYDROLOGY_DATA["waterline_summary"]
    b3 = next(b for b in HYDROLOGY_DATA["bridges_table_5"] if "重建" in b.action)

    fp_x = [r.chainage_m for r in fp_rows]
    ch_x = [r.chainage_m for r in ch_rows]
    max_chainage = max(fp_x)

    dredge_x = [r.chainage_m for r in DREDGING_TABLE_1]
    dredge_bed_ds = [r.design_bed_m for r in DREDGING_TABLE_1]

    fig, (ax_top, ax_bot) = plt.subplots(
        2,
        1,
        figsize=(14.8, 10.2),
        sharex=True,
        gridspec_kw={"height_ratios": [1.46, 1.0], "hspace": 0.15},
        facecolor="white",
    )
    fig.subplots_adjust(left=0.075, right=0.965, top=0.862, bottom=0.085)

    fig.suptitle(
        f"{PROJECT_META['project_name']}治理前后水面线（原参考）与新13断面设计河底对比图",
        fontsize=15.0,
        fontweight="bold",
        color=PALETTE["navy"],
        y=0.966,
    )
    fig.text(
        0.52,
        0.928,
        (
            f"设计洪水采{PROJECT_META['flood_method_adopted']}  |  "
            f"新方案：{DREDGING_SCHEME_META['section_count']}断面（清疏{PROJECT_META['dredging_depth_range_m']}，均坡{DREDGING_SCHEME_META['avg_slope_permille']:.2f}‰）  |  "
            f"糙率：{HYDROLOGY_DATA['roughness_before']:.3f}→{HYDROLOGY_DATA['roughness_after']:.3f}  |  "
            f"{SURVEY_CONTROL_POINTS['elevation_datum']}"
        ),
        ha="center",
        va="center",
        fontsize=9.1,
        color=PALETTE["muted"],
    )

    # 上子图：原指导书 24 断面漫滩参考水面线（表 7）+ 罗焕恒 13 断面正式原表设计河底线
    p10_ex = [r.p10_existing_m for r in fp_rows]
    p10_ds = [r.p10_design_m for r in fp_rows]
    p20_ex = [r.p20_existing_m for r in fp_rows]
    p20_ds = [r.p20_design_m for r in fp_rows]
    bed_ex = [r.existing_bed_m for r in fp_rows]
    bed_ref_ds = [r.design_bed_m for r in fp_rows]

    y_min_top = math.floor(min(min(bed_ref_ds), min(dredge_bed_ds)) * 2.0) / 2.0 - 0.90
    y_max_top = math.ceil(max(p10_ex) * 2.0) / 2.0 + 1.65

    ax_top.fill_between(dredge_x, y_min_top, dredge_bed_ds, color=PALETTE["bed_fill"], alpha=0.62, zorder=1)
    ax_top.fill_between(fp_x, p20_ds, p20_ex, color=PALETTE["corridor"], alpha=0.36, zorder=2, label="P=20% 治理水位降幅区间（原参考）")
    ax_top.plot(fp_x, p10_ex, color=PALETTE["red"], lw=1.5, ls="--", alpha=0.85, zorder=4, label="P=10% 现状水面线（表7参考）")
    ax_top.plot(fp_x, p10_ds, color=PALETTE["orange"], lw=1.8, ls="-", zorder=5, label="P=10% 设计水面线（表7参考）")
    ax_top.plot(fp_x, p20_ex, color=PALETTE["blue"], lw=1.7, ls="--", zorder=5, label="P=20% 现状水面线（表7参考）")
    ax_top.plot(fp_x, p20_ds, color=PALETTE["navy"], lw=2.2, marker="o", markersize=3.2, zorder=6, label="P=20% 设计水面线（表7参考）")
    ax_top.plot(fp_x, bed_ex, color=PALETTE["brown"], lw=1.3, ls=":", zorder=4, label="现状河底高程（原24断面）")
    ax_top.plot(fp_x, bed_ref_ds, color="#A0846A", lw=1.3, ls="-.", zorder=4.5, label="原表7参考设计河底（24断面）")
    ax_top.plot(
        dredge_x,
        dredge_bed_ds,
        color=PALETTE["teal"],
        lw=2.5,
        ls="-",
        marker="D",
        markersize=4.6,
        markerfacecolor="white",
        markeredgewidth=1.4,
        zorder=7,
        label=(
            f"罗焕恒13断面设计河底（{DREDGING_SCHEME_META['start_design_bed_m']:.2f}～"
            f"{DREDGING_SCHEME_META['end_design_bed_m']:.2f} m，原表）"
        ),
    )

    # 起点设计河底 39.86 m 与下游涵洞1底板 40.71 m 落差标记
    start_bed = DREDGING_SCHEME_META["start_design_bed_m"]
    culvert_inv = DREDGING_SCHEME_META["outlet_culvert_invert_m"]
    ax_top.scatter([0.0], [culvert_inv], s=68, marker="s", c=PALETTE["red"], edgecolors="white", lw=1.1, zorder=8.5)
    ax_top.scatter([0.0], [start_bed], s=74, marker="D", c=PALETTE["teal"], edgecolors="white", lw=1.1, zorder=8.5)
    ax_top.annotate(
        f"起点设计河底 {start_bed:.2f} m\n低于涵洞1底板 {culvert_inv:.2f} m（低 {culvert_inv - start_bed:.2f} m）",
        xy=(0.0, start_bed),
        xytext=(155.0, y_min_top + 0.48),
        ha="left",
        va="center",
        fontsize=8.0,
        fontweight="bold",
        color=PALETTE["red"],
        bbox=dict(boxstyle="round,pad=0.28", facecolor="#FFF5F5", edgecolor=PALETTE["red"], lw=1.0, alpha=0.95),
        arrowprops=dict(arrowstyle="-|>", color=PALETTE["red"], lw=1.15),
        zorder=9,
    )

    # 桥 3 卡口参考线
    ax_top.axvline(b3.chainage_m, color=PALETTE["red"], ls=":", lw=1.2, alpha=0.75, zorder=3)

    # 重点标注 HCK0+700 村庄段防洪达标余量（原参考）
    village_row = min(fp_rows, key=lambda r: abs(r.chainage_m - 700.0))
    house_min = summary["village_house_ground_min_m"]
    house_max = summary["village_house_ground_max_m"]
    village_design = summary["village_floodplain_p20_design_m"]
    freeboard = summary["village_freeboard_min_m"]

    ax_top.scatter(
        [village_row.chainage_m],
        [house_min],
        s=72,
        marker="s",
        c=PALETTE["green"],
        edgecolors="white",
        linewidths=1.2,
        zorder=8,
    )
    ax_top.scatter(
        [village_row.chainage_m],
        [village_design],
        s=72,
        marker="o",
        c=PALETTE["navy"],
        edgecolors="white",
        linewidths=1.2,
        zorder=8,
    )
    ax_top.annotate(
        (
            f"HCK0+700 村庄防护重点段（原参考5年一遇）\n"
            f"房屋地面：{house_min:.2f}～{house_max:.2f} m\n"
            f"原参考 P=20% 水位：{village_design:.2f} m（余量 {freeboard:.2f} m）"
        ),
        xy=(village_row.chainage_m, house_min),
        xytext=(village_row.chainage_m + 125.0, y_max_top - 4.15),
        ha="left",
        va="center",
        fontsize=8.2,
        fontweight="bold",
        color=PALETTE["green"],
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#F0FFF4", edgecolor=PALETTE["green"], lw=1.1, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=PALETTE["green"], lw=1.25, connectionstyle="arc3,rad=-0.12"),
        zorder=9,
    )

    # 漫滩 P=20% 最大降幅与均降标注（原参考）
    max_fp_row = max(fp_rows, key=lambda r: r.p20_drop_m)
    ax_top.annotate(
        (
            f"漫滩 P=20% 水位降幅统计（表7参考）\n"
            f"全段均值：{summary['floodplain_p20_avg_drop_m']:.2f} m\n"
            f"最大降幅：{summary['floodplain_p20_max_drop_m']:.2f} m（{max_fp_row.station}）"
        ),
        xy=(max_fp_row.chainage_m, max_fp_row.p20_existing_m),
        xytext=(max_chainage - 855.0, y_max_top - 1.35),
        ha="left",
        va="center",
        fontsize=8.2,
        color=PALETTE["navy"],
        bbox=dict(boxstyle="round,pad=0.32", facecolor="#EBF8FF", edgecolor=PALETTE["blue"], lw=1.0, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=PALETTE["blue"], lw=1.2, connectionstyle="arc3,rad=-0.08"),
        zorder=9,
    )

    # 右下角显式接顺警示图注（位于上游抬升河底下方空白区，零遮挡）
    ax_top.text(
        0.988,
        0.04,
        (
            f"重要提示：罗焕恒13断面正式原表（清疏{DREDGING_SCHEME_META['depth_min_m']:.2f}～{DREDGING_SCHEME_META['depth_max_m']:.2f} m，"
            f"加权均深{DREDGING_SCHEME_META['weighted_avg_depth_m']:.2f} m，全段均坡{DREDGING_SCHEME_META['avg_slope_permille']:.2f}‰）\n"
            f"起点设计河底 {start_bed:.2f} m 低于下游涵洞1底板 {culvert_inv:.2f} m，"
            f"原24断面表6/表7水面线仅供参考、待{DREDGING_SCHEME_META['owner']}复核接顺。"
        ),
        transform=ax_top.transAxes,
        ha="right",
        va="bottom",
        fontsize=8.0,
        fontweight="bold",
        color="#9B2C2C",
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF5F5", edgecolor=PALETTE["red"], lw=1.1, alpha=0.95),
        zorder=9.5,
    )

    ax_top.set_title(
        "（a）原指导书24断面漫滩参考水面线（表7）与罗焕恒13断面正式设计河底纵剖面对比",
        fontsize=10.8,
        fontweight="bold",
        color=PALETTE["navy"],
        loc="left",
        pad=8,
    )
    ax_top.set_ylabel("高程（m，1985国家高程基准）", fontsize=9.6, fontweight="bold", color=PALETTE["ink"])
    ax_top.set_ylim(y_min_top, y_max_top)
    ax_top.grid(True, linestyle="--", linewidth=0.6, color=PALETTE["grid"], alpha=0.8)
    ax_top.legend(
        loc="upper left",
        ncol=2,
        fontsize=7.6,
        frameon=True,
        facecolor="white",
        edgecolor=PALETTE["grid"],
        framealpha=0.94,
        columnspacing=0.9,
    )

    # 下子图：归槽水面线（原参考口径，表 6）24 桩号水位降幅分组柱状图
    p20_drops = [r.p20_drop_m for r in ch_rows]
    p10_drops = [r.p10_drop_m for r in ch_rows]
    bar_w = 34.0

    ax_bot.bar(
        [x - bar_w / 2.0 for x in ch_x],
        p20_drops,
        width=bar_w,
        color=PALETTE["blue"],
        edgecolor="white",
        linewidth=0.5,
        label="归槽 P=20% 水位降幅（表6参考）",
        zorder=4,
    )
    ax_bot.bar(
        [x + bar_w / 2.0 for x in ch_x],
        p10_drops,
        width=bar_w,
        color=PALETTE["orange"],
        edgecolor="white",
        linewidth=0.5,
        label="归槽 P=10% 水位降幅（表6参考）",
        zorder=4,
    )

    avg_p20 = summary["channel_p20_avg_drop_m"]
    avg_p10 = summary["channel_p10_avg_drop_m"]
    max_ch_p20_drop = summary["channel_p20_max_drop_m"]
    max_ch_p10_drop = summary["channel_p10_max_drop_m"]

    ax_bot.axhline(avg_p20, color=PALETTE["navy"], ls="--", lw=1.3, zorder=5, label=f"P=20% 平均降幅（{avg_p20:.2f} m，最大 {max_ch_p20_drop:.2f} m）")
    ax_bot.axhline(avg_p10, color=PALETTE["red"], ls="-.", lw=1.2, zorder=5, label=f"P=10% 平均降幅（{avg_p10:.2f} m，最大 {max_ch_p10_drop:.2f} m）")
    ax_bot.axvline(b3.chainage_m, color=PALETTE["red"], ls=":", lw=1.3, alpha=0.8, zorder=3)

    peak_row = max(ch_rows, key=lambda r: r.p10_drop_m)
    ax_bot.annotate(
        (
            f"桥3扩孔卡口效应（{b3.station}，表6参考）\n"
            f"壅水由 {b3.p20_existing_m:.2f}/{b3.p10_existing_m:.2f} m 降至 {b3.p20_design_m:.2f}/{b3.p10_design_m:.2f} m\n"
            f"{peak_row.station} 最大降幅：P=20% 达 {max_ch_p20_drop:.2f} m / P=10% 达 {max_ch_p10_drop:.2f} m"
        ),
        xy=(peak_row.chainage_m + bar_w / 2.0, peak_row.p10_drop_m),
        xytext=(peak_row.chainage_m + 185.0, max_ch_p10_drop + 0.16),
        ha="left",
        va="center",
        fontsize=8.2,
        fontweight="bold",
        color=PALETTE["red"],
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF5F5", edgecolor=PALETTE["red"], lw=1.1, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=PALETTE["red"], lw=1.25),
        zorder=9,
    )

    ax_bot.set_title(
        f"（b）原指导书归槽参考水面线（表6，{len(ch_rows)}个断面）治理前后水位降幅对比（仅供参考、待复核更新）",
        fontsize=10.6,
        fontweight="bold",
        color=PALETTE["navy"],
        loc="left",
        pad=8,
    )
    ax_bot.set_ylabel("治理后水位降幅（m）", fontsize=9.6, fontweight="bold", color=PALETTE["ink"])
    ax_bot.set_xlabel("河道桩号（从下游起点 HCK0+000 至上游终点 HCK2+313）", fontsize=9.6, fontweight="bold", color=PALETTE["ink"])
    ax_bot.set_ylim(0.0, max_ch_p10_drop + 0.45)
    ax_bot.set_xlim(-55.0, max_chainage + 65.0)
    ax_bot.set_xticks([0.0, 300.0, 600.0, 900.0, 1200.0, 1500.0, 1800.0, 2100.0, max_chainage])
    ax_bot.xaxis.set_major_formatter(ticker.FuncFormatter(_format_chainage))
    ax_bot.tick_params(labelsize=8.5)
    ax_bot.grid(True, axis="y", linestyle="--", linewidth=0.6, color=PALETTE["grid"], alpha=0.8)
    ax_bot.legend(loc="upper right", ncol=2, fontsize=7.8, frameon=True, facecolor="white", edgecolor=PALETTE["grid"], framealpha=0.94)

    for ax in (ax_top, ax_bot):
        for spine in ax.spines.values():
            spine.set_edgecolor(PALETTE["navy"])
            spine.set_linewidth(1.0)

    fig.savefig(output_path, dpi=EXPORT_DPI, facecolor="white")
    plt.close(fig)


def _draw_budget_and_revetment_chart(output_path: Path, validated: dict[str, Any]) -> None:
    """图 3：左子图 838.19 万总概算构成（原指导书参考，待重算）；右子图 4507 m 护岸三型式与左/右岸分段统计。"""
    budget_stats = validated["budget_stats"]
    rev_stats = validated["revetment_stats"]
    budget_items = BUDGET_TABLE["items"]

    spec_land = next(i.total_wan for i in budget_items if i.part_code == "SPEC" and not i.is_subtotal and "占地" in i.name)
    spec_swc = next(i.total_wan for i in budget_items if i.part_code == "SPEC" and not i.is_subtotal and "水土保持" in i.name)
    grand_total = budget_stats["grand_total_wan"]

    fig = plt.figure(figsize=(15.4, 7.8), facecolor="white")
    outer_gs = gridspec.GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.08, 1.05],
        left=0.105,
        right=0.975,
        top=0.818,
        bottom=0.105,
        wspace=0.26,
    )
    ax_budget = fig.add_subplot(outer_gs[0, 0])
    right_gs = gridspec.GridSpecFromSubplotSpec(
        2,
        1,
        subplot_spec=outer_gs[0, 1],
        height_ratios=[1.15, 0.95],
        hspace=0.44,
    )
    ax_rev_type = fig.add_subplot(right_gs[0, 0])
    ax_rev_strip = fig.add_subplot(right_gs[1, 0])

    fig.suptitle(
        f"{PROJECT_META['project_name']}投资概算构成及护岸分段统计图",
        fontsize=15.5,
        fontweight="bold",
        color=PALETTE["navy"],
        y=0.958,
    )
    fig.text(
        0.54,
        0.908,
        (
            f"工程总投资：{grand_total:.2f} 万元（原指导书参考概算，新方案待肖晟昱重算）  |  "
            f"护岸总长：{rev_stats['total_m']:.0f} m（左岸 {rev_stats['left_m']:.0f} m + 右岸 {rev_stats['right_m']:.0f} m，坡比优先1:1且经稳定验算）"
        ),
        ha="center",
        va="center",
        fontsize=9.1,
        color=PALETTE["muted"],
    )

    # 左子图：总概算分部构成横向条形图
    parts = [
        ("第一部分\n建筑工程", budget_stats["part1_wan"], PALETTE["navy"], None),
        ("专项工程\n(占地+水保)", budget_stats["special_wan"], PALETTE["teal"], (spec_land, spec_swc)),
        ("第五部分\n独立费用", budget_stats["part5_wan"], PALETTE["blue"], None),
        ("第四部分\n施工临时工程", budget_stats["part4_wan"], PALETTE["orange"], None),
        ("基本预备费\n（5%）", budget_stats["reserve_wan"], PALETTE["purple"], None),
    ]
    y_pos = list(range(len(parts)))

    for idx, (_label, amount, color, split_vals) in enumerate(parts):
        if split_vals is None:
            ax_budget.barh(idx, amount, height=0.58, color=color, edgecolor="white", linewidth=0.8, zorder=4)
        else:
            land_v, swc_v = split_vals
            ax_budget.barh(idx, land_v, height=0.58, color=color, edgecolor="white", linewidth=0.8, zorder=4)
            ax_budget.barh(idx, swc_v, left=land_v, height=0.58, color="#81E6D9", edgecolor="white", linewidth=0.8, zorder=4)

        pct = amount / grand_total * 100.0
        extra = f"\n（占地 {spec_land:.2f} + 水保 {spec_swc:.2f}）" if split_vals is not None else ""
        ax_budget.text(
            amount + 10.0,
            idx,
            f"{amount:.2f} 万元（{pct:.2f}%）{extra}",
            va="center",
            ha="left",
            fontsize=8.6,
            fontweight="bold" if idx == 0 else "normal",
            color=PALETTE["ink"],
            zorder=5,
        )

    ax_budget.set_yticks(y_pos)
    ax_budget.set_yticklabels([p[0] for p in parts], fontsize=9.0, fontweight="bold", color=PALETTE["ink"])
    ax_budget.invert_yaxis()
    ax_budget.set_xlim(0.0, budget_stats["part1_wan"] * 1.48)
    ax_budget.set_xlabel("投资金额（万元）", fontsize=9.5, fontweight="bold", color=PALETTE["ink"])
    ax_budget.set_title(
        f"（a）总概算分部构成（{grand_total:.2f} 万元 · 原指导书参考概算）",
        fontsize=10.4,
        fontweight="bold",
        color=PALETTE["navy"],
        loc="left",
        pad=10,
    )
    ax_budget.grid(True, axis="x", linestyle="--", linewidth=0.6, color=PALETTE["grid"], alpha=0.8)

    # 概算汇总角注（注明原指导书参考、新方案待肖晟昱重算）
    ax_budget.text(
        0.97,
        0.05,
        (
            f"编制依据：广东2017省编规（{PROJECT_META['budget_standard'].split('《')[0]}）\n"
            f"主体工程合计：{budget_stats['main_wan']:.2f} 万元  |  专项工程：{budget_stats['special_wan']:.2f} 万元\n"
            f"原表建安尾差 {BUDGET_TABLE['rounding_notes']['construction_sum_diff_wan']:+.2f} 万元，总计 {grand_total:.2f} 万元\n"
            "注：838.19 万元为原指导书参考概算，新方案待肖晟昱重算"
        ),
        transform=ax_budget.transAxes,
        ha="right",
        va="bottom",
        fontsize=7.6,
        color=PALETTE["muted"],
        bbox=dict(boxstyle="round,pad=0.35", facecolor=PALETTE["panel_bg"], edgecolor=PALETTE["grid"], lw=0.9),
        zorder=6,
    )

    # 右上子图：护岸三型式长度及左/右岸构成
    form_specs = (
        ("护岸形式一", "双层格宾石笼\n+草皮护坡", PALETTE["blue"]),
        ("护岸形式三", "埋石砼挡墙", PALETTE["amber"]),
        ("护岸形式二", "仿木桩护岸", PALETTE["green"]),
    )
    total_rev_m = rev_stats["total_m"]
    left_by_form = {
        code: sum(s.length_m for s in REVETMENT_TABLE_2 if s.form_code == code and s.bank == "左岸")
        for code, _, _ in form_specs
    }
    right_by_form = {
        code: sum(s.length_m for s in REVETMENT_TABLE_2 if s.form_code == code and s.bank == "右岸")
        for code, _, _ in form_specs
    }

    y_forms = list(range(len(form_specs)))
    left_vals = [left_by_form[c] for c, _, _ in form_specs]
    right_vals = [right_by_form[c] for c, _, _ in form_specs]

    ax_rev_type.barh(y_forms, left_vals, height=0.55, color=PALETTE["navy"], edgecolor="white", lw=0.8, label=f"左岸（合计 {rev_stats['left_m']:.0f} m）", zorder=4)
    ax_rev_type.barh(y_forms, right_vals, left=left_vals, height=0.55, color=PALETTE["teal"], edgecolor="white", lw=0.8, label=f"右岸（合计 {rev_stats['right_m']:.0f} m）", zorder=4)

    for idx, (code, _name, _col) in enumerate(form_specs):
        lv = left_by_form[code]
        rv = right_by_form[code]
        tv = lv + rv
        pct = tv / total_rev_m * 100.0
        if lv >= 600.0:
            ax_rev_type.text(lv / 2.0, idx, f"左 {lv:.0f} m", ha="center", va="center", fontsize=8.2, fontweight="bold", color="white", zorder=5)
        if rv >= 600.0:
            ax_rev_type.text(lv + rv / 2.0, idx, f"右 {rv:.0f} m", ha="center", va="center", fontsize=8.2, fontweight="bold", color="white", zorder=5)

        if lv == 0.0:
            detail = f"右岸 {rv:.0f} m"
        elif rv == 0.0:
            detail = f"左岸 {lv:.0f} m"
        elif lv < 600.0 or rv < 600.0:
            detail = f"左{lv:.0f}/右{rv:.0f} m"
        else:
            detail = ""
        suffix = f"（{pct:.1f}%，{detail}）" if detail else f"（{pct:.1f}%）"
        ax_rev_type.text(tv + 75.0, idx, f"{tv:.0f} m{suffix}", ha="left", va="center", fontsize=8.5, fontweight="bold", color=PALETTE["ink"], zorder=5)

    ax_rev_type.set_yticks(y_forms)
    ax_rev_type.set_yticklabels([name for _, name, _ in form_specs], fontsize=8.8, fontweight="bold", color=PALETTE["ink"])
    ax_rev_type.invert_yaxis()
    ax_rev_type.set_xlim(0.0, rev_stats["gabion_m"] * 1.48)
    ax_rev_type.set_xlabel("护岸工程长度（m）", fontsize=9.0, fontweight="bold", color=PALETTE["ink"])
    ax_rev_type.set_title(
        f"（b）护岸三型式长度及左右岸对比（总长 {total_rev_m:.0f} m，坡比优先1:1经稳定验算）",
        fontsize=9.9,
        fontweight="bold",
        color=PALETTE["navy"],
        loc="left",
        pad=8,
    )
    ax_rev_type.grid(True, axis="x", linestyle="--", linewidth=0.6, color=PALETTE["grid"], alpha=0.8)
    ax_rev_type.legend(loc="lower right", fontsize=8.2, frameon=True, facecolor="white", edgecolor=PALETTE["grid"], framealpha=0.94)

    # 右下子图：沿河桩号左右岸 10 段护岸型式空间分布带
    color_by_form = {code: col for code, _, col in form_specs}
    bank_y = {"左岸": 1.0, "右岸": 0.0}
    bar_height = 0.48

    for seg in REVETMENT_TABLE_2:
        y_center = bank_y[seg.bank]
        width_m = seg.end_m - seg.start_m
        ax_rev_strip.barh(
            y_center,
            width_m,
            left=seg.start_m,
            height=bar_height,
            color=color_by_form[seg.form_code],
            edgecolor="white",
            linewidth=1.0,
            zorder=4,
        )
        if width_m >= 380.0:
            ax_rev_strip.text(
                seg.start_m + width_m / 2.0,
                y_center,
                f"{seg.length_m:.0f} m",
                ha="center",
                va="center",
                fontsize=8.0,
                fontweight="bold",
                color="white",
                zorder=5,
            )

    max_end = max(s.end_m for s in REVETMENT_TABLE_2)
    ax_rev_strip.set_yticks([1.0, 0.0])
    ax_rev_strip.set_yticklabels(
        [f"左岸\n({rev_stats['left_m']:.0f} m)", f"右岸\n({rev_stats['right_m']:.0f} m)"],
        fontsize=8.8,
        fontweight="bold",
        color=PALETTE["ink"],
    )
    ax_rev_strip.set_ylim(-0.52, 1.98)
    ax_rev_strip.set_xlim(0.0, max_end)
    ax_rev_strip.set_xticks([0.0, 500.0, 1000.0, 1500.0, 2000.0, max_end])
    ax_rev_strip.xaxis.set_major_formatter(ticker.FuncFormatter(_format_chainage))
    ax_rev_strip.tick_params(labelsize=8.2)
    ax_rev_strip.set_xlabel(
        f"沿河桩号分布（表2 共{len(REVETMENT_TABLE_2)}段；格宾/仿木桩坡比优先1:1且须经稳定验算达标）",
        fontsize=8.7,
        fontweight="bold",
        color=PALETTE["ink"],
    )
    ax_rev_strip.set_title("（c）左/右岸护岸型式沿程分段布置示意", fontsize=10.2, fontweight="bold", color=PALETTE["navy"], loc="left", pad=8)
    ax_rev_strip.grid(True, axis="x", linestyle="--", linewidth=0.6, color=PALETTE["grid"], alpha=0.8)

    strip_handles = [
        patches.Patch(facecolor=PALETTE["blue"], edgecolor="white", label=f"双层格宾石笼（{rev_stats['gabion_m']:.0f} m）"),
        patches.Patch(facecolor=PALETTE["amber"], edgecolor="white", label=f"埋石砼挡墙（{rev_stats['rubble_concrete_m']:.0f} m）"),
        patches.Patch(facecolor=PALETTE["green"], edgecolor="white", label=f"仿木桩护岸（{rev_stats['imitation_pile_m']:.0f} m）"),
    ]
    ax_rev_strip.legend(
        handles=strip_handles,
        loc="upper center",
        ncol=3,
        fontsize=7.8,
        frameon=True,
        facecolor="white",
        edgecolor=PALETTE["grid"],
        framealpha=0.92,
        columnspacing=0.9,
        handlelength=1.2,
    )

    for ax in (ax_budget, ax_rev_type, ax_rev_strip):
        for spine in ax.spines.values():
            spine.set_edgecolor(PALETTE["navy"])
            spine.set_linewidth(1.0)

    fig.savefig(output_path, dpi=EXPORT_DPI, facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    main()
