"""Export consolidated 《水利工程造价》实训 .xlsx and .docx deliverables for each student."""

import argparse
import os
import tempfile
from pathlib import Path
from typing import Any, Dict, List, Tuple

from docx import Document
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from budget_calc import compute_student_budget
from budget_data import STUDENTS, TUNNEL_STANDALONE_QUOTA_KEYS
from consolidate_reports import (
    FINAL_DOCX_NAME,
    FINAL_XLSX_NAME,
    OTHER_DOCX_SUFFIX,
    consolidate_student_dir,
)

THIN = Side(border_style="thin", color="000000")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEADER_FILL = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
SUBHEADER_FILL = PatternFill(start_color="EDF2F8", end_color="EDF2F8", fill_type="solid")
TITLE_FONT = Font(name="宋体", size=14, bold=True)
SECTION_TITLE_FONT = Font(name="宋体", size=12, bold=True)
SUBTITLE_FONT = Font(name="宋体", size=10, bold=False)
HEADER_FONT = Font(name="宋体", size=10, bold=True)
BODY_FONT = Font(name="宋体", size=10)
BOLD_BODY_FONT = Font(name="宋体", size=10, bold=True)
SOURCE_FONT = Font(name="宋体", size=9)


def _student_file_tag(student: Any) -> str:
    return f"{student.seq_no or student.student_id}{student.name}"


RIGHT_TRACE_HEADERS = [
    ["编号", "一", "（一）", "1"],
    ["名称及规格", "直接费", "基本直接费", "人工费"],
]
RIGHT_TRACE_SOURCES = {
    "building": [
        "《水利工程设计概(估)算编制规定（工程部分）》第66、86页",
        "《水利工程设计概(估)算编制规定（工程部分）》第66、86页",
        "《水利工程设计概(估)算编制规定（工程部分）》第66、79页（表4-1）、第86页",
    ],
    "install": [
        "《水利工程设计概(估)算编制规定（工程部分）》第66、87页",
        "《水利工程设计概(估)算编制规定（工程部分）》第66、87页",
        "《水利工程设计概(估)算编制规定（工程部分）》第66、79页（表4-1）、第87页",
    ],
    "general": [
        "《水利工程设计概(估)算编制规定（工程部分）》第66、86-87页",
        "《水利工程设计概(估)算编制规定（工程部分）》第66、86-87页",
        "《水利工程设计概(估)算编制规定（工程部分）》第66、79页（表4-1）",
    ],
}


def _append_right_trace_table(ws, start_row: int, start_col: int, trace_kind: str = "general") -> None:
    """Write an independent 3x4 traceability table with book/page citations."""
    trace_rows = [*RIGHT_TRACE_HEADERS, ["数据来源", *RIGHT_TRACE_SOURCES[trace_kind]]]
    for r_offset, row_vals in enumerate(trace_rows):
        r_idx = start_row + r_offset
        for c_offset, val in enumerate(row_vals):
            c_idx = start_col + c_offset
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = SOURCE_FONT if r_offset == 2 else BODY_FONT
            cell.border = BORDER
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    if (ws.row_dimensions[start_row + 2].height or 0) < 36:
        ws.row_dimensions[start_row + 2].height = 36
    for c_offset in range(4):
        col_letter = get_column_letter(start_col + c_offset)
        min_width = 12 if c_offset == 0 else 24
        cur_width = ws.column_dimensions[col_letter].width or 0
        if cur_width < min_width:
            ws.column_dimensions[col_letter].width = min_width


def _append_source_note(ws, end_col: int, note: str, height: int = 28) -> None:
    """Append a merged data-source footnote row right below the table."""
    row = ws.max_row + 1
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
    for col_idx in range(1, end_col + 1):
        cell = ws.cell(row=row, column=col_idx)
        cell.border = BORDER
        if col_idx == 1:
            cell.value = f"数据来源：{note}"
            cell.font = SOURCE_FONT
            cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
    ws.row_dimensions[row].height = height


def export_split_student_files(student: Any, student_dir: Path) -> List[Path]:
    """Generate the intermediate split xlsx tables and 其他有关文件等资料.docx for one student."""
    os.makedirs(student_dir, exist_ok=True)
    data = compute_student_budget(student)
    files = _export_student_xlsx(data, student_dir)
    files.append(_export_student_docx(data, student_dir))
    return files


def export_all(base_output_dir: str = "output") -> List[Path]:
    """Generate consolidated 《水利工程造价》实训.xlsx and .docx for all students."""
    out_root = Path(base_output_dir)
    all_files: List[Path] = []
    for student in STUDENTS:
        tag = _student_file_tag(student)
        student_dir = out_root / tag
        with tempfile.TemporaryDirectory() as tmp_dir:
            tmp_path = Path(tmp_dir)
            export_split_student_files(student, tmp_path)
            xlsx_path, docx_path = consolidate_student_dir(tmp_path, student_dir, student)
            all_files.extend([xlsx_path, docx_path])
    return all_files


def export_from_doc(doc_root: str = "doc", base_output_dir: str = "output") -> List[Path]:
    """Consolidate deliverables directly from existing per-student files in doc_root."""
    src_root = Path(doc_root)
    out_root = Path(base_output_dir)
    all_files: List[Path] = []
    for student in STUDENTS:
        tag = _student_file_tag(student)
        student_src = src_root / tag
        student_out = out_root / tag
        with tempfile.TemporaryDirectory() as tmp_dir:
            fallback_other = None
            if not (student_src / f"{tag}{OTHER_DOCX_SUFFIX}").exists():
                data = compute_student_budget(student)
                fallback_other = _export_student_docx(data, Path(tmp_dir))
            xlsx_path, docx_path = consolidate_student_dir(
                student_src, student_out, student, fallback_other_docx=fallback_other
            )
            all_files.extend([xlsx_path, docx_path])
    return all_files


def _set_merged_title(ws, row: int, end_col: int, title: str, font: Font = TITLE_FONT, height: int = 26) -> None:
    ws.merge_cells(start_row=row, start_column=1, end_row=row, end_column=end_col)
    c = ws.cell(row=row, column=1, value=title)
    c.font = font
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[row].height = height


def _apply_col_widths(ws, widths: List[int]) -> None:
    for col_idx, width in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(col_idx)].width = width


def _write_single_header_table(
    ws,
    title: str,
    headers: List[str],
    rows: List[Tuple[List[Any], bool]],
    widths: List[int],
    center_cols: Tuple[int, ...] = (1, 3),
) -> None:
    _set_merged_title(ws, 1, len(headers), title)
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=2, column=col_idx, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[2].height = 24

    for r_idx, (row_vals, is_bold) in enumerate(rows, start=3):
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = BOLD_BODY_FONT if is_bold else BODY_FONT
            if is_bold:
                cell.fill = SUBHEADER_FILL
            cell.border = BORDER
            if isinstance(val, (int, float)):
                cell.alignment = Alignment(horizontal="right", vertical="center")
                cell.number_format = "#,##0.00" if isinstance(val, float) else "#,##0"
            elif c_idx in center_cols:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r_idx].height = 20

    _apply_col_widths(ws, widths)


def _save_single_header_xlsx(
    path: Path,
    sheet_title: str,
    title: str,
    headers: List[str],
    rows: List[Tuple[List[Any], bool]],
    widths: List[int],
    center_cols: Tuple[int, ...] = (1, 3),
    source_note: str = "",
    trace_kind: str = "general",
) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title
    _write_single_header_table(ws, title, headers, rows, widths, center_cols)
    _append_right_trace_table(ws, 2, len(headers) + 2, trace_kind=trace_kind)
    if source_note:
        _append_source_note(ws, len(headers), source_note)
    wb.save(path)


def _export_total_schedule(data: Dict[str, Any], out_dir: Path, prefix: str) -> Path:
    s = data["student"]
    p = out_dir / f"{prefix}总概算表.xlsx"
    rows: List[Tuple[List[Any], bool]] = [
        (["一", "第一部分 建筑工程", "", "", data["part1_total"], ""], False),
        (["二", "第二部分 机电设备及安装工程", data["part2_eq"], data["part2_inst"], data["part2_total"], ""], False),
        (["三", "第三部分 金属结构设备及安装工程", data["part3_eq"], data["part3_inst"], data["part3_total"], ""], False),
        (["四", "第四部分 施工临时工程", "", "", data["part4_total"], ""], False),
        (["五", "第五部分 独立费用", "", "", data["part5_total"], ""], False),
        (["", "一至五部分投资合计", "", "", data["p1_to_p5"], ""], True),
        (["六", "基本预备费", "", "", data["basic_reserve"], "一至五部分合计×6.5%"], False),
        (["", "静态总投资", "", "", data["static_total"], ""], True),
        (["七", "价差预备费", "", "", data["price_reserve"], "P=6.5%，工期2年"], False),
        (["八", "建设期融资利息", "", "", data["loan_interest"], "融资比例70%，利率6.16%"], False),
        (["", "工程总投资", "", "", data["grand_total"], ""], True),
    ]
    _save_single_header_xlsx(
        p,
        "总概算表",
        f"{prefix} 工程总概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
        ["序号", "工程或费用名称", "设备费（万元）", "安装费（万元）", "合计（万元）", "备注"],
        rows,
        [10, 32, 16, 16, 16, 28],
        center_cols=(1,),
        source_note=(
            "《水利工程设计概(估)算编制规定（工程部分）》（水总[2024]323号，第1～5部分汇总、预备费及建设期融资利息）"
            "及《水利工程造价》实训指导书-2026ZWY。"
        ),
    )
    return p


def _export_building_schedule(data: Dict[str, Any], out_dir: Path, prefix: str) -> Path:
    s = data["student"]
    p = out_dir / f"{prefix}建筑工程概算表.xlsx"
    by_sec: Dict[str, List[Dict[str, Any]]] = {}
    for r in data["building_rows"]:
        by_sec.setdefault(r["部分"], []).append(r)

    sec_meta = [
        ("（一）", "重力坝"),
        ("（二）", "引水隧洞"),
        ("（三）", "泄水闸"),
        ("（四）", "厂房"),
    ]
    other_items = by_sec.get("其他", [])
    sec5_tot = next(x["合计(万元)"] for x in other_items if "其他建筑物" in x["名称"])
    main_tot = round(
        sum(sum(x["合计(万元)"] for x in by_sec[sec]) for _, sec in sec_meta) + sec5_tot, 2
    )

    rows: List[Tuple[List[Any], bool]] = [
        (["", "第一部分 建筑工程", "", "", "", data["part1_total"], ""], True),
        (["一", "主体建筑工程", "", "", "", main_tot, ""], True),
    ]
    for code, sec_name in sec_meta:
        items = by_sec[sec_name]
        sec_tot = round(sum(x["合计(万元)"] for x in items), 2)
        rows.append(([code, sec_name, "", "", "", sec_tot, ""], True))
        for item in items:
            parts = item["名称"].split(" ", 1)
            seq, label = (parts[0], parts[1]) if len(parts) == 2 else ("", item["名称"])
            rows.append((
                [seq, label, item["单位"], item["数量"], item["单价(元)"] or "", item["合计(万元)"], item["备注"]],
                False,
            ))

    for item in other_items:
        parts = item["名称"].split(" ", 1)
        seq, label = (parts[0], parts[1]) if len(parts) == 2 else ("", item["名称"])
        rows.append(([seq, label, "", "", "", item["合计(万元)"], ""], True))

    rows.append((["", "第一部分 建筑工程合计", "", "", "", data["part1_total"], ""], True))
    _save_single_header_xlsx(
        p,
        "建筑工程概算表",
        f"{prefix} 建筑工程概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
        ["序号", "工程或费用名称", "单位", "数量", "单价（元）", "合计（万元）", "备注"],
        rows,
        [10, 30, 10, 14, 14, 15, 22],
        source_note=(
            "《水利工程造价》实训指导书-2026ZWY（工程量）；《水利建筑工程概算定额上册》、"
            "《水利建筑工程概算定额下册》及《水利工程设计概(估)算编制规定（工程部分）》。"
        ),
        trace_kind="building",
    )
    return p


def _save_equipment_schedule_xlsx(
    path: Path,
    sheet_title: str,
    title: str,
    rows: List[Tuple[List[Any], bool]],
    source_note: str = "",
) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title
    _set_merged_title(ws, 1, 9, title)

    top_headers = {1: "序号", 2: "名称及规格", 3: "单位", 4: "数量", 5: "单价（元）", 7: "合计（万元）", 9: "备注"}
    sub_headers = {5: "设备费", 6: "安装费", 7: "设备费", 8: "安装费"}
    for col_idx in (1, 2, 3, 4, 9):
        ws.merge_cells(start_row=2, start_column=col_idx, end_row=3, end_column=col_idx)
    ws.merge_cells("E2:F2")
    ws.merge_cells("G2:H2")

    for r_idx in (2, 3):
        for c_idx in range(1, 10):
            cell = ws.cell(row=r_idx, column=c_idx)
            if r_idx == 2 and c_idx in top_headers:
                cell.value = top_headers[c_idx]
            elif r_idx == 3 and c_idx in sub_headers:
                cell.value = sub_headers[c_idx]
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = BORDER
        ws.row_dimensions[r_idx].height = 20

    for r_idx, (row_vals, is_bold) in enumerate(rows, start=4):
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = BOLD_BODY_FONT if is_bold else BODY_FONT
            if is_bold:
                cell.fill = SUBHEADER_FILL
            cell.border = BORDER
            if isinstance(val, (int, float)):
                cell.alignment = Alignment(horizontal="right", vertical="center")
                cell.number_format = "#,##0.00" if isinstance(val, float) else "#,##0"
            elif c_idx in (1, 3):
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r_idx].height = 20

    _apply_col_widths(ws, [10, 34, 12, 10, 15, 15, 14, 14, 22])
    _append_right_trace_table(ws, 2, 11, trace_kind="install")
    if source_note:
        _append_source_note(ws, 9, source_note)
    wb.save(path)


def _export_electromech_schedule(data: Dict[str, Any], out_dir: Path, prefix: str) -> Path:
    s = data["student"]
    p = out_dir / f"{prefix}机电设备及安装工程概算表.xlsx"
    by_sec: Dict[str, List[Dict[str, Any]]] = {}
    for r in data["em_rows"]:
        by_sec.setdefault(r["部分"], []).append(r)

    gen_secs = [
        ("（一）", "水轮机设备及安装工程"),
        ("（二）", "发电机设备及安装工程"),
        ("（三）", "主阀设备及安装工程"),
    ]
    gen_eq = round(sum(sum(x["设备费(万元)"] for x in by_sec[sec]) for _, sec in gen_secs), 2)
    gen_inst = round(sum(sum(x["安装费(万元)"] for x in by_sec[sec]) for _, sec in gen_secs), 2)

    rows: List[Tuple[List[Any], bool]] = [
        (["", "第二部分 机电设备及安装工程", "", "", "", "", data["part2_eq"], data["part2_inst"], ""], True),
        (["一", "发电设备及安装工程", "", "", "", "", gen_eq, gen_inst, ""], True),
    ]
    for code, sec_name in [*gen_secs, ("（六）", "电气设备及安装")]:
        items = by_sec[sec_name]
        s_eq = round(sum(x["设备费(万元)"] for x in items), 2)
        s_inst = round(sum(x["安装费(万元)"] for x in items), 2)
        rows.append(([code, sec_name, "", "", "", "", s_eq, s_inst, ""], True))
        for item in items:
            parts = item["名称"].split(" ", 1)
            seq, label = (parts[0], parts[1]) if len(parts) == 2 else ("", item["名称"])
            rows.append(([
                seq,
                label,
                item["单位"],
                item["数量"],
                item["设备单价(元)"] if item["设备单价(元)"] > 0 else "",
                item["安装单价(元)"],
                item["设备费(万元)"] if item["设备费(万元)"] > 0 else "",
                item["安装费(万元)"],
                item["备注"],
            ], False))

    rows.append((["", "第二部分 机电设备及安装工程合计", "", "", "", "", data["part2_eq"], data["part2_inst"], f"总计 {data['part2_total']:.2f} 万元"], True))
    _save_equipment_schedule_xlsx(
        p,
        "机电设备及安装工程概算表",
        f"{prefix} 机电设备及安装工程概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
        rows,
        source_note=(
            "《水利工程造价》实训指导书-2026ZWY（设备清单及原价）；《水利设备安装工程概算定额》"
            "及《水利工程设计概(估)算编制规定（工程部分）》（运杂费、安装费）。"
        ),
    )
    return p


def _export_metal_schedule(data: Dict[str, Any], out_dir: Path, prefix: str) -> Path:
    s = data["student"]
    p = out_dir / f"{prefix}金属结构设备及安装工程概算表.xlsx"
    by_sec: Dict[str, List[Dict[str, Any]]] = {}
    for r in data["metal_rows"]:
        by_sec.setdefault(r["部分"], []).append(r)

    sec_meta = [
        ("（一）", "闸门设备及安装工程"),
        ("（二）", "启闭设备及安装工程"),
        ("（三）", "拦污设备及安装工程"),
    ]
    rows: List[Tuple[List[Any], bool]] = [
        (["", "第三部分 金属结构设备及安装工程", "", "", "", "", data["part3_eq"], data["part3_inst"], ""], True),
        (["一", "泄洪及引水工程金属结构", "", "", "", "", data["part3_eq"], data["part3_inst"], ""], True),
    ]
    for code, sec_name in sec_meta:
        items = by_sec[sec_name]
        s_eq = round(sum(x["设备费(万元)"] for x in items), 2)
        s_inst = round(sum(x["安装费(万元)"] for x in items), 2)
        rows.append(([code, sec_name, "", "", "", "", s_eq, s_inst, ""], True))
        for item in items:
            parts = item["名称"].split(" ", 1)
            seq, label = (parts[0], parts[1]) if len(parts) == 2 else ("", item["名称"])
            rows.append(([
                seq,
                label,
                item["单位"],
                item["数量"],
                item["设备单价(元)"],
                item["安装单价(元)"],
                item["设备费(万元)"],
                item["安装费(万元)"],
                "",
            ], False))

    rows.append((["", "第三部分 金属结构设备及安装工程合计", "", "", "", "", data["part3_eq"], data["part3_inst"], f"总计 {data['part3_total']:.2f} 万元"], True))
    _save_equipment_schedule_xlsx(
        p,
        "金属结构设备及安装工程概算表",
        f"{prefix} 金属结构设备及安装工程概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
        rows,
        source_note=(
            "《水利工程造价》实训指导书-2026ZWY（设备清单及单价）及"
            "《水利工程设计概(估)算编制规定（工程部分）》（运杂费、安装费率）。"
        ),
    )
    return p


def _export_temp_schedule(data: Dict[str, Any], out_dir: Path, prefix: str) -> Path:
    s = data["student"]
    p = out_dir / f"{prefix}施工临时工程概算表.xlsx"
    rows: List[Tuple[List[Any], bool]] = [
        (["", "第四部分 施工临时工程", "", "", "", data["part4_total"], ""], True),
        (["一", "导流工程", "", "", "", data["diversion_total"], ""], True),
        (["（一）", "土石围堰工程", "", "", "", data["diversion_total"], ""], True),
    ]
    for r in data["temp_rows"]:
        parts = r["名称"].split(" ", 1)
        seq, label = (parts[0], parts[1]) if len(parts) == 2 else ("", r["名称"])
        rows.append(([seq, label, r["单位"], r["数量"], r["单价(元)"], r["合计(万元)"], ""], False))

    rows.extend([
        (["二", "施工交通工程", "", "", "", 6.00, "指导书给定"], True),
        (["三", "施工供电工程", "", "", "", 5.00, "指导书给定"], True),
        (["四", "建设单位用房", "", "", "", data["house_temp"], ""], True),
        (["1", "生活福利设施用房", "m²", 175, 10000.00, data["house_temp"], "指导书给定"], False),
        (["五", "其他施工临时工程", "项", 1, "", data["other_temp"], "一至四部分建安费(不含本项)×4.5%"], True),
        (["", "第四部分 施工临时工程合计", "", "", "", data["part4_total"], ""], True),
    ])
    _save_single_header_xlsx(
        p,
        "施工临时工程概算表",
        f"{prefix} 施工临时工程概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
        ["序号", "工程或费用名称", "单位", "数量", "单价（元）", "合计（万元）", "备注"],
        rows,
        [10, 30, 10, 12, 14, 15, 28],
        source_note=(
            "《水利工程造价》实训指导书-2026ZWY（导流工程量及交通/供电/用房指标）；"
            "《水利建筑工程概算定额上册》及《水利工程设计概(估)算编制规定（工程部分）》。"
        ),
    )
    return p


def _export_independent_schedule(data: Dict[str, Any], out_dir: Path, prefix: str) -> Path:
    s = data["student"]
    p = out_dir / f"{prefix}独立费用概算表.xlsx"
    top_codes = {"一", "二", "三", "四", "五", "六"}
    rows: List[Tuple[List[Any], bool]] = [
        (["", "第五部分 独立费用", "", "", "", data["part5_total"], ""], True),
    ]
    for code, name, amt, remark in data["ind_rows"]:
        is_top = code in top_codes
        rows.append(([code, name, "", "", "", amt, remark], is_top))
    rows.append((["", "第五部分 独立费用合计", "", "", "", data["part5_total"], ""], True))
    _save_single_header_xlsx(
        p,
        "独立费用概算表",
        f"{prefix} 独立费用概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
        ["序号", "工程或费用名称", "单位", "数量", "单价（元）", "合计（万元）", "备注"],
        rows,
        [10, 30, 10, 10, 12, 15, 30],
        source_note=(
            "《水利工程设计概(估)算编制规定（工程部分）》（水总[2024]323号，独立费用及表5-1～表5-3）"
            "及《水利工程造价》实训指导书-2026ZWY。"
        ),
    )
    return p


def _save_unit_summary_xlsx(
    path: Path,
    sheet_title: str,
    title: str,
    unit_prices: List[Dict[str, Any]],
    source_note: str = "",
    trace_kind: str = "general",
) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = sheet_title
    _set_merged_title(ws, 1, 13, title)

    top_headers = {1: "单价编号", 2: "项目名称", 3: "定额编号", 4: "单位", 5: "单价（元）", 6: "其中（元）"}
    sub_headers = {
        6: "人工费",
        7: "材料费",
        8: "机械使用费",
        9: "其他直接费",
        10: "间接费",
        11: "利润",
        12: "材料补差",
        13: "税金",
    }
    for col_idx in range(1, 6):
        ws.merge_cells(start_row=2, start_column=col_idx, end_row=3, end_column=col_idx)
    ws.merge_cells("F2:M2")

    for r_idx in (2, 3):
        for c_idx in range(1, 14):
            cell = ws.cell(row=r_idx, column=c_idx)
            if r_idx == 2 and c_idx in top_headers:
                cell.value = top_headers[c_idx]
            elif r_idx == 3 and c_idx in sub_headers:
                cell.value = sub_headers[c_idx]
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = BORDER
        ws.row_dimensions[r_idx].height = 20

    for r_idx, r in enumerate(unit_prices, start=4):
        if "fixed_basic_direct" in r["明细"]:
            total_formula = f"=ROUND({r['基本直接费']}+SUM(F{r_idx}:M{r_idx}), 2)"
        else:
            total_formula = f"=ROUND(SUM(F{r_idx}:M{r_idx}), 2)"
        vals = [
            r["单价编号"],
            r["名称"],
            r["定额编号"],
            r["单位"],
            total_formula,
            r["人工费"],
            r["材料费"],
            r["机械使用费"],
            r["其他直接费"],
            r["间接费"],
            r["利润"],
            r["材料补差"],
            r["税金"],
        ]
        for c_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = BOLD_BODY_FONT if c_idx == 5 else BODY_FONT
            cell.border = BORDER
            is_num_or_formula = isinstance(val, (int, float)) or (isinstance(val, str) and val.startswith("="))
            if is_num_or_formula:
                cell.alignment = Alignment(horizontal="right", vertical="center")
                cell.number_format = "#,##0.00"
            elif c_idx in (1, 3, 4):
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r_idx].height = 20

    _apply_col_widths(ws, [10, 32, 22, 12, 14, 13, 13, 14, 13, 13, 13, 13, 13])
    _append_right_trace_table(ws, 2, 15, trace_kind=trace_kind)
    if source_note:
        _append_source_note(ws, 13, source_note)
    wb.save(path)


def _write_top_machine_section(
    ws, machine_names: List[str], machine_rates: Dict[str, Dict[str, Any]]
) -> int:
    """Write item-specific 施工机械台时费计算表 at row 1 and return the last written row index."""
    _set_merged_title(ws, 1, 14, "施工机械台时费计算表", font=SECTION_TITLE_FONT, height=24)

    top_headers = {
        1: "定额编号",
        2: "机械名称及规格",
        3: "台时费（元）",
        4: "台时费基价（元）",
        5: "台时费价差（元）",
        6: "一类费用（元）",
        9: "二类费用（定额消耗量）",
    }
    sub_headers = {
        6: "折旧费",
        7: "修理及替换设备费",
        8: "安装拆卸费",
        9: "人工(工时)",
        10: "柴油(kg)",
        11: "汽油(kg)",
        12: "电(kW·h)",
        13: "风(m³)",
        14: "水(m³)",
    }
    for col_idx in range(1, 6):
        ws.merge_cells(start_row=2, start_column=col_idx, end_row=3, end_column=col_idx)
    ws.merge_cells("F2:H2")
    ws.merge_cells("I2:N2")

    for r_idx in (2, 3):
        for c_idx in range(1, 15):
            cell = ws.cell(row=r_idx, column=c_idx)
            if r_idx == 2 and c_idx in top_headers:
                cell.value = top_headers[c_idx]
            elif r_idx == 3 and c_idx in sub_headers:
                cell.value = sub_headers[c_idx]
            cell.font = HEADER_FONT
            cell.fill = HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = BORDER
        ws.row_dimensions[r_idx].height = 20

    if not machine_names:
        ws.merge_cells("B4:N4")
        ws.cell(row=4, column=1, value="—")
        ws.cell(row=4, column=2, value="本项目无施工机械台时消耗")
        for c_idx in range(1, 15):
            cell = ws.cell(row=4, column=c_idx)
            cell.font = BODY_FONT
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = BORDER
        ws.row_dimensions[4].height = 20
        return 4

    for offset, m_name in enumerate(machine_names):
        r_idx = 4 + offset
        mr = machine_rates[m_name]
        vals = [
            mr["定额编号"],
            m_name,
            mr["台时费"],
            mr["台时费基价"],
            mr["台时费价差"] if mr["台时费价差"] > 0 else "",
            mr["折旧费"] if mr["折旧费"] > 0 else "",
            mr["修理及替换设备费"] if mr["修理及替换设备费"] > 0 else "",
            mr["安装拆卸费"] if mr["安装拆卸费"] > 0 else "",
            mr["人工工时"] if mr["人工工时"] > 0 else "",
            mr["柴油用量"] if mr["柴油用量"] > 0 else "",
            mr["汽油用量"] if mr["汽油用量"] > 0 else "",
            mr["电用量"] if mr["电用量"] > 0 else "",
            mr["风用量"] if mr["风用量"] > 0 else "",
            mr["水用量"] if mr["水用量"] > 0 else "",
        ]
        for c_idx, val in enumerate(vals, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = BODY_FONT
            cell.border = BORDER
            if isinstance(val, (int, float)):
                cell.alignment = Alignment(horizontal="right", vertical="center")
                cell.number_format = "#,##0.00" if c_idx <= 8 else "0.00"
            elif c_idx == 1:
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r_idx].height = 20
    return 3 + len(machine_names)


def _fmt_formula_num(val: float) -> str:
    """Format a numeric literal for Excel formulas without %g 6-sig-fig truncation."""
    return f"{val:.6f}".rstrip("0").rstrip(".") or "0"


def _build_unit_detail_rows(
    r: Dict[str, Any], start_row: int, labor_factor: float, mech_factor: float
) -> List[tuple]:
    """Build standard 6-column formula rows (编号, 名称及规格, 单位, 数量, 单价, 合计, is_summary)."""
    detail = r["明细"]
    rows: List[list] = []

    def cur_row() -> int:
        return start_row + len(rows)

    r_direct = cur_row()
    rows.append(["一", "直接费", "元", "", "", None, True])
    r_basic = cur_row()
    rows.append(["（一）", "基本直接费", "元", "", "", None, True])

    r_labor = None
    if "fixed_basic_direct" in detail:
        r_item = cur_row()
        rows.append(["(1)", "按《编制规定》表4-5综合指标", f"元/{r['单位']}", 1, detail["fixed_basic_direct"], f"=ROUND(D{r_item}*E{r_item}, 2)", False])
        rows[r_basic - start_row][5] = f"=ROUND(F{r_item}, 2)"
    elif "rate_based_origin" in detail:
        origin = detail["rate_based_origin"]
        r_labor = cur_row()
        rows.append(["1", "人工费", "%", f"=3.7*{labor_factor:g}", origin, f"=ROUND(D{r_labor}/100*E{r_labor}, 2)", True])
        r_mat = cur_row()
        rows.append(["2", "材料费", "元", "", "", None, True])
        r_m1 = cur_row()
        rows.append(["(1)", "安装材料费", "%", round(detail["install_mat_pct"] * 100, 2), origin, f"=ROUND(D{r_m1}/100*E{r_m1}, 2)", False])
        r_m2 = cur_row()
        rows.append(["(2)", "装置性材料费", "%", round(detail["dev_mat_pct"] * 100, 2), origin, f"=ROUND(D{r_m2}/100*E{r_m2}, 2)", False])
        rows[r_mat - start_row][5] = f"=ROUND(SUM(F{r_m1}:F{r_m2}), 2)"
        r_mech = cur_row()
        rows.append(["3", "机械使用费", "%", f"=1.1*{mech_factor:g}", origin, f"=ROUND(D{r_mech}/100*E{r_mech}, 2)", True])
        rows[r_basic - start_row][5] = f"=ROUND(F{r_labor}+F{r_mat}+F{r_mech}, 2)"
    else:
        r_labor = cur_row()
        rows.append(["1", "人工费", "元", "", "", None, True])
        raw_labor = detail.get("raw_labor_hrs", {})
        l_start = cur_row()
        for i, (grade, adj_hrs, wage, _cost) in enumerate(detail["labor_items"], 1):
            r_i = cur_row()
            raw_h = raw_labor.get(grade, 0.0)
            if adj_hrs > 0:
                qty_val: Any = f"=ROUND({_fmt_formula_num(raw_h)}*{labor_factor:g}, 4)"
                tot_val: Any = f"=ROUND(D{r_i}*E{r_i}, 2)"
            else:
                qty_val = ""
                tot_val = ""
            rows.append([f"({i})", grade, "工时", qty_val, wage, tot_val, False])
        l_end = cur_row() - 1
        rows[r_labor - start_row][5] = f"=ROUND(SUM(F{l_start}:F{l_end}), 2)" if l_end >= l_start else 0

        r_mat = cur_row()
        rows.append(["2", "材料费", "元", "", "", None, True])
        m_idx = 1
        m_base_start = cur_row()
        for mat, m_unit, q_unit, eff_base, _b in detail["material_items"]:
            r_i = cur_row()
            rows.append([f"({m_idx})", mat, m_unit, q_unit, eff_base, f"=ROUND(D{r_i}*E{r_i}, 2)", False])
            m_idx += 1
        m_base_end = cur_row() - 1
        mat_base_formula: Any = f"=ROUND(SUM(F{m_base_start}:F{m_base_end}), 2)" if m_base_end >= m_base_start else 0
        if detail.get("adj_mat") is not None:
            pct, _base_amt, _cost = detail["adj_mat"]
            r_i = cur_row()
            rows.append([f"({m_idx})", "主要材料调整费", "%", round(pct * 100, 2), mat_base_formula, f"=ROUND(D{r_i}/100*E{r_i}, 2)", False])
            m_idx += 1
        if detail.get("other_mat") is not None:
            pct, _base_amt, _cost = detail["other_mat"]
            r_i = cur_row()
            rows.append([f"({m_idx})", "其他材料费", "%", round(pct * 100, 2), mat_base_formula, f"=ROUND(D{r_i}/100*E{r_i}, 2)", False])
            m_idx += 1
        r_minor_mat = None
        if detail.get("minor_mat") is not None:
            pct, _base_amt, _cost = detail["minor_mat"]
            r_minor_mat = cur_row()
            rows.append([f"({m_idx})", "零星材料费", "%", round(pct * 100, 2), None, f"=ROUND(D{r_minor_mat}/100*E{r_minor_mat}, 2)", False])
        m_all_end = cur_row() - 1
        rows[r_mat - start_row][5] = f"=ROUND(SUM(F{m_base_start}:F{m_all_end}), 2)" if m_all_end >= m_base_start else 0

        r_mech = cur_row()
        rows.append(["3", "机械使用费", "元", "", "", None, True])
        raw_mech = detail.get("raw_machine_hrs", {})
        mc_idx = 1
        mc_base_start = cur_row()
        for m_name, m_unit, _adj_hrs, m_rate, _cost in detail["machine_items"]:
            r_i = cur_row()
            raw_h = raw_mech.get(m_name, 0.0)
            rows.append([f"({mc_idx})", m_name, m_unit, f"=ROUND({_fmt_formula_num(raw_h)}*{mech_factor:g}, 4)", m_rate, f"=ROUND(D{r_i}*E{r_i}, 2)", False])
            mc_idx += 1
        mc_base_end = cur_row() - 1
        mech_base_formula: Any = f"=ROUND(SUM(F{mc_base_start}:F{mc_base_end}), 2)" if mc_base_end >= mc_base_start else 0
        if detail.get("adj_mech") is not None:
            pct, _base_amt, _cost = detail["adj_mech"]
            r_i = cur_row()
            rows.append([f"({mc_idx})", "主要机械调整费", "%", round(pct * 100, 2), mech_base_formula, f"=ROUND(D{r_i}/100*E{r_i}, 2)", False])
            mc_idx += 1
        if detail.get("other_mech") is not None:
            pct, _base_amt, _cost = detail["other_mech"]
            r_i = cur_row()
            rows.append([f"({mc_idx})", "其他机械费", "%", round(pct * 100, 2), mech_base_formula, f"=ROUND(D{r_i}/100*E{r_i}, 2)", False])
        mc_all_end = cur_row() - 1
        rows[r_mech - start_row][5] = f"=ROUND(SUM(F{mc_base_start}:F{mc_all_end}), 2)" if mc_all_end >= mc_base_start else 0

        if r_minor_mat is not None:
            rows[r_minor_mat - start_row][4] = f"=ROUND(F{r_labor}+F{r_mech}, 2)"

        rows[r_basic - start_row][5] = f"=ROUND(F{r_labor}+F{r_mat}+F{r_mech}, 2)"

    r_other_direct = cur_row()
    rows.append(["（二）", "其他直接费", "%", round(detail["other_direct_rate"] * 100, 2), f"=F{r_basic}", f"=ROUND(D{r_other_direct}/100*E{r_other_direct}, 2)", True])
    rows[r_direct - start_row][5] = f"=ROUND(F{r_basic}+F{r_other_direct}, 2)"

    r_indirect = cur_row()
    ind_base_ref = f"=F{r_labor}" if detail.get("indirect_on_labor") and r_labor is not None else f"=F{r_direct}"
    rows.append(["二", "间接费", "%", round(detail["indirect_rate"] * 100, 2), ind_base_ref, f"=ROUND(D{r_indirect}/100*E{r_indirect}, 2)", True])

    r_profit = cur_row()
    rows.append(["三", "利润", "%", round(detail["profit_rate"] * 100, 2), f"=ROUND(F{r_direct}+F{r_indirect}, 2)", f"=ROUND(D{r_profit}/100*E{r_profit}, 2)", True])

    r_mat_diff = cur_row()
    rows.append(["四", "材料补差", "元", "", "", None, True])
    d_start = cur_row()
    for di, (mat, m_unit, q_unit, unit_diff, _d) in enumerate(detail.get("mat_diff_items", []), 1):
        r_i = cur_row()
        rows.append([f"（{di}）", mat, m_unit, q_unit, unit_diff, f"=ROUND(D{r_i}*E{r_i}, 2)", False])
    d_end = cur_row() - 1
    rows[r_mat_diff - start_row][5] = f"=ROUND(SUM(F{d_start}:F{d_end}), 2)" if d_end >= d_start else 0

    r_tax = cur_row()
    rows.append([
        "五",
        "税金",
        "%",
        round(detail["tax_rate"] * 100, 2),
        f"=ROUND(F{r_direct}+F{r_indirect}+F{r_profit}+F{r_mat_diff}, 2)",
        f"=ROUND(D{r_tax}/100*E{r_tax}, 2)",
        True,
    ])
    rows.append([
        "六",
        "单价合计",
        f"元/{r['单位']}",
        "",
        "",
        f"=ROUND(F{r_direct}+F{r_indirect}+F{r_profit}+F{r_mat_diff}+F{r_tax}, 2)",
        True,
    ])
    return [tuple(row) for row in rows]


def _style_unit_sheet_with_machines(
    ws, table_title: str, r: Dict[str, Any], data: Dict[str, Any]
) -> None:
    """Format one unit price sheet: top 施工机械台时费计算表 + bottom 6-column 单价表."""
    s = data["student"]
    top_end = _write_top_machine_section(ws, r["明细"]["machine_names"], data["machine_rates"])
    spacer_row = top_end + 1
    ws.row_dimensions[spacer_row].height = 10

    start = spacer_row + 1
    _set_merged_title(ws, start, 6, table_title, font=TITLE_FONT, height=26)

    ws.merge_cells(start_row=start + 1, start_column=1, end_row=start + 1, end_column=6)
    c_sub = ws.cell(
        row=start + 1,
        column=1,
        value=(
            f"地区：{s.wage_zone}    海拔：{s.altitude_m}m    "
            f"人工系数：{data['labor_factor']:.2f}    机械系数：{data['mech_factor']:.2f}    "
            f"类别：{r['类别']}"
        ),
    )
    c_sub.font = SUBTITLE_FONT
    c_sub.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[start + 1].height = 20

    meta1_row = start + 2
    meta2_row = start + 3
    meta3_row = start + 4
    ws.merge_cells(start_row=meta1_row, start_column=4, end_row=meta1_row, end_column=6)
    ws.merge_cells(start_row=meta2_row, start_column=4, end_row=meta2_row, end_column=6)
    ws.merge_cells(start_row=meta3_row, start_column=2, end_row=meta3_row, end_column=6)

    meta_pairs = [
        (meta1_row, {1: "单价编号", 2: r["单价编号"], 3: "项目名称", 4: r["名称"]}),
        (meta2_row, {1: "定额编号", 2: r["定额编号"], 3: "定额单位", 4: r["单位"]}),
        (meta3_row, {1: "施工方法", 2: r.get("施工方法", "")}),
    ]
    for m_row, vals in meta_pairs:
        for col_idx in range(1, 7):
            cell = ws.cell(row=m_row, column=col_idx)
            if col_idx in vals:
                cell.value = vals[col_idx]
            is_label = col_idx == 1 or (m_row != meta3_row and col_idx == 3)
            cell.font = BOLD_BODY_FONT if is_label else BODY_FONT
            center = is_label or (m_row != meta3_row and col_idx == 2)
            cell.alignment = Alignment(horizontal="center" if center else "left", vertical="center", wrap_text=True)
            cell.border = BORDER
        ws.row_dimensions[m_row].height = 22

    header_row = start + 5
    headers = ["编号", "名称及规格", "单位", "数量", "单价（元）", "合计（元）"]
    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=col_idx, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[header_row].height = 24

    detail_rows = _build_unit_detail_rows(
        r,
        start_row=header_row + 1,
        labor_factor=data["labor_factor"],
        mech_factor=data["mech_factor"],
    )
    for r_idx, (code, item_name, unit, qty, price, total, is_summary) in enumerate(detail_rows, start=header_row + 1):
        row_vals = [code, item_name, unit, qty, price, total]
        for c_idx, val in enumerate(row_vals, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = BOLD_BODY_FONT if is_summary else BODY_FONT
            cell.border = BORDER
            if code in ("一", "六"):
                cell.fill = SUBHEADER_FILL
            is_num_or_formula = isinstance(val, (int, float)) or (isinstance(val, str) and val.startswith("="))
            if is_num_or_formula:
                cell.alignment = Alignment(horizontal="right", vertical="center")
                if c_idx == 4:
                    cell.number_format = "0.00"
                else:
                    cell.number_format = "#,##0.00"
            elif c_idx in (1, 3):
                cell.alignment = Alignment(horizontal="center", vertical="center")
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)
        ws.row_dimensions[r_idx].height = 20

    _apply_col_widths(ws, [10, 28, 13, 15, 15, 16, 18, 13, 12, 11, 11, 12, 11, 11])
    trace_kind = "install" if table_title.startswith("安装") else "building"
    _append_right_trace_table(ws, header_row, 8, trace_kind=trace_kind)
    quota_book = (
        "《水利设备安装工程概算定额》"
        if table_title.startswith("安装")
        else "《水利建筑工程概算定额上册》 / 《水利建筑工程概算定额下册》"
    )
    _append_source_note(
        ws,
        6,
        f"{quota_book}（定额编号：{r['定额编号']}）、《水利工程施工机械台时费定额》"
        "及《水利工程设计概(估)算编制规定（工程部分）》（表4-1、表4-3及取费标准）。",
        height=34,
    )


def _save_unit_sheets_workbook(
    path: Path, table_title: str, items: List[Dict[str, Any]], data: Dict[str, Any]
) -> Path:
    wb = Workbook()
    for idx, r in enumerate(items):
        ws = wb.active if idx == 0 else wb.create_sheet()
        ws.title = r["名称"][:28].replace("/", "_")
        _style_unit_sheet_with_machines(ws, table_title, r, data)
    wb.save(path)
    return path


def _export_student_xlsx(data: Dict[str, Any], out_dir: Path) -> List[Path]:
    s = data["student"]
    prefix = _student_file_tag(s)
    building_list = list(data["building_unit_prices"].values())
    install_list = list(data["install_unit_prices"].values())
    tunnel_list = [data["building_unit_prices"][k] for k in TUNNEL_STANDALONE_QUOTA_KEYS]

    created: List[Path] = [
        _export_total_schedule(data, out_dir, prefix),
        _export_building_schedule(data, out_dir, prefix),
        _export_electromech_schedule(data, out_dir, prefix),
        _export_metal_schedule(data, out_dir, prefix),
        _export_temp_schedule(data, out_dir, prefix),
        _export_independent_schedule(data, out_dir, prefix),
    ]

    p_b_sum = out_dir / f"{prefix}建筑工程单价汇总表.xlsx"
    _save_unit_summary_xlsx(
        p_b_sum,
        "建筑工程单价汇总表",
        f"{prefix} 建筑工程单价汇总表（{s.wage_zone} 海拔{s.altitude_m}m）",
        building_list,
        source_note=(
            "《水利建筑工程概算定额上册》、《水利建筑工程概算定额下册》、《水利工程施工机械台时费定额》"
            "及《水利工程设计概(估)算编制规定（工程部分）》（表4-1、表4-3及取费标准）。"
        ),
        trace_kind="building",
    )
    created.append(p_b_sum)

    p_i_sum = out_dir / f"{prefix}安装工程单价汇总表.xlsx"
    _save_unit_summary_xlsx(
        p_i_sum,
        "安装工程单价汇总表",
        f"{prefix} 安装工程单价汇总表（{s.wage_zone} 海拔{s.altitude_m}m）",
        install_list,
        source_note=(
            "《水利设备安装工程概算定额》、《水利工程施工机械台时费定额》"
            "及《水利工程设计概(估)算编制规定（工程部分）》（表4-1、表4-3及安装工程费率）。"
        ),
        trace_kind="install",
    )
    created.append(p_i_sum)

    created.append(
        _save_unit_sheets_workbook(
            out_dir / f"{prefix}建筑工程单价表.xlsx",
            "建筑工程单价表",
            building_list,
            data,
        )
    )
    created.append(
        _save_unit_sheets_workbook(
            out_dir / f"{prefix}石方工程、混凝土工程、模板工程、钻孔、灌浆工程单价表.xlsx",
            "建筑工程单价表",
            tunnel_list,
            data,
        )
    )
    created.append(
        _save_unit_sheets_workbook(
            out_dir / f"{prefix}安装工程单价表.xlsx",
            "安装工程单价表",
            install_list,
            data,
        )
    )
    return created


def _add_doc_table(doc: Document, headers: List[str], rows: List[List[Any]]) -> None:
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    for idx, h in enumerate(headers):
        table.rows[0].cells[idx].text = str(h)
    for row in rows:
        cells = table.add_row().cells
        for idx, val in enumerate(row):
            cells[idx].text = f"{val:.2f}" if isinstance(val, float) else str(val)


def _export_student_docx(data: Dict[str, Any], out_dir: Path) -> Path:
    s = data["student"]
    prefix = _student_file_tag(s)
    path = out_dir / f"{prefix}其他有关文件等资料.docx"

    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "宋体"
    style.font.size = Pt(10.5)

    doc.add_heading("某水利枢纽工程设计概算编制——其他有关文件等资料", level=1)
    doc.add_paragraph(
        f"学号：{s.student_id}    姓名：{s.name}    "
        f"工资区：{s.wage_zone}    海拔高程：{s.altitude_m} m"
    )
    doc.add_paragraph(
        "编制依据：统一参照水利工程造价定额（2025版）"
        "《水利工程设计概(估)算编制规定（工程部分）》（水总[2024]323号）、"
        "《水利建筑工程概算定额上册》、《水利建筑工程概算定额下册》、"
        "《水利设备安装工程概算定额》、《水利工程施工机械台时费定额》"
        "及《水利工程造价》实训指导书-2026ZWY。"
    )

    doc.add_heading("一、人工预算单价与高海拔调整说明", level=2)
    doc.add_paragraph(
        f"工资区查阅依据：《水利工程设计概（估）算编制规定（工程部分）》（水总[2024]323号）"
        f"第四章第一节 表4-1（枢纽工程）。本任务为{s.wage_zone}，海拔{s.altitude_m}m，"
        f"查《水利建筑工程概算定额》总说明得人工定额调整系数 {data['labor_factor']}，"
        f"机械定额调整系数 {data['mech_factor']}。"
    )
    _add_doc_table(
        doc,
        ["工种等级", "人工预算单价(元/工时)"],
        [[k, v] for k, v in data["wages"].items()],
    )

    doc.add_heading("二、混凝土与砌筑砂浆材料单价计算表", level=2)
    _add_doc_table(
        doc,
        ["名称及规格", "预算价(元/m³)", "基价(元/m³)", "价差(元/m³)"],
        [[k, v["预算价"], v["基价"], v["价差"]] for k, v in data["mix_prices"].items()],
    )

    doc.add_heading("三、施工机械台时费汇总计算表", level=2)
    _add_doc_table(
        doc,
        ["定额编号", "机械名称及规格", "一类费用(元)", "二类费用(元)", "台时费(元)", "台时费基价(元)", "台时费价差(元)"],
        [
            [v["定额编号"], k, v["一类费用"], v["二类费用"], v["台时费"], v["台时费基价"], v["台时费价差"]]
            for k, v in data["machine_rates"].items()
        ],
    )

    doc.add_heading("四、工程总概算汇总表", level=2)
    _add_doc_table(
        doc,
        ["项目名称", "合计(万元)"],
        [
            ["第一部分 建筑工程", data["part1_total"]],
            ["第二部分 机电设备及安装工程", data["part2_total"]],
            ["第三部分 金属结构设备及安装工程", data["part3_total"]],
            ["第四部分 施工临时工程", data["part4_total"]],
            ["第五部分 独立费用", data["part5_total"]],
            ["一至五部分投资合计", data["p1_to_p5"]],
            ["基本预备费(6.5%)", data["basic_reserve"]],
            ["静态总投资", data["static_total"]],
            ["价差预备费(P=6.5%, 2年)", data["price_reserve"]],
            ["建设期融资利息(融资率70%, 利率6.16%)", data["loan_interest"]],
            ["工程总投资", data["grand_total"]],
        ],
    )

    doc.add_heading("五、指定项目材料用量分析（第9题）", level=2)
    s9 = data["section9"]
    doc.add_paragraph(
        f"泄水闸 {s9['砌体工程量(m³)']:.0f} m³ 浆砌块石挡土墙（M7.5 砂浆，查《水利建筑工程概算定额》三-6 定额 030018）："
        f"每 100 m³ 砌体消耗砂浆 {s9['每100m³砌体砂浆定额(m³)']} m³，"
        f"总砂浆用量 {s9['砂浆总用量(m³)']} m³；"
        f"需中砂 {s9['中砂用量(m³)']} m³，水泥 32.5 用量 {s9['水泥32.5用量(t)']} t。"
    )

    doc.add_heading("六、独立题目：预备费及建设期融资利息计算（第10题）", level=2)
    s10 = data["section10"]
    _add_doc_table(
        doc,
        ["项目", "第1年(万元)", "第2年(万元)", "第3年(万元)", "合计(万元)"],
        [
            ["基本费用", *s10["分年度基本费用"], s10["基本费用合计"]],
            ["基本预备费(5%)", *s10["分年度基本预备费"], s10["基本预备费合计"]],
            ["价差预备费(6%)", *s10["分年度价差预备费"], s10["价差预备费合计"]],
            ["建设期融资利息(6.28%)", *s10["分年度建设期融资利息"], s10["建设期融资利息合计"]],
            ["总投资", "", "", "", s10["总投资"]],
        ],
    )

    doc.add_paragraph(
        "数据来源说明：本文档全部基础参数、定额消耗量、机械台时费及费率均统一参照"
        "水利工程造价定额（2025版）相关规范与定额数据。"
    )

    doc.save(path)
    return path


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=f"Generate consolidated {FINAL_XLSX_NAME} and {FINAL_DOCX_NAME} deliverables."
    )
    parser.add_argument(
        "--from-doc",
        nargs="?",
        const="doc",
        default=None,
        help="Consolidate directly from existing per-student files under this directory (default: doc).",
    )
    parser.add_argument(
        "--output",
        default="output",
        help="Output root directory (default: output).",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    if args.from_doc is not None:
        files = export_from_doc(args.from_doc, args.output)
    else:
        files = export_all(args.output)
    print(f"Generated {len(files)} files:")
    for f in files:
        print(f" - {f}")
