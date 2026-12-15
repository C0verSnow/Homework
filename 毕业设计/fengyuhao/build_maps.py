"""从化区城郊街黄场坑治理工程高清地理位置图与配套工程图表生成模块（300 DPI）。

借鉴的开源项目与设计思路：
- matplotlib/matplotlib (https://github.com/matplotlib/matplotlib):
  离线 Agg 后端 300 DPI 矢量出图、GridSpec 复合工程图幅布局、局部等距投影、
  imshow 外部底图叠加与 patheffects 高对比度文字描边。
- ppinard/matplotlib-scalebar (https://github.com/ppinard/matplotlib-scalebar):
  工程比例尺 1/2/5×10^n 自动取整策略与黑白交替分段刻度条绘制范式（纯 matplotlib 实现，零新增依赖）。
- notofonts/noto-cjk (https://github.com/notofonts/noto-cjk):
  Ubuntu 无头环境 Noto Sans/Serif CJK SC 字体探测、TTC 路径扫描注册与负号兼容策略。
"""

from __future__ import annotations

import argparse
import glob
import math
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")  # 必须在导入 pyplot 之前锁定无头后端

import matplotlib.pyplot as plt
from matplotlib import font_manager, gridspec, lines, patches, patheffects, ticker
from PIL import Image

try:
    from project_data import (
        BUDGET_TABLE,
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
    "corridor": "#BEE3F8",
    "bg_tint": "#F7FAFC",
    "teal": "#2C7A7B",
    "green": "#2F855A",
    "amber": "#C05621",
    "orange": "#DD6B20",
    "red": "#C53030",
    "purple": "#6B46C1",
    "brown": "#6B4423",
    "bed_fill": "#EDE3D5",
    "ink": "#1A202C",
    "muted": "#4A5568",
    "grid": "#CBD5E0",
    "panel_bg": "#F8FAFC",
    "village_fill": "#FEEBC8",
    "village_edge": "#C05621",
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
        help="可选外部奥维卫星底图图片路径（存在时自动叠加到底层）",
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


def _text_halo(linewidth: float = 2.6) -> list[patheffects.AbstractPathEffect]:
    return [patheffects.withStroke(linewidth=linewidth, foreground="white")]


def _pick_nice_scale_length_m(target_m: float) -> float:
    """借鉴 matplotlib-scalebar：按 1/2/5×10^n 自动取整比例尺总长。"""
    exponent = math.floor(math.log10(max(target_m, 1.0)))
    base = 10.0**exponent
    candidates = [mult * base for mult in (1.0, 2.0, 5.0, 10.0)]
    return min(candidates, key=lambda c: abs(c - target_m))


def _draw_location_map(output_path: Path, basemap_path: Path | None) -> None:
    """图 1：高清工程地理位置图（主图 + 二级区位图 + 指北针 + 比例尺 + 图例 + 工程图签栏）。"""
    control_points = SURVEY_CONTROL_POINTS["control_points"]
    river_features = SURVEY_CONTROL_POINTS["river_features"]
    feature_by_key = {pt.key: pt for pt in river_features}

    all_lats = [p.lat_wgs84 for p in control_points] + [p.lat_wgs84 for p in river_features]
    all_lons = [p.lon_wgs84 for p in control_points] + [p.lon_wgs84 for p in river_features]
    ref_lat = (min(all_lats) + max(all_lats)) / 2.0
    ref_lon = sum(all_lons) / len(all_lons)

    cp_xy = {
        cp.code: _latlon_to_local_m(cp.lat_wgs84, cp.lon_wgs84, ref_lat, ref_lon)
        for cp in control_points
    }
    feat_xy = {
        ft.key: _latlon_to_local_m(ft.lat_wgs84, ft.lon_wgs84, ref_lat, ref_lon)
        for ft in river_features
    }

    fig = plt.figure(figsize=(15.6, 10.8), facecolor="white")
    outer_gs = gridspec.GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.72, 1.0],
        left=0.065,
        right=0.975,
        top=0.905,
        bottom=0.065,
        wspace=0.055,
    )
    ax_map = fig.add_subplot(outer_gs[0, 0])
    right_gs = gridspec.GridSpecFromSubplotSpec(
        3,
        1,
        subplot_spec=outer_gs[0, 1],
        height_ratios=[1.28, 0.92, 0.96],
        hspace=0.14,
    )
    ax_inset = fig.add_subplot(right_gs[0, 0])
    ax_legend = fig.add_subplot(right_gs[1, 0])
    ax_title_block = fig.add_subplot(right_gs[2, 0])

    # 主图顶标题与外图框
    fig.text(
        0.52,
        0.955,
        f"{PROJECT_META['project_name']}地理位置图",
        ha="center",
        va="center",
        fontsize=17,
        fontweight="bold",
        color=PALETTE["navy"],
    )
    fig.text(
        0.52,
        0.924,
        (
            f"治理范围：HCK0+000～HCK2+313（全长 {PROJECT_META['governed_length_km']:.3f} km）  |  "
            f"承泄河道：{PROJECT_META['receiving_river']}  |  "
            f"坐标系：CGCS2000 / {SURVEY_CONTROL_POINTS['elevation_datum']}"
        ),
        ha="center",
        va="center",
        fontsize=9.5,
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

    x_lim = (-1220.0, 1080.0)
    y_lim = (-1240.0, 1240.0)
    ax_map.set_xlim(*x_lim)
    ax_map.set_ylim(*y_lim)
    ax_map.set_aspect("equal", adjustable="box")

    has_basemap = _overlay_basemap(ax_map, basemap_path, x_lim, y_lim)
    if not has_basemap:
        ax_map.set_facecolor(PALETTE["bg_tint"])

    # 网格与真实经纬度图框刻度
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
    ax_map.tick_params(labelsize=8.2, colors=PALETTE["ink"], length=4)
    ax_map.grid(
        True,
        linestyle="--",
        linewidth=0.6,
        color="white" if has_basemap else PALETTE["grid"],
        alpha=0.55 if has_basemap else 0.85,
        zorder=1,
    )
    for spine in ax_map.spines.values():
        spine.set_edgecolor(PALETTE["navy"])
        spine.set_linewidth(1.3)

    # 绘制承泄河道（白岗水）示意带
    conf_x, conf_y = feat_xy["baigang_confluence"]
    bg_xs = [conf_x - 760.0, conf_x - 320.0, conf_x, conf_x + 360.0, conf_x + 760.0]
    bg_ys = [conf_y - 115.0, conf_y - 45.0, conf_y, conf_y + 38.0, conf_y + 92.0]
    ax_map.plot(bg_xs, bg_ys, color="#90CDF4", linewidth=11.0, solid_capstyle="round", alpha=0.65, zorder=2)
    ax_map.plot(bg_xs, bg_ys, color=PALETTE["blue"], linewidth=2.0, linestyle="-", zorder=3)
    ax_map.annotate(
        "",
        xy=(conf_x - 360.0, conf_y - 52.0),
        xytext=(conf_x - 120.0, conf_y - 16.0),
        arrowprops=dict(arrowstyle="->", color=PALETTE["navy"], lw=1.6),
        zorder=4,
    )
    ax_map.text(
        conf_x + 420.0,
        conf_y - 35.0,
        f"{PROJECT_META['receiving_river']}（承泄河道）",
        fontsize=8.8,
        fontweight="bold",
        color=PALETTE["navy"],
        ha="center",
        va="top",
        path_effects=_text_halo(3.0),
        zorder=8,
    )

    # 河道中心线（剔除右岸村庄面点，按桩号顺序连接）
    channel_features = sorted(
        (ft for ft in river_features if ft.kind != "village"),
        key=lambda ft: ft.chainage_m,
    )
    governed_pts = [feat_xy[ft.key] for ft in channel_features if ft.chainage_m >= 0.0]
    gov_xs = [p[0] for p in governed_pts]
    gov_ys = [p[1] for p in governed_pts]

    # 下游接顺段（白岗水汇入口至治理起点）
    start_x, start_y = feat_xy["start_hck0"]
    ax_map.plot(
        [conf_x, start_x],
        [conf_y, start_y],
        color=PALETTE["blue"],
        linewidth=2.4,
        linestyle="--",
        zorder=3,
    )
    # 治理河段走廊淡底与主河道线
    ax_map.plot(
        gov_xs,
        gov_ys,
        color=PALETTE["corridor"],
        linewidth=15.0,
        solid_capstyle="round",
        alpha=0.55 if not has_basemap else 0.40,
        zorder=2,
    )
    ax_map.plot(
        gov_xs,
        gov_ys,
        color=PALETTE["navy"],
        linewidth=3.0,
        solid_capstyle="round",
        zorder=4,
    )

    # 水流方向箭头（北向南汇入白岗水，避开桥群密集区）
    for idx_a, idx_b in ((10, 9), (8, 7), (1, 0)):
        if idx_a < len(governed_pts) and idx_b >= 0:
            ax_map.annotate(
                "",
                xy=governed_pts[idx_b],
                xytext=governed_pts[idx_a],
                arrowprops=dict(arrowstyle="-|>", color=PALETTE["sky"], lw=1.5, shrinkA=14, shrinkB=14),
                zorder=5,
            )

    # 0+700 右岸村庄防护重点区高亮多边形
    vx, vy = feat_xy["village_0700"]
    village_patch = patches.FancyBboxPatch(
        (vx - 26.0, vy - 72.0),
        118.0,
        144.0,
        boxstyle="round,pad=12.0,rounding_size=20.0",
        facecolor=PALETTE["village_fill"],
        edgecolor=PALETTE["village_edge"],
        linewidth=1.5,
        linestyle="--",
        alpha=0.82,
        zorder=3,
    )
    ax_map.add_patch(village_patch)

    # 绘制各类工程要素点位
    for ft in river_features:
        px, py = feat_xy[ft.key]
        if ft.kind == "endpoint":
            ax_map.scatter(px, py, s=85, c=PALETTE["navy"], edgecolors="white", linewidths=1.4, zorder=7)
        elif ft.kind == "confluence":
            ax_map.scatter(px, py, s=90, marker="o", c=PALETTE["teal"], edgecolors="white", linewidths=1.4, zorder=7)
        elif ft.kind == "bridge_rebuild":
            ax_map.scatter(px, py, s=155, marker="D", c=PALETTE["red"], edgecolors="white", linewidths=1.5, zorder=9)
        elif ft.kind == "bridge":
            ax_map.scatter(px, py, s=68, marker="s", c=PALETTE["amber"], edgecolors="white", linewidths=1.1, zorder=7)
        elif ft.kind == "culvert":
            ax_map.scatter(px, py, s=64, marker="o", c=PALETTE["green"], edgecolors="white", linewidths=1.1, zorder=7)
        elif ft.kind == "village":
            ax_map.scatter(px, py, s=110, marker="h", c=PALETTE["orange"], edgecolors="white", linewidths=1.3, zorder=8)

    # T9~T13 测量控制点（三角标）
    for cp in control_points:
        cx, cy = cp_xy[cp.code]
        ax_map.scatter(cx, cy, s=78, marker="^", c=PALETTE["purple"], edgecolors="white", linewidths=1.1, zorder=8)

    # 严格按纵坐标单调错排的左右双列标注，杜绝文字重叠与指引线交叉
    b3_info = next(b for b in HYDROLOGY_DATA["bridges_table_5"] if "重建" in b.action)
    left_callouts: tuple[tuple[str, float, str, bool], ...] = (
        ("end_hck2313", 1055.0, f"{feature_by_key['end_hck2313'].label}", False),
        ("culvert_4", 810.0, f"拟重建排水涵(4/4) {feature_by_key['culvert_4'].station}", False),
        ("bridge_5", 255.0, f"{feature_by_key['bridge_5'].label}（保留）", False),
        ("bridge_4", 15.0, f"{feature_by_key['bridge_4'].label}（保留）", False),
        (
            "bridge_3",
            -180.0,
            (
                f"【拆除重建】{b3_info.name}/机耕桥（{b3_info.station}）\n"
                f"{PROJECT_META['bridge_rebuild_old_size']} → {PROJECT_META['bridge_rebuild_new_size']}"
            ),
            True,
        ),
        ("bridge_2", -375.0, f"{feature_by_key['bridge_2'].label}（保留）", False),
        ("bridge_1", -535.0, f"{feature_by_key['bridge_1'].label}（保留）", False),
        ("start_hck0", -715.0, f"{feature_by_key['start_hck0'].label}", False),
        ("baigang_confluence", -955.0, f"{feature_by_key['baigang_confluence'].label}", False),
    )

    for key, y_text, text, highlight in left_callouts:
        px, py = feat_xy[key]
        _add_map_callout(
            ax_map,
            xy=(px, py),
            xytext=(-290.0, y_text),
            text=text,
            ha="right",
            edge_color=PALETTE["red"] if highlight else PALETTE["grid"],
            face_color="#FFF5F5" if highlight else "white",
            text_color=PALETTE["red"] if highlight else PALETTE["ink"],
            bold=highlight,
        )

    cp_by_code = {cp.code: cp for cp in control_points}
    right_callouts: tuple[tuple[tuple[float, float], float, str, bool], ...] = (
        (cp_xy["T13"], 1055.0, f"控制点 T13（H={cp_by_code['T13'].elev_m:.3f} m）", False),
        (cp_xy["T12"], 680.0, f"控制点 T12（H={cp_by_code['T12'].elev_m:.3f} m）", False),
        (feat_xy["culvert_3"], 490.0, f"拟重建排水涵(3/4) {feature_by_key['culvert_3'].station}", False),
        (cp_xy["T11"], 240.0, f"控制点 T11（H={cp_by_code['T11'].elev_m:.3f} m）", False),
        (feat_xy["culvert_2"], 40.0, f"拟重建排水涵(2/4) {feature_by_key['culvert_2'].station}", False),
        (
            feat_xy["village_0700"],
            -150.0,
            f"{feature_by_key['village_0700'].label}\n5年一遇（P=20%）设防重点段",
            True,
        ),
        (cp_xy["T10"], -345.0, f"控制点 T10（H={cp_by_code['T10'].elev_m:.3f} m）", False),
        (feat_xy["culvert_1"], -505.0, f"拟重建排水涵(1/4) {feature_by_key['culvert_1'].station}", False),
        (cp_xy["T9"], -685.0, f"控制点 T9（H={cp_by_code['T9'].elev_m:.3f} m）", False),
    )

    for xy, y_text, text, highlight in right_callouts:
        _add_map_callout(
            ax_map,
            xy=xy,
            xytext=(210.0, y_text),
            text=text,
            ha="left",
            edge_color=PALETTE["village_edge"] if highlight else PALETTE["grid"],
            face_color="#FFFAF0" if highlight else "white",
            text_color=PALETTE["amber"] if highlight else PALETTE["ink"],
            bold=highlight,
        )

    # 指北针与黑白分段工程比例尺
    _draw_north_arrow(ax_map, center_x=-1055.0, base_y=945.0, height_m=215.0)
    scale_len_m = _pick_nice_scale_length_m((x_lim[1] - x_lim[0]) * 0.22)
    _draw_scalebar(ax_map, origin_x=-1145.0, origin_y=-1145.0, total_m=scale_len_m)

    # 右侧栏：二级区位图、规范图例、标准工程图签栏
    _draw_regional_inset(ax_inset)
    _draw_location_legend(ax_legend, control_points, river_features)
    _draw_title_block(ax_title_block, scale_len_m)

    fig.savefig(output_path, dpi=EXPORT_DPI, facecolor="white")
    plt.close(fig)


def _overlay_basemap(
    ax: plt.Axes,
    basemap_path: Path | None,
    x_lim: tuple[float, float],
    y_lim: tuple[float, float],
) -> bool:
    if basemap_path is None or not basemap_path.is_file():
        return False
    with Image.open(basemap_path) as img:
        rgba = img.convert("RGBA")
        ax.imshow(
            rgba,
            extent=(x_lim[0], x_lim[1], y_lim[0], y_lim[1]),
            origin="upper",
            alpha=0.88,
            zorder=0,
        )
    return True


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
) -> None:
    ax.annotate(
        text,
        xy=xy,
        xytext=xytext,
        ha=ha,
        va="center",
        fontsize=8.0 if not bold else 8.2,
        fontweight="bold" if bold else "normal",
        color=text_color,
        bbox=dict(
            boxstyle="round,pad=0.28",
            facecolor=face_color,
            edgecolor=edge_color,
            linewidth=1.15 if bold else 0.75,
            alpha=0.94,
        ),
        arrowprops=dict(
            arrowstyle="-",
            color=edge_color if bold else PALETTE["muted"],
            lw=1.15 if bold else 0.8,
            shrinkA=2,
            shrinkB=4,
        ),
        zorder=10 if bold else 9,
    )


def _draw_north_arrow(
    ax: plt.Axes, center_x: float, base_y: float, height_m: float
) -> None:
    half_w = height_m * 0.24
    tip_y = base_y + height_m
    notch_y = base_y + height_m * 0.28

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
        tip_y + height_m * 0.12,
        "N",
        ha="center",
        va="bottom",
        fontsize=12,
        fontweight="bold",
        color=PALETTE["navy"],
        path_effects=_text_halo(2.8),
        zorder=12,
    )


def _draw_scalebar(
    ax: plt.Axes, origin_x: float, origin_y: float, total_m: float
) -> None:
    seg_count = 4
    seg_w = total_m / seg_count
    bar_h = 28.0

    bg_pad_x = 45.0
    bg_box = patches.FancyBboxPatch(
        (origin_x - bg_pad_x, origin_y - 52.0),
        total_m + bg_pad_x * 2.0,
        bar_h + 115.0,
        boxstyle="round,pad=4.0,rounding_size=14.0",
        facecolor="white",
        edgecolor=PALETTE["navy"],
        linewidth=0.9,
        alpha=0.93,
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
            origin_y - 12.0,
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
        origin_y + bar_h + 16.0,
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
    ax.text(113.15, 23.33, "广州市\n（示意轮廓）", fontsize=7.6, color=PALETTE["muted"], ha="center", zorder=3)
    ax.text(113.84, 23.73, "从化区", fontsize=8.0, fontweight="bold", color=PALETTE["blue"], ha="center", zorder=3)

    # 相对方位连线：广州中心 → 从化街口 → 城郊街道 → 黄场坑
    route_lons = [gz_lon, jk_lon, cj_lon, hck_lon]
    route_lats = [gz_lat, jk_lat, cj_lat, hck_lat]
    ax.plot(route_lons, route_lats, color=PALETTE["navy"], linestyle="--", linewidth=1.25, zorder=4)

    ax.scatter([gz_lon], [gz_lat], s=50, marker="s", c=PALETTE["navy"], edgecolors="white", linewidths=0.9, zorder=6)
    ax.scatter([jk_lon], [jk_lat], s=44, marker="o", c=PALETTE["blue"], edgecolors="white", linewidths=0.9, zorder=6)
    ax.scatter([cj_lon], [cj_lat], s=44, marker="o", c=PALETTE["teal"], edgecolors="white", linewidths=0.9, zorder=6)
    ax.scatter([hck_lon], [hck_lat], s=140, marker="*", c=PALETTE["red"], edgecolors="white", linewidths=0.8, zorder=7)

    # 四个节点标签分置四象限，杜绝重叠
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
            fontsize=8.0 if not bold else 8.6,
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

    ax.set_title("区域位置示意图（广州→从化→城郊→工程区）", fontsize=9.6, fontweight="bold", color=PALETTE["navy"], pad=6)
    ax.set_xticks([113.0, 113.5, 114.0])
    ax.set_yticks([23.0, 23.5, 23.9])
    ax.xaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:.1f}°E"))
    ax.yaxis.set_major_formatter(ticker.FuncFormatter(lambda v, _: f"{v:.1f}°N"))
    ax.tick_params(labelsize=7.5, colors=PALETTE["muted"], length=3)
    for spine in ax.spines.values():
        spine.set_edgecolor(PALETTE["navy"])
        spine.set_linewidth(1.2)


def _draw_location_legend(
    ax: plt.Axes,
    control_points: tuple[Any, ...],
    river_features: tuple[Any, ...],
) -> None:
    """中右面板：工程图例框。"""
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
            (0.0, 0.84),
            1.0,
            0.16,
            facecolor=PALETTE["navy"],
            edgecolor=PALETTE["navy"],
            linewidth=1.0,
        )
    )
    ax.text(0.5, 0.92, "图    例", ha="center", va="center", fontsize=10.2, fontweight="bold", color="white")

    keep_bridge_count = sum(1 for ft in river_features if ft.kind == "bridge")
    cp_range = f"{control_points[0].code}～{control_points[-1].code}"
    handles = [
        lines.Line2D([], [], color=PALETTE["navy"], lw=3.0, label=f"治理河段（{PROJECT_META['governed_length_km']:.3f} km）"),
        lines.Line2D([], [], color=PALETTE["blue"], lw=2.2, ls="--", label=f"下游接顺段（至{PROJECT_META['receiving_river']}）"),
        lines.Line2D([], [], color="#90CDF4", lw=6.0, label=f"承泄河道（{PROJECT_META['receiving_river']}）"),
        patches.Patch(facecolor=PALETTE["village_fill"], edgecolor=PALETTE["village_edge"], ls="--", lw=1.2, label="0+700 村庄防洪重点段"),
        lines.Line2D([], [], color="none", marker="D", markersize=8.5, markerfacecolor=PALETTE["red"], markeredgecolor="white", label=f"拟拆除重建桥（{PROJECT_META['bridge_rebuild_count']}座）"),
        lines.Line2D([], [], color="none", marker="s", markersize=7.0, markerfacecolor=PALETTE["amber"], markeredgecolor="white", label=f"现状保留跨河桥梁（{keep_bridge_count}座）"),
        lines.Line2D([], [], color="none", marker="o", markersize=7.0, markerfacecolor=PALETTE["green"], markeredgecolor="white", label=f"拟重建排水涵（{PROJECT_META['culvert_rebuild_count']}座示意）"),
        lines.Line2D([], [], color="none", marker="^", markersize=7.5, markerfacecolor=PALETTE["purple"], markeredgecolor="white", label=f"测量控制点（{cp_range}）"),
    ]
    ax.legend(
        handles=handles,
        loc="center",
        bbox_to_anchor=(0.5, 0.42),
        ncol=2,
        frameon=False,
        fontsize=8.2,
        columnspacing=0.9,
        handlelength=1.8,
        handletextpad=0.5,
        labelspacing=0.85,
    )


def _draw_title_block(ax: plt.Axes, scale_len_m: float) -> None:
    """右下角规范水利工程图签栏。"""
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
            (0.0, 0.82),
            1.0,
            0.18,
            facecolor=PALETTE["navy"],
            edgecolor=PALETTE["navy"],
            linewidth=1.0,
        )
    )
    ax.text(
        0.5,
        0.91,
        f"{STUDENT_INFO.school} · {STUDENT_INFO.college}",
        ha="center",
        va="center",
        fontsize=8.8,
        fontweight="bold",
        color="white",
    )

    base_scale = SURVEY_CONTROL_POINTS["map_scale"].split("（")[0]
    rows: tuple[tuple[str, str], ...] = (
        ("工程名称", PROJECT_META["project_name"]),
        ("图    名", "黄场坑治理工程地理位置图（图号：01）"),
        ("平面基准", f"CGCS2000（{SURVEY_CONTROL_POINTS['coordinate_system'].split('（', 1)[1]}"),
        ("高程基准", SURVEY_CONTROL_POINTS["elevation_datum"]),
        ("比例/范围", f"图示比例尺（0～{int(round(scale_len_m))} m）；原地形图{base_scale}"),
        ("制    图", f"{STUDENT_INFO.name}（学号 {STUDENT_INFO.student_id}）"),
        ("专业班级", f"{STUDENT_INFO.major} / {STUDENT_INFO.class_name}"),
        ("设计阶段", f"初步设计（毕业设计）  |  日期：{PROJECT_META['report_date']}"),
    )
    n_rows = len(rows)
    row_h = 0.82 / n_rows
    split_x = 0.25

    ax.plot([split_x, split_x], [0.0, 0.82], color=PALETTE["navy"], linewidth=0.9)
    for idx, (label, value) in enumerate(rows):
        y_top = 0.82 - idx * row_h
        y_mid = y_top - row_h / 2.0
        if idx > 0:
            ax.plot([0.0, 1.0], [y_top, y_top], color=PALETTE["grid"], linewidth=0.8)
        ax.text(
            split_x / 2.0,
            y_mid,
            label,
            ha="center",
            va="center",
            fontsize=8.1,
            fontweight="bold",
            color=PALETTE["navy"],
        )
        ax.text(
            split_x + 0.025,
            y_mid,
            value,
            ha="left",
            va="center",
            fontsize=7.9,
            color=PALETTE["ink"],
        )


def _draw_waterline_chart(output_path: Path) -> None:
    """图 2：治理前后水面线对比图（上：漫滩主口径表7；下：归槽对照表6降幅）。"""
    fp_rows = HYDROLOGY_DATA["waterline_floodplain_table_7"]
    ch_rows = HYDROLOGY_DATA["waterline_channel_table_6"]
    summary = HYDROLOGY_DATA["waterline_summary"]
    b3 = next(b for b in HYDROLOGY_DATA["bridges_table_5"] if "重建" in b.action)

    fp_x = [r.chainage_m for r in fp_rows]
    ch_x = [r.chainage_m for r in ch_rows]
    max_chainage = max(fp_x)

    fig, (ax_top, ax_bot) = plt.subplots(
        2,
        1,
        figsize=(14.5, 9.8),
        sharex=True,
        gridspec_kw={"height_ratios": [1.38, 1.0], "hspace": 0.14},
        facecolor="white",
    )
    fig.subplots_adjust(left=0.075, right=0.965, top=0.905, bottom=0.09)

    fig.suptitle(
        f"{PROJECT_META['project_name']}治理前后水面线及水位降幅对比图",
        fontsize=15.5,
        fontweight="bold",
        color=PALETTE["navy"],
        y=0.962,
    )
    fig.text(
        0.52,
        0.924,
        (
            f"设计洪水采{PROJECT_META['flood_method_adopted']}  |  "
            f"河道综合糙率：{HYDROLOGY_DATA['roughness_before']:.3f} → {HYDROLOGY_DATA['roughness_after']:.3f}  |  "
            f"高程基准：{SURVEY_CONTROL_POINTS['elevation_datum']}"
        ),
        ha="center",
        va="center",
        fontsize=9.3,
        color=PALETTE["muted"],
    )

    # 上子图：漫滩水面线（主口径，表 7）
    p10_ex = [r.p10_existing_m for r in fp_rows]
    p10_ds = [r.p10_design_m for r in fp_rows]
    p20_ex = [r.p20_existing_m for r in fp_rows]
    p20_ds = [r.p20_design_m for r in fp_rows]
    bed_ex = [r.existing_bed_m for r in fp_rows]
    bed_ds = [r.design_bed_m for r in fp_rows]

    y_min_top = math.floor(min(bed_ds) * 2.0) / 2.0 - 0.5
    y_max_top = math.ceil(max(p10_ex) * 2.0) / 2.0 + 1.2

    ax_top.fill_between(fp_x, y_min_top, bed_ds, color=PALETTE["bed_fill"], alpha=0.65, zorder=1)
    ax_top.fill_between(fp_x, p20_ds, p20_ex, color=PALETTE["corridor"], alpha=0.38, zorder=2, label="P=20% 治理水位降幅区间")
    ax_top.plot(fp_x, p10_ex, color=PALETTE["red"], lw=1.6, ls="--", alpha=0.85, zorder=4, label="P=10% 现状水面线（表7）")
    ax_top.plot(fp_x, p10_ds, color=PALETTE["orange"], lw=1.9, ls="-", zorder=5, label="P=10% 设计水面线（表7）")
    ax_top.plot(fp_x, p20_ex, color=PALETTE["blue"], lw=1.8, ls="--", zorder=5, label="P=20% 现状水面线（表7）")
    ax_top.plot(fp_x, p20_ds, color=PALETTE["navy"], lw=2.3, marker="o", markersize=3.5, zorder=6, label="P=20% 设计水面线（表7）")
    ax_top.plot(fp_x, bed_ex, color=PALETTE["brown"], lw=1.4, ls=":", zorder=4, label="现状河底高程")
    ax_top.plot(fp_x, bed_ds, color=PALETTE["brown"], lw=1.8, ls="-", zorder=5, label="设计河底高程")

    # 桥 3 卡口参考线
    ax_top.axvline(b3.chainage_m, color=PALETTE["red"], ls=":", lw=1.2, alpha=0.75, zorder=3)

    # 重点标注 HCK0+700 村庄段防洪达标余量
    village_row = min(fp_rows, key=lambda r: abs(r.chainage_m - 700.0))
    house_min = summary["village_house_ground_min_m"]
    house_max = summary["village_house_ground_max_m"]
    village_design = summary["village_floodplain_p20_design_m"]
    freeboard = summary["village_freeboard_min_m"]

    ax_top.scatter(
        [village_row.chainage_m],
        [house_min],
        s=75,
        marker="s",
        c=PALETTE["green"],
        edgecolors="white",
        linewidths=1.2,
        zorder=8,
    )
    ax_top.scatter(
        [village_row.chainage_m],
        [village_design],
        s=75,
        marker="o",
        c=PALETTE["navy"],
        edgecolors="white",
        linewidths=1.2,
        zorder=8,
    )
    ax_top.annotate(
        (
            f"HCK0+700 村庄防护重点段（5年一遇达标）\n"
            f"房屋地面：{house_min:.2f}～{house_max:.2f} m\n"
            f"P=20% 设计水位：{village_design:.2f} m（安全余量 {freeboard:.2f} m）"
        ),
        xy=(village_row.chainage_m, house_min),
        xytext=(village_row.chainage_m + 115.0, y_max_top - 3.5),
        ha="left",
        va="center",
        fontsize=8.6,
        fontweight="bold",
        color=PALETTE["green"],
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#F0FFF4", edgecolor=PALETTE["green"], lw=1.15, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=PALETTE["green"], lw=1.3, connectionstyle="arc3,rad=-0.12"),
        zorder=9,
    )

    # 漫滩 P=20% 最大降幅与均降标注
    max_fp_row = max(fp_rows, key=lambda r: r.p20_drop_m)
    ax_top.annotate(
        (
            f"漫滩 P=20% 水位降幅统计（主口径）\n"
            f"全段均值：{summary['floodplain_p20_avg_drop_m']:.2f} m\n"
            f"最大降幅：{summary['floodplain_p20_max_drop_m']:.2f} m（{max_fp_row.station}）"
        ),
        xy=(max_fp_row.chainage_m, max_fp_row.p20_existing_m),
        xytext=(max_chainage - 860.0, y_max_top - 1.35),
        ha="left",
        va="center",
        fontsize=8.5,
        color=PALETTE["navy"],
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#EBF8FF", edgecolor=PALETTE["blue"], lw=1.0, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=PALETTE["blue"], lw=1.2, connectionstyle="arc3,rad=-0.08"),
        zorder=9,
    )

    ax_top.set_title("（a）漫滩水面线（主口径，指导书表7）治理前后纵剖面对比", fontsize=11.0, fontweight="bold", color=PALETTE["navy"], loc="left", pad=8)
    ax_top.set_ylabel("高程（m，1985国家高程基准）", fontsize=9.8, fontweight="bold", color=PALETTE["ink"])
    ax_top.set_ylim(y_min_top, y_max_top)
    ax_top.grid(True, linestyle="--", linewidth=0.6, color=PALETTE["grid"], alpha=0.8)
    ax_top.legend(loc="upper left", ncol=2, fontsize=8.1, frameon=True, facecolor="white", edgecolor=PALETTE["grid"], framealpha=0.94)

    # 下子图：归槽水面线（对照口径，表 6）24 桩号水位降幅分组柱状图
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
        label="归槽 P=20% 水位降幅（表6）",
        zorder=4,
    )
    ax_bot.bar(
        [x + bar_w / 2.0 for x in ch_x],
        p10_drops,
        width=bar_w,
        color=PALETTE["orange"],
        edgecolor="white",
        linewidth=0.5,
        label="归槽 P=10% 水位降幅（表6）",
        zorder=4,
    )

    avg_p20 = summary["channel_p20_avg_drop_m"]
    avg_p10 = summary["channel_p10_avg_drop_m"]
    max_ch_drop = summary["channel_max_drop_m"]
    ax_bot.axhline(avg_p20, color=PALETTE["navy"], ls="--", lw=1.3, zorder=5, label=f"P=20% 平均降幅（{avg_p20:.2f} m）")
    ax_bot.axhline(avg_p10, color=PALETTE["red"], ls="-.", lw=1.2, zorder=5, label=f"P=10% 平均降幅（{avg_p10:.2f} m）")
    ax_bot.axvline(b3.chainage_m, color=PALETTE["red"], ls=":", lw=1.3, alpha=0.8, zorder=3)

    peak_row = max(ch_rows, key=lambda r: r.p10_drop_m)
    ax_bot.annotate(
        (
            f"桥3扩孔卡口效应（{b3.station}）\n"
            f"壅水由 {b3.p20_existing_m:.2f}/{b3.p10_existing_m:.2f} m 降至 {b3.p20_design_m:.2f}/{b3.p10_design_m:.2f} m\n"
            f"{peak_row.station} 降幅达 {peak_row.p20_drop_m:.2f} m（P=20%）/ 最大 {max_ch_drop:.2f} m（P=10%）"
        ),
        xy=(peak_row.chainage_m + bar_w / 2.0, peak_row.p10_drop_m),
        xytext=(peak_row.chainage_m + 185.0, max_ch_drop + 0.15),
        ha="left",
        va="center",
        fontsize=8.4,
        fontweight="bold",
        color=PALETTE["red"],
        bbox=dict(boxstyle="round,pad=0.35", facecolor="#FFF5F5", edgecolor=PALETTE["red"], lw=1.1, alpha=0.95),
        arrowprops=dict(arrowstyle="->", color=PALETTE["red"], lw=1.25),
        zorder=9,
    )

    ax_bot.set_title(f"（b）归槽水面线（对照口径，指导书表6）{len(ch_rows)}个断面治理前后水位降幅对比", fontsize=11.0, fontweight="bold", color=PALETTE["navy"], loc="left", pad=8)
    ax_bot.set_ylabel("治理后水位降幅（m）", fontsize=9.8, fontweight="bold", color=PALETTE["ink"])
    ax_bot.set_xlabel("河道桩号（从下游起点 HCK0+000 至上游终点 HCK2+313）", fontsize=9.8, fontweight="bold", color=PALETTE["ink"])
    ax_bot.set_ylim(0.0, max_ch_drop + 0.42)
    ax_bot.set_xlim(-55.0, max_chainage + 65.0)
    ax_bot.set_xticks([0.0, 300.0, 600.0, 900.0, 1200.0, 1500.0, 1800.0, 2100.0, max_chainage])
    ax_bot.xaxis.set_major_formatter(ticker.FuncFormatter(_format_chainage))
    ax_bot.tick_params(labelsize=8.6)
    ax_bot.grid(True, axis="y", linestyle="--", linewidth=0.6, color=PALETTE["grid"], alpha=0.8)
    ax_bot.legend(loc="upper right", ncol=2, fontsize=8.0, frameon=True, facecolor="white", edgecolor=PALETTE["grid"], framealpha=0.94)

    for ax in (ax_top, ax_bot):
        for spine in ax.spines.values():
            spine.set_edgecolor(PALETTE["navy"])
            spine.set_linewidth(1.0)

    fig.savefig(output_path, dpi=EXPORT_DPI, facecolor="white")
    plt.close(fig)


def _draw_budget_and_revetment_chart(output_path: Path, validated: dict[str, Any]) -> None:
    """图 3：左子图 838.19 万总概算构成；右子图 4507 m 护岸三型式与左/右岸分段统计。"""
    budget_stats = validated["budget_stats"]
    rev_stats = validated["revetment_stats"]
    budget_items = BUDGET_TABLE["items"]

    spec_land = next(i.total_wan for i in budget_items if i.part_code == "SPEC" and not i.is_subtotal and "占地" in i.name)
    spec_swc = next(i.total_wan for i in budget_items if i.part_code == "SPEC" and not i.is_subtotal and "水土保持" in i.name)
    grand_total = budget_stats["grand_total_wan"]

    fig = plt.figure(figsize=(15.4, 7.6), facecolor="white")
    outer_gs = gridspec.GridSpec(
        1,
        2,
        figure=fig,
        width_ratios=[1.08, 1.05],
        left=0.105,
        right=0.975,
        top=0.865,
        bottom=0.105,
        wspace=0.26,
    )
    ax_budget = fig.add_subplot(outer_gs[0, 0])
    right_gs = gridspec.GridSpecFromSubplotSpec(
        2,
        1,
        subplot_spec=outer_gs[0, 1],
        height_ratios=[1.15, 0.95],
        hspace=0.42,
    )
    ax_rev_type = fig.add_subplot(right_gs[0, 0])
    ax_rev_strip = fig.add_subplot(right_gs[1, 0])

    fig.suptitle(
        f"{PROJECT_META['project_name']}投资概算构成及护岸分段统计图",
        fontsize=15.5,
        fontweight="bold",
        color=PALETTE["navy"],
        y=0.955,
    )
    fig.text(
        0.54,
        0.905,
        (
            f"工程总投资：{grand_total:.2f} 万元（广东2017省编规）  |  "
            f"护岸总长：{rev_stats['total_m']:.0f} m（左岸 {rev_stats['left_m']:.0f} m + 右岸 {rev_stats['right_m']:.0f} m）"
        ),
        ha="center",
        va="center",
        fontsize=9.4,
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
        f"（a）总概算分部构成（总投资 {grand_total:.2f} 万元 · 广东2017省编规）",
        fontsize=10.5,
        fontweight="bold",
        color=PALETTE["navy"],
        loc="left",
        pad=10,
    )
    ax_budget.grid(True, axis="x", linestyle="--", linewidth=0.6, color=PALETTE["grid"], alpha=0.8)

    # 概算汇总角注
    ax_budget.text(
        0.97,
        0.06,
        (
            f"编制依据：广东2017省编规（{PROJECT_META['budget_standard'].split('《')[0]}）\n"
            f"主体工程合计：{budget_stats['main_wan']:.2f} 万元  |  专项工程：{budget_stats['special_wan']:.2f} 万元\n"
            f"注：原表建安四舍五入尾差 {BUDGET_TABLE['rounding_notes']['construction_sum_diff_wan']:+.2f} 万元，总计 {grand_total:.2f} 万元"
        ),
        transform=ax_budget.transAxes,
        ha="right",
        va="bottom",
        fontsize=7.8,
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
    ax_rev_type.set_title(f"（b）护岸三型式长度及左右岸对比（总长 {total_rev_m:.0f} m）", fontsize=10.5, fontweight="bold", color=PALETTE["navy"], loc="left", pad=8)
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
    ax_rev_strip.set_xlabel(f"沿河桩号分布（指导书表2 共{len(REVETMENT_TABLE_2)}个护岸分段）", fontsize=9.0, fontweight="bold", color=PALETTE["ink"])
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
