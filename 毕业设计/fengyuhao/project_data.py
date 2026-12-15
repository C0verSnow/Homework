"""冯宇浩毕业设计（从化区城郊街黄场坑治理工程初步设计报告编制）单一数据源与入口校验模块。

数据全部逐字提取并核验自 `毕业设计/毕业设计指导书-24水工4班-2026.11.21/` 原始资料：
- `1-毕业设计指导书/1-毕业设计指导书-24水工4班-2026.11.21.doc`（表1～表7、附件3、附件5）
- `3-地勘报告-测量报告/06从化区黄场坑治理工程-地勘报告/01地勘报告-A3.doc`（表1-1、表1-2、表3-13）
- `3-地勘报告-测量报告/广州市从化区城郊街黄场坑治理工程测量报告/测量报告--广州市从化区城郊街黄场坑治理工程.doc`
- `2-相关规范和设计指南/`（SL/T 619-2021、GB 50286-2013、广东省中小河流治理工程设计指南 2019.9）
- `5-排版要求/5-水利工程学院毕业设计论文格式要求及排版案例-2024.11.22.docx`
- `6-参考-三村/吕田镇三村段初步设计报告.doc`
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_DIR = BASE_DIR / "output"
CHAPTERS_DIR = BASE_DIR / "chapters"


@dataclass(frozen=True)
class StudentInfo:
    school: str
    college: str
    major: str
    class_name: str
    name: str
    student_id: str
    seq_no: str
    graduation_year: str
    role: str
    advisor_placeholder: str
    review_date_placeholder: str


@dataclass(frozen=True)
class FormattingSpec:
    paper_size: str
    margin_top_cm: float
    margin_bottom_cm: float
    margin_left_cm: float
    margin_right_cm: float
    header_distance_cm: float
    footer_distance_cm: float
    line_spacing_multiple: float
    header_text: str
    min_body_words: int
    max_abstract_words: int
    keyword_count_min: int
    keyword_count_max: int
    cover_title_font: str
    cover_title_pt: float
    chapter_font: str
    chapter_pt: float
    section_font: str
    section_pt: float
    body_font: str
    body_pt: float
    table_font: str
    table_pt: float
    caption_font: str
    caption_pt: float
    header_font: str
    header_pt: float
    footer_font: str
    footer_pt: float
    reference_font: str
    reference_pt: float


@dataclass(frozen=True)
class OutputFileSpec:
    key: str
    filename: str
    category: str
    scope: str
    due_label: str
    format_desc: str
    downstream: str


@dataclass(frozen=True)
class CharacteristicItem:
    code: str
    name: str
    unit: str
    value: str
    remark: str


@dataclass(frozen=True)
class CharacteristicSection:
    section_no: str
    title: str
    items: tuple[CharacteristicItem, ...]


@dataclass(frozen=True)
class DredgingStation:
    seq: int
    station: str
    chainage_m: float
    existing_bed_m: float
    design_bed_m: float
    dredging_depth_m: float


@dataclass(frozen=True)
class RevetmentSegment:
    seq: int
    bank: str
    station_range: str
    start_m: float
    end_m: float
    length_m: float
    form_code: str
    structure_type: str
    slope_ratio: str
    remark: str


@dataclass(frozen=True)
class StartingWaterLevelRow:
    location: str
    station: str
    p20_level_m: float
    p10_level_m: float
    note: str


@dataclass(frozen=True)
class DesignFloodMethodRow:
    method_no: int
    method_name: str
    p20_q_m3s: float
    p10_q_m3s: float
    adopted: bool
    basis: str


@dataclass(frozen=True)
class BridgeBackwaterRow:
    name: str
    station: str
    chainage_m: float
    flow_length_m: float
    width_m: float
    top_elev_m: float | None
    bottom_elev_m: float
    p20_existing_m: float | None
    p20_design_m: float | None
    p10_existing_m: float | None
    p10_design_m: float | None
    action: str


@dataclass(frozen=True)
class WaterSurfaceRow:
    seq: int
    station: str
    chainage_m: float
    p20_existing_m: float
    p20_design_m: float
    p10_existing_m: float
    p10_design_m: float
    p20_drop_m: float
    p10_drop_m: float
    left_bank_m: float
    right_bank_m: float
    existing_bed_m: float
    design_bed_m: float


@dataclass(frozen=True)
class BoreholeRow:
    seq: int
    code: str
    depth_m: float
    ground_elev_m: float
    cgcs_x_m: float
    cgcs_y_m: float
    spt_count: int
    start_date: str
    end_date: str


@dataclass(frozen=True)
class SoilLayerParam:
    layer_code: str
    layer_name: str
    density_g_cm3: float
    dry_density_g_cm3: float
    cohesion_kpa: float | None
    friction_deg: float | None
    allowable_gradient: float | None
    friction_coeff: float
    permeability_cm_s: float
    bearing_capacity_kpa: str
    seepage_type: str
    is_empirical: bool
    note: str


@dataclass(frozen=True)
class ControlPoint:
    code: str
    marker_type: str
    cgcs_x_m: float
    cgcs_y_m: float
    elev_m: float
    lat_wgs84: float
    lon_wgs84: float
    note: str


@dataclass(frozen=True)
class RiverFeaturePoint:
    key: str
    label: str
    station: str
    chainage_m: float
    lat_wgs84: float
    lon_wgs84: float
    kind: str
    note: str


@dataclass(frozen=True)
class BudgetItem:
    part_code: str
    seq: str
    name: str
    construction_wan: float
    equipment_wan: float
    independent_wan: float
    total_wan: float
    is_subtotal: bool
    remark: str


@dataclass(frozen=True)
class GanttTask:
    seq: int
    phase: str
    task: str
    owner: str
    reviewer: str
    start_week: int
    end_week: int
    deliverable: str
    milestone: str
    color_hex: str


@dataclass(frozen=True)
class DiscrepancyRecord:
    seq: int
    topic: str
    source_conflict: str
    unified_convention: str
    owner: str
    impact_scope: str


@dataclass(frozen=True)
class TeamInterfaceRecord:
    member_name: str
    student_id: str
    role: str
    chapters: str
    dropin_docx_filename: str
    support_files: tuple[str, ...]
    due_label: str
    reviewer: str
    placeholder_items: str


@dataclass(frozen=True)
class ReferenceEntry:
    seq: int
    citation: str
    category: str


STUDENT_INFO = StudentInfo(
    school="广东水利电力职业技术学院",
    college="水利工程学院",
    major="水利水电建筑工程",
    class_name="24水工4班",
    name="冯宇浩",
    student_id="2413100114",
    seq_no="51",
    graduation_year="2026届",
    role="项目组长 / 总体统筹、任务规模与统稿排版",
    advisor_placeholder="________________",
    review_date_placeholder="2026年    月    日",
)

FORMATTING_SPEC = FormattingSpec(
    paper_size="A4",
    margin_top_cm=2.54,
    margin_bottom_cm=2.54,
    margin_left_cm=3.17,
    margin_right_cm=3.17,
    header_distance_cm=1.50,
    footer_distance_cm=1.75,
    line_spacing_multiple=1.25,
    header_text="广东水利电力职业技术学院水利工程学院2026届毕业设计（论文）",
    min_body_words=10000,
    max_abstract_words=500,
    keyword_count_min=3,
    keyword_count_max=8,
    cover_title_font="宋体",
    cover_title_pt=22.0,
    chapter_font="黑体",
    chapter_pt=15.0,
    section_font="宋体",
    section_pt=12.0,
    body_font="宋体",
    body_pt=12.0,
    table_font="宋体",
    table_pt=10.5,
    caption_font="宋体",
    caption_pt=10.5,
    header_font="宋体",
    header_pt=10.5,
    footer_font="宋体",
    footer_pt=9.0,
    reference_font="宋体",
    reference_pt=10.5,
)

PROJECT_META: dict[str, Any] = {
    "project_name": "从化区城郊街黄场坑治理工程",
    "report_title": "从化区城郊街黄场坑治理工程初步设计报告",
    "task_title": "从化区城郊街黄场坑治理工程初步设计报告编制",
    "location": "广州市从化区城郊街道",
    "receiving_river": "白岗水",
    "report_date": "2026年12月",
    "design_weeks": 6,
    "team_size": 7,
    "leader_name": STUDENT_INFO.name,
    "team_roster": ("冯宇浩", "罗焕恒", "黄山", "黄盈斌", "陈益山", "植秀坚", "肖晟晟"),
    "governed_length_km": 2.313,
    "dredging_length_km": 2.313,
    "revetment_total_km": 4.507,
    "revetment_left_m": 2279.0,
    "revetment_right_m": 2228.0,
    "revetment_gabion_m": 3715.0,
    "revetment_imitation_pile_m": 274.0,
    "revetment_rubble_concrete_m": 518.0,
    "culvert_rebuild_count": 4,
    "bridge_rebuild_count": 1,
    "bridge_rebuild_name": "桥3（桩号K0+679.704）",
    "bridge_rebuild_old_size": "净宽2.21 m × 净空1.48 m",
    "bridge_rebuild_new_size": "净宽4.0 m × 净空2.0 m",
    "protected_population_wan": 1.1,
    "protected_farmland_wan_mu": 0.25,
    "subdistrict_area_km2": 160.0,
    "subdistrict_resident_pop_2022_wan": 10.57,
    "subdistrict_hukou_pop_2022_wan": 8.44,
    "engineering_grade": "Ⅴ等",
    "building_level": "5级（主要、次要、临时建筑物均为5级）",
    "flood_standard_village": "桩号HCK0+700右岸村庄段按5年一遇（P=20%）设防",
    "flood_standard_farmland": "其余农田区河段不设防，以清疏河槽与稳定岸坡防冲为主",
    "seismic_pga_g": 0.05,
    "seismic_intensity": "Ⅵ度（5级建筑物不进行抗震设防）",
    "preferred_slope_ratio": "1:1.5（局部受用地限制段取1:1）",
    "gabion_spec": "双层格宾垫护脚（底层1.5 m×0.8 m、上层1.0 m×1.0 m）+ 1:1.5（局部1:1）草皮护坡",
    "flood_method_adopted": "推理公式法（方法②）",
    "waterline_mode_adopted": "漫滩水面线（工况②，表7）为主口径，归槽水面线（表6）作降幅对照",
    "total_investment_wan": 838.19,
    "budget_standard": "粤水建管【2017】37号《广东省水利工程设计概（估）算编制规定》",
    "formatting": FORMATTING_SPEC,
}

OUTPUT_FILES: dict[str, OutputFileSpec] = {
    "location_map_png": OutputFileSpec(
        key="location_map_png",
        filename="01_黄场坑治理工程地理位置图.png",
        category="小组共享（1/5）",
        scope="shared",
        due_label="第2周末",
        format_desc=".png（300 DPI）",
        downstream="全组共享（插入第1章正文与初步设计图册第1张）",
    ),
    "characteristics_xlsx": OutputFileSpec(
        key="characteristics_xlsx",
        filename="黄场坑工程特性汇总表及6周进度甘特图.xlsx",
        category="小组共享（2/5）",
        scope="shared",
        due_label="第1周末",
        format_desc=".xlsx（含公式与色块甘特图）",
        downstream="全组7人统一核数基准表与进度跟踪表",
    ),
    "chapters_1_4_12_docx": OutputFileSpec(
        key="chapters_1_4_12_docx",
        filename="第1章综合说明_第4章工程任务规模_第12章结论建议.docx",
        category="小组共享（3/5）",
        scope="shared",
        due_label="第5周末",
        format_desc=".docx",
        downstream="小组统稿核心章节与全组共享参考",
    ),
    "group_merged_docx": OutputFileSpec(
        key="group_merged_docx",
        filename="从化区城郊街黄场坑治理工程初步设计报告_小组统稿排版终版.docx",
        category="小组共享（4/5）",
        scope="shared",
        due_label="第6周中",
        format_desc=".docx（CI同步转.pdf）",
        downstream="全组参照完成个人版 + 交校外专家辅导",
    ),
    "defense_pptx": OutputFileSpec(
        key="defense_pptx",
        filename="黄场坑治理工程毕业设计答辩汇报.pptx",
        category="小组共享（5/5）",
        scope="shared",
        due_label="第6周末",
        format_desc=".pptx（16:9）",
        downstream="全组7人答辩预演与正式答辩总框架",
    ),
    "personal_report_docx": OutputFileSpec(
        key="personal_report_docx",
        filename=f"{STUDENT_INFO.student_id}_{STUDENT_INFO.name}_从化区城郊街黄场坑治理工程初步设计报告.docx",
        category="个人必交（≥10000字）",
        scope="personal",
        due_label="第6周末",
        format_desc=".docx（CI同步转.pdf）",
        downstream="冯宇浩个人独立提交毕业设计成果报告",
    ),
    "waterline_chart_png": OutputFileSpec(
        key="waterline_chart_png",
        filename="图_黄场坑治理前后水面线对比图.png",
        category="辅助工程图件",
        scope="figure",
        due_label="配套生成",
        format_desc=".png（300 DPI）",
        downstream="插入第1章、第2章、第4章正文与答辩PPT",
    ),
    "budget_chart_png": OutputFileSpec(
        key="budget_chart_png",
        filename="图_黄场坑投资概算构成及护岸分段统计图.png",
        category="辅助工程图件",
        scope="figure",
        due_label="配套生成",
        format_desc=".png（300 DPI）",
        downstream="插入第1章、第4章、第11章正文与答辩PPT",
    ),
}

# 指导书表1：24个桩号逐字提取；与表6/7相比，K0+101～K1+802设计河底高程存在0.08～0.21m差异，以表1为清淤基准
DREDGING_TABLE_1: tuple[DredgingStation, ...] = (
    DredgingStation(1, "HCK0+000", 0.0, 40.71, 40.68, 0.03),
    DredgingStation(2, "HCK0+101", 101.0, 40.39, 40.29, 0.10),
    DredgingStation(3, "HCK0+207", 207.0, 40.77, 40.52, 0.25),
    DredgingStation(4, "HCK0+296", 296.0, 41.08, 40.72, 0.36),
    DredgingStation(5, "HCK0+404", 404.0, 40.95, 40.95, 0.00),
    DredgingStation(6, "HCK0+501", 501.0, 41.27, 41.16, 0.11),
    DredgingStation(7, "HCK0+592", 592.0, 41.62, 41.35, 0.27),
    DredgingStation(8, "HCK0+693", 693.0, 41.92, 41.57, 0.35),
    DredgingStation(9, "HCK0+800", 800.0, 42.16, 41.80, 0.36),
    DredgingStation(10, "HCK0+900", 900.0, 42.22, 42.02, 0.20),
    DredgingStation(11, "HCK0+994", 994.0, 42.48, 42.22, 0.26),
    DredgingStation(12, "HCK1+088", 1088.0, 42.51, 42.42, 0.09),
    DredgingStation(13, "HCK1+201", 1201.0, 43.17, 42.67, 0.50),
    DredgingStation(14, "HCK1+301", 1301.0, 43.32, 42.92, 0.40),
    DredgingStation(15, "HCK1+400", 1400.0, 43.41, 43.16, 0.25),
    DredgingStation(16, "HCK1+502", 1502.0, 43.81, 43.41, 0.40),
    DredgingStation(17, "HCK1+598", 1598.0, 44.15, 43.65, 0.50),
    DredgingStation(18, "HCK1+703", 1703.0, 44.37, 43.91, 0.46),
    DredgingStation(19, "HCK1+802", 1802.0, 44.45, 44.15, 0.30),
    DredgingStation(20, "HCK1+902", 1902.0, 44.93, 44.61, 0.32),
    DredgingStation(21, "HCK2+002", 2002.0, 45.25, 45.08, 0.17),
    DredgingStation(22, "HCK2+102", 2102.0, 45.78, 45.55, 0.23),
    DredgingStation(23, "HCK2+202", 2202.0, 46.52, 46.01, 0.51),
    DredgingStation(24, "HCK2+313", 2313.0, 47.02, 46.52, 0.50),
)

# 指导书表2：桩号差值与实测沿河岸线长度存在小幅弯道折算差（如K0+000~K0+420岸线长413m），严格按表2岸线长度汇总
REVETMENT_TABLE_2: tuple[RevetmentSegment, ...] = (
    RevetmentSegment(1, "左岸", "K0+000~K0+420", 0.0, 420.0, 413.0, "护岸形式一", "双层格宾石笼+草皮护坡", "1:1.5", "指导书正文主推双层格宾垫(1.5×0.8+1×1)"),
    RevetmentSegment(2, "左岸", "K0+420~K0+516", 420.0, 516.0, 96.0, "护岸形式二", "仿木桩护岸", "1:1.5", "局部生态景观过渡段"),
    RevetmentSegment(3, "左岸", "K0+516~K0+624", 516.0, 624.0, 103.0, "护岸形式一", "双层格宾石笼+草皮护坡", "1:1.5", "桥2附近护岸"),
    RevetmentSegment(4, "左岸", "K0+624~K0+714", 624.0, 714.0, 88.0, "护岸形式二", "仿木桩护岸", "1:1", "桥3与村庄临近段，空间受限"),
    RevetmentSegment(5, "左岸", "K0+714~K2+313", 714.0, 2313.0, 1579.0, "护岸形式一", "双层格宾石笼+草皮护坡", "1:1.5", "中上游农田段主型式"),
    RevetmentSegment(6, "右岸", "K0+040~K0+624", 40.0, 624.0, 554.0, "护岸形式一", "双层格宾石笼+草皮护坡", "1:1.5", "下游起点扣除箱涵接顺段40m"),
    RevetmentSegment(7, "右岸", "K0+624~K0+714", 624.0, 714.0, 90.0, "护岸形式二", "仿木桩护岸", "1:1", "0+700村庄段临水侧"),
    RevetmentSegment(8, "右岸", "K0+714~K1+187", 714.0, 1187.0, 458.0, "护岸形式一", "双层格宾石笼+草皮护坡", "1:1.5", "含HCK1+070~1+220残积土B类堤基段"),
    RevetmentSegment(9, "右岸", "K1+187~K1+702", 1187.0, 1702.0, 518.0, "护岸形式三", "埋石砼挡墙", "墙式直立/微倾", "指导书表2为518m（地勘表1-1写441m，统一按518m）"),
    RevetmentSegment(10, "右岸", "K1+702~K2+313", 1702.0, 2313.0, 608.0, "护岸形式一", "双层格宾石笼+草皮护坡", "1:1.5", "上游段至治理终点"),
)

# 指导书表6（归槽）与表7（漫滩）：保留原文精确数值；表7首行P=10%原文即印43.08m（非43.36m）
_WATERLINE_CHANNEL_TABLE_6: tuple[WaterSurfaceRow, ...] = (
    WaterSurfaceRow(1, "HCK0+000.00", 0.00, 43.08, 43.08, 43.36, 43.36, 0.00, 0.00, 43.15, 42.79, 40.71, 40.68),
    WaterSurfaceRow(2, "HCK0+101.310", 101.310, 43.43, 43.35, 43.57, 43.52, 0.08, 0.05, 41.64, 41.51, 40.39, 40.09),
    WaterSurfaceRow(3, "HCK0+206.877", 206.877, 43.56, 43.43, 43.73, 43.62, 0.13, 0.11, 42.22, 42.10, 40.77, 40.32),
    WaterSurfaceRow(4, "HCK0+296.224", 296.224, 43.62, 43.45, 43.79, 43.64, 0.16, 0.14, 42.32, 42.65, 41.08, 40.51),
    WaterSurfaceRow(5, "HCK0+403.954", 403.954, 43.82, 43.53, 44.01, 43.73, 0.29, 0.29, 43.13, 42.93, 40.95, 40.74),
    WaterSurfaceRow(6, "HCK0+501.363", 501.363, 44.28, 44.03, 44.54, 44.32, 0.25, 0.22, 43.43, 42.57, 41.27, 40.95),
    WaterSurfaceRow(7, "HCK0+591.911", 591.911, 44.58, 44.30, 44.86, 44.63, 0.28, 0.23, 42.89, 43.27, 41.62, 41.14),
    WaterSurfaceRow(8, "HCK0+693.203", 693.203, 45.89, 44.64, 46.39, 45.02, 1.25, 1.38, 43.07, 43.50, 41.92, 41.36),
    WaterSurfaceRow(9, "HCK0+800.208", 800.208, 46.05, 45.04, 46.56, 45.44, 1.01, 1.13, 43.14, 43.99, 42.16, 41.59),
    WaterSurfaceRow(10, "HCK0+900.208", 900.208, 46.08, 45.08, 46.59, 45.47, 1.00, 1.11, 43.75, 43.88, 42.22, 41.81),
    WaterSurfaceRow(11, "HCK0+994.120", 994.120, 46.08, 45.09, 46.59, 45.48, 0.99, 1.11, 44.67, 44.47, 42.48, 42.01),
    WaterSurfaceRow(12, "HCK1+088.148", 1088.148, 46.10, 45.11, 46.60, 45.49, 0.99, 1.11, 44.25, 44.93, 42.51, 42.21),
    WaterSurfaceRow(13, "HCK1+201.491", 1201.491, 46.24, 45.42, 46.74, 45.82, 0.82, 0.92, 44.62, 47.82, 43.17, 42.52),
    WaterSurfaceRow(14, "HCK1+301.104", 1301.104, 46.32, 45.51, 46.80, 45.90, 0.81, 0.91, 45.12, 48.47, 43.32, 42.79),
    WaterSurfaceRow(15, "HCK1+400.242", 1400.242, 46.42, 45.66, 46.88, 46.01, 0.76, 0.87, 45.56, 47.52, 43.41, 43.06),
    WaterSurfaceRow(16, "HCK1+501.7", 1501.700, 46.55, 45.83, 46.97, 46.14, 0.72, 0.83, 45.68, 48.13, 43.81, 43.33),
    WaterSurfaceRow(17, "HCK1+598.110", 1598.110, 46.64, 45.98, 47.03, 46.26, 0.66, 0.77, 46.26, 48.95, 44.15, 43.60),
    WaterSurfaceRow(18, "HCK1+702.683", 1702.683, 46.88, 46.30, 47.22, 46.56, 0.58, 0.66, 46.51, 49.27, 44.37, 43.88),
    WaterSurfaceRow(19, "HCK1+802.297", 1802.297, 46.96, 46.37, 47.28, 46.61, 0.59, 0.67, 46.59, 48.65, 44.45, 44.15),
    WaterSurfaceRow(20, "HCK1+901.767", 1901.767, 47.17, 46.66, 47.45, 46.88, 0.52, 0.57, 47.00, 49.36, 44.93, 44.61),
    WaterSurfaceRow(21, "HCK2+001.802", 2001.802, 47.47, 47.01, 47.71, 47.20, 0.47, 0.51, 47.56, 49.10, 45.25, 45.08),
    WaterSurfaceRow(22, "HCK2+101.805", 2101.805, 47.75, 47.44, 47.93, 47.62, 0.31, 0.32, 47.26, 49.22, 45.78, 45.54),
    WaterSurfaceRow(23, "HCK2+202.133", 2202.133, 48.74, 47.94, 48.87, 48.12, 0.80, 0.76, 48.52, 51.33, 46.52, 46.01),
    WaterSurfaceRow(24, "HCK2+313.058", 2313.058, 49.43, 48.41, 49.50, 48.55, 1.01, 0.95, 48.49, 48.50, 47.02, 46.52),
)

_WATERLINE_FLOODPLAIN_TABLE_7: tuple[WaterSurfaceRow, ...] = (
    WaterSurfaceRow(1, "HCK0+000.00", 0.00, 43.08, 43.08, 43.08, 43.08, 0.00, 0.00, 43.15, 42.79, 40.71, 40.68),
    WaterSurfaceRow(2, "HCK0+101.310", 101.310, 43.11, 43.11, 43.12, 43.12, 0.00, 0.00, 41.64, 41.51, 40.39, 40.09),
    WaterSurfaceRow(3, "HCK0+206.877", 206.877, 43.14, 43.13, 43.16, 43.15, 0.01, 0.01, 42.22, 42.10, 40.77, 40.32),
    WaterSurfaceRow(4, "HCK0+296.224", 296.224, 43.15, 43.14, 43.17, 43.16, 0.01, 0.01, 42.32, 42.65, 41.08, 40.51),
    WaterSurfaceRow(5, "HCK0+403.954", 403.954, 43.21, 43.16, 43.24, 43.19, 0.06, 0.05, 43.13, 42.93, 40.95, 40.74),
    WaterSurfaceRow(6, "HCK0+501.363", 501.363, 43.31, 43.20, 43.34, 43.25, 0.11, 0.09, 43.43, 42.57, 41.27, 40.95),
    WaterSurfaceRow(7, "HCK0+591.911", 591.911, 43.37, 43.22, 43.39, 43.27, 0.15, 0.13, 42.89, 43.27, 41.62, 41.14),
    WaterSurfaceRow(8, "HCK0+693.203", 693.203, 43.57, 43.24, 43.69, 43.32, 0.33, 0.36, 43.07, 43.50, 41.92, 41.36),
    WaterSurfaceRow(9, "HCK0+800.208", 800.208, 43.85, 43.47, 44.00, 43.58, 0.37, 0.42, 43.14, 43.99, 42.16, 41.59),
    WaterSurfaceRow(10, "HCK0+900.208", 900.208, 43.99, 43.55, 44.16, 43.67, 0.44, 0.49, 43.75, 43.88, 42.22, 41.81),
    WaterSurfaceRow(11, "HCK0+994.120", 994.120, 44.14, 43.66, 44.32, 43.79, 0.48, 0.53, 44.67, 44.47, 42.48, 42.01),
    WaterSurfaceRow(12, "HCK1+088.148", 1088.148, 44.36, 43.80, 44.56, 43.93, 0.56, 0.63, 44.25, 44.93, 42.51, 42.21),
    WaterSurfaceRow(13, "HCK1+201.491", 1201.491, 44.68, 44.04, 44.90, 44.18, 0.64, 0.72, 44.62, 47.82, 43.17, 42.52),
    WaterSurfaceRow(14, "HCK1+301.104", 1301.104, 44.92, 44.36, 45.13, 44.50, 0.56, 0.63, 45.12, 48.47, 43.32, 42.79),
    WaterSurfaceRow(15, "HCK1+400.242", 1400.242, 45.07, 44.65, 45.27, 44.80, 0.41, 0.47, 45.56, 47.52, 43.41, 43.06),
    WaterSurfaceRow(16, "HCK1+501.7", 1501.700, 45.28, 44.92, 45.48, 45.07, 0.36, 0.42, 45.68, 48.13, 43.81, 43.33),
    WaterSurfaceRow(17, "HCK1+598.110", 1598.110, 45.47, 45.14, 45.67, 45.28, 0.33, 0.39, 46.26, 48.95, 44.15, 43.60),
    WaterSurfaceRow(18, "HCK1+702.683", 1702.683, 45.72, 45.39, 45.92, 45.54, 0.33, 0.38, 46.51, 49.27, 44.37, 43.88),
    WaterSurfaceRow(19, "HCK1+802.297", 1802.297, 45.92, 45.56, 46.10, 45.70, 0.36, 0.41, 46.59, 48.65, 44.45, 44.15),
    WaterSurfaceRow(20, "HCK1+901.767", 1901.767, 46.27, 45.97, 46.43, 46.10, 0.30, 0.33, 47.00, 49.36, 44.93, 44.61),
    WaterSurfaceRow(21, "HCK2+001.802", 2001.802, 46.58, 46.40, 46.73, 46.53, 0.18, 0.20, 47.56, 49.10, 45.25, 45.08),
    WaterSurfaceRow(22, "HCK2+101.805", 2101.805, 47.11, 46.86, 47.25, 46.99, 0.26, 0.26, 47.26, 49.22, 45.78, 45.54),
    WaterSurfaceRow(23, "HCK2+202.133", 2202.133, 48.04, 47.34, 48.13, 47.46, 0.70, 0.66, 48.52, 51.33, 46.52, 46.01),
    WaterSurfaceRow(24, "HCK2+313.058", 2313.058, 48.50, 47.85, 48.59, 47.98, 0.65, 0.61, 48.49, 48.50, 47.02, 46.52),
)

HYDROLOGY_DATA: dict[str, Any] = {
    "climate": "亚热带季风气候，暴雨大且集中，洪水具有“峰大流急”特征；多年平均降雨量约1800 mm，4～9月占全年约84%",
    "runoff_zone": "《广东省暴雨径流查算图表使用手册》珠江三角洲Ⅶ2区（内陆产流参数）",
    "unit_hydrograph_type": "广东省综合单位线Ⅱ号无因次单位线（治理终点以上集雨面积<500 km²）；滞时m1查大陆低区B线，汇流参数m查大陆-山区关系线",
    "watershed_area_note": "治理河长2.313 km（具体全流域集雨面积指导书未单列，[待罗焕恒核验补充]）",
    "river_slope_permille": round((47.02 - 40.71) / 2313.0 * 1000.0, 2),
    "roughness_before": 0.033,
    "roughness_after": 0.027,
    "outlet_culvert": {
        "name": "涵洞1（起始断面下游紧邻箱涵）",
        "distance_to_baigang_m": 382.67,
        "width_m": 3.91,
        "height_m": 1.37,
        "upstream_invert_m": 40.71,
        "downstream_invert_m": 40.43,
        "length_m": 15.77,
    },
    "starting_levels_table_3": (
        StartingWaterLevelRow("黄场坑汇入白岗水河口", "-0+382.67", 41.62, 41.87, "引自《广州市从化区2021年度河湖管理范围划定成果报告》（原文表3误印白坑水）"),
        StartingWaterLevelRow("箱涵下游水位", "-0+15.77", 42.84, 43.06, "由白岗水河口水位向上游推算至涵洞1下游"),
        StartingWaterLevelRow("起推水位（箱涵上游）", "0+000", 43.08, 43.36, "经宽顶堰公式推算得整治起点起推水位"),
    ),
    # 指导书表4印制的差值0.54%/2.03%来自原始未修约浮点，按表内一位小数计算为0.38%/1.90%，均远小于20%允许上限
    "design_flood_table_4": (
        DesignFloodMethodRow(1, "综合单位线法", 26.1, 30.9, False, "广东省综合单位线Ⅱ号，作校验对照"),
        DesignFloodMethodRow(2, "推理公式法", 26.0, 31.5, True, "指导书4.4.3明确采纳：地形参数变化较大的山区小型工程宜采用推理公式法"),
    ),
    "design_flood_printed_diff_pct": {"p20": 0.54, "p10": 2.03},
    "bridges_table_5": (
        BridgeBackwaterRow("桥1", "K0+414.97", 414.97, 3.94, 4.39, 42.96, 41.42, 0.27, 0.34, 0.37, 0.45, "保留"),
        BridgeBackwaterRow("桥2", "K0+570.979", 570.979, 0.87, 4.09, 43.31, 41.64, 0.30, 0.32, 0.29, 0.33, "保留"),
        BridgeBackwaterRow("桥3", "K0+679.704", 679.704, 3.23, 2.21, 43.49, 42.01, 1.19, 0.30, 1.51, 0.35, "拆除重建：净宽2.21m×净空1.48m扩至净宽4.0m×净空2.0m"),
        BridgeBackwaterRow("桥4", "K0+746.32", 746.32, 0.65, 4.92, 43.38, 42.32, 0.12, 0.27, 0.12, 0.30, "保留"),
        BridgeBackwaterRow("桥5", "K1+175.494", 1175.494, 4.43, 7.66, 46.34, 43.01, 0.06, 0.24, 0.11, 0.28, "保留（与涵洞3概化为同一壅水构筑物）"),
        BridgeBackwaterRow("涵洞3", "K1+182.329", 1182.329, 2.22, 8.55, None, 43.01, None, None, None, None, "保留（与桥5合并计算壅水）"),
    ),
    "waterline_channel_table_6": _WATERLINE_CHANNEL_TABLE_6,
    "waterline_floodplain_table_7": _WATERLINE_FLOODPLAIN_TABLE_7,
    "waterline_summary": {
        "channel_p20_avg_drop_m": 0.60,
        "channel_p10_avg_drop_m": 0.65,
        "channel_max_drop_m": 1.38,
        "floodplain_p20_avg_drop_m": 0.32,
        "floodplain_p20_max_drop_m": 0.70,
        "village_station": "HCK0+693.203（0+700右岸村庄段）",
        "village_floodplain_p20_design_m": 43.24,
        "village_left_bank_top_m": 43.07,
        "village_house_ground_min_m": 43.69,
        "village_house_ground_max_m": 43.78,
        "village_freeboard_min_m": round(43.69 - 43.24, 2),
    },
}

GEOLOGY_DATA: dict[str, Any] = {
    "survey_unit": "广州珠科院工程勘察设计有限公司",
    "report_date": "2023年3月",
    "borehole_count": 6,
    "total_drilling_m": 142.50,
    "total_spt_count": 25,
    "mapping_area_km2": 0.372,
    "groundwater_depth_m": "0.5～2.5 m（孔隙潜水，与河水位联系密切）",
    "seismic": {
        "pga_g": 0.05,
        "characteristic_period_s": 0.35,
        "site_class": "Ⅱ类",
        "basic_intensity": "Ⅵ度",
        "liquefaction": "不考虑砂土液化影响",
        "design_requirement": "5级建筑物不进行抗震设防",
    },
    "boreholes_table_1_2": (
        BoreholeRow(1, "ZK1", 24.50, 42.30, 2613280.498, 453730.726, 5, "2023.03.16", "2023.03.16"),
        BoreholeRow(2, "ZK2", 25.30, 42.80, 2613462.196, 453629.254, 5, "2023.03.16", "2023.03.16"),
        BoreholeRow(3, "ZK3", 20.40, 43.00, 2613555.238, 453757.555, 5, "2023.03.15", "2023.03.15"),
        BoreholeRow(4, "ZK4", 25.50, 45.20, 2613913.892, 453744.627, 3, "2023.03.16", "2023.03.16"),
        BoreholeRow(5, "ZK5", 22.30, 45.70, 2614244.431, 453849.456, 0, "2023.03.16", "2023.03.16"),
        BoreholeRow(6, "ZK6", 24.50, 47.40, 2614610.992, 453728.547, 7, "2023.03.15", "2023.03.15"),
    ),
    "soil_layers_table_3_13": (
        SoilLayerParam("①-1", "素填土", 1.78, 1.35, 12.19, 7.88, 0.25, 0.30, 5.78e-4, "90～100", "不宜作基础", True, "新近人工填筑，松散不均，厚度0.8～2.7m"),
        SoilLayerParam("②-1", "细砂", 1.91, 1.71, None, 22.0, 0.15, 0.45, 6.57e-3, "120～130", "管涌型", False, "主要持力层，厚度1.8～3.2m，中等透水，抗冲抗渗差，需换填防冲"),
        SoilLayerParam("②-2", "粉质黏土", 1.79, 1.35, 17.63, 7.93, 0.580, 0.40, 5.08e-5, "140～160", "流土型", False, "可塑状，厚度1.4～4.2m，遇水易软化"),
        SoilLayerParam("②-3", "粗砂", 1.91, 1.73, None, 30.0, 0.10, 0.50, 6.77e-2, "180～200", "管涌型", False, "松散-稍密，厚度2.8～5.6m，含少量承压水"),
        SoilLayerParam("③", "残积砂质黏土", 1.89, 1.51, 26.11, 17.54, 0.650, 0.40, 6.82e-5, "220～240", "流土型", False, "硬塑状，厚度3.4～21.5m，B类堤基持力层，力学性能良好"),
        SoilLayerParam("④-1", "全风化花岗岩", 1.98, 1.86, 25.0, 28.0, 0.680, 0.45, 5.80e-5, "280", "弱透水", True, "砂土状，厚度2.0～6.3m，遇水易软化"),
        SoilLayerParam("④-2", "强风化花岗岩", 2.21, 2.06, None, None, None, 0.60, 2.50e-3, "550", "裂隙透水", True, "碎块状，未钻穿，承载高"),
    ),
    "foundation_classes": (
        {"segment": "HCK0+000～HCK1+070（左右岸）", "bearing_layer": "②-1细砂", "class": "C类堤基", "note": "多层结构，fak=120～130 kPa，抗冲抗渗差，需加深换填与反滤"},
        {"segment": "HCK1+070～HCK1+220（左右岸）", "bearing_layer": "③残积砂质黏土", "class": "B类堤基", "note": "单层结构，fak=220～240 kPa，弱透水，抗冲仍需防护"},
        {"segment": "HCK1+220～HCK2+313（左右岸）", "bearing_layer": "②-1细砂", "class": "C类堤基", "note": "多层结构，fak=120～130 kPa，抗冲抗渗差，需加深换填与反滤"},
    ),
    "borrow_materials": {
        "earth_borrow": "工程区西南侧荒地低丘土料场（高程50～70 m，占地约4.0万m²，有用层厚6～8 m，有用储量约10万m³，运距5～8 km，水泥路直达）",
        "stone_sand_gravel": "从化区城关建材市场及既有合规料场外购（弱～微风化灰岩块石/碎石与中砂，运距10～15 km，水泥路面）",
        "spoil_haul_distance_km": 5.0,
    },
}

# 测量报告T9～T13为实测CGCS2000 3度带（中央子午线114°E）控制点；沿河构筑物经纬度由控制点插值用于区位示意图定位
SURVEY_CONTROL_POINTS: dict[str, Any] = {
    "survey_unit": "广州珠科院工程勘察设计有限公司",
    "survey_period": "2023年2月23日～2023年3月1日",
    "report_date": "2023年4月18日",
    "coordinate_system": "2000国家大地坐标系（3度带高斯-克吕格正形投影，中央子午线114°E）",
    "elevation_datum": "1985国家高程基准",
    "map_scale": "1:500（基本等高距1.0 m，数字化地形图0.261 km²）",
    "control_points": (
        ControlPoint("T9", "十字钢钉", 2613102.184, 453761.043, 43.155, 23.618441, 113.546900, "下游起点附近控制点"),
        ControlPoint("T10", "十字钢钉", 2613623.193, 453770.438, 43.563, 23.623146, 113.546976, "中下游村庄段控制点"),
        ControlPoint("T11", "十字钢钉", 2614000.432, 453778.742, 46.523, 23.626552, 113.547046, "中段控制点"),
        ControlPoint("T12", "十字钢钉", 2614421.304, 453826.184, 48.244, 23.630353, 113.547498, "中上游控制点"),
        ControlPoint("T13", "十字钢钉", 2614785.678, 453599.535, 48.589, 23.633637, 113.545265, "上游终点附近控制点"),
    ),
    "river_features": (
        RiverFeaturePoint("baigang_confluence", "白岗水汇入口（-0+382.67）", "-0+382.67", -382.67, 23.61520, 113.54670, "confluence", "下游承泄河道交汇口（插值示意）"),
        RiverFeaturePoint("start_hck0", "治理起点 HCK0+000（涵洞1上游）", "HCK0+000", 0.0, 23.61844, 113.54690, "endpoint", "靠近控制点T9"),
        RiverFeaturePoint("bridge_1", "桥1（K0+414.97）", "K0+414.97", 414.97, 23.62118, 113.54694, "bridge", "现状保留"),
        RiverFeaturePoint("bridge_2", "桥2（K0+570.979）", "K0+570.979", 570.979, 23.62222, 113.54696, "bridge", "现状保留"),
        RiverFeaturePoint("bridge_3", "重建机耕桥·桥3（K0+679.704）", "K0+679.704", 679.704, 23.62295, 113.54697, "bridge_rebuild", "卡口拆除重建4m×2m"),
        RiverFeaturePoint("village_0700", "0+700右岸村庄防洪控制段", "HCK0+700", 700.0, 23.62315, 113.54725, "village", "5年一遇设防控制点"),
        RiverFeaturePoint("bridge_4", "桥4（K0+746.32）", "K0+746.32", 746.32, 23.62350, 113.54699, "bridge", "现状保留"),
        RiverFeaturePoint("bridge_5", "桥5/涵洞3（K1+175～K1+182）", "K1+175.494", 1175.494, 23.62655, 113.54705, "bridge", "靠近控制点T11"),
        RiverFeaturePoint("end_hck2313", "治理终点 HCK2+313", "HCK2+313", 2313.0, 23.63364, 113.54527, "endpoint", "靠近控制点T13"),
        RiverFeaturePoint("culvert_1", "重建排水涵（1/4）", "K0+320（示意）", 320.0, 23.62055, 113.54693, "culvert", "重建排水涵4座之一（具体桩号待黄山总平面冻结）"),
        RiverFeaturePoint("culvert_2", "重建排水涵（2/4）", "K0+920（示意）", 920.0, 23.62475, 113.54701, "culvert", "重建排水涵4座之一"),
        RiverFeaturePoint("culvert_3", "重建排水涵（3/4）", "K1+520（示意）", 1520.0, 23.62895, 113.54732, "culvert", "重建排水涵4座之一"),
        RiverFeaturePoint("culvert_4", "重建排水涵（4/4）", "K1+980（示意）", 1980.0, 23.63175, 113.54650, "culvert", "重建排水涵4座之一"),
    ),
    "regional_anchors": {
        "guangzhou_center": (23.1291, 113.2644),
        "conghua_jiekou": (23.5488, 113.5866),
        "chengjiao_street": (23.5620, 113.5640),
        "huangchangkeng_center": (23.6260, 113.5468),
    },
}

# 指导书附件5总概算表：原表施工房屋建筑工程截断印作“3.”，倒推补全为3.00万元；建安与独立费存在原表±0.01万元四舍五入尾差
BUDGET_TABLE: dict[str, Any] = {
    "standard": "粤水建管【2017】37号《广东省水利工程设计概（估）算编制规定》及2017省定额",
    "price_level_date": "2023年2月（广州市从化区主要建筑材料参考价格表）",
    "rates": {
        "other_direct_building_pct": 3.4,
        "other_direct_install_pct": 4.1,
        "indirect_earth_excavation_pct": 8.0,
        "indirect_rock_excavation_pct": 11.5,
        "indirect_earth_fill_pct": 9.5,
        "indirect_concrete_pct": 9.5,
        "indirect_rebar_pct": 6.0,
        "indirect_formwork_pct": 9.5,
        "indirect_foundation_pct": 8.5,
        "indirect_other_pct": 10.0,
        "profit_pct": 7.0,
        "tax_pct": 9.0,
        "basic_reserve_pct": 5.0,
    },
    "base_prices": {
        "labor_general_yuan_per_day": 83.0,
        "labor_skilled_yuan_per_day": 115.9,
        "cement_425r_yuan_per_t": 499.0,
        "rebar_yuan_per_t": 4595.42,
        "sand_medium_yuan_per_m3": 247.0,
        "crushed_stone_yuan_per_m3": 219.0,
        "block_stone_yuan_per_m3": 129.0,
        "diesel_yuan_per_t": 7225.35,
        "gasoline_yuan_per_t": 8633.88,
        "electricity_yuan_per_kwh": 0.77,
        "air_yuan_per_m3": 0.16,
        "water_yuan_per_m3": 4.58,
    },
    "rounding_notes": {
        "temp_housing_recovered_wan": 3.00,
        "construction_sum_diff_wan": -0.01,
        "independent_sum_diff_wan": 0.01,
        "explanation": "原表施工房屋建筑工程截断为“3.”，由63.27-28.61-10.61-14.93-6.12=3.00补全；建安合计554.89+63.27=618.16（原表印618.15，差-0.01），独立费明细和75.86（原表印75.87，差+0.01），均为原表分项四舍五入尾差，总投资838.19万元严格闭合。",
    },
    "items": (
        BudgetItem("P1", "一", "第一部分 建筑工程", 554.89, 0.00, 0.00, 554.89, True, "主体建筑工程"),
        BudgetItem("P1", "1", "黄场坑河道整治工程（清淤、护岸、4涵、1桥）", 554.89, 0.00, 0.00, 554.89, False, "含双层格宾、仿木桩、埋石砼及桥涵"),
        BudgetItem("P4", "二", "第四部分 施工临时工程", 63.27, 0.00, 0.00, 63.27, True, "五项之和=63.27万元"),
        BudgetItem("P4", "1", "导流工程", 28.61, 0.00, 0.00, 28.61, False, "枯水期土袋围堰及基坑排水"),
        BudgetItem("P4", "2", "施工房屋建筑工程", 3.00, 0.00, 0.00, 3.00, False, "原表截断“3.”，按分项倒推补全为3.00"),
        BudgetItem("P4", "3", "施工交通工程", 10.61, 0.00, 0.00, 10.61, False, "临时施工便道与错车道"),
        BudgetItem("P4", "4", "安全生产措施费", 14.93, 0.00, 0.00, 14.93, False, "省编规安全文明施工费"),
        BudgetItem("P4", "5", "其他临时工程费", 6.12, 0.00, 0.00, 6.12, False, "临时供水供电及零星临建"),
        BudgetItem("P5", "五", "第五部分 独立费用", 0.00, 0.00, 75.87, 75.87, True, "明细加和75.86，原表四舍五入计75.87"),
        BudgetItem("P5", "1", "建设管理费", 0.00, 0.00, 10.01, 10.01, False, ""),
        BudgetItem("P5", "2", "招标业务费", 0.00, 0.00, 5.17, 5.17, False, "计价格[2002]1980号"),
        BudgetItem("P5", "3", "经济技术咨询费", 0.00, 0.00, 0.00, 0.00, False, "原表为空"),
        BudgetItem("P5", "4", "工程建设监理费", 0.00, 0.00, 15.08, 15.08, False, "发改价格[2007]670号"),
        BudgetItem("P5", "5", "工程造价咨询服务费", 0.00, 0.00, 4.40, 4.40, False, "粤水造价函〔2018〕3号"),
        BudgetItem("P5", "6", "联合试运转费", 0.00, 0.00, 0.00, 0.00, False, "原表为空"),
        BudgetItem("P5", "7", "生产准备费", 0.00, 0.00, 0.00, 0.00, False, "原表为空"),
        BudgetItem("P5", "8", "科研勘测设计费", 0.00, 0.00, 31.23, 31.23, False, "计价格[2002]10号"),
        BudgetItem("P5", "9", "其他（含施工图审查费等）", 0.00, 0.00, 9.97, 9.97, False, ""),
        BudgetItem("SUB", "", "一至五部分投资合计", 618.15, 0.00, 75.87, 694.02, True, "建安原表四舍五入尾差-0.01万元"),
        BudgetItem("RES", "", "基本预备费（5%）", 0.00, 0.00, 0.00, 34.70, False, "694.02×5%=34.701→34.70"),
        BudgetItem("MAIN", "Ⅰ", "主体工程投资合计", 0.00, 0.00, 0.00, 728.72, True, "694.02+34.70=728.72"),
        BudgetItem("SPEC", "Ⅱ", "专项工程投资合计", 0.00, 0.00, 0.00, 109.47, True, "占地+水土保持"),
        BudgetItem("SPEC", "一", "建设征地与占地投资", 0.00, 0.00, 0.00, 104.17, False, "永久及临时占地补偿"),
        BudgetItem("SPEC", "二", "水土保持工程投资", 0.00, 0.00, 0.00, 5.30, False, "水保工程、植物及临时措施"),
        BudgetItem("TOTAL", "Ⅰ+Ⅱ", "工程总投资", 0.00, 0.00, 0.00, 838.19, True, "728.72+109.47=838.19"),
    ),
}

# 对照《广东省中小河流治理工程设计指南（2019.9）》附录A构建完整工程特性表
CHARACTERISTICS_SECTIONS: tuple[CharacteristicSection, ...] = (
    CharacteristicSection(
        "一",
        "气象与流域概况",
        (
            CharacteristicItem("1", "工程地点", "—", "广州市从化区城郊街道（汇入白岗水）", "属亚热带季风气候"),
            CharacteristicItem("2", "城郊街道行政区面积", "km²", "160", "下辖10个社区、24个行政村"),
            CharacteristicItem("3", "城郊街道常住人口（2022年）", "万人", "10.57", "户籍人口8.44万人（指导书）"),
            CharacteristicItem("4", "多年平均降水量", "mm", "约1800", "4～9月占全年约84%（参考从化区水文资料）"),
            CharacteristicItem("5", "治理河道总长度", "km", "2.313", "桩号HCK0+000～HCK2+313（24个断面）"),
            CharacteristicItem("6", "现状河底高程范围", "m", "40.39～47.02", "1985国家高程基准；平均河底坡降2.73‰"),
        ),
    ),
    CharacteristicSection(
        "二",
        "水文与水面线（采推理公式法 + 漫滩主口径）",
        (
            CharacteristicItem("1", "设计洪水计算方法", "—", "推理公式法（方法②）", "与综合单位线法差0.54%/2.03%（<20%校验通过）"),
            CharacteristicItem("2", "5年一遇设计洪峰流量（P=20%）", "m³/s", "26.0", "综合单位线法校验值为26.1 m³/s"),
            CharacteristicItem("3", "10年一遇设计洪峰流量（P=10%）", "m³/s", "31.5", "综合单位线法校验值为30.9 m³/s"),
            CharacteristicItem("4", "整治起点（0+000）起推水位", "m", "43.08（P=20%）/ 43.36（P=10%）", "由白岗水汇入口41.62/41.87 m经涵洞1宽顶堰推算"),
            CharacteristicItem("5", "河道综合糙率（治理前/治理后）", "—", "0.033 / 0.027", "清淤除草及生态护岸降低行洪阻力"),
            CharacteristicItem("6", "漫滩水面线降幅（P=20%，主口径）", "m", "平均降0.32 m，最大降0.70 m", "0+700村庄段设计水位43.24 m < 房屋43.69～43.78 m"),
            CharacteristicItem("7", "归槽水面线降幅（P=20%/10%，对照）", "m", "均降0.60 / 0.65 m，最大降1.38 m", "卡口桥3拆除重建后壅水由1.19 m降至0.30 m"),
        ),
    ),
    CharacteristicSection(
        "三",
        "工程地质与测绘基准",
        (
            CharacteristicItem("1", "坐标与高程基准", "—", "2000国家大地坐标系 / 1985国家高程基准", "3°带高斯投影，中央子午线114°E，1:500地形图"),
            CharacteristicItem("2", "勘察钻孔及进尺", "孔 / m", "6孔 / 142.50 m", "标贯25次，勘察单位：广州珠科院"),
            CharacteristicItem("3", "主要持力层与堤基分类", "—", "②-1细砂（C类堤基）；HCK1+070～1+220为③残积土（B类）", "②-1细砂fak=120～130 kPa、管涌型，需加深换填防冲"),
            CharacteristicItem("4", "地震动峰值加速度与烈度", "g / 度", "0.05g / Ⅵ度", "反应谱特征周期0.35 s，Ⅱ类场地，5级不抗震设防"),
            CharacteristicItem("5", "天然建筑材料运距", "km", "土料场5～8 km；块石/砂碎石外购10～15 km", "土料场有用储量约10万m³，弃土运距5 km"),
        ),
    ),
    CharacteristicSection(
        "四",
        "工程任务、等级与防洪标准",
        (
            CharacteristicItem("1", "工程主要任务", "—", "提高河道行洪排涝能力及稳定河岸为主，兼顾水生态与人居环境", "服务乡村振兴与农村水系综合整治"),
            CharacteristicItem("2", "工程保护对象与范围", "万人 / 万亩", "保护人口1.1万人、耕地0.25万亩", "以农田、果林及沿线村庄为主"),
            CharacteristicItem("3", "工程等别与建筑物级别", "等 / 级", "Ⅴ等 / 5级", "主要、次要及临时建筑物均为5级（SL 252-2017）"),
            CharacteristicItem("4", "防洪标准", "—", "0+700右岸村庄段5年一遇（P=20%）；其余农田区不设防", "符合《防洪标准》GB 50201-2014与广东技术指引"),
        ),
    ),
    CharacteristicSection(
        "五",
        "主要建筑物与治理规模",
        (
            CharacteristicItem("1", "河道全段清淤疏浚长度", "km", "2.313", "清淤深度0.2～0.5 m（表1最大0.51 m），维持原河底坡降"),
            CharacteristicItem("2", "护岸工程总长度", "km", "4.507", "左岸2279 m + 右岸2228 m"),
            CharacteristicItem("3", "其中：双层格宾石笼+草皮护坡", "m", "3715", "占82.43%；底层1.5×0.8 m+上层1.0×1.0 m，边坡优先1:1.5（局部1:1）"),
            CharacteristicItem("4", "其中：仿木桩护岸（护岸形式二）", "m", "274", "占6.08%；左岸184 m + 右岸90 m"),
            CharacteristicItem("5", "其中：埋石砼挡墙（护岸形式三）", "m", "518", "占11.49%；右岸K1+187～K1+702段"),
            CharacteristicItem("6", "重建排水涵", "座", "4", "统一按指导书执行（地勘4.2节误作3座）"),
            CharacteristicItem("7", "拆除重建机耕桥", "座", "1", "桥3（K0+679.704），由2.21×1.48 m扩至净宽4.0 m×净空2.0 m"),
        ),
    ),
    CharacteristicSection(
        "六",
        "施工组织与主要工程量",
        (
            CharacteristicItem("1", "施工导流方式与时段", "—", "枯水期分段土袋围堰导流（结合山区河道特点）", "[待植秀坚定稿核对]"),
            CharacteristicItem("2", "施工总工期", "月", "6～8个月（初拟基准，优先安排枯水期主体施工）", "[待植秀坚定稿核对]"),
            CharacteristicItem("3", "河道清淤及土方开挖/回填量", "万m³", "按24断面平均断面法由CAD横断面量测汇总", "[待黄盈斌定稿核对]"),
            CharacteristicItem("4", "格宾石笼、草皮护坡及砼用量", "m³ / m²", "按4.507 km分段大样及桥涵结构计算", "[待黄盈斌定稿核对]"),
            CharacteristicItem("5", "弃土外运距离", "km", "5.0", "指导书附件5第5.5条明确规定"),
        ),
    ),
    CharacteristicSection(
        "七",
        "投资概算与专项工程（广东2017省编规）",
        (
            CharacteristicItem("1", "工程总投资", "万元", "838.19", "主体728.72万元 + 专项109.47万元"),
            CharacteristicItem("2", "第一部分 建筑工程", "万元", "554.89", "占总投资66.20%"),
            CharacteristicItem("3", "第四部分 施工临时工程", "万元", "63.27", "含导流28.61、房建3.00、交通10.61、安措14.93、其他6.12"),
            CharacteristicItem("4", "第五部分 独立费用", "万元", "75.87", "含勘测设计31.23、监理15.08、建管10.01等"),
            CharacteristicItem("5", "基本预备费（5%）", "万元", "34.70", "一至五部分合计694.02万元×5%"),
            CharacteristicItem("6", "专项：工程占地投资", "万元", "104.17", "占专项投资95.16%"),
            CharacteristicItem("7", "专项：水土保持工程投资", "万元", "5.30", "占专项投资4.84%"),
        ),
    ),
)

GANTT_SCHEDULE: tuple[GanttTask, ...] = (
    GanttTask(1, "阶段一：启动摸底", "组建7人项目组、通读指导书/规范/地勘测量资料与方案定型", "冯宇浩牵头，全员", "植秀坚", 1, 1, "黄场坑工程特性汇总表及6周进度甘特图.xlsx", "M1（第1周末口径冻结）", "#1B365D"),
    GanttTask(2, "阶段二：基础图算", "水文水面线核验、地勘表3-13参数提取与1:500总平面布置图", "罗焕恒", "黄山", 1, 3, "水文地勘参数表.xlsx、02_总体平面布置图.dwg/.pdf、水面线图", "M2（第3周末主体图冻结）", "#2B5B84"),
    GanttTask(3, "阶段二：区位图件", "基于测量控制点坐标与奥维参考绘制工程地理位置图", "冯宇浩", "植秀坚", 2, 2, "01_黄场坑治理工程地理位置图.png", "第2周末共享入图册", "#2E6F95"),
    GanttTask(4, "阶段二：主体设计", "24桩号清淤纵断面、护岸方案比选、冲刷计算与典型结构大样", "黄山", "陈益山", 2, 3, "清淤冲刷计算表.xlsx、03_纵断面.dwg、04_典型护岸大样.dwg", "M2（第3周末主体图冻结）", "#3A8FB7"),
    GanttTask(5, "阶段二：断面制图", "沿2.313km每隔200～300m绘制9～12个控制横断面CAD设计图", "黄盈斌", "黄山", 2, 3, "05_横断面设计图（9至12个控制断面）.dwg/.pdf", "M2（第3周末断面冻结）", "#E08E45"),
    GanttTask(6, "阶段二：稳定验算", "坡式护岸、埋石砼挡墙抗滑抗倾及细砂管涌/黏土流土渗流验算", "陈益山", "罗焕恒", 2, 4, "岸坡稳定与结构安全计算书.xlsx、06_受力滑弧简图.dwg/.png", "第4周初稳定定稿", "#C96A3B"),
    GanttTask(7, "阶段三：算量施工", "基于冻结断面完成平均断面工程量表、施工组织与施工总平面图", "黄盈斌 / 植秀坚", "黄山 / 肖晟晟", 4, 5, "黄场坑治理工程量计算表.xlsx、土石方平衡与横道图.xlsx、07_施工总平面图.dwg", "M3（第5周末算量闭环）", "#5B9A68"),
    GanttTask(8, "阶段三：造价环保", "对接工程量与广东2017省编规完成838.19万概算及环保水保占地章", "肖晟晟", "冯宇浩", 4, 5, "总概算与分部概算表.xlsx、第7/8/9/11章.docx、设计概算书", "M3（第5周末概算闭环）", "#3E7B6D"),
    GanttTask(9, "阶段四：主责统稿", "撰写第1/4/12章、全组7人交叉互审与学院规范格式终审统稿", "冯宇浩统筹，全员", "植秀坚 / 全员", 5, 6, "第1/4/12章.docx、小组统稿排版终版.docx/.pdf", "M3→M4（第6周中统稿定型）", "#6C5B7B"),
    GanttTask(10, "阶段四：答辩交付", "专家辅导整改、答辩总框架PPT编制及每人≥10000字个人版打包", "冯宇浩牵头，全员", "全员预演", 6, 6, "答辩汇报.pptx、个人≥10000字报告.docx/.pdf及图册", "M4（第6周末终稿答辩）", "#7A5195"),
)

DISCREPANCIES: tuple[DiscrepancyRecord, ...] = (
    DiscrepancyRecord(1, "排水涵数量差异", "《1-毕业设计指导书》第一部分及5.1节明确为“重建排水涵4座”；《01地勘报告-A3.doc》4.2节写“新建排水涵3座”。", "统一按指导书执行“重建排水涵4座”，地质章节加注地勘原文差异说明。", "黄山 / 罗焕恒", "第1、3、4、5章及特性表"),
    DiscrepancyRecord(2, "护岸方案与埋石砼长度差异", "指导书正文主推双层格宾垫+草皮；表2列格宾3715m+仿木桩274m+右岸埋石砼518m；地勘表1-1右岸埋石砼写441m（总长均4507m）。", "主方案采用双层格宾垫（1.5×0.8+1×1）+1:1.5（局部1:1）草皮护坡，分段长度统一按指导书表2（埋石砼518m）执行。", "黄山 / 黄盈斌", "第1、4、5章、特性表及工程量"),
    DiscrepancyRecord(3, "造价编规版本差异", "指导书“编制依据”列水总[2014]429号与部颁[2002]定额；附件5实际执行粤水建管【2017】37号《省编规》及2017省定额。", "概算编制统一执行指导书附件5的广东省2017编规、费率及2023年2月从化区信息价（总投资838.19万元）。", "肖晟晟 / 冯宇浩", "第1、11章及概算表"),
    DiscrepancyRecord(4, "工程量参考表模板项目名差异", "目录4-工程量计算表/4-工程量计算表.xlsx内样例数据属于“龙潭河”项目，并非黄场坑成品。", "严禁照抄龙潭河数值，须由黄盈斌基于黄场坑实测断面DWG重新量测填写，本阶段基准稿显式标注占位。", "黄盈斌", "第1、5、6、11章"),
    DiscrepancyRecord(5, "表1与表6/表7设计河底高程差异", "表1清淤特性表中HCK0+101～HCK1+802设计河底高程与表6/表7水面线表存在0.08～0.21m差值（如0+101为40.29m vs 40.09m）。", "清淤高程设计统一以指导书表1为主基准，水面线成果忠实保留表6/表7原值并在附注中明确说明两表差异。", "冯宇浩 / 黄山 / 罗焕恒", "第1、2、4、5章及特性表Excel"),
    DiscrepancyRecord(6, "总概算表施工房建截断与0.01万尾差", "指导书附件5总概算表施工房屋建筑工程被截断写作“3.”；建安554.89+63.27=618.16（印618.15），独立费明细和75.86（印75.87）。", "由63.27反推补全施工房屋建筑工程为3.00万元，保留原表总投资838.19万元并注明±0.01万元系分项四舍五入尾差。", "冯宇浩 / 肖晟晟", "第1、11章及概算核验表"),
    DiscrepancyRecord(7, "白岗水笔误、人口年份与表7首行P10值", "指导书附件4混用“白岗水/白坑水”；城郊街常住人口指导书写2022年10.57万、地勘/测量写2020年6.98万；表7首行P=10%写43.08m（表3/6为43.36m）。", "统一作“白岗水”；行政区人口采2022年10.57万人并与工程直接保护人口1.1万人明确区分；表7首行忠实保留原值并加注说明。", "冯宇浩 / 罗焕恒", "第1、2、4章及地理位置图"),
)

TEAM_INTERFACES: tuple[TeamInterfaceRecord, ...] = (
    TeamInterfaceRecord("罗焕恒", "________", "水文地质专业负责人与总平面制图", "第2章 水文、第3章 工程地质", "第2章水文_第3章工程地质.docx", ("黄场坑水文水面线核验与地勘岩土参数表.xlsx", "02_黄场坑治理工程总体平面布置图.dwg/.pdf", "黄场坑归槽与漫滩水面线对比图.xlsx/.png"), "第5周初", "黄山", "流域集雨面积精确复核值、总平面图出图编号"),
    TeamInterfaceRecord("黄山", "________", "工程布置与护岸结构设计负责人", "第5章 5.1～5.6节（工程布置、清淤、护岸、桥涵）", "第5章工程布置及建筑物_5.1至5.6节.docx", ("黄场坑清淤高程护岸分段及冲刷深度计算表.xlsx", "03_黄场坑河道清淤纵断面设计图.dwg/.pdf", "04_黄场坑典型护岸结构及桥涵构造大样图.dwg/.pdf"), "第5周初", "陈益山", "局部冲刷深度精确计算值、4座排水涵精确桩号与孔径"),
    TeamInterfaceRecord("黄盈斌", "2413070120", "横断面CAD制图与工程量计算负责人", "第5章 5.7节（主要工程量汇总及计算说明）", "第5章5.7节主要工程量汇总及计算说明.docx", ("05_黄场坑治理工程横断面设计图（9至12个控制断面）.dwg/.pdf", "黄场坑治理工程量计算表.xlsx"), "第5周初", "黄山", "9～12个控制横断面量测清淤/开挖/回填/格宾/草皮精确工程量"),
    TeamInterfaceRecord("陈益山", "________", "岸坡稳定分析与结构安全计算负责人", "第5章 岸坡稳定分析与结构安全计算专题", "第5章岸坡稳定分析与结构安全计算专题.docx", ("黄场坑岸坡稳定与结构安全计算书.xlsx", "06_岸坡与挡墙稳定受力及滑弧计算简图.dwg/.png"), "第5周初", "罗焕恒", "坡式护岸、埋石砼挡墙各工况最小安全系数及渗流比降最终验算值"),
    TeamInterfaceRecord("植秀坚", "________", "施工组织设计与工程管理负责人", "第6章 施工组织设计、第10章 工程管理设计", "第6章施工组织设计_第10章工程管理设计.docx", ("黄场坑施工土石方平衡与总进度横道图.xlsx", "07_黄场坑施工总平面布置图.dwg/.pdf"), "第5周末", "肖晟晟", "施工围堰精确尺寸、土石方平衡弃渣量与施工总工期排月"),
    TeamInterfaceRecord("肖晟晟", "________", "投资概算、环保水保与附属专题负责人", "第7章 环保、第8章 水保、第9章 占地安卫节能、第11章 投资概算", "第7章环保_第8章水保_第9章占地安卫节能_第11章投资概算.docx", ("黄场坑工程总概算及分部概算表.xlsx", "从化区城郊街黄场坑治理工程设计概算书（选做附件）.docx/.pdf"), "第5周末", "冯宇浩", "套用黄盈斌实测工程量后的分部概算复核表与永久/临时占地亩数"),
)

REFERENCES: tuple[ReferenceEntry, ...] = (
    ReferenceEntry(1, "中华人民共和国水利部. 水利水电工程初步设计报告编制规程: SL/T 619—2021[S]. 北京: 中国水利水电出版社, 2021.", "行业标准"),
    ReferenceEntry(2, "中华人民共和国住房和城乡建设部, 中华人民共和国国家质量监督检验检疫总局. 堤防工程设计规范: GB 50286—2013[S]. 北京: 中国计划出版社, 2013.", "国家标准"),
    ReferenceEntry(3, "中华人民共和国住房和城乡建设部, 中华人民共和国国家质量监督检验检疫总局. 防洪标准: GB 50201—2014[S]. 北京: 中国计划出版社, 2014.", "国家标准"),
    ReferenceEntry(4, "中华人民共和国水利部. 水利水电工程等级划分及洪水标准: SL 252—2017[S]. 北京: 中国水利水电出版社, 2017.", "行业标准"),
    ReferenceEntry(5, "广东省水利厅. 广东省中小河流治理工程设计指南（最新版）[R]. 广州: 广东省水利厅, 2019.", "地方指南"),
    ReferenceEntry(6, "广东省水利厅. 广东省水利工程设计概（估）算编制规定: 粤水建管〔2017〕37号[S]. 广州: 广东省水利厅, 2017.", "造价标准"),
    ReferenceEntry(7, "中华人民共和国水利部. 水利水电工程施工组织设计规范: SL 303—2017[S]. 北京: 中国水利水电出版社, 2017.", "行业标准"),
    ReferenceEntry(8, "中华人民共和国水利部. 水利水电工程设计工程量计算规定: SL 328—2005[S]. 北京: 中国水利水电出版社, 2005.", "行业标准"),
    ReferenceEntry(9, "中华人民共和国住房和城乡建设部. 河道整治设计规范: GB 50707—2011[S]. 北京: 中国计划出版社, 2011.", "国家标准"),
    ReferenceEntry(10, "中华人民共和国水利部. 水工挡土墙设计规范: SL 379—2007[S]. 北京: 中国水利水电出版社, 2007.", "行业标准"),
    ReferenceEntry(11, "中华人民共和国国家质量监督检验检疫总局, 中国国家标准化管理委员会. 中国地震动参数区划图: GB 18306—2015[S]. 北京: 中国标准出版社, 2015.", "国家标准"),
    ReferenceEntry(12, "中华人民共和国水利部. 水利水电工程水文计算规范: SL/T 278—2020[S]. 北京: 中国水利水电出版社, 2020.", "行业标准"),
    ReferenceEntry(13, "广东省水文总站. 广东省暴雨径流查算图表使用手册[R]. 广州: 广东省水利电力厅, 1991.", "水文手册"),
    ReferenceEntry(14, "广州珠科院工程勘察设计有限公司. 从化区城郊街黄场坑治理工程地质勘察报告[R]. 广州: 广州珠科院工程勘察设计有限公司, 2023.", "勘察报告"),
    ReferenceEntry(15, "广州珠科院工程勘察设计有限公司. 广州市从化区城郊街黄场坑治理工程地形测量报告[R]. 广州: 广州珠科院工程勘察设计有限公司, 2023.", "测量报告"),
    ReferenceEntry(16, "广州珠科院工程勘察设计有限公司. 从化区吕田镇三村村委段小村落整治工程初步设计报告（报批稿）[R]. 广州: 广州珠科院工程勘察设计有限公司, 2021.", "参考案例"),
    ReferenceEntry(17, "广东水利电力职业技术学院水利工程学院. 从化区城郊街黄场坑治理工程初步设计报告编制毕业设计指导书（24水工4班）[R]. 广州: 广东水利电力职业技术学院, 2026.", "指导文件"),
    ReferenceEntry(18, "中华人民共和国水利部. 生产建设项目水土保持技术标准: GB 50433—2018[S]. 北京: 中国计划出版社, 2018.", "国家标准"),
)


def validate_project_data() -> dict[str, Any]:
    """单一入口数据完整性与工程口径核验；下游生成脚本仅在入口调用一次。"""
    _validate_meta_and_outputs()
    revetment_stats = _validate_revetment_totals()
    _validate_dredging_and_waterlines()
    flood_stats = _validate_flood_methods()
    budget_stats = _validate_budget_totals()
    _validate_geology_survey_schedule_refs()

    return {
        "student_id": STUDENT_INFO.student_id,
        "student_name": STUDENT_INFO.name,
        "station_count": len(DREDGING_TABLE_1),
        "revetment_stats": revetment_stats,
        "flood_stats": flood_stats,
        "budget_stats": budget_stats,
        "borehole_count": len(GEOLOGY_DATA["boreholes_table_1_2"]),
        "control_point_count": len(SURVEY_CONTROL_POINTS["control_points"]),
        "discrepancy_count": len(DISCREPANCIES),
        "reference_count": len(REFERENCES),
    }


def _validate_meta_and_outputs() -> None:
    for field_name in ("school", "college", "class_name", "name", "student_id", "graduation_year"):
        if not getattr(STUDENT_INFO, field_name):
            raise ValueError(f"STUDENT_INFO.{field_name} 不能为空")
    if FORMATTING_SPEC.min_body_words < 10000:
        raise ValueError("学院要求个人报告正文不少于 10000 字")
    required_keys = {
        "location_map_png",
        "characteristics_xlsx",
        "chapters_1_4_12_docx",
        "group_merged_docx",
        "defense_pptx",
        "personal_report_docx",
    }
    missing = required_keys - set(OUTPUT_FILES.keys())
    if missing:
        raise ValueError(f"OUTPUT_FILES 缺少必要输出项：{sorted(missing)}")


def _validate_revetment_totals() -> dict[str, float]:
    left_m = sum(seg.length_m for seg in REVETMENT_TABLE_2 if seg.bank == "左岸")
    right_m = sum(seg.length_m for seg in REVETMENT_TABLE_2 if seg.bank == "右岸")
    total_m = left_m + right_m

    gabion_m = sum(seg.length_m for seg in REVETMENT_TABLE_2 if seg.form_code == "护岸形式一")
    pile_m = sum(seg.length_m for seg in REVETMENT_TABLE_2 if seg.form_code == "护岸形式二")
    wall_m = sum(seg.length_m for seg in REVETMENT_TABLE_2 if seg.form_code == "护岸形式三")

    if abs(left_m - 2279.0) > 1e-6 or abs(right_m - 2228.0) > 1e-6 or abs(total_m - 4507.0) > 1e-6:
        raise ValueError(f"护岸左右岸合计异常：左岸={left_m}, 右岸={right_m}, 总计={total_m}")
    if abs(gabion_m - 3715.0) > 1e-6 or abs(pile_m - 274.0) > 1e-6 or abs(wall_m - 518.0) > 1e-6:
        raise ValueError(f"护岸分型合计异常：格宾={gabion_m}, 仿木桩={pile_m}, 埋石砼={wall_m}")

    return {
        "left_m": left_m,
        "right_m": right_m,
        "total_m": total_m,
        "gabion_m": gabion_m,
        "imitation_pile_m": pile_m,
        "rubble_concrete_m": wall_m,
    }


def _validate_dredging_and_waterlines() -> None:
    if len(DREDGING_TABLE_1) != 24:
        raise ValueError(f"表1桩号数量应为 24，实际 {len(DREDGING_TABLE_1)}")
    for idx, row in enumerate(DREDGING_TABLE_1, start=1):
        if row.seq != idx:
            raise ValueError(f"表1序号不连续：{row.seq} != {idx}")
        if abs((row.existing_bed_m - row.design_bed_m) - row.dredging_depth_m) > 0.011:
            raise ValueError(f"表1清淤深度不闭合：{row.station}")

    for name, table in (
        ("表6（归槽）", HYDROLOGY_DATA["waterline_channel_table_6"]),
        ("表7（漫滩）", HYDROLOGY_DATA["waterline_floodplain_table_7"]),
    ):
        if len(table) != 24:
            raise ValueError(f"{name}桩号数量应为 24，实际 {len(table)}")
        for idx, row in enumerate(table, start=1):
            if row.seq != idx:
                raise ValueError(f"{name}序号不连续：{row.seq} != {idx}")
            # 允许 ±0.02 m 容差以兼容指导书原表小数修约尾差
            if abs((row.p20_existing_m - row.p20_design_m) - row.p20_drop_m) > 0.021:
                raise ValueError(f"{name} P=20% 降幅不闭合：{row.station}")
            if abs((row.p10_existing_m - row.p10_design_m) - row.p10_drop_m) > 0.021:
                raise ValueError(f"{name} P=10% 降幅不闭合：{row.station}")


def _validate_flood_methods() -> dict[str, float]:
    methods = HYDROLOGY_DATA["design_flood_table_4"]
    if len(methods) != 2:
        raise ValueError("表4设计洪水方法数量应为 2")
    m1, m2 = methods[0], methods[1]
    if not m2.adopted or m2.method_name != "推理公式法":
        raise ValueError("必须采纳方法②推理公式法作为设计洪水主口径")

    diff_p20_pct = round(abs(m1.p20_q_m3s - m2.p20_q_m3s) / max(m1.p20_q_m3s, m2.p20_q_m3s) * 100.0, 2)
    diff_p10_pct = round(abs(m1.p10_q_m3s - m2.p10_q_m3s) / max(m1.p10_q_m3s, m2.p10_q_m3s) * 100.0, 2)
    if diff_p20_pct >= 20.0 or diff_p10_pct >= 20.0:
        raise ValueError(f"两种洪水计算方法差值超20%：P20={diff_p20_pct}%, P10={diff_p10_pct}%")

    return {
        "adopted_p20_m3s": m2.p20_q_m3s,
        "adopted_p10_m3s": m2.p10_q_m3s,
        "calc_diff_p20_pct": diff_p20_pct,
        "calc_diff_p10_pct": diff_p10_pct,
    }


def _validate_budget_totals() -> dict[str, float]:
    items: tuple[BudgetItem, ...] = BUDGET_TABLE["items"]
    p4_detail_sum = round(sum(i.total_wan for i in items if i.part_code == "P4" and not i.is_subtotal), 2)
    p5_detail_sum = round(sum(i.total_wan for i in items if i.part_code == "P5" and not i.is_subtotal), 2)
    spec_detail_sum = round(sum(i.total_wan for i in items if i.part_code == "SPEC" and not i.is_subtotal), 2)

    p1_sub = next(i.total_wan for i in items if i.part_code == "P1" and i.is_subtotal)
    p4_sub = next(i.total_wan for i in items if i.part_code == "P4" and i.is_subtotal)
    p5_sub = next(i.total_wan for i in items if i.part_code == "P5" and i.is_subtotal)
    p1_to_p5 = next(i.total_wan for i in items if i.part_code == "SUB")
    reserve = next(i.total_wan for i in items if i.part_code == "RES")
    main_tot = next(i.total_wan for i in items if i.part_code == "MAIN")
    spec_sub = next(i.total_wan for i in items if i.part_code == "SPEC" and i.is_subtotal)
    grand_tot = next(i.total_wan for i in items if i.part_code == "TOTAL")

    if abs(p4_detail_sum - p4_sub) > 1e-6:
        raise ValueError(f"第四部分临时工程明细加和异常：{p4_detail_sum} != {p4_sub}")
    if abs(p5_detail_sum - p5_sub) > 0.011:
        raise ValueError(f"第五部分独立费用尾差超出允许范围：{p5_detail_sum} vs {p5_sub}")
    if abs(spec_detail_sum - spec_sub) > 1e-6:
        raise ValueError(f"专项工程明细加和异常：{spec_detail_sum} != {spec_sub}")
    if abs((p1_sub + p4_sub + p5_sub) - p1_to_p5) > 0.011:
        raise ValueError(f"一至五部分合计尾差超出允许范围：{p1_sub}+{p4_sub}+{p5_sub} vs {p1_to_p5}")
    if abs((p1_to_p5 + reserve) - main_tot) > 1e-6:
        raise ValueError(f"主体工程合计不闭合：{p1_to_p5} + {reserve} != {main_tot}")
    if abs((main_tot + spec_sub) - grand_tot) > 1e-6 or abs(grand_tot - 838.19) > 1e-6:
        raise ValueError(f"工程总投资不闭合：{main_tot} + {spec_sub} != {grand_tot} (期望 838.19)")

    return {
        "part1_wan": p1_sub,
        "part4_wan": p4_sub,
        "part5_wan": p5_sub,
        "p1_to_p5_wan": p1_to_p5,
        "reserve_wan": reserve,
        "main_wan": main_tot,
        "special_wan": spec_sub,
        "grand_total_wan": grand_tot,
    }


def _validate_geology_survey_schedule_refs() -> None:
    drilling_sum = round(sum(b.depth_m for b in GEOLOGY_DATA["boreholes_table_1_2"]), 2)
    if abs(drilling_sum - GEOLOGY_DATA["total_drilling_m"]) > 1e-6:
        raise ValueError(f"钻孔总进尺不闭合：{drilling_sum} != {GEOLOGY_DATA['total_drilling_m']}")
    if len(SURVEY_CONTROL_POINTS["control_points"]) != 5:
        raise ValueError("测量控制点数量应为 5（T9～T13）")
    for task in GANTT_SCHEDULE:
        if not (1 <= task.start_week <= task.end_week <= PROJECT_META["design_weeks"]):
            raise ValueError(f"甘特图周次越界：{task.task}")
    if len(DISCREPANCIES) != 7:
        raise ValueError(f"跨文件差异台账应为 7 条，实际 {len(DISCREPANCIES)}")
    if len(TEAM_INTERFACES) != 6:
        raise ValueError(f"队友接口映射应为 6 人，实际 {len(TEAM_INTERFACES)}")
    if len(REFERENCES) < 15:
        raise ValueError(f"参考文献应不少于 15 条，实际 {len(REFERENCES)}")
