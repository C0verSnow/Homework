"""从化区城郊街黄场坑治理工程毕业设计答辩汇报 PPT 生成脚本（16:9，22 页）。

开源设计借鉴记录：
- scanny/python-pptx (https://github.com/scanny/python-pptx, MIT)：原生 OOXML 演示文稿构建与底层 DrawingML 字体绑定。
- likaku/Mck-ppt-design-skill (https://github.com/likaku/Mck-ppt-design-skill, Apache-2.0)：内容与底栏间距 ≥0.15 in、动态栏宽计算及边界防溢出几何护栏。
- zouchenzhen/thesis-defense-pptx-skill (https://github.com/zouchenzhen/thesis-defense-pptx-skill, Apache-2.0)：中文毕业设计答辩章节叙事结构、逐页导出与防重叠质检思路。
"""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Any

from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

try:
    from project_data import (
        BUDGET_TABLE,
        DISCREPANCIES,
        DREDGING_SCHEME_META,
        DREDGING_TABLE_1,
        FORMATTING_SPEC,
        GANTT_SCHEDULE,
        GEOLOGY_DATA,
        HYDROLOGY_DATA,
        OUTPUT_DIR,
        OUTPUT_FILES,
        PROJECT_META,
        REVETMENT_TABLE_2,
        STUDENT_INFO,
        SURVEY_CONTROL_POINTS,
        TEAM_INTERFACES,
        validate_project_data,
    )
except ImportError:
    from .project_data import (
        BUDGET_TABLE,
        DISCREPANCIES,
        DREDGING_SCHEME_META,
        DREDGING_TABLE_1,
        FORMATTING_SPEC,
        GANTT_SCHEDULE,
        GEOLOGY_DATA,
        HYDROLOGY_DATA,
        OUTPUT_DIR,
        OUTPUT_FILES,
        PROJECT_META,
        REVETMENT_TABLE_2,
        STUDENT_INFO,
        SURVEY_CONTROL_POINTS,
        TEAM_INTERFACES,
        validate_project_data,
    )

A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"

# 16:9 画布与几何防溢出护栏常量（单位：英寸）
SLIDE_W = 13.333
SLIDE_H = 7.5
MARGIN_X = 0.55
CONTENT_W = SLIDE_W - 2 * MARGIN_X
CONTENT_TOP = 1.25
CONTENT_BOTTOM_MAX = 6.85
FOOTER_LINE_Y = 7.00
FOOTER_TEXT_Y = 7.04
TOTAL_SLIDES = 22

# 水利工程专业色板
PRIMARY = "0F3D5E"
SECONDARY = "1F7A8C"
ACCENT = "D96B27"
CARD_BG = "F4F7FA"
TEXT_DARK = "1F2933"
TEXT_MUTED = "52606D"
BORDER_LIGHT = "CBD2D9"
WHITE = "FFFFFF"
SUCCESS = "2E7D32"
SOFT_BLUE = "E6F2F5"
WARN_BG = "FFF4EC"

EA_TITLE_FONT = "SimHei"
EA_BODY_FONT = "SimSun"
LATIN_FONT = "Arial"


def build_pptx(output_dir: Path | None = None) -> Path:
    """按统一数据契约生成 22 页 16:9 答辩汇报 PPTX 并返回输出路径。"""
    stats = validate_project_data()
    out_dir = Path(output_dir) if output_dir is not None else OUTPUT_DIR
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / OUTPUT_FILES["defense_pptx"].filename

    prs = Presentation()
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)

    builders = (
        lambda s: _slide_01_cover(s),
        lambda s: _slide_02_outline_and_team(s),
        lambda s: _slide_03_background_necessity(s),
        lambda s: _slide_04_location_map(s, out_dir),
        lambda s: _slide_05_tasks_standards(s),
        lambda s: _slide_06_scale_kpis(s, stats),
        lambda s: _slide_07_hydrology_flood(s, stats),
        lambda s: _slide_08_waterline_check(s, out_dir),
        lambda s: _slide_09_geology_params(s),
        lambda s: _slide_10_dredging_scale(s),
        lambda s: _slide_11_revetment_layout(s, stats),
        lambda s: _slide_12_bridges_culverts(s),
        lambda s: _slide_13_placeholder_cross_sections(s),
        lambda s: _slide_14_placeholder_stability(s),
        lambda s: _slide_15_construction_org(s),
        lambda s: _slide_16_management_env_water(s),
        lambda s: _slide_17_budget_analysis(s, out_dir, stats),
        lambda s: _slide_18_discrepancy_ledger(s),
        lambda s: _slide_19_schedule_and_qa(s),
        lambda s: _slide_20_conclusions_benefits(s, stats),
        lambda s: _slide_21_pending_and_next_steps(s),
        lambda s: _slide_22_acknowledgement(s),
    )

    blank_layout = prs.slide_layouts[6]
    for idx, builder in enumerate(builders, start=1):
        slide = prs.slides.add_slide(blank_layout)
        builder(slide)
        if 1 < idx < TOTAL_SLIDES:
            _add_footer(slide, idx)

    prs.save(str(out_path))
    return out_path


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="生成黄场坑治理工程毕业设计答辩汇报 PPTX")
    parser.add_argument("--output-dir", type=Path, default=None, help="自定义输出目录（默认 project_data.OUTPUT_DIR）")
    args = parser.parse_args(argv)
    out_path = build_pptx(output_dir=args.output_dir)
    print(f"已生成答辩 PPTX：{out_path}")


# ---------------------------------------------------------------------------
# 22 页幻灯片构建函数
# ---------------------------------------------------------------------------

def _slide_01_cover(slide) -> None:
    _add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, fill_hex=PRIMARY)
    _add_rect(slide, 0, 0, 0.38, SLIDE_H, fill_hex=ACCENT)
    _add_rect(slide, 0.38, 0, 0.14, SLIDE_H, fill_hex=SECONDARY)
    _add_rect(slide, 0.95, 0.72, 11.75, 6.05, fill_hex=WHITE)
    _add_rect(slide, 0.95, 0.72, 11.75, 0.14, fill_hex=SECONDARY)

    _add_textbox(
        slide, 1.40, 1.12, 10.85, 0.48,
        f"{STUDENT_INFO.school} · {STUDENT_INFO.college} · {STUDENT_INFO.graduation_year}毕业设计答辩",
        size_pt=16, bold=True, color_hex=SECONDARY, ea_font=EA_TITLE_FONT,
    )
    _add_textbox(
        slide, 1.40, 1.78, 10.85, 1.35,
        f"{PROJECT_META['project_name']}\n初步设计报告编制答辩汇报",
        size_pt=32, bold=True, color_hex=PRIMARY, ea_font=EA_TITLE_FONT,
    )
    _add_textbox(
        slide, 1.40, 3.30, 10.85, 0.50,
        f"河道治理 {PROJECT_META['governed_length_km']:.3f} km（13断面清疏 {PROJECT_META['dredging_depth_range_m']}）  |  "
        f"生态护岸 {PROJECT_META['revetment_total_km']:.3f} km（优先1:1）  |  参考概算 {PROJECT_META['total_investment_wan']:.2f} 万元",
        size_pt=14.5, bold=True, color_hex=ACCENT, ea_font=EA_TITLE_FONT,
    )
    _add_rect(slide, 1.40, 3.96, 10.85, 0.03, fill_hex=BORDER_LIGHT)

    info_lines = [
        f"汇 报 人：{STUDENT_INFO.name}（学号 {STUDENT_INFO.student_id}）",
        f"专业班级：{STUDENT_INFO.major}  {STUDENT_INFO.class_name}（{STUDENT_INFO.role}）",
        f"指导教师：{STUDENT_INFO.advisor_name}　　　答辩日期：{PROJECT_META['report_date']}",
    ]
    _add_bullets(slide, 1.40, 4.22, 10.85, 2.15, info_lines, size_pt=16, bullet="", space_after_pt=12, color_hex=TEXT_DARK)


def _slide_02_outline_and_team(slide) -> None:
    _add_header(slide, "01 总体概览", "汇报提纲与 7 人项目组分工矩阵")
    gap = 0.30
    left_w = 4.10
    right_w = CONTENT_W - left_w - gap

    _add_card(slide, MARGIN_X, CONTENT_TOP, left_w, 5.55, title="五大汇报模块（共 22 页）", border_hex=PRIMARY)
    outline_items = [
        "一、工程背景、地理位置与任务规模（P3–P6）",
        "二、水文推理法、水面线复核与地质（P7–P9）",
        "三、13断面清疏、1:1护岸与桥涵布置（P10–P12）",
        "四、队友专题占位、施工管理与参考概算（P13–P17）",
        "五、9处差异台账、6周协同、结论与配合（P18–P22）",
    ]
    _add_bullets(slide, MARGIN_X + 0.18, CONTENT_TOP + 0.62, left_w - 0.36, 4.75, outline_items, size_pt=13.0, space_after_pt=13)

    headers = ["成员", "学号", "职责分工", "负责章节 / 热插拔接口", "互审"]
    rows = [
        [STUDENT_INFO.name, STUDENT_INFO.student_id, "组长 / 统筹统稿", "第1、4、12章 + 特性表/区位图/PPT", "植秀坚"],
    ]
    for iface in TEAM_INTERFACES:
        rows.append([iface.member_name, iface.student_id, iface.role, iface.chapters, iface.reviewer])
    _add_styled_table(
        slide, MARGIN_X + left_w + gap, CONTENT_TOP, right_w, 5.55,
        headers, rows, col_widths=[0.85, 1.18, 2.00, 3.05, 0.75], font_pt=9.0,
    )


def _slide_03_background_necessity(slide) -> None:
    _add_header(slide, "01 工程背景", "城郊街黄场坑现状防洪痛点与治理必要性")
    gap = 0.30
    col_w = (CONTENT_W - gap) / 2

    _add_card(slide, MARGIN_X, CONTENT_TOP, col_w, 5.55, title="流域与河道现状特征", border_hex=PRIMARY)
    min_bed = min(r.existing_bed_m for r in DREDGING_TABLE_1)
    max_bed = max(r.existing_bed_m for r in DREDGING_TABLE_1)
    b3 = next(b for b in HYDROLOGY_DATA["bridges_table_5"] if b.name == "桥3")
    left_items = [
        f"区位与水系：位于{PROJECT_META['location']}，下游经涵洞1汇入{PROJECT_META['receiving_river']}，治理段长 {PROJECT_META['governed_length_km']:.3f} km。",
        f"暴雨洪水特性：{HYDROLOGY_DATA['climate']}。",
        f"河槽淤积与卡口：现状河底高程 {min_bed:.2f}～{max_bed:.2f} m，纵坡 {HYDROLOGY_DATA['river_slope_permille']:.2f}‰，现状糙率 {HYDROLOGY_DATA['roughness_before']:.3f}。",
        f"阻水瓶颈突出：{PROJECT_META['bridge_rebuild_name']}现状净空仅 {PROJECT_META['bridge_rebuild_old_size']}，5年一遇壅水达 {b3.p20_existing_m:.2f} m。",
    ]
    _add_bullets(slide, MARGIN_X + 0.18, CONTENT_TOP + 0.62, col_w - 0.36, 4.75, left_items, size_pt=13.5, space_after_pt=12)

    cards = [
        ("防洪安全紧迫", f"0+700 右岸村庄临河低洼，现状漫滩洪水逼近民房，亟需满足 5 年一遇防洪要求。", PRIMARY),
        ("岸坡冲刷崩塌", "河岸多为松散②-1细砂（C类堤基）及杂填土，抗冲抗渗弱，汛期淘刷塌岸频发。", SECONDARY),
        ("农田排涝受阻", f"沿线 {PROJECT_META['culvert_rebuild_count']} 座老旧排水涵过流不畅，汛期农田受淹影响 {PROJECT_META['protected_farmland_wan_mu']:.2f} 万亩耕地。", ACCENT),
        ("生态振兴需求", "结合广东省中小河流生态治理理念，采用格宾+草皮柔性护坡，改善农村水环境。", SUCCESS),
    ]
    card_h = (5.55 - 0.18 * 3) / 4
    rx = MARGIN_X + col_w + gap
    for i, (t, desc, bar_c) in enumerate(cards):
        cy = CONTENT_TOP + i * (card_h + 0.18)
        _add_rect(slide, rx, cy, col_w, card_h, fill_hex=CARD_BG, border_hex=BORDER_LIGHT)
        _add_rect(slide, rx, cy, 0.10, card_h, fill_hex=bar_c)
        _add_textbox(slide, rx + 0.22, cy + 0.08, col_w - 0.34, 0.34, t, size_pt=13.5, bold=True, color_hex=bar_c, ea_font=EA_TITLE_FONT)
        _add_textbox(slide, rx + 0.22, cy + 0.42, col_w - 0.34, card_h - 0.48, desc, size_pt=11.5, color_hex=TEXT_DARK)


def _slide_04_location_map(slide, out_dir: Path) -> None:
    _add_header(slide, "01 空间区位", "工程地理位置示意图与 CGCS2000 测绘控制基准")
    img_w = 7.65
    gap = 0.28
    info_w = CONTENT_W - img_w - gap
    map_path = out_dir / OUTPUT_FILES["location_map_png"].filename
    _add_image_fit(slide, map_path, MARGIN_X, CONTENT_TOP, img_w, 5.55, OUTPUT_FILES["location_map_png"].filename)

    rx = MARGIN_X + img_w + gap
    _add_card(slide, rx, CONTENT_TOP, info_w, 5.55, title="测绘控制与河段定位", border_hex=SECONDARY)
    pts = SURVEY_CONTROL_POINTS["control_points"]
    bullets = [
        f"坐标系：{SURVEY_CONTROL_POINTS['coordinate_system']}。",
        f"高程基准：{SURVEY_CONTROL_POINTS['elevation_datum']}，成图比例 {SURVEY_CONTROL_POINTS['map_scale']}。",
        f"实测河道轴线：提取自现状 CAD {len(SURVEY_CONTROL_POINTS['river_centerline_cgcs'])} 个实测顶点（弧长 {SURVEY_CONTROL_POINTS['river_centerline_arc_length_m']:.2f} m），叠加高清卫星底图。",
        f"控制点网：布设 {pts[0].code}～{pts[-1].code} 共 {len(pts)} 座十字钢钉（高程 {pts[0].elev_m:.3f}～{pts[-1].elev_m:.3f} m）；桥3 距 T10 仅 {SURVEY_CONTROL_POINTS['bridge3_to_t10_distance_m']:.1f} m，出图已引线避让。",
        "关键构筑物：起点 HCK0+000 至 HCK2+313 含 5 座桥梁（重建桥3）、4 处现状实测排水涵管点位（待总平面最终核号）及 0+700 村庄段。",
    ]
    _add_bullets(slide, rx + 0.16, CONTENT_TOP + 0.58, info_w - 0.32, 4.82, bullets, size_pt=11.5, space_after_pt=9)


def _slide_05_tasks_standards(slide) -> None:
    _add_header(slide, "02 任务标准", "工程任务、等别划分与 5 年一遇防洪标准")
    # 顶部强对比条：区分街道行政人口 vs 工程直接保护对象
    _add_rect(slide, MARGIN_X, CONTENT_TOP, CONTENT_W, 1.15, fill_hex=SOFT_BLUE, border_hex=SECONDARY)
    _add_textbox(
        slide, MARGIN_X + 0.22, CONTENT_TOP + 0.10, CONTENT_W - 0.44, 0.36,
        "关键口径澄清：行政区宏观统计 vs 工程直接保护范围（严禁混用）",
        size_pt=13.5, bold=True, color_hex=PRIMARY, ea_font=EA_TITLE_FONT,
    )
    _add_textbox(
        slide, MARGIN_X + 0.22, CONTENT_TOP + 0.50, CONTENT_W - 0.44, 0.56,
        f"• 城郊街道宏观背景：行政面积 {PROJECT_META['subdistrict_area_km2']:.0f} km²，2022年常住人口 {PROJECT_META['subdistrict_resident_pop_2022_wan']:.2f} 万人（户籍 {PROJECT_META['subdistrict_hukou_pop_2022_wan']:.2f} 万人）。\n"
        f"• 黄场坑直接保护对象：沿线保护人口 {PROJECT_META['protected_population_wan']:.1f} 万人、耕地 {PROJECT_META['protected_farmland_wan_mu']:.2f} 万亩（以此界定工程等别）。",
        size_pt=12.0, color_hex=TEXT_DARK,
    )

    gap = 0.28
    col_w = (CONTENT_W - gap) / 2
    y2 = CONTENT_TOP + 1.38
    h2 = 4.17

    _add_card(slide, MARGIN_X, y2, col_w, h2, title="工程任务与等别标准（SL 252 / GB 50201）", border_hex=PRIMARY)
    t_items = [
        "主要任务：以河道清淤行洪、稳定岸坡防冲为主，兼顾农田排涝与生态景观提升。",
        f"工程等别：{PROJECT_META['engineering_grade']}小型河道治理工程。",
        f"建筑物级别：{PROJECT_META['building_level']}。",
        f"抗震标准：地震动峰值加速度 {PROJECT_META['seismic_pga_g']:.2f}g，{PROJECT_META['seismic_intensity']}。",
    ]
    _add_bullets(slide, MARGIN_X + 0.18, y2 + 0.58, col_w - 0.36, h2 - 0.70, t_items, size_pt=13.0, space_after_pt=10)

    rx = MARGIN_X + col_w + gap
    _add_card(slide, rx, y2, col_w, h2, title="分段防洪口径、桩号规则与设计红线", border_hex=ACCENT)
    s_items = [
        f"村庄段 / 农田段：{PROJECT_META['flood_standard_village']}；{PROJECT_META['flood_standard_farmland']}。",
        f"断面桩号规则：{PROJECT_META['station_rounding_rule']}。",
        f"边坡选型要求：{PROJECT_META['preferred_slope_ratio']}。",
        f"核心设计红线：{PROJECT_META['design_redline_note']}。",
    ]
    _add_bullets(slide, rx + 0.18, y2 + 0.56, col_w - 0.36, h2 - 0.66, s_items, size_pt=11.8, space_after_pt=8)


def _slide_06_scale_kpis(slide, stats: dict[str, Any]) -> None:
    _add_header(slide, "02 工程规模", "工程总规模与新 13 断面核心特性指标一览")
    rev = stats["revetment_stats"]
    kpis = [
        (
            "治理与清疏总长",
            f"{PROJECT_META['governed_length_km']:.3f} km",
            f"{stats['station_count']} 断面（约200 m间距），清疏 {PROJECT_META['dredging_depth_range_m']}，设计底 39.86～46.17 m（均坡2.73‰）",
            PRIMARY,
        ),
        ("护岸工程总长度", f"{PROJECT_META['revetment_total_km']:.3f} km", f"左岸 {rev['left_m']:.0f} m + 右岸 {rev['right_m']:.0f} m = {rev['total_m']:.0f} m（护坡优先1:1）", SECONDARY),
        ("重建排水涵数量", f"{PROJECT_META['culvert_rebuild_count']} 座", "统一按指导书执行（纠偏地勘3座笔误；细砂基底f=0.40）", PRIMARY),
        ("拆除重建机耕桥", f"{PROJECT_META['bridge_rebuild_count']} 座", f"{PROJECT_META['bridge_rebuild_name']} 扩至 {PROJECT_META['bridge_rebuild_new_size']}", ACCENT),
        ("指导书参考概算", f"{stats['budget_stats']['grand_total_wan']:.2f} 万元", f"主体 {stats['budget_stats']['main_wan']:.2f} 万 + 专项 {stats['budget_stats']['special_wan']:.2f} 万（仅供参考，新概算待重算）", SUCCESS),
        ("设计洪水主口径", f"{stats['flood_stats']['adopted_p20_m3s']:.1f} / {stats['flood_stats']['adopted_p10_m3s']:.1f}", "m³/s（推理公式法 P=20% / P=10%）", SECONDARY),
    ]
    cols, rows_n = 3, 2
    gap_x, gap_y = 0.28, 0.26
    card_w = (CONTENT_W - gap_x * (cols - 1)) / cols
    card_h = 2.08
    for idx, (label, val, sub, color) in enumerate(kpis):
        r, c = divmod(idx, cols)
        cx = MARGIN_X + c * (card_w + gap_x)
        cy = CONTENT_TOP + r * (card_h + gap_y)
        _add_rect(slide, cx, cy, card_w, card_h, fill_hex=CARD_BG, border_hex=BORDER_LIGHT)
        _add_rect(slide, cx, cy, card_w, 0.10, fill_hex=color)
        _add_textbox(slide, cx + 0.18, cy + 0.20, card_w - 0.36, 0.34, label, size_pt=13.0, bold=True, color_hex=TEXT_MUTED, ea_font=EA_TITLE_FONT)
        _add_textbox(slide, cx + 0.18, cy + 0.58, card_w - 0.36, 0.68, val, size_pt=27, bold=True, color_hex=color, ea_font=EA_TITLE_FONT)
        _add_textbox(slide, cx + 0.18, cy + 1.32, card_w - 0.36, 0.68, sub, size_pt=10.5, color_hex=TEXT_DARK)

    bar_y = CONTENT_TOP + 2 * card_h + gap_y + 0.24
    _add_rect(slide, MARGIN_X, bar_y, CONTENT_W, 0.88, fill_hex=PRIMARY)
    gabion_pct = rev["gabion_m"] / rev["total_m"] * 100.0
    wall_pct = rev["rubble_concrete_m"] / rev["total_m"] * 100.0
    pile_pct = rev["imitation_pile_m"] / rev["total_m"] * 100.0
    _add_textbox(
        slide, MARGIN_X + 0.22, bar_y + 0.14, CONTENT_W - 0.44, 0.62,
        f"核心结构组成：双层格宾+草皮 {rev['gabion_m']:.0f} m（{gabion_pct:.2f}%） + 埋石砼挡墙 {rev['rubble_concrete_m']:.0f} m（{wall_pct:.2f}%） + "
        f"仿木桩护岸 {rev['imitation_pile_m']:.0f} m（{pile_pct:.2f}%）；护坡优先 1:1 且须经岸坡稳定计算达标。",
        size_pt=12.0, bold=True, color_hex=WHITE, ea_font=EA_TITLE_FONT,
    )


def _slide_07_hydrology_flood(slide, stats: dict[str, Any]) -> None:
    _add_header(slide, "03 水文设计", "设计洪水方法比选：采纳②推理公式法与起推水位")
    gap = 0.30
    left_w = 6.35
    right_w = CONTENT_W - left_w - gap

    m_rows = HYDROLOGY_DATA["design_flood_table_4"]
    p_diff = HYDROLOGY_DATA["design_flood_printed_diff_pct"]
    headers = ["方法", "计算名称", "P=20% (m³/s)", "P=10% (m³/s)", "选用"]
    rows = [
        [f"方法{m.method_no}", m.method_name, f"{m.p20_q_m3s:.1f}", f"{m.p10_q_m3s:.1f}", "主采纳" if m.adopted else "校验对照"]
        for m in m_rows
    ]
    rows.append(["差值校验", "两法相对偏差（<20%合格）", f"{p_diff['p20']:.2f}%", f"{p_diff['p10']:.2f}%", "校验通过"])
    _add_styled_table(slide, MARGIN_X, CONTENT_TOP, left_w, 2.25, headers, rows, col_widths=[1.0, 2.05, 1.15, 1.15, 1.0], font_pt=11.0)

    # 表3 起推水位小表
    sl_headers = ["控制断面位置", "桩号", "P=20%水位(m)", "P=10%水位(m)"]
    sl_rows = [
        [r.location, r.station, f"{r.p20_level_m:.2f}", f"{r.p10_level_m:.2f}"]
        for r in HYDROLOGY_DATA["starting_levels_table_3"]
    ]
    _add_textbox(slide, MARGIN_X, CONTENT_TOP + 2.48, left_w, 0.34, "表 3：下游控制水位与整治起点（0+000）起推水位", size_pt=12.5, bold=True, color_hex=PRIMARY, ea_font=EA_TITLE_FONT)
    _add_styled_table(slide, MARGIN_X, CONTENT_TOP + 2.86, left_w, 2.65, sl_headers, sl_rows, col_widths=[2.55, 1.20, 1.30, 1.30], font_pt=10.5)

    rx = MARGIN_X + left_w + gap
    _add_card(slide, rx, CONTENT_TOP, right_w, 5.55, title="为何采纳方法②推理公式法？", border_hex=ACCENT)
    reasons = [
        f"指导书明确口径：{m_rows[1].basis}。",
        f"双法互校高度吻合：P=20% 差值 {p_diff['p20']:.2f}%、P=10% 差值 {p_diff['p10']:.2f}%（按表内修约算为 {stats['flood_stats']['calc_diff_p20_pct']:.2f}%/{stats['flood_stats']['calc_diff_p10_pct']:.2f}%），均远低于 20% 规范限值。",
        f"产汇流分区：{HYDROLOGY_DATA['runoff_zone']}；山区小流域洪峰受局部地形与汇流历时控制显著，推理公式法更稳妥。",
        f"出口控制：经白岗水河口至涵洞1（宽 {HYDROLOGY_DATA['outlet_culvert']['width_m']:.2f} m × 高 {HYDROLOGY_DATA['outlet_culvert']['height_m']:.2f} m）宽顶堰推算起推水位。",
    ]
    _add_bullets(slide, rx + 0.18, CONTENT_TOP + 0.58, right_w - 0.36, 4.82, reasons, size_pt=12.5, space_after_pt=11)


def _slide_08_waterline_check(slide, out_dir: Path) -> None:
    _add_header(slide, "03 水面线复核", "原参考水面线对比、降幅区分与箱涵接顺警示")
    img_w = 7.55
    gap = 0.28
    info_w = CONTENT_W - img_w - gap
    chart_path = out_dir / OUTPUT_FILES["waterline_chart_png"].filename
    _add_image_fit(slide, chart_path, MARGIN_X, CONTENT_TOP, img_w, 5.55, OUTPUT_FILES["waterline_chart_png"].filename)

    ws = HYDROLOGY_DATA["waterline_summary"]
    rx = MARGIN_X + img_w + gap
    _add_card(slide, rx, CONTENT_TOP, info_w, 5.55, title="原参考口径核验与新方案接顺警示", border_hex=ACCENT)
    bullets = [
        f"村庄防洪原参考（漫滩表7）：{ws['village_station']} P=20% 设计水位 {ws['village_floodplain_p20_design_m']:.2f} m，低于民房 {ws['village_house_ground_min_m']:.2f}～{ws['village_house_ground_max_m']:.2f} m（富余 {ws['village_freeboard_min_m']:.2f} m）。",
        f"归槽降幅区分（表6原参考）：P=20% 均降 {ws['channel_p20_avg_drop_m']:.2f} m（最大 {ws['channel_p20_max_drop_m']:.2f} m）；P=10% 均降 {ws['channel_p10_avg_drop_m']:.2f} m（最大 {ws['channel_p10_max_drop_m']:.2f} m），严禁混用。",
        f"漫滩降幅与糙率：P=20% 均降 {ws['floodplain_p20_avg_drop_m']:.2f} m、最大降 {ws['floodplain_p20_max_drop_m']:.2f} m；综合糙率由 {HYDROLOGY_DATA['roughness_before']:.3f} 降至 {HYDROLOGY_DATA['roughness_after']:.3f}。",
        f"【接顺适用性警示】：新方案起点设计河底 {DREDGING_SCHEME_META['start_design_bed_m']:.2f} m 低于下游箱涵（涵洞1）进口底板 {DREDGING_SCHEME_META['outlet_culvert_invert_m']:.2f} m（低 0.85 m），原水面线不可直接套用，待罗焕恒复核更新。",
    ]
    _add_bullets(slide, rx + 0.16, CONTENT_TOP + 0.56, info_w - 0.32, 4.86, bullets, size_pt=11.0, space_after_pt=8)


def _slide_09_geology_params(slide) -> None:
    _add_header(slide, "04 工程地质", "勘察钻孔成果、表 3-13 岩土参数与 B/C 类堤基划分")
    sei = GEOLOGY_DATA["seismic"]
    _add_rect(slide, MARGIN_X, CONTENT_TOP, CONTENT_W, 0.78, fill_hex=SOFT_BLUE, border_hex=SECONDARY)
    _add_textbox(
        slide, MARGIN_X + 0.18, CONTENT_TOP + 0.08, CONTENT_W - 0.36, 0.62,
        f"勘察概要（{GEOLOGY_DATA['survey_unit']}，{GEOLOGY_DATA['report_date']}）：钻孔 {GEOLOGY_DATA['borehole_count']} 孔（ZK1～ZK6），"
        f"总进尺 {GEOLOGY_DATA['total_drilling_m']:.2f} m，标贯 {GEOLOGY_DATA['total_spt_count']} 次（ZK5原表空白，不填0）；"
        f"抗震 {sei['pga_g']:.2f}g / {sei['basic_intensity']}。\n"
        "参数口径：表3-13建议值为设计重要参考，须结合规范与工况综合复核；②-1细砂基底摩擦系数通用 0.45、排水涵专项 0.40。",
        size_pt=10.5, bold=True, color_hex=PRIMARY,
    )

    headers = ["层号", "岩土名称", "密度", "c(kPa)", "φ(°)", "摩擦f", "渗透(cm/s)", "fak(kPa)", "渗透变形 / 工程评价"]
    rows = []
    for layer in GEOLOGY_DATA["soil_layers_table_3_13"]:
        c_str = f"{layer.cohesion_kpa:.1f}" if layer.cohesion_kpa is not None else "—"
        phi_str = f"{layer.friction_deg:.1f}" if layer.friction_deg is not None else "—"
        f_str = "0.45 / 0.40*" if layer.layer_code == "②-1" else f"{layer.friction_coeff:.2f}"
        rows.append([
            layer.layer_code,
            layer.layer_name,
            f"{layer.density_g_cm3:.2f}",
            c_str,
            phi_str,
            f_str,
            f"{layer.permeability_cm_s:.2e}",
            layer.bearing_capacity_kpa,
            f"{layer.seepage_type}；{layer.note}",
        ])
    _add_styled_table(
        slide, MARGIN_X, CONTENT_TOP + 0.90, CONTENT_W, 3.22,
        headers, rows, col_widths=[0.65, 1.25, 0.68, 0.72, 0.65, 0.95, 1.20, 1.15, 4.98], font_pt=8.5,
    )

    # 底部3段堤基分类卡片
    fcs = GEOLOGY_DATA["foundation_classes"]
    gap = 0.24
    cw = (CONTENT_W - gap * 2) / 3
    fy = CONTENT_TOP + 4.26
    fh = 1.29
    for idx, fc in enumerate(fcs):
        cx = MARGIN_X + idx * (cw + gap)
        accent_c = SUCCESS if fc["class"].startswith("B") else ACCENT
        _add_rect(slide, cx, fy, cw, fh, fill_hex=CARD_BG, border_hex=accent_c)
        _add_textbox(slide, cx + 0.14, fy + 0.08, cw - 0.28, 0.34, f"{fc['class']}：{fc['segment']}", size_pt=11.0, bold=True, color_hex=accent_c, ea_font=EA_TITLE_FONT)
        _add_textbox(slide, cx + 0.14, fy + 0.42, cw - 0.28, 0.80, f"持力层：{fc['bearing_layer']}。{fc['note']}", size_pt=10.0, color_hex=TEXT_DARK)


def _slide_10_dredging_scale(slide) -> None:
    _add_header(slide, "05 清疏整治", "罗焕恒 13 断面正式清疏方案（0.85～1.25 m，200 m 间距原表）")
    gap = 0.28
    left_w = 7.15
    right_w = CONTENT_W - left_w - gap

    headers = ["序", "控制桩号", "现状底(m)", "设计底(m)", "清疏深(m)", "分段坡(‰)"]
    rows = [
        [
            str(r.seq),
            r.station,
            f"{r.existing_bed_m:.2f}",
            f"{r.design_bed_m:.2f}",
            f"{r.dredging_depth_m:.2f}",
            f"{r.segment_slope_permille:.2f}" if r.segment_slope_permille is not None else "—",
        ]
        for r in DREDGING_TABLE_1
    ]
    _add_styled_table(
        slide, MARGIN_X, CONTENT_TOP, left_w, 5.55,
        headers, rows, col_widths=[0.55, 1.55, 1.25, 1.25, 1.25, 1.30], font_pt=9.0,
    )

    depths = [r.dredging_depth_m for r in DREDGING_TABLE_1]
    avg_d = sum(depths) / len(depths)
    max_row = max(DREDGING_TABLE_1, key=lambda r: r.dredging_depth_m)
    b3 = next(b for b in HYDROLOGY_DATA["bridges_table_5"] if b.name == "桥3")

    rx = MARGIN_X + left_w + gap
    _add_card(slide, rx, CONTENT_TOP, right_w, 5.55, title="13 断面新方案要点与接顺警示", border_hex=PRIMARY)
    bullets = [
        f"断面与深度：全长 {PROJECT_META['dredging_length_km']:.3f} km，布设 {DREDGING_SCHEME_META['section_count']} 个控制断面（约 {DREDGING_SCHEME_META['nominal_spacing_m']} m 间距），按地勘第5章分区淤积中值取清疏深度：下游/上游 0.85 m、中游（HCK1+200～1+800）1.25 m，全长加权均深 {DREDGING_SCHEME_META['weighted_avg_depth_m']:.2f} m。",
        f"桩号与高程：除起终点外，中间 11 个桩号统一取 10 的整数倍、不带小数；设计河底 {DREDGING_SCHEME_META['start_design_bed_m']:.2f}～{DREDGING_SCHEME_META['end_design_bed_m']:.2f} m（总平均纵坡 {DREDGING_SCHEME_META['avg_slope_permille']:.2f}‰，全程单调无倒坡）。",
        f"数据来源：正式采用{DREDGING_SCHEME_META['source_label']}；扩建卡口 {b3.name} 后 P=20% 壅水由 {b3.p20_existing_m:.2f} m 降至 {b3.p20_design_m:.2f} m。",
        f"箱涵接顺警示：起点设计河底 {DREDGING_SCHEME_META['start_design_bed_m']:.2f} m 低于下游涵洞 1 进口底板 {DREDGING_SCHEME_META['outlet_culvert_invert_m']:.2f} m（低 0.85 m），且 HCK1+187 / 1+910 分区界需加密复核，原水面线及工程量不可直接套用。",
    ]
    _add_bullets(slide, rx + 0.16, CONTENT_TOP + 0.56, right_w - 0.32, 4.86, bullets, size_pt=11.0, space_after_pt=8)


def _slide_11_revetment_layout(slide, stats: dict[str, Any]) -> None:
    _add_header(slide, "05 护岸布置", "护岸总体布置与 10 段明细（总长 4.507 km，优先 1:1 坡比）")
    rev = stats["revetment_stats"]
    gap = 0.28
    left_w = 4.35
    right_w = CONTENT_W - left_w - gap

    _add_card(slide, MARGIN_X, CONTENT_TOP, left_w, 5.55, title="护岸型式比选与构造标准", border_hex=SECONDARY)
    bullets = [
        f"总计 {rev['total_m']:.0f} m（左岸 {rev['left_m']:.0f} m + 右岸 {rev['right_m']:.0f} m），按表2沿河岸线长度汇总。",
        f"形式一（主推，{rev['gabion_m']:.0f} m / 82.4%）：{PROJECT_META['gabion_spec']}，透水柔韧、适应细砂地基。",
        f"形式三（{rev['rubble_concrete_m']:.0f} m / 11.5%）：右岸 K1+187～K1+702 埋石砼挡墙，解决局部高边坡及用地受限。",
        f"形式二（{rev['imitation_pile_m']:.0f} m / 6.1%）：仿木桩生态护岸，布置于桥梁及 0+700 村庄亲水过渡段。",
        f"坡比要求：{PROJECT_META['preferred_slope_ratio']}。",
    ]
    _add_bullets(slide, MARGIN_X + 0.16, CONTENT_TOP + 0.56, left_w - 0.32, 4.86, bullets, size_pt=11.5, space_after_pt=9)

    headers = ["段", "岸别", "起止桩号", "长(m)", "护岸结构型式", "边坡设计要求"]
    rows = [
        [str(seg.seq), seg.bank, seg.station_range, f"{seg.length_m:.0f}", seg.structure_type, seg.slope_ratio]
        for seg in REVETMENT_TABLE_2
    ]
    _add_styled_table(
        slide, MARGIN_X + left_w + gap, CONTENT_TOP, right_w, 5.55,
        headers, rows, col_widths=[0.45, 0.65, 1.75, 0.70, 2.20, 1.85], font_pt=9.0,
    )


def _slide_12_bridges_culverts(slide) -> None:
    _add_header(slide, "05 跨河建筑物", "跨河桥涵整治方案：4 座排水涵 + 1 座机耕桥重建")
    gap = 0.28
    left_w = 7.45
    right_w = CONTENT_W - left_w - gap

    headers = ["构筑物", "桩号", "宽(m)", "底高程(m)", "P20壅水(前→后)", "处理方案"]
    rows = []
    for b in HYDROLOGY_DATA["bridges_table_5"]:
        bw = f"{b.p20_existing_m:.2f}→{b.p20_design_m:.2f}" if b.p20_existing_m is not None else "与桥5合并"
        act = "拆除重建4×2m" if b.name == "桥3" else ("与桥5合并" if b.name == "涵洞3" else "现状保留")
        rows.append([b.name, b.station, f"{b.width_m:.2f}", f"{b.bottom_elev_m:.2f}", bw, act])
    _add_styled_table(
        slide, MARGIN_X, CONTENT_TOP, left_w, 5.55,
        headers, rows, col_widths=[0.95, 1.35, 0.80, 1.05, 1.65, 1.65], font_pt=10.5,
    )

    rx = MARGIN_X + left_w + gap
    b3 = next(b for b in HYDROLOGY_DATA["bridges_table_5"] if b.name == "桥3")
    b3_drop = (b3.p20_existing_m or 0.0) - (b3.p20_design_m or 0.0)
    _add_card(slide, rx, CONTENT_TOP, right_w, 2.65, title="桥 3 机耕桥拆除重建（唯一卡口）", border_hex=ACCENT)
    b3_items = [
        f"位置：{PROJECT_META['bridge_rebuild_name']}，紧邻 0+700 村庄段。",
        f"规模对比：由 {PROJECT_META['bridge_rebuild_old_size']} 扩建至 {PROJECT_META['bridge_rebuild_new_size']}。",
        f"水力成效：P=20% 壅水削减 {b3_drop:.2f} m，显著降低上游洪水位。",
    ]
    _add_bullets(slide, rx + 0.16, CONTENT_TOP + 0.56, right_w - 0.32, 1.98, b3_items, size_pt=11.5, space_after_pt=8)

    _add_card(slide, rx, CONTENT_TOP + 2.90, right_w, 2.65, title=f"重建排水涵 {PROJECT_META['culvert_rebuild_count']} 座（农田排涝）", border_hex=PRIMARY)
    c_items = [
        f"数量与参数：统一执行重建 {PROJECT_META['culvert_rebuild_count']} 座（纠偏地勘3座笔误）；②-1细砂基底摩擦系数按地勘 4.2 节专项取 0.40（护岸通用取 0.45）。",
        "功能与接顺：配套出口消能防冲与防倒灌措施；同步关注起点 39.86 m 与下游涵洞1底板 40.71 m 接顺复核。",
        "点位接口：已锚定 4 处现状 CAD 实测河岸涵管点位，最终拟重建编号及配筋待黄山总平面图冻结。",
    ]
    _add_bullets(slide, rx + 0.16, CONTENT_TOP + 3.44, right_w - 0.32, 2.02, c_items, size_pt=11.0, space_after_pt=7)


def _slide_13_placeholder_cross_sections(slide) -> None:
    _add_header(slide, "06 队友补页占位", "【队友补页】13 断面横断面设计与工程量统计（黄山 / 黄盈斌）")
    gap = 0.30
    left_w = 6.20
    right_w = CONTENT_W - left_w - gap

    _add_placeholder_box(
        slide, MARGIN_X, CONTENT_TOP, left_w, 5.55,
        "【待替换插图区】\n03_清淤纵断面图 / 04_护岸大样图 / 05_控制横断面图（13个断面）",
        "负责人：黄山（纵断面/大样）/ 黄盈斌（横断面CAD）\n按200 m间距（中间桩号取10的整数倍）、清疏0.85～1.25 m与优先1:1草皮护坡更新图纸",
    )

    rx = MARGIN_X + left_w + gap
    _add_card(slide, rx, CONTENT_TOP, right_w, 5.55, title="新方案工程量与同步配合待定稿项", border_hex=ACCENT, bg_hex=WARN_BG)
    items = [
        "【核心红线】：严禁照抄目录“龙潭河”样例或指导书参考表，设计高程与工程量须自行计算！",
        "【待黄山同步配合】按 200 m 间距（中间桩号取 10 的整数倍）重画清淤纵断面图，同步更新护岸（优先 1:1 坡比）及冲刷设计。",
        "【待黄盈斌定稿核对】按 200 m 间距（13 断面，中间桩号取 10 倍数）和 1:1 坡比切横断面图并重新计算清疏土方量。",
        "【待黄盈斌定稿核对】双层格宾石笼、反滤土工布、草皮护坡、仿木桩、埋石砼挡墙及 4 涵 1 桥工程量。",
        "合流方式：定稿文档存入 chapters/ 对应文件，一键重跑即可刷新终稿与本页。",
    ]
    _add_bullets(slide, rx + 0.18, CONTENT_TOP + 0.56, right_w - 0.36, 4.86, items, size_pt=11.5, space_after_pt=9)


def _slide_14_placeholder_stability(slide) -> None:
    _add_header(slide, "06 队友补页占位", "【队友补页】优先 1:1 岸坡稳定与渗流安全验算（陈益铖）")
    gap = 0.30
    left_w = 5.75
    right_w = CONTENT_W - left_w - gap

    _add_card(slide, MARGIN_X, CONTENT_TOP, left_w, 5.55, title="控制地质条件与 1:1 岸坡稳定验算重点", border_hex=ACCENT, bg_hex=WARN_BG)
    items = [
        "主要验算对象：C类②-1细砂堤基（0+000～1+070、1+220～2+313）与B类③残积黏土段（1+070～1+220）。",
        "参数选用原则：表3-13岩土建议值作设计重要参考并按规范工况复核；②-1细砂基底摩擦系数通用 0.45、排水涵专项 0.40。",
        "【待陈益铖同步配合】按 1:1 坡比做岸坡抗滑稳定计算及基础埋深验算，确保安全系数 K 满足 GB 50286-2013 规范要求。",
        "【待陈益铖定稿核对】右岸 518 m 埋石砼挡墙抗滑稳定 Kc、抗倾稳定 K0 与基底应力核验（SL 379-2007）。",
        "【待陈益铖定稿核对】②-1细砂管涌允许水力比降（0.15）与反滤层防渗安全校验。",
    ]
    _add_bullets(slide, MARGIN_X + 0.18, CONTENT_TOP + 0.56, left_w - 0.36, 4.86, items, size_pt=11.5, space_after_pt=9)

    rx = MARGIN_X + left_w + gap
    _add_placeholder_box(
        slide, rx, CONTENT_TOP, right_w, 5.55,
        "【待替换插图区】\n06_岸坡与挡墙稳定受力及滑弧计算简图",
        "负责人：陈益铖（互审：罗焕恒）\n定稿后替换瑞典圆弧法/毕肖普法最危险滑裂面简图与 K 值汇总表",
    )


def _slide_15_construction_org(slide) -> None:
    _add_header(slide, "07 施工组织", "施工组织设计要点与料场运距布置（植秀坚补页标注）")
    gap = 0.30
    col_w = (CONTENT_W - gap) / 2
    bm = GEOLOGY_DATA["borrow_materials"]

    _add_card(slide, MARGIN_X, CONTENT_TOP, col_w, 5.55, title="山区性河流施工导流与工期安排", border_hex=PRIMARY)
    left_items = [
        "河道水文施工特征：属亚热带山区性小河，4～9月汛期洪水暴涨暴落，主体涉水工程必须严控在枯水期（10月～次年3月）分段抢工。",
        "导流方式：采用分段草土袋/土袋围堰半幅或全段抽排导流，结合枯水径流小、施工面分散特点分段推进。",
        "施工顺序：先清淤与桥3重建、后基础换填及格宾护脚、再削坡植草与4座排水涵接顺。",
        "总工期初拟：6～8 个月【待植秀坚定稿核对具体月度横道图与围堰断面尺寸】。",
    ]
    _add_bullets(slide, MARGIN_X + 0.18, CONTENT_TOP + 0.58, col_w - 0.36, 4.82, left_items, size_pt=12.5, space_after_pt=11)

    rx = MARGIN_X + col_w + gap
    _add_card(slide, rx, CONTENT_TOP, col_w, 5.55, title="天然建筑材料、运距与弃土平衡", border_hex=SECONDARY)
    p4_sub = next(i.total_wan for i in BUDGET_TABLE["items"] if i.part_code == "P4" and i.is_subtotal)
    p4_div = next(i.total_wan for i in BUDGET_TABLE["items"] if i.name == "导流工程")
    p4_road = next(i.total_wan for i in BUDGET_TABLE["items"] if i.name == "施工交通工程")
    right_items = [
        f"土料场：{bm['earth_borrow']}。",
        f"块石与砂石料：{bm['stone_sand_gravel']}。",
        f"弃土外运：清淤弃渣按指导书附件5规定外运距离 {bm['spoil_haul_distance_km']:.1f} km，严禁堆放行洪断面内。",
        f"施工交通：依托城郊街既有村道衔接临时施工便道，第4部分施工临时工程投资 {p4_sub:.2f} 万元（含导流 {p4_div:.2f} 万、便道 {p4_road:.2f} 万）。",
        "【待植秀坚同步配合】：按 13 断面新方案重新做土石方平衡、弃渣调配及施工组织设计（07_施工总平面布置图）。",
    ]
    _add_bullets(slide, rx + 0.18, CONTENT_TOP + 0.58, col_w - 0.36, 4.82, right_items, size_pt=12.0, space_after_pt=10)


def _slide_16_management_env_water(slide) -> None:
    _add_header(slide, "07 管理与专项", "工程管理、建设征地及环保水保设计要点")
    gap = 0.25
    col_w = (CONTENT_W - gap * 2) / 3
    spec_sub = next(i.total_wan for i in BUDGET_TABLE["items"] if i.part_code == "SPEC" and i.is_subtotal)
    spec_land = next(i.total_wan for i in BUDGET_TABLE["items"] if i.name == "建设征地与占地投资")
    spec_soil = next(i.total_wan for i in BUDGET_TABLE["items"] if i.name == "水土保持工程投资")
    land_pct = spec_land / spec_sub * 100.0

    cols_data = [
        (
            "工程管理设计（植秀坚）", PRIMARY,
            [
                "依托从化区及城郊街既有水利工程管护体系，不新增独立管理机构编制。",
                "划定河道管理范围与护岸保护范围，埋设界桩与防洪安全警示牌。",
                "落实汛前、汛中、汛后常态化巡查，重点监测 0+700 村庄段与桥3过流。",
                "【待植秀坚定稿补充】年度管护经费估算与确权划界图件。",
            ],
        ),
        (
            f"建设征地与占地（{spec_land:.2f} 万元）", ACCENT,
            [
                f"专项占地投资 {spec_land:.2f} 万元，占专项工程投资（{spec_sub:.2f} 万元）的 {land_pct:.2f}%。",
                "优先沿现有河道红线布设，局部用地紧张段采用 1:1 边坡或埋石砼挡墙减少占地。",
                "临时占地（便道、围堰、临时堆土）完工后复耕复绿。",
                "【待肖晟昱定稿补充】永久/临时占地精确分地类亩数清单。",
            ],
        ),
        (
            f"环境保护与水土保持（{spec_soil:.2f} 万元）", SUCCESS,
            [
                f"水土保持专项投资 {spec_soil:.2f} 万元（工程、植物与临时拦挡覆盖措施）。",
                "施工期采取围堰沉淀池处理基坑泥浆水，洒水抑尘、低噪时段作业。",
                "采用双层格宾石笼+草皮护坡，保留河岸生态透水孔隙，兼顾生物栖息。",
                "【待肖晟昱定稿补充】水保防治责任范围与水土流失预测表。",
            ],
        ),
    ]
    for idx, (title, color, bullets) in enumerate(cols_data):
        cx = MARGIN_X + idx * (col_w + gap)
        _add_card(slide, cx, CONTENT_TOP, col_w, 5.55, title=title, border_hex=color)
        _add_bullets(slide, cx + 0.16, CONTENT_TOP + 0.60, col_w - 0.32, 4.80, bullets, size_pt=12.0, space_after_pt=11)


def _slide_17_budget_analysis(slide, out_dir: Path, stats: dict[str, Any]) -> None:
    _add_header(slide, "08 投资概算", "指导书参考概算构成（838.19 万元，新方案待重算）")
    img_w = 7.35
    gap = 0.28
    info_w = CONTENT_W - img_w - gap
    chart_path = out_dir / OUTPUT_FILES["budget_chart_png"].filename
    _add_image_fit(slide, chart_path, MARGIN_X, CONTENT_TOP, img_w, 5.55, OUTPUT_FILES["budget_chart_png"].filename)

    bs = stats["budget_stats"]
    rn = BUDGET_TABLE["rounding_notes"]
    rx = MARGIN_X + img_w + gap
    _add_card(slide, rx, CONTENT_TOP, info_w, 5.55, title="参考投资结构与新方案重算提示", border_hex=PRIMARY)
    bullets = [
        f"编制标准：{BUDGET_TABLE['standard']}，价格水平 {BUDGET_TABLE['price_level_date']}。",
        f"参考总投资 {bs['grand_total_wan']:.2f} 万元：一至五部分 {bs['p1_to_p5_wan']:.2f} 万 + 预备费 {bs['reserve_wan']:.2f} 万 = 主体 {bs['main_wan']:.2f} 万；专项 {bs['special_wan']:.2f} 万。",
        f"【重要口径】：{PROJECT_META['budget_reference_note']}。",
        f"原表核验：补全施工房屋建筑截断值 {rn['temp_housing_recovered_wan']:.2f} 万元；建安与独立费存在 {rn['construction_sum_diff_wan']:+.2f}/{rn['independent_sum_diff_wan']:+.2f} 万元四舍五入尾差，参考总投资严格闭合。",
    ]
    _add_bullets(slide, rx + 0.16, CONTENT_TOP + 0.56, info_w - 0.32, 4.86, bullets, size_pt=11.0, space_after_pt=8)


def _slide_18_discrepancy_ledger(slide) -> None:
    _add_header(slide, "09 质量管控", f"原始资料 {len(DISCREPANCIES)} 处跨文件差异核查与全组统一口径台账")
    headers = ["#", "差异主题", "原始资料冲突点", "本项目统一执行口径", "责任人"]
    rows = [
        [str(d.seq), d.topic, d.source_conflict, d.unified_convention, d.owner]
        for d in DISCREPANCIES
    ]
    _add_styled_table(
        slide, MARGIN_X, CONTENT_TOP, CONTENT_W, 5.55,
        headers, rows, col_widths=[0.38, 1.75, 4.35, 4.60, 1.15], font_pt=7.8,
    )


def _slide_19_schedule_and_qa(slide) -> None:
    _add_header(slide, "09 协同统稿", "6 周 7 人协同进度计划与学院规范排版质控")
    gap = 0.28
    left_w = 7.55
    right_w = CONTENT_W - left_w - gap

    headers = ["周次", "阶段任务", "主责人", "核心里程碑"]
    rows = [
        [f"W{t.start_week}–W{t.end_week}", t.task, t.owner, t.milestone]
        for t in GANTT_SCHEDULE
    ]
    _add_styled_table(
        slide, MARGIN_X, CONTENT_TOP, left_w, 5.55,
        headers, rows, col_widths=[0.78, 3.42, 1.35, 2.00], font_pt=8.2,
    )

    rx = MARGIN_X + left_w + gap
    _add_card(slide, rx, CONTENT_TOP, right_w, 5.55, title="冯宇浩统稿 8 段式与排版硬核查", border_hex=SECONDARY)
    qa_items = [
        f"届别与师资：封面与正文页眉统一为 {STUDENT_INFO.graduation_year}，指导教师 {STUDENT_INFO.advisor_name}（评语页签字栏保持下划线留空）。",
        f"版面基准：{FORMATTING_SPEC.paper_size}，上下 {FORMATTING_SPEC.margin_top_cm} cm、左右 {FORMATTING_SPEC.margin_left_cm} cm；正文小四宋体 {FORMATTING_SPEC.line_spacing_multiple} 倍行距。",
        f"字数门槛：个人版正文 ≥ {FORMATTING_SPEC.min_body_words:,} 字，中文摘要 ≤ {FORMATTING_SPEC.max_abstract_words} 字，关键词 {FORMATTING_SPEC.keyword_count_min}～{FORMATTING_SPEC.keyword_count_max} 个。",
        "热插拔机制：支持 chapters/ 目录放入 6 名队友 .docx 自动替换并统一样式，搭配 GitHub Actions CI + LibreOffice 自动转 PDF 质检。",
    ]
    _add_bullets(slide, rx + 0.16, CONTENT_TOP + 0.56, right_w - 0.32, 4.86, qa_items, size_pt=11.0, space_after_pt=9)


def _slide_20_conclusions_benefits(slide, stats: dict[str, Any]) -> None:
    _add_header(slide, "10 综合结论", "工程综合结论与防洪、生态、经济效益评价")
    ws = HYDROLOGY_DATA["waterline_summary"]
    rev = stats["revetment_stats"]
    cards = [
        (
            "一、13 断面新清疏方案与降幅核验", PRIMARY,
            f"全段 {PROJECT_META['governed_length_km']:.3f} km 采用 13 个控制断面（约 200 m 间距、清疏深度 {PROJECT_META['dredging_depth_range_m']}、设计河底 39.86～46.17 m、均坡 2.73‰）并扩建桥 3；原参考归槽 P=20% 均降 {ws['channel_p20_avg_drop_m']:.2f} m（最大 {ws['channel_p20_max_drop_m']:.2f} m）、P=10% 最大 {ws['channel_p10_max_drop_m']:.2f} m；起点 39.86 m 低于箱涵底板 40.71 m 待复核接顺。",
        ),
        (
            "二、优先 1:1 护坡与细砂地基防护", SECONDARY,
            f"针对 C 类②-1细砂堤基（摩擦系数通用 0.45、排水涵专项 0.40），布设双层格宾+草皮 {rev['gabion_m']:.0f} m、埋石砼挡墙 {rev['rubble_concrete_m']:.0f} m 及仿木桩 {rev['imitation_pile_m']:.0f} m（总长 {rev['total_m']:.0f} m），护坡优先按 1:1 设计并须经岸坡稳定计算达标。",
        ),
        (
            "三、参考投资与社会公益效益", SUCCESS,
            f"按粤水建管【2017】37 号编规指导书参考总投资 {stats['budget_stats']['grand_total_wan']:.2f} 万元（仅作参考，新概算及弃土费待肖晟昱重算），直接保护人口 {PROJECT_META['protected_population_wan']:.1f} 万人及耕地 {PROJECT_META['protected_farmland_wan_mu']:.2f} 万亩，防洪与乡村振兴效益显著。",
        ),
        (
            "四、9 处口径差异闭环与自动质控", ACCENT,
            f"全面梳理并统一 {len(DISCREPANCIES)} 处跨文件差异（含 ZK5 标贯空白、P=20%/10% 归槽降幅区分、箱涵接顺警示与设计红线），建立单一数据源驱动的 Excel/Word/PPT/图件全自动流水线与远端 CI 质检体系。",
        ),
    ]
    gap_x, gap_y = 0.28, 0.26
    cw = (CONTENT_W - gap_x) / 2
    ch = (5.55 - gap_y) / 2
    for idx, (title, color, body) in enumerate(cards):
        r, c = divmod(idx, 2)
        cx = MARGIN_X + c * (cw + gap_x)
        cy = CONTENT_TOP + r * (ch + gap_y)
        _add_card(slide, cx, cy, cw, ch, title=title, border_hex=color)
        _add_textbox(slide, cx + 0.18, cy + 0.56, cw - 0.36, ch - 0.68, body, size_pt=11.5, color_hex=TEXT_DARK)


def _slide_21_pending_and_next_steps(slide) -> None:
    _add_header(slide, "10 下阶段协同", "6 名队友新方案同步配合事项与下阶段工作建议")
    gap = 0.30
    col_w = (CONTENT_W - gap) / 2

    _add_card(slide, MARGIN_X, CONTENT_TOP, col_w, 5.55, title="6 名队友新方案同步配合事项", border_hex=ACCENT)
    pending_items = [
        f"{iface.member_name}（{iface.due_label}）：{iface.sync_action_item}"
        for iface in TEAM_INTERFACES
    ]
    _add_bullets(slide, MARGIN_X + 0.16, CONTENT_TOP + 0.54, col_w - 0.32, 4.90, pending_items, size_pt=10.5, space_after_pt=7)

    rx = MARGIN_X + col_w + gap
    _add_card(slide, rx, CONTENT_TOP, col_w, 5.55, title="关键复核与交付前人工收尾建议", border_hex=PRIMARY)
    next_items = [
        "首要接顺复核：罗焕恒 13 断面原表已正式入库，须重点复核起点 39.86 m 低于下游箱涵底板 40.71 m 的出口接顺及 HCK1+187/1+910 分区过渡，并重算沿程水面线。",
        "图算稳定闭环：黄山/黄盈斌按 200 m 间距（中间桩号取 10 倍数）与 1:1 坡比出图算量；陈益铖完成 1:1 岸坡稳定与基础埋深验算。",
        "施组概算闭环：植秀坚按新方案重做土石方平衡与施组；肖晟昱重算工程概算及弃土费（原 838.19 万仅供参考）。",
        "人工终检四步：Windows Word Ctrl+A→F9 刷新目录、评语页手签（签字栏保留下划线）、按需 --basemap 叠加奥维底图、合装全套 CAD 图册。",
    ]
    _add_bullets(slide, rx + 0.16, CONTENT_TOP + 0.54, col_w - 0.32, 4.90, next_items, size_pt=11.0, space_after_pt=9)


def _slide_22_acknowledgement(slide) -> None:
    _add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, fill_hex=PRIMARY)
    _add_rect(slide, 0, 0, SLIDE_W, 0.18, fill_hex=SECONDARY)
    _add_rect(slide, 0, SLIDE_H - 0.18, SLIDE_W, 0.18, fill_hex=ACCENT)

    _add_textbox(
        slide, 1.0, 1.45, SLIDE_W - 2.0, 1.05,
        "感谢各位评委老师聆听！",
        size_pt=40, bold=True, color_hex=WHITE, align=PP_ALIGN.CENTER, ea_font=EA_TITLE_FONT,
    )
    _add_textbox(
        slide, 1.2, 2.65, SLIDE_W - 2.4, 0.72,
        "恳请各位评委老师批评指正",
        size_pt=24, bold=True, color_hex="F6AD55", align=PP_ALIGN.CENTER, ea_font=EA_TITLE_FONT,
    )
    _add_rect(slide, 3.6, 3.60, SLIDE_W - 7.2, 0.04, fill_hex=SECONDARY)

    roster_str = "、".join(PROJECT_META["team_roster"])
    thanks_text = (
        f"衷心感谢{STUDENT_INFO.school}{STUDENT_INFO.college}指导教师{STUDENT_INFO.advisor_name}老师及各位评委老师在毕业设计期间的悉心指导，"
        f"感谢项目组全体成员（{roster_str}）在 6 周设计周期内的通力协作！\n\n"
        f"{STUDENT_INFO.graduation_year}  |  汇报人：{STUDENT_INFO.name}  |  学号：{STUDENT_INFO.student_id}  |  班级：{STUDENT_INFO.class_name}  |  {PROJECT_META['report_date']}"
    )
    _add_textbox(
        slide, 1.4, 4.00, SLIDE_W - 2.8, 2.30,
        thanks_text, size_pt=14.5, color_hex="E2E8F0", align=PP_ALIGN.CENTER, ea_font=EA_BODY_FONT,
    )


# ---------------------------------------------------------------------------
# 底层布局、字体与几何辅助函数
# ---------------------------------------------------------------------------

def _add_header(slide, badge: str, title: str) -> None:
    _add_rect(slide, 0, 0, SLIDE_W, SLIDE_H, fill_hex=WHITE)
    _add_rect(slide, 0, 0, SLIDE_W, 0.08, fill_hex=PRIMARY)
    _add_rect(slide, MARGIN_X, 0.30, 1.75, 0.42, fill_hex=SECONDARY)
    _add_textbox(
        slide, MARGIN_X, 0.32, 1.75, 0.38, badge,
        size_pt=12, bold=True, color_hex=WHITE, align=PP_ALIGN.CENTER, ea_font=EA_TITLE_FONT,
    )
    _add_textbox(
        slide, MARGIN_X + 1.92, 0.24, CONTENT_W - 1.92, 0.58, title,
        size_pt=22, bold=True, color_hex=PRIMARY, ea_font=EA_TITLE_FONT,
    )
    _add_rect(slide, MARGIN_X, 0.96, CONTENT_W, 0.03, fill_hex=PRIMARY)
    _add_rect(slide, MARGIN_X, 0.96, 2.10, 0.03, fill_hex=ACCENT)


def _add_footer(slide, page_no: int) -> None:
    _add_rect(slide, MARGIN_X, FOOTER_LINE_Y, CONTENT_W, 0.015, fill_hex=BORDER_LIGHT)
    _add_textbox(
        slide, MARGIN_X, FOOTER_TEXT_Y, 9.60, 0.32,
        f"{PROJECT_META['project_name']}毕业设计答辩汇报  |  {STUDENT_INFO.class_name} {STUDENT_INFO.name}（{STUDENT_INFO.student_id}）",
        size_pt=9.5, color_hex=TEXT_MUTED, ea_font=EA_BODY_FONT,
    )
    _add_textbox(
        slide, SLIDE_W - MARGIN_X - 1.80, FOOTER_TEXT_Y, 1.80, 0.32,
        f"{page_no} / {TOTAL_SLIDES}",
        size_pt=9.5, bold=True, color_hex=PRIMARY, align=PP_ALIGN.RIGHT, ea_font=EA_TITLE_FONT,
    )


def _add_rect(slide, left: float, top: float, width: float, height: float,
              fill_hex: str, border_hex: str | None = None, border_pt: float = 0.75):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(fill_hex)
    if border_hex is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = RGBColor.from_string(border_hex)
        shape.line.width = Pt(border_pt)
    return shape


def _add_card(slide, left: float, top: float, width: float, height: float,
              title: str, border_hex: str = PRIMARY, bg_hex: str = CARD_BG) -> None:
    _add_rect(slide, left, top, width, height, fill_hex=bg_hex, border_hex=BORDER_LIGHT, border_pt=0.75)
    _add_rect(slide, left, top, width, 0.44, fill_hex=border_hex)
    _add_textbox(
        slide, left + 0.16, top + 0.05, width - 0.32, 0.36, title,
        size_pt=13.5, bold=True, color_hex=WHITE, ea_font=EA_TITLE_FONT,
    )


def _add_placeholder_box(slide, left: float, top: float, width: float, height: float,
                         headline: str, subtext: str) -> None:
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor.from_string(CARD_BG)
    shape.line.color.rgb = RGBColor.from_string(ACCENT)
    shape.line.width = Pt(1.5)
    shape.line.dash_style = MSO_LINE_DASH_STYLE.DASH
    tf = shape.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.25)
    tf.margin_right = Inches(0.25)
    p1 = tf.paragraphs[0]
    p1.alignment = PP_ALIGN.CENTER
    p1.space_after = Pt(12)
    _set_run_font(p1.add_run(), headline, ea_font=EA_TITLE_FONT, size_pt=15.0, bold=True, color_hex=ACCENT)
    p2 = tf.add_paragraph()
    p2.alignment = PP_ALIGN.CENTER
    _set_run_font(p2.add_run(), subtext, ea_font=EA_BODY_FONT, size_pt=12.0, bold=False, color_hex=TEXT_MUTED)


def _add_image_fit(slide, img_path: Path, left: float, top: float, width: float, height: float,
                   placeholder_title: str) -> None:
    if not img_path.is_file():
        _add_placeholder_box(
            slide, left, top, width, height,
            f"【工程图件占位】\n{placeholder_title}",
            "请先运行 build_maps.py 生成 300 DPI 高清工程图后再重新生成 PPTX",
        )
        return
    _add_rect(slide, left, top, width, height, fill_hex=WHITE, border_hex=BORDER_LIGHT, border_pt=0.75)
    pad = 0.08
    box_w = width - 2 * pad
    box_h = height - 2 * pad
    with Image.open(img_path) as img:
        px_w, px_h = img.size
    scale = min(box_w / px_w, box_h / px_h)
    disp_w = px_w * scale
    disp_h = px_h * scale
    cx = left + pad + (box_w - disp_w) / 2
    cy = top + pad + (box_h - disp_h) / 2
    slide.shapes.add_picture(str(img_path), Inches(cx), Inches(cy), width=Inches(disp_w), height=Inches(disp_h))


def _add_textbox(slide, left: float, top: float, width: float, height: float, text: str,
                 size_pt: float = 13.0, bold: bool = False, color_hex: str = TEXT_DARK,
                 align: PP_ALIGN = PP_ALIGN.LEFT, ea_font: str = EA_BODY_FONT) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(4)
        _set_run_font(p.add_run(), line, ea_font=ea_font, size_pt=size_pt, bold=bold, color_hex=color_hex)


def _add_bullets(slide, left: float, top: float, width: float, height: float, items: list[str],
                 size_pt: float = 12.5, bullet: str = "▪ ", space_after_pt: float = 8.0,
                 color_hex: str = TEXT_DARK, ea_font: str = EA_BODY_FONT) -> None:
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.04)
    tf.margin_right = Inches(0.04)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    for idx, item in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after_pt)
        p.line_spacing = 1.18
        _set_run_font(p.add_run(), f"{bullet}{item}", ea_font=ea_font, size_pt=size_pt, bold=False, color_hex=color_hex)


def _add_styled_table(slide, left: float, top: float, width: float, height: float,
                      headers: list[str], rows: list[list[str]],
                      col_widths: list[float] | None = None, font_pt: float = 10.5) -> None:
    n_rows = len(rows) + 1
    n_cols = len(headers)
    table_shape = slide.shapes.add_table(n_rows, n_cols, Inches(left), Inches(top), Inches(width), Inches(height))
    table = table_shape.table

    if col_widths is not None:
        total_spec = sum(col_widths)
        for ci, cw in enumerate(col_widths):
            table.columns[ci].width = Inches(width * cw / total_spec)

    # 显式均分行高并在高密度表格下压缩上下内边距，防止 LibreOffice Impress 渲染越界
    row_h = height / n_rows
    v_pad = 0.015 if n_rows >= 10 else 0.025
    for ri in range(n_rows):
        table.rows[ri].height = Inches(row_h)

    for ci, head in enumerate(headers):
        cell = table.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = RGBColor.from_string(PRIMARY)
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        cell.margin_left = Inches(0.04)
        cell.margin_right = Inches(0.04)
        cell.margin_top = Inches(v_pad)
        cell.margin_bottom = Inches(v_pad)
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        _set_run_font(p.add_run(), head, ea_font=EA_TITLE_FONT, size_pt=font_pt, bold=True, color_hex=WHITE)

    for ri, row_vals in enumerate(rows, start=1):
        bg = WHITE if ri % 2 == 1 else CARD_BG
        for ci, val in enumerate(row_vals):
            cell = table.cell(ri, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = RGBColor.from_string(bg)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_left = Inches(0.04)
            cell.margin_right = Inches(0.04)
            cell.margin_top = Inches(v_pad)
            cell.margin_bottom = Inches(v_pad)
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci == 0 else PP_ALIGN.LEFT
            _set_run_font(p.add_run(), str(val), ea_font=EA_BODY_FONT, size_pt=font_pt, bold=False, color_hex=TEXT_DARK)


def _set_run_font(run, text: str, ea_font: str = EA_BODY_FONT, latin_font: str = LATIN_FONT,
                  size_pt: float = 13.0, bold: bool = False, color_hex: str = TEXT_DARK) -> None:
    """显式绑定 DrawingML a:latin 与东亚字体 a:ea，防止 Linux LibreOffice Impress 中文回退错位。"""
    run.text = text
    run.font.name = latin_font
    run.font.size = Pt(size_pt)
    run.font.bold = bold
    run.font.color.rgb = RGBColor.from_string(color_hex)
    r_pr = run._r.get_or_add_rPr()
    for tag, typeface in (("latin", latin_font), ("ea", ea_font), ("cs", latin_font)):
        el = r_pr.find(f"{{{A_NS}}}{tag}")
        if el is None:
            el = etree.SubElement(r_pr, f"{{{A_NS}}}{tag}")
        el.set("typeface", typeface)


if __name__ == "__main__":
    main()
