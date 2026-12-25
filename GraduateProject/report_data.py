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
    "陈益铖",
    "植秀坚",
    "肖晟昱",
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
    "academic_year": "2027 届",
    "report_date": "2026年12月",
    "total_weeks": 6,
    "leader_display": "冯宇浩（默认，组内可按需微调）",
    # 指导教师已明确为黄亚梅；审核签字栏仍保持空白手签横线，未核实学号成员保留占位下划线
    "advisor_display": "黄亚梅",
    "header_text": "广东水利电力职业技术学院水利工程学院 2027 届毕业设计分工责任报告",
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
        "value": "推理公式法 Q20%=26.0 m³/s、Q10%=31.5 m³/s；糙率由 0.033 降至 0.027；原参考归槽水位 P=20% 均降 0.60 m（最大 1.25 m）、P=10% 均降 0.65 m（最大 1.38 m），漫滩 P=20% 均降 0.32 m（最大 0.70 m）；新方案起点 39.86 m 低于下游箱涵底板 40.71 m，待复核接顺并更新水面线",
        "source": "指导书附件4（表3~表7）、新方案核验",
    },
    {
        "category": "河道清淤疏浚",
        "item": "全河段清淤规模与红线",
        "value": "治理及清疏总长 2.313 km（HCK0+000～HCK2+313）；正式采用罗焕恒 200 m 间距原表（13 个断面，除起终点外中间桩号取 10 的整数倍不带小数）、按地勘第 5 章分区淤积中值取清疏深度 0.85～1.25 m（下游/上游 0.85 m、中游 1.25 m，加权均深 0.98 m），设计河底起点 39.86 m、终点 46.17 m（均坡 2.73‰）；核心红线：按规范自行设计计算，不照搬参考表、不随意编造",
        "source": "指导书一、罗焕恒 13 断面原表（200m）",
    },
    {
        "category": "岸坡护岸工程",
        "item": "护岸长度与推荐结构",
        "value": "总长 4.507 km（左岸 2279 m、右岸 2228 m），全线统一采用双层格宾石笼（底层 1.5 m×0.8 m、上层 1.0 m×1.0 m）+ 1:1 草皮护坡，不计旧埋石砼挡墙及仿木桩，并须通过岸坡稳定计算达标",
        "source": "指导书三、附件2（表2）、教学调整",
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
        "value": "2000 国家大地坐标系 + 1985 国家高程基准；6 孔总进尺 142.50 m、标贯 25 次（ZK5 按原表留空）；②-1 细砂为主持力层（fak=120～130 kPa，管涌型，C 类堤基；基底摩擦系数通用 0.45 / 排水涵专项 0.40），HCK1+070～1+220 为残积土 B 类堤基；地勘建议值作重要设计参考，结合规范与工况综合复核选用",
        "source": "测量报告、地勘报告表1-2/3-13",
    },
    {
        "category": "投资概算控制",
        "item": "参考投资与重算口径",
        "value": "指导书参考总投资 838.19 万元（建筑 554.89 万、临时 63.27 万、独立费 75.87 万、预备费 34.70 万、专项 109.47 万，仅作参考）；执行粤水建管【2017】37 号省编规，新方案工程概算及弃土费用待肖晟昱按新工程量重新核算",
        "source": "指导书附件5及新方案重算要求",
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
        "requirement": "必含工程地理位置图（高清卫星底图+实测 CAD 376 顶点河道轴线）、工程总体平面布置图、横断面设计图（200 m 间距 13 个控制断面，除起终点外中间桩号取 10 的整数倍），附纵断面/大样/施工平面图",
        "lead": "黄盈斌 / 黄山 / 罗焕恒",
        "contributors": "冯宇浩（地理位置图）、植秀坚（施工平面图）、陈益铖（稳定简图）",
    },
    {
        "id": "成果 3",
        "name": "《黄场坑治理工程量计算表》（Excel 附件）",
        "requirement": "参照 4-工程量计算表.xlsx 样式（严禁照搬龙潭河或参考表），按 200 m 间距 13 个断面与优先 1:1 坡比从黄场坑 CAD 横断面图逐断面量测清淤/开挖/回填/草皮，重新汇总护岸、桥涵与临时工程量",
        "lead": "黄盈斌",
        "contributors": "黄山（结构尺寸校核）、植秀坚（临时工程量对接）",
    },
    {
        "id": "成果 4",
        "name": "《工程设计概算书》（指导书标“非必须”，列为加分附件）",
        "requirement": "对接黄场坑新方案实测工程量与指导书给定单价/省编规费率，重新核算建安、临时、独立、弃土与专项投资概算表（原 838.19 万元仅作参考）",
        "lead": "肖晟昱",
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
        student_id="2413100114",
        role="项目组长 / 总体统筹、任务规模与统稿排版",
        chapters="第1章 综合说明、第4章 工程任务和规模、第12章 结论与建议；全组 2027 届报告统稿与格式终审",
        calculations="工程特性表全口径复核（2027 届、指导教师黄亚梅）；13 断面清疏（0.85～1.25 m）与归槽 P=20% 最大降幅 1.25 m / P=10% 1.38 m 口径校验；全组自行设计红线（不照搬参考表、不随意编造）督导",
        drawings_tables="《工程地理位置图》（Esri World Imagery 高清卫星底图 + 实测 CAD 376 顶点弯曲河道轴线，支持 --basemap 叠加奥维底图）、工程特性表、6周进度甘特图、答辩总汇报 PPT 框架",
        reviewer_of="全组报告格式与核心口径（重点终审肖晟昱新方案投资口径与植秀坚施工综合说明）",
        reviewed_by="植秀坚",
        hours_writing=23,
        hours_calculation=6,
        hours_drawing=10,
        hours_coordination=21,
        acceptance_criteria="工程特性表与各章数据零矛盾；地理位置图弯曲轴线、起终点、T9～T13 与桥 3 避让标注清晰；全组报告通过 2027 届学院排版 10 项核查清单（待定占位符暂留待队友补齐）。",
    ),
    MemberAssignment(
        seq=2,
        name="罗焕恒",
        student_id="2413070331",
        role="水文地质专业负责人与总平面制图",
        chapters="第2章 水文（洪水/糙率/起推水位/桥涵壅水/水面线）、第3章 工程地质（地层/堤基分类/料场）",
        calculations="核验 13 断面新清疏方案（200 m 间距、中间桩号取 10 整数倍、深度 0.85～1.25 m、起点 39.86 m/终点 46.17 m、均坡 2.73‰）；重点复核起点 39.86 m 低于下游箱涵底板 40.71 m 的接顺问题并更新水面线（原表 6/7 不能直接套用）；提炼地勘表 3-13 岩土参数（ZK5 标贯按原表留空；②-1 细砂基底摩擦系数通用 0.45 / 排水涵专项 0.40）",
        drawings_tables="《工程总体平面布置图》（基于 1:500 现状 DWG 标注桩号、4507 m 护岸分区、4 座排水涵最终编号及桥 3）、13 断面清疏特性表与归槽/漫滩水面线对比图",
        reviewer_of="陈益铖（稳定计算岩土参数综合复核）、黄山（总布置桩号连续性）",
        reviewed_by="黄山",
        hours_writing=21,
        hours_calculation=10,
        hours_drawing=21,
        hours_coordination=7,
        acceptance_criteria="完成起点 39.86 m 与下游箱涵底板 40.71 m 接顺复核及水面线适用性说明；更新清疏特性表与个人报告；总平面图准确标注 HCK0+000～HCK2+313 岸线与构筑物；第 1 周末按期输出地质参数表。",
    ),
    MemberAssignment(
        seq=3,
        name="黄山",
        student_id="________",
        role="工程布置与护岸结构设计负责人",
        chapters="第5章 工程布置及建筑物（5.1～5.6节：总布置、清淤、护岸方案比选、全线双层格宾+1:1草皮护坡、桥涵设计）",
        calculations="按 200 m 间距（13 个断面，除起终点外中间桩号取 10 的整数倍）校核清淤纵坡（39.86～46.17 m，均坡 2.73‰）；4.507 km 护岸全线统一按双层格宾+1:1草皮护坡统计（左 2279 m / 右 2228 m，不计旧墙及仿木桩）；按优先 1:1 坡比自行开展冲刷深度与护脚埋深计算（省指南附录 C）",
        drawings_tables="《河道清淤纵断面设计图》（按 200 m 间距 13 断面重画）、《典型护岸结构大样图》（全线统一双层格宾 1.5×0.8 + 1.0×1.0 + 优先 1:1 草皮护坡，不计旧墙及仿木桩）、桥涵构造示意图",
        reviewer_of="黄盈斌（13 断面结构尺寸）、罗焕恒（总平面标注与 4 座排水涵编号一致性）",
        reviewed_by="陈益铖",
        hours_writing=20,
        hours_calculation=13,
        hours_drawing=21,
        hours_coordination=7,
        acceptance_criteria="按 200 m 间距（中间桩号取 10 的整数倍）重画清淤纵断面图，同步更新护岸（优先 1:1 坡比并经稳定验算达标）及冲刷设计；冲刷与埋深公式完整、严禁照搬参考表。",
    ),
    MemberAssignment(
        seq=4,
        name="黄盈斌",
        student_id="2413070120",
        role="横断面 CAD 制图与工程量计算负责人",
        chapters="第5章 5.7节 主要工程量汇总；附件《黄场坑治理工程量计算表》编制说明",
        calculations="参照 4-工程量计算表.xlsx 样式（严禁照搬龙潭河数据），按 200 m 间距（13 个断面，除起终点外中间桩号取 10 的整数倍）与优先 1:1 坡比从 CAD 横断面逐断面量测清淤/开挖/回填/草皮，按平均断面法重新计算主体、4 涵、1 桥及临时工程量",
        drawings_tables="《黄场坑治理工程横断面设计图》（基于测量 DWG，按 200 m 间距切 13 个控制断面，中间桩号取 10 的整数倍、优先 1:1 坡比）、《黄场坑治理工程量计算表.xlsx》",
        reviewer_of="肖晟昱（新方案概算工程量引用准确性）",
        reviewed_by="黄山",
        hours_writing=11,
        hours_calculation=18,
        hours_drawing=25,
        hours_coordination=7,
        acceptance_criteria="按 200 m 间距（中间桩号取 10 的整数倍）和 1:1 坡比切 13 个控制横断面图，叠加 0.85～1.25 m 清淤线与双层格宾护坡；重新计算工程量且 Excel 公式链清晰可复核。",
    ),
    MemberAssignment(
        seq=5,
        name="陈益铖",
        student_id="________",
        role="岸坡稳定分析与结构安全计算负责人",
        chapters="第5章 岸坡稳定与结构安全计算专题节（规范依据、计算工况、公式推导、稳定结论与加固建议）",
        calculations="按 GB 50286 与省指南附录 D 用公式完成：①全线 4507 m 双层格宾+1:1 草皮坡式护岸抗滑稳定及基础埋深验算；②双层格宾护脚抗滑/抗倾/基底应力验算；③②-1 细砂管涌（基底摩擦系数通用 0.45 / 排水涵专项 0.40）与黏土流土渗流验算",
        drawings_tables="1:1 坡式/墙式护岸受力与滑弧计算简图（2～3 张 CAD 图）、多工况岸坡稳定与基础埋深 Excel 计算书",
        reviewer_of="黄山（冲刷深度与 1:1 护岸断面安全性）",
        reviewed_by="罗焕恒",
        hours_writing=17,
        hours_calculation=26,
        hours_drawing=10,
        hours_coordination=6,
        acceptance_criteria="严禁只给结论，须列出完整规范公式、地勘表 3-13 综合参考取值依据（ZK5 标贯留空）与分步计算表；确保 1:1 坡比岸坡稳定及基础埋深安全系数满足 5 级堤防规范要求。",
    ),
    MemberAssignment(
        seq=6,
        name="植秀坚",
        student_id="2203800455",
        role="施工组织设计与工程管理负责人",
        chapters="第6章 施工组织设计（导流、主体施工、交通/工厂、总布置、总进度）、第10章 工程管理设计（机构、范围、防汛抢险）",
        calculations="枯水期施工导流与土袋围堰尺寸估算；按 13 断面（0.85～1.25 m 清疏）新方案重做土石方开挖/回填/5 km 弃土平衡计算；重排施工组织工期与高峰强度",
        drawings_tables="《施工总平面布置图》（CAD，营造区/临时便道/料场弃渣方向/导流分段）、《施工总进度横道图》、新方案土石方平衡表",
        reviewer_of="冯宇浩（综合说明施工章节）、黄盈斌（临时工程量合理性）",
        reviewed_by="肖晟昱",
        hours_writing=23,
        hours_calculation=8,
        hours_drawing=19,
        hours_coordination=9,
        acceptance_criteria="按新方案重新完成土石方平衡及施工组织设计，与 5 km 弃土运距闭合；施工总平面图分区明确；管理保护范围与防汛物料方案齐全。",
    ),
    MemberAssignment(
        seq=7,
        name="肖晟昱",
        student_id="________",
        role="投资概算、环保水保与附属专题负责人",
        chapters="第7章 环境保护、第8章 水土保持、第9章 征地占地/劳动安全/节能简述、第11章 投资概算",
        calculations="对接黄盈斌新方案工程量与植秀坚新弃土平衡，执行粤水建管【2017】37 号费率与给定单价重新核算工程概算及弃土相关费用（指导书原 838.19 万仅作参考：建安 618.15 万、独立费 75.87 万、预备费 34.70 万、专项 109.47 万）",
        drawings_tables="《工程总概算表》与《分部工程概算表》（Excel，新方案重算版）、《工程设计概算书》（选做附件）、环保/水保措施与防治分区表",
        reviewer_of="植秀坚（临时占地与弃渣环保措施）",
        reviewed_by="冯宇浩",
        hours_writing=22,
        hours_calculation=19,
        hours_drawing=10,
        hours_coordination=8,
        acceptance_criteria="按新方案重新核算工程概算及弃土相关费用并注明原 838.19 万仅作指导书参考；费率（其他直接费 3.4%、利润 7%、税金 9%）与编规一致；占地与水保口径与第 8、9 章闭合。",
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
        "task": "复核 13 断面新清疏方案与起点 39.86 m/箱涵 40.71 m 接顺、更新水面线及 1:500 总平面图",
        "owner": "罗焕恒",
        "start_week": 1,
        "end_week": 3,
        "color": "#2B5B84",
    },
    {
        "phase": "阶段二：主体设计",
        "task": "按 200 m 间距（13 断面、中间桩号 10 倍数）重画清淤纵断面、优先 1:1 护岸及冲刷设计",
        "owner": "黄山",
        "start_week": 2,
        "end_week": 3,
        "color": "#3A8FB7",
    },
    {
        "phase": "阶段二：断面制图",
        "task": "按 200 m 间距（13 断面、中间桩号 10 倍数）与 1:1 坡比切横断面 CAD 图并冻结断面",
        "owner": "黄盈斌",
        "start_week": 2,
        "end_week": 3,
        "color": "#E08E45",
    },
    {
        "phase": "阶段二：稳定验算",
        "task": "按全线 4507 m 双层格宾与 1:1 坡比完成岸坡稳定、基础埋深及堤基渗透稳定公式计算书",
        "owner": "陈益铖",
        "start_week": 2,
        "end_week": 4,
        "color": "#C96A3B",
    },
    {
        "phase": "阶段三：算量施工",
        "task": "按 13 断面新方案重算工程量 Excel、土石方平衡、施工组织设计与施工总平面图",
        "owner": "黄盈斌 / 植秀坚",
        "start_week": 4,
        "end_week": 5,
        "color": "#5B9A68",
    },
    {
        "phase": "阶段三：造价环保",
        "task": "按新方案工程量重新核算总概算与弃土费用（原 838.19 万仅作参考）及环保水保章节",
        "owner": "肖晟昱",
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
        "criteria": "确认 7 人分工责任书与核心设计红线（自行设计计算、不照搬参考表）；冻结 200 m 间距 13 个典型横断面桩号（中间桩号取 10 整数倍）、优先 1:1 坡比及地勘表 3-13 综合参考参数。",
    },
    {
        "code": "M2",
        "week": 3,
        "name": "第 3 周末：主体图册与稳定冻结",
        "criteria": "总平面图、13 断面纵断面与横断面 CAD 初稿冻结；起点 39.86 m 与下游箱涵底板 40.71 m 接顺复核落地；1:1 坡比岸坡稳定关键断面试算通过。",
    },
    {
        "code": "M3",
        "week": 5,
        "name": "第 5 周末：工程量/概算闭环与交叉互审",
        "criteria": "按新方案重算的《工程量计算表》《总概算表》与全部 12 章初稿完成；7 组交叉互审意见全部整改清零。",
    },
    {
        "code": "M4",
        "week": 6,
        "name": "第 6 周末：专家辅导定稿与个人版提交",
        "criteria": "吸收校外专家辅导意见，完成 2027 届全组统稿（指导教师黄亚梅）与每人 ≥10000 字规范排版终稿，完成答辩预演。",
    },
]

HANDOFF_INTERFACES: list[dict[str, str]] = [
    {
        "from_member": "罗焕恒",
        "to_member": "陈益铖 / 黄山",
        "artifact": "13 断面清疏原表（0.85～1.25 m，起终点 39.86/46.17 m）、起点 39.86 m 与箱涵 40.71 m 接顺复核及更新水面线、地勘表 3-13 岩土参数表（ZK5 留空、细砂摩擦 0.45/0.40）",
        "deadline": "第 1 周末",
        "check_point": "复核箱涵接顺与水面线适用性；确认 ZK5 标贯空白、细砂通用 0.45 / 排水涵专项 0.40 等参数供规范工况综合选用",
    },
    {
        "from_member": "黄山",
        "to_member": "黄盈斌",
        "artifact": "双层格宾垫尺寸（1.5×0.8 + 1.0×1.0）、优先 1:1 护坡坡比、200 m 间距 13 个断面（中间桩号取 10 整数倍）设计河底高程及冲刷埋深",
        "deadline": "第 2 周中",
        "check_point": "典型大样几何尺寸、1:1 坡比与 13 个横断面叠加线一致",
    },
    {
        "from_member": "陈益铖",
        "to_member": "黄山",
        "artifact": "全线 4507 m 双层格宾+1:1 坡比护岸稳定安全系数、基础埋深与细砂渗流复核结论",
        "deadline": "第 3 周末",
        "check_point": "确保 1:1 坡比稳定系数达标；若局部高差大断面不足，立即回传调整埋深、加固或放缓坡比",
    },
    {
        "from_member": "黄盈斌",
        "to_member": "植秀坚 / 肖晟昱",
        "artifact": "按 13 断面新方案与 1:1 坡比重算的冻结版《黄场坑治理工程量计算表.xlsx》（清淤、土方、护岸、桥涵、临时）",
        "deadline": "第 4 周中",
        "check_point": "供植秀坚重做土石方平衡与施工组织，供肖晟昱重算新方案概算及弃土费用",
    },
    {
        "from_member": "植秀坚",
        "to_member": "肖晟昱",
        "artifact": "按新方案重做的土石方平衡与 5 km 弃渣量、临时工程量（围堰/便道/营造区）及施工临时占地方案",
        "deadline": "第 4 周末",
        "check_point": "确保临时工程（原参考 63.27 万）、弃土费用与水保/占地章节闭合",
    },
    {
        "from_member": "全员 6 人",
        "to_member": "冯宇浩",
        "artifact": "各主责章节定稿文字、矢量图表、新方案核定特性数据与参考文献（暂留待定占位符统一汇总）",
        "deadline": "第 5 周末",
        "check_point": "统一汇总至 2027 届综合说明并执行学院排版格式终检",
    },
]

DISCREPANCY_NOTES: list[dict[str, str]] = [
    {
        "topic": "排水涵数量与细砂专项参数",
        "detail": "《1-毕业设计指导书》第一部分及 5.1 节明确为“重建排水涵 4 座”；《01地勘报告-A3.doc》4.2 节写“新建排水涵 3 座”并单列细砂基底摩擦系数 0.40。",
        "convention": "统一按指导书执行“重建排水涵 4 座”；②-1 细砂基底摩擦系数写明通用/护岸 0.45、排水涵专项 0.40。",
        "owner": "黄山 / 罗焕恒",
    },
    {
        "topic": "护岸分段长度与优先 1:1 坡比",
        "detail": "指导书表 2 原列格宾 3715 m / 仿木桩 274 m / 右岸埋石砼 518 m（地勘表 1-1 写 441 m，总长均为 4507 m）；原参考缓坡需按教学要求调整。",
        "convention": "全组统一改按全线 4507 m 双层格宾石笼 + 1:1 草皮护坡设计，不计旧埋石砼挡墙及仿木桩，并须通过陈益铖岸坡稳定计算确保安全系数达标。",
        "owner": "黄山 / 陈益铖 / 黄盈斌",
    },
    {
        "topic": "13 断面新方案与起点箱涵接顺",
        "detail": "切换罗焕恒 200 m 间距 13 断面新方案（中间桩号取 10 整数倍、清疏 0.85～1.25 m、起终点 39.86/46.17 m、均坡 2.73‰）后，起点 39.86 m 低于下游箱涵底板 40.71 m（低 0.85 m）；且原稿曾把归槽 P=10% 最大降幅 1.38 m 误写到 P=20%。",
        "convention": "原表 6/表 7 水面线不能直接套用，由罗焕恒复核起点 39.86 m 与箱涵 40.71 m 接顺并更新水面线；原参考归槽降幅严格区分 P=20% 最大 1.25 m（均降 0.60 m）与 P=10% 最大 1.38 m（均降 0.65 m）。",
        "owner": "罗焕恒 / 冯宇浩",
    },
    {
        "topic": "地勘 ZK5 标贯空白与参数选用",
        "detail": "地勘原表 1-2 中 ZK5 标贯次数栏为空白（并非 0 次，全 6 孔标贯合计仍 25 次）；地勘表 3-13 建议值不可固化为单一绝对取值。",
        "convention": "全组表格对 ZK5 标贯按原表保持空白；地勘表 3-13 建议值作为设计重要参考依据，结合规范要求与工况综合复核选用。",
        "owner": "罗焕恒 / 陈益铖",
    },
    {
        "topic": "造价编规与 838.19 万参考口径",
        "detail": "指导书“编制依据”列水总[2014]429号与部颁[2002]定额；附件 5 实际执行广东省粤水建管【2017】37 号《省编规》及 2017 省定额（原总投资 838.19 万元）。",
        "convention": "投资概算统一执行广东省 2017 编规及费率；明确原 838.19 万元仅作指导书参考，新方案概算及弃土费用由肖晟昱按新工程量重新核算。",
        "owner": "肖晟昱",
    },
    {
        "topic": "工程量模板与自行设计核心红线",
        "detail": "目录 4-工程量计算表/4-工程量计算表.xlsx 中样例数据来自“龙潭河”项目（长 5785m/11140m、5 座涵），指导书参考表亦不可照抄。",
        "convention": "严守核心红线：指导书原始资料与水文数据可用，但河底/岸顶高程、底宽、坡比、护岸与工程量须按规范自行设计计算，严禁照抄龙潭河或参考表、不随意编造。",
        "owner": "黄盈斌 / 全员",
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
        "item": "页眉、届别与签字栏",
        "standard": "从正文开始设置页眉“广东水利电力职业技术学院水利工程学院2027届毕业设计（论文）”（宋体五号居中）与阿拉伯数字页码（宋体小五居中）；扉页指导教师填写黄亚梅，成绩评语与审核签字框保留空白手签横线。",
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
    "小组共享核心技术成果：各主责成员完成并经交叉互审定稿的 CAD 图册、工程量 Excel、岸坡稳定计算书与概算表，作为项目组共享技术底稿统一归档，保证全组工程规模（2.313 km 清淤与 13 断面 0.85～1.25 m 新方案、4.507 km 护岸优先 1:1 坡比、4 座排水涵、1 座机耕桥、指导书参考总投资 838.19 万元且新概算待重算）口径完全一致；严守按规范自行设计计算、不照搬参考表、不随意编造红线。",
    "个人独立提交完整报告：严格遵守指导书“分组开展毕业设计，每人提交一份毕业设计成果报告；除分工内容外，其余报告内容每个人需自行完成”规定，每位成员最终须提交 1 份正文不少于 10000 字的完整 2027 届个人版初步设计报告（暂未交齐的队友定量项按占位符暂缓保留）。",
    "差异化深化与防雷同机制：个人版报告中，本人主责章节须完整展开计算过程、方案比选与图文分析；非主责章节应基于共享成果用本人语言独立归纳综述，严禁整段照搬队友文字，确保查重与答辩提问均能独立应答。",
]

RISK_MEASURES: list[dict[str, str]] = [
    {
        "risk": "13 个横断面 CAD 制图与箱涵接顺复核滞后卡死算量与概算",
        "impact": "高",
        "mitigation": "第 2 周中即冻结 200 m 间距 13 断面桩号（中间桩号取 10 整数倍）与 1:1 典型大样，罗焕恒同步完成起点 39.86 m 与下游箱涵 40.71 m 接顺复核；第 3 周末强制冻结 13 个横断面初稿供黄盈斌并行量测。",
    },
    {
        "risk": "1:1 护坡岸坡稳定验算不满足安全系数引发返工",
        "impact": "中",
        "mitigation": "陈益铖第 2 周优先按 1:1 坡比试算最不利断面（高差大、②-1 细砂厚段，基底摩擦系数通用 0.45 / 排水涵专项 0.40），确保稳定系数满足规范；若局部不满足立即联动黄山加深护脚埋深、基础换填加固或局部放缓坡比。",
    },
    {
        "risk": "全组 7 人文稿格式混乱、照搬参考表或口径打架",
        "impact": "中",
        "mitigation": "第 1 周统一发放 2027 届工程特性基准表与排版检查清单（严禁照抄参考表与龙潭河样例）；第 5 周末执行 7 组交叉互审，第 6 周由冯宇浩集中统稿终检。",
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
    "冯宇浩": "当项目组长兼“大总管”：基于 Esri 高清卫星底图和实测 CAD 376 顶点河道轴线画地理位置图（支持 --basemap 叠奥维截图）、写开头和结尾的大章节，最后把大家的东西按 2027 届学院格式统稿排版（指导教师黄亚梅），顺便做答辩 PPT 框架。",
    "罗焕恒": "管水文、地勘“打底数据”和总平面图：落地 200 m 间距 13 断面新清疏方案（0.85～1.25 m、起终点 39.86/46.17 m），重点复核起点 39.86 m 低于箱涵底板 40.71 m 的接顺问题并更新水面线，整理地勘参数（ZK5 留空、细砂摩擦 0.45/0.40）和画 1:500 总平面图。",
    "黄山": "管“怎么治河”的核心设计方案：按 200 m 间距（13 断面、中间桩号取 10 的整数倍）重画清淤纵断面，按老师要求优先 1:1 坡比做双层格宾护岸与冲刷设计（按规范自行计算、不照搬参考表），把大样图画出来给下游照着切横断面。",
    "黄盈斌": "管最硬核的横断面 CAD 图和算工程量：在实测断面图上按 200 m 间距（中间桩号取 10 的整数倍）和 1:1 坡比切 13 个控制横断面，重新量测填进 Excel 算出全河要挖多少土、用多少格宾和草皮（严禁照搬龙潭河模板）。",
    "陈益铖": "管岸坡安不安全的“硬核公式验算”：参考地勘表 3-13（细砂摩擦通用 0.45 / 排水涵专项 0.40）套规范公式，按 1:1 坡比算清楚岸坡稳定、基础埋深、挡墙抗滑抗倾和地基渗流，确保安全系数达标，出完整 Excel 计算书和受力简图。",
    "植秀坚": "管“工地怎么干活”和建成后怎么管：按 13 断面新清疏方案重新做土石方平衡（5 km 弃土外运）与施工组织设计，画施工总平面图和进度横道图，顺便写齐工程管理和防汛抢险章节。",
    "肖晟昱": "管“花多少钱”和环保水保：拿黄盈斌重算的工程量和植秀坚的新弃土数据，套省编规重新核算总概算及弃土相关费用（原 838.19 万仅作指导书参考），再把环保、水保、征地、安全节能这些专题章节写齐。",
}

FILE_DELIVERABLES: tuple[FileDeliverable, ...] = (
    # 1. 冯宇浩
    FileDeliverable(
        owner="冯宇浩",
        category="汇报演示/地图图件",
        file_ext=".png / .jpg",
        filename="01_黄场坑治理工程地理位置图.png",
        plain_desc="基于 Esri World Imagery 高清卫星底图叠加实测 CAD 376 顶点弯曲河道轴线，精准标出从化城郊街、黄场坑起终点（HCK0+000～HCK2+313）、T9～T13 控制点、桥 1～桥 5（桥 3 与 T10 引线避让）、4 座实测河岸排水涵管点位、白岗水汇入口、比例尺和指北针（支持 --basemap 叠加本地奥维截图），既塞进报告也放进图册。",
        downstream="全组共享（放进设计报告与图册第 1 张）",
        due_week=2,
        due_label="第 2 周末",
    ),
    FileDeliverable(
        owner="冯宇浩",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑工程特性汇总表及6周进度甘特图.xlsx",
        plain_desc="把全组统一口径（2027 届、指导教师黄亚梅、河长 2.313 km、13 断面 0.85～1.25 m 清疏、护岸 4.507 km 优先 1:1 坡比、4 座排水涵、1 座机耕桥、指导书参考总投资 838.19 万及 6 名队友同步事项等）和 6 周排期做成基准表，防止各章数据打架。",
        downstream="全组 7 人对照核数",
        due_week=1,
        due_label="第 1 周末",
    ),
    FileDeliverable(
        owner="冯宇浩",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第1章综合说明_第4章工程任务规模_第12章结论建议.docx",
        plain_desc="写清楚治理任务、保护 1.1 万人/0.25 万亩耕地、Ⅴ 等 5 级与 0+700 村庄段 5 年一遇防洪标准、13 断面新清疏方案与起点 39.86 m 低于箱涵底板 40.71 m 接顺警示，最后汇总全报告结论与 6 名队友同步建议。",
        downstream="自己统稿用 + 全组共享参考",
        due_week=5,
        due_label="第 5 周末",
    ),
    FileDeliverable(
        owner="冯宇浩",
        category="Word文档 (.docx)",
        file_ext=".docx + .pdf",
        filename="从化区城郊街黄场坑治理工程初步设计报告_小组统稿排版终版.docx",
        plain_desc="把 7 个人主责章节合拢成 2027 届完整底稿（指导教师黄亚梅，待队友核补的占位符暂缓保留），按学院排版规范统一页边距、字体、目录、页眉页码和图表编号，并导出 PDF 方便打印检查。",
        downstream="全组参照完成个人版 + 交校外专家辅导",
        due_week=6,
        due_label="第 6 周中",
    ),
    FileDeliverable(
        owner="冯宇浩",
        category="汇报演示/地图图件",
        file_ext=".pptx",
        filename="黄场坑治理工程毕业设计答辩汇报.pptx",
        plain_desc="把 2027 届工程概况、13 断面清疏与 1:1 护岸方案、稳定计算、工程量、施工布置、概算参考与 6 名队友同步事项做成答辩 PPT 总框架，每人往里补自己负责的那几页。",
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
        plain_desc="整理 13 断面新清疏原表（0.85～1.25 m，起终点 39.86/46.17 m）、核验表 3～表 7 水文数据（归槽 P=20% 最大降幅 1.25 m / P=10% 1.38 m）并重点复核起点 39.86 m 低于箱涵底板 40.71 m 的接顺与更新水面线；整理地勘表 3-13 参数（ZK5 标贯按原表留空；②-1 细砂基底摩擦系数通用 0.45 / 排水涵专项 0.40）供下游综合选用。",
        downstream="陈益铖（稳定计算）、黄山（工程布置）",
        due_week=1,
        due_label="第 1 周末",
    ),
    FileDeliverable(
        owner="罗焕恒",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="02_黄场坑治理工程总体平面布置图.dwg",
        plain_desc="在实测 1:500 现状地形图 DWG 上画清治理起终点、左右岸 4.507 km 护岸分段颜色/图例、4 座拟重建排水涵最终编号和重建机耕桥（桥 3）位置，同时导出一份 A3 PDF。",
        downstream="黄山校核桩号 + 收入初设图册",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="罗焕恒",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx + .png",
        filename="黄场坑归槽与漫滩水面线对比图.xlsx",
        plain_desc="结合 13 断面新清疏方案与起点 39.86 m / 箱涵 40.71 m 接顺复核结论，画出治理前后归槽、漫滩水面线及设计河底高程对比折线图（标明原表 6/7 参考适用性警示），高清导出 PNG 插进第 2 章正文。",
        downstream="插入第 2 章水文与第 4 章防洪效果分析",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="罗焕恒",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第2章水文_第3章工程地质.docx",
        plain_desc="写清洪峰流量（P=20% 26.0 m³/s、P=10% 31.5 m³/s）、糙率、桥梁壅水、归槽 P=20% 最大降幅 1.25 m / P=10% 1.38 m 与新方案接顺适用性说明，以及 6 孔 142.50 m、ZK5 标贯留空、②-1 细砂摩擦 0.45/0.40 与 B/C 类堤基评价。",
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
        plain_desc="按 200 m 间距（13 个断面，除起终点外中间桩号取 10 的整数倍）校核 0.85～1.25 m 清淤高程与分段纵坡（39.86～46.17 m，均坡 2.73‰）、统计左右岸 4.507 km 护岸分段表（优先 1:1 坡比），并按广东设计指南附录 C 自行计算冲刷深度和护脚埋深。",
        downstream="黄盈斌（画横断面）、陈益铖（复核安全）",
        due_week=2,
        due_label="第 2 周中",
    ),
    FileDeliverable(
        owner="黄山",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="03_黄场坑河道清淤纵断面设计图.dwg",
        plain_desc="按 200 m 间距（13 个断面，中间桩号取 10 的整数倍）沿 HCK0+000～HCK2+313 重画实测河底线、设计清淤河底线（39.86～46.17 m）、设计洪水位线及沿线桥涵位置，导出 A3 PDF 放进图册。",
        downstream="黄盈斌对照标高 + 收入初设图册",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="黄山",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="04_黄场坑典型护岸结构及桥涵构造大样图.dwg",
        plain_desc="画清楚全线 4507 m 双层格宾垫（底层 1.5×0.8 m、上层 1.0×1.0 m）+ 优先 1:1 草皮护坡（不计旧埋石砼挡墙及仿木桩，须经稳定验算达标）标准断面大样，以及重建机耕桥（净宽 4.0 m×净空 2.0 m）和 4 座排水涵构造示意，导出 PDF。",
        downstream="黄盈斌套画横断面 + 陈益铖建稳定简图 + 收入图册",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="黄山",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第5章工程布置及建筑物_5.1至5.6节.docx",
        plain_desc="写清楚总体布置、13 断面新清淤方案、护岸方案比选与优先 1:1 坡比设计、双层格宾细部参数，以及 4 座排水涵和 1 座机耕桥重建设计说明（按规范自行设计计算，不照搬参考表）。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周初",
    ),
    # 4. 黄盈斌
    FileDeliverable(
        owner="黄盈斌",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="05_黄场坑治理工程横断面设计图（13个控制断面）.dwg",
        plain_desc="打开测量报告里的断面图 DWG，沿 2.313 km 按 200 m 间距（除起终点外中间桩号取 10 的整数倍）切 13 个控制断面，把 0.85～1.25 m 清淤线、双层格宾护脚和优先 1:1 护坡画上去，标注高程坡比并导出 A3 PDF 图册。",
        downstream="自己量测算量 + 黄山校核尺寸 + 收入初设图册",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="黄盈斌",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑治理工程量计算表.xlsx",
        plain_desc="照着 4-工程量计算表.xlsx 的样式新建黄场坑真实版（严禁照搬模板里的龙潭河数据或参考表！），按 200 m 间距 13 个断面和 1:1 坡比填入实测面积，用平均断面法重新计算清淤、土方、格宾、草皮、4 涵、1 桥和临时工程量。",
        downstream="植秀坚（重做土石方平衡）、肖晟昱（重算概算）、作报告附件",
        due_week=4,
        due_label="第 4 周中",
    ),
    FileDeliverable(
        owner="黄盈斌",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第5章5.7节主要工程量汇总及计算说明.docx",
        plain_desc="写清楚 200 m 间距 13 个控制断面（中间桩号取 10 的整数倍）选取原则、1:1 坡比与平均断面法算量过程，汇总主体、桥涵和临时工程量表。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周初",
    ),
    # 5. 陈益铖
    FileDeliverable(
        owner="陈益铖",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑岸坡稳定与结构安全计算书.xlsx",
        plain_desc="套 GB 50286 和广东指南附录 D 公式，按全线 4507 m 双层格宾与 1:1 坡比建计算表：①双层格宾+草皮坡式护岸抗滑稳定及基础埋深验算；②双层格宾护脚抗滑/抗倾/承载力；③②-1 细砂管涌（基底摩擦系数通用 0.45 / 排水涵专项 0.40）和黏土流土渗流比降验算，确保安全系数达标。",
        downstream="黄山复核断面安全 + 写进第 5 章专题",
        due_week=3,
        due_label="第 3 周末",
    ),
    FileDeliverable(
        owner="陈益铖",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .png",
        filename="06_岸坡与挡墙稳定受力及滑弧计算简图.dwg",
        plain_desc="用 CAD 画 2～3 张清晰的 1:1 坡式及墙式护岸受力分析与圆弧滑动面简图（标注水位、土层分界、水压力、土压力和滑弧圆心），导出高清 PNG 插进正文。",
        downstream="插入第 5 章稳定专题 + 收入报告附图",
        due_week=4,
        due_label="第 4 周初",
    ),
    FileDeliverable(
        owner="陈益铖",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第5章岸坡稳定分析与结构安全计算专题.docx",
        plain_desc="把规范公式、各工况条件、地勘表 3-13 综合参考取值依据（ZK5 标贯留空、细砂摩擦 0.45/0.40）、每步计算结果表与 1:1 坡比安全系数达标结论写成完整图文专题（严禁只给结论）。",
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
        plain_desc="按 13 断面（0.85～1.25 m 清疏）新方案结合黄盈斌重算的开挖/清淤/回填量，重新做土石方平衡与 5 km 外运弃土计算，同时画出施工总进度横道图（导出图片插 Word）。",
        downstream="肖晟昱（重算弃土费、临时工程与水保）+ 插第 6 章",
        due_week=4,
        due_label="第 4 周末",
    ),
    FileDeliverable(
        owner="植秀坚",
        category="CAD图纸 (.dwg)",
        file_ext=".dwg + .pdf",
        filename="07_黄场坑施工总平面布置图.dwg",
        plain_desc="在现状地形图上标出施工营造区、临时施工便道、枯水期土袋围堰分段、西南侧土料场与 5 km 弃土外运方向，导出 A3 PDF 放进图册。",
        downstream="收入初设图册 + 肖晟昱核对临时占地",
        due_week=5,
        due_label="第 5 周初",
    ),
    FileDeliverable(
        owner="植秀坚",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第6章施工组织设计_第10章工程管理设计.docx",
        plain_desc="按新方案重新编写施工组织设计（枯水期导流围堰、13 断面清淤/1:1 护坡/双层格宾/桥涵施工方法、土石方平衡与总布置），以及建成后的管理机构、保护范围和防汛抢险物料方案。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周末",
    ),
    # 7. 肖晟昱
    FileDeliverable(
        owner="肖晟昱",
        category="Excel表格 (.xlsx)",
        file_ext=".xlsx",
        filename="黄场坑工程总概算及分部概算表.xlsx",
        plain_desc="对接黄盈斌新方案工程量与植秀坚新弃土数据，按粤水建管【2017】37 号费率与单价重新核算工程总概算、分部概算及弃土相关费用（注明指导书原 838.19 万仅作参考：建筑 554.89 万、临时 63.27 万、独立费 75.87 万、预备费 34.70 万、专项 109.47 万）。",
        downstream="冯宇浩核对总口径 + 放入第 11 章及附件",
        due_week=5,
        due_label="第 5 周初",
    ),
    FileDeliverable(
        owner="肖晟昱",
        category="Word文档 (.docx)",
        file_ext=".docx",
        filename="第7章环保_第8章水保_第9章占地安卫节能_第11章投资概算.docx",
        plain_desc="写清楚施工期废水/扬尘/噪声/弃渣环保措施、水土保持防治方案（原参考 5.30 万）、工程占地（原参考 104.17 万）及劳动安全节能要点，以及按新方案重算的投资概算与弃土费用编制说明。",
        downstream="交冯宇浩统稿 + 全组共享参考",
        due_week=5,
        due_label="第 5 周末",
    ),
    FileDeliverable(
        owner="肖晟昱",
        category="Word文档 (.docx)",
        file_ext=".docx + .pdf",
        filename="从化区城郊街黄场坑治理工程设计概算书（选做附件）.docx",
        plain_desc="按新方案工程量把概算编制依据、人工/材料/风水电基础单价、费率表和总概算/分部概算表整理成独立附件（注明原 838.19 万仅作指导书参考；虽标非必须，但做完属大加分项）。",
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
