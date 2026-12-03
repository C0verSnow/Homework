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
from budget_data import STUDENTS, TUNNEL_STANDALONE_QUOTA_KEYS
from export_reports import export_all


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
    # 每位同学 11 个 xlsx + 1 个 docx，共 24 个文件
    assert len(files) == 24
    expected_suffixes = [
        "总概算表.xlsx",
        "建筑工程概算表.xlsx",
        "机电设备及安装工程概算表.xlsx",
        "金属结构设备及安装工程概算表.xlsx",
        "施工临时工程概算表.xlsx",
        "独立费用概算表.xlsx",
        "建筑工程单价汇总表.xlsx",
        "安装工程单价汇总表.xlsx",
        "建筑工程单价表.xlsx",
        "石方工程、混凝土工程、模板工程、钻孔、灌浆工程单价表.xlsx",
        "安装工程单价表.xlsx",
        "其他有关文件等资料.docx",
    ]
    for s in STUDENTS:
        tag = f"{s.seq_no or s.student_id}{s.name}"
        sdir = tmp_path / tag
        budget = compute_student_budget(s)
        for suf in expected_suffixes:
            fpath = sdir / f"{tag}{suf}"
            assert fpath.exists() and fpath.stat().st_size > 0
            if suf.endswith(".xlsx"):
                wb = load_workbook(fpath)
                assert len(wb.sheetnames) >= 1
                ws_first = wb.active
                src_val = str(ws_first.cell(ws_first.max_row, 1).value or "")
                assert src_val.startswith("数据来源：")
                assert ".md" not in src_val and "md_output" not in src_val
                if suf == "总概算表.xlsx":
                    assert [ws_first.cell(2, c).value for c in range(8, 12)] == ["编号", "一", "（一）", "1"]
                    assert [ws_first.cell(3, c).value for c in range(8, 12)] == ["名称及规格", "直接费", "基本直接费", "人工费"]
                    assert ws_first.cell(4, 8).value == "数据来源"
                    for c in range(9, 12):
                        v = str(ws_first.cell(4, c).value or "")
                        assert "第66" in v and "xx书xx页" not in v and ".md" not in v
                elif suf in ("建筑工程概算表.xlsx", "施工临时工程概算表.xlsx", "独立费用概算表.xlsx"):
                    assert [ws_first.cell(2, c).value for c in range(9, 13)] == ["编号", "一", "（一）", "1"]
                    assert [ws_first.cell(3, c).value for c in range(9, 13)] == ["名称及规格", "直接费", "基本直接费", "人工费"]
                    assert ws_first.cell(4, 9).value == "数据来源"
                    for c in range(10, 13):
                        v = str(ws_first.cell(4, c).value or "")
                        assert "第66" in v and "xx书xx页" not in v and ".md" not in v
                elif suf in ("机电设备及安装工程概算表.xlsx", "金属结构设备及安装工程概算表.xlsx"):
                    assert [ws_first.cell(2, c).value for c in range(11, 15)] == ["编号", "一", "（一）", "1"]
                    assert [ws_first.cell(3, c).value for c in range(11, 15)] == ["名称及规格", "直接费", "基本直接费", "人工费"]
                    assert ws_first.cell(4, 11).value == "数据来源"
                    for c in range(12, 15):
                        v = str(ws_first.cell(4, c).value or "")
                        assert "第66" in v and "87页" in v and "xx书xx页" not in v and ".md" not in v
                elif suf == "建筑工程单价表.xlsx":
                    assert "施工机械台时费表" not in wb.sheetnames
                    assert len(wb.sheetnames) == 18
                    ws = wb["混凝土衬砌(平洞C20三级配泵入仓)"]
                    assert ws["A1"].value == "施工机械台时费计算表"
                    # 7 台/组机械 -> 顶部台时费表占 1~10 行，第 11 行空行，第 12 行为建筑工程单价表标题
                    assert ws["A12"].value == "建筑工程单价表"
                    assert ws["D15"].value == "100m³"
                    headers = [ws.cell(17, c).value for c in range(1, 7)]
                    assert headers == ["编号", "名称及规格", "单位", "数量", "单价（元）", "合计（元）"]
                    assert [ws.cell(17, c).value for c in range(8, 12)] == ["编号", "一", "（一）", "1"]
                    assert [ws.cell(18, c).value for c in range(8, 12)] == ["名称及规格", "直接费", "基本直接费", "人工费"]
                    assert ws.cell(19, 8).value == "数据来源"
                    assert "第66、86页" in str(ws.cell(19, 9).value)
                    assert "表4-1" in str(ws.cell(19, 11).value)
                    total_row = ws.max_row - 1
                    assert ws.cell(total_row, 2).value == "单价合计"
                    assert str(ws.cell(total_row, 6).value).startswith("=ROUND(")
                    assert ws.cell(total_row, 6).number_format == "#,##0.00"
                    assert str(ws.cell(ws.max_row, 1).value).startswith("数据来源：")
                elif suf == "石方工程、混凝土工程、模板工程、钻孔、灌浆工程单价表.xlsx":
                    expected_sheets = [k[:28].replace("/", "_") for k in TUNNEL_STANDALONE_QUOTA_KEYS]
                    assert wb.sheetnames == expected_sheets
                    for key in TUNNEL_STANDALONE_QUOTA_KEYS:
                        ws_t = wb[key[:28].replace("/", "_")]
                        assert ws_t["A1"].value == "施工机械台时费计算表"
                        assert str(ws_t.cell(ws_t.max_row - 1, 6).value).startswith("=ROUND(")
                        assert str(ws_t.cell(ws_t.max_row, 1).value).startswith("数据来源：")
                elif suf == "安装工程单价表.xlsx":
                    assert len(wb.sheetnames) == 3
                    ws_bus = wb["母线(带形铜母线 750mm²)"]
                    assert ws_bus["A1"].value == "施工机械台时费计算表"
                    assert ws_bus["A8"].value == "安装工程单价表"
                    assert ws_bus["D11"].value == "100m/单相"
                    lf = budget["labor_factor"]
                    mf = budget["mech_factor"]
                    # 安-02 工长数量公式应为 23.8 * 高海拔系数（1.4 已含在 23.8 中，不重复叠加）
                    assert ws_bus.cell(17, 2).value == "工长"
                    assert ws_bus.cell(17, 4).value == f"=ROUND(23.8*{lf:g}, 4)"
                    assert ws_bus.cell(17, 4).number_format == "0.00"
                    assert str(ws_bus.cell(17, 6).value) == "=ROUND(D17*E17, 2)"
                    assert str(ws_bus.cell(ws_bus.max_row - 1, 6).value).startswith("=ROUND(")
                    assert str(ws_bus.cell(ws_bus.max_row, 1).value).startswith("数据来源：")
                    ws_rate = wb["发电电压设备 (15kV, 费率法)"]
                    assert ws_rate.cell(14, 2).value == "人工费"
                    assert ws_rate.cell(14, 4).value == f"=3.7*{lf:g}"
                    assert ws_rate.cell(18, 2).value == "机械使用费"
                    assert ws_rate.cell(18, 4).value == f"=1.1*{mf:g}"
                elif suf in ("建筑工程单价汇总表.xlsx", "安装工程单价汇总表.xlsx"):
                    ws_sum = wb.active
                    assert [ws_sum.cell(2, c).value for c in range(15, 19)] == ["编号", "一", "（一）", "1"]
                    assert [ws_sum.cell(3, c).value for c in range(15, 19)] == ["名称及规格", "直接费", "基本直接费", "人工费"]
                    assert ws_sum.cell(4, 15).value == "数据来源"
                    assert "第66" in str(ws_sum.cell(4, 16).value) and "xx书xx页" not in str(ws_sum.cell(4, 16).value)
                    assert ws_sum.cell(4, 5).value == "=ROUND(SUM(F4:M4), 2)"
                    if suf == "安装工程单价汇总表.xlsx":
                        for r_idx, item in enumerate(budget["install_unit_prices"].values(), start=4):
                            assert ws_sum.cell(r_idx, 5).value == f"=ROUND(SUM(F{r_idx}:M{r_idx}), 2)"
                            assert ws_sum.cell(r_idx, 6).value == item["人工费"]
                            assert ws_sum.cell(r_idx, 13).value == item["税金"]
            elif suf.endswith(".docx"):
                doc = Document(fpath)
                doc_text = "\n".join(p.text for p in doc.paragraphs)
                assert ".md" not in doc_text and "md_output" not in doc_text
            else:
                doc = Document(fpath)
                assert len(doc.paragraphs) > 3
                assert len(doc.tables) >= 4
