"""Unit and integration tests for hydraulic engineering cost estimation."""

from pathlib import Path

from docx import Document
from docx.enum.section import WD_ORIENT
from openpyxl import load_workbook

from budget_calc import (
    compute_management_fee,
    compute_section10_independent,
    compute_section9_materials,
    compute_student_budget,
    get_altitude_factors,
)
from budget_data import BUILDING_UNIT_QUOTAS, STUDENTS
from consolidate_reports import (
    FINAL_DOCX_NAME,
    FINAL_XLSX_NAME,
    SUBMISSION_SCHEDULE_SPECS,
    evaluate_sheet_values,
)
from export_reports import export_all, export_from_doc, export_split_student_files


def test_altitude_factors():
    assert get_altitude_factors(2000) == (1.00, 1.00)
    assert get_altitude_factors(3500) == (1.20, 1.45)
    assert get_altitude_factors(4700) == (1.35, 1.75)


def test_student_budget_differences():
    huang = compute_student_budget(STUDENTS[0])  # 三类区 4700m
    feng = compute_student_budget(STUDENTS[1])   # 二类区 3500m
    assert huang["wages"]["工长"] == 37.93
    assert feng["wages"]["工长"] == 37.12
    assert huang["grand_total"] > feng["grand_total"]
    assert huang["part1_total"] > feng["part1_total"]

    # 核验定额单位均已改为原定额计量单位（不再折算为 1m³/1m²/1m/1根）
    b_prices = feng["building_unit_prices"]
    assert b_prices["混凝土衬砌(平洞C20三级配泵入仓)"]["单位"] == "100m³"
    assert b_prices["土方回填(1m³挖掘机8t汽车运1km+轮胎碾压实)"]["单位"] == "100m³"
    assert b_prices["石方开挖(平洞Ⅸ级风钻1m³装载机8t运2km)"]["单位"] == "100m³"
    assert b_prices["模板制作与安装(平洞钢模板)"]["单位"] == "100m²"
    assert b_prices["固结灌浆钻孔(风钻Ⅸ级)"]["单位"] == "100m"
    assert b_prices["固结灌浆(隧洞8Lu)"]["单位"] == "100m"
    assert b_prices["锚杆支护(地面砂浆锚杆Φ22总长3m嵌岩2m)"]["单位"] == "100根"
    assert feng["install_unit_prices"]["母线(带形铜母线 750mm²)"]["单位"] == "100m/单相"

    # 核验概算表与单价表的 100 单位折算一致性
    lining_up = b_prices["混凝土衬砌(平洞C20三级配泵入仓)"]["单价"]
    lining_row = next(r for r in feng["building_rows"] if r["部分"] == "引水隧洞" and "混凝土衬砌" in r["名称"])
    assert lining_row["单价(元)"] == round(lining_up / 100.0, 2)

    bus_up = feng["install_unit_prices"]["母线(带形铜母线 750mm²)"]["单价"]
    bus_row = next(r for r in feng["em_rows"] if "母线" in r["名称"])
    assert bus_row["安装单价(元)"] == round(bus_up / 100.0, 2)

    # 核验安-02 带形铜母线套用铝母线定额人工×1.4，且与高海拔人工系数（1.35 / 1.20）连乘而非替换
    huang_bus = huang["install_unit_prices"]["母线(带形铜母线 750mm²)"]
    assert huang_bus["单价编号"] == "安-02"
    huang_bus_hrs = {g: h for g, h, _, _ in huang_bus["明细"]["labor_items"]}
    assert huang_bus_hrs == {
        "工长": round(17.0 * 1.35 * 1.4, 4),
        "高级工": round(86.0 * 1.35 * 1.4, 4),
        "中级工": round(143.0 * 1.35 * 1.4, 4),
        "初级工": round(40.0 * 1.35 * 1.4, 4),
    }
    feng_bus_hrs = {
        g: h for g, h, _, _ in feng["install_unit_prices"]["母线(带形铜母线 750mm²)"]["明细"]["labor_items"]
    }
    assert feng_bus_hrs["工长"] == round(17.0 * 1.20 * 1.4, 4)

    # 核验安-01 发电机人工仅乘高海拔系数，未受 1.4 影响
    huang_gen_hrs = {
        g: h for g, h, _, _ in huang["install_unit_prices"]["发电机 sfwg20 (200t/台)"]["明细"]["labor_items"]
    }
    assert huang_gen_hrs["工长"] == round(778.0 * 1.35, 4)

    # 核验柴油按基价进机械使用费、价差进材料补差
    exc_detail = b_prices["土方开挖(4m³挖掘机25t汽车运2km)"]["明细"]
    diff_names = [item[0] for item in exc_detail["mat_diff_items"]]
    assert "柴油" in diff_names


def test_management_fee_progressive():
    assert compute_management_fee(40000) == 40000 * 0.045
    assert compute_management_fee(60000) == 60000 * 0.035 + 500.0


def test_section9_and_section10():
    s9 = compute_section9_materials()
    assert s9["砂浆总用量(m³)"] == round(2376 * 0.344, 2)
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
    # 每位同学最终只产出 1 个汇总 xlsx + 1 个排版 docx，共 4 个文件
    assert len(files) == 4
    expected_schedule_sheets = [sheet_name for _, _, sheet_name in SUBMISSION_SCHEDULE_SPECS]
    expected_building_sheets = [k[:28].replace("/", "_") for k in BUILDING_UNIT_QUOTAS]
    expected_install_sheets = [
        "发电机 sfwg20 (200t_台)",
        "母线(带形铜母线 750mm²)",
        "发电电压设备 (15kV, 费率法)",
    ]
    expected_all_sheets = (
        expected_schedule_sheets + expected_building_sheets + expected_install_sheets
    )

    for s in STUDENTS:
        tag = f"{s.seq_no or s.student_id}{s.name}"
        sdir = tmp_path / tag
        budget = compute_student_budget(s)
        actual_names = sorted(p.name for p in sdir.iterdir())
        assert actual_names == sorted([FINAL_XLSX_NAME, FINAL_DOCX_NAME])

        # 1. 校验汇总 xlsx（29 个去重 Sheet、公式完整、溯源小表与来源注无 .md 字样）
        xlsx_path = sdir / FINAL_XLSX_NAME
        assert xlsx_path.exists() and xlsx_path.stat().st_size > 0
        wb = load_workbook(xlsx_path, data_only=False)
        assert wb.sheetnames == expected_all_sheets
        assert len(wb.sheetnames) == 29

        for ws in wb.worksheets:
            src_val = str(ws.cell(ws.max_row, 1).value or "")
            assert src_val.startswith("数据来源："), f"{ws.title} missing source note"
            assert ".md" not in src_val and "md_output" not in src_val

        ws_total = wb["总概算表"]
        assert [ws_total.cell(2, c).value for c in range(8, 12)] == ["编号", "一", "（一）", "1"]
        assert ws_total.cell(4, 8).value == "数据来源"

        ws_sum_i = wb["安装工程单价汇总表"]
        eval_sum_i = evaluate_sheet_values(ws_sum_i)
        for r_idx, item in enumerate(budget["install_unit_prices"].values(), start=4):
            assert ws_sum_i.cell(r_idx, 5).value == f"=ROUND(SUM(F{r_idx}:M{r_idx}), 2)"
            assert eval_sum_i[(r_idx, 5)] == item["单价"]

        ws_lining = wb["混凝土衬砌(平洞C20三级配泵入仓)"]
        assert ws_lining["A1"].value == "施工机械台时费计算表"
        assert ws_lining["A12"].value == "建筑工程单价表"
        assert ws_lining["D15"].value == "100m³"
        assert str(ws_lining.cell(ws_lining.max_row - 1, 6).value).startswith("=ROUND(")
        eval_lining = evaluate_sheet_values(ws_lining)
        # Excel 十进制 ROUND_HALF_UP 与 Python 浮点 round() 银行家舍入在多层连乘汇总时最多相差数分
        assert (
            abs(
                eval_lining[(ws_lining.max_row - 1, 6)]
                - budget["building_unit_prices"]["混凝土衬砌(平洞C20三级配泵入仓)"]["单价"]
            )
            <= 0.05
        )

        ws_bus = wb["母线(带形铜母线 750mm²)"]
        lf = budget["labor_factor"]
        mf = budget["mech_factor"]
        assert ws_bus.cell(17, 2).value == "工长"
        assert ws_bus.cell(17, 4).value == f"=ROUND(23.8*{lf:g}, 4)"
        assert ws_bus.cell(17, 4).number_format == "0.00"
        eval_bus = evaluate_sheet_values(ws_bus)
        assert (
            abs(
                eval_bus[(ws_bus.max_row - 1, 6)]
                - budget["install_unit_prices"]["母线(带形铜母线 750mm²)"]["单价"]
            )
            <= 0.05
        )

        ws_rate = wb["发电电压设备 (15kV, 费率法)"]
        assert ws_rate.cell(14, 4).value == f"=3.7*{lf:g}"
        assert ws_rate.cell(18, 4).value == f"=1.1*{mf:g}"

        # 2. 校验汇总 docx（保留封面第一页、按结尾提交表顺序排版、公式已求值、宽表横向）
        docx_path = sdir / FINAL_DOCX_NAME
        assert docx_path.exists() and docx_path.stat().st_size > 0
        doc = Document(docx_path)
        para_texts = [p.text for p in doc.paragraphs]
        full_para_text = "\n".join(para_texts)

        # 封面第一页关键内容完整且已填入学生信息
        assert "广东水利电力职业技术学院" in full_para_text
        assert "《工程概预算》实训指导书" in full_para_text
        assert "某水利枢纽工程设计概算编制" in full_para_text
        assert f"班级：  {s.class_name}  " in full_para_text
        assert f"姓名：    {s.name}    " in full_para_text
        assert f"学号：  {s.student_id}  " in full_para_text
        assert "2026年6月" in full_para_text
        assert "第一部分  基本资料" not in full_para_text
        assert ".md" not in full_para_text and "md_output" not in full_para_text

        # 按结尾提交表顺序核验标题先后顺序
        ordered_headings = [
            "一、工程部分概算表",
            *[h for h, _, _ in SUBMISSION_SCHEDULE_SPECS],
            "二、附件",
            "（一）建筑工程单价表",
            "（二）安装工程单价表",
            "（三）其他有关文件等资料",
        ]
        positions = [para_texts.index(h) for h in ordered_headings]
        assert positions == sorted(positions)

        # 必须包含竖版（封面/窄表/附件资料）与横向（宽表/单价表）分节
        orientations = {sec.orientation for sec in doc.sections}
        assert WD_ORIENT.PORTRAIT in orientations
        assert WD_ORIENT.LANDSCAPE in orientations

        # 8 张概算/汇总表 + 21*2 张单价及机械台时费表 + 5 张其他资料表 = 55 张表
        assert len(doc.tables) == 55

        # Word 表格中不得残留未求值的 Excel 公式或 .md 字样
        for tbl in doc.tables:
            for row in tbl.rows:
                for cell in row.cells:
                    txt = cell.text.strip()
                    assert not txt.startswith("="), f"Unevaluated formula in docx table: {txt}"
                    assert ".md" not in txt and "md_output" not in txt


def test_export_from_doc_mode(tmp_path: Path):
    split_root = tmp_path / "split_doc"
    out_from_split = tmp_path / "out_from_split"
    out_from_merged = tmp_path / "out_from_merged"

    for s in STUDENTS:
        tag = f"{s.seq_no or s.student_id}{s.name}"
        export_split_student_files(s, split_root / tag)

    # 从旧的 12 个分散文件目录汇总
    files_split = export_from_doc(str(split_root), str(out_from_split))
    assert len(files_split) == 4
    for s in STUDENTS:
        tag = f"{s.seq_no or s.student_id}{s.name}"
        wb = load_workbook(out_from_split / tag / FINAL_XLSX_NAME)
        assert len(wb.sheetnames) == 29
        doc = Document(out_from_split / tag / FINAL_DOCX_NAME)
        assert len(doc.tables) == 55

    # 从仅保留 2 个汇总文件的目录再次汇总也能正常工作
    files_merged = export_from_doc(str(out_from_split), str(out_from_merged))
    assert len(files_merged) == 4
    for s in STUDENTS:
        tag = f"{s.seq_no or s.student_id}{s.name}"
        assert (out_from_merged / tag / FINAL_XLSX_NAME).exists()
        assert (out_from_merged / tag / FINAL_DOCX_NAME).exists()
