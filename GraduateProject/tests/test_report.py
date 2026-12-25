"""端到端真实单元测试与 PDF 产物校验（使用 py-pdf/pypdf，无业务 mock）。

参考校验库：https://github.com/py-pdf/pypdf (BSD-3-Clause)
"""

from __future__ import annotations

from pathlib import Path
import re
from pypdf import PdfReader

from generate_report import BASE_DIR, generate_deliverables_md, generate_report
from report_data import EXPECTED_ROSTER, build_validated_payload


def test_payload_roster_and_coverage():
    payload = build_validated_payload()
    members = payload["members"]

    assert tuple(m["name"] for m in members) == EXPECTED_ROSTER
    assert len(members) == 7

    meta = payload["meta"]
    assert meta["academic_year"] == "2027 届"
    assert "2027 届" in meta["header_text"]
    assert meta["advisor_display"] == "黄亚梅"

    # 已知 4 人填写实号，其余 3 人统一保留占位下划线
    expected_known_ids = {
        "冯宇浩": "2413100114",
        "罗焕恒": "2413070331",
        "黄盈斌": "2413070120",
        "植秀坚": "2203800455",
    }
    for member in members:
        if member["name"] in expected_known_ids:
            assert member["student_id"] == expected_known_ids[member["name"]]
        else:
            assert "_" in member["student_id"]
    assert all(m["reviewed_by"] != m["name"] for m in members)
    assert len(payload["engineering_indicators"]) >= 6
    assert len(payload["deliverables"]) == 4
    assert len(payload["discrepancy_notes"]) >= 6
    assert len(payload["handoff_interfaces"]) >= 5
    assert len(payload["file_deliverables"]) >= 21


def test_workload_balance_fairness():
    payload = build_validated_payload()
    summary = payload["workload_summary"]

    assert summary["member_count"] == 7
    assert summary["max_min_ratio"] <= 1.10
    assert summary["cv_hours_pct"] <= 5.0
    assert summary["cv_weighted_pct"] <= 5.0

    for member in payload["members"]:
        assert abs(member["dev_pct"]) <= 5.0
        assert abs(member["weighted_dev_pct"]) <= 5.0
        assert 13.0 <= member["share_pct"] <= 15.5


def test_generate_pdf_end_to_end(tmp_path: Path):
    out_pdf = tmp_path / "分工责任报告.pdf"
    generated = generate_report(out_pdf)

    assert generated == out_pdf.resolve()
    assert out_pdf.exists()
    raw_bytes = out_pdf.read_bytes()
    assert raw_bytes.startswith(b"%PDF-")
    assert len(raw_bytes) > 20_000

    reader = PdfReader(str(out_pdf))
    page_count = len(reader.pages)
    assert 6 <= page_count <= 20

    page_texts = [page.extract_text() or "" for page in reader.pages]
    for idx, text in enumerate(page_texts, start=1):
        assert text.strip(), f"第 {idx} 页提取文本为空，疑似空白溢出页"

    full_text = "\n".join(page_texts)
    # Typst cjk-latin-spacing 与封面字距会在 pypdf 文本提取中插入视觉空格，校验内容前去空白归一化
    compact_text = re.sub(r"\s+", "", full_text)

    # 校验 7 人全员名单与核心工程信息完整
    for name in EXPECTED_ROSTER:
        assert name in compact_text, f"PDF 缺失成员姓名：{name}"

    required_tokens = (
        "广东水利电力职业技术学院",
        "水利工程学院",
        "2027届",
        "黄亚梅",
        "2413100114",
        "2413070331",
        "2413070120",
        "2203800455",
        "24水工4班",
        "从化区城郊街黄场坑治理工程",
        "2.313",
        "4.507",
        "838.19",
        "0.85～1.25",
        "1.25",
        "1:1",
        "39.86",
        "46.17",
        "40.71",
        "ZK5",
        "0.45",
        "0.40",
        "分工责任报告",
        "工作量",
        "甘特图",
        "原始资料差异核验",
        "签字",
    )
    for token in required_tokens:
        assert token in compact_text, f"PDF 缺失关键内容：{token}"

    # 校验零旧口径、错字与模板泄漏，且第 8 章审核签字框仍保持空白手签横线
    forbidden_tokens = ("\ufffd", "sys.inputs", "TODO", "TBD", "None")
    for bad in forbidden_tokens:
        assert bad not in full_text, f"PDF 出现异常泄漏字符：{bad!r}"

    forbidden_compact_tokens = (
        "2026届",
        "陈益山",
        "肖晟晟",
        "0.2～0.5",
        "0.2~0.5",
        "唯一取值依据",
        "9～12个控制",
        "24个桩号",
        "指导教师签字：黄亚梅",
    )
    for bad in forbidden_compact_tokens:
        assert bad not in compact_text, f"PDF 残留旧口径或错误签字填充：{bad!r}"

    # 校验已真实嵌入 Noto CJK 中文字体
    embedded_fonts = _collect_pdf_base_fonts(reader)
    assert any("Noto" in font and "CJK" in font for font in embedded_fonts), (
        f"未检测到 Noto CJK 字体嵌入，实际字体：{sorted(embedded_fonts)}"
    )


def test_archived_pdf_if_present(tmp_path: Path):
    archived_pdf = BASE_DIR / "分工责任报告.pdf"
    if not archived_pdf.exists():
        return

    fresh_pdf = generate_report(tmp_path / "fresh.pdf")
    archived_reader = PdfReader(str(archived_pdf))
    fresh_reader = PdfReader(str(fresh_pdf))

    assert len(archived_reader.pages) == len(fresh_reader.pages)
    archived_compact = re.sub(
        r"\s+", "", "\n".join(p.extract_text() or "" for p in archived_reader.pages)
    )
    for name in EXPECTED_ROSTER:
        assert name in archived_compact


def test_generate_deliverables_md_end_to_end(tmp_path: Path):
    out_md = tmp_path / "各人员产出文件清单.md"
    generated = generate_deliverables_md(out_md)

    assert generated == out_md.resolve()
    assert out_md.exists()
    content = out_md.read_text(encoding="utf-8")
    assert len(content) > 2_000

    for name in EXPECTED_ROSTER:
        assert name in content, f"Markdown 清单缺失成员姓名：{name}"

    for ext in (".docx", ".xlsx", ".dwg", ".pdf", ".pptx", ".png"):
        assert ext in content, f"Markdown 清单缺失关键文件后缀：{ext}"

    for heading in (
        "先说大前提",
        "逐人详细文件清单",
        "按文件类型汇总",
        "文件交接时间轴",
        "每人必交个人打包清单",
        "10000",
        "2027",
        "黄亚梅",
        "0.85～1.25",
        "1.25",
        "1:1",
        "39.86",
        "40.71",
        "ZK5",
        "0.45",
        "0.40",
    ):
        assert heading in content, f"Markdown 清单缺失关键章节/内容：{heading}"

    compact_md = re.sub(r"\s+", "", content)
    for bad in ("2026届", "陈益山", "肖晟晟", "0.2～0.5", "唯一取值依据"):
        assert bad not in compact_md, f"Markdown 清单残留旧口径：{bad!r}"

    archived_md = BASE_DIR / "各人员产出文件清单.md"
    if archived_md.exists():
        assert archived_md.read_text(encoding="utf-8") == content


def _collect_pdf_base_fonts(reader: PdfReader) -> set[str]:
    fonts: set[str] = set()
    for page in reader.pages:
        resources = page.get("/Resources")
        if not resources:
            continue
        font_dict = resources.get("/Font")
        if not font_dict:
            continue
        for font_obj in font_dict.values():
            resolved = font_obj.get_object()
            base_font = resolved.get("/BaseFont")
            if base_font:
                fonts.add(str(base_font))
    return fonts
