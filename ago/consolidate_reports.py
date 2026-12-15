"""Consolidate per-student deliverables into one .xlsx workbook and one formatted .docx report.

References consulted for openpyxl/python-docx formatting and Excel formula evaluation design:
- python-openxml/python-docx (MIT): https://github.com/python-openxml/python-docx
- vinci1it2000/formulas (EUPL-1.1): https://github.com/vinci1it2000/formulas
- bradbase/xlcalculator: https://github.com/bradbase/xlcalculator
"""

import ast
import copy
from decimal import Decimal, ROUND_HALF_UP
import re
import shutil
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

from docx import Document
from docx.enum.section import WD_ORIENT, WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Mm, Pt
from docx.table import Table
from docx.text.paragraph import Paragraph
from openpyxl import Workbook, load_workbook
from openpyxl.cell.cell import MergedCell
from openpyxl.utils import coordinate_to_tuple, get_column_letter

from budget_data import STUDENTS, StudentConfig

FINAL_XLSX_NAME = "《水利工程造价》实训.xlsx"
FINAL_DOCX_NAME = "《水利工程造价》实训.docx"

# 严格对照《水利工程造价》实训指导书-2026ZWY.doc 结尾“第二部分 应提交的设计成果”排序。
# 跳过“石方工程、混凝土工程、模板工程、钻孔、灌浆工程单价表.xlsx”（其 5 项已完整包含在建筑工程单价表中）。
SUBMISSION_SCHEDULE_SPECS: List[Tuple[str, str, str]] = [
    ("（1）总概算表", "总概算表.xlsx", "总概算表"),
    ("（2）建筑工程概算表", "建筑工程概算表.xlsx", "建筑工程概算表"),
    ("（3）机电设备及安装工程概算表", "机电设备及安装工程概算表.xlsx", "机电设备及安装工程概算表"),
    ("（4）金属结构设备及安装工程概算表", "金属结构设备及安装工程概算表.xlsx", "金属结构设备及安装工程概算表"),
    ("（5）施工临时工程概算表", "施工临时工程概算表.xlsx", "施工临时工程概算表"),
    ("（6）独立费用概算表", "独立费用概算表.xlsx", "独立费用概算表"),
    ("（7）建筑工程单价汇总表", "建筑工程单价汇总表.xlsx", "建筑工程单价汇总表"),
    ("（8）安装工程单价汇总表", "安装工程单价汇总表.xlsx", "安装工程单价汇总表"),
]

ATTACHMENT_WORKBOOK_SPECS: List[Tuple[str, str]] = [
    ("（一）建筑工程单价表", "建筑工程单价表.xlsx"),
    ("（二）安装工程单价表", "安装工程单价表.xlsx"),
]

OTHER_DOCX_SUFFIX = "其他有关文件等资料.docx"

_RANGE_RE = re.compile(r"\b([A-Z]{1,3}\d+):([A-Z]{1,3}\d+)\b")
_CELL_RE = re.compile(r'(?<![A-Z0-9_"])\b([A-Z]{1,3}\d+)\b(?!\s*\()')


def student_dir_tag(student: StudentConfig) -> str:
    return f"{student.seq_no or student.student_id}{student.name}"


def consolidate_student_dir(
    source_dir: Path,
    out_dir: Path,
    student: StudentConfig,
    fallback_other_docx: Optional[Path] = None,
) -> Tuple[Path, Path]:
    """Consolidate a student's split deliverables into one .xlsx and one .docx."""
    out_dir.mkdir(parents=True, exist_ok=True)
    final_xlsx = out_dir / FINAL_XLSX_NAME
    final_docx = out_dir / FINAL_DOCX_NAME

    merge_student_workbooks(source_dir, final_xlsx, student)
    other_docx = _resolve_other_docx(source_dir, student, fallback_other_docx)
    build_student_docx(final_xlsx, other_docx, final_docx, student)
    return final_xlsx, final_docx


def merge_student_workbooks(source_dir: Path, output_xlsx: Path, student: StudentConfig) -> Path:
    """Merge ordered student .xlsx files from source_dir into one multi-sheet workbook."""
    tag = student_dir_tag(student)
    first_split = source_dir / f"{tag}{SUBMISSION_SCHEDULE_SPECS[0][1]}"
    existing_merged = source_dir / FINAL_XLSX_NAME

    if not first_split.exists():
        if existing_merged.exists():
            if existing_merged.resolve() != output_xlsx.resolve():
                shutil.copy2(existing_merged, output_xlsx)
            return output_xlsx
        raise FileNotFoundError(f"Missing source workbook in {source_dir}: {first_split.name}")

    merged_wb = Workbook()
    merged_wb.remove(merged_wb.active)
    seen_titles: Set[str] = set()

    source_files: List[Path] = [
        source_dir / f"{tag}{suffix}" for _, suffix, _ in SUBMISSION_SCHEDULE_SPECS
    ] + [
        source_dir / f"{tag}{suffix}" for _, suffix in ATTACHMENT_WORKBOOK_SPECS
    ]

    for src_path in source_files:
        if not src_path.exists():
            raise FileNotFoundError(f"Missing expected source workbook: {src_path}")
        src_wb = load_workbook(src_path, data_only=False)
        for src_ws in src_wb.worksheets:
            title = _unique_sheet_title(src_ws.title, seen_titles)
            seen_titles.add(title)
            dst_ws = merged_wb.create_sheet(title=title)
            _copy_worksheet(src_ws, dst_ws)

    merged_wb.save(output_xlsx)
    return output_xlsx


def _unique_sheet_title(raw_title: str, seen: Set[str]) -> str:
    base = raw_title[:31]
    if base not in seen:
        return base
    idx = 2
    while True:
        suffix = f"_{idx}"
        cand = f"{base[: 31 - len(suffix)]}{suffix}"
        if cand not in seen:
            return cand
        idx += 1


def _copy_worksheet(src_ws, dst_ws) -> None:
    """Copy cell values/formulas, styles, merges, row heights, and column widths."""
    for row in src_ws.iter_rows():
        for src_cell in row:
            dst_cell = dst_ws.cell(row=src_cell.row, column=src_cell.column)
            if not isinstance(src_cell, MergedCell):
                dst_cell.value = src_cell.value
            if src_cell.has_style:
                dst_cell.font = copy.copy(src_cell.font)
                dst_cell.fill = copy.copy(src_cell.fill)
                dst_cell.border = copy.copy(src_cell.border)
                dst_cell.alignment = copy.copy(src_cell.alignment)
                dst_cell.number_format = src_cell.number_format
                dst_cell.protection = copy.copy(src_cell.protection)

    for merged_range in src_ws.merged_cells.ranges:
        dst_ws.merge_cells(str(merged_range))

    for row_idx, dim in src_ws.row_dimensions.items():
        if dim.height is not None:
            dst_ws.row_dimensions[row_idx].height = dim.height

    for col_key, dim in src_ws.column_dimensions.items():
        if dim.width is not None:
            dst_ws.column_dimensions[col_key].width = dim.width


def evaluate_sheet_values(ws) -> Dict[Tuple[int, int], Any]:
    """Evaluate Excel formulas in one worksheet using memoized AST evaluation."""
    cache: Dict[Tuple[int, int], Any] = {}
    visiting: Set[Tuple[int, int]] = set()

    def eval_cell(row: int, col: int) -> Any:
        key = (row, col)
        if key in cache:
            return cache[key]
        if key in visiting:
            raise ValueError(f"Circular formula reference at ({row}, {col}) in sheet {ws.title}")
        visiting.add(key)
        raw = ws.cell(row=row, column=col).value
        if isinstance(raw, str) and raw.startswith("="):
            val = _eval_formula(raw[1:], eval_cell)
        else:
            val = raw
        visiting.remove(key)
        cache[key] = val
        return val

    for r in range(1, ws.max_row + 1):
        for c in range(1, ws.max_column + 1):
            eval_cell(r, c)
    return cache


def _eval_formula(expr: str, eval_cell) -> Any:
    transformed = _RANGE_RE.sub(r'_RANGE("\1", "\2")', expr.strip())
    transformed = _CELL_RE.sub(r'_CELL("\1")', transformed)
    tree = ast.parse(transformed, mode="eval")
    res = _eval_ast_node(tree.body, eval_cell)
    return float(res) if isinstance(res, Decimal) else res


def _eval_ast_node(node: ast.AST, eval_cell) -> Any:
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return Decimal(str(node.value))
        return node.value
    if isinstance(node, ast.UnaryOp):
        operand = _to_decimal(_eval_ast_node(node.operand, eval_cell))
        if isinstance(node.op, ast.UAdd):
            return +operand
        if isinstance(node.op, ast.USub):
            return -operand
        raise ValueError(f"Unsupported unary op: {type(node.op).__name__}")
    if isinstance(node, ast.BinOp):
        left = _to_decimal(_eval_ast_node(node.left, eval_cell))
        right = _to_decimal(_eval_ast_node(node.right, eval_cell))
        if isinstance(node.op, ast.Add):
            return left + right
        if isinstance(node.op, ast.Sub):
            return left - right
        if isinstance(node.op, ast.Mult):
            return left * right
        if isinstance(node.op, ast.Div):
            return left / right
        raise ValueError(f"Unsupported binary op: {type(node.op).__name__}")
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
        fname = node.func.id.upper()
        args = [_eval_ast_node(a, eval_cell) for a in node.args]
        if fname == "_CELL":
            row, col = coordinate_to_tuple(args[0])
            return _to_decimal(eval_cell(row, col))
        if fname == "_RANGE":
            r1, c1 = coordinate_to_tuple(args[0])
            r2, c2 = coordinate_to_tuple(args[1])
            vals: List[Decimal] = []
            for r in range(min(r1, r2), max(r1, r2) + 1):
                for c in range(min(c1, c2), max(c1, c2) + 1):
                    v = eval_cell(r, c)
                    if isinstance(v, (int, float, Decimal)):
                        vals.append(_to_decimal(v))
            return vals
        if fname == "SUM":
            total = Decimal("0")
            for item in args:
                if isinstance(item, list):
                    total += sum(item, Decimal("0"))
                else:
                    total += _to_decimal(item)
            return total
        if fname == "ROUND":
            digits = int(args[1]) if len(args) > 1 else 0
            return _excel_round(_to_decimal(args[0]), digits)
        raise ValueError(f"Unsupported formula function: {fname}")
    raise ValueError(f"Unsupported AST node: {type(node).__name__}")


def _excel_round(val: Decimal, digits: int) -> Decimal:
    """Match Excel ROUND semantics (decimal arithmetic, half away from zero)."""
    if digits >= 0:
        quant = Decimal("1") if digits == 0 else Decimal("1." + "0" * digits)
        return val.quantize(quant, rounding=ROUND_HALF_UP)
    factor = Decimal(10) ** (-digits)
    return (val / factor).quantize(Decimal("1"), rounding=ROUND_HALF_UP) * factor


def _to_decimal(val: Any) -> Decimal:
    if val is None or val == "":
        return Decimal("0")
    if isinstance(val, Decimal):
        return val
    if isinstance(val, (int, float)):
        return Decimal(str(val))
    return Decimal(str(val).replace(",", ""))


def _resolve_other_docx(
    source_dir: Path, student: StudentConfig, fallback: Optional[Path]
) -> Optional[Path]:
    tag = student_dir_tag(student)
    cand = source_dir / f"{tag}{OTHER_DOCX_SUFFIX}"
    if cand.exists():
        return cand
    if fallback is not None and fallback.exists():
        return fallback
    return None


def build_student_docx(
    merged_xlsx: Path,
    other_docx: Optional[Path],
    output_docx: Path,
    student: StudentConfig,
) -> Path:
    """Build 《水利工程造价》实训.docx with guide cover page + ordered tables + attachments."""
    wb = load_workbook(merged_xlsx, data_only=False)
    doc = Document()
    _configure_base_styles(doc)

    # 第一页：完整保留实训指导书封面样式，并填入班级/姓名/学号
    _configure_section(doc.sections[0], landscape=False, cover=True)
    _write_guide_cover_page(doc, student)

    # 切入正文第一部分（竖版：总概算表、建筑工程概算表）
    _start_new_section(doc, landscape=False)
    _add_section_heading(doc, "一、工程部分概算表", level=1)

    schedule_titles = {sheet_name for _, _, sheet_name in SUBMISSION_SCHEDULE_SPECS}
    current_landscape = False

    for heading_text, _, sheet_name in SUBMISSION_SCHEDULE_SPECS:
        ws = wb[sheet_name]
        blocks = _extract_sheet_blocks(ws)
        need_landscape = any(b["max_col"] >= 8 for b in blocks)
        if need_landscape != current_landscape:
            _start_new_section(doc, landscape=need_landscape)
            current_landscape = need_landscape
        _add_section_heading(doc, heading_text, level=2)
        _render_sheet_blocks_to_docx(doc, ws, blocks, landscape=current_landscape)

    # 二、附件（单价表含顶部 14 列机械台时费计算表，统一用横向排版避免挤压）
    if not current_landscape:
        _start_new_section(doc, landscape=True)
        current_landscape = True

    _add_section_heading(doc, "二、附件", level=1)

    remaining_sheets = [ws for ws in wb.worksheets if ws.title not in schedule_titles]
    building_sheets, install_sheets = _split_unit_sheets(remaining_sheets)

    _add_section_heading(doc, "（一）建筑工程单价表", level=2)
    for idx, ws in enumerate(building_sheets, start=1):
        if idx > 1:
            doc.add_page_break()
        _add_section_heading(doc, f"{idx}. {ws.title}", level=3)
        blocks = _extract_sheet_blocks(ws)
        _render_sheet_blocks_to_docx(doc, ws, blocks, landscape=True)

    doc.add_page_break()
    _add_section_heading(doc, "（二）安装工程单价表", level=2)
    for idx, ws in enumerate(install_sheets, start=1):
        if idx > 1:
            doc.add_page_break()
        _add_section_heading(doc, f"{idx}. {ws.title}", level=3)
        blocks = _extract_sheet_blocks(ws)
        _render_sheet_blocks_to_docx(doc, ws, blocks, landscape=True)

    # （三）其他有关文件等资料（切回竖版，文字与 2~7 列表格排版更舒适）
    _start_new_section(doc, landscape=False)
    _add_section_heading(doc, "（三）其他有关文件等资料", level=2)
    if other_docx is not None and other_docx.exists():
        _append_other_docx_content(doc, other_docx)

    doc.save(output_docx)
    return output_docx


def _split_unit_sheets(sheets: Sequence[Any]) -> Tuple[List[Any], List[Any]]:
    building: List[Any] = []
    install: List[Any] = []
    for ws in sheets:
        if _is_install_unit_sheet(ws):
            install.append(ws)
        else:
            building.append(ws)
    return building, install


def _is_install_unit_sheet(ws) -> bool:
    for r in range(1, min(ws.max_row, 25) + 1):
        val = ws.cell(row=r, column=1).value
        if isinstance(val, str) and val.strip() == "安装工程单价表":
            return True
    return False


def _configure_base_styles(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(10.5)
    _set_east_asia_font(normal._element, "宋体")


def _set_east_asia_font(element, font_name: str) -> None:
    rpr = element.find(qn("w:rPr"))
    if rpr is None:
        rpr = OxmlElement("w:rPr")
        element.insert(0, rpr)
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:eastAsia"), font_name)


def _configure_section(section, landscape: bool, cover: bool = False) -> None:
    if landscape:
        section.orientation = WD_ORIENT.LANDSCAPE
        section.page_width = Mm(297)
        section.page_height = Mm(210)
        section.top_margin = Cm(1.5)
        section.bottom_margin = Cm(1.5)
        section.left_margin = Cm(1.5)
        section.right_margin = Cm(1.5)
    else:
        section.orientation = WD_ORIENT.PORTRAIT
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        if cover:
            section.top_margin = Cm(2.54)
            section.bottom_margin = Cm(2.54)
            section.left_margin = Cm(3.17)
            section.right_margin = Cm(3.17)
        else:
            section.top_margin = Cm(2.0)
            section.bottom_margin = Cm(2.0)
            section.left_margin = Cm(2.0)
            section.right_margin = Cm(2.0)


def _start_new_section(doc: Document, landscape: bool) -> None:
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    _configure_section(sec, landscape=landscape, cover=False)


def _write_guide_cover_page(doc: Document, student: StudentConfig) -> None:
    """Reproduce Page 1 cover of 《水利工程造价》实训指导书-2026ZWY.doc with student info."""
    title_lines = [
        ("广东水利电力职业技术学院", 36, True, 31.25, 23.45),
        ("《工程概预算》实训指导书", 36, True, 31.25, 23.45),
        ("某水利枢纽工程设计概算编制", 24, False, 0.0, 0.0),
    ]
    for text, pt_size, bold, before_pt, after_pt in title_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(before_pt)
        p.paragraph_format.space_after = Pt(after_pt)
        _add_styled_run(p, text, pt_size, bold=bold)

    for idx in range(3):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        if idx == 2:
            p.paragraph_format.space_before = Pt(15.65)
            p.paragraph_format.space_after = Pt(15.65)
        _add_styled_run(p, "", 16)

    info_lines = [
        ("班级：", f"  {student.class_name}  "),
        ("姓名：", f"    {student.name}    "),
        ("学号：", f"  {student.student_id}  "),
    ]
    for label, value in info_lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.first_line_indent = Pt(144)
        p.paragraph_format.space_before = Pt(15.65)
        p.paragraph_format.space_after = Pt(15.65)
        _add_styled_run(p, label, 16)
        _add_styled_run(p, value, 16, underline=True)

    for _ in range(5):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _add_styled_run(p, "", 16)

    for footer_text in ("广东水利电力职业技术学院", "2026年6月"):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        _add_styled_run(p, footer_text, 16)


def _add_styled_run(
    paragraph: Paragraph,
    text: str,
    pt_size: float,
    bold: bool = False,
    underline: bool = False,
) -> None:
    run = paragraph.add_run(text)
    run.font.name = "Times New Roman"
    run.font.size = Pt(pt_size)
    run.bold = bold
    run.underline = underline
    _set_east_asia_font(run._element, "宋体")


def _add_section_heading(doc: Document, text: str, level: int) -> None:
    p = doc.add_paragraph()
    sizes = {1: 15, 2: 12.5, 3: 11}
    before_pts = {1: 10, 2: 8, 3: 6}
    after_pts = {1: 6, 2: 4, 3: 3}
    p.paragraph_format.space_before = Pt(before_pts.get(level, 6))
    p.paragraph_format.space_after = Pt(after_pts.get(level, 3))
    p.paragraph_format.keep_with_next = True
    _add_styled_run(p, text, sizes.get(level, 10.5), bold=True)


def _find_right_trace_box(ws) -> Optional[Tuple[int, int, int, int]]:
    """Locate the independent 3x4 traceability table on the right side of a worksheet."""
    for r in range(1, ws.max_row - 1):
        for c in range(7, ws.max_column - 2):
            v0 = ws.cell(row=r, column=c).value
            v1 = ws.cell(row=r + 1, column=c).value
            v2 = ws.cell(row=r + 2, column=c).value
            if v0 == "编号" and v1 == "名称及规格" and v2 == "数据来源":
                return (r, c, r + 2, c + 3)
    return None


def _in_box(r: int, c: int, box: Optional[Tuple[int, int, int, int]]) -> bool:
    if box is None:
        return False
    r1, c1, r2, c2 = box
    return r1 <= r <= r2 and c1 <= c <= c2


def _extract_sheet_blocks(ws) -> List[Dict[str, Any]]:
    """Split a worksheet along blank rows into clean table blocks, excluding right trace tables."""
    trace_box = _find_right_trace_box(ws)

    # Determine non-empty main-table column bounds for every row.
    row_max_cols: Dict[int, int] = {}
    for r in range(1, ws.max_row + 1):
        max_c = 0
        for c in range(1, ws.max_column + 1):
            if _in_box(r, c, trace_box):
                continue
            val = ws.cell(row=r, column=c).value
            if val is not None and str(val).strip() != "":
                max_c = max(max_c, c)
        if max_c > 0:
            row_max_cols[r] = max_c

    # Include merged cells belonging to the main area in row_max_cols.
    for mr in ws.merged_cells.ranges:
        if _in_box(mr.min_row, mr.min_col, trace_box):
            continue
        top_val = ws.cell(row=mr.min_row, column=mr.min_col).value
        if top_val is not None and str(top_val).strip() != "":
            for r in range(mr.min_row, mr.max_row + 1):
                row_max_cols[r] = max(row_max_cols.get(r, 0), mr.max_col)

    blocks: List[Dict[str, Any]] = []
    cur_start: Optional[int] = None
    cur_max_col = 0
    for r in range(1, ws.max_row + 2):
        mc = row_max_cols.get(r, 0)
        if mc > 0:
            if cur_start is None:
                cur_start = r
            cur_max_col = max(cur_max_col, mc)
        elif cur_start is not None:
            blocks.append({"min_row": cur_start, "max_row": r - 1, "max_col": cur_max_col})
            cur_start = None
            cur_max_col = 0
    return blocks


def _render_sheet_blocks_to_docx(
    doc: Document, ws, blocks: List[Dict[str, Any]], landscape: bool
) -> None:
    evaluated = evaluate_sheet_values(ws)
    usable_width_mm = 267.0 if landscape else 170.0

    for block in blocks:
        min_r = block["min_row"]
        max_r = block["max_row"]
        max_c = block["max_col"]

        # Extract trailing "数据来源：..." row into a clean footnote below the Word table.
        source_note: Optional[str] = None
        last_val = evaluated.get((max_r, 1))
        if isinstance(last_val, str) and last_val.startswith("数据来源："):
            source_note = last_val
            max_r -= 1

        if max_r < min_r:
            continue

        num_rows = max_r - min_r + 1
        table = doc.add_table(rows=num_rows, cols=max_c)
        table.alignment = WD_TABLE_ALIGNMENT.CENTER
        table.autofit = False
        _set_table_borders(table)

        col_widths_mm = _compute_col_widths_mm(ws, max_c, usable_width_mm)
        _set_table_width_and_grid(table, col_widths_mm)

        # Apply merges within this block BEFORE writing cell contents.
        covered: Set[Tuple[int, int]] = set()
        for mr in ws.merged_cells.ranges:
            if mr.min_row >= min_r and mr.max_row <= max_r and mr.max_col <= max_c:
                r1 = mr.min_row - min_r
                r2 = mr.max_row - min_r
                c1 = mr.min_col - 1
                c2 = mr.max_col - 1
                if r1 != r2 or c1 != c2:
                    table.cell(r1, c1).merge(table.cell(r2, c2))
                    for rr in range(r1, r2 + 1):
                        for cc in range(c1, c2 + 1):
                            if (rr, cc) != (r1, c1):
                                covered.add((rr, cc))

        base_pt = 7.5 if max_c >= 12 else (8.5 if max_c >= 9 else 9.0)
        header_end_rel = _detect_header_end_rel(ws, min_r, max_r)
        repeat_header = header_end_rel <= 3

        for r_rel in range(num_rows):
            src_r = min_r + r_rel
            tr = table.rows[r_rel]._tr
            _set_row_cant_split(tr)
            if repeat_header and r_rel <= header_end_rel:
                _set_row_header(tr)

            for c_rel in range(max_c):
                if (r_rel, c_rel) in covered:
                    continue
                src_c = c_rel + 1
                src_cell = ws.cell(row=src_r, column=src_c)
                dst_cell = table.cell(r_rel, c_rel)
                dst_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
                _set_cell_margins(dst_cell, top=35, bottom=35, left=55, right=55)

                fill_hex = _extract_fill_hex(src_cell)
                if fill_hex:
                    _set_cell_shading(dst_cell, fill_hex)

                text = _format_evaluated_value(evaluated.get((src_r, src_c)), src_cell.number_format)
                is_bold = bool(src_cell.font and src_cell.font.bold)
                pt_size = base_pt + 1.5 if (r_rel == 0 and is_bold and max_c > 1 and _is_full_row_merged(ws, src_r, max_c)) else base_pt

                p = dst_cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.05
                p.alignment = _map_alignment(src_cell.alignment.horizontal if src_cell.alignment else None)
                _add_styled_run(p, text, pt_size, bold=is_bold)

        if source_note:
            p_note = doc.add_paragraph()
            p_note.paragraph_format.space_before = Pt(2)
            p_note.paragraph_format.space_after = Pt(6)
            _add_styled_run(p_note, source_note, 8.5)
        else:
            p_sp = doc.add_paragraph()
            p_sp.paragraph_format.space_before = Pt(0)
            p_sp.paragraph_format.space_after = Pt(4)


def _is_full_row_merged(ws, row_idx: int, max_c: int) -> bool:
    for mr in ws.merged_cells.ranges:
        if mr.min_row == row_idx and mr.max_row == row_idx and mr.min_col == 1 and mr.max_col >= max_c:
            return True
    return False


def _detect_header_end_rel(ws, min_r: int, max_r: int) -> int:
    """Identify header rows at the top of a table block so Word repeats them across pages."""
    header_end = 0
    for r in range(min_r, min(min_r + 6, max_r + 1)):
        fill_hex = _extract_fill_hex(ws.cell(row=r, column=1))
        if fill_hex == "D9E1F2":
            header_end = r - min_r
    return header_end


def _compute_col_widths_mm(ws, max_c: int, usable_width_mm: float) -> List[float]:
    raw_widths: List[float] = []
    for c in range(1, max_c + 1):
        w = ws.column_dimensions[get_column_letter(c)].width
        raw_widths.append(float(w) if w and w > 0 else 12.0)
    total = sum(raw_widths) or 1.0
    return [usable_width_mm * (w / total) for w in raw_widths]


def _set_table_width_and_grid(table: Table, col_widths_mm: List[float]) -> None:
    tbl_pr = table._tbl.tblPr
    total_twips = int(round(sum(col_widths_mm) * 56.6929))
    tbl_w = tbl_pr.find(qn("w:tblW"))
    if tbl_w is None:
        tbl_w = OxmlElement("w:tblW")
        tbl_pr.append(tbl_w)
    tbl_w.set(qn("w:w"), str(total_twips))
    tbl_w.set(qn("w:type"), "dxa")

    tbl_layout = tbl_pr.find(qn("w:tblLayout"))
    if tbl_layout is None:
        tbl_layout = OxmlElement("w:tblLayout")
        tbl_pr.append(tbl_layout)
    tbl_layout.set(qn("w:type"), "fixed")

    # Rebuild tblGrid with exact column widths.
    old_grid = table._tbl.find(qn("w:tblGrid"))
    if old_grid is not None:
        table._tbl.remove(old_grid)
    new_grid = OxmlElement("w:tblGrid")
    for w_mm in col_widths_mm:
        grid_col = OxmlElement("w:gridCol")
        grid_col.set(qn("w:w"), str(int(round(w_mm * 56.6929))))
        new_grid.append(grid_col)
    tbl_pr.addnext(new_grid)

    for row in table.rows:
        for idx, w_mm in enumerate(col_widths_mm):
            row.cells[idx].width = Mm(w_mm)


def _set_table_borders(table: Table) -> None:
    borders_xml = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '  <w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        '  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>'
        "</w:tblBorders>"
    )
    tbl_pr = table._tbl.tblPr
    existing = tbl_pr.find(qn("w:tblBorders"))
    if existing is not None:
        tbl_pr.remove(existing)
    tbl_pr.append(borders_xml)


def _set_cell_shading(cell, fill_hex: str) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    existing = tc_pr.find(qn("w:shd"))
    if existing is not None:
        tc_pr.remove(existing)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tc_pr.append(shd)


def _set_cell_margins(cell, top: int, bottom: int, left: int, right: int) -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    existing = tc_pr.find(qn("w:tcMar"))
    if existing is not None:
        tc_pr.remove(existing)
    tc_mar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        "</w:tcMar>"
    )
    tc_pr.append(tc_mar)


def _set_row_cant_split(tr) -> None:
    tr_pr = tr.find(qn("w:trPr"))
    if tr_pr is None:
        tr_pr = OxmlElement("w:trPr")
        tr.insert(0, tr_pr)
    if tr_pr.find(qn("w:cantSplit")) is None:
        tr_pr.append(OxmlElement("w:cantSplit"))


def _set_row_header(tr) -> None:
    tr_pr = tr.find(qn("w:trPr"))
    if tr_pr is None:
        tr_pr = OxmlElement("w:trPr")
        tr.insert(0, tr_pr)
    if tr_pr.find(qn("w:tblHeader")) is None:
        tr_pr.append(OxmlElement("w:tblHeader"))


def _extract_fill_hex(cell) -> Optional[str]:
    fill = getattr(cell, "fill", None)
    if not fill or fill.fill_type != "solid":
        return None
    rgb = getattr(fill.start_color, "rgb", None)
    if not isinstance(rgb, str):
        return None
    rgb_clean = rgb[-6:].upper()
    if rgb_clean in ("000000", "FFFFFF"):
        return None
    return rgb_clean


def _map_alignment(horizontal: Optional[str]) -> WD_ALIGN_PARAGRAPH:
    if horizontal == "center":
        return WD_ALIGN_PARAGRAPH.CENTER
    if horizontal == "right":
        return WD_ALIGN_PARAGRAPH.RIGHT
    return WD_ALIGN_PARAGRAPH.LEFT


def _format_evaluated_value(val: Any, number_format: Optional[str]) -> str:
    if val is None or val == "":
        return ""
    if isinstance(val, bool):
        return str(val)
    if isinstance(val, (int, float)):
        fmt = number_format or ""
        if "0.00" in fmt:
            return f"{val:,.2f}" if "," in fmt else f"{val:.2f}"
        if "#,##0" in fmt and float(val).is_integer():
            return f"{int(round(val)):,}"
        if isinstance(val, float):
            return f"{val:.2f}"
        return str(val)
    return str(val)


def _append_other_docx_content(dst_doc: Document, src_docx_path: Path) -> None:
    """Append paragraphs and tables from 其他有关文件等资料.docx in original order."""
    src_doc = Document(src_docx_path)
    p_iter = iter(src_doc.paragraphs)
    t_iter = iter(src_doc.tables)

    for child in src_doc.element.body:
        tag = child.tag.split("}")[-1]
        if tag == "p":
            src_p = next(p_iter)
            text = src_p.text.strip()
            if not text or text.endswith("其他有关文件等资料"):
                continue
            style_name = src_p.style.name if src_p.style else ""
            if style_name.startswith("Heading"):
                _add_section_heading(dst_doc, text, level=3)
            else:
                p = dst_doc.add_paragraph()
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(4)
                p.paragraph_format.line_spacing = 1.15
                _add_styled_run(p, text, 10.0)
        elif tag == "tbl":
            src_tbl = next(t_iter)
            _copy_docx_table(dst_doc, src_tbl, usable_width_mm=170.0)


def _copy_docx_table(dst_doc: Document, src_tbl: Table, usable_width_mm: float) -> None:
    n_rows = len(src_tbl.rows)
    n_cols = len(src_tbl.columns)
    dst_tbl = dst_doc.add_table(rows=n_rows, cols=n_cols)
    dst_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    dst_tbl.autofit = False
    _set_table_borders(dst_tbl)

    widths = [usable_width_mm / n_cols] * n_cols
    if n_cols == 7:
        widths = [18.0, 44.0, 21.0, 21.0, 22.0, 22.0, 22.0]
    elif n_cols == 2:
        widths = [110.0, 60.0]
    _set_table_width_and_grid(dst_tbl, widths)

    pt_size = 8.5 if n_cols >= 6 else 9.5
    for r_idx, src_row in enumerate(src_tbl.rows):
        tr = dst_tbl.rows[r_idx]._tr
        _set_row_cant_split(tr)
        if r_idx == 0:
            _set_row_header(tr)
        for c_idx, src_cell in enumerate(src_row.cells):
            dst_cell = dst_tbl.cell(r_idx, c_idx)
            dst_cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            _set_cell_margins(dst_cell, top=35, bottom=35, left=55, right=55)
            if r_idx == 0:
                _set_cell_shading(dst_cell, "D9E1F2")
            txt = src_cell.text.strip()
            p = dst_cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            if r_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif _looks_numeric(txt):
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            else:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            _add_styled_run(p, txt, pt_size, bold=(r_idx == 0))

    p_sp = dst_doc.add_paragraph()
    p_sp.paragraph_format.space_before = Pt(0)
    p_sp.paragraph_format.space_after = Pt(4)


def _looks_numeric(text: str) -> bool:
    if not text:
        return False
    cleaned = text.replace(",", "").replace("%", "").strip()
    try:
        float(cleaned)
        return True
    except ValueError:
        return False


def export_from_doc(doc_root: str = "doc", base_output_dir: str = "output") -> List[Path]:
    """Consolidate deliverables for all students directly from existing files under doc_root."""
    src_root = Path(doc_root)
    out_root = Path(base_output_dir)
    all_files: List[Path] = []
    for student in STUDENTS:
        tag = student_dir_tag(student)
        student_src = src_root / tag
        student_out = out_root / tag
        xlsx_path, docx_path = consolidate_student_dir(student_src, student_out, student)
        all_files.extend([xlsx_path, docx_path])
    return all_files
