"""冯宇浩毕业设计 Word（.docx）三份交付物构建与队友章节热插拔合流主脚本。

一键生成以下三份符合《水利工程学院毕业设计论文格式要求（2024.11.22）》的原生 Word 文档：
1. `第1章综合说明_第4章工程任务规模_第12章结论建议.docx`（小组共享 3/5，冯宇浩主责三章精编稿）
2. `从化区城郊街黄场坑治理工程初步设计报告_小组统稿排版终版.docx`（小组共享 4/5，完整 8 段式统稿终版）
3. `2413100114_冯宇浩_从化区城郊街黄场坑治理工程初步设计报告.docx`（个人必交 ≥10000 字独立版）

热插拔合流机制：
- 自动扫描 `chapters/` 目录中队友提交的 `.docx`（支持 `TEAM_INTERFACES` 标准文件名及 `02_*.docx` / `ch02_*.docx` 编号前缀）；
- 严禁跨 Document 直接搬运 XML 节点（防 `rId` 冲突损坏文件），统一提取段落、标题层级、表格矩阵与内嵌图片字节流后按学院样式重建。

开源借鉴与设计参考：
- python-openxml/python-docx: https://github.com/python-openxml/python-docx (MIT)
- ianlinkstudy/chinese-formal-document-format: https://github.com/ianlinkstudy/chinese-formal-document-format (MIT)
- AfishInLake/WordFormat: https://github.com/AfishInLake/WordFormat (Apache-2.0)
- Gostyan/docx-skill-4-cn-paper: https://github.com/Gostyan/docx-skill-4-cn-paper (MIT)
- zxyasfas/paper_format_agent: https://github.com/zxyasfas/paper_format_agent (MIT)
"""

from __future__ import annotations

import argparse
import io
from pathlib import Path
from typing import Sequence

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

try:
    from content_chapters import (
        ChapterSpec,
        ContentBlock,
        FigureBlock,
        FormulaBlock,
        ParagraphBlock,
        TableBlock,
        build_abstract,
        build_acknowledgments,
        build_all_chapters,
        build_core_chapters,
        estimate_cjk_chars,
    )
    from docx_styles import (
        CONTENT_WIDTH_CM,
        FONT_LATIN,
        FONT_SIMHEI,
        FONT_SIMSUN,
        add_body_paragraph,
        add_body_section_break,
        add_chapter_heading,
        add_cover_page,
        add_figure,
        add_formula_line,
        add_grading_page,
        add_reference_entry,
        add_section_heading,
        add_special_heading,
        add_subsection_heading,
        add_three_line_table,
        create_formatted_document,
        insert_toc_field,
        set_body_paragraph_format,
        set_run_font,
    )
    from project_data import (
        CHAPTERS_DIR,
        DISCREPANCIES,
        FORMATTING_SPEC,
        OUTPUT_DIR,
        OUTPUT_FILES,
        PROJECT_META,
        REFERENCES,
        STUDENT_INFO,
        TEAM_INTERFACES,
        validate_project_data,
    )
except ImportError:
    from .content_chapters import (
        ChapterSpec,
        ContentBlock,
        FigureBlock,
        FormulaBlock,
        ParagraphBlock,
        TableBlock,
        build_abstract,
        build_acknowledgments,
        build_all_chapters,
        build_core_chapters,
        estimate_cjk_chars,
    )
    from .docx_styles import (
        CONTENT_WIDTH_CM,
        FONT_LATIN,
        FONT_SIMHEI,
        FONT_SIMSUN,
        add_body_paragraph,
        add_body_section_break,
        add_chapter_heading,
        add_cover_page,
        add_figure,
        add_formula_line,
        add_grading_page,
        add_reference_entry,
        add_section_heading,
        add_special_heading,
        add_subsection_heading,
        add_three_line_table,
        create_formatted_document,
        insert_toc_field,
        set_body_paragraph_format,
        set_run_font,
    )
    from .project_data import (
        CHAPTERS_DIR,
        DISCREPANCIES,
        FORMATTING_SPEC,
        OUTPUT_DIR,
        OUTPUT_FILES,
        PROJECT_META,
        REFERENCES,
        STUDENT_INFO,
        TEAM_INTERFACES,
        validate_project_data,
    )


# 第 5 章允许由黄山、黄盈斌、陈益铖三份分节文档按序合流
_CH5_SPLIT_FILENAMES: tuple[str, ...] = (
    TEAM_INTERFACES[1].dropin_docx_filename,
    TEAM_INTERFACES[2].dropin_docx_filename,
    TEAM_INTERFACES[3].dropin_docx_filename,
)

# 跨章打包文件对应的首个归属章节（若队友未拆成单章文件，则随首章合流并标记关联章状态）
_MULTI_CHAPTER_BUNDLES: dict[str, tuple[int, ...]] = {
    TEAM_INTERFACES[0].dropin_docx_filename: (2, 3),
    TEAM_INTERFACES[4].dropin_docx_filename: (6, 10),
    TEAM_INTERFACES[5].dropin_docx_filename: (7, 8, 9, 11),
}


def build_all_docx(
    output_dir: Path | None = None,
    chapters_dir: Path | None = None,
) -> dict[str, Path]:
    """入口一次性校验数据并生成冯宇浩全部 3 份 Word 交付物。"""
    validate_project_data()
    out_dir = Path(output_dir).resolve() if output_dir else OUTPUT_DIR
    ch_dir = Path(chapters_dir).resolve() if chapters_dir else CHAPTERS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    core_path = out_dir / OUTPUT_FILES["chapters_1_4_12_docx"].filename
    group_path = out_dir / OUTPUT_FILES["group_merged_docx"].filename
    personal_path = out_dir / OUTPUT_FILES["personal_report_docx"].filename

    _build_core_chapters_docx(core_path, figure_dir=out_dir)
    _build_full_report_docx(group_path, mode="group", figure_dir=out_dir, chapters_dir=ch_dir)
    _build_full_report_docx(personal_path, mode="personal", figure_dir=out_dir, chapters_dir=ch_dir)

    return {
        "chapters_1_4_12_docx": core_path,
        "group_merged_docx": group_path,
        "personal_report_docx": personal_path,
    }


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="生成冯宇浩毕业设计三份规范排版 Word 交付物（支持 chapters/ 队友章节热插拔合流）"
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=OUTPUT_DIR,
        help=f"输出目录（默认：{OUTPUT_DIR}）",
    )
    parser.add_argument(
        "--chapters-dir",
        type=Path,
        default=CHAPTERS_DIR,
        help=f"队友定稿 .docx 热插拔目录（默认：{CHAPTERS_DIR}）",
    )
    args = parser.parse_args(argv)
    generated = build_all_docx(output_dir=args.output_dir, chapters_dir=args.chapters_dir)
    for key, path in generated.items():
        print(f"[OK] {key}: {path} ({path.stat().st_size} bytes)")
    return 0


def _build_core_chapters_docx(target_path: Path, figure_dir: Path) -> None:
    """生成冯宇浩主责三章（第 1、4、12 章）小组共享精编稿。"""
    doc = create_formatted_document()
    chapters = build_core_chapters(mode="shared")

    add_cover_page(
        doc,
        school=STUDENT_INFO.school,
        college=STUDENT_INFO.college,
        graduation_year=STUDENT_INFO.graduation_year,
        doc_kind="毕业设计小组共享核心章节",
        title=f"{PROJECT_META['project_name']}\n初步设计报告（第1、4、12章）",
        subtitle="第1章 综合说明 · 第4章 工程任务和规模 · 第12章 结论与建议",
        info_rows=(
            ("专业班级：", f"{STUDENT_INFO.class_name}（{STUDENT_INFO.major}）"),
            ("主责编写：", f"{STUDENT_INFO.name}（学号：{STUDENT_INFO.student_id}）"),
            ("担任岗位：", "项目组长 / 总体统筹\n任务规模与统稿排版"),
            ("交叉校核：", "植秀坚"),
            ("指导教师：", STUDENT_INFO.advisor_name),
        ),
        footer_date=PROJECT_META["report_date"],
    )

    add_special_heading(doc, "目    录", size_pt=15.0, space_after_pt=12.0)
    insert_toc_field(doc, _collect_toc_entries(chapters, include_backmatter=False))

    add_body_section_break(doc, header_text=FORMATTING_SPEC.header_text)
    for idx, ch in enumerate(chapters):
        _render_chapter(doc, ch, figure_dir=figure_dir, page_break_before=(idx > 0))

    doc.save(str(target_path))


def _build_full_report_docx(
    target_path: Path,
    mode: str,
    figure_dir: Path,
    chapters_dir: Path,
) -> None:
    """生成完整 8 段式初步设计报告（mode='group' 小组统稿终版 / mode='personal' 冯宇浩个人独立版）。"""
    doc = create_formatted_document()
    chapters = build_all_chapters(mode=mode)
    dropin_plan = _discover_dropin_plan(chapters_dir)

    if mode == "group":
        roster = PROJECT_META["team_roster"]
        roster_str = f"{'、'.join(roster[:4])}、\n{'、'.join(roster[4:])}"
        cover_info = (
            ("专业班级：", f"{STUDENT_INFO.class_name}（{STUDENT_INFO.major}）"),
            ("项目组长：", f"{STUDENT_INFO.name}（统稿与格式终审）"),
            ("小组成员：", roster_str),
            ("学    号：", f"{STUDENT_INFO.student_id}（组长）"),
            ("指导教师：", STUDENT_INFO.advisor_name),
        )
        subtitle = "（24水工4班7人小组统稿排版终版）"
        grade_name = f"{STUDENT_INFO.name} 等7人"
    else:
        cover_info = (
            ("专业名称：", STUDENT_INFO.major),
            ("班    级：", STUDENT_INFO.class_name),
            ("学生姓名：", STUDENT_INFO.name),
            ("学    号：", STUDENT_INFO.student_id),
            ("指导教师：", STUDENT_INFO.advisor_name),
        )
        subtitle = "（个人独立提交成果报告）"
        grade_name = STUDENT_INFO.name

    # 01 扉页
    add_cover_page(
        doc,
        school=STUDENT_INFO.school,
        college=STUDENT_INFO.college,
        graduation_year=STUDENT_INFO.graduation_year,
        doc_kind="毕业设计说明书",
        title=f"{PROJECT_META['project_name']}\n初步设计报告",
        subtitle=subtitle,
        info_rows=cover_info,
        footer_date=PROJECT_META["report_date"],
    )

    # 02 成绩与评语（签字栏严格使用手签下划线 signature_placeholder，严禁印入指导教师姓名）
    add_grading_page(
        doc,
        title=PROJECT_META["report_title"],
        student_name=grade_name,
        student_id=STUDENT_INFO.student_id,
        class_name=STUDENT_INFO.class_name,
        major=STUDENT_INFO.major,
        signature_placeholder=STUDENT_INFO.signature_placeholder,
        date_placeholder=STUDENT_INFO.review_date_placeholder,
    )

    # 03 中文摘要与关键词
    abstract_text, keywords = build_abstract(mode=mode)
    add_special_heading(doc, "摘  要", size_pt=16.0, space_after_pt=12.0)
    add_body_paragraph(doc, abstract_text, indent_chars=2, space_after_pt=12.0)

    p_kw = doc.add_paragraph(style="Normal")
    set_body_paragraph_format(p_kw, font_size_pt=FORMATTING_SPEC.body_pt, indent_chars=0)
    r_kw_lbl = p_kw.add_run("关键词：")
    set_run_font(r_kw_lbl, FONT_SIMHEI, FONT_LATIN, FORMATTING_SPEC.body_pt, bold=True)
    r_kw_val = p_kw.add_run("； ".join(keywords))
    set_run_font(r_kw_val, FONT_SIMSUN, FONT_LATIN, FORMATTING_SPEC.body_pt, bold=False)
    doc.add_page_break()

    # 04 中文目录
    add_special_heading(doc, "目    录", size_pt=15.0, space_after_pt=12.0)
    insert_toc_field(doc, _collect_toc_entries(chapters, include_backmatter=True))

    # 05 正文（分节开启正文页眉与从 1 起编阿拉伯数字页码）
    add_body_section_break(doc, header_text=FORMATTING_SPEC.header_text)
    merge_statuses: dict[int, str] = {}
    for idx, ch in enumerate(chapters):
        # 仅小组统稿版自动替换队友原稿；个人版保持冯宇浩第一人称独立综述口径（但若队友提供单章仍可在台账注明参考来源）
        use_dropin = mode == "group" and ch.chapter_no in dropin_plan
        if use_dropin:
            src_files = dropin_plan[ch.chapter_no]
            add_chapter_heading(doc, ch.title, page_break_before=(idx > 0))
            for src_path in src_files:
                _append_dropin_docx_content(doc, src_path, expected_chapter_title=ch.title)
            names = "、".join(p.name for p in src_files)
            merge_statuses[ch.chapter_no] = f"已合流（来自 {names}）"
        else:
            _render_chapter(doc, ch, figure_dir=figure_dir, page_break_before=(idx > 0))
            if ch.chapter_no in (1, 4, 12):
                merge_statuses[ch.chapter_no] = "冯宇浩主责已定稿"
            elif ch.chapter_no in dropin_plan:
                names = "、".join(p.name for p in dropin_plan[ch.chapter_no])
                merge_statuses[ch.chapter_no] = f"个人独立综述（已参照 {names}）"
            else:
                merge_statuses[ch.chapter_no] = "基准稿[待队友交稿]"

    # 06 参考文献（另起一页）
    add_special_heading(doc, "参考文献", size_pt=14.0, page_break_before=True, space_after_pt=10.0)
    for ref in REFERENCES:
        add_reference_entry(doc, ref.seq, ref.citation)

    # 07 致谢（另起一页，限 1 页）
    add_special_heading(doc, "致  谢", size_pt=14.0, page_break_before=True, space_after_pt=12.0)
    for para in build_acknowledgments(mode=mode):
        add_body_paragraph(doc, para, indent_chars=2, space_after_pt=6.0)

    # 08 附录（另起一页）
    add_special_heading(doc, "附  录", size_pt=14.0, page_break_before=True, space_after_pt=10.0)
    _render_appendices(doc, merge_statuses=merge_statuses, cjk_estimate=estimate_cjk_chars(chapters))

    doc.save(str(target_path))


def _render_chapter(
    doc: Document,
    chapter: ChapterSpec,
    figure_dir: Path,
    page_break_before: bool,
) -> None:
    add_chapter_heading(doc, chapter.title, page_break_before=page_break_before)
    for sec in chapter.sections:
        add_section_heading(doc, sec.title)
        _render_blocks(doc, sec.blocks, figure_dir=figure_dir)
        for sub in sec.subsections:
            add_subsection_heading(doc, sub.title)
            _render_blocks(doc, sub.blocks, figure_dir=figure_dir)


def _render_blocks(doc: Document, blocks: Sequence[ContentBlock], figure_dir: Path) -> None:
    for blk in blocks:
        if isinstance(blk, ParagraphBlock):
            add_body_paragraph(
                doc,
                blk.text,
                indent_chars=blk.indent_chars,
                bold_prefix=blk.bold_prefix,
            )
        elif isinstance(blk, FormulaBlock):
            add_formula_line(doc, blk.formula_text, blk.formula_no)
        elif isinstance(blk, TableBlock):
            add_three_line_table(
                doc,
                headers=blk.headers,
                rows=blk.rows,
                col_widths_cm=blk.col_widths_cm,
                caption=blk.caption,
                note=blk.note or None,
                right_align_cols=blk.right_align_cols,
                center_align_cols=blk.center_align_cols,
            )
        elif isinstance(blk, FigureBlock):
            img_path = figure_dir / OUTPUT_FILES[blk.image_key].filename
            add_figure(
                doc,
                image_path=img_path,
                caption=blk.caption,
                width_cm=blk.width_cm,
                placeholder_note=blk.placeholder_note,
            )


def _render_appendices(
    doc: Document,
    merge_statuses: dict[int, str],
    cjk_estimate: int,
) -> None:
    add_section_heading(doc, f"附录A  原始资料跨文件差异统一口径台账（{len(DISCREPANCIES)}项）")
    add_body_paragraph(
        doc,
        f"本台账汇总指导书、地勘报告、测量报告、工程量模板与新13断面清疏方案之间全部{len(DISCREPANCIES)}处差异及全组统一执行口径，"
        "确保文字报告、Excel特性表、CAD图纸与投资概算全链路数据闭合。",
    )
    disc_rows = tuple(
        (str(d.seq), d.topic, d.unified_convention, d.owner, d.impact_scope)
        for d in DISCREPANCIES
    )
    add_three_line_table(
        doc,
        headers=("序号", "差异项", "统一执行口径", "核实责任人", "影响范围"),
        rows=disc_rows,
        col_widths_cm=(1.0, 2.5, 6.26, 2.1, 2.8),
        center_align_cols=(0, 3),
        caption=f"附表A.1  黄场坑治理工程原始资料差异统一执行口径表（共{len(DISCREPANCIES)}项）",
    )

    add_section_heading(doc, "附录B  毕业设计7人分工、热插拔合流与新方案配合台账")
    add_body_paragraph(
        doc,
        f"本报告正文结构化汉字规模约{cjk_estimate}字（不含表格数据与前后导页，满足学院不少于"
        f"{FORMATTING_SPEC.min_body_words}字规定）。其余6名队友将定稿 .docx 放入 chapters/ 目录后，"
        "重新运行 build_docx.py 即可自动替换对应基准章节并更新下表合流状态；附表B.2同步列出新13断面与优先1:1坡比方案下"
        "6名队友的核心配合与联动复核事项。",
    )
    team_rows: list[tuple[str, str, str, str, str]] = [
        (
            STUDENT_INFO.name,
            STUDENT_INFO.student_id,
            "第1、4、12章及统稿",
            "—（主责内置）",
            "冯宇浩主责已定稿",
        )
    ]
    iface_primary_ch = (2, 5, 5, 5, 6, 7)
    for iface, ch_no in zip(TEAM_INTERFACES, iface_primary_ch):
        team_rows.append(
            (
                iface.member_name,
                iface.student_id,
                iface.chapters,
                iface.dropin_docx_filename,
                merge_statuses.get(ch_no, "基准稿[待队友交稿]"),
            )
        )
    add_three_line_table(
        doc,
        headers=("成员", "学号", "主责章节", "热插拔文件名", "当前合流状态"),
        rows=tuple(team_rows),
        col_widths_cm=(1.5, 2.1, 3.6, 4.36, 3.1),
        center_align_cols=(0, 1),
        caption="附表B.1  24水工4班毕业设计7人分工与热插拔合流状态一览表",
    )

    sync_rows = tuple(
        (
            str(idx),
            iface.member_name,
            iface.student_id,
            iface.chapters,
            iface.sync_action_item,
        )
        for idx, iface in enumerate(TEAM_INTERFACES, start=1)
    )
    add_three_line_table(
        doc,
        headers=("序号", "队友姓名", "学号", "责任章节", "新方案同步配合事项"),
        rows=sync_rows,
        col_widths_cm=(1.0, 1.5, 2.1, 3.0, 7.06),
        center_align_cols=(0, 1, 2),
        caption="附表B.2  新13断面与优先1:1坡比方案全组6名队友同步配合事项清单",
        note="罗焕恒学号已补齐为2413070331；其余队友学号待提交个人定稿时补充完善。",
    )


def _collect_toc_entries(
    chapters: Sequence[ChapterSpec],
    include_backmatter: bool,
) -> list[tuple[int, str]]:
    entries: list[tuple[int, str]] = []
    for ch in chapters:
        entries.append((1, ch.title))
        for sec in ch.sections:
            entries.append((2, sec.title))
    if include_backmatter:
        entries.append((1, "参考文献"))
        entries.append((1, "致  谢"))
        entries.append((1, "附  录"))
    return entries


def _discover_dropin_plan(chapters_dir: Path) -> dict[int, list[Path]]:
    """扫描 chapters/ 目录，映射已提交的队友 .docx 至对应章节编号。"""
    plan: dict[int, list[Path]] = {}
    if not chapters_dir.is_dir():
        return plan

    # 1. 单章编号前缀匹配（如 02_水文_罗焕恒.docx / ch02_*.docx）
    for ch_no in range(2, 12):
        if ch_no == 4:
            continue
        matches = sorted(
            set(chapters_dir.glob(f"{ch_no:02d}_*.docx"))
            | set(chapters_dir.glob(f"ch{ch_no:02d}_*.docx"))
        )
        if matches:
            plan[ch_no] = list(matches)

    # 2. 第 5 章三份分工文档按序合流
    ch5_hits = [chapters_dir / fn for fn in _CH5_SPLIT_FILENAMES if (chapters_dir / fn).is_file()]
    if ch5_hits:
        plan.setdefault(5, [])
        for p in ch5_hits:
            if p not in plan[5]:
                plan[5].append(p)

    # 3. 队友跨章合并文档（若对应首章未被单章文件覆盖，则绑定到首章合流）
    for bundle_name, target_chapters in _MULTI_CHAPTER_BUNDLES.items():
        bundle_path = chapters_dir / bundle_name
        if bundle_path.is_file():
            lead_ch = target_chapters[0]
            plan.setdefault(lead_ch, [])
            if bundle_path not in plan[lead_ch]:
                plan[lead_ch].append(bundle_path)

    return plan


def _append_dropin_docx_content(
    target_doc: Document,
    src_path: Path,
    expected_chapter_title: str,
) -> None:
    """安全读取队友 .docx 的段落、表格与内嵌图片，并按学院规范样式重建到目标文档。"""
    src_doc = Document(str(src_path))
    para_map = {p._p: p for p in src_doc.paragraphs}
    tbl_map = {t._tbl: t for t in src_doc.tables}

    for child in src_doc.element.body:
        if child in para_map:
            p = para_map[child]
            _copy_paragraph_images(target_doc, src_doc, p)
            text = p.text.strip()
            if not text:
                continue
            style_name = (p.style.name if p.style else "").lower()
            if style_name.startswith("heading 1"):
                if text.replace(" ", "") != expected_chapter_title.replace(" ", ""):
                    add_section_heading(target_doc, text)
            elif style_name.startswith("heading 2"):
                add_section_heading(target_doc, text)
            elif style_name.startswith("heading 3"):
                add_subsection_heading(target_doc, text)
            else:
                add_body_paragraph(target_doc, text, indent_chars=2)
        elif child in tbl_map:
            tbl = tbl_map[child]
            matrix = [
                [cell.text.strip() for cell in row.cells]
                for row in tbl.rows
            ]
            if len(matrix) >= 2 and matrix[0]:
                add_three_line_table(target_doc, headers=matrix[0], rows=matrix[1:])


def _copy_paragraph_images(target_doc: Document, src_doc: Document, src_paragraph) -> None:
    """提取源段落内嵌图片二进制流并在目标文档中重新注册图片关系，避免 rId 冲突。"""
    blips = src_paragraph._p.findall(f".//{qn('a:blip')}")
    for blip in blips:
        r_id = blip.get(qn("r:embed"))
        if not r_id:
            continue
        rel = src_doc.part.rels.get(r_id)
        if rel is None:
            continue
        blob = rel.target_part.blob
        p_img = target_doc.add_paragraph(style="Normal")
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(4)
        p_img.add_run().add_picture(io.BytesIO(blob), width=Cm(min(13.2, CONTENT_WIDTH_CM)))


if __name__ == "__main__":
    raise SystemExit(main())
