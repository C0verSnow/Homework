"""冯宇浩毕业设计自动化流水线端到端真实校验测试。

测试覆盖：
1. `validate_project_data()` 单一数据源完整性与闭合校验；
2. 完整流水线 `generate_all()` 产出校验（5 Sheet Excel 公式与打印适配、3 张 300 DPI 图件、
   3 份规范 Word 版式/字数/摘要/8 段式结构、22 页 16:9 PPTX 几何防溢出）；
3. `chapters/` 队友章节热插拔替换真实合流测试；
4. 远端 CI 通过环境变量 `FENGYUHAO_PDF_DIR` 传入 LibreOffice 转出 PDF 后的 `pypdf` 文本与零报错断言。
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

import openpyxl
import pytest
from docx import Document
from PIL import Image
from pptx import Presentation
from pypdf import PdfReader

ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from build_docx import build_all_docx
from generate_all import generate_all
from project_data import (
    DREDGING_SCHEME_META,
    DREDGING_TABLE_1,
    FORMATTING_SPEC,
    GEOLOGY_DATA,
    HYDROLOGY_DATA,
    OUTPUT_FILES,
    PROJECT_META,
    STUDENT_INFO,
    TEAM_INTERFACES,
    validate_project_data,
)

EXCEL_ERROR_TOKENS = ("#REF!", "#NAME?", "#VALUE!", "#DIV/0!", "#N/A", "Err:")
FORBIDDEN_TOKENS = ("2026届", "0.2～0.5", "0.2~0.5", "唯一取值依据", "陈益山", "肖晟晟", "暂定分段纵坡", "待罗焕恒原表核实替换")
EXPECTED_EXCEL_SHEETS = (
    "工程特性汇总表",
    "6周协同进度甘特图",
    "清淤与水面线核验表",
    "护岸分段与838.19万概算表",
    "跨文件差异与接口台账",
)


@pytest.fixture(scope="module")
def generated_outputs(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, dict[str, Path]]:
    out_dir = tmp_path_factory.mktemp("fengyuhao_out")
    results = generate_all(output_dir=out_dir)
    return out_dir, results


def test_validate_project_data_summary() -> None:
    stats = validate_project_data()
    assert stats["student_id"] == "2413100114"
    assert stats["student_name"] == "冯宇浩"
    assert stats["graduation_year"] == "2027届"
    assert stats["advisor_name"] == "黄亚梅"
    assert stats["station_count"] == 13
    assert stats["waterline_ref_station_count"] == 24
    assert stats["revetment_stats"]["left_m"] == pytest.approx(2279.0)
    assert stats["revetment_stats"]["right_m"] == pytest.approx(2228.0)
    assert stats["revetment_stats"]["total_m"] == pytest.approx(4507.0)
    assert stats["revetment_stats"]["gabion_m"] == pytest.approx(3715.0)
    assert stats["revetment_stats"]["imitation_pile_m"] == pytest.approx(274.0)
    assert stats["revetment_stats"]["rubble_concrete_m"] == pytest.approx(518.0)
    assert stats["flood_stats"]["adopted_p20_m3s"] == pytest.approx(26.0)
    assert stats["flood_stats"]["adopted_p10_m3s"] == pytest.approx(31.5)
    assert stats["flood_stats"]["calc_diff_p20_pct"] < 20.0
    assert stats["flood_stats"]["calc_diff_p10_pct"] < 20.0
    assert stats["budget_stats"]["grand_total_wan"] == pytest.approx(838.19)
    assert stats["borehole_count"] == 6
    assert stats["control_point_count"] == 5
    assert stats["centerline_vertex_count"] == 376
    assert abs(stats["centerline_arc_length_m"] - 2313.06) < 2.0
    assert stats["discrepancy_count"] == 9
    assert stats["reference_count"] == 18


def test_new_dredging_scheme_and_geology_contract() -> None:
    assert PROJECT_META["governed_length_km"] == pytest.approx(2.313)
    assert GEOLOGY_DATA["total_drilling_m"] == pytest.approx(142.50)

    assert DREDGING_SCHEME_META["is_provisional"] is False
    assert DREDGING_SCHEME_META["weighted_avg_depth_m"] == pytest.approx(0.98)
    assert len(DREDGING_TABLE_1) == 13
    assert DREDGING_TABLE_1[0].design_bed_m == pytest.approx(39.86)
    assert DREDGING_TABLE_1[1].existing_bed_m == pytest.approx(40.75)
    assert DREDGING_TABLE_1[1].design_bed_m == pytest.approx(39.90)
    assert DREDGING_TABLE_1[6].dredging_depth_m == pytest.approx(1.25)  # HCK1+200 中游较深淤积段
    assert DREDGING_TABLE_1[9].design_bed_m == pytest.approx(43.20)  # HCK1+800
    assert DREDGING_TABLE_1[11].design_bed_m == pytest.approx(45.65)  # HCK2+200
    assert DREDGING_TABLE_1[-1].design_bed_m == pytest.approx(46.17)
    for idx, row in enumerate(DREDGING_TABLE_1, start=1):
        assert 0.85 - 1e-6 <= row.dredging_depth_m <= 1.25 + 1e-6, f"清疏深度越界：{row.station}={row.dredging_depth_m}"
        if 1 < idx < len(DREDGING_TABLE_1):
            assert int(round(row.chainage_m)) % 10 == 0, f"中间桩号非10的整数倍：{row.station}"
            assert "." not in row.station, f"中间桩号含小数：{row.station}"

    ws_sum = HYDROLOGY_DATA["waterline_summary"]
    assert ws_sum["channel_p20_max_drop_m"] == pytest.approx(1.25)
    assert ws_sum["channel_p10_max_drop_m"] == pytest.approx(1.38)

    zk5 = next(b for b in GEOLOGY_DATA["boreholes_table_1_2"] if b.code == "ZK5")
    assert zk5.spt_count is None, f"ZK5 标贯次数应为空白（None），实际：{zk5.spt_count}"

    fine_sand = next(sl for sl in GEOLOGY_DATA["soil_layers_table_3_13"] if sl.layer_code == "②-1")
    assert fine_sand.friction_coeff == pytest.approx(0.45)
    assert "0.40" in fine_sand.special_friction_note

    luo = next(r for r in TEAM_INTERFACES if r.member_name == "罗焕恒")
    assert luo.student_id == "2413070331"


def test_excel_deliverable(generated_outputs: tuple[Path, dict[str, Path]]) -> None:
    _, results = generated_outputs
    xlsx_path = results["characteristics_xlsx"]
    assert xlsx_path.is_file() and xlsx_path.stat().st_size > 10_000

    wb = openpyxl.load_workbook(xlsx_path, data_only=False)
    assert len(wb.sheetnames) == 5
    assert tuple(wb.sheetnames) == EXPECTED_EXCEL_SHEETS

    formulas: list[str] = []
    all_text_parts: list[str] = []
    for ws in wb.worksheets:
        assert ws.sheet_properties.pageSetUpPr.fitToPage is True, f"{ws.title} 未启用 fitToPage"
        assert ws.page_setup.fitToWidth == 1, f"{ws.title} fitToWidth 应为 1"
        for row in ws.iter_rows(values_only=True):
            for val in row:
                if val is None:
                    continue
                text_val = str(val)
                all_text_parts.append(text_val)
                if isinstance(val, str):
                    if val.startswith("="):
                        formulas.append(val.upper())
                    for err in EXCEL_ERROR_TOKENS:
                        assert err not in val, f"{ws.title} 存在非法错误字样 {err}: {val}"

    assert any("SUM(" in f for f in formulas), "Excel 缺少真实 =SUM(...) 公式"
    assert any("AVERAGE(" in f for f in formulas), "Excel 缺少真实 =AVERAGE(...) 公式"
    assert any("MAX(" in f for f in formulas), "Excel 缺少真实 =MAX(...) 公式"
    assert any("MIN(" in f for f in formulas), "Excel 缺少真实 =MIN(...) 公式"
    assert any("MOD(" in f for f in formulas), "Excel 缺少中间桩号 10 倍数 =MOD(...) 核验公式"

    # Sheet 3 解耦校验：包含 13 断面新方案子表 A 与 24 断面原水面线子表 B
    ws_hydro = wb["清淤与水面线核验表"]
    hydro_text = "\n".join(str(v) for row in ws_hydro.iter_rows(values_only=True) for v in row if v is not None)
    for token in ("子表A", "子表B", "黄场坑各片区河道清疏设计特性表_200m.xlsx", "39.86", "46.17", "40.71", "1.25", "1.38"):
        assert token in hydro_text, f"Sheet 3 缺少关键核验内容：{token}"

    # Sheet 5 校验：ZK5 标贯单元格必须为空白（None），且包含全部 6 名队友同步配合事项
    ws_disc = wb["跨文件差异与接口台账"]
    zk5_found = False
    for row in ws_disc.iter_rows(values_only=True):
        if len(row) >= 7 and row[1] == "ZK5":
            zk5_found = True
            assert row[6] is None, f"Sheet 5 中 ZK5 标贯单元格应为空白，实际：{row[6]!r}"
    assert zk5_found, "Sheet 5 未找到 ZK5 钻孔核验行"

    xlsx_text = "\n".join(all_text_parts)
    _assert_required_new_tokens(xlsx_text, "Excel 工作簿", require_luo_id=True)
    for base_kw in ("2.313", "4507", "26.0", "31.5", "142.50", "838.19"):
        assert base_kw in re.sub(r"\s+", "", xlsx_text), f"Excel 缺少保留基础数据：{base_kw}"
    for rec in TEAM_INTERFACES:
        assert rec.sync_action_item in xlsx_text, f"Excel 缺少队友 {rec.member_name} 的同步配合事项"
    _assert_no_forbidden_content(xlsx_text, "Excel 工作簿")


def test_png_figures(generated_outputs: tuple[Path, dict[str, Path]]) -> None:
    _, results = generated_outputs
    for key in ("location_map_png", "waterline_chart_png", "budget_chart_png"):
        png_path = results[key]
        assert png_path.is_file() and png_path.stat().st_size > 20_000
        with Image.open(png_path) as img:
            width, height = img.size
            assert width >= 1800 and height >= 1000, f"{key} 分辨率过低：{width}x{height}"
            dpi = img.info.get("dpi")
            assert dpi is not None, f"{key} 缺少 DPI 元数据"
            assert dpi[0] >= 295 and dpi[1] >= 295, f"{key} DPI 低于 300：{dpi}"


def test_docx_formatting_and_content(generated_outputs: tuple[Path, dict[str, Path]]) -> None:
    _, results = generated_outputs
    for key in ("chapters_1_4_12_docx", "group_merged_docx", "personal_report_docx"):
        p = results[key]
        assert p.is_file() and p.stat().st_size > 20_000

    doc = Document(str(results["personal_report_docx"]))

    # A4 尺寸与学院标准边距检查
    for sec in doc.sections:
        assert abs(sec.page_width.cm - 21.0) <= 0.2
        assert abs(sec.page_height.cm - 29.7) <= 0.2
        assert abs(sec.top_margin.cm - FORMATTING_SPEC.margin_top_cm) <= 0.15
        assert abs(sec.bottom_margin.cm - FORMATTING_SPEC.margin_bottom_cm) <= 0.15
        assert abs(sec.left_margin.cm - FORMATTING_SPEC.margin_left_cm) <= 0.15
        assert abs(sec.right_margin.cm - FORMATTING_SPEC.margin_right_cm) <= 0.15

    # 1.25 倍行距检查（检查正文段落或 Normal 样式）
    normal_ls = doc.styles["Normal"].paragraph_format.line_spacing
    has_125_spacing = (normal_ls is not None and abs(float(normal_ls) - 1.25) < 0.05) or any(
        p.paragraph_format.line_spacing is not None
        and abs(float(p.paragraph_format.line_spacing) - 1.25) < 0.05
        for p in doc.paragraphs
        if p.text.strip()
    )
    assert has_125_spacing, "个人版报告未配置 1.25 倍行距"

    full_text = _extract_docx_all_text(doc)
    compact_text = re.sub(r"\s+", "", full_text)

    # 8 段式完整结构校验（去除空白以兼容“摘  要”“目  录”“致  谢”等中文间距写法）
    for token in (STUDENT_INFO.school, STUDENT_INFO.student_id, "评语", "摘要", "目录", "参考文献", "致谢", "附录"):
        assert token in compact_text, f"个人版报告缺少 8 段式关键部分：{token}"
    for ch_no in range(1, 13):
        assert re.search(rf"第{ch_no}章", compact_text), f"个人版报告缺少第 {ch_no} 章"

    # 核心工程口径命中校验（含保留基础数据与新方案必填字段）
    for kw in (
        "2413100114",
        "冯宇浩",
        "推理公式法",
        "漫滩水面线",
        "2.313",
        "4507",
        "838.19",
        "白岗水",
        "26.0",
        "31.5",
        "142.50",
        "43.24",
    ):
        assert kw in compact_text, f"个人版报告缺少核心口径关键词：{kw}"
    _assert_required_new_tokens(full_text, "个人版 Word 报告", require_luo_id=True)
    _assert_no_forbidden_content(full_text, "个人版 Word 报告")

    # 同步检查小组统稿与核心三章 Word 零残留与口径闭合
    group_doc = Document(str(results["group_merged_docx"]))
    group_text = _extract_docx_all_text(group_doc)
    _assert_required_new_tokens(group_text, "小组统稿 Word 报告", require_luo_id=True)
    _assert_no_forbidden_content(group_text, "小组统稿 Word 报告")

    core_doc = Document(str(results["chapters_1_4_12_docx"]))
    core_text = _extract_docx_all_text(core_doc)
    _assert_required_new_tokens(core_text, "核心三章 Word 报告", require_luo_id=False)
    _assert_no_forbidden_content(core_text, "核心三章 Word 报告")

    # 摘要字数 <= 500 字校验
    abstract_text = _extract_abstract_text(doc)
    abstract_chars = len(re.findall(r"[\u4e00-\u9fff]", abstract_text))
    assert 80 <= abstract_chars <= FORMATTING_SPEC.max_abstract_words, (
        f"中文摘要汉字数异常：{abstract_chars}（要求 <= {FORMATTING_SPEC.max_abstract_words}）"
    )

    # 正文中文字数 >= 10000 校验
    body_cn_chars = _count_body_chinese_chars(doc)
    assert body_cn_chars >= FORMATTING_SPEC.min_body_words, (
        f"个人版报告正文汉字数不足：{body_cn_chars} < {FORMATTING_SPEC.min_body_words}"
    )


def test_hotplug_chapter_merge(tmp_path: Path) -> None:
    out_dir = tmp_path / "out"
    chap_dir = tmp_path / "chapters"
    chap_dir.mkdir(parents=True, exist_ok=True)

    target_iface = TEAM_INTERFACES[0]
    sentinel = "HOTPLUG_SENTINEL_LUOHUANHENG_2026"
    dropin = Document()
    dropin.add_heading("第2章 水文（队友热插拔实测稿）", level=1)
    dropin.add_paragraph(f"本段用于验证热插拔合流机制：{sentinel}，推理公式法 26.0 m³/s 核验通过。")
    dropin.add_heading("第3章 工程地质（队友热插拔实测稿）", level=1)
    dropin.add_paragraph("地勘 6 孔总进尺 142.50 m，②-1细砂为主要持力层。")
    dropin.save(str(chap_dir / target_iface.dropin_docx_filename))

    docx_paths = build_all_docx(output_dir=out_dir, chapters_dir=chap_dir)
    merged_doc = Document(str(docx_paths["group_merged_docx"]))
    merged_text = _extract_docx_all_text(merged_doc)

    assert sentinel in merged_text, "小组统稿文档未合入队友 chapters/ 热插拔内容"
    assert "已合流" in merged_text, "小组统稿附录合流台账未更新为“已合流”状态"


def test_pptx_deliverable(generated_outputs: tuple[Path, dict[str, Path]]) -> None:
    _, results = generated_outputs
    pptx_path = results["defense_pptx"]
    assert pptx_path.is_file() and pptx_path.stat().st_size > 20_000

    prs = Presentation(str(pptx_path))
    assert 20 <= len(prs.slides) <= 24, f"答辩 PPT 页数应在 20～24 页，实际 {len(prs.slides)}"
    assert abs(prs.slide_width.inches - 13.333) < 0.05
    assert abs(prs.slide_height.inches - 7.5) < 0.05

    all_text_parts: list[str] = []
    tol_emu = 5000  # 约 0.005 in 容差
    for slide_idx, slide in enumerate(prs.slides, start=1):
        for shape in slide.shapes:
            assert shape.left >= -tol_emu, f"P{slide_idx} 形状左越界：{shape.left}"
            assert shape.top >= -tol_emu, f"P{slide_idx} 形状上越界：{shape.top}"
            assert shape.left + shape.width <= prs.slide_width + tol_emu, f"P{slide_idx} 形状右越界"
            assert shape.top + shape.height <= prs.slide_height + tol_emu, f"P{slide_idx} 形状下越界"
            if shape.has_text_frame:
                all_text_parts.append(shape.text_frame.text)
            if shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        all_text_parts.append(cell.text)

    pptx_text = "\n".join(all_text_parts)
    pptx_compact = re.sub(r"\s+", "", pptx_text)
    for kw in (
        "冯宇浩",
        "2413100114",
        "黄场坑",
        "推理公式法",
        "2.313",
        "4507",
        "838.19",
        "白岗水",
        "26.0",
        "31.5",
        "142.50",
        "43.24",
    ):
        assert kw in pptx_compact, f"答辩 PPT 缺少核心口径关键词：{kw}"
    _assert_required_new_tokens(pptx_text, "答辩 PPTX", require_luo_id=True)
    _assert_no_forbidden_content(pptx_text, "答辩 PPTX")

    # 重点核验 P10（索引 9）完整展示 13 个控制断面（1 行表头 + 13 行数据）
    p10_tables = [shape.table for shape in prs.slides[9].shapes if shape.has_table]
    assert len(p10_tables) == 1, "P10 应包含 1 张 13 断面完整清疏表"
    assert len(p10_tables[0].rows) == 14, f"P10 清疏表应为 14 行（表头+13断面），实际 {len(p10_tables[0].rows)}"
    p10_text = "\n".join(cell.text for row in p10_tables[0].rows for cell in row.cells)
    assert "HCK0+000" in p10_text and "HCK2+313" in p10_text


def test_ci_converted_pdfs() -> None:
    pdf_dir_env = os.environ.get("FENGYUHAO_PDF_DIR")
    if not pdf_dir_env:
        pytest.skip("FENGYUHAO_PDF_DIR 未设置，跳过 CI LibreOffice PDF 校验")

    pdf_dir = Path(pdf_dir_env)
    assert pdf_dir.is_dir(), f"FENGYUHAO_PDF_DIR 不存在：{pdf_dir}"

    # 允许终版 PDF 保留 [待...] 占位符，但严禁出现旧口径/错别字/公式错误及误填答辩组长签字
    pdf_expectations = (
        ("personal_report_docx", 15, ("冯宇浩", "2413100114", "2.313", "4507", "26.0", "31.5", "142.50", "838.19"), True),
        ("group_merged_docx", 15, ("黄场坑", "推理公式法", "2.313", "4507", "838.19"), True),
        ("chapters_1_4_12_docx", 5, ("黄场坑", "2.313", "4507", "838.19"), False),
        ("defense_pptx", 20, ("冯宇浩", "黄场坑", "2.313", "4507", "26.0", "31.5", "142.50", "838.19"), True),
        ("characteristics_xlsx", 5, ("黄场坑", "2.313", "4507", "26.0", "31.5", "142.50", "838.19"), True),
    )

    for key, min_pages, required_tokens, require_luo_id in pdf_expectations:
        pdf_name = Path(OUTPUT_FILES[key].filename).with_suffix(".pdf").name
        pdf_path = pdf_dir / pdf_name
        assert pdf_path.is_file() and pdf_path.stat().st_size > 10_000, f"缺少或空 PDF：{pdf_path}"

        reader = PdfReader(str(pdf_path))
        assert len(reader.pages) >= min_pages, f"{pdf_name} 页数过少：{len(reader.pages)} < {min_pages}"
        if key == "defense_pptx":
            assert len(reader.pages) <= 24, f"{pdf_name} PPT 转换页数超出 24：{len(reader.pages)}"

        extracted = "\n".join((page.extract_text() or "") for page in reader.pages)
        extracted_compact = re.sub(r"\s+", "", extracted)
        for token in required_tokens:
            assert token in extracted_compact, f"{pdf_name} 抽字未命中关键词：{token}"
        for err in EXCEL_ERROR_TOKENS:
            assert err not in extracted, f"{pdf_name} 存在公式/转换错误字串：{err}"
        _assert_required_new_tokens(extracted, pdf_name, require_luo_id=require_luo_id)
        _assert_no_forbidden_content(extracted, pdf_name)


# ---------------------------------------------------------------------------
# 口径核验与 Word 文本提取辅助函数
# ---------------------------------------------------------------------------

def _assert_required_new_tokens(text: str, label: str, *, require_luo_id: bool) -> None:
    compact = re.sub(r"\s+", "", text)
    required = ["2027届", "黄亚梅", "0.85～1.25", "0.40", "1:1"]
    if require_luo_id:
        required.append("2413070331")
    for tok in required:
        assert tok in compact, f"{label} 缺少新方案必含字段：{tok}"
    assert re.search(r"1\.25\s*m", text), f"{label} 缺少 1.25 m 口径值"


def _assert_no_forbidden_content(text: str, label: str) -> None:
    compact = re.sub(r"\s+", "", text)
    for bad in FORBIDDEN_TOKENS:
        assert bad not in compact, f"{label} 残留禁止旧口径/错字：{bad}"

    # 针对 P=20%（5年一遇）语境，严禁将 P=10% 的最大降幅 1.38 m 误写到 P=20%
    p20_bug_pattern = re.compile(r"(?:P=20%|5年一遇)[^。；\n]{0,40}?(?:最大降幅|最大降)1\.38m")
    for match in p20_bug_pattern.finditer(compact):
        snippet = match.group(0)
        if "P=10%" not in snippet and "10年一遇" not in snippet and "P10" not in snippet:
            raise AssertionError(f"{label} 在 P=20% 语境中疑似残留最大降幅 1.38 m 误写：{snippet}")

    # 答辩组长签字旁严禁出现指导教师姓名黄亚梅
    assert not re.search(r"答辩组长签字[:：]?[^。\n]{0,12}黄亚梅", compact), (
        f"{label} 在答辩组长签字旁误填了指导教师姓名黄亚梅"
    )


def _extract_docx_all_text(doc: Document) -> str:
    parts: list[str] = []
    for sec in doc.sections:
        for hdr in (sec.header, sec.first_page_header):
            for p in hdr.paragraphs:
                if p.text:
                    parts.append(p.text)
    parts.extend(p.text for p in doc.paragraphs if p.text)
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                if cell.text:
                    parts.append(cell.text)
    return "\n".join(parts)


def _extract_abstract_text(doc: Document) -> str:
    collecting = False
    chunks: list[str] = []
    for p in doc.paragraphs:
        txt = p.text.strip()
        if not txt:
            continue
        compact = re.sub(r"\s+", "", txt)
        if not collecting:
            if compact == "摘要" or compact.startswith("中文摘要"):
                collecting = True
            continue
        if compact.startswith("关键词") or compact == "目录" or re.match(r"^第\s*1\s*章", txt):
            break
        chunks.append(txt)
    return "\n".join(chunks)


def _count_body_chinese_chars(doc: Document) -> int:
    """统计第 1 章正文起始至参考文献之间的全部中文汉字数（含正文表格，排除封面与目录）。"""
    ch1_indices = [
        idx
        for idx, p in enumerate(doc.paragraphs)
        if re.match(r"^第\s*1\s*章", p.text.strip())
    ]
    start_para_idx = ch1_indices[-1] if ch1_indices else 0

    end_para_idx = len(doc.paragraphs)
    for idx in range(start_para_idx + 1, len(doc.paragraphs)):
        compact = re.sub(r"\s+", "", doc.paragraphs[idx].text.strip())
        if compact == "参考文献":
            end_para_idx = idx
            break

    start_el = doc.paragraphs[start_para_idx]._p if doc.paragraphs else None
    end_el = doc.paragraphs[end_para_idx]._p if end_para_idx < len(doc.paragraphs) else None

    in_body = start_el is None
    chunks: list[str] = []
    for child in doc.element.body:
        if child is start_el:
            in_body = True
        if end_el is not None and child is end_el:
            break
        if in_body:
            chunks.append("".join(child.itertext()))

    return len(re.findall(r"[\u4e00-\u9fff]", "".join(chunks)))
