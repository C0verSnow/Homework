"""Unit and integration tests for hydraulic engineering cost estimation."""

from pathlib import Path
from docx import Document
from openpyxl import load_workbook

from budget_calc import (
    compute_management_fee,
    compute_section10_independent,
    compute_section9_materials,
    compute_student_budget,
    get_altitude_factors,
)
from budget_data import STUDENTS
from export_reports import export_all


def test_altitude_factors():
    assert get_altitude_factors(3500) == (1.20, 1.45)
    assert get_altitude_factors(4700) == (1.35, 1.75)


def test_student_budget_differences():
    huang = compute_student_budget(STUDENTS[0])  # 三类区 4700m
    feng = compute_student_budget(STUDENTS[1])   # 二类区 3500m
    assert huang["wages"]["工长"] == 37.93
    assert feng["wages"]["工长"] == 37.12
    assert huang["grand_total"] > feng["grand_total"]
    assert huang["part1_total"] > feng["part1_total"]


def test_management_fee_progressive():
    assert compute_management_fee(40000) == 40000 * 0.045
    assert compute_management_fee(60000) == 60000 * 0.035 + 500.0


def test_section9_and_section10():
    s9 = compute_section9_materials()
    assert s9["砂浆总用量(m³)"] == round(2376 * 0.361, 2)
    assert s9["中砂用量(m³)"] > 0
    assert s9["水泥32.5用量(t)"] > 0

    s10 = compute_section10_independent()
    assert s10["基本费用合计"] == 247817.0
    assert s10["基本预备费合计"] > 0
    assert s10["价差预备费合计"] > 0
    assert s10["建设期融资利息合计"] > 0
    assert s10["总投资"] > s10["基本费用合计"]


def test_export_all_files(tmp_path: Path):
    files = export_all(str(tmp_path))
    # 每位同学 9 个 xlsx + 1 个 docx，共 20 个文件
    assert len(files) == 20
    expected_suffixes = [
        "建筑工程概算表.xlsx",
        "机电设备及安装工程概算表.xlsx",
        "金属结构设备及安装工程概算表.xlsx",
        "施工临时工程概算表.xlsx",
        "独立费用概算表.xlsx",
        "建筑工程单价汇总表.xlsx",
        "安装工程单价汇总表.xlsx",
        "建筑工程单价表.xlsx",
        "安装工程单价表.xlsx",
        "其他有关文件等资料.docx",
    ]
    for s in STUDENTS:
        sdir = tmp_path / f"{s.student_id}{s.name}"
        for suf in expected_suffixes:
            fpath = sdir / f"{s.student_id}{s.name}{suf}"
            assert fpath.exists() and fpath.stat().st_size > 0
            if suf.endswith(".xlsx"):
                wb = load_workbook(fpath)
                assert len(wb.sheetnames) >= 1
                if suf == "建筑工程单价表.xlsx":
                    assert wb.sheetnames[0] == "施工机械台时费表"
                    assert len(wb.sheetnames) == 19
                    ws = wb["土方开挖(4m³挖掘机25t汽车运2km)"]
                    assert ws["A1"].value == "建筑工程单价表"
                    headers = [ws.cell(5, c).value for c in range(1, 7)]
                    assert headers == ["编号", "名称及规格", "单位", "数量", "单价（元）", "合计（元）"]
                    budget = compute_student_budget(s)
                    exc_unit = budget["building_unit_prices"]["土方开挖(4m³挖掘机25t汽车运2km)"]
                    assert exc_unit["定额编号"] == "010399"
                    assert exc_unit["单位"] == "100m³"
                    assert ws["B4"].value == "010399"
                    assert ws["D4"].value == "100m³（土方工程）"
                    expected_price = exc_unit["单价"]
                    last_row = ws.max_row
                    assert ws.cell(last_row, 2).value == "单价合计"
                    assert ws.cell(last_row, 6).value == expected_price
                    exc_row = next(r for r in budget["building_rows"] if r["名称"] == "1 土方开挖")
                    assert exc_row["单价(元)"] == round(expected_price / 100.0, 2)
            else:
                doc = Document(fpath)
                assert len(doc.paragraphs) > 3
                assert len(doc.tables) >= 4
