"""毕业设计分工责任报告单一数据源、入口校验与工作量均衡核算模块。

数据全部来源于 `毕业设计指导书-24水工4班-2026.11.21/` 原始资料：
- `1-毕业设计指导书/1-毕业设计指导书-24水工4班-2026.11.21.doc`
- `3-地勘报告-测量报告/`（广州珠科院 2023.03 地勘报告、2023.04 测量报告）
- `4-工程量计算表/4-工程量计算表.xlsx`
- `5-排版要求/5-水利工程学院毕业设计论文格式要求及排版案例-2024.11.22.docx`
- `6-参考-三村/`（吕田镇三村段初步设计报告及 55 页施工图册）
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
import math
from typing import Any


EXPECTED_ROSTER: tuple[str, ...] = (
    "冯宇浩",
    "罗焕恒",
    "黄山",
    "黄盈斌",
    "陈益山",
    "植秀坚",
    "肖晟晟",
)

# 难度加权系数：工程计算与 CAD 制图技术门槛略高于常规文字撰写与统稿校核
DIFFICULTY_WEIGHTS: dict[str, float] = {
    "writing": 1.00,
    "calculation": 1.10,
    "drawing": 1.10,
    "coordination": 1.00,
}

PROJECT_META: dict[str, Any] = {
    "school": "广东水利电力职业技术学院",
    "college": "水利工程学院",
    "doc_title": "毕业设计分工责任报告",
    "project_name": "从化区城郊街黄场坑治理工程初步设计报告编制",
    "class_name": "24水工4班",
    "academic_year": "2026 届",
    "report_date": "2026年12月",
    "total_weeks": 6,
    "leader_display": "冯宇浩（默认，组内可按需微调）",
    # 指导教师与全员学号保持统一留空横线，便于打印手写或后期集中配置填入
    "advisor_display": "________________",
    "header_text": "广东水利电力职业技术学院水利工程学院 2026 届毕业设计分工责任报告",
    "min_individual_words": 10000,
}

ENGINEERING_INDICATORS: list[dict[str, str]] = [
    {
        "category": "工程位置与保护对象",
        "item": "建设地点与规模等级",
        "value": "广州市从化区城郊街道；保护人口 1.1 万人、耕地 0.25 万亩，工程等别 Ⅴ 等，主要/次要/临时建筑物均为 5 级",
        "source": "指导书第一部分、附件3",
    },
    {
        "category": "防洪标准与抗震",
        "item": "防洪与抗震设防标准",
        "value": "桩号 0+700 右岸村庄段按 5 年一遇（P=20%）设防，其余农田区不设防；地震峰值加速度 0.05g（Ⅵ度），5 级不抗震设防",
        "source": "指导书附件3、地勘2.5节",
    },
    {
        "category": "水文与水面线",
        "item": "设计洪水与治理降幅",
        "value": "推理公式法 Q20%=26.0 m³/s、Q10%=31.5 m³/s；糙率由 0.033 降至 0.027；归槽水位均降 0.60 m（最大 1.38 m），漫滩均降 0.32 m",
        "source": "指导书附件4（表3~表7）",
    },
    {
        "category": "河道清淤疏浚",
        "item": "全河段清淤规模",
        "value": "治理及清疏总长 2.313 km（HCK0+000～HCK2+313，24 个桩号），平均清淤深度 0.2～0.5 m，现状河底 40.39～47.02 m",
        "source": "指导书一、附件1（表1）",
    },
    {
        "category": "岸坡护岸工程",
        "item": "护岸长度与推荐结构",
        "value": "总长 4.507 km（左岸 2279 m、右岸 2228 m）；主推双层格宾垫（底层 1.5m×0.8m、上层 1m×1m）+ 1:1/1:1.5 草皮护坡，兼顾局部仿木桩与埋石砼挡墙",
        "source": "指导书三、附件2（表2）",
    },
    {
        "category": "穿河建筑物",
        "item": "排水涵与机耕桥重建",
        "value": "重建排水涵 4 座；拆除重建机耕桥 1 座（桥 3，K0+679.704，净宽 2.21m×净空 1.48m 扩至净宽 4.0m×净空 2.0m）",
        "source": "指导书一、表5注3",
    },
    {
        "category": "测量与工程地质",
        "item": "测绘基准与堤基评价",
        "value": "2000 国家大地坐标系 + 1985 国家高程基准；6 孔进尺 142.5 m；②-1 细砂为主持力层（fak=120～130 kPa，管涌型，C 类堤基），HCK1+070～1+220 为残积土 B 类堤基",
        "source": "测量报告、地勘报告表3-13",
    },
    {
        "category": "投资概算控制",
        "item": "工程总投资与依据",
        "value": "总投资 838.19 万元（建筑 554.89 万、临时 63.27 万、独立费 75.87 万、预备费 34.70 万、专项 109.47 万）；执行粤水建管【2017】37 号省编规",
        "source": "指导书附件5及总概算表",
    },
]

DELIVERABLE_MAPPING: list[dict[str, str]] = [
    {
        "id": "成果 1",
        "name": "《从化区城郊街黄场坑治理工程初步设计报告》",
        "requirement": "遵循 SL/T 619-2021 目录及指导书工作内容；格式严格按学院排版规范，每人提交 1 份 ≥10000 字完整报告",
        "lead": "冯宇浩（统稿总负责）",
        "contributors": "全员 7 人按章主责并独立深化个人版",
    },
    {
        "id": "成果 2",
        "name": "《从化区城郊街黄场坑治理工程初步设计图册》",
        "requirement": "必含工程地理位置图、工程总体平面布置图、横断面设计图（200～400m 间隔 9～12 断面），附纵断面/大样/施工平面图",
        "lead": "黄盈斌 / 黄山 / 罗焕恒",
        "contributors": "冯宇浩（地理位置图）、植秀坚（施工平面图）、陈益山（稳定简图）",
    },
    {
        "id": "成果 3",
        "name": "《黄场坑治理工程量计算表》（Excel 附件）",
        "requirement": "参照 4-工程量计算表.xlsx 模板，从黄场坑 CAD 横断面图逐断面量测清淤/开挖/回填/草皮，汇总护岸、桥涵与临时工程量",
        "lead": "黄盈斌",
        "contributors": "黄山（结构尺寸校核）、植秀坚（临时工程量对接）",
    },
    {
        "id": "成果 4",
        "name": "《工程设计概算书》（指导书标“非必须”，列为加分附件）",
        "requirement": "对接黄场坑实测工程量与指导书给定单价/省编规费率，核编建安、临时、独立与专项投资概算表",
        "lead": "肖晟晟",
        "contributors": "黄盈斌（工程量接口）、冯宇浩（总投资口径校核）",
    },
]


@dataclass(frozen=True)
class MemberAssignment:
    seq: int
    name: str
    student_id: str
    role: str
    chapters: str
    calculations: str
    drawings_tables: str
    reviewer_of: str
    reviewed_by: str
    hours_writing: int
    hours_calculation: int
    hours_drawing: int
    hours_coordination: int
    acceptance_criteria: str


MEMBERS: tuple[MemberAssignment, ...] = (
    MemberAssignment(
        seq=1,
        name="冯宇浩",
        student_id="________",
        role="项目组长 / 总体统筹、任务规模与统稿排版",
        chapters="第1章 综合说明、第4章 工程任务和规模、第12章 结论与建议；全组报告统稿与格式终审",
        calculations="工程特性表全口径复核；防洪标准与过流改善降幅汇总校验；全组核心参数口径一致性核验",
        drawings_tables="《工程地理位置图》（奥维地图）、工程特性表、6周进度甘特图、答辩总汇报 PPT 框架",
        reviewer_of="全组报告格式与核心口径（重点终审肖晟晟投资口径与植秀坚施工综合说明）",
        reviewed_by="植秀坚",
        hours_writing=23,
        hours_calculation=6,
        hours_drawing=10,
        hours_coordination=21,
        acceptance_criteria="工程特性表与各章数据零矛盾；地理位置图比例尺/指北针/流域水系清晰；全组报告通过学院排版 10 项核查清单。",
    ),
    MemberAssignment(
        seq=2,
        name="罗焕恒",
        student_id="________",
        role="水文地质专业负责人与总平面制图",
        chapters="第2章 水文（洪水/糙率/起推水位/桥涵壅水/水面线）、第3章 工程地质（地层/堤基分类/料场）",
        calculations="核验指导书水文表3~表7及 0+700 村庄段防洪高程复核；提炼地勘表3-13岩土力学参数与 B/C 类堤基分区表",
        drawings_tables="《工程总体平面布置图》（基于 1:500 现状 DWG 标注桩号、护岸分区、4座排水涵及桥3）、归槽/漫滩水面线对比图",
        reviewer_of="陈益山（稳定计算岩土参数取值）、黄山（总布置桩号连续性）",
        reviewed_by="黄山",
        hours_writing=21,
        hours_calculation=10,
        hours_drawing=21,
        hours_coordination=7,
        acceptance_criteria="水文表与水面线结论无误；总平面图完整反映 HCK0+000～HCK2+313 岸线与构筑物；第 1 周末按期输出地质参数表。",
    ),
    MemberAssignment(
        seq=3,
        name="黄山",
        student_id="________",
        role="工程布置与护岸结构设计负责人",
        chapters="第5章 工程布置及建筑物（5.1～5.6节：总布置、清淤、护岸方案比选、双层格宾/仿木桩/埋石砼、桥涵设计）",
        calculations="24 个桩号清淤纵坡与河底高程校核；4.507 km 护岸左右岸分段统计；冲刷深度与护脚埋深计算（省指南附录 C）",
        drawings_tables="《河道清淤纵断面设计图》、《典型护岸结构大样图》（双层格宾 1.5×0.8+1×1+草皮、仿木桩、埋石砼）、桥涵构造示意图",
        reviewer_of="黄盈斌（横断面结构尺寸）、罗焕恒（总平面标注一致性）",
        reviewed_by="陈益山",
        hours_writing=20,
        hours_calculation=13,
        hours_drawing=21,
        hours_coordination=7,
        acceptance_criteria="护岸方案紧扣指导书双层格宾尺寸及 1:1/1:1.5 坡比；冲刷深度与护脚埋深公式完整；大样图标注尺寸与文字一致。",
    ),
    MemberAssignment(
        seq=4,
        name="黄盈斌",
        student_id="________",
        role="横断面 CAD 制图与工程量计算负责人",
        chapters="第5章 5.7节 主要工程量汇总；附件《黄场坑治理工程量计算表》编制说明",
        calculations="参照 4-工程量计算表.xlsx，基于 CAD 横断面逐断面量测清淤/开挖/回填/草皮，按平均断面法汇总主体、4涵、1桥及临时工程量",
        drawings_tables="《黄场坑治理工程横断面设计图》（基于测量 DWG，按 200～300m 间隔绘 9～12 个典型控制断面）、《黄场坑治理工程量计算表.xlsx》",
        reviewer_of="肖晟晟（概算工程量引用准确性）",
        reviewed_by="黄山",
        hours_writing=11,
        hours_calculation=18,
        hours_drawing=25,
        hours_coordination=7,
        acceptance_criteria="横断面图覆盖起终点及卡口/村庄控制断面（9～12 处），叠加清淤线与双层格宾护坡；Excel 工程量公式链清晰可复核。",
    ),
    MemberAssignment(
        seq=5,
        name="陈益山",
        student_id="________",
        role="岸坡稳定分析与结构安全计算负责人",
        chapters="第5章 岸坡稳定与结构安全计算专题节（规范依据、计算工况、公式推导、稳定结论与加固建议）",
        calculations="按 GB 50286 与省指南附录 D 用公式完成：①双层格宾坡式护岸抗滑稳定；②埋石砼挡墙抗滑/抗倾/承载力；③细砂管涌与黏土流土渗流验算",
        drawings_tables="坡式/墙式护岸受力与滑弧计算简图（2～3 张 CAD 图）、多工况稳定安全系数 Excel 计算书",
        reviewer_of="黄山（冲刷深度与护岸断面安全性）",
        reviewed_by="罗焕恒",
        hours_writing=17,
        hours_calculation=26,
        hours_drawing=10,
        hours_coordination=6,
        acceptance_criteria="严禁只给结论，须列出完整规范公式、参数来源（地勘表3-13）与分步计算表；各工况安全系数满足 5 级堤防允许值。",
    ),
    MemberAssignment(
        seq=6,
        name="植秀坚",
        student_id="________",
        role="施工组织设计与工程管理负责人",
        chapters="第6章 施工组织设计（导流、主体施工、交通/工厂、总布置、总进度）、第10章 工程管理设计（机构、范围、防汛抢险）",
        calculations="枯水期施工导流与土袋围堰尺寸估算；土石方开挖/回填/5km 弃土平衡计算；施工工期与高峰强度排程",
        drawings_tables="《施工总平面布置图》（CAD，营造区/临时便道/料场弃渣方向/导流分段）、《施工总进度横道图》、土石方平衡表",
        reviewer_of="冯宇浩（综合说明施工章节）、黄盈斌（临时工程量合理性）",
        reviewed_by="肖晟晟",
        hours_writing=23,
        hours_calculation=8,
        hours_drawing=19,
        hours_coordination=9,
        acceptance_criteria="施工导流与枯水期匹配，土石方平衡与 5km 弃土运距闭合；施工总平面图分区明确；管理保护范围与防汛物料方案齐全。",
    ),
    MemberAssignment(
        seq=7,
        name="肖晟晟",
        student_id="________",
        role="投资概算、环保水保与附属专题负责人",
        chapters="第7章 环境保护、第8章 水土保持、第9章 征地占地/劳动安全/节能简述、第11章 投资概算",
        calculations="对接黄盈斌工程量与指导书给定单价/粤水建管[2017]37号费率，核算建安 618.15 万、独立费 75.87 万、预备费 34.70 万、专项 109.47 万（总 838.19 万）",
        drawings_tables="《工程总概算表》与《分部工程概算表》（Excel）、《工程设计概算书》（选做附件）、环保/水保措施与防治分区表",
        reviewer_of="植秀坚（临时占地与弃渣环保措施）",
        reviewed_by="冯宇浩",
        hours_writing=22,
        hours_calculation=19,
        hours_drawing=10,
        hours_coordination=8,
        acceptance_criteria="单价、费率（其他直接费 3.4%、利润 7%、税金 9%）与指导书一致；专项占地 104.17 万与水保 5.30 万口径与第 8、9 章闭合。",
    ),
)

SCHEDULE_TASKS: list[dict[str, Any]] = [
    {
        "phase": "阶段一：启动摸底",
        "task": "组建项目组、通读指导书/规范/地勘测量资料与方案定型",
        "owner": "冯宇浩牵头，全员",
        "start_week": 1,
        "end_week": 1,
        "color": "#1B365D",
    },
    {
        "phase": "阶段二：基础图算",
        "task": "水文水面线核验、地勘参数表与 1:500 总平面布置图绘制",
        "owner": "罗焕恒",
        "start_week": 1,
        "end_week": 3,
        "color": "#2B5B84",
    },
    {
        "phase": "阶段二：主体设计",
        "task": "清淤纵断面、护岸方案比选、冲刷计算与典型结构大样图",
        "owner": "黄山",
        "start_week": 2,
        "end_week": 3,
        "color": "#3A8FB7",
    },
    {
        "phase": "阶段二：断面制图",
        "task": "9～12 个控制横断面 CAD 设计图绘制与断面冻结",
        "owner": "黄盈斌",
        "start_week": 2,
        "end_week": 3,
        "color": "#E08E45",
    },
    {
        "phase": "阶段二：稳定验算",
        "task": "坡式/墙式护岸抗滑抗倾及堤基渗透稳定公式计算书",
        "owner": "陈益山",
        "start_week": 2,
        "end_week": 4,
        "color": "#C96A3B",
    },
    {
        "phase": "阶段三：算量施工",
        "task": "基于冻结断面完成工程量 Excel、施工组织与施工总平面图",
        "owner": "黄盈斌 / 植秀坚",
        "start_week": 4,
        "end_week": 5,
        "color": "#5B9A68",
    },
    {
        "phase": "阶段三：造价环保",
        "task": "工程投资概算核编、环保水保及占地/安卫/节能章节撰写",
        "owner": "肖晟晟",
        "start_week": 4,
        "end_week": 5,
        "color": "#3E7B6D",
    },
    {
        "phase": "阶段四：统稿答辩",
        "task": "交叉互审、校外专家辅导整改、学院格式统稿与答辩准备",
        "owner": "冯宇浩统筹，全员",
        "start_week": 5,
        "end_week": 6,
        "color": "#7A5195",
    },
]

MILESTONES: list[dict[str, Any]] = [
    {
        "code": "M1",
        "week": 1,
        "name": "第 1 周末：方案与口径冻结",
        "criteria": "确认 7 人分工责任书；冻结护岸型式、9～12 个典型横断面桩号及地勘表 3-13 计算参数。",
    },
    {
        "code": "M2",
        "week": 3,
        "name": "第 3 周末：主体图册与稳定冻结",
        "criteria": "总平面图、纵断面、典型大样、横断面 CAD 初稿冻结；岸坡稳定关键断面试算通过。",
    },
    {
        "code": "M3",
        "week": 5,
        "name": "第 5 周末：工程量/概算闭环与交叉互审",
        "criteria": "《工程量计算表》《总概算表》与全部 12 章初稿完成；7 组交叉互审意见全部整改清零。",
    },
    {
        "code": "M4",
        "week": 6,
        "name": "第 6 周末：专家辅导定稿与个人版提交",
        "criteria": "吸收校外专家辅导意见，完成全组统稿与每人 ≥10000 字规范排版终稿，完成答辩预演。",
    },
]

HANDOFF_INTERFACES: list[dict[str, str]] = [
    {
        "from_member": "罗焕恒",
        "to_member": "陈益山",
        "artifact": "地勘表 3-13 岩土参数表、B/C 类堤基分段及归槽/漫滩设计水位",
        "deadline": "第 1 周末",
        "check_point": "参数单位、c/φ/K 值与地勘原文逐项核对",
    },
    {
        "from_member": "黄山",
        "to_member": "黄盈斌",
        "artifact": "双层格宾垫尺寸（1.5×0.8+1×1）、1:1/1:1.5 边坡及 24 桩号设计河底高程",
        "deadline": "第 2 周中",
        "check_point": "典型大样几何尺寸与横断面叠加线一致",
    },
    {
        "from_member": "陈益山",
        "to_member": "黄山",
        "artifact": "坡式/墙式护岸稳定安全系数与基础换填/反滤复核结论",
        "deadline": "第 3 周末",
        "check_point": "若某工况安全系数不足，立即回传调整坡比或埋深",
    },
    {
        "from_member": "黄盈斌",
        "to_member": "植秀坚 / 肖晟晟",
        "artifact": "冻结版《黄场坑治理工程量计算表.xlsx》（清淤、土方、护岸、桥涵、临时）",
        "deadline": "第 4 周中",
        "check_point": "供植秀坚做土石方平衡，供肖晟晟套算概算投资",
    },
    {
        "from_member": "植秀坚",
        "to_member": "肖晟晟",
        "artifact": "临时工程量（围堰/便道/营造区）、施工临时占地与弃渣场方案",
        "deadline": "第 4 周末",
        "check_point": "确保第四部分临时工程（63.27 万）与水保/占地章节闭合",
    },
    {
        "from_member": "全员 6 人",
        "to_member": "冯宇浩",
        "artifact": "各主责章节定稿文字、矢量图表、工程特性表分项数据与参考文献",
        "deadline": "第 5 周末",
        "check_point": "统一汇总至综合说明并执行学院排版格式终检",
    },
]

DISCREPANCY_NOTES: list[dict[str, str]] = [
    {
        "topic": "排水涵数量差异",
        "detail": "《1-毕业设计指导书》第一部分及 5.1 节明确为“重建排水涵 4 座”；《01地勘报告-A3.doc》4.2 节写“新建排水涵 3 座”。",
        "convention": "统一按指导书执行“重建排水涵 4 座”，地勘差异在地质章节加注说明。",
        "owner": "黄山 / 罗焕恒",
    },
    {
        "topic": "护岸方案与分段长度差异",
        "detail": "指导书正文主推双层格宾垫+草皮护坡；指导书表 2 含格宾/仿木桩/埋石砼（右岸 518m）；地勘表 1-1 右岸埋石砼为 441m（总长均为 4507m）。",
        "convention": "以指导书正文双层格宾+草皮为主方案，结合表 2 开展局部仿木桩与埋石砼（518m）比选并核定最终分段表。",
        "owner": "黄山 / 黄盈斌",
    },
    {
        "topic": "造价编规版本差异",
        "detail": "指导书第一部分“编制依据”列有水总[2014]429号与部颁[2002]定额；附件 5 投资概算实际执行广东省粤水建管【2017】37 号《省编规》及 2017 省定额。",
        "convention": "投资概算计算统一执行指导书附件 5 的广东省 2017 编规、费率与给定基础单价（总投资参考 838.19 万元）。",
        "owner": "肖晟晟",
    },
    {
        "topic": "工程量参考表项目名差异",
        "detail": "目录 4-工程量计算表/4-工程量计算表.xlsx 中样例数据来自“龙潭河”项目（长 5785m/11140m、5 座涵），属于表格格式样板而非黄场坑成品数据。",
        "convention": "严禁直接套用龙潭河数值，须由横断面负责人按黄场坑 CAD 断面图逐桩号重新量测填写。",
        "owner": "黄盈斌",
    },
]

FORMATTING_CHECKLIST: list[dict[str, str]] = [
    {
        "item": "纸张与页边距",
        "standard": "A4 单面打印；上下 2.54 cm、左右 3.17 cm、页眉 1.5 cm、页脚 1.75 cm；行距 1.25 倍多倍行距。",
    },
    {
        "item": "文本 8 段式结构",
        "standard": "01 扉页 → 02 成绩与评语 → 03 中文摘要（≤500字、3～8关键词）→ 04 中文目录 → 05 正文（≥10000字）→ 06 参考文献 → 07 致谢（限1页）→ 08 附录。",
    },
    {
        "item": "页眉与页码",
        "standard": "从正文开始设置页眉“广东水利电力职业技术学院水利工程学院XXXX届毕业设计（论文）”（宋体五号居中）与阿拉伯数字页码（宋体小五居中）。",
    },
    {
        "item": "标题与正文字体",
        "standard": "扉页题目宋体二号加粗居中；摘要三号黑体居中；目录小三黑体居中（章四号黑体、节四号宋体）；正文章题小三黑体居中、节题小四宋体居中，正文小四宋体首行空两字。",
    },
    {
        "item": "图、表、公式编号",
        "standard": "图序图名置于图下方居中（五号宋体）；表序表名置于表上方、表内文字均五号宋体；公式编号右齐加括号（五号宋体）；按章编号如 图2-5、表3-2、公式（5-1）。",
    },
    {
        "item": "参考文献与致谢",
        "standard": "均另起一页；参考文献置正文后、教科书不列入，中文五号宋体按顺序编码制著录；致谢四号黑体居中、内容限 1 页。",
    },
]

DUAL_TRACK_RULES: list[str] = [
    "小组共享核心技术成果：各主责成员完成并经交叉互审定稿的 CAD 图册、工程量 Excel、岸坡稳定计算书与概算表，作为项目组共享技术底稿统一归档，保证全组工程规模（2.313 km 清淤、4.507 km 护岸、4 座排水涵、1 座机耕桥、838.19 万元投资）口径完全一致。",
    "个人独立提交完整报告：严格遵守指导书“分组开展毕业设计，每人提交一份毕业设计成果报告；除分工内容外，其余报告内容每个人需自行完成”规定，每位成员最终须提交 1 份正文不少于 10000 字的完整个人版初步设计报告。",
    "差异化深化与防雷同机制：个人版报告中，本人主责章节须完整展开计算过程、方案比选与图文分析；非主责章节应基于共享成果用本人语言独立归纳综述，严禁整段照搬队友文字，确保查重与答辩提问均能独立应答。",
]

RISK_MEASURES: list[dict[str, str]] = [
    {
        "risk": "横断面 CAD 制图滞后卡死算量与概算",
        "impact": "高",
        "mitigation": "第 2 周中即冻结典型断面尺寸，第 3 周末强制冻结 9～12 个横断面初稿；若局部断面待微调，先给 80% 成熟断面供黄盈斌并行量测。",
    },
    {
        "risk": "岸坡稳定验算不满足安全系数引发返工",
        "impact": "中",
        "mitigation": "陈益山第 2 周优先试算最不利断面（高差大、②-1细砂厚段），若不满足立即联动黄山调整坡比（1:1 改 1:1.5）或加深护脚换填。",
    },
    {
        "risk": "全组 7 人文稿格式混乱、字数不达标或口径打架",
        "impact": "中",
        "mitigation": "第 1 周统一发放工程特性基准表与排版检查清单；第 5 周末执行 7 组交叉互审，第 6 周由冯宇浩集中统稿终检。",
    },
]


@dataclass(frozen=True)
class FileDeliverable:
    owner: str
    category: str
    file_ext: str
    filename: str
    plain_desc: str
    downstream: str
    due_week: int
    due_label: str


MEMBER_PLAIN_INTROS: dict[str, str] = {
    "冯宇浩": "当项目组长兼“大总管”：画地理位置图、写开头和结尾的大章节，最后把大家的东西攒一起按学院格式统稿排版，顺便做答辩 PPT 框架。",
    "罗焕恒": "管水文和地勘“打底数据”加画总平面图：把指导书里的水文表、地勘参数表整理成大家直接能用的表格，再在 1:500 现状图上画出整条河怎么治。",
    "黄山": "管“怎么治河”的核心设计方案：定清淤坡度、选护岸做法（重点是双层格宾+草皮）、算冲刷深度，把纵断面和结构大样图画出来给下游照着画横断面。",
    "黄盈斌": "管最硬核的横断面 CAD 图和算工程量：在实测断面图上隔 200～300 米画 9～12 个设计横断面，量出面积填进 Excel 算出全河要挖多少土、用多少格宾和草皮。",
    "陈益山": "管岸坡安不安全的“硬核公式验算”：拿地勘土层参数套规范公式，算清楚护坡滑不滑、挡墙倒不倒、地基渗不渗水，出完整 Excel 计算书和受力简图。",
    "植秀坚": "管“工地怎么干活”和建成后怎么管：写施工方案、算围堰和弃土平衡、画施工总平面图和进度横道图，顺便写工程管理和防汛抢险章节。",
    "肖晟晟": "管“花多少钱”和环保水保：拿黄盈斌的工程量套指导书单价算出 838.19 万总概算表，再把环保、水保、征地、安全节能这些专题章节写齐。",
}

FILE_DELIVERABLES: tuple[FileDeliverable, ...] = (
    # 1. 冯宇浩
    FileDeliverable(
        owner="冯宇浩",
        category="汇报演示/地图图件",
        file_ext=".png / .jpg",
        filename="01_黄场坑治理工程地理位置图.png",
        plain_desc="用奥维地图截高清图并标出从化城郊街、黄场坑起终点（HCK0+000～HCK2+313）、白岗水汇入口、比例尺和指北针，既塞进报告也放进图册。",
        downstream="全组共享（放进设计报告与图册第 1 张）",
        due_week=2,
        due_label="第 2 周末",
    ),
    FileDeliverable(
        owner="冯宇浩",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑工程特性汇总表及6周进度甘特图.xlsx",
        plain_desc="把全组统一口径（河长 2.313km、护岸 4.507km、4 座排水涵、1 座机耕桥、总投资 838.19 万等）和 6 周排期做成一个基准表，防止各章数据打架。",
        downstream="全组 7 人对照核数",
        due_week=1,
        due_label="第 1 周末",
    ),
    FileDeliverable(
        owner="冯宇浩",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第1章综合说明_第4章工程任务规模_第12章结论建议.docx",
        plain_desc="写清楚为什么治黄场坑、保护多少人/多少农田、为什么是 Ⅴ 等 5 级工程和 0+700 村庄段 5 年一遇防洪标准，最后汇总全报告结论。",
        downstream="自己统稿用 + 全组共享参考",
        due_week=5,
        due_label="第 5 周末",
    ),
    FileDeliverable(
        owner="冯宇浩",
        category="Word文档 (.docx)",
        file_ext=".docx + .pdf",
        filename="从化区城郊街黄场坑治理工程初步设计报告_小组统稿排版终版.docx",
        plain_desc="把 7 个人主责章节合拢成完整底稿，按学院排版规范统一页边距、字体、目录、页眉页码和图表编号，并导出 PDF 方便打印检查。",
        downstream="全组参照完成个人版 + 交校外专家辅导",
        due_week=6,
        due_label="第 6 周中",
    ),
    FileDeliverable(
        owner="冯宇浩",
        category="汇报演示/地图图件",
        file_ext=".pptx",
        filename="黄场坑治理工程毕业设计答辩汇报.pptx",
        plain_desc="把工程概况、设计方案、稳定计算、工程量、施工布置和概算做成答辩 PPT 总框架，每人往里补自己负责的那几页。",
        downstream="全组 7 人答辩预演与正式答辩",
        due_week=6,
        due_label="第 6 周末",
    ),
    # 2. 罗焕恒
    FileDeliverable(
        owner="罗焕恒",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑水文水面线核验与地勘岩土参数表.xlsx",
        plain_desc="把指导书表 3～表 7 水文/水位数据和地勘表 3-13（素填土、细砂、粉质黏土、残积土的 c/φ/承载力/渗透系数）整理成干净表格，直接供下游算稳定。",
        downstream="陈益山（稳定计算）、黄山（工程布置）",
        due_week=1,
        due_label="第 1 周末",
    ),
    FileDeliverable(
        owner="罗焕恒",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="02_黄场坑治理工程总体平面布置图.dwg",
        plain_desc="在实测 1:500 现状地形图 DWG 上画清治理起终点、左右岸 4.507km 护岸分段颜色/图例、4 座排水涵和重建机耕桥（桥 3）位置，同时导出一份 A3 PDF。",
        downstream="黄山校核桩号 + 收入初设图册",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="罗焕恒",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx + .png",
        filename="黄场坑归槽与漫滩水面线对比图.xlsx",
        plain_desc="用 Excel 或 CAD 画出治理前后归槽、漫滩水面线及河底高程对比折线图，高清导出 PNG 插进第 2 章正文。",
        downstream="插入第 2 章水文与第 4 章防洪效果分析",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="罗焕恒",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第2章水文_第3章工程地质.docx",
        plain_desc="把水文洪峰流量（P=20% 26.0m³/s）、糙率、桥梁壅水、水面线降幅，以及地勘 6 个钻孔、B/C 类堤基评价、清淤土分级和料场距离写成完整两章。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周初",
    ),
    # 3. 黄山
    FileDeliverable(
        owner="黄山",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑清淤高程护岸分段及冲刷深度计算表.xlsx",
        plain_desc="核对 24 个桩号的现状/设计河底高程与清淤深度、统计左右岸 4.507km 护岸分段表，并按广东设计指南附录 C 算出河床冲刷深度和护脚埋深。",
        downstream="黄盈斌（画横断面）、陈益山（复核安全）",
        due_week=2,
        due_label="第 2 周中",
    ),
    FileDeliverable(
        owner="黄山",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="03_黄场坑河道清淤纵断面设计图.dwg",
        plain_desc="沿 HCK0+000～HCK2+313 画出实测河底线、设计清淤河底线、设计洪水位线及沿线桥涵位置，导出 A3 PDF 放进图册。",
        downstream="黄盈斌对照标高 + 收入初设图册",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="黄山",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="04_黄场坑典型护岸结构及桥涵构造大样图.dwg",
        plain_desc="画清楚双层格宾垫（底层 1.5×0.8m、上层 1×1m）+ 1:1/1:1.5 草皮护坡、仿木桩、埋石砼挡墙标准断面大样，以及重建机耕桥（净宽 4m×净空 2m）和排水涵构造示意，导出 PDF。",
        downstream="黄盈斌套画横断面 + 陈益山建稳定简图 + 收入图册",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="黄山",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第5章工程布置及建筑物_5.1至5.6节.docx",
        plain_desc="写清楚工程总体布置、全河段清淤方案、几种护岸方案优缺点比选、双层格宾细部参数，以及 4 座排水涵和 1 座机耕桥的重建设计说明。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周初",
    ),
    # 4. 黄盈斌
    FileDeliverable(
        owner="黄盈斌",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="05_黄场坑治理工程横断面设计图（9至12个控制断面）.dwg",
        plain_desc="打开测量报告里的断面图 DWG，沿 2.313km 每隔 200～300 米挑 9～12 个控制断面，把清淤线、双层格宾护脚和 1:1/1:1.5 护坡画上去，标注高程坡比并导出 A3 PDF 图册。",
        downstream="自己量测算量 + 黄山校核尺寸 + 收入初设图册",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="黄盈斌",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑治理工程量计算表.xlsx",
        plain_desc="照着 4-工程量计算表.xlsx 的格式新建黄场坑真实版（千万别直接用模板里龙潭河的数据！），把 CAD 横断面量出的面积填进去，用平均断面法自动算出清淤、土方、格宾、草皮、4 涵、1 桥和临时工程量。",
        downstream="植秀坚（土石方平衡）、肖晟晟（套概算）、作报告附件",
        due_week=4,
        due_label="第 4 周中",
    ),
    FileDeliverable(
        owner="黄盈斌",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第5章5.7节主要工程量汇总及计算说明.docx",
        plain_desc="写清楚断面选取原则、平均断面法怎么算量，并把主体建筑、穿河建筑物和临时工程的主要工程量汇总表放进 Word。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周初",
    ),
    # 5. 陈益山
    FileDeliverable(
        owner="陈益山",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑岸坡稳定与结构安全计算书.xlsx",
        plain_desc="套 GB 50286 和广东指南附录 D 公式，建三个计算表：①双层格宾+草皮坡式护岸抗滑稳定；②右岸埋石砼挡墙抗滑/抗倾/承载力；③细砂管涌和黏土流土渗流比降验算，保留完整公式过程。",
        downstream="黄山复核断面安全 + 写进第 5 章专题",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="陈益山",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .png",
        filename="06_岸坡与挡墙稳定受力及滑弧计算简图.dwg",
        plain_desc="用 CAD 画 2～3 张清晰的受力分析与圆弧滑动面简图（标注水位、土层分界、水压力、土压力和滑弧圆心），导出高清 PNG 插进正文。",
        downstream="插入第 5 章稳定专题 + 收入报告附图",
        due_week=4,
        due_label="第 4 周初",
    ),
    FileDeliverable(
        owner="陈益山",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第5章岸坡稳定分析与结构安全计算专题.docx",
        plain_desc="把规范公式、各工况条件、地勘表 3-13 取值依据、每步计算结果表和安全系数判定结论写成完整图文专题（指导书明确要求必须用公式，不能只给结论）。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周初",
    ),
    # 6. 植秀坚
    FileDeliverable(
        owner="植秀坚",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑施工土石方平衡与总进度横道图.xlsx",
        plain_desc="结合黄盈斌的开挖/清淤/回填量，算清楚挖出来的土多少能回填、多少按 5km 外运弃土，同时画出分月/分旬施工总进度横道图（导出图片插 Word）。",
        downstream="肖晟晟（核对临时工程与水保弃渣）+ 插第 6 章",
        due_week=4,
        due_label="第 4 周末",
    ),
    FileDeliverable(
        owner="植秀坚",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="07_黄场坑施工总平面布置图.dwg",
        plain_desc="在现状地形图上标出施工营造区、临时施工便道、枯水期土袋围堰分段、西南侧土料场与 5km 弃土外运方向，导出 A3 PDF 放进图册。",
        downstream="收入初设图册 + 肖晟晟核对临时占地",
        due_week=5,
        due_label="第 5 周初",
    ),
    FileDeliverable(
        owner="植秀坚",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第6章施工组织设计_第10章工程管理设计.docx",
        plain_desc="写清楚枯水期导流围堰、清淤/开挖/双层格宾绑扎/草皮铺设/桥涵施工方法、施工交通与总布置，以及建成后的管理机构、保护范围和防汛抢险物料方案。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周末",
    ),
    # 7. 肖晟晟
    FileDeliverable(
        owner="肖晟晟",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑工程总概算及分部概算表.xlsx",
        plain_desc="对接黄盈斌的工程量和指导书附件 5 的广东省 2017 编规费率与单价，带公式算出建筑 554.89 万、临时 63.27 万、独立费 75.87 万、预备费 34.70 万、专项 109.47 万（总投资 838.19 万）。",
        downstream="冯宇浩核对总口径 + 放入第 11 章及附件",
        due_week=5,
        due_label="第 5 周初",
    ),
    FileDeliverable(
        owner="肖晟晟",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第7章环保_第8章水保_第9章占地安卫节能_第11章投资概算.docx",
        plain_desc="写清楚施工期废水/扬尘/噪声/弃渣环保措施、5.30 万水土保持防治方案、104.17 万占地及劳动安全节能要点，以及完整投资概算编制说明与表格。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周末",
    ),
    FileDeliverable(
        owner="肖晟晟",
        category="Word文档 (.docx)",
        file_ext=".docx + .pdf",
        filename="从化区城郊街黄场坑治理工程设计概算书（选做附件）.docx",
        plain_desc="把概算编制依据、人工/材料/风水电基础单价、费率表和总概算/分部概算表整理成独立附件（指导书标非必须，但做完属于大加分项）。",
        downstream="作为整组加分附件一并提交",
        due_week=5,
        due_label="第 5 周末",
    ),
)

PERSONAL_SUBMISSION_PACK: tuple[dict[str, str], ...] = (
    {
        "filename": "学号_姓名_从化区城郊街黄场坑治理工程初步设计报告.docx（+ 导出 .pdf）",
        "desc": "每人必须单交一份！正文不少于 10000 字，严格按学院排版规范排好扉页、成绩评语页、摘要、目录、正文、参考文献、致谢和附录；自己主责的章写深写透，别的章基于小组共享成果用自己的话概括，千万别整段复制队友文字。",
    },
    {
        "filename": "学号_姓名_从化区城郊街黄场坑治理工程初步设计图册.pdf（+ 个人主责 .dwg 原稿）",
        "desc": "至少包含地理位置图、总体平面布置图、横断面设计图（可合订全组定稿图册并注明本人制图/校核贡献），自己画的 CAD 原文件 .dwg 同步留底备查。",
    },
    {
        "filename": "学号_姓名_工程量计算表.xlsx（及个人主责计算书 .xlsx）",
        "desc": "附上小组定稿的《黄场坑治理工程量计算表.xlsx》作为报告附件；如果你负责稳定计算、冲刷计算、土石方平衡或概算，把自己的 Excel 计算表也一并放进个人文件夹。",
    },
)


def build_validated_payload() -> dict[str, Any]:
    """入口一次性校验全部基础数据并计算 7 人工作量均衡指标。"""
    _validate_roster_and_schedule()

    member_rows: list[dict[str, Any]] = []
    for m in MEMBERS:
        total_hours = (
            m.hours_writing
            + m.hours_calculation
            + m.hours_drawing
            + m.hours_coordination
        )
        weighted_score = round(
            m.hours_writing * DIFFICULTY_WEIGHTS["writing"]
            + m.hours_calculation * DIFFICULTY_WEIGHTS["calculation"]
            + m.hours_drawing * DIFFICULTY_WEIGHTS["drawing"]
            + m.hours_coordination * DIFFICULTY_WEIGHTS["coordination"],
            2,
        )
        row = asdict(m)
        row["total_hours"] = total_hours
        row["weighted_score"] = weighted_score
        member_rows.append(row)

    summary = _compute_workload_summary(member_rows)

    return {
        "meta": PROJECT_META,
        "difficulty_weights": DIFFICULTY_WEIGHTS,
        "engineering_indicators": ENGINEERING_INDICATORS,
        "deliverables": DELIVERABLE_MAPPING,
        "members": member_rows,
        "workload_summary": summary,
        "schedule_tasks": SCHEDULE_TASKS,
        "milestones": MILESTONES,
        "handoff_interfaces": HANDOFF_INTERFACES,
        "discrepancy_notes": DISCREPANCY_NOTES,
        "formatting_checklist": FORMATTING_CHECKLIST,
        "dual_track_rules": DUAL_TRACK_RULES,
        "risk_measures": RISK_MEASURES,
        "member_plain_intros": MEMBER_PLAIN_INTROS,
        "file_deliverables": [asdict(f) for f in FILE_DELIVERABLES],
        "personal_submission_pack": list(PERSONAL_SUBMISSION_PACK),
    }


def _validate_roster_and_schedule() -> None:
    names = tuple(m.name for m in MEMBERS)
    if names != EXPECTED_ROSTER:
        raise ValueError(f"成员名单不匹配：期望 {EXPECTED_ROSTER}，实际 {names}")

    name_set = set(names)
    for idx, m in enumerate(MEMBERS, start=1):
        if m.seq != idx:
            raise ValueError(f"成员序号不连续：{m.name} 序号为 {m.seq}，期望 {idx}")
        if m.reviewed_by not in name_set or m.reviewed_by == m.name:
            raise ValueError(f"交叉互审配置无效：{m.name} 的校核人为 {m.reviewed_by}")
        for field_name, val in (
            ("hours_writing", m.hours_writing),
            ("hours_calculation", m.hours_calculation),
            ("hours_drawing", m.hours_drawing),
            ("hours_coordination", m.hours_coordination),
        ):
            if val <= 0:
                raise ValueError(f"{m.name} 的 {field_name} 必须为正整数，实际 {val}")

    total_weeks = PROJECT_META["total_weeks"]
    for task in SCHEDULE_TASKS:
        s, e = task["start_week"], task["end_week"]
        if not (1 <= s <= e <= total_weeks):
            raise ValueError(f"进度任务周次越界：{task['task']} ({s}..{e})")

    for ms in MILESTONES:
        if not (1 <= ms["week"] <= total_weeks):
            raise ValueError(f"里程碑周次越界：{ms['code']} ({ms['week']})")

    deliverable_counts = {name: 0 for name in EXPECTED_ROSTER}
    for fd in FILE_DELIVERABLES:
        if fd.owner not in name_set:
            raise ValueError(f"产出文件负责人不在名单内：{fd.owner} ({fd.filename})")
        if not (1 <= fd.due_week <= total_weeks):
            raise ValueError(f"产出文件截止周次越界：{fd.filename} ({fd.due_week})")
        deliverable_counts[fd.owner] += 1

    for name, cnt in deliverable_counts.items():
        if cnt < 3:
            raise ValueError(f"{name} 的产出文件数过少（{cnt}），应至少 3 项")
    if set(MEMBER_PLAIN_INTROS.keys()) != name_set:
        raise ValueError("MEMBER_PLAIN_INTROS 未与 7 人名单完全一致")


def _compute_workload_summary(member_rows: list[dict[str, Any]]) -> dict[str, Any]:
    hours_list = [r["total_hours"] for r in member_rows]
    weighted_list = [r["weighted_score"] for r in member_rows]
    n = len(member_rows)

    total_hours = sum(hours_list)
    mean_hours = total_hours / n
    std_hours = math.sqrt(sum((h - mean_hours) ** 2 for h in hours_list) / n)
    cv_hours = std_hours / mean_hours

    total_weighted = sum(weighted_list)
    mean_weighted = total_weighted / n
    std_weighted = math.sqrt(sum((w - mean_weighted) ** 2 for w in weighted_list) / n)
    cv_weighted = std_weighted / mean_weighted

    for r in member_rows:
        r["share_pct"] = round(r["total_hours"] / total_hours * 100, 2)
        r["dev_pct"] = round((r["total_hours"] - mean_hours) / mean_hours * 100, 2)
        r["weighted_dev_pct"] = round(
            (r["weighted_score"] - mean_weighted) / mean_weighted * 100, 2
        )

    return {
        "member_count": n,
        "total_writing_hours": sum(r["hours_writing"] for r in member_rows),
        "total_calculation_hours": sum(r["hours_calculation"] for r in member_rows),
        "total_drawing_hours": sum(r["hours_drawing"] for r in member_rows),
        "total_coordination_hours": sum(r["hours_coordination"] for r in member_rows),
        "total_hours": total_hours,
        "mean_hours": round(mean_hours, 2),
        "min_hours": min(hours_list),
        "max_hours": max(hours_list),
        "max_min_ratio": round(max(hours_list) / min(hours_list), 4),
        "std_hours": round(std_hours, 3),
        "cv_hours_pct": round(cv_hours * 100, 2),
        "min_dev_pct": min(r["dev_pct"] for r in member_rows),
        "max_dev_pct": max(r["dev_pct"] for r in member_rows),
        "total_weighted_score": round(total_weighted, 2),
        "mean_weighted_score": round(mean_weighted, 2),
        "cv_weighted_pct": round(cv_weighted * 100, 2),
        "min_weighted_dev_pct": min(r["weighted_dev_pct"] for r in member_rows),
        "max_weighted_dev_pct": max(r["weighted_dev_pct"] for r in member_rows),
    }
