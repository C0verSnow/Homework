"""从化区城郊街黄场坑治理工程：工程特性汇总表、6周协同进度甘特图与核验台账 Excel 生成脚本。

借鉴开源项目与设计规范（仅借鉴成熟架构与排版经验，未直接复制第三方源码）：
- openpyxl (https://foss.heptapod.net/openpyxl/openpyxl): 纯 Python OOXML 电子表格引擎，
  负责多 Sheet 建模、真实 Excel 公式写入、单元格样式与打印页面适配。
- alchaincyf/huashu-excel (https://github.com/alchaincyf/huashu-excel): 报告型 Sheet 与
  数据型 Sheet 双轨排版规范（数据区禁合并单元格、冻结表头、全角中文列宽估算与动态行高）。
- haris-musa/excel-mcp-server (https://github.com/haris-musa/excel-mcp-server): 单元格区域
  批量样式封装、英文标准公式校验与多表统一管理思路。
- jmcnamara/XlsxWriter (https://github.com/jmcnamara/XlsxWriter): OOXML 横向打印适配参数与
  原生 Excel 英文公式语法参考。
"""

from __future__ import annotations

import argparse
import math
import unicodedata
from pathlib import Path
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.page import PageMargins
from openpyxl.worksheet.worksheet import Worksheet

try:
    from project_data import (
        BUDGET_TABLE,
        CHARACTERISTICS_SECTIONS,
        DISCREPANCIES,
        DREDGING_SCHEME_META,
        DREDGING_TABLE_1,
        GANTT_SCHEDULE,
        GEOLOGY_DATA,
        HYDROLOGY_DATA,
        OUTPUT_DIR,
        OUTPUT_FILES,
        PROJECT_META,
        REVETMENT_TABLE_2,
        STUDENT_INFO,
        TEAM_INTERFACES,
        validate_project_data,
    )
except ImportError:
    from .project_data import (
        BUDGET_TABLE,
        CHARACTERISTICS_SECTIONS,
        DISCREPANCIES,
        DREDGING_SCHEME_META,
        DREDGING_TABLE_1,
        GANTT_SCHEDULE,
        GEOLOGY_DATA,
        HYDROLOGY_DATA,
        OUTPUT_DIR,
        OUTPUT_FILES,
        PROJECT_META,
        REVETMENT_TABLE_2,
        STUDENT_INFO,
        TEAM_INTERFACES,
        validate_project_data,
    )

# 统一字体：标题/表头用 SimHei，数据/正文用 SimSun，配合 Ubuntu CI fontconfig 精确映射到 Noto CJK
FONT_HEADER_NAME = "SimHei"
FONT_BODY_NAME = "SimSun"

COLOR_NAVY = "1B365D"
COLOR_STEEL = "2B5B84"
COLOR_ICE = "EDF2F7"
COLOR_SUBHEADER = "D9E1F2"
COLOR_ZEBRA = "F7FAFC"
COLOR_AMBER_BG = "FFF4E5"
COLOR_AMBER_FG = "B45309"
COLOR_MINT_BG = "E6F4EA"
COLOR_MINT_FG = "1E6F50"
COLOR_TEXT = "1A202C"
COLOR_MUTED = "4A5568"
COLOR_WHITE = "FFFFFF"
COLOR_BORDER_LIGHT = "CBD5E0"
COLOR_BORDER_DARK = "1B365D"

FILL_TITLE = PatternFill(fill_type="solid", start_color=COLOR_NAVY, end_color=COLOR_NAVY)
FILL_META = PatternFill(fill_type="solid", start_color=COLOR_ICE, end_color=COLOR_ICE)
FILL_HEADER = PatternFill(fill_type="solid", start_color=COLOR_STEEL, end_color=COLOR_STEEL)
FILL_SECTION = PatternFill(fill_type="solid", start_color=COLOR_SUBHEADER, end_color=COLOR_SUBHEADER)
FILL_SUBTOTAL = PatternFill(fill_type="solid", start_color=COLOR_ICE, end_color=COLOR_ICE)
FILL_ZEBRA = PatternFill(fill_type="solid", start_color=COLOR_ZEBRA, end_color=COLOR_ZEBRA)
FILL_AMBER = PatternFill(fill_type="solid", start_color=COLOR_AMBER_BG, end_color=COLOR_AMBER_BG)
FILL_MINT = PatternFill(fill_type="solid", start_color=COLOR_MINT_BG, end_color=COLOR_MINT_BG)
FILL_WHITE = PatternFill(fill_type="solid", start_color=COLOR_WHITE, end_color=COLOR_WHITE)

FONT_TITLE = Font(name=FONT_HEADER_NAME, size=14, bold=True, color=COLOR_WHITE)
FONT_META = Font(name=FONT_BODY_NAME, size=9.5, bold=False, color=COLOR_TEXT)
FONT_NOTE = Font(name=FONT_BODY_NAME, size=9, bold=False, color=COLOR_MUTED)
FONT_THEAD = Font(name=FONT_HEADER_NAME, size=10, bold=True, color=COLOR_WHITE)
FONT_SECTION = Font(name=FONT_HEADER_NAME, size=10.5, bold=True, color=COLOR_NAVY)
FONT_BODY = Font(name=FONT_BODY_NAME, size=10, bold=False, color=COLOR_TEXT)
FONT_BODY_SMALL = Font(name=FONT_BODY_NAME, size=9.5, bold=False, color=COLOR_TEXT)
FONT_BOLD = Font(name=FONT_BODY_NAME, size=10, bold=True, color=COLOR_TEXT)
FONT_BOLD_NAVY = Font(name=FONT_BODY_NAME, size=10, bold=True, color=COLOR_NAVY)
FONT_AMBER = Font(name=FONT_BODY_NAME, size=10, bold=True, color=COLOR_AMBER_FG)
FONT_MINT = Font(name=FONT_BODY_NAME, size=10, bold=True, color=COLOR_MINT_FG)

SIDE_THIN = Side(border_style="thin", color=COLOR_BORDER_LIGHT)
SIDE_NAVY = Side(border_style="thin", color=COLOR_BORDER_DARK)
SIDE_MEDIUM = Side(border_style="medium", color=COLOR_BORDER_DARK)
SIDE_DOUBLE = Side(border_style="double", color=COLOR_BORDER_DARK)

BORDER_DATA = Border(left=SIDE_THIN, right=SIDE_THIN, top=SIDE_THIN, bottom=SIDE_THIN)
BORDER_HEADER = Border(left=SIDE_THIN, right=SIDE_THIN, top=SIDE_MEDIUM, bottom=SIDE_MEDIUM)
BORDER_SUBTOTAL = Border(left=SIDE_THIN, right=SIDE_THIN, top=SIDE_NAVY, bottom=SIDE_NAVY)
BORDER_TOTAL = Border(left=SIDE_THIN, right=SIDE_THIN, top=SIDE_NAVY, bottom=SIDE_DOUBLE)

ALIGN_CENTER = Alignment(horizontal="center", vertical="center", wrap_text=True)
ALIGN_LEFT = Alignment(horizontal="left", vertical="center", wrap_text=True)
ALIGN_RIGHT = Alignment(horizontal="right", vertical="center", wrap_text=True)

FMT_DEC2 = "#,##0.00"
FMT_DEC3 = "0.000"
FMT_FLOW = "0.0"
FMT_INT = "#,##0"
FMT_PCT = "0.00%"


def build_excel(output_dir: Path | None = None) -> Path:
    """校验单一数据源并生成含 5 个专业 Sheet 的工程特性表与 6 周进度甘特图工作簿。"""
    validate_project_data()

    target_dir = Path(output_dir) if output_dir is not None else OUTPUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / OUTPUT_FILES["characteristics_xlsx"].filename

    wb = Workbook()
    _build_characteristics_sheet(wb)
    _build_gantt_sheet(wb)
    _build_hydrology_verification_sheet(wb)
    _build_revetment_budget_sheet(wb)
    _build_discrepancy_interface_sheet(wb)

    wb.save(out_path)
    return out_path


def main(argv: list[str] | None = None) -> Path:
    parser = argparse.ArgumentParser(
        description="生成黄场坑治理工程特性汇总表、6周进度甘特图与多表核验工作簿（.xlsx）。"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=None,
        help="输出目录（默认使用 project_data.OUTPUT_DIR）。",
    )
    args = parser.parse_args(argv)
    out_path = build_excel(args.output_dir)
    print(f"已生成 Excel 工作簿：{out_path}")
    return out_path


def _build_characteristics_sheet(wb: Workbook) -> None:
    """Sheet 1：工程特性汇总表（报告型 Sheet，对照《广东指南》附录 A）。"""
    ws = wb.active
    ws.title = "工程特性汇总表"
    total_cols = 6

    _write_merged_banner(
        ws,
        row=1,
        end_col=total_cols,
        text=f"{PROJECT_META['project_name']}工程特性汇总表（对照《广东指南》附录A）",
        font=FONT_TITLE,
        fill=FILL_TITLE,
        align=ALIGN_CENTER,
        border=BORDER_HEADER,
    )
    _write_merged_banner(
        ws,
        row=2,
        end_col=total_cols,
        text=(
            f"编制单位：{STUDENT_INFO.school}{STUDENT_INFO.college}（{STUDENT_INFO.graduation_year}） | "
            f"专业班级：{STUDENT_INFO.major} {STUDENT_INFO.class_name} | "
            f"编制人：{STUDENT_INFO.name}（学号：{STUDENT_INFO.student_id}，序号：{STUDENT_INFO.seq_no}） | "
            f"指导教师：{STUDENT_INFO.advisor_name} | 日期：{PROJECT_META['report_date']}"
        ),
        font=FONT_META,
        fill=FILL_META,
        align=ALIGN_CENTER,
        border=BORDER_DATA,
    )
    _write_merged_banner(
        ws,
        row=3,
        end_col=total_cols,
        text=(
            f"编制说明：本表为{PROJECT_META['team_size']}人小组统一核数基准；清疏采用罗焕恒{PROJECT_META['dredging_section_count']}个控制断面"
            f"（约{PROJECT_META['dredging_spacing_m']} m间距，除起终点外中间桩号取10的整数倍）、清疏深度{PROJECT_META['dredging_depth_range_m']}"
            f"（设计河底{PROJECT_META['dredging_start_bed_m']:.2f}～{PROJECT_META['dredging_end_bed_m']:.2f} m，均坡{PROJECT_META['dredging_avg_slope_permille']:.2f}‰）新方案；"
            f"护坡坡比{PROJECT_META['preferred_slope_ratio']}；水文采{PROJECT_META['flood_method_adopted']}；{PROJECT_META['budget_reference_note']}。"
            "橙色高亮行含[待定稿核对]项，待对应专业核实定稿后替换。"
        ),
        font=FONT_NOTE,
        fill=FILL_WHITE,
        align=ALIGN_LEFT,
        border=BORDER_DATA,
    )

    headers = ["序号", "特性指标名称", "单位", "设计指标 / 数值", "口径状态", "编制依据与核对备注"]
    _write_header_row(ws, row=4, headers=headers)

    cur_row = 5
    data_start = cur_row
    for section in CHARACTERISTICS_SECTIONS:
        _write_merged_banner(
            ws,
            row=cur_row,
            end_col=total_cols,
            text=f"{section.section_no}、{section.title}",
            font=FONT_SECTION,
            fill=FILL_SECTION,
            align=ALIGN_LEFT,
            border=BORDER_SUBTOTAL,
        )
        cur_row += 1

        for idx, item in enumerate(section.items):
            is_pending = any(tok in (item.remark + item.value) for tok in ("[待", "[暂定"))
            status_text = "待队友定稿核对" if is_pending else "已冻结基准"
            row_fill = FILL_AMBER if is_pending else (FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE)
            values = [item.code, item.name, item.unit, item.value, status_text, item.remark]
            for col_idx, val in enumerate(values, start=1):
                align = ALIGN_CENTER if col_idx in (1, 3, 5) else ALIGN_LEFT
                if is_pending and col_idx in (5, 6):
                    font = FONT_AMBER
                elif not is_pending and col_idx == 5:
                    font = FONT_MINT
                else:
                    font = FONT_BODY
                _style_cell(ws, cur_row, col_idx, val, font=font, fill=row_fill, align=align, border=BORDER_DATA)
            cur_row += 1

    data_end = cur_row - 1
    r_frozen = cur_row
    _write_summary_row(
        ws,
        row=r_frozen,
        values=[
            "统计",
            "已冻结基准特性指标数",
            "项",
            f'=COUNTIF(E{data_start}:E{data_end},"已冻结基准")',
            "基准冻结",
            "全组第1～12章、图册及答辩PPT统一引用口径",
        ],
        num_cols={4: FMT_INT},
        center_cols=(1, 3, 5),
        fill=FILL_SUBTOTAL,
        border=BORDER_SUBTOTAL,
    )
    r_pending = cur_row + 1
    _write_summary_row(
        ws,
        row=r_pending,
        values=[
            "统计",
            "待队友定稿核对指标数",
            "项",
            f'=COUNTIF(E{data_start}:E{data_end},"待队友定稿核对")',
            "占位待定稿",
            "详见“跨文件差异与接口台账”中6名队友同步配合及待定稿项清单",
        ],
        num_cols={4: FMT_INT},
        center_cols=(1, 3, 5),
        fill=FILL_AMBER,
        border=BORDER_SUBTOTAL,
    )
    r_total = cur_row + 2
    _write_summary_row(
        ws,
        row=r_total,
        values=[
            "合计",
            "工程特性汇总表指标总计",
            "项",
            f"=SUM(D{r_frozen}:D{r_pending})",
            "7大分部",
            "对照《广东省中小河流治理工程设计指南（2019.9）》附录A全覆盖",
        ],
        num_cols={4: FMT_INT},
        center_cols=(1, 3, 5),
        fill=FILL_SECTION,
        border=BORDER_TOTAL,
    )

    ws.freeze_panes = "A5"
    _autofit_sheet(
        ws,
        min_widths={1: 8.0, 2: 28.0, 3: 12.0, 4: 34.0, 5: 16.0, 6: 38.0},
        max_widths={1: 10.0, 2: 34.0, 3: 15.0, 4: 44.0, 5: 18.0, 6: 48.0},
    )
    _configure_landscape_print(ws, title_rows="1:4")


def _build_gantt_sheet(wb: Workbook) -> None:
    """Sheet 2：6周协同进度甘特图（可视化甘特图 Sheet，含并发与主责公式统计）。"""
    ws = wb.create_sheet(title="6周协同进度甘特图")
    weeks = int(PROJECT_META["design_weeks"])
    week_start_col = 7
    week_end_col = week_start_col + weeks - 1
    deliv_col = week_end_col + 1
    mile_col = week_end_col + 2
    total_cols = mile_col

    _write_merged_banner(
        ws,
        row=1,
        end_col=total_cols,
        text=f"{PROJECT_META['project_name']}{weeks}周全组协同进度甘特图",
        font=FONT_TITLE,
        fill=FILL_TITLE,
        align=ALIGN_CENTER,
        border=BORDER_HEADER,
    )
    _write_merged_banner(
        ws,
        row=2,
        end_col=total_cols,
        text=(
            f"组长：{STUDENT_INFO.name}（{STUDENT_INFO.graduation_year} {STUDENT_INFO.class_name}，学号：{STUDENT_INFO.student_id}） | "
            f"指导教师：{STUDENT_INFO.advisor_name} | "
            f"小组成员（{PROJECT_META['team_size']}人）：{'、'.join(PROJECT_META['team_roster'])} | "
            "图例：● 实施周，★ 阶段里程碑交付周"
        ),
        font=FONT_META,
        fill=FILL_META,
        align=ALIGN_CENTER,
        border=BORDER_DATA,
    )

    left_headers = {1: "序号", 2: "工作阶段", 3: "协同任务内容", 4: "主责人", 5: "复核人", 6: "历时(周)"}
    for col_idx, text in left_headers.items():
        _style_cell(ws, 3, col_idx, text, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
        _style_cell(ws, 4, col_idx, None, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
        ws.merge_cells(start_row=3, start_column=col_idx, end_row=4, end_column=col_idx)

    for col_idx in range(week_start_col, week_end_col + 1):
        val = f"{weeks}周协同进度条（第1周～第{weeks}周）" if col_idx == week_start_col else None
        _style_cell(ws, 3, col_idx, val, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
        week_no = col_idx - week_start_col + 1
        _style_cell(ws, 4, col_idx, f"第{week_no}周", font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    ws.merge_cells(start_row=3, start_column=week_start_col, end_row=3, end_column=week_end_col)

    for col_idx, text in ((deliv_col, "核心交付物"), (mile_col, "里程碑节点")):
        _style_cell(ws, 3, col_idx, text, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
        _style_cell(ws, 4, col_idx, None, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
        ws.merge_cells(start_row=3, start_column=col_idx, end_row=4, end_column=col_idx)

    task_start = 5
    w_start_letter = get_column_letter(week_start_col)
    w_end_letter = get_column_letter(week_end_col)
    for idx, task in enumerate(GANTT_SCHEDULE):
        row = task_start + idx
        base_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        soft_hex = _soften_hex(task.color_hex, keep_ratio=0.40)
        bar_fill = PatternFill(fill_type="solid", start_color=soft_hex, end_color=soft_hex)

        _style_cell(ws, row, 1, task.seq, font=FONT_BODY, fill=base_fill, align=ALIGN_CENTER, border=BORDER_DATA, num_fmt=FMT_INT)
        _style_cell(ws, row, 2, task.phase, font=FONT_BOLD_NAVY, fill=base_fill, align=ALIGN_LEFT, border=BORDER_DATA)
        _style_cell(ws, row, 3, task.task, font=FONT_BODY, fill=base_fill, align=ALIGN_LEFT, border=BORDER_DATA)
        owner_font = FONT_BOLD_NAVY if STUDENT_INFO.name in task.owner else FONT_BODY
        _style_cell(ws, row, 4, task.owner, font=owner_font, fill=base_fill, align=ALIGN_CENTER, border=BORDER_DATA)
        _style_cell(ws, row, 5, task.reviewer, font=FONT_BODY, fill=base_fill, align=ALIGN_CENTER, border=BORDER_DATA)
        _style_cell(
            ws,
            row,
            6,
            f"=COUNTA({w_start_letter}{row}:{w_end_letter}{row})",
            font=FONT_BOLD,
            fill=base_fill,
            align=ALIGN_CENTER,
            border=BORDER_DATA,
            num_fmt=FMT_INT,
        )

        for week_no in range(1, weeks + 1):
            col_idx = week_start_col + week_no - 1
            if task.start_week <= week_no <= task.end_week:
                marker = "★" if week_no == task.end_week else "●"
                _style_cell(ws, row, col_idx, marker, font=FONT_BOLD, fill=bar_fill, align=ALIGN_CENTER, border=BORDER_DATA)
            else:
                _style_cell(ws, row, col_idx, None, font=FONT_BODY, fill=base_fill, align=ALIGN_CENTER, border=BORDER_DATA)

        _style_cell(ws, row, deliv_col, task.deliverable, font=FONT_BODY_SMALL, fill=base_fill, align=ALIGN_LEFT, border=BORDER_DATA)
        _style_cell(ws, row, mile_col, task.milestone, font=FONT_BOLD_NAVY, fill=base_fill, align=ALIGN_LEFT, border=BORDER_DATA)

    task_end = task_start + len(GANTT_SCHEDULE) - 1

    # 各周并发任务数动态公式统计行
    r_weekly = task_end + 1
    _style_cell(ws, r_weekly, 1, "并发", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_SUBTOTAL)
    _style_cell(ws, r_weekly, 2, "各周并发任务数", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_LEFT, border=BORDER_SUBTOTAL)
    _style_cell(ws, r_weekly, 3, "动态统计每周在研任务数量，识别关键负荷周", font=FONT_NOTE, fill=FILL_SUBTOTAL, align=ALIGN_LEFT, border=BORDER_SUBTOTAL)
    _style_cell(ws, r_weekly, 4, "任务总工时", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_SUBTOTAL)
    _style_cell(ws, r_weekly, 5, "合计(任务·周)", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_SUBTOTAL)
    _style_cell(
        ws,
        r_weekly,
        6,
        f"=SUM(F{task_start}:F{task_end})",
        font=FONT_BOLD_NAVY,
        fill=FILL_SUBTOTAL,
        align=ALIGN_CENTER,
        border=BORDER_SUBTOTAL,
        num_fmt=FMT_INT,
    )
    for col_idx in range(week_start_col, week_end_col + 1):
        col_let = get_column_letter(col_idx)
        _style_cell(
            ws,
            r_weekly,
            col_idx,
            f"=COUNTA({col_let}{task_start}:{col_let}{task_end})",
            font=FONT_BOLD_NAVY,
            fill=FILL_SUBTOTAL,
            align=ALIGN_CENTER,
            border=BORDER_SUBTOTAL,
            num_fmt=FMT_INT,
        )
    _style_cell(ws, r_weekly, deliv_col, "峰值周并发任务数（项）", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_RIGHT, border=BORDER_SUBTOTAL)
    _style_cell(
        ws,
        r_weekly,
        mile_col,
        f"=MAX({w_start_letter}{r_weekly}:{w_end_letter}{r_weekly})",
        font=FONT_BOLD_NAVY,
        fill=FILL_SUBTOTAL,
        align=ALIGN_CENTER,
        border=BORDER_SUBTOTAL,
        num_fmt=FMT_INT,
    )

    # 总任务数、冯宇浩主责数及协同覆盖 KPI 汇总行
    r_kpi = r_weekly + 1
    kpi_cells: list[tuple[int, Any, Font, Alignment, str | None]] = [
        (1, "汇总", FONT_BOLD_NAVY, ALIGN_CENTER, None),
        (2, "全组总任务数（项）", FONT_BOLD_NAVY, ALIGN_LEFT, None),
        (3, f"=COUNTA(C{task_start}:C{task_end})", FONT_BOLD_NAVY, ALIGN_CENTER, FMT_INT),
        (4, f"{STUDENT_INFO.name}主责/牵头数（项）", FONT_BOLD_NAVY, ALIGN_CENTER, None),
        (5, f'=COUNTIF(D{task_start}:D{task_end},"*{STUDENT_INFO.name}*")', FONT_BOLD_NAVY, ALIGN_CENTER, FMT_INT),
        (6, "主责占比", FONT_BOLD_NAVY, ALIGN_CENTER, None),
        (week_start_col, f"=E{r_kpi}/C{r_kpi}", FONT_BOLD_NAVY, ALIGN_CENTER, FMT_PCT),
        (week_start_col + 1, "复核覆盖", FONT_BOLD_NAVY, ALIGN_CENTER, None),
        (week_start_col + 2, f"=COUNTA(E{task_start}:E{task_end})", FONT_BOLD_NAVY, ALIGN_CENTER, FMT_INT),
        (week_start_col + 3, "设计周数", FONT_BOLD_NAVY, ALIGN_CENTER, None),
        (week_start_col + 4, weeks, FONT_BOLD_NAVY, ALIGN_CENTER, FMT_INT),
        (week_start_col + 5, "周均并发", FONT_BOLD_NAVY, ALIGN_CENTER, None),
        (deliv_col, f"=AVERAGE({w_start_letter}{r_weekly}:{w_end_letter}{r_weekly})", FONT_BOLD_NAVY, ALIGN_CENTER, FMT_DEC2),
        (mile_col, f"全组{PROJECT_META['team_size']}人闭环交付", FONT_MINT, ALIGN_CENTER, None),
    ]
    for col_idx, val, font, align, num_fmt in kpi_cells:
        _style_cell(ws, r_kpi, col_idx, val, font=font, fill=FILL_SECTION, align=align, border=BORDER_TOTAL, num_fmt=num_fmt)

    ws.freeze_panes = "A5"
    fixed_week_widths = {col_idx: 10.5 for col_idx in range(week_start_col, week_end_col + 1)}
    _autofit_sheet(
        ws,
        min_widths={1: 7.0, 2: 17.0, 3: 32.0, 4: 16.0, 5: 14.0, 6: 10.0, deliv_col: 30.0, mile_col: 22.0},
        max_widths={1: 8.0, 2: 20.0, 3: 38.0, 4: 18.0, 5: 16.0, 6: 11.0, deliv_col: 36.0, mile_col: 26.0},
        fixed_widths=fixed_week_widths,
    )
    _configure_landscape_print(ws, title_rows="1:4")


def _build_hydrology_verification_sheet(wb: Workbook) -> None:
    """Sheet 3：清淤与水面线核验表（上下拆分为13断面新方案清疏表 + 24断面原水面线适用性核验表）。"""
    ws = wb.create_sheet(title="清淤与水面线核验表")
    table6 = HYDROLOGY_DATA["waterline_channel_table_6"]
    table7 = HYDROLOGY_DATA["waterline_floodplain_table_7"]
    summary = HYDROLOGY_DATA["waterline_summary"]
    total_cols = 19

    # =========================================================================
    # 子表 A：罗焕恒 13 断面新方案清疏核验表（与原 24 断面水面线解耦）
    # =========================================================================
    _write_merged_banner(
        ws,
        row=1,
        end_col=total_cols,
        text=(
            f"子表A：罗焕恒{DREDGING_SCHEME_META['section_count']}断面正式清疏设计核验表"
            f"（约{DREDGING_SCHEME_META['nominal_spacing_m']} m间距，清疏深度{PROJECT_META['dredging_depth_range_m']}，加权均深{DREDGING_SCHEME_META['weighted_avg_depth_m']:.2f} m）"
            f" — {DREDGING_SCHEME_META['source_label']}"
        ),
        font=FONT_TITLE,
        fill=FILL_TITLE,
        align=ALIGN_CENTER,
        border=BORDER_HEADER,
    )
    _write_merged_banner(
        ws,
        row=2,
        end_col=total_cols,
        text=(
            f"核验规则：{PROJECT_META['station_rounding_rule']}；"
            f"起点设计河底{DREDGING_SCHEME_META['start_design_bed_m']:.2f} m、终点{DREDGING_SCHEME_META['end_design_bed_m']:.2f} m"
            f"（全段均坡{DREDGING_SCHEME_META['avg_slope_permille']:.2f}‰）；{DREDGING_SCHEME_META['outlet_culvert_invert_conflict']}"
        ),
        font=FONT_AMBER,
        fill=FILL_AMBER,
        align=ALIGN_LEFT,
        border=BORDER_DATA,
    )

    sub_a_headers = [
        "序号",
        "控制桩号",
        "里程(m)",
        "现状河底(m)",
        "设计河底(m)",
        "清疏深度(m)",
        "分段纵坡(‰)",
        "10倍数核验",
        "0.85~1.25核验",
        "单调无倒坡",
    ]
    for col_idx, text in enumerate(sub_a_headers, start=1):
        _style_cell(ws, 3, col_idx, text, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    for col_idx in range(11, total_cols + 1):
        val = "地勘淤积分区与复核说明" if col_idx == 11 else None
        _style_cell(ws, 3, col_idx, val, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    ws.merge_cells(start_row=3, start_column=11, end_row=3, end_column=total_cols)

    a_start = 4
    n_dredge = len(DREDGING_TABLE_1)
    for idx, s1 in enumerate(DREDGING_TABLE_1):
        row = a_start + idx
        is_start = idx == 0
        is_end = idx == n_dredge - 1
        is_max_d = abs(s1.dredging_depth_m - DREDGING_SCHEME_META["depth_max_m"]) < 1e-6
        if is_start:
            row_fill = FILL_AMBER
        elif is_max_d:
            row_fill = FILL_MINT
        else:
            row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE

        slope_val: Any = "—" if is_start else f"=(E{row}-E{row - 1})/(C{row}-C{row - 1})*1000"
        mod10_val: Any = "起终点免检" if (is_start or is_end) else f'=IF(MOD(C{row},10)=0,"合格","复核")'
        range_val = (
            f'=IF(AND(ROUND(F{row},2)>={DREDGING_SCHEME_META["depth_min_m"]:.2f},'
            f'ROUND(F{row},2)<={DREDGING_SCHEME_META["depth_max_m"]:.2f}),"合格","超限")'
        )
        mono_val: Any = "起点基准" if is_start else f'=IF(E{row}>E{row - 1},"递增合格","倒坡异常")'

        row_cells: list[tuple[Any, Alignment, Font, str | None]] = [
            (s1.seq, ALIGN_CENTER, FONT_BODY_SMALL, FMT_INT),
            (s1.station, ALIGN_CENTER, FONT_BOLD_NAVY if (is_start or is_end) else FONT_BODY_SMALL, None),
            (s1.chainage_m, ALIGN_RIGHT, FONT_BODY_SMALL, FMT_INT),
            (s1.existing_bed_m, ALIGN_RIGHT, FONT_BODY_SMALL, FMT_DEC2),
            (s1.design_bed_m, ALIGN_RIGHT, FONT_AMBER if is_start else FONT_BOLD_NAVY, FMT_DEC2),
            (f"=D{row}-E{row}", ALIGN_RIGHT, FONT_BOLD_NAVY, FMT_DEC2),
            (slope_val, ALIGN_CENTER if is_start else ALIGN_RIGHT, FONT_BOLD_NAVY, None if is_start else FMT_DEC2),
            (mod10_val, ALIGN_CENTER, FONT_MINT if not (is_start or is_end) else FONT_NOTE, None),
            (range_val, ALIGN_CENTER, FONT_MINT, None),
            (mono_val, ALIGN_CENTER, FONT_MINT if not is_start else FONT_NOTE, None),
        ]
        for col_idx, (val, align, font, num_fmt) in enumerate(row_cells, start=1):
            _style_cell(ws, row, col_idx, val, font=font, fill=row_fill, align=align, border=BORDER_DATA, num_fmt=num_fmt)
        for col_idx in range(11, total_cols + 1):
            note_val = s1.note if col_idx == 11 else None
            note_font = FONT_AMBER if is_start else FONT_BODY_SMALL
            _style_cell(ws, row, col_idx, note_val, font=note_font, fill=row_fill, align=ALIGN_LEFT, border=BORDER_DATA)
        ws.merge_cells(start_row=row, start_column=11, end_row=row, end_column=total_cols)

    a_end = a_start + n_dredge - 1
    a_mid_start = a_start + 1
    a_mid_end = a_end - 1
    r_a_max = a_end + 1
    r_a_min = a_end + 2
    r_a_avg = a_end + 3

    a_stat_specs = (
        (
            r_a_max,
            "MAX",
            "最大值核验",
            "MAX",
            f'=IF(COUNTIF(H{a_mid_start}:H{a_mid_end},"合格")={n_dredge - 2},"11中间桩全合格","需复核")',
            f'=IF(AND(ROUND(MIN(F{a_start}:F{a_end}),2)>={DREDGING_SCHEME_META["depth_min_m"]:.2f},ROUND(MAX(F{a_start}:F{a_end}),2)<={DREDGING_SCHEME_META["depth_max_m"]:.2f}),"0.85～1.25全达标","超限")',
            f'=IF(COUNTIF(J{a_mid_start}:J{a_end},"递增合格")={n_dredge - 1},"全程无倒坡","异常")',
            f"动态核验：最大清疏深度 1.25 m（中游较深淤积段 HCK1+200～HCK1+800 绿色行），终点设计河底 {DREDGING_SCHEME_META['end_design_bed_m']:.2f} m",
            BORDER_SUBTOTAL,
            None,
            FONT_MINT,
        ),
        (
            r_a_min,
            "MIN",
            "最小值核验",
            "MIN",
            f'=IF(ABS(E{a_start}-{DREDGING_SCHEME_META["start_design_bed_m"]:.2f})<0.001,"起点39.86闭合","异常")',
            f'=IF(ABS(E{a_end}-{DREDGING_SCHEME_META["end_design_bed_m"]:.2f})<0.001,"终点46.17闭合","异常")',
            f"=(E{a_end}-E{a_start})/(C{a_end}-C{a_start})*1000",
            f"动态核验：最小清疏深度 0.85 m，起点设计河底 {DREDGING_SCHEME_META['start_design_bed_m']:.2f} m，全段均坡 = (46.17-39.86)/2313×1000 = {DREDGING_SCHEME_META['avg_slope_permille']:.2f}‰",
            BORDER_SUBTOTAL,
            FMT_DEC2,
            FONT_BOLD_NAVY,
        ),
        (
            r_a_avg,
            "AVG",
            "平均值/接顺核验",
            "AVERAGE",
            f"=COUNT(A{a_start}:A{a_end})",
            f"=E{a_start}-{DREDGING_SCHEME_META['outlet_culvert_invert_m']:.2f}",
            f'=IF(I{r_a_avg}<0,"低于涵洞底板需复核","接顺合格")',
            f"左侧数值分别为：控制断面数(13)、起点河底相对下游涵洞1底板40.71 m高差(-0.85 m)；全长按地勘分区加权平均清疏深度 {DREDGING_SCHEME_META['weighted_avg_depth_m']:.2f} m，待罗焕恒复核接顺",
            BORDER_TOTAL,
            None,
            FONT_AMBER,
        ),
    )
    for (
        row,
        tag,
        label,
        func_name,
        col_h_val,
        col_i_val,
        col_j_val,
        note_text,
        border,
        col_j_fmt,
        col_j_font,
    ) in a_stat_specs:
        _style_cell(ws, row, 1, tag, font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=border)
        _style_cell(ws, row, 2, label, font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_LEFT, border=border)
        for col_idx in range(3, 8):
            col_let = get_column_letter(col_idx)
            rng_start = a_mid_start if col_idx == 7 else a_start
            num_fmt = FMT_INT if col_idx == 3 else FMT_DEC2
            _style_cell(
                ws,
                row,
                col_idx,
                f"={func_name}({col_let}{rng_start}:{col_let}{a_end})",
                font=FONT_BOLD_NAVY,
                fill=FILL_SUBTOTAL,
                align=ALIGN_RIGHT,
                border=border,
                num_fmt=num_fmt,
            )
        h_fmt = FMT_INT if tag == "AVG" else None
        i_fmt = FMT_DEC2 if tag == "AVG" else None
        h_font = FONT_BOLD_NAVY if tag == "AVG" else FONT_MINT
        i_font = FONT_AMBER if tag == "AVG" else FONT_MINT
        _style_cell(ws, row, 8, col_h_val, font=h_font, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=border, num_fmt=h_fmt)
        _style_cell(ws, row, 9, col_i_val, font=i_font, fill=FILL_AMBER if tag == "AVG" else FILL_SUBTOTAL, align=ALIGN_RIGHT if tag == "AVG" else ALIGN_CENTER, border=border, num_fmt=i_fmt)
        _style_cell(ws, row, 10, col_j_val, font=col_j_font, fill=FILL_AMBER if tag == "AVG" else FILL_SUBTOTAL, align=ALIGN_RIGHT if col_j_fmt else ALIGN_CENTER, border=border, num_fmt=col_j_fmt)
        for col_idx in range(11, total_cols + 1):
            val = note_text if col_idx == 11 else None
            _style_cell(ws, row, col_idx, val, font=FONT_AMBER if tag == "AVG" else FONT_NOTE, fill=FILL_AMBER if tag == "AVG" else FILL_SUBTOTAL, align=ALIGN_LEFT, border=border)
        ws.merge_cells(start_row=row, start_column=11, end_row=row, end_column=total_cols)

    # =========================================================================
    # 子表 B：原指导书参考水面线（表 6 归槽 / 表 7 漫滩，24 断面）适用性核验表
    # =========================================================================
    r_b_title = r_a_avg + 2
    _write_merged_banner(
        ws,
        row=r_b_title,
        end_col=total_cols,
        text="子表B：原指导书参考水面线（表6归槽 / 表7漫滩，24断面）适用性核验表（仅作原口径对照）",
        font=FONT_TITLE,
        fill=FILL_TITLE,
        align=ALIGN_CENTER,
        border=BORDER_HEADER,
    )
    r_b_warn = r_b_title + 1
    _write_merged_banner(
        ws,
        row=r_b_warn,
        end_col=total_cols,
        text=(
            "适用性警示：因新方案起点设计河底 39.86 m 低于下游箱涵进口底板 40.71 m（低 0.85 m），"
            "原水面线不可直接套用，待罗焕恒复核箱涵接顺并更新水面线；表内同时区分归槽 P=20% 最大降幅 1.25 m 与 P=10% 最大降幅 1.38 m。"
        ),
        font=FONT_AMBER,
        fill=FILL_AMBER,
        align=ALIGN_LEFT,
        border=BORDER_DATA,
    )

    sub_b_headers = [
        "序号",
        "原表桩号",
        "里程(m)",
        "现状河底(m)",
        "原表6/7设计河底(m)",
        "归槽P20现状(m)",
        "归槽P20设计(m)",
        "归槽P20降幅(m)",
        "归槽P10现状(m)",
        "归槽P10设计(m)",
        "归槽P10降幅(m)",
        "漫滩P20现状(m)",
        "漫滩P20设计(m)",
        "漫滩P20降幅(m)",
        "漫滩P10现状(m)",
        "漫滩P10设计(m)",
        "漫滩P10降幅(m)",
        "左岸岸顶(m)",
        "右岸岸顶(m)",
    ]
    r_b_head = r_b_warn + 1
    _write_header_row(ws, row=r_b_head, headers=sub_b_headers)

    b_start = r_b_head + 1
    village_row = b_start
    for idx, (s6, s7) in enumerate(zip(table6, table7)):
        row = b_start + idx
        is_village = abs(s7.p20_design_m - summary["village_floodplain_p20_design_m"]) < 1e-6 and "0+693" in s7.station
        if is_village:
            village_row = row
        row_fill = FILL_MINT if is_village else (FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE)

        row_values: list[Any] = [
            s6.seq,
            s6.station,
            s6.chainage_m,
            s6.existing_bed_m,
            s6.design_bed_m,
            s6.p20_existing_m,
            s6.p20_design_m,
            f"=F{row}-G{row}",
            s6.p10_existing_m,
            s6.p10_design_m,
            f"=I{row}-J{row}",
            s7.p20_existing_m,
            s7.p20_design_m,
            f"=L{row}-M{row}",
            s7.p10_existing_m,
            s7.p10_design_m,
            f"=O{row}-P{row}",
            s7.left_bank_m,
            s7.right_bank_m,
        ]
        formula_cols = {8, 11, 14, 17}
        for col_idx, val in enumerate(row_values, start=1):
            if col_idx == 1:
                align, num_fmt = ALIGN_CENTER, FMT_INT
            elif col_idx == 2:
                align, num_fmt = ALIGN_CENTER, None
            elif col_idx == 3:
                align, num_fmt = ALIGN_RIGHT, FMT_INT
            else:
                align, num_fmt = ALIGN_RIGHT, FMT_DEC2
            font = FONT_BOLD_NAVY if (col_idx in formula_cols or is_village) else FONT_BODY_SMALL
            _style_cell(ws, row, col_idx, val, font=font, fill=row_fill, align=align, border=BORDER_DATA, num_fmt=num_fmt)

    b_end = b_start + len(table6) - 1

    # 子表 B 底部 MAX / MIN / AVERAGE 动态公式核验行
    stat_rows: dict[str, int] = {}
    for offset, (tag, label, func_name, border) in enumerate(
        (
            ("MAX", "最大值核验(24断面)", "MAX", BORDER_SUBTOTAL),
            ("MIN", "最小值核验(24断面)", "MIN", BORDER_SUBTOTAL),
            ("AVG", "平均值核验(24断面)", "AVERAGE", BORDER_TOTAL),
        )
    ):
        row = b_end + 1 + offset
        stat_rows[tag] = row
        _style_cell(ws, row, 1, tag, font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=border)
        _style_cell(ws, row, 2, label, font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_LEFT, border=border)
        for col_idx in range(3, len(sub_b_headers) + 1):
            col_let = get_column_letter(col_idx)
            num_fmt = FMT_INT if col_idx == 3 else FMT_DEC2
            _style_cell(
                ws,
                row,
                col_idx,
                f"={func_name}({col_let}{b_start}:{col_let}{b_end})",
                font=FONT_BOLD_NAVY,
                fill=FILL_SUBTOTAL,
                align=ALIGN_RIGHT,
                border=border,
                num_fmt=num_fmt,
            )

    # 附表 1：表 4 推理公式法 vs 综合单位线法对比小表
    r_f4_title = stat_rows["AVG"] + 2
    _write_merged_banner(
        ws,
        row=r_f4_title,
        end_col=total_cols,
        text="附表1（表4）：设计洪水计算方法对比核验（两法差值须<20%，采纳方法②推理公式法）",
        font=FONT_SECTION,
        fill=FILL_SECTION,
        align=ALIGN_LEFT,
        border=BORDER_SUBTOTAL,
    )

    f4_headers = [
        "方法号",
        "计算方法",
        "P=20%洪峰(m³/s)",
        "P=10%洪峰(m³/s)",
        "是否采纳",
        "P=20%公式差值",
        "P=10%公式差值",
        "规范(<20%)判定",
        "原表P20印制差",
        "原表P10印制差",
    ]
    r_f4_head = r_f4_title + 1
    for col_idx, text in enumerate(f4_headers, start=1):
        _style_cell(ws, r_f4_head, col_idx, text, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    for col_idx in range(11, total_cols + 1):
        val = "采纳依据" if col_idx == 11 else None
        _style_cell(ws, r_f4_head, col_idx, val, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    ws.merge_cells(start_row=r_f4_head, start_column=11, end_row=r_f4_head, end_column=total_cols)

    methods = HYDROLOGY_DATA["design_flood_table_4"]
    printed_diff = HYDROLOGY_DATA["design_flood_printed_diff_pct"]
    r_m1 = r_f4_head + 1
    r_m2 = r_f4_head + 2
    for row, method in ((r_m1, methods[0]), (r_m2, methods[1])):
        row_fill = FILL_MINT if method.adopted else FILL_WHITE
        vals = [
            method.method_no,
            method.method_name,
            method.p20_q_m3s,
            method.p10_q_m3s,
            "采纳主口径" if method.adopted else "校验对照",
            f"=ABS(C{r_m1}-C{r_m2})/MAX(C{r_m1},C{r_m2})" if method.adopted else None,
            f"=ABS(D{r_m1}-D{r_m2})/MAX(D{r_m1},D{r_m2})" if method.adopted else None,
            f'=IF(AND(F{r_m2}<0.2,G{r_m2}<0.2),"通过(<20%)","超限")' if method.adopted else None,
            printed_diff["p20"] / 100.0 if method.adopted else None,
            printed_diff["p10"] / 100.0 if method.adopted else None,
        ]
        for col_idx, val in enumerate(vals, start=1):
            if col_idx in (1, 5, 8):
                align = ALIGN_CENTER
            elif col_idx in (3, 4, 6, 7, 9, 10):
                align = ALIGN_RIGHT
            else:
                align = ALIGN_LEFT
            if col_idx == 1:
                num_fmt = FMT_INT
            elif col_idx in (3, 4):
                num_fmt = FMT_FLOW
            elif col_idx in (6, 7, 9, 10):
                num_fmt = FMT_PCT
            else:
                num_fmt = None
            font = FONT_MINT if (method.adopted and col_idx in (5, 8)) else (FONT_BOLD if method.adopted else FONT_BODY_SMALL)
            _style_cell(ws, row, col_idx, val, font=font, fill=row_fill, align=align, border=BORDER_DATA, num_fmt=num_fmt)
        for col_idx in range(11, total_cols + 1):
            basis_val = method.basis if col_idx == 11 else None
            _style_cell(ws, row, col_idx, basis_val, font=FONT_BOLD if method.adopted else FONT_BODY_SMALL, fill=row_fill, align=ALIGN_LEFT, border=BORDER_DATA)
        ws.merge_cells(start_row=row, start_column=11, end_row=row, end_column=total_cols)

    # 附表 2：水面线降幅与 0+700 村庄段防洪达标核验小表（同时核验 P=20% 1.25 m 与 P=10% 1.38 m）
    r_wl_title = r_m2 + 2
    _write_merged_banner(
        ws,
        row=r_wl_title,
        end_col=total_cols,
        text="附表2：原指导书水面线降幅动态核验（严格区分归槽 P=20% 最大 1.25 m 与 P=10% 最大 1.38 m）",
        font=FONT_SECTION,
        fill=FILL_SECTION,
        align=ALIGN_LEFT,
        border=BORDER_SUBTOTAL,
    )

    r_wl_head = r_wl_title + 1
    wl_head_cols = ["序号", "核验指标", "公式计算值(m)", "指导书基准(m)", "差值(m)", "核验判定"]
    for col_idx, text in enumerate(wl_head_cols, start=1):
        _style_cell(ws, r_wl_head, col_idx, text, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    for col_idx in range(7, total_cols + 1):
        val = "口径说明与适用性警示" if col_idx == 7 else None
        _style_cell(ws, r_wl_head, col_idx, val, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    ws.merge_cells(start_row=r_wl_head, start_column=7, end_row=r_wl_head, end_column=total_cols)

    check_items = [
        (1, "归槽P=20%平均降幅", f"=H{stat_rows['AVG']}", summary["channel_p20_avg_drop_m"], "24断面原参考归槽P=20%平均降幅闭合"),
        (
            2,
            "归槽P=20%最大降幅",
            f"=H{stat_rows['MAX']}",
            summary["channel_p20_max_drop_m"],
            f"5年一遇归槽最大降幅为 {summary['channel_p20_max_drop_m']:.2f} m（HCK0+693桥3处），严禁与P=10%的1.38 m混用",
        ),
        (3, "归槽P=10%平均降幅", f"=K{stat_rows['AVG']}", summary["channel_p10_avg_drop_m"], "24断面原参考归槽P=10%平均降幅闭合"),
        (
            4,
            "归槽P=10%最大降幅",
            f"=K{stat_rows['MAX']}",
            summary["channel_p10_max_drop_m"],
            f"10年一遇归槽最大降幅原表未修约印 {summary['channel_p10_max_drop_m']:.2f} m，两位相减存在0.01 m修约尾差",
        ),
        (5, "漫滩P=20%平均降幅(原主)", f"=N{stat_rows['AVG']}", summary["floodplain_p20_avg_drop_m"], "原参考漫滩主口径24断面平均降幅闭合"),
        (6, "漫滩P=20%最大降幅(原主)", f"=N{stat_rows['MAX']}", summary["floodplain_p20_max_drop_m"], "出现在上游HCK2+202断面"),
        (
            7,
            "0+700村庄安全超高(原参考)",
            f"={summary['village_house_ground_min_m']:.2f}-M{village_row}",
            summary["village_freeboard_min_m"],
            f"原参考设计水位低于民房{summary['village_house_ground_min_m']:.2f}～{summary['village_house_ground_max_m']:.2f} m；因新方案起点39.86 m低于涵洞1底板40.71 m，待罗焕恒复核",
        ),
    ]
    for offset, (seq, label, calc_formula, ref_val, note) in enumerate(check_items):
        row = r_wl_head + 1 + offset
        fill = FILL_MINT if seq in (2, 7) else (FILL_ZEBRA if offset % 2 == 1 else FILL_WHITE)
        judge = f'=IF(C{row}>0,"原参考达标(待复核)","超标")' if seq == 7 else f'=IF(ABS(E{row})<=0.02,"闭合","偏差")'
        vals = [seq, label, calc_formula, ref_val, f"=C{row}-D{row}", judge]
        for col_idx, val in enumerate(vals, start=1):
            align = ALIGN_CENTER if col_idx in (1, 6) else (ALIGN_RIGHT if col_idx in (3, 4, 5) else ALIGN_LEFT)
            num_fmt = FMT_INT if col_idx == 1 else (FMT_DEC2 if col_idx in (3, 4, 5) else None)
            font = FONT_MINT if col_idx == 6 else (FONT_BOLD_NAVY if seq in (2, 4) and col_idx in (2, 3, 4) else FONT_BODY_SMALL)
            _style_cell(ws, row, col_idx, val, font=font, fill=fill, align=align, border=BORDER_DATA, num_fmt=num_fmt)
        for col_idx in range(7, total_cols + 1):
            note_val = note if col_idx == 7 else None
            _style_cell(ws, row, col_idx, note_val, font=FONT_BODY_SMALL, fill=fill, align=ALIGN_LEFT, border=BORDER_DATA)
        ws.merge_cells(start_row=row, start_column=7, end_row=row, end_column=total_cols)

    r_wl_note = r_wl_head + len(check_items) + 1
    _write_merged_banner(
        ws,
        row=r_wl_note,
        end_col=total_cols,
        text=f"表注：{summary['applicability_warning']}",
        font=FONT_AMBER,
        fill=FILL_AMBER,
        align=ALIGN_LEFT,
        border=BORDER_TOTAL,
    )

    ws.freeze_panes = "A4"
    # 为全部公式列设置保底宽度，防止 LibreOffice Calc 重算后显示 ###
    min_widths = {
        1: 7.5,
        2: 20.0,
        3: 11.5,
        4: 12.0,
        5: 13.5,
        6: 12.5,
        7: 12.5,
        8: 13.0,
        9: 13.5,
        10: 13.5,
    }
    max_widths = {
        1: 9.0,
        2: 24.0,
        3: 13.5,
        4: 14.5,
        5: 16.0,
        6: 15.0,
        7: 15.0,
        8: 16.0,
        9: 16.0,
        10: 16.0,
    }
    for col_idx in range(11, total_cols + 1):
        min_widths[col_idx] = 11.0
        max_widths[col_idx] = 14.5
    _autofit_sheet(ws, min_widths=min_widths, max_widths=max_widths, base_row_h=19.5, line_h=14.5)
    _configure_landscape_print(ws, title_rows=None)


def _build_revetment_budget_sheet(wb: Workbook) -> None:
    """Sheet 4：护岸分段与838.19万概算表（数据型 Sheet，禁合并单元格，冻结首行）。"""
    ws = wb.create_sheet(title=f"护岸分段与{PROJECT_META['total_investment_wan']:.2f}万概算表")

    # 上半部分：指导书表 2 护岸分段 10 段明细 + SUM / SUMIF 动态汇总
    rev_headers = [
        "序号",
        "岸别",
        "桩号范围",
        "起点里程(m)",
        "终点里程(m)",
        "护岸长度(m)",
        "护岸形式",
        "结构型式与边坡",
        "备注与口径说明",
    ]
    _write_header_row(ws, row=1, headers=rev_headers)

    rev_start = 2
    for idx, seg in enumerate(REVETMENT_TABLE_2):
        row = rev_start + idx
        row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        vals = [
            seg.seq,
            seg.bank,
            seg.station_range,
            seg.start_m,
            seg.end_m,
            seg.length_m,
            seg.form_code,
            f"{seg.structure_type}（{seg.slope_ratio}）",
            seg.remark,
        ]
        for col_idx, val in enumerate(vals, start=1):
            if col_idx in (1, 2, 7):
                align = ALIGN_CENTER
            elif col_idx in (4, 5, 6):
                align = ALIGN_RIGHT
            else:
                align = ALIGN_LEFT
            num_fmt = FMT_INT if col_idx in (1, 4, 5, 6) else None
            _style_cell(ws, row, col_idx, val, font=FONT_BODY, fill=row_fill, align=align, border=BORDER_DATA, num_fmt=num_fmt)

    rev_end = rev_start + len(REVETMENT_TABLE_2) - 1
    r_rev_tot = rev_end + 1
    r_left = r_rev_tot + 1
    r_right = r_rev_tot + 2
    r_gabion = r_rev_tot + 3
    r_pile = r_rev_tot + 4
    r_wall = r_rev_tot + 5

    _write_summary_row(
        ws,
        row=r_rev_tot,
        values=[
            "合计",
            "两岸总计",
            f"表2全部{len(REVETMENT_TABLE_2)}段",
            None,
            None,
            f"=SUM(F{rev_start}:F{rev_end})",
            f"=F{r_rev_tot}/1000",
            "折合总长(km)与分岸/分型校验",
            f'=IF(AND(ABS(F{r_rev_tot}-(F{r_left}+F{r_right}))<0.001,ABS(F{r_rev_tot}-(F{r_gabion}+F{r_pile}+F{r_wall}))<0.001),"左右岸与三型式双重闭合","存在偏差")',
        ],
        num_cols={6: FMT_INT, 7: FMT_DEC3},
        center_cols=(1, 2, 3),
        fill=FILL_SECTION,
        border=BORDER_TOTAL,
    )

    rev_breakdown_rows = [
        (r_left, "分岸", "左岸", "SUMIF按左岸汇总", f'=SUMIF(B{rev_start}:B{rev_end},"左岸",F{rev_start}:F{rev_end})', "左岸占比", "对应表2第1～5段"),
        (r_right, "分岸", "右岸", "SUMIF按右岸汇总", f'=SUMIF(B{rev_start}:B{rev_end},"右岸",F{rev_start}:F{rev_end})', "右岸占比", "对应表2第6～10段"),
        (r_gabion, "分型", "护岸形式一", "双层格宾石笼+草皮护坡", f'=SUMIF(G{rev_start}:G{rev_end},"护岸形式一",F{rev_start}:F{rev_end})', "全线格宾占比", PROJECT_META["gabion_spec"]),
        (r_pile, "分型", "护岸形式二", "旧方案仿木桩（已取消）", f'=SUMIF(G{rev_start}:G{rev_end},"护岸形式二",F{rev_start}:F{rev_end})', "已并入格宾", "全线改双层格宾，不计仿木桩"),
        (r_wall, "分型", "护岸形式三", "旧方案埋石砼挡墙（已取消）", f'=SUMIF(G{rev_start}:G{rev_end},"护岸形式三",F{rev_start}:F{rev_end})', "已并入格宾", "全线改双层格宾，不计埋石砼挡墙"),
    ]
    for row, tag, key_label, desc, sumif_formula, ratio_desc, note in rev_breakdown_rows:
        _write_summary_row(
            ws,
            row=row,
            values=[tag, key_label, desc, None, None, sumif_formula, f"=F{row}/$F${r_rev_tot}", ratio_desc, note],
            num_cols={6: FMT_INT, 7: FMT_PCT},
            center_cols=(1, 2),
            fill=FILL_SUBTOTAL if tag == "分岸" else FILL_WHITE,
            border=BORDER_SUBTOTAL if row == r_wall else BORDER_DATA,
        )

    # 下半部分：指导书附件 5 总概算表 25 行明细 + SUM 核验 + 房建 3.00 万与 0.01 万尾差核对行
    r_b_banner = r_wall + 2
    _style_cell(ws, r_b_banner, 1, "概算表", font=FONT_SECTION, fill=FILL_SECTION, align=ALIGN_CENTER, border=BORDER_SUBTOTAL)
    _style_cell(ws, r_b_banner, 2, "总概算明细", font=FONT_SECTION, fill=FILL_SECTION, align=ALIGN_LEFT, border=BORDER_SUBTOTAL)
    _style_cell(ws, r_b_banner, 3, BUDGET_TABLE["standard"], font=FONT_NOTE, fill=FILL_SECTION, align=ALIGN_LEFT, border=BORDER_SUBTOTAL)
    for col_idx in range(4, 8):
        _style_cell(ws, r_b_banner, col_idx, None, font=FONT_NOTE, fill=FILL_SECTION, align=ALIGN_LEFT, border=BORDER_SUBTOTAL)
    _style_cell(ws, r_b_banner, 8, BUDGET_TABLE["price_level_date"], font=FONT_NOTE, fill=FILL_SECTION, align=ALIGN_LEFT, border=BORDER_SUBTOTAL)
    _style_cell(
        ws,
        r_b_banner,
        9,
        f"参考总投资：{PROJECT_META['total_investment_wan']:.2f} 万元（仅作指导书参考，新概算待肖晟昱重算）",
        font=FONT_AMBER,
        fill=FILL_AMBER,
        align=ALIGN_LEFT,
        border=BORDER_SUBTOTAL,
    )

    r_b_head = r_b_banner + 1
    budget_headers = [
        "分部代码",
        "序号",
        "工程或费用名称",
        "建安工程费(万元)",
        "设备购置费(万元)",
        "独立费用(万元)",
        "公式核验合计(万元)",
        "原表印制合计(万元)",
        "编制说明与尾差核对",
    ]
    _write_header_row(ws, row=r_b_head, headers=budget_headers)

    items = BUDGET_TABLE["items"]
    b_start = r_b_head + 1
    row_by_index = {i: b_start + i for i in range(len(items))}

    part_detail_rows: dict[str, list[int]] = {}
    part_subtotal_row: dict[str, int] = {}
    r_housing = b_start
    sub_item = items[0]
    for i, item in enumerate(items):
        row = row_by_index[i]
        if item.part_code in ("P1", "P4", "P5", "SPEC"):
            if item.is_subtotal:
                part_subtotal_row[item.part_code] = row
            else:
                part_detail_rows.setdefault(item.part_code, []).append(row)
        else:
            part_subtotal_row[item.part_code] = row
        if "施工房屋" in item.name:
            r_housing = row
        if item.part_code == "SUB":
            sub_item = item

    r_p1 = part_subtotal_row["P1"]
    r_p4 = part_subtotal_row["P4"]
    r_p5 = part_subtotal_row["P5"]
    r_sub = part_subtotal_row["SUB"]
    r_res = part_subtotal_row["RES"]
    r_main = part_subtotal_row["MAIN"]
    r_spec = part_subtotal_row["SPEC"]
    r_total = part_subtotal_row["TOTAL"]
    reserve_rate = BUDGET_TABLE["rates"]["basic_reserve_pct"] / 100.0

    for i, item in enumerate(items):
        row = row_by_index[i]
        is_housing = row == r_housing
        is_total = item.part_code == "TOTAL"

        d_val: Any = item.construction_wan
        e_val: Any = item.equipment_wan
        f_val: Any = item.independent_wan
        g_val: Any = f"=SUM(D{row}:F{row})"

        if item.part_code in ("P1", "P4", "P5") and item.is_subtotal:
            d_s, d_e = min(part_detail_rows[item.part_code]), max(part_detail_rows[item.part_code])
            d_val = f"=SUM(D{d_s}:D{d_e})"
            e_val = f"=SUM(E{d_s}:E{d_e})"
            f_val = f"=SUM(F{d_s}:F{d_e})"
            g_val = f"=SUM(G{d_s}:G{d_e})"
        elif item.part_code == "SUB":
            d_val = f"=D{r_p1}+D{r_p4}+D{r_p5}"
            e_val = f"=E{r_p1}+E{r_p4}+E{r_p5}"
            f_val = f"=F{r_p1}+F{r_p4}+F{r_p5}"
            g_val = f"=SUM(D{row}:F{row})"
        elif item.part_code == "RES":
            d_val, e_val, f_val = None, None, None
            g_val = f"=ROUND(G{r_sub}*{reserve_rate:.4f},2)"
        elif item.part_code == "MAIN":
            d_val, e_val, f_val = None, None, None
            g_val = f"=G{r_sub}+G{r_res}"
        elif item.part_code == "SPEC" and item.is_subtotal:
            d_s, d_e = min(part_detail_rows["SPEC"]), max(part_detail_rows["SPEC"])
            d_val, e_val, f_val = None, None, None
            g_val = f"=SUM(G{d_s}:G{d_e})"
        elif item.part_code == "SPEC" and not item.is_subtotal:
            d_val, e_val, f_val = None, None, None
            g_val = item.total_wan
        elif is_total:
            d_val, e_val, f_val = None, None, None
            g_val = f"=G{r_main}+G{r_spec}"

        if is_total:
            row_fill, border, font = FILL_SECTION, BORDER_TOTAL, FONT_BOLD_NAVY
        elif is_housing:
            row_fill, border, font = FILL_AMBER, BORDER_DATA, FONT_AMBER
        elif item.is_subtotal:
            row_fill, border, font = FILL_SUBTOTAL, BORDER_SUBTOTAL, FONT_BOLD_NAVY
        else:
            row_fill, border, font = (FILL_ZEBRA if i % 2 == 1 else FILL_WHITE), BORDER_DATA, FONT_BODY

        vals = [item.part_code, item.seq, item.name, d_val, e_val, f_val, g_val, item.total_wan, item.remark]
        for col_idx, val in enumerate(vals, start=1):
            if col_idx in (1, 2):
                align, num_fmt = ALIGN_CENTER, None
            elif col_idx in (4, 5, 6, 7, 8):
                align, num_fmt = ALIGN_RIGHT, FMT_DEC2
            else:
                align, num_fmt = ALIGN_LEFT, None
            cell_font = FONT_BODY if (is_housing and col_idx in (1, 2)) else font
            _style_cell(ws, row, col_idx, val, font=cell_font, fill=row_fill, align=align, border=border, num_fmt=num_fmt)

    # 施工房屋 3.00 万倒推补全核对行 + 0.01 万四舍五入尾差核对行
    rounding = BUDGET_TABLE["rounding_notes"]
    recovered_wan = rounding["temp_housing_recovered_wan"]
    tail_wan = abs(rounding["independent_sum_diff_wan"])
    r_chk1 = r_total + 1
    other_p4_refs = [f"D{r}" for r in part_detail_rows["P4"] if r != r_housing]
    _write_summary_row(
        ws,
        row=r_chk1,
        values=[
            "核对1",
            "房建补全",
            "施工房屋建筑工程截断“3.”倒推补全核验（第四部分合计减其余4项）",
            f"=H{r_p4}-SUM({','.join(other_p4_refs)})",
            None,
            None,
            f"=D{r_chk1}-D{r_housing}",
            recovered_wan,
            f'=IF(ABS(D{r_chk1}-H{r_chk1})<0.001,"倒推补全{recovered_wan:.2f}万元与第四部分严格闭合","异常")',
        ],
        num_cols={4: FMT_DEC2, 7: FMT_DEC2, 8: FMT_DEC2},
        center_cols=(1, 2),
        fill=FILL_AMBER,
        border=BORDER_SUBTOTAL,
    )

    # 原表一至五部分建安与独立费存在正负抵消四舍五入尾差，总投资严格闭合
    r_chk2 = r_chk1 + 1
    _write_summary_row(
        ws,
        row=r_chk2,
        values=[
            "核对2",
            "尾差核对",
            "原始表分项四舍五入尾差核对（建安尾差 / 独立费尾差 / 抵消净差 / 总投资差）",
            f"={sub_item.construction_wan:.2f}-D{r_sub}",
            None,
            f"=H{r_p5}-F{r_p5}",
            f"=D{r_chk2}+F{r_chk2}",
            f"=G{r_total}-H{r_total}",
            f'=IF(AND(ABS(G{r_chk2})<0.001,ABS(H{r_chk2})<0.001),"±{tail_wan:.2f}万元尾差正负抵消，总投资{PROJECT_META["total_investment_wan"]:.2f}万元闭合","存在未闭合差额")',
        ],
        num_cols={4: FMT_DEC2, 6: FMT_DEC2, 7: FMT_DEC2, 8: FMT_DEC2},
        center_cols=(1, 2),
        fill=FILL_MINT,
        border=BORDER_TOTAL,
    )

    r_note = r_chk2 + 1
    _style_cell(ws, r_note, 1, "说明", font=FONT_BOLD_NAVY, fill=FILL_META, align=ALIGN_CENTER, border=BORDER_DATA)
    _style_cell(ws, r_note, 2, "尾差说明", font=FONT_BOLD_NAVY, fill=FILL_META, align=ALIGN_CENTER, border=BORDER_DATA)
    _style_cell(ws, r_note, 3, rounding["explanation"], font=FONT_NOTE, fill=FILL_META, align=ALIGN_LEFT, border=BORDER_DATA)
    for col_idx in range(4, 9):
        _style_cell(ws, r_note, col_idx, None, font=FONT_NOTE, fill=FILL_META, align=ALIGN_LEFT, border=BORDER_DATA)
    _style_cell(ws, r_note, 9, PROJECT_META["budget_reference_note"], font=FONT_AMBER, fill=FILL_AMBER, align=ALIGN_LEFT, border=BORDER_DATA)

    ws.freeze_panes = "A2"
    _autofit_sheet(
        ws,
        min_widths={1: 10.0, 2: 12.0, 3: 32.0, 4: 15.0, 5: 15.0, 6: 15.0, 7: 16.0, 8: 22.0, 9: 38.0},
        max_widths={1: 12.0, 2: 14.0, 3: 40.0, 4: 17.0, 5: 17.0, 6: 17.0, 7: 18.0, 8: 28.0, 9: 46.0},
    )
    _configure_landscape_print(ws, title_rows=None)


def _build_discrepancy_interface_sheet(wb: Workbook) -> None:
    """Sheet 5：跨文件差异与接口台账（9 处差异 + 6 名队友接口及同步配合事项 + 地勘钻孔与细砂参数摘要）。"""
    ws = wb.create_sheet(title="跨文件差异与接口台账")
    total_cols = 10

    _write_merged_banner(
        ws,
        row=1,
        end_col=total_cols,
        text=f"{PROJECT_META['project_name']}跨文件差异台账、{PROJECT_META['team_size']}人团队接口与地勘参数核对",
        font=FONT_TITLE,
        fill=FILL_TITLE,
        align=ALIGN_CENTER,
        border=BORDER_HEADER,
    )
    _write_merged_banner(
        ws,
        row=2,
        end_col=total_cols,
        text=(
            f"统筹负责人：{STUDENT_INFO.name}（{STUDENT_INFO.graduation_year} {STUDENT_INFO.class_name}，学号：{STUDENT_INFO.student_id}） | "
            f"指导教师：{STUDENT_INFO.advisor_name} | 热插拔目录：chapters/ | 统一基准：以新13断面方案与本台账决议为准"
        ),
        font=FONT_META,
        fill=FILL_META,
        align=ALIGN_CENTER,
        border=BORDER_DATA,
    )

    # 第一部分：9 处跨文件差异
    _write_merged_banner(
        ws,
        row=3,
        end_col=total_cols,
        text=f"一、原始资料跨文件差异与全组统一口径台账（共{len(DISCREPANCIES)}处）",
        font=FONT_SECTION,
        fill=FILL_SECTION,
        align=ALIGN_LEFT,
        border=BORDER_SUBTOTAL,
    )

    disc_headers = {1: "序号", 2: "差异主题", 3: "原始资料冲突描述", 6: "全组统一执行口径", 9: "处理责任人", 10: "影响范围"}
    for col_idx in range(1, total_cols + 1):
        _style_cell(ws, 4, col_idx, disc_headers.get(col_idx), font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    ws.merge_cells("C4:E4")
    ws.merge_cells("F4:H4")

    disc_start = 5
    for idx, rec in enumerate(DISCREPANCIES):
        row = disc_start + idx
        row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        cell_map = {
            1: (rec.seq, ALIGN_CENTER, FONT_BOLD_NAVY, FMT_INT),
            2: (rec.topic, ALIGN_LEFT, FONT_BOLD, None),
            3: (rec.source_conflict, ALIGN_LEFT, FONT_BODY_SMALL, None),
            6: (rec.unified_convention, ALIGN_LEFT, FONT_BODY_SMALL, None),
            9: (rec.owner, ALIGN_CENTER, FONT_BODY_SMALL, None),
            10: (rec.impact_scope, ALIGN_LEFT, FONT_BODY_SMALL, None),
        }
        for col_idx in range(1, total_cols + 1):
            val, align, font, num_fmt = cell_map.get(col_idx, (None, ALIGN_LEFT, FONT_BODY_SMALL, None))
            _style_cell(ws, row, col_idx, val, font=font, fill=row_fill, align=align, border=BORDER_DATA, num_fmt=num_fmt)
        ws.merge_cells(start_row=row, start_column=3, end_row=row, end_column=5)
        ws.merge_cells(start_row=row, start_column=6, end_row=row, end_column=8)

    disc_end = disc_start + len(DISCREPANCIES) - 1
    r_disc_sum = disc_end + 1
    disc_sum_vals = {
        1: ("统计", ALIGN_CENTER, None),
        2: ("差异总处数（处）", ALIGN_LEFT, None),
        3: (f"=COUNTA(A{disc_start}:A{disc_end})", ALIGN_CENTER, FMT_INT),
        4: ("已统口径（处）", ALIGN_CENTER, None),
        5: (f"=COUNTA(F{disc_start}:F{disc_end})", ALIGN_CENTER, FMT_INT),
        6: ("全部9处差异均已冻结统一口径，同步固化至工程特性表、正文、Excel与答辩PPT", ALIGN_LEFT, None),
    }
    for col_idx in range(1, total_cols + 1):
        val, align, num_fmt = disc_sum_vals.get(col_idx, (None, ALIGN_LEFT, None))
        _style_cell(ws, r_disc_sum, col_idx, val, font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=align, border=BORDER_TOTAL, num_fmt=num_fmt)
    ws.merge_cells(start_row=r_disc_sum, start_column=6, end_row=r_disc_sum, end_column=total_cols)

    # 第二部分：6 名队友热插拔、互审接口与新方案同步配合事项台账
    r_team_sec = r_disc_sum + 2
    _write_merged_banner(
        ws,
        row=r_team_sec,
        end_col=total_cols,
        text=f"二、{len(TEAM_INTERFACES)}名队友章节热插拔接口、待定稿核对项与新方案同步配合事项台账",
        font=FONT_SECTION,
        fill=FILL_SECTION,
        align=ALIGN_LEFT,
        border=BORDER_SUBTOTAL,
    )

    r_team_head = r_team_sec + 1
    team_headers = [
        "队友姓名",
        "学号",
        "分工角色",
        "负责章节",
        "热插拔文件名（chapters/）",
        "配套计算表与图件",
        "交付节点",
        "交叉复核人",
        "待定稿核对项",
        "新方案同步配合事项",
    ]
    _write_header_row(ws, row=r_team_head, headers=team_headers)

    team_start = r_team_head + 1
    for idx, rec in enumerate(TEAM_INTERFACES):
        row = team_start + idx
        row_fill = FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE
        support_text = "\n".join(f"• {name}" for name in rec.support_files)
        vals = [
            rec.member_name,
            rec.student_id,
            rec.role,
            rec.chapters,
            rec.dropin_docx_filename,
            support_text,
            rec.due_label,
            rec.reviewer,
            rec.placeholder_items,
            rec.sync_action_item,
        ]
        for col_idx, val in enumerate(vals, start=1):
            align = ALIGN_CENTER if col_idx in (1, 2, 7, 8) else ALIGN_LEFT
            if col_idx == 1:
                font, fill = FONT_BOLD_NAVY, row_fill
            elif col_idx == 9:
                font, fill = FONT_AMBER, FILL_AMBER
            elif col_idx == 10:
                font, fill = FONT_MINT, FILL_MINT
            else:
                font, fill = FONT_BODY_SMALL, row_fill
            _style_cell(ws, row, col_idx, val, font=font, fill=fill, align=align, border=BORDER_DATA)

    team_end = team_start + len(TEAM_INTERFACES) - 1
    r_team_sum = team_end + 1
    team_sum_cells: list[tuple[int, Any, Alignment, str | None]] = [
        (1, "统计", ALIGN_CENTER, None),
        (2, "队友接口数（人）", ALIGN_CENTER, None),
        (3, f"=COUNTA(A{team_start}:A{team_end})", ALIGN_CENTER, FMT_INT),
        (4, "含组长全组人数", ALIGN_CENTER, None),
        (5, f"=C{r_team_sum}+1", ALIGN_CENTER, FMT_INT),
        (6, "第5周初交付（人）", ALIGN_RIGHT, None),
        (7, f'=COUNTIF(G{team_start}:G{team_end},"第5周初")', ALIGN_CENTER, FMT_INT),
        (8, "第5周末交付（人）", ALIGN_CENTER, None),
        (9, f'=COUNTIF(G{team_start}:G{team_end},"第5周末")', ALIGN_CENTER, FMT_INT),
        (10, f"=COUNTA(J{team_start}:J{team_end})", ALIGN_CENTER, FMT_INT),
    ]
    for col_idx, val, align, num_fmt in team_sum_cells:
        _style_cell(ws, r_team_sum, col_idx, val, font=FONT_BOLD_NAVY, fill=FILL_SECTION, align=align, border=BORDER_TOTAL, num_fmt=num_fmt)

    # 第三部分：地勘钻孔（ZK5 标贯空白核验）与 ②-1 细砂摩擦系数分场景摘要
    r_geo_sec = r_team_sum + 2
    _write_merged_banner(
        ws,
        row=r_geo_sec,
        end_col=total_cols,
        text="三、地勘钻孔台账（ZK5标贯按原表空白）与②-1细砂摩擦系数分场景核对摘要",
        font=FONT_SECTION,
        fill=FILL_SECTION,
        align=ALIGN_LEFT,
        border=BORDER_SUBTOTAL,
    )
    r_geo_head = r_geo_sec + 1
    geo_headers = [
        "序号",
        "钻孔编号",
        "孔深(m)",
        "孔口高程(m)",
        "CGCS2000 X(m)",
        "CGCS2000 Y(m)",
        "标贯次数",
        "施工日期",
        "岩土参数选用说明",
    ]
    for col_idx, text in enumerate(geo_headers, start=1):
        _style_cell(ws, r_geo_head, col_idx, text, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    _style_cell(ws, r_geo_head, 10, None, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)
    ws.merge_cells(start_row=r_geo_head, start_column=9, end_row=r_geo_head, end_column=10)

    bh_start = r_geo_head + 1
    fine_sand = next(sl for sl in GEOLOGY_DATA["soil_layers_table_3_13"] if sl.layer_code == "②-1")
    for idx, bh in enumerate(GEOLOGY_DATA["boreholes_table_1_2"]):
        row = bh_start + idx
        is_zk5 = bh.spt_count is None
        row_fill = FILL_AMBER if is_zk5 else (FILL_ZEBRA if idx % 2 == 1 else FILL_WHITE)
        bh_note = (
            "按地勘原表1-2：ZK5标贯次数栏保持空白（严禁填0）"
            if is_zk5
            else (
                fine_sand.special_friction_note
                if idx == 0
                else (GEOLOGY_DATA["param_usage_note"] if idx == 1 else "地勘原表1-2实测钻孔记录")
            )
        )
        bh_vals: list[tuple[Any, Alignment, str | None]] = [
            (bh.seq, ALIGN_CENTER, FMT_INT),
            (bh.code, ALIGN_CENTER, None),
            (bh.depth_m, ALIGN_RIGHT, FMT_DEC2),
            (bh.ground_elev_m, ALIGN_RIGHT, FMT_DEC2),
            (bh.cgcs_x_m, ALIGN_RIGHT, FMT_DEC3),
            (bh.cgcs_y_m, ALIGN_RIGHT, FMT_DEC3),
            # ZK5.spt_count 为 None 时写入空白单元格，严禁写 0
            (bh.spt_count, ALIGN_CENTER, FMT_INT if bh.spt_count is not None else None),
            (bh.start_date, ALIGN_CENTER, None),
        ]
        for col_idx, (val, align, num_fmt) in enumerate(bh_vals, start=1):
            font = FONT_AMBER if (is_zk5 and col_idx in (2, 7)) else FONT_BODY_SMALL
            _style_cell(ws, row, col_idx, val, font=font, fill=row_fill, align=align, border=BORDER_DATA, num_fmt=num_fmt)
        _style_cell(ws, row, 9, bh_note, font=FONT_AMBER if is_zk5 else FONT_BODY_SMALL, fill=row_fill, align=ALIGN_LEFT, border=BORDER_DATA)
        _style_cell(ws, row, 10, None, font=FONT_BODY_SMALL, fill=row_fill, align=ALIGN_LEFT, border=BORDER_DATA)
        ws.merge_cells(start_row=row, start_column=9, end_row=row, end_column=10)

    bh_end = bh_start + len(GEOLOGY_DATA["boreholes_table_1_2"]) - 1
    r_bh_sum = bh_end + 1
    _style_cell(ws, r_bh_sum, 1, "合计", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_TOTAL)
    _style_cell(ws, r_bh_sum, 2, f"=COUNTA(B{bh_start}:B{bh_end})", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_TOTAL, num_fmt=FMT_INT)
    _style_cell(ws, r_bh_sum, 3, f"=SUM(C{bh_start}:C{bh_end})", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_RIGHT, border=BORDER_TOTAL, num_fmt=FMT_DEC2)
    _style_cell(ws, r_bh_sum, 4, "总进尺142.50 m", font=FONT_NOTE, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_TOTAL)
    _style_cell(ws, r_bh_sum, 5, "细砂通用f=0.45", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_TOTAL)
    _style_cell(ws, r_bh_sum, 6, "排水涵专项f=0.40", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_TOTAL)
    _style_cell(ws, r_bh_sum, 7, f"=SUM(G{bh_start}:G{bh_end})", font=FONT_BOLD_NAVY, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_TOTAL, num_fmt=FMT_INT)
    _style_cell(ws, r_bh_sum, 8, "非空合计25次", font=FONT_MINT, fill=FILL_SUBTOTAL, align=ALIGN_CENTER, border=BORDER_TOTAL)
    _style_cell(ws, r_bh_sum, 9, GEOLOGY_DATA["param_usage_note"], font=FONT_NOTE, fill=FILL_SUBTOTAL, align=ALIGN_LEFT, border=BORDER_TOTAL)
    _style_cell(ws, r_bh_sum, 10, None, font=FONT_NOTE, fill=FILL_SUBTOTAL, align=ALIGN_LEFT, border=BORDER_TOTAL)
    ws.merge_cells(start_row=r_bh_sum, start_column=9, end_row=r_bh_sum, end_column=10)

    ws.freeze_panes = "A5"
    _autofit_sheet(
        ws,
        min_widths={1: 10.0, 2: 16.0, 3: 22.0, 4: 22.0, 5: 30.0, 6: 30.0, 7: 13.0, 8: 14.0, 9: 30.0, 10: 32.0},
        max_widths={1: 12.0, 2: 20.0, 3: 26.0, 4: 26.0, 5: 36.0, 6: 36.0, 7: 15.0, 8: 16.0, 9: 36.0, 10: 38.0},
    )
    _configure_landscape_print(ws, title_rows="1:2")


def _style_cell(
    ws: Worksheet,
    row: int,
    col: int,
    value: Any,
    *,
    font: Font = FONT_BODY,
    fill: PatternFill = FILL_WHITE,
    align: Alignment = ALIGN_LEFT,
    border: Border = BORDER_DATA,
    num_fmt: str | None = None,
) -> None:
    cell = ws.cell(row=row, column=col)
    if value is not None:
        cell.value = value
    cell.font = font
    cell.fill = fill
    cell.alignment = align
    cell.border = border
    if num_fmt is not None:
        cell.number_format = num_fmt


def _write_merged_banner(
    ws: Worksheet,
    *,
    row: int,
    end_col: int,
    text: str,
    font: Font,
    fill: PatternFill,
    align: Alignment,
    border: Border,
) -> None:
    for col_idx in range(1, end_col + 1):
        val = text if col_idx == 1 else None
        _style_cell(ws, row, col_idx, val, font=font, fill=fill, align=align, border=border)
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)


def _write_header_row(ws: Worksheet, *, row: int, headers: list[str]) -> None:
    for col_idx, text in enumerate(headers, start=1):
        _style_cell(ws, row, col_idx, text, font=FONT_THEAD, fill=FILL_HEADER, align=ALIGN_CENTER, border=BORDER_HEADER)


def _write_summary_row(
    ws: Worksheet,
    *,
    row: int,
    values: list[Any],
    num_cols: dict[int, str],
    center_cols: tuple[int, ...],
    fill: PatternFill,
    border: Border,
) -> None:
    for col_idx, val in enumerate(values, start=1):
        if col_idx in num_cols:
            align, num_fmt = ALIGN_RIGHT, num_cols[col_idx]
        elif col_idx in center_cols:
            align, num_fmt = ALIGN_CENTER, None
        else:
            align, num_fmt = ALIGN_LEFT, None
        _style_cell(ws, row, col_idx, val, font=FONT_BOLD_NAVY, fill=fill, align=align, border=border, num_fmt=num_fmt)


def _soften_hex(color_hex: str, keep_ratio: float = 0.40) -> str:
    """将饱和主题色按比例混白，生成柔和且保证深色文字高对比度的甘特条底色。"""
    clean = color_hex.lstrip("#").upper()
    r = int(clean[0:2], 16)
    g = int(clean[2:4], 16)
    b = int(clean[4:6], 16)
    soft_r = round(r * keep_ratio + 255 * (1.0 - keep_ratio))
    soft_g = round(g * keep_ratio + 255 * (1.0 - keep_ratio))
    soft_b = round(b * keep_ratio + 255 * (1.0 - keep_ratio))
    return f"{soft_r:02X}{soft_g:02X}{soft_b:02X}"


def _display_width(text: str) -> float:
    """按中文全角 2.15 倍、西文 1.05 倍估算 Excel 字符列宽。"""
    width = 0.0
    for ch in text:
        ea = unicodedata.east_asian_width(ch)
        width += 2.15 if ea in ("W", "F") else 1.05
    return width


def _autofit_sheet(
    ws: Worksheet,
    *,
    min_widths: dict[int, float] | None = None,
    max_widths: dict[int, float] | None = None,
    fixed_widths: dict[int, float] | None = None,
    default_min_w: float = 8.0,
    default_max_w: float = 42.0,
    base_row_h: float = 21.0,
    line_h: float = 15.5,
) -> None:
    min_w_map = min_widths or {}
    max_w_map = max_widths or {}
    fixed_w_map = fixed_widths or {}

    merged_ranges = list(ws.merged_cells.ranges)
    horiz_span_map: dict[tuple[int, int], tuple[int, int]] = {}
    for rng in merged_ranges:
        if rng.max_col > rng.min_col:
            for r in range(rng.min_row, rng.max_row + 1):
                for c in range(rng.min_col, rng.max_col + 1):
                    horiz_span_map[(r, c)] = (rng.min_col, rng.max_col)

    col_widths: dict[int, float] = {}
    for col_idx in range(1, ws.max_column + 1):
        col_widths[col_idx] = fixed_w_map.get(col_idx, min_w_map.get(col_idx, default_min_w))

    for row in ws.iter_rows():
        for cell in row:
            if cell.column in fixed_w_map or cell.value is None:
                continue
            text = str(cell.value)
            if text.startswith("="):
                continue
            if (cell.row, cell.column) in horiz_span_map:
                continue
            lines = text.splitlines() or [""]
            est = max(_display_width(line) for line in lines) + 3.0
            cap = max_w_map.get(cell.column, default_max_w)
            col_widths[cell.column] = max(col_widths[cell.column], min(est, cap))

    for col_idx, width in col_widths.items():
        ws.column_dimensions[get_column_letter(col_idx)].width = round(width, 1)

    for row in ws.iter_rows():
        row_idx = row[0].row
        max_lines = 1
        max_font_pt = 10.0
        for cell in row:
            if cell.font and cell.font.size:
                max_font_pt = max(max_font_pt, float(cell.font.size))
            if cell.value is None:
                continue
            text = str(cell.value)
            if text.startswith("="):
                continue
            span = horiz_span_map.get((cell.row, cell.column))
            if span is not None:
                if cell.column != span[0]:
                    continue
                eff_w = sum(col_widths.get(c, default_min_w) for c in range(span[0], span[1] + 1)) - 2.0
            else:
                eff_w = col_widths.get(cell.column, default_min_w) - 2.0
            eff_w = max(eff_w, 6.0)
            lines = 0
            for seg in text.splitlines() or [""]:
                lines += max(1, math.ceil(_display_width(seg) / eff_w))
            max_lines = max(max_lines, lines)

        effective_line_h = max(line_h, max_font_pt * 1.45)
        ws.row_dimensions[row_idx].height = round(max(base_row_h, max_lines * effective_line_h + 6.0), 1)


def _configure_landscape_print(ws: Worksheet, *, title_rows: str | None = "1:1") -> None:
    """配置 A4 横向适应单页宽打印；openpyxl 必须同时开启 fitToPage 才生效。"""
    ws.page_setup.orientation = ws.ORIENTATION_LANDSCAPE
    ws.page_setup.paperSize = ws.PAPERSIZE_A4
    ws.sheet_properties.pageSetUpPr.fitToPage = True
    ws.page_setup.fitToWidth = 1
    ws.page_setup.fitToHeight = 0
    ws.print_options.horizontalCentered = True
    if title_rows:
        ws.print_title_rows = title_rows
    ws.page_margins = PageMargins(left=0.4, right=0.4, top=0.5, bottom=0.5, header=0.2, footer=0.2)
    ws.views.sheetView[0].showGridLines = True


if __name__ == "__main__":
    main()
