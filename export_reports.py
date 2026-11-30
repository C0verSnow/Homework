"""Export formatted .xlsx tables and .docx supporting documents for each student."""

import os
from pathlib import Path
from typing import Any, Dict, List

from docx import Document
from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side

from budget_calc import compute_student_budget
from budget_data import STUDENTS

THIN = Side(border_style="thin", color="000000")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
HEADER_FILL = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
TITLE_FONT = Font(name="宋体", size=14, bold=True)
HEADER_FONT = Font(name="宋体", size=11, bold=True)
BODY_FONT = Font(name="宋体", size=10)


def _style_sheet(ws, title: str, headers: List[str], rows: List[List[Any]]) -> None:
    ws.merge_cells(start_row=1, start_column=1, end_row=1, end_column=len(headers))
    c = ws.cell(row=1, column=1, value=title)
    c.font = TITLE_FONT
    c.alignment = Alignment(horizontal="center", vertical="center")
    ws.row_dimensions[1].height = 28

    for col_idx, h in enumerate(headers, start=1):
        cell = ws.cell(row=2, column=col_idx, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.border = BORDER
    ws.row_dimensions[2].height = 24

    for r_idx, row in enumerate(rows, start=3):
        for c_idx, val in enumerate(row, start=1):
            cell = ws.cell(row=r_idx, column=c_idx, value=val)
            cell.font = BODY_FONT
            cell.border = BORDER
            if isinstance(val, (int, float)):
                cell.alignment = Alignment(horizontal="right", vertical="center")
                cell.number_format = "#,##0.00" if isinstance(val, float) else "#,##0"
            else:
                cell.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True)

    for col_idx in range(1, len(headers) + 1):
        max_len = len(str(headers[col_idx - 1])) * 2
        for row in rows:
            max_len = max(max_len, len(str(row[col_idx - 1] or "")) + 4)
        ws.column_dimensions[ws.cell(row=2, column=col_idx).column_letter].width = min(max(max_len, 10), 42)


def _save_xlsx(path: Path, title: str, headers: List[str], rows: List[List[Any]]) -> None:
    wb = Workbook()
    ws = wb.active
    ws.title = "概算表"
    _style_sheet(ws, title, headers, rows)
    wb.save(path)


def _export_student_xlsx(data: Dict[str, Any], out_dir: Path) -> List[Path]:
    s = data["student"]
    prefix = f"{s.student_id}{s.name}"
    created: List[Path] = []

    # 1. 建筑工程概算表
    p = out_dir / f"{prefix}建筑工程概算表.xlsx"
    rows = [
        [i, r["部分"], r["名称"], r["单位"], r["数量"], r["单价(元)"], r["合计(万元)"]]
        for i, r in enumerate(data["building_rows"], 1)
    ]
    rows.append(["", "", "第一部分 建筑工程合计", "", "", "", data["part1_total"]])
    _save_xlsx(p, f"{prefix} 建筑工程概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
               ["序号", "分部工程", "工程或费用名称", "单位", "数量", "单价(元)", "合计(万元)"], rows)
    created.append(p)

    # 2. 机电设备及安装工程概算表
    p = out_dir / f"{prefix}机电设备及安装工程概算表.xlsx"
    rows = [
        [i, r["部分"], r["名称"], r["单位"], r["数量"], r["设备单价(元)"], r["安装单价(元)"], r["设备费(万元)"], r["安装费(万元)"]]
        for i, r in enumerate(data["em_rows"], 1)
    ]
    rows.append(["", "", "第二部分 机电设备及安装工程合计", "", "", "", "", data["part2_eq"], data["part2_inst"]])
    _save_xlsx(p, f"{prefix} 机电设备及安装工程概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
               ["序号", "分部工程", "设备及名称", "单位", "数量", "设备单价(元)", "安装单价(元)", "设备费(万元)", "安装费(万元)"], rows)
    created.append(p)

    # 3. 金属结构设备及安装工程概算表
    p = out_dir / f"{prefix}金属结构设备及安装工程概算表.xlsx"
    rows = [
        [i, r["部分"], r["名称"], r["单位"], r["数量"], r["设备单价(元)"], r["安装单价(元)"], r["设备费(万元)"], r["安装费(万元)"]]
        for i, r in enumerate(data["metal_rows"], 1)
    ]
    rows.append(["", "", "第三部分 金属结构设备及安装工程合计", "", "", "", "", data["part3_eq"], data["part3_inst"]])
    _save_xlsx(p, f"{prefix} 金属结构设备及安装工程概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
               ["序号", "分部工程", "设备及名称", "单位", "数量", "设备单价(元)", "安装单价(元)", "设备费(万元)", "安装费(万元)"], rows)
    created.append(p)

    # 4. 施工临时工程概算表
    p = out_dir / f"{prefix}施工临时工程概算表.xlsx"
    rows = [
        [i, r["名称"], r["单位"], r["数量"], r["单价(元)"], r["合计(万元)"]]
        for i, r in enumerate(data["temp_rows"], 1)
    ]
    rows.extend([
        [6, "二 施工交通工程", "项", 1, "", 6.00],
        [7, "三 施工供电工程", "项", 1, "", 5.00],
        [8, "四 建设单位用房(生活福利设施用房)", "m²", 175, 10000.00, data["house_temp"]],
        [9, "五 其他施工临时工程(4.5%)", "项", 1, "", data["other_temp"]],
        ["", "第四部分 施工临时工程合计", "", "", "", data["part4_total"]],
    ])
    _save_xlsx(p, f"{prefix} 施工临时工程概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
               ["序号", "工程或费用名称", "单位", "数量", "单价(元)", "合计(万元)"], rows)
    created.append(p)

    # 5. 独立费用概算表
    p = out_dir / f"{prefix}独立费用概算表.xlsx"
    rows = [[code, name, amt] for code, name, amt in data["ind_rows"]]
    rows.append(["", "第五部分 独立费用合计", data["part5_total"]])
    _save_xlsx(p, f"{prefix} 独立费用概算表（{s.wage_zone} 海拔{s.altitude_m}m）",
               ["编号", "工程或费用名称", "合计(万元)"], rows)
    created.append(p)

    # 6. 建筑工程单价汇总表
    p = out_dir / f"{prefix}建筑工程单价汇总表.xlsx"
    rows = [
        [i, r["定额编号"], r["名称"], r["单位"], r["人工费"], r["材料费"], r["机械使用费"],
         r["其他直接费"], r["间接费"], r["利润"], r["材料补差"], r["税金"], r["单价"]]
        for i, r in enumerate(data["building_unit_prices"].values(), 1)
    ]
    _save_xlsx(p, f"{prefix} 建筑工程单价汇总表（{s.wage_zone} 海拔{s.altitude_m}m）",
               ["序号", "定额编号", "项目名称", "单位", "人工费", "材料费", "机械使用费",
                "其他直接费", "间接费", "利润", "材料补差", "税金", "单价(元)"], rows)
    created.append(p)

    # 7. 安装工程单价汇总表
    p = out_dir / f"{prefix}安装工程单价汇总表.xlsx"
    rows = [
        [i, r["定额编号"], r["名称"], r["单位"], r["人工费"], r["材料费"], r["机械使用费"],
         r["其他直接费"], r["间接费"], r["利润"], r["材料补差"], r["税金"], r["单价"]]
        for i, r in enumerate(data["install_unit_prices"].values(), 1)
    ]
    _save_xlsx(p, f"{prefix} 安装工程单价汇总表（{s.wage_zone} 海拔{s.altitude_m}m）",
               ["序号", "定额编号", "项目名称", "单位", "人工费", "材料费", "机械使用费",
                "其他直接费", "间接费", "利润", "材料补差", "税金", "单价(元)"], rows)
    created.append(p)

    # 8. 建筑工程单价表 (多Sheet按项目明细列示)
    p = out_dir / f"{prefix}建筑工程单价表.xlsx"
    wb = Workbook()
    first = True
    for r in data["building_unit_prices"].values():
        ws = wb.active if first else wb.create_sheet()
        first = False
        sheet_title = r["名称"][:28].replace("/", "_")
        ws.title = sheet_title
        detail_rows = [
            ["1", "基本直接费", r["基本直接费"], "人工+材料+机械"],
            ["  (1)", "人工费", r["人工费"], f"海拔人工系数 {data['labor_factor']}"],
            ["  (2)", "材料费", r["材料费"], "按基价或预算价"],
            ["  (3)", "机械使用费", r["机械使用费"], f"海拔机械系数 {data['mech_factor']}"],
            ["2", "其他直接费", r["其他直接费"], "基本直接费×7.0%"],
            ["3", "直接费", r["直接费"], "基本直接费+其他直接费"],
            ["4", "间接费", r["间接费"], f"{r['类别']}"],
            ["5", "利润", r["利润"], "(直接费+间接费)×7%"],
            ["6", "材料补差", r["材料补差"], "主要材料预算价-基价"],
            ["7", "税金", r["税金"], "(直接费+间接费+利润+材料补差)×9%"],
            ["8", "工程单价", r["单价"], f"元/{r['单位']}"],
        ]
        _style_sheet(ws, f"{r['名称']} 单价分析表（定额：{r['定额编号']}，单位：{r['单位']}）",
                     ["序号", "费用项目", "金额(元)", "计算说明"], detail_rows)
    wb.save(p)
    created.append(p)

    # 9. 安装工程单价表
    p = out_dir / f"{prefix}安装工程单价表.xlsx"
    wb = Workbook()
    first = True
    for r in data["install_unit_prices"].values():
        ws = wb.active if first else wb.create_sheet()
        first = False
        ws.title = r["名称"][:28].replace("/", "_")
        detail_rows = [
            ["1", "基本直接费", r["基本直接费"], "人工+材料+机械"],
            ["  (1)", "人工费", r["人工费"], f"海拔人工系数 {data['labor_factor']}"],
            ["  (2)", "材料费", r["材料费"], "含装置性/其他材料费"],
            ["  (3)", "机械使用费", r["机械使用费"], f"海拔机械系数 {data['mech_factor']}"],
            ["2", "其他直接费", r["其他直接费"], "基本直接费×7.0%"],
            ["3", "直接费", r["直接费"], "基本直接费+其他直接费"],
            ["4", "间接费", r["间接费"], "人工费×70%"],
            ["5", "利润", r["利润"], "(直接费+间接费)×7%"],
            ["6", "材料补差", r["材料补差"], "主要材料预算价-基价"],
            ["7", "税金", r["税金"], "(直接费+间接费+利润+材料补差)×9%"],
            ["8", "安装单价", r["单价"], f"元/{r['单位']}"],
        ]
        _style_sheet(ws, f"{r['名称']} 安装单价分析表（定额：{r['定额编号']}，单位：{r['单位']}）",
                     ["序号", "费用项目", "金额(元)", "计算说明"], detail_rows)
    wb.save(p)
    created.append(p)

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
    prefix = f"{s.student_id}{s.name}"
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
        "编制依据：《水利工程设计概（估）算编制规定》（水总[2024]323号）、"
        "部颁[2024]《水利建筑工程概算定额》《水利设备安装工程概算定额》及《水利工程施工机械台时费定额》。"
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

    doc.add_heading("三、施工机械台时费计算表", level=2)
    _add_doc_table(
        doc,
        ["序号", "机械名称及规格", "一类费用(元)", "二类费用(元)", "台时费(元/台时)"],
        [
            [i, k, v["一类费用"], v["二类费用"], v["台时费"]]
            for i, (k, v) in enumerate(data["machine_rates"].items(), 1)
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
        f"泄水闸 {s9['砌体工程量(m³)']:.0f} m³ 浆砌块石挡土墙（M7.5 砂浆）："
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

    doc.save(path)
    return path


def export_all(base_output_dir: str = "output") -> List[Path]:
    """Generate all xlsx and docx files for all students."""
    out_root = Path(base_output_dir)
    all_files: List[Path] = []
    for student in STUDENTS:
        student_dir = out_root / f"{student.student_id}{student.name}"
        os.makedirs(student_dir, exist_ok=True)
        data = compute_student_budget(student)
        all_files.extend(_export_student_xlsx(data, student_dir))
        all_files.append(_export_student_docx(data, student_dir))
    return all_files


if __name__ == "__main__":
    files = export_all()
    print(f"Generated {len(files)} files:")
    for f in files:
        print(f" - {f}")
