"""Word（.docx）规范排版与 OOXML 底层样式引擎。

严格执行《水利工程学院学生毕业设计说明书（论文）文本格式要求及排版案例-2024.11.22》：
- A4 单面（21.0×29.7 cm），上下 2.54 cm、左右 3.17 cm、页眉 1.50 cm、页脚 1.75 cm；
- 中西文字体分离（中文宋体/黑体 + 西文 Times New Roman），剥离 *Theme 属性防覆盖；
- 正文小四宋体（12 pt）、1.25 倍行距、双写首行缩进（firstLineChars=200 + firstLine=480 twips）；
- 规范三线表（顶底 1.5 pt = sz 12、表头底 0.75 pt = sz 6、无竖线、tblHeader 跨页重复、cantSplit 防断行）；
- 分节断开页眉页脚继承（正文起居中页眉 + 阿拉伯数字页码从 1 起编）；
- Word 标准自动目录域 + 静态回退目录项（兼顾 LibreOffice 无头转 PDF 与 MS Word F9 刷新）。

开源借鉴与设计参考：
- python-openxml/python-docx: https://github.com/python-openxml/python-docx (MIT)
- ianlinkstudy/chinese-formal-document-format: https://github.com/ianlinkstudy/chinese-formal-document-format (MIT)
- AfishInLake/WordFormat: https://github.com/AfishInLake/WordFormat (Apache-2.0)
- Gostyan/docx-skill-4-cn-paper: https://github.com/Gostyan/docx-skill-4-cn-paper (MIT)
- zxyasfas/paper_format_agent: https://github.com/zxyasfas/paper_format_agent (MIT)
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable, Sequence

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_TAB_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

try:
    from project_data import FORMATTING_SPEC
except ImportError:
    from .project_data import FORMATTING_SPEC


FONT_SIMSUN = "SimSun"
FONT_SIMHEI = "SimHei"
FONT_LATIN = "Times New Roman"
THEME_FONT_ATTRS = ("asciiTheme", "hAnsiTheme", "eastAsiaTheme", "cstheme")
CONTENT_WIDTH_CM = round(
    21.0 - FORMATTING_SPEC.margin_left_cm - FORMATTING_SPEC.margin_right_cm, 2
)
DXA_PER_CM = 567


def create_formatted_document() -> Document:
    """创建已初始化 A4 页边距、核心中文字体样式及域自动更新标志的空白 Word 文档。"""
    doc = Document()
    configure_a4_section(doc.sections[0])
    _init_core_styles(doc)
    enable_auto_update_fields(doc)
    return doc


def configure_a4_section(section) -> None:
    """按学院排版规范配置 A4 页面尺寸、页边距与页眉页脚距边界。"""
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(FORMATTING_SPEC.margin_top_cm)
    section.bottom_margin = Cm(FORMATTING_SPEC.margin_bottom_cm)
    section.left_margin = Cm(FORMATTING_SPEC.margin_left_cm)
    section.right_margin = Cm(FORMATTING_SPEC.margin_right_cm)
    section.header_distance = Cm(FORMATTING_SPEC.header_distance_cm)
    section.footer_distance = Cm(FORMATTING_SPEC.footer_distance_cm)


def set_run_font(
    run,
    east_asia: str = FONT_SIMSUN,
    latin: str = FONT_LATIN,
    size_pt: float = 12.0,
    bold: bool = False,
    color_rgb: tuple[int, int, int] = (0, 0, 0),
) -> None:
    """同时绑定西文与东亚字体并剥离主题属性，防止 Word/LibreOffice 回退默认字体。"""
    run.font.name = latin
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.font.color.rgb = RGBColor(*color_rgb)
    r_pr = run._r.get_or_add_rPr()
    _apply_rfonts_xml(r_pr, east_asia=east_asia, latin=latin)


def set_body_paragraph_format(
    paragraph,
    font_size_pt: float = 12.0,
    indent_chars: int = 2,
    space_before_pt: float = 0.0,
    space_after_pt: float = 0.0,
    align: WD_ALIGN_PARAGRAPH = WD_ALIGN_PARAGRAPH.JUSTIFY,
) -> None:
    """配置 1.25 倍行距及双兼容首行缩进（firstLineChars 与 twips 并写）。"""
    pf = paragraph.paragraph_format
    pf.alignment = align
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = FORMATTING_SPEC.line_spacing_multiple
    pf.space_before = Pt(space_before_pt)
    pf.space_after = Pt(space_after_pt)

    p_pr = paragraph._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        p_pr.append(ind)
    for attr in ("firstLine", "firstLineChars", "left", "leftChars", "hanging", "hangingChars"):
        ind.attrib.pop(qn(f"w:{attr}"), None)
    if indent_chars > 0:
        # Word 优先识别 firstLineChars="200"，LibreOffice 回退读取 firstLine (twips)
        ind.set(qn("w:firstLineChars"), str(indent_chars * 100))
        ind.set(qn("w:firstLine"), str(int(round(font_size_pt * indent_chars * 20))))


def add_body_paragraph(
    doc: Document,
    text: str,
    indent_chars: int = 2,
    bold_prefix: str | None = None,
    space_after_pt: float = 0.0,
):
    """添加标准小四宋体正文段落，可选段首加粗引导词。"""
    p = doc.add_paragraph(style="Normal")
    set_body_paragraph_format(
        p,
        font_size_pt=FORMATTING_SPEC.body_pt,
        indent_chars=indent_chars,
        space_before_pt=0.0,
        space_after_pt=space_after_pt,
    )
    if bold_prefix:
        r_pre = p.add_run(bold_prefix)
        set_run_font(r_pre, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.body_pt, bold=True)
    r_txt = p.add_run(text)
    set_run_font(r_txt, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.body_pt, bold=False)
    return p


def add_chapter_heading(doc: Document, text: str, page_break_before: bool = True):
    """添加一级章标题（Heading 1，小三黑体 15 pt 居中，默认段前分页）。"""
    p = doc.add_paragraph(style="Heading 1")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = FORMATTING_SPEC.line_spacing_multiple
    pf.space_before = Pt(6)
    pf.space_after = Pt(12)
    pf.page_break_before = page_break_before
    pf.keep_with_next = True
    _clear_paragraph_indent(p)
    r = p.add_run(text)
    set_run_font(r, FONT_SIMHEI, FONT_LATIN, FORMATTING_SPEC.chapter_pt, bold=True)
    return p


def add_section_heading(doc: Document, text: str):
    """添加二级节标题（Heading 2，小四宋体 12 pt 加粗顶格，防页底孤立）。"""
    p = doc.add_paragraph(style="Heading 2")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = FORMATTING_SPEC.line_spacing_multiple
    pf.space_before = Pt(8)
    pf.space_after = Pt(4)
    pf.keep_with_next = True
    _clear_paragraph_indent(p)
    r = p.add_run(text)
    set_run_font(r, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.section_pt, bold=True)
    return p


def add_subsection_heading(doc: Document, text: str):
    """添加三级条标题（Heading 3，小四宋体 12 pt 加粗顶格）。"""
    p = doc.add_paragraph(style="Heading 3")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = FORMATTING_SPEC.line_spacing_multiple
    pf.space_before = Pt(4)
    pf.space_after = Pt(2)
    pf.keep_with_next = True
    _clear_paragraph_indent(p)
    r = p.add_run(text)
    set_run_font(r, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.section_pt, bold=True)
    return p


def add_special_heading(
    doc: Document,
    text: str,
    size_pt: float = 14.0,
    page_break_before: bool = False,
    space_after_pt: float = 12.0,
):
    """添加不入正文章节编号的居中黑体标题（摘要、目录、参考文献、致谢、附录）。"""
    p = doc.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = FORMATTING_SPEC.line_spacing_multiple
    pf.space_before = Pt(6)
    pf.space_after = Pt(space_after_pt)
    pf.page_break_before = page_break_before
    pf.keep_with_next = True
    _clear_paragraph_indent(p)
    r = p.add_run(text)
    set_run_font(r, FONT_SIMHEI, FONT_LATIN, size_pt, bold=True)
    return p


def add_caption(doc: Document, text: str, is_table: bool = True):
    """添加五号宋体（10.5 pt）居中图/表题注；表题自动开启 keep_with_next。"""
    p = doc.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = FORMATTING_SPEC.line_spacing_multiple
    pf.space_before = Pt(6 if is_table else 3)
    pf.space_after = Pt(3 if is_table else 8)
    pf.keep_with_next = is_table
    _clear_paragraph_indent(p)
    r = p.add_run(text)
    set_run_font(r, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.caption_pt, bold=False)
    return p


def add_formula_line(doc: Document, formula_text: str, formula_no: str):
    """添加五号宋体工程公式行：居中制表位放公式，右齐制表位放括号编号。"""
    p = doc.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = FORMATTING_SPEC.line_spacing_multiple
    pf.space_before = Pt(4)
    pf.space_after = Pt(4)
    _clear_paragraph_indent(p)
    pf.tab_stops.add_tab_stop(Cm(CONTENT_WIDTH_CM / 2.0), WD_TAB_ALIGNMENT.CENTER)
    pf.tab_stops.add_tab_stop(Cm(CONTENT_WIDTH_CM), WD_TAB_ALIGNMENT.RIGHT)

    r_formula = p.add_run(f"\t{formula_text}\t（{formula_no}）")
    set_run_font(r_formula, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.table_pt, bold=False)
    return p


def add_three_line_table(
    doc: Document,
    headers: Sequence[str],
    rows: Sequence[Sequence[str]],
    col_widths_cm: Sequence[float] | None = None,
    caption: str | None = None,
    note: str | None = None,
    header_rows: int = 1,
    right_align_cols: Iterable[int] = (),
    center_align_cols: Iterable[int] = (0,),
):
    """渲染严格符合学术与水利规范的三线表（固定列宽、跨页表头、行不劈裂）。"""
    if caption:
        add_caption(doc, caption, is_table=True)

    col_count = len(headers)
    widths = _normalize_col_widths(col_widths_cm, col_count)
    right_set = set(right_align_cols)
    center_set = set(center_align_cols)

    table = doc.add_table(rows=1 + len(rows), cols=col_count)
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    _configure_table_layout_and_grid(table, widths)
    _apply_three_line_borders(table, header_rows=header_rows)

    for c_idx, text in enumerate(headers):
        _fill_table_cell(
            table.cell(0, c_idx),
            str(text),
            width_cm=widths[c_idx],
            bold=True,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_pt=FORMATTING_SPEC.table_pt,
        )

    for r_offset, row_vals in enumerate(rows, start=1):
        for c_idx in range(col_count):
            val = str(row_vals[c_idx]) if c_idx < len(row_vals) else ""
            if c_idx in right_set:
                align = WD_ALIGN_PARAGRAPH.RIGHT
            elif c_idx in center_set:
                align = WD_ALIGN_PARAGRAPH.CENTER
            else:
                align = WD_ALIGN_PARAGRAPH.LEFT
            _fill_table_cell(
                table.cell(r_offset, c_idx),
                val,
                width_cm=widths[c_idx],
                bold=False,
                align=align,
                font_pt=FORMATTING_SPEC.table_pt,
            )

    if note:
        p_note = doc.add_paragraph(style="Normal")
        pf = p_note.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = 1.15
        pf.space_before = Pt(2)
        pf.space_after = Pt(6)
        _clear_paragraph_indent(p_note)
        r_n = p_note.add_run(f"注：{note}")
        set_run_font(r_n, FONT_SIMSUN, FONT_LATIN, 9.0, bold=False)
    else:
        p_gap = doc.add_paragraph(style="Normal")
        p_gap.paragraph_format.space_before = Pt(0)
        p_gap.paragraph_format.space_after = Pt(4)
        p_gap.paragraph_format.line_spacing = Pt(6)
    return table


def add_figure(
    doc: Document,
    image_path: Path | None,
    caption: str,
    width_cm: float = 13.6,
    placeholder_note: str = "",
) -> None:
    """居中插入工程图件及下方五号宋体题注；图件暂缺时绘制规范占位框不崩溃。"""
    clamped_w = min(width_cm, CONTENT_WIDTH_CM)
    if image_path is not None and image_path.is_file() and image_path.stat().st_size > 0:
        p_img = doc.add_paragraph(style="Normal")
        pf = p_img.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        pf.space_before = Pt(6)
        pf.space_after = Pt(2)
        pf.keep_with_next = True
        _clear_paragraph_indent(p_img)
        run = p_img.add_run()
        run.add_picture(str(image_path), width=Cm(clamped_w))
    else:
        tbl = doc.add_table(rows=1, cols=1)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        tbl.autofit = False
        _configure_table_layout_and_grid(tbl, [clamped_w])
        _apply_box_borders(tbl, sz="6", color="888888")
        tip = placeholder_note or f"[待插入工程图件：{image_path.name if image_path else caption}]"
        _fill_table_cell(
            tbl.cell(0, 0),
            tip,
            width_cm=clamped_w,
            bold=False,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_pt=FORMATTING_SPEC.caption_pt,
            min_height_cm=2.2,
        )
        # 占位框与下方图题保持同页
        for p in tbl.cell(0, 0).paragraphs:
            p.paragraph_format.keep_with_next = True

    add_caption(doc, caption, is_table=False)


def add_body_section_break(doc: Document, header_text: str | None = None):
    """插入下一页分节符，断开前导节页眉页脚继承，开启正文页眉与从 1 起编阿拉伯数字页码。"""
    sec = doc.add_section(WD_SECTION.NEW_PAGE)
    configure_a4_section(sec)
    sec.header.is_linked_to_previous = False
    sec.footer.is_linked_to_previous = False
    set_section_page_number_format(sec, fmt="decimal", start=1)

    hdr_p = sec.header.paragraphs[0]
    hdr_p.text = ""
    hdr_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hdr_p.paragraph_format.space_before = Pt(0)
    hdr_p.paragraph_format.space_after = Pt(0)
    _clear_paragraph_indent(hdr_p)
    _add_paragraph_bottom_border(hdr_p, sz="6")
    r_hdr = hdr_p.add_run(header_text or FORMATTING_SPEC.header_text)
    set_run_font(r_hdr, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.header_pt, bold=False)

    ftr_p = sec.footer.paragraphs[0]
    ftr_p.text = ""
    ftr_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ftr_p.paragraph_format.space_before = Pt(0)
    ftr_p.paragraph_format.space_after = Pt(0)
    _clear_paragraph_indent(ftr_p)
    add_field(ftr_p, "PAGE", font_size_pt=FORMATTING_SPEC.footer_pt)
    return sec


def set_section_page_number_format(section, fmt: str = "decimal", start: int = 1) -> None:
    """设置分节页码格式与起始编号。"""
    sect_pr = section._sectPr
    for old in sect_pr.findall(qn("w:pgNumType")):
        sect_pr.remove(old)
    pg_num = OxmlElement("w:pgNumType")
    pg_num.set(qn("w:fmt"), fmt)
    pg_num.set(qn("w:start"), str(start))
    sect_pr.append(pg_num)


def add_field(paragraph, instr: str, font_size_pt: float = 9.0) -> None:
    """向段落插入标准 Word 域（如 PAGE / NUMPAGES）。"""
    r_begin = paragraph.add_run()
    set_run_font(r_begin, FONT_SIMSUN, FONT_LATIN, font_size_pt)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    r_begin._r.append(fld_begin)

    r_instr = paragraph.add_run()
    set_run_font(r_instr, FONT_SIMSUN, FONT_LATIN, font_size_pt)
    instr_el = OxmlElement("w:instrText")
    instr_el.set(qn("xml:space"), "preserve")
    instr_el.text = f" {instr} "
    r_instr._r.append(instr_el)

    r_sep = paragraph.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(fld_sep)

    r_end = paragraph.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._r.append(fld_end)


def enable_auto_update_fields(doc: Document) -> None:
    """在 settings.xml 注入 w:updateFields，使 Word 打开文档时提示自动刷新目录与页码域。"""
    settings = doc.settings.element
    if settings.find(qn("w:updateFields")) is None:
        upd = OxmlElement("w:updateFields")
        upd.set(qn("w:val"), "true")
        settings.append(upd)


def insert_toc_field(doc: Document, fallback_entries: Sequence[tuple[int, str]]) -> None:
    """插入标准 Word TOC 域并在 separate..end 之间预填静态目录条目，防止 LibreOffice 导出空白目录页。"""
    p_open = doc.add_paragraph(style="Normal")
    p_open.paragraph_format.space_before = Pt(0)
    p_open.paragraph_format.space_after = Pt(2)
    _clear_paragraph_indent(p_open)

    r_begin = p_open.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    fld_begin.set(qn("w:dirty"), "true")
    r_begin._r.append(fld_begin)

    r_instr = p_open.add_run()
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = ' TOC \\o "1-3" \\h \\z \\u '
    r_instr._r.append(instr)

    r_sep = p_open.add_run()
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    r_sep._r.append(fld_sep)

    r_tip = p_open.add_run("（在 Microsoft Word 中全选按 F9 可自动刷新精确页码）")
    set_run_font(r_tip, FONT_SIMSUN, FONT_LATIN, 9.0, color_rgb=(90, 90, 90))

    last_p = p_open
    for level, title in fallback_entries:
        p_item = doc.add_paragraph(style="Normal")
        pf = p_item.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
        pf.line_spacing = 1.25
        pf.space_before = Pt(1 if level == 1 else 0)
        pf.space_after = Pt(1 if level == 1 else 0)
        _set_left_indent_twips(p_item, 0 if level == 1 else (level - 1) * 320)
        # 学院目录规范：章四号黑体（14pt），节四号宋体（14pt）
        east_font = FONT_SIMHEI if level == 1 else FONT_SIMSUN
        is_bold = level == 1
        r_item = p_item.add_run(title)
        set_run_font(r_item, east_font, FONT_LATIN, 14.0 if level <= 2 else 12.0, bold=is_bold)
        last_p = p_item

    r_end = last_p.add_run()
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    r_end._r.append(fld_end)


def add_reference_entry(doc: Document, seq: int, citation: str):
    """按顺序编码制添加五号宋体参考文献条目（悬挂缩进，二行对齐首行文字）。"""
    p = doc.add_paragraph(style="Normal")
    pf = p.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = FORMATTING_SPEC.line_spacing_multiple
    pf.space_before = Pt(0)
    pf.space_after = Pt(2)

    p_pr = p._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        p_pr.append(ind)
    for attr in ("firstLine", "firstLineChars", "left", "leftChars", "hanging", "hangingChars"):
        ind.attrib.pop(qn(f"w:{attr}"), None)
    ind.set(qn("w:left"), "480")
    ind.set(qn("w:hanging"), "480")

    r = p.add_run(f"[{seq}]  {citation}")
    set_run_font(r, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.reference_pt, bold=False)
    return p


def add_cover_page(
    doc: Document,
    school: str,
    college: str,
    graduation_year: str,
    doc_kind: str,
    title: str,
    subtitle: str,
    info_rows: Sequence[tuple[str, str]],
    footer_date: str,
) -> None:
    """按《5-排版要求》扉页规范生成 01 扉页（二号宋体加粗居中题目 + 小三宋体信息行）。"""
    p_school = doc.add_paragraph(style="Normal")
    p_school.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_school.paragraph_format.space_before = Pt(18)
    p_school.paragraph_format.space_after = Pt(4)
    _clear_paragraph_indent(p_school)
    set_run_font(p_school.add_run(school), FONT_SIMHEI, FONT_LATIN, 22.0, bold=True)

    p_col = doc.add_paragraph(style="Normal")
    p_col.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_col.paragraph_format.space_before = Pt(0)
    p_col.paragraph_format.space_after = Pt(16)
    _clear_paragraph_indent(p_col)
    set_run_font(p_col.add_run(college), FONT_SIMHEI, FONT_LATIN, 16.0, bold=True)

    p_kind = doc.add_paragraph(style="Normal")
    p_kind.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_kind.paragraph_format.space_before = Pt(6)
    p_kind.paragraph_format.space_after = Pt(24)
    _clear_paragraph_indent(p_kind)
    set_run_font(
        p_kind.add_run(f"{graduation_year}{doc_kind}"), FONT_SIMHEI, FONT_LATIN, 18.0, bold=True
    )

    p_title = doc.add_paragraph(style="Normal")
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(8)
    p_title.paragraph_format.space_after = Pt(10)
    p_title.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    p_title.paragraph_format.line_spacing = 1.35
    _clear_paragraph_indent(p_title)
    set_run_font(
        p_title.add_run(title), FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.cover_title_pt, bold=True
    )

    if subtitle:
        p_sub = doc.add_paragraph(style="Normal")
        p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_sub.paragraph_format.space_before = Pt(0)
        p_sub.paragraph_format.space_after = Pt(36)
        _clear_paragraph_indent(p_sub)
        set_run_font(p_sub.add_run(subtitle), FONT_SIMSUN, FONT_LATIN, 15.0, bold=False)

    tbl = doc.add_table(rows=len(info_rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    widths = [3.8, 9.2]
    _configure_table_layout_and_grid(tbl, widths)
    _clear_all_table_borders(tbl)
    for r_idx, (label, val) in enumerate(info_rows):
        _fill_table_cell(
            tbl.cell(r_idx, 0),
            label,
            width_cm=widths[0],
            bold=False,
            align=WD_ALIGN_PARAGRAPH.RIGHT,
            font_pt=15.0,
            min_height_cm=0.95,
        )
        c_val = tbl.cell(r_idx, 1)
        _fill_table_cell(
            c_val,
            val,
            width_cm=widths[1],
            bold=False,
            align=WD_ALIGN_PARAGRAPH.CENTER,
            font_pt=15.0,
            min_height_cm=0.95,
        )
        _set_cell_bottom_border(c_val, sz="6", color="000000")

    p_date = doc.add_paragraph(style="Normal")
    p_date.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_date.paragraph_format.space_before = Pt(48)
    p_date.paragraph_format.space_after = Pt(0)
    _clear_paragraph_indent(p_date)
    set_run_font(p_date.add_run(footer_date), FONT_SIMSUN, FONT_LATIN, 15.0, bold=False)
    doc.add_page_break()


def add_grading_page(
    doc: Document,
    title: str,
    student_name: str,
    student_id: str,
    class_name: str,
    major: str,
    signature_placeholder: str,
    date_placeholder: str,
) -> None:
    """按《5-排版要求》生成 02 毕业设计（论文）成绩与评语页（表内四号宋体加粗居中）。

    签字栏必须使用手签下划线占位符（signature_placeholder），严禁填入指导教师姓名。
    """
    add_special_heading(doc, "毕业设计（论文）成绩与评语", size_pt=16.0, space_after_pt=14.0)

    tbl = doc.add_table(rows=6, cols=4)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    widths = [2.8, 5.26, 2.8, 3.80]
    _configure_table_layout_and_grid(tbl, widths)
    _apply_box_borders(tbl, sz="6", color="000000")

    # 第1行：题目（合并后三列）
    tbl.cell(0, 1).merge(tbl.cell(0, 3))
    _fill_table_cell(tbl.cell(0, 0), "课题名称", widths[0], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.1)
    _fill_table_cell(tbl.cell(0, 1), title, sum(widths[1:]), bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.1)

    # 第2行：姓名、学号
    _fill_table_cell(tbl.cell(1, 0), "学生姓名", widths[0], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.0)
    _fill_table_cell(tbl.cell(1, 1), student_name, widths[1], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.0)
    _fill_table_cell(tbl.cell(1, 2), "学    号", widths[2], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.0)
    _fill_table_cell(tbl.cell(1, 3), student_id, widths[3], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.0)

    # 第3行：专业、班级
    _fill_table_cell(tbl.cell(2, 0), "专业名称", widths[0], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.0)
    _fill_table_cell(tbl.cell(2, 1), major, widths[1], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.0)
    _fill_table_cell(tbl.cell(2, 2), "班    级", widths[2], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.0)
    _fill_table_cell(tbl.cell(2, 3), class_name, widths[3], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.0)

    # 第4行：指导教师评语（通栏；签字横线严禁印入指导教师姓名）
    tbl.cell(3, 0).merge(tbl.cell(3, 3))
    _fill_table_cell(
        tbl.cell(3, 0),
        f"指导教师评语：\n\n\n\n\n指导教师签字：{signature_placeholder}        日期：{date_placeholder}",
        sum(widths),
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_pt=14.0,
        min_height_cm=6.2,
    )

    # 第5行：答辩小组评语（通栏；签字横线严禁印入指导教师姓名）
    tbl.cell(4, 0).merge(tbl.cell(4, 3))
    _fill_table_cell(
        tbl.cell(4, 0),
        f"答辩小组评语：\n\n\n\n\n答辩组长签字：{signature_placeholder}        日期：{date_placeholder}",
        sum(widths),
        bold=True,
        align=WD_ALIGN_PARAGRAPH.LEFT,
        font_pt=14.0,
        min_height_cm=6.2,
    )

    # 第6行：综合评定成绩
    _fill_table_cell(tbl.cell(5, 0), "综合成绩", widths[0], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.3)
    _fill_table_cell(tbl.cell(5, 1), "____________", widths[1], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.3)
    _fill_table_cell(tbl.cell(5, 2), "学院审定", widths[2], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.3)
    _fill_table_cell(tbl.cell(5, 3), "（盖章）", widths[3], bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, font_pt=14.0, min_height_cm=1.3)
    doc.add_page_break()


def _init_core_styles(doc: Document) -> None:
    style_specs = (
        ("Normal", FONT_SIMSUN, FORMATTING_SPEC.body_pt, False),
        ("Heading 1", FONT_SIMHEI, FORMATTING_SPEC.chapter_pt, True),
        ("Heading 2", FONT_SIMSUN, FORMATTING_SPEC.section_pt, True),
        ("Heading 3", FONT_SIMSUN, FORMATTING_SPEC.section_pt, True),
    )
    for style_name, ea_font, size_pt, is_bold in style_specs:
        if style_name not in doc.styles:
            continue
        style = doc.styles[style_name]
        style.font.name = FONT_LATIN
        style.font.size = Pt(size_pt)
        style.font.bold = is_bold
        style.font.color.rgb = RGBColor(0, 0, 0)
        if style_name == "Normal":
            style.paragraph_format.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
            style.paragraph_format.line_spacing = FORMATTING_SPEC.line_spacing_multiple
        r_pr = style.element.find(qn("w:rPr"))
        if r_pr is None:
            r_pr = OxmlElement("w:rPr")
            style.element.append(r_pr)
        _apply_rfonts_xml(r_pr, east_asia=ea_font, latin=FONT_LATIN)


def _apply_rfonts_xml(r_pr, east_asia: str, latin: str) -> None:
    r_fonts = r_pr.find(qn("w:rFonts"))
    if r_fonts is None:
        r_fonts = OxmlElement("w:rFonts")
        r_pr.insert(0, r_fonts)
    for attr in THEME_FONT_ATTRS:
        r_fonts.attrib.pop(qn(f"w:{attr}"), None)
    r_fonts.set(qn("w:ascii"), latin)
    r_fonts.set(qn("w:hAnsi"), latin)
    r_fonts.set(qn("w:cs"), latin)
    r_fonts.set(qn("w:eastAsia"), east_asia)


def _clear_paragraph_indent(paragraph) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is not None:
        p_pr.remove(ind)


def _set_left_indent_twips(paragraph, left_twips: int) -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    ind = p_pr.find(qn("w:ind"))
    if ind is None:
        ind = OxmlElement("w:ind")
        p_pr.append(ind)
    for attr in ("firstLine", "firstLineChars", "left", "leftChars", "hanging"):
        ind.attrib.pop(qn(f"w:{attr}"), None)
    if left_twips > 0:
        ind.set(qn("w:left"), str(left_twips))


def _add_paragraph_bottom_border(paragraph, sz: str = "6", color: str = "000000") -> None:
    p_pr = paragraph._p.get_or_add_pPr()
    for old in p_pr.findall(qn("w:pBdr")):
        p_pr.remove(old)
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), color)
    p_bdr.append(bottom)
    p_pr.append(p_bdr)


def _normalize_col_widths(col_widths_cm: Sequence[float] | None, col_count: int) -> list[float]:
    if not col_widths_cm or len(col_widths_cm) != col_count:
        even = round(CONTENT_WIDTH_CM / col_count, 2)
        return [even] * col_count
    total = sum(col_widths_cm)
    if total <= CONTENT_WIDTH_CM:
        return [float(w) for w in col_widths_cm]
    scale = CONTENT_WIDTH_CM / total
    return [round(float(w) * scale, 2) for w in col_widths_cm]


def _configure_table_layout_and_grid(table, widths_cm: Sequence[float]) -> None:
    tbl = table._tbl
    tbl_pr = tbl.tblPr

    for tag in ("w:tblW", "w:tblLayout", "w:tblCellMar"):
        for old in tbl_pr.findall(qn(tag)):
            tbl_pr.remove(old)

    total_dxa = int(round(sum(widths_cm) * DXA_PER_CM))
    tbl_w = OxmlElement("w:tblW")
    tbl_w.set(qn("w:w"), str(total_dxa))
    tbl_w.set(qn("w:type"), "dxa")
    tbl_pr.append(tbl_w)

    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)

    cell_mar = OxmlElement("w:tblCellMar")
    for side, val in (("top", "55"), ("bottom", "55"), ("left", "75"), ("right", "75")):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), val)
        el.set(qn("w:type"), "dxa")
        cell_mar.append(el)
    tbl_pr.append(cell_mar)

    old_grid = tbl.find(qn("w:tblGrid"))
    if old_grid is not None:
        tbl.remove(old_grid)
    tbl_grid = OxmlElement("w:tblGrid")
    for w_cm in widths_cm:
        col_el = OxmlElement("w:gridCol")
        col_el.set(qn("w:w"), str(int(round(w_cm * DXA_PER_CM))))
        tbl_grid.append(col_el)
    tbl_pr.addnext(tbl_grid)


def _apply_three_line_borders(table, header_rows: int = 1) -> None:
    tbl_pr = table._tbl.tblPr
    for old in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old)

    borders = OxmlElement("w:tblBorders")
    for side, val, sz in (
        ("top", "single", "12"),
        ("bottom", "single", "12"),
        ("left", "none", "0"),
        ("right", "none", "0"),
        ("insideH", "none", "0"),
        ("insideV", "none", "0"),
    ):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), val)
        if val != "none":
            el.set(qn("w:sz"), sz)
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), "000000")
        borders.append(el)
    tbl_pr.append(borders)

    for r_idx, row in enumerate(table.rows):
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))
        if r_idx < header_rows and tr_pr.find(qn("w:tblHeader")) is None:
            tr_pr.append(OxmlElement("w:tblHeader"))
        if r_idx == header_rows - 1:
            for cell in row.cells:
                _set_cell_bottom_border(cell, sz="6", color="000000")


def _apply_box_borders(table, sz: str = "6", color: str = "000000") -> None:
    tbl_pr = table._tbl.tblPr
    for old in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "bottom", "left", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), sz)
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), color)
        borders.append(el)
    tbl_pr.append(borders)
    for row in table.rows:
        tr_pr = row._tr.get_or_add_trPr()
        if tr_pr.find(qn("w:cantSplit")) is None:
            tr_pr.append(OxmlElement("w:cantSplit"))


def _clear_all_table_borders(table) -> None:
    tbl_pr = table._tbl.tblPr
    for old in tbl_pr.findall(qn("w:tblBorders")):
        tbl_pr.remove(old)
    borders = OxmlElement("w:tblBorders")
    for side in ("top", "bottom", "left", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:val"), "none")
        borders.append(el)
    tbl_pr.append(borders)


def _set_cell_bottom_border(cell, sz: str = "6", color: str = "000000") -> None:
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_bdr = tc_pr.find(qn("w:tcBorders"))
    if tc_bdr is None:
        tc_bdr = OxmlElement("w:tcBorders")
        tc_pr.append(tc_bdr)
    for old in tc_bdr.findall(qn("w:bottom")):
        tc_bdr.remove(old)
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), sz)
    bottom.set(qn("w:space"), "0")
    bottom.set(qn("w:color"), color)
    tc_bdr.append(bottom)


def _fill_table_cell(
    cell,
    text: str,
    width_cm: float,
    bold: bool,
    align: WD_ALIGN_PARAGRAPH,
    font_pt: float,
    min_height_cm: float | None = None,
) -> None:
    cell.width = Cm(width_cm)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    tc_pr = cell._tc.get_or_add_tcPr()
    for old in tc_pr.findall(qn("w:tcW")):
        tc_pr.remove(old)
    tc_w = OxmlElement("w:tcW")
    tc_w.set(qn("w:w"), str(int(round(width_cm * DXA_PER_CM))))
    tc_w.set(qn("w:type"), "dxa")
    tc_pr.append(tc_w)

    if min_height_cm is not None:
        tr_pr = cell._tc.getparent().get_or_add_trPr()
        for old in tr_pr.findall(qn("w:trHeight")):
            tr_pr.remove(old)
        tr_h = OxmlElement("w:trHeight")
        tr_h.set(qn("w:val"), str(int(round(min_height_cm * DXA_PER_CM))))
        tr_h.set(qn("w:hRule"), "atLeast")
        tr_pr.append(tr_h)

    lines = text.split("\n")
    p0 = cell.paragraphs[0]
    p0.text = ""
    _populate_cell_paragraph(p0, lines[0], bold=bold, align=align, font_pt=font_pt)
    for extra in lines[1:]:
        p_extra = cell.add_paragraph(style="Normal")
        _populate_cell_paragraph(p_extra, extra, bold=bold, align=align, font_pt=font_pt)


def _populate_cell_paragraph(
    paragraph, text: str, bold: bool, align: WD_ALIGN_PARAGRAPH, font_pt: float
) -> None:
    pf = paragraph.paragraph_format
    pf.alignment = align
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = 1.15
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)
    _clear_paragraph_indent(paragraph)
    r = paragraph.add_run(text)
    set_run_font(r, FONT_SIMSUN, FONT_LATIN, font_pt, bold=bold)
