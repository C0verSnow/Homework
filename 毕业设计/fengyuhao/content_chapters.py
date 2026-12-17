"""黄场坑治理工程初步设计报告 12 章结构化正文与表格内容生成模块。

以冯宇浩（24水工4班，项目组长，学号 2413100114）为主笔：
- 第 1 章（综合说明）、第 4 章（工程任务和规模）、第 12 章（结论与建议）按主责深度精写；
- 第 2、3、5、6、7、8、9、10、11 章基于单一数据源 `project_data.py` 原始资料构建完整自洽基准稿，
  支持 `mode="group"`（小组统稿版）与 `mode="personal"`（冯宇浩第一人称统筹视角个人独立版）差异化输出；
- 凡涉及 6 名队友尚未定稿的定量计算结果，均显式标注 `[待队友定稿核对：...]`，绝不虚构验算数值。

开源借鉴与设计参考：
- python-openxml/python-docx: https://github.com/python-openxml/python-docx (MIT)
- Gostyan/docx-skill-4-cn-paper: https://github.com/Gostyan/docx-skill-4-cn-paper (MIT)
- zxyasfas/paper_format_agent: https://github.com/zxyasfas/paper_format_agent (MIT)
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Sequence, Union

try:
    from project_data import (
        BUDGET_TABLE,
        CHARACTERISTICS_SECTIONS,
        DISCREPANCIES,
        DREDGING_SCHEME_META,
        DREDGING_TABLE_1,
        GEOLOGY_DATA,
        HYDROLOGY_DATA,
        PROJECT_META,
        REVETMENT_TABLE_2,
        STUDENT_INFO,
        SURVEY_CONTROL_POINTS,
        TEAM_INTERFACES,
    )
except ImportError:
    from .project_data import (
        BUDGET_TABLE,
        CHARACTERISTICS_SECTIONS,
        DISCREPANCIES,
        DREDGING_SCHEME_META,
        DREDGING_TABLE_1,
        GEOLOGY_DATA,
        HYDROLOGY_DATA,
        PROJECT_META,
        REVETMENT_TABLE_2,
        STUDENT_INFO,
        SURVEY_CONTROL_POINTS,
        TEAM_INTERFACES,
    )


@dataclass(frozen=True)
class ParagraphBlock:
    text: str
    indent_chars: int = 2
    bold_prefix: str | None = None


@dataclass(frozen=True)
class FormulaBlock:
    formula_text: str
    formula_no: str


@dataclass(frozen=True)
class TableBlock:
    caption: str
    headers: tuple[str, ...]
    rows: tuple[tuple[str, ...], ...]
    col_widths_cm: tuple[float, ...]
    right_align_cols: tuple[int, ...] = ()
    center_align_cols: tuple[int, ...] = (0,)
    note: str = ""


@dataclass(frozen=True)
class FigureBlock:
    image_key: str
    caption: str
    width_cm: float = 13.6
    placeholder_note: str = ""


ContentBlock = Union[ParagraphBlock, FormulaBlock, TableBlock, FigureBlock]


@dataclass(frozen=True)
class SubsectionSpec:
    title: str
    blocks: tuple[ContentBlock, ...]


@dataclass(frozen=True)
class SectionSpec:
    title: str
    blocks: tuple[ContentBlock, ...]
    subsections: tuple[SubsectionSpec, ...] = ()


@dataclass(frozen=True)
class ChapterSpec:
    chapter_no: int
    title: str
    owner: str
    dropin_filename: str | None
    sections: tuple[SectionSpec, ...]


def build_abstract(mode: str = "personal") -> tuple[str, tuple[str, ...]]:
    """生成严格控制在 500 字以内的中文摘要与 5 个规范关键词。"""
    m = PROJECT_META
    h = HYDROLOGY_DATA
    ws = h["waterline_summary"]
    ds = DREDGING_SCHEME_META
    m2 = h["design_flood_table_4"][1]
    b_map = _budget_by_code()

    if mode == "group":
        lead = (
            f"本报告为{STUDENT_INFO.class_name}毕业设计7人小组共同编制的"
            f"《{m['report_title']}》（小组统稿排版终版），针对{m['location']}黄场坑河道"
            f"淤积阻水与土质岸坡冲刷崩塌问题开展系统初步设计。"
        )
    else:
        lead = (
            f"针对{m['location']}黄场坑河道淤积、卡口阻水与岸坡崩塌问题，"
            f"本人作为{STUDENT_INFO.class_name}组长主责总体统筹、工程任务规模、结论建议及统稿，"
            f"并独立综述各专业成果，编制《{m['report_title']}》。"
        )

    abstract = (
        f"{lead}工程保护人口{m['protected_population_wan']}万人、耕地{m['protected_farmland_wan_mu']}万亩，"
        f"核定为{m['engineering_grade']}工程，各建筑物均为5级；HCK0+700右岸村庄段按5年一遇（P=20%）设防，"
        f"农田区不设防。水文采纳方法②推理公式法（P=20%洪峰{m2.p20_q_m3s} m³/s、P=10%洪峰{m2.p10_q_m3s} m³/s）；"
        f"原表6/表7参考口径下，漫滩水面线P=20%均降{ws['floodplain_p20_avg_drop_m']:.2f} m（0+700村庄段设计水位"
        f"{ws['village_floodplain_p20_design_m']:.2f} m低于房屋{ws['village_house_ground_min_m']:.2f}～"
        f"{ws['village_house_ground_max_m']:.2f} m），归槽P=20%最大降幅{ws['channel_p20_max_drop_m']:.2f} m"
        f"（P=10%最大{ws['channel_p10_max_drop_m']:.2f} m）。工程治理河长{m['governed_length_km']} km，"
        f"采用罗焕恒{ds['nominal_spacing_m']} m间距（{ds['section_count']}断面，中间桩号取10的整数倍）、"
        f"清疏{m['dredging_depth_range_m']}新方案（河底{ds['start_design_bed_m']:.2f}～{ds['end_design_bed_m']:.2f} m、"
        f"均坡{ds['avg_slope_permille']:.2f}‰，加权均深{ds['weighted_avg_depth_m']:.2f} m，起点低于箱涵底板{ds['outlet_culvert_invert_m']:.2f} m"
        f"待复核接顺并更新水面线）；新建护岸{m['revetment_total_km']} km（双层格宾+草皮为主，坡比优先1:1并经稳定验算），"
        f"重建排水涵{m['culvert_rebuild_count']}座、机耕桥{m['bridge_rebuild_count']}座。"
        f"原指导书参考总投资{b_map['TOTAL']:.2f}万元（新方案概算待重算），防洪与生态效益显著。"
    )
    keywords = ("黄场坑治理工程", "推理公式法", "漫滩水面线", "双层格宾护岸", "初步设计报告")
    return abstract, keywords


def build_acknowledgments(mode: str = "personal") -> tuple[str, ...]:
    """生成严格控制在 1 页以内的规范致谢段落。"""
    roster = "、".join(PROJECT_META["team_roster"][1:])
    if mode == "group":
        return (
            f"本毕业设计《{PROJECT_META['report_title']}》是在{STUDENT_INFO.school}{STUDENT_INFO.college}"
            f"指导教师{STUDENT_INFO.advisor_name}老师及校外行业专家的悉心指导下，由{STUDENT_INFO.class_name}毕业设计项目组全体7名成员"
            f"历经{PROJECT_META['design_weeks']}周协同攻关共同完成的。从第一周资料消化、口径冻结，到各专业"
            f"水文地质复核、13断面清疏与优先1:1护岸结构选型、横断面制图算量、岸坡稳定验算、施工组织与投资概算编制，再到最终"
            f"交叉互审与规范统稿，指导教师在规范条文把握、原始资料差异核查与工程实践经验方面给予了耐心指点，"
            f"在此谨向全体指导教师和评审专家致以最诚挚的谢意。",
            f"同时，感谢项目组全体成员（{STUDENT_INFO.name}、{roster}）在六周设计周期中的密切配合与互相校核。"
            f"面对跨文件高程、护岸分段、新方案接顺与概算尾差等细节问题，全组坚持以规范与实测资料为依据反复比对校验，"
            f"共同保障了全套成果的工程严谨性。感谢学院提供的完整地勘、测量、规范与参考案例资料，使我们得以"
            f"在毕业前完成一次贴近真实中小河流治理工程全过程的系统训练。",
            "由于工程实践经验仍显有限，且部分队友专业定稿计算书尚待进一步联动更新，报告中难免存在疏漏与不足，"
            "恳请各位老师与专家批评指正。",
        )

    return (
        f"时光荏苒，在{STUDENT_INFO.school}{STUDENT_INFO.college}学习{STUDENT_INFO.major}专业的这段宝贵岁月"
        f"即将画上句号。本毕业设计《{PROJECT_META['report_title']}》的顺利完成，首先衷心感谢学院各位专业教师"
        f"与毕业设计指导教师{STUDENT_INFO.advisor_name}老师的悉心教诲。在为期{PROJECT_META['design_weeks']}周的设计与报告编制过程中，"
        f"老师不仅为我们提供了详实的黄场坑地勘、测量及参考工程资料，更在工程等级判定、推理公式法与漫滩水面线"
        f"口径把控、按规范自主设计红线以及学院学术排版规范上给予了细致入微的指导，使我真正体会到水利工程初步设计"
        f"“口径统一、依据充分、图文闭合”的职业精神。",
        f"作为本毕业设计7人小组的项目组长，我由衷感谢同组队友{roster}六位同学的并肩协作。在统筹工程特性基准、"
        f"梳理跨文件{len(DISCREPANCIES)}处数据差异以及编制第1、4、12章和全报告统稿框架的过程中，与各位队友围绕"
        f"新13断面清疏方案、优先1:1护岸边坡稳定、堤基管涌防治、施工导流与参考838.19万元投资概算开展的反复研讨，"
        f"极大地拓宽了我的跨专业工程视野。",
        "最后，感谢家人与挚友一直以来在学业和生活上的理解与支持。受限于个人实践阅历，本报告仍有诸多可进一步"
        "深化完善之处，敬请各位答辩老师批评指正，我将在今后的水利工程实践中继续虚心学习、脚踏实地、精益求精。",
    )


def build_all_chapters(mode: str = "personal") -> tuple[ChapterSpec, ...]:
    """构建完整的 12 章初步设计报告结构化数据。"""
    return (
        _build_chapter_1(mode),
        _build_chapter_2(mode),
        _build_chapter_3(mode),
        _build_chapter_4(mode),
        _build_chapter_5(mode),
        _build_chapter_6(mode),
        _build_chapter_7(mode),
        _build_chapter_8(mode),
        _build_chapter_9(mode),
        _build_chapter_10(mode),
        _build_chapter_11(mode),
        _build_chapter_12(mode),
    )


def build_core_chapters(mode: str = "shared") -> tuple[ChapterSpec, ...]:
    """构建冯宇浩主责的第 1、4、12 章交付结构。"""
    return (
        _build_chapter_1(mode),
        _build_chapter_4(mode),
        _build_chapter_12(mode),
    )


def estimate_cjk_chars(chapters: Sequence[ChapterSpec]) -> int:
    """估算结构化章节正文的汉字数（含标题与段落，不含表格数据单元格）。"""
    total = 0
    for ch in chapters:
        total += _count_cjk(ch.title)
        for sec in ch.sections:
            total += _count_cjk(sec.title)
            total += _count_blocks_cjk(sec.blocks)
            for sub in sec.subsections:
                total += _count_cjk(sub.title)
                total += _count_blocks_cjk(sub.blocks)
    return total


def _build_chapter_1(mode: str) -> ChapterSpec:
    m = PROJECT_META
    h = HYDROLOGY_DATA
    g = GEOLOGY_DATA
    ws = h["waterline_summary"]
    ds = DREDGING_SCHEME_META
    m1, m2 = h["design_flood_table_4"]
    b_map = _budget_by_code()

    coord_note = (
        f"作为项目组长，本人在第1周即牵头梳理指导书、地勘报告与测量报告的全部控制指标，建立全组统一口径基准，"
        f"确保本报告第1章至第12章及全部附表、附图在治理长度、护岸分段、水文流量和投资概算上实现零矛盾闭合。"
        if mode == "personal"
        else f"本项目组由{STUDENT_INFO.class_name}7名成员组成，由{m['leader_name']}担任项目组长统筹进度、"
        f"工程特性基准与终稿排版，各专业成员按分工承担水文地质、护岸布置、横断面算量、稳定验算、施工组织与投资概算任务。"
    )

    sec_1_1 = SectionSpec(
        "1.1 绪言与编制依据",
        (
            ParagraphBlock(
                f"{m['project_name']}位于{m['location']}。城郊街道地处从化区中部，东邻温泉镇，南接街口街道，"
                f"西连鳌头镇，北与清远市接壤，行政区域总面积{m['subdistrict_area_km2']:.0f} km²，"
                f"下辖10个社区与24个行政村。街道地形以低丘台地及冲积平原为主，西北多山、东南平坦，"
                f"地势总体自西北向东南倾斜。截至2022年，城郊街道常住人口{m['subdistrict_resident_pop_2022_wan']:.2f}万人、"
                f"户籍人口{m['subdistrict_hukou_pop_2022_wan']:.2f}万人，农业种植与乡村人居活动高度依赖沿河水系。"
            ),
            ParagraphBlock(
                f"黄场坑为{m['receiving_river']}上游支流，属典型的亚热带季风区山区性小河流，流域内暴雨强度大且时空集中，"
                f"洪水呈现“峰大流急、暴涨暴落”的显著特征。由于历史原因，治理河段长期处于天然无系统整治状态，"
                f"河床泥沙淤积严重，局部滩槽杂草灌木丛生，加之现状部分跨河机耕桥（尤以桥3最为突出）过水净宽与净空严重不足，"
                f"汛期极易产生卡口壅水；同时天然素填土及细砂岸坡抗冲能力薄弱，冲刷掏空与局部崩岸频发，直接威胁沿岸村庄"
                f"与农田灌排安全，也制约了乡村振兴战略下“生态宜居、治理有效”的乡村水环境建设。"
            ),
            ParagraphBlock(
                f"本初步设计报告严格依据《水利水电工程初步设计报告编制规程》（SL/T 619—2021）、"
                f"《堤防工程设计规范》（GB 50286—2013）、《防洪标准》（GB 50201—2014）、"
                f"《水利水电工程等级划分及洪水标准》（SL 252—2017）、《广东省中小河流治理工程设计指南（最新版，2019年9月）》"
                f"以及《{m['budget_standard']}》等现行国家、行业及地方规范编制，并充分依托{g['survey_unit']}"
                f"于{g['report_date']}提交的《地质勘察报告》和{SURVEY_CONTROL_POINTS['report_date']}提交的《地形测量报告》。{coord_note}"
            ),
            ParagraphBlock(
                f"本工程治理范围覆盖城郊街道典型农田灌排与村庄汇流片区，长期受制于河道淤堵和桥涵卡口约束，每逢汛期强降雨"
                f"易出现河水漫溢冲毁田埂及农作物受淹现象。本初步设计在充分吸纳同区已实施的从化区吕田镇三村村委段整治工程"
                f"成熟经验基础上，坚持“安全优先、生态柔性、经济集约、因地制宜”的治理理念，严格执行核心设计红线："
                f"{m['design_redline_note']}。将防洪排涝安全提升与农村水生态修复、人居环境改善有机融合，"
                f"力求形成可落地、易管护、经得起汛期检验的中小型山区河道综合整治示范方案。"
            ),
            FigureBlock(
                image_key="location_map_png",
                caption="图1.1  从化区城郊街黄场坑治理工程地理位置示意图",
                width_cm=13.8,
                placeholder_note="[工程地理位置图：由 build_maps.py 基于高清卫星底图、实测CAD弯曲河道轴线（376顶点）及T9～T13控制点自动生成后嵌入]",
            ),
        ),
    )

    sec_1_2 = SectionSpec(
        "1.2 水文与工程地质概要",
        (
            ParagraphBlock(
                f"工程区属亚热带季风气候，{h['climate']}。治理段起点HCK0+000距离黄场坑汇入{m['receiving_river']}河口"
                f"{h['outlet_culvert']['distance_to_baigang_m']:.2f} m，紧邻起点下游设有一座宽"
                f"{h['outlet_culvert']['width_m']:.2f} m、高{h['outlet_culvert']['height_m']:.2f} m、顺水流长"
                f"{h['outlet_culvert']['length_m']:.2f} m的现状箱涵（涵洞1）。以《广州市从化区2021年度河湖管理范围划定成果报告》"
                f"给定的{m['receiving_river']}汇入口水位（P=20%为{h['starting_levels_table_3'][0].p20_level_m:.2f} m、"
                f"P=10%为{h['starting_levels_table_3'][0].p10_level_m:.2f} m）为下游边界，经箱涵宽顶堰公式推算得"
                f"整治起点0+000起推水位分别为{h['starting_levels_table_3'][2].p20_level_m:.2f} m（P=20%）与"
                f"{h['starting_levels_table_3'][2].p10_level_m:.2f} m（P=10%）。"
            ),
            ParagraphBlock(
                f"设计洪水计算同步运用了方法①{m1.method_name}与方法②{m2.method_name}进行双向校核："
                f"{m1.method_name}得P=20%洪峰{m1.p20_q_m3s:.1f} m³/s、P=10%洪峰{m1.p10_q_m3s:.1f} m³/s；"
                f"{m2.method_name}得P=20%洪峰{m2.p20_q_m3s:.1f} m³/s、P=10%洪峰{m2.p10_q_m3s:.1f} m³/s，"
                f"两法差值仅为{h['design_flood_printed_diff_pct']['p20']:.2f}%与"
                f"{h['design_flood_printed_diff_pct']['p10']:.2f}%，远小于20%规范控制上限。"
                f"鉴于黄场坑属地形参数变化较大的山区小型工程，本次设计明确采纳{m['flood_method_adopted']}成果。"
                f"治理后河道综合糙率由{h['roughness_before']:.3f}降至{h['roughness_after']:.3f}。在指导书原表6/表7参考口径下，"
                f"按更贴合实际地形的漫滩水面线（工况②），P=20%沿程水位平均下降{ws['floodplain_p20_avg_drop_m']:.2f} m"
                f"（最大降幅{ws['floodplain_p20_max_drop_m']:.2f} m）；归槽对照工况（表6）P=20%平均下降"
                f"{ws['channel_p20_avg_drop_m']:.2f} m（最大降幅{ws['channel_p20_max_drop_m']:.2f} m）、P=10%平均下降"
                f"{ws['channel_p10_avg_drop_m']:.2f} m（最大降幅{ws['channel_p10_max_drop_m']:.2f} m），行洪改善效果显著。"
                f"需要特别提示：切换罗焕恒13断面新方案后，起点设计河底高程{ds['start_design_bed_m']:.2f} m低于下游箱涵（涵洞1）"
                f"进口底板高程{ds['outlet_culvert_invert_m']:.2f} m，原参考水面线不可直接套用，待罗焕恒复核接顺方案并更新水面线。"
            ),
            ParagraphBlock(
                f"测绘采用{SURVEY_CONTROL_POINTS['coordinate_system']}及{SURVEY_CONTROL_POINTS['elevation_datum']}，"
                f"完成1:500数字化地形图{SURVEY_CONTROL_POINTS['map_scale']}。地质勘察共布设钻孔{g['borehole_count']}个"
                f"（ZK1～ZK6），总进尺{g['total_drilling_m']:.2f} m，标准贯入试验{g['total_spt_count']}次（ZK5按地勘原表1-2为空白）。"
                f"揭露地层自上而下依次为①-1素填土、②-1细砂、②-2粉质黏土、②-3粗砂、③残积砂质黏土及下伏④全～强风化花岗岩。"
                f"护岸主要持力层为②-1细砂（承载力特征值120～130 kPa，中等透水，渗透变形属管涌型，划为C类堤基，"
                f"基底摩擦系数通用/护岸取0.45、排水涵专项取0.40），仅HCK1+070～HCK1+220段坐落于③残积砂质黏土"
                f"（承载力特征值220～240 kPa，弱透水，划为B类堤基）。地勘表3-13参数建议值作为设计重要参考依据，须结合规范与工况综合复核选用。"
                f"工程区地震动峰值加速度{g['seismic']['pga_g']:.2f}g，相应基本烈度{g['seismic']['basic_intensity']}，"
                f"{g['seismic']['liquefaction']}，{g['seismic']['design_requirement']}。"
            ),
        ),
    )

    sec_1_3 = SectionSpec(
        "1.3 工程任务、规模与总体布置",
        (
            ParagraphBlock(
                f"本工程以“提高河道行洪排涝能力、稳定岸坡防冲刷”为首要任务，兼顾改善农村水生态环境与提升乡村人居品质。"
                f"工程直接保护人口{m['protected_population_wan']}万人、耕地{m['protected_farmland_wan_mu']}万亩，"
                f"依据SL 252—2017判定为{m['engineering_grade']}工程，{m['building_level']}。"
                f"结合沿线地形及保护对象分布，采取分区差异化防洪标准：{m['flood_standard_village']}；{m['flood_standard_farmland']}。"
            ),
            ParagraphBlock(
                f"本次治理范围起于HCK0+000、止于HCK2+313，共计治理及全段清淤疏浚河长{m['governed_length_km']:.3f} km，"
                f"全面切换采用罗焕恒{ds['nominal_spacing_m']} m间距（{ds['section_count']}个断面，除起终点外中间桩号统一取10的整数倍且不带小数）、"
                f"清疏深度{m['dredging_depth_range_m']}新方案，起点设计河底高程{ds['start_design_bed_m']:.2f} m、"
                f"终点设计河底高程{ds['end_design_bed_m']:.2f} m、全段平均纵坡约{ds['avg_slope_permille']:.2f}‰"
                f"（正式采用{ds['source_label']}，按地勘第5章分段淤积中值确定：下游/上游0.85 m、中游1.25 m，全长加权均深{ds['weighted_avg_depth_m']:.2f} m）。新建生态与结构护岸总长{m['revetment_total_km']:.3f} km"
                f"（其中左岸{m['revetment_left_m']:.0f} m、右岸{m['revetment_right_m']:.0f} m），主推方案为"
                f"{m['gabion_spec']}（共{m['revetment_gabion_m']:.0f} m，占82.43%），局部生态过渡段设仿木桩护岸"
                f"{m['revetment_imitation_pile_m']:.0f} m（占6.08%，坡比优先1:1并经稳定验算），右岸K1+187～K1+702陡窄受限段设埋石砼挡墙"
                f"{m['revetment_rubble_concrete_m']:.0f} m（占11.49%）。全河永久坡式护岸按老师要求优先采用1:1边坡坡比设计，"
                f"并必须通过岸坡稳定计算，确保稳定系数满足规范要求（局部细砂高边坡若验算不达标再按计算调缓或加固）。"
                f"同步重建穿堤排水涵{m['culvert_rebuild_count']}座，拆除重建严重阻水的{m['bridge_rebuild_name']}"
                f"（由现状{m['bridge_rebuild_old_size']}拓宽抬高至{m['bridge_rebuild_new_size']}），彻底消除中游卡口壅水瓶颈。"
            ),
        ),
    )

    sec_1_4 = SectionSpec(
        "1.4 施工组织、环水保、工程管理与投资概算概要",
        (
            ParagraphBlock(
                f"针对黄场坑山区性小河流枯汛分明的水文特征，主体清淤、基础换填与护岸施工拟优先安排在枯水期分段实施，"
                f"采用装土草袋围堰挡水及基坑明排导流，弃土外运距离按{g['borrow_materials']['spoil_haul_distance_km']:.0f} km控制，"
                f"填筑土料优先利用合格开挖料，不足部分由西南侧荒地低丘土料场（运距5～8 km、储量约10万m³）补充，"
                f"块石与砂碎石由城关建材市场外购（运距10～15 km）。施工期严格落实基坑废水沉淀回用、裸土苫盖洒水抑尘、"
                f"低噪声时段作业及表土剥离恢复等环保与水土保持措施，工程完工后依托城郊街道既有水利管护机构并结合河长制实施长效运维。"
            ),
            ParagraphBlock(
                f"投资概算统一执行{BUDGET_TABLE['standard']}及{BUDGET_TABLE['price_level_date']}。"
                f"指导书参考总投资{b_map['TOTAL']:.2f}万元：其中主体工程投资{b_map['MAIN']:.2f}万元（含第一部分建筑工程"
                f"{b_map['P1']:.2f}万元、第四部分施工临时工程{b_map['P4']:.2f}万元、第五部分独立费用{b_map['P5']:.2f}万元、"
                f"基本预备费{b_map['RES']:.2f}万元）；专项工程投资{b_map['SPEC']:.2f}万元（含建设征地与占地投资"
                f"{b_map['SPEC_LAND']:.2f}万元、水土保持工程投资{b_map['SPEC_SWC']:.2f}万元）。"
                f"需要说明，{m['budget_reference_note']}。经复核，工程防洪减灾与乡村振兴综合效益突出，技术经济合理可行。"
            ),
            ParagraphBlock(
                f"从社会与生态综合效益来看，工程建成后可将HCK0+700村庄段防洪标准稳定提升至5年一遇，显著减轻0.25万亩耕地及"
                f"1.1万沿线群众的洪涝风险；同时通过4.507 km生态护岸与全河段清淤疏浚，消除岸坡崩塌与水土流失隐患，"
                f"恢复河岸自然植被廊道与水体自净能力，为城郊街道乡村振兴、农业稳产增收及宜居乡村建设提供坚实的防洪与水生态保障。"
            ),
        ),
    )

    sec_1_5 = SectionSpec(
        "1.5 工程特性表",
        (
            ParagraphBlock(
                "对照《广东省中小河流治理工程设计指南（2019.9）》附录A标准体例，将本工程气象流域、水文水面线、"
                "工程地质、任务规模、主要建筑物、施工组织及投资概算全部核心特征值汇总列入表1.1，作为全组7人各专业"
                "设计与审图核数的唯一基准。"
            ),
            _build_characteristics_table("表1.1  从化区城郊街黄场坑治理工程初步设计特性表"),
        ),
    )

    return ChapterSpec(
        chapter_no=1,
        title="第1章 综合说明",
        owner=STUDENT_INFO.name,
        dropin_filename=None,
        sections=(sec_1_1, sec_1_2, sec_1_3, sec_1_4, sec_1_5),
    )


def _build_chapter_2(mode: str) -> ChapterSpec:
    m = PROJECT_META
    h = HYDROLOGY_DATA
    ws = h["waterline_summary"]
    ds = DREDGING_SCHEME_META
    m1, m2 = h["design_flood_table_4"]
    oc = h["outlet_culvert"]
    iface = TEAM_INTERFACES[0]

    intro_extra = (
        f"本人在统筹校核本章节时，重点复核了指导书表3～表7的水位连续性与两种设计洪水方法的差值闭环，"
        f"并确认了“{m['receiving_river']}”水系名称统一及表7首行起推水位附注口径。"
        if mode == "personal"
        else f"本章由水文地质专业负责人{iface.member_name}主责编制，冯宇浩统筹核验核心口径；"
        f"在队友最终定稿合流前，基于指导书附件4全部实测与电算成果形成完整基准章节。"
    )

    t3_rows = tuple(
        (r.location, r.station, f"{r.p20_level_m:.2f}", f"{r.p10_level_m:.2f}", r.note)
        for r in h["starting_levels_table_3"]
    )
    t4_rows = tuple(
        (
            f"方法{r.method_no}",
            r.method_name,
            f"{r.p20_q_m3s:.1f}",
            f"{r.p10_q_m3s:.1f}",
            "采用（主口径）" if r.adopted else "校验对照",
            r.basis,
        )
        for r in h["design_flood_table_4"]
    )
    t5_rows = tuple(
        (
            b.name,
            b.station,
            f"{b.flow_length_m:.2f}",
            f"{b.width_m:.2f}",
            "—" if b.top_elev_m is None else f"{b.top_elev_m:.2f}",
            f"{b.bottom_elev_m:.2f}",
            "—" if b.p20_existing_m is None else f"{b.p20_existing_m:.2f}",
            "—" if b.p20_design_m is None else f"{b.p20_design_m:.2f}",
            b.action,
        )
        for b in h["bridges_table_5"]
    )

    sec_2_1 = SectionSpec(
        "2.1 流域水系与气象特征",
        (
            ParagraphBlock(
                f"黄场坑发源于城郊街道北部低丘地带，总体自北向南蜿蜒流经农田、果林与沿线自然村落，"
                f"于整治起点下游{oc['distance_to_baigang_m']:.2f} m处汇入{m['receiving_river']}。"
                f"治理段长{m['governed_length_km']:.3f} km，现状河底高程由上游{DREDGING_TABLE_1[-1].existing_bed_m:.2f} m"
                f"降至下游{DREDGING_TABLE_1[0].existing_bed_m:.2f} m，平均河底坡降约为{h['river_slope_permille']:.2f}‰；"
                f"切换罗焕恒200 m间距（13个断面，除起终点外中间桩号取10的整数倍）、清疏深度{m['dredging_depth_range_m']}新方案后，"
                f"起点设计河底高程为{ds['start_design_bed_m']:.2f} m、终点为{ds['end_design_bed_m']:.2f} m、平均纵坡约"
                f"{ds['avg_slope_permille']:.2f}‰（正式采用{ds['source_label']}，全长加权均深{ds['weighted_avg_depth_m']:.2f} m）。"
                f"流域属亚热带季风气候，{h['climate']}，前汛期（4～6月）多锋面低槽暴雨，后汛期（7～9月）受热带气旋降水影响显著，"
                f"短历时强降雨易引发山区性小河道快速汇流涨水。{intro_extra}"
            ),
            ParagraphBlock(
                f"关于流域几何与产汇流分区：{h['watershed_area_note']}；按《广东省暴雨径流查算图表使用手册》，"
                f"{h['runoff_zone']}；{h['unit_hydrograph_type']}。由于治理河段无长系列实测水文站流量资料，"
                f"设计暴雨按《使用手册》（1991）与《广东省暴雨参数等值线图》（2003）查算推求（即查算图表法），"
                f"再经由产汇流计算推求不同频率设计洪峰流量。"
            ),
            ParagraphBlock(
                f"施工期分期设计洪水方面，从化地区汛期（4～9月）降水量约占全年的84%，其中5～6月“龙舟水”暴雨最为集中，"
                f"而10月至次年3月为枯水期，降雨稀少、河道基流水深浅、流量小。本工程属于山区性小河道，洪水来势迅猛且历时短暂，"
                f"因此在施工组织设计中严格安排清淤、基础换填、双层格宾护脚及桥涵下部结构在枯水期施工，利用低水位条件显著"
                f"降低施工导流围堰标准与临时工程造价[待罗焕恒定稿核对：补充枯水期分期设计洪水流量核验值]。"
            ),
        ),
    )

    sec_2_2 = SectionSpec(
        "2.2 设计洪水计算与推理公式法采纳论证",
        (
            ParagraphBlock(
                f"根据广东省水利厅中小河流设计洪水计算要求，对集水面积小于500 km²的流域需同步采用"
                f"方法①{m1.method_name}与方法②{m2.method_name}分别推求设计洪峰流量Qm，结合下垫面地形与植被条件合理"
                f"调整滞时m1与汇流参数m，确保两种方法所得洪峰差值（以大者为分母）不超过20%。"
                f"综合单位线法以广东省综合单位线Ⅱ号无因次单位线推求地表径流过程；推理公式法通过暴雨力Sp与干流汇流时间τ"
                f"联立电算迭代求解洪峰流量，其基本关系式表达如下："
            ),
            FormulaBlock("Qm = 0.278 × (Sp / τ^n - μ) × F", "2-1"),
            ParagraphBlock(
                f"式中：Qm为设计洪峰流量（m³/s）；Sp为相应频率P的暴雨力；τ为从分水岭至工程断面的干流汇流时间（h）；"
                f"n为暴雨递减指数；μ为流域平均损失率；F为集雨面积（km²）。两种方法计算成果汇总见表2.1。"
                f"由表可见，P=20%与P=10%两法差值分别为{h['design_flood_printed_diff_pct']['p20']:.2f}%与"
                f"{h['design_flood_printed_diff_pct']['p10']:.2f}%，一致性极佳。鉴于黄场坑流域面积小、地形坡降变化较显著，"
                f"依据指导书4.4.3节规定“地形参数变化较大的山区小型工程宜采用推理公式法”，本次设计正式采纳方法②推理公式法成果："
                f"P=20%设计洪峰流量{m2.p20_q_m3s:.1f} m³/s，P=10%设计洪峰流量{m2.p10_q_m3s:.1f} m³/s。"
            ),
            TableBlock(
                caption="表2.1  黄场坑治理工程设计洪水计算成果对比表（指导书表4）",
                headers=("编号", "计算方法", "P=20%(m³/s)", "P=10%(m³/s)", "采用口径", "依据与说明"),
                rows=t4_rows,
                col_widths_cm=(1.5, 2.5, 2.0, 2.0, 2.2, 4.46),
                right_align_cols=(2, 3),
                center_align_cols=(0, 4),
                note=f"指导书表4印制两法差值P=20%为{h['design_flood_printed_diff_pct']['p20']:.2f}%、P=10%为{h['design_flood_printed_diff_pct']['p10']:.2f}%（源自原始未修约浮点），均远小于20%规范上限。",
            ),
        ),
    )

    sec_2_3 = SectionSpec(
        "2.3 起推水位、河道糙率与桥梁壅水分析",
        (
            ParagraphBlock(
                f"起推水位是山区中小河道水面线推算的关键下边界条件。依据《广东省中小河流治理工程设计指南》第5.3.6条第3款，"
                f"对已有规划设计成果的河段应经复核后合理选用（对缺乏规划成果的山区河流方可下延并采用谢才公式估算）。"
                f"本项目下游{m['receiving_river']}汇入口已有明确的河湖管理范围划定水位成果，且紧邻治理起点下游存在"
                f"{oc['name']}（宽{oc['width_m']:.2f} m×高{oc['height_m']:.2f} m，上游底高程{oc['upstream_invert_m']:.2f} m，"
                f"下游底高程{oc['downstream_invert_m']:.2f} m，长{oc['length_m']:.2f} m），因此由汇入口水位向上推至箱涵下游后，"
                f"经宽顶堰过流公式推算得整治起点0+000起推水位（见表2.2）。需要重点关注的是，新13断面清疏方案起点HCK0+000"
                f"设计河底高程为{ds['start_design_bed_m']:.2f} m，低于下游箱涵（涵洞1）进口底板高程{oc['upstream_invert_m']:.2f} m"
                f"（低{oc['upstream_invert_m'] - ds['start_design_bed_m']:.2f} m），存在接顺落差，待罗焕恒复核接顺方案并校核边界条件。"
            ),
            TableBlock(
                caption="表2.2  黄场坑整治河段起推水位计算成果表（指导书表3）",
                headers=("断面位置", "桩号", "P=20%水位(m)", "P=10%水位(m)", "推算依据与备注"),
                rows=t3_rows,
                col_widths_cm=(3.2, 2.0, 2.2, 2.2, 5.06),
                right_align_cols=(2, 3),
                center_align_cols=(1,),
                note="指导书原表3误印“白坑水”，全报告统一勘误为“白岗水”。",
            ),
            ParagraphBlock(
                f"现状河床泥沙淤积且滩槽生长高杂草，阻力较大，综合糙率取{h['roughness_before']:.3f}；"
                f"实施全段清淤疏浚与生态格宾草皮护岸后，过流边界顺直平顺，设计糙率取{h['roughness_after']:.3f}。"
                f"对沿线5座跨河桥梁及涵洞3，按明流堰流（宽顶堰公式）与局部顶孔有压流（孔流公式）分别核算归槽壅水，结果见表2.3。"
                f"其中位于K0+679.704处的桥3现状净宽仅2.21 m、净空1.48 m，P=20%现状壅水高达1.19 m（P=10%达1.51 m），"
                f"严重抬高上游村庄段洪水位；拆除重建扩至净宽4.0 m、净空2.0 m后，P=20%设计壅水骤降至0.30 m，消壅效果极为显著。"
            ),
            TableBlock(
                caption="表2.3  黄场坑沿线桥涵几何尺寸及归槽壅水计算成果表（指导书表5）",
                headers=("构筑物", "桩号", "顺流长(m)", "净宽(m)", "顶高程(m)", "底高程(m)", "P20现状壅水", "P20设计壅水", "工程措施"),
                rows=t5_rows,
                col_widths_cm=(1.3, 1.8, 1.2, 1.1, 1.3, 1.3, 1.35, 1.35, 3.96),
                right_align_cols=(2, 3, 4, 5, 6, 7),
                center_align_cols=(0, 1),
                note="桥5与涵洞3间距不足7 m，水力计算中概化为同一壅水构筑物；P=10%工况下桥3壅水由1.51 m降至0.35 m。",
            ),
        ),
    )

    sec_2_4 = SectionSpec(
        "2.4 河道水面线计算方法与归槽/漫滩成果对比",
        (
            ParagraphBlock(
                "河道水面线采用天然河道一维恒定渐变流水流能量方程自下游向上游逐段试算推求，计算公式如下："
            ),
            FormulaBlock("Z2 + α2·v2² / (2g) = Z1 + α1·v1² / (2g) + hf + hj", "2-2"),
            ParagraphBlock(
                f"式中：Z1、Z2及v1、v2分别为下游、上游断面水位（m）与断面平均流速（m/s）；α1、α2为动能修正系数；"
                f"hf为沿程摩阻水头损失（m）；hj为局部水头损失（m）。本次分别计算了工况①归槽水面线（仅在两岸堤顶之间行洪，"
                f"表6）与工况②漫滩水面线（将行洪断面扩展至两岸堤后较高地形，表7）。由于黄场坑沿岸多为低矮农田滩地，"
                f"洪水漫出低矮河槽后在滩地自然滞蓄行洪，因此漫滩水面线更真实反映实际行洪状态。治理前后水面线对比见图2.1："
                f"在指导书原表6/表7参考口径下，漫滩工况P=20%水位均降{ws['floodplain_p20_avg_drop_m']:.2f} m"
                f"（最大降幅{ws['floodplain_p20_max_drop_m']:.2f} m），归槽工况P=20%均降{ws['channel_p20_avg_drop_m']:.2f} m"
                f"（最大降幅{ws['channel_p20_max_drop_m']:.2f} m）、P=10%均降{ws['channel_p10_avg_drop_m']:.2f} m"
                f"（最大降幅{ws['channel_p10_max_drop_m']:.2f} m）。必须明确提示：{ws['applicability_warning']}"
            ),
            FigureBlock(
                image_key="waterline_chart_png",
                caption="图2.1  黄场坑治理前后原参考水面线（表6/表7）与13断面新方案河底纵剖面对比图",
                width_cm=13.8,
                placeholder_note="[治理前后水面线对比图：由 build_maps.py 基于表6/表7参考水面线及13断面新方案河底自动生成后嵌入]",
            ),
        ),
    )

    return ChapterSpec(
        chapter_no=2,
        title="第2章 水文",
        owner=iface.member_name,
        dropin_filename=iface.dropin_docx_filename,
        sections=(sec_2_1, sec_2_2, sec_2_3, sec_2_4),
    )


def _build_chapter_3(mode: str) -> ChapterSpec:
    g = GEOLOGY_DATA
    s = g["seismic"]
    iface = TEAM_INTERFACES[0]

    review_note = (
        f"本人在统稿与跨章一致性审查中，特别核对了地勘报告表1-1与指导书表2在右岸埋石砼长度（441 m vs 518 m）"
        f"以及地勘4.2节与指导书正文在排水涵数量（3座 vs 4座）上的差异，已按指导书统一口径并在本章明确注释。"
        if mode == "personal"
        else f"本章由{iface.member_name}主责整理地勘报告成果，并向陈益铖提供表3-13岩土力学计算参数与B/C类堤基分段。"
    )

    bh_rows = tuple(
        (
            str(b.seq),
            b.code,
            f"{b.depth_m:.2f}",
            f"{b.ground_elev_m:.2f}",
            f"{b.cgcs_x_m:.3f}",
            f"{b.cgcs_y_m:.3f}",
            "" if b.spt_count is None else str(b.spt_count),
        )
        for b in g["boreholes_table_1_2"]
    )
    soil_rows = tuple(
        (
            f"{sl.layer_code}{sl.layer_name}",
            f"{sl.density_g_cm3:.2f}",
            "—" if sl.cohesion_kpa is None else f"{sl.cohesion_kpa:.2f}",
            "—" if sl.friction_deg is None else f"{sl.friction_deg:.2f}",
            "—" if sl.allowable_gradient is None else f"{sl.allowable_gradient:.3f}",
            f"{sl.friction_coeff:.2f}（排水涵0.40）" if sl.special_friction_note else f"{sl.friction_coeff:.2f}",
            f"{sl.permeability_cm_s:.2E}",
            sl.bearing_capacity_kpa,
            sl.seepage_type,
        )
        for sl in g["soil_layers_table_3_13"]
    )

    sec_3_1 = SectionSpec(
        "3.1 区域地质概况与地震动参数",
        (
            ParagraphBlock(
                f"黄场坑治理工程区位于广州市从化区北部低丘台地向冲积平原过渡带，沿线现状地面高程一般为25.0～55.8 m，"
                f"河道宽6.0～12.5 m，呈“S”状弯曲展布。区域构造属从化凹陷带，工程线路覆盖层较厚，勘察范围内未发现"
                f"活动断裂、古河道、岩溶、滑坡体及泥石流等不良地质作用，区域构造基本稳定。{review_note}"
            ),
            ParagraphBlock(
                f"依据《中国地震动参数区划图》（GB 18306—2015），工程区地震动峰值加速度为{s['pga_g']:.2f}g，"
                f"反应谱特征周期为{s['characteristic_period_s']:.2f} s，场地类别划分为{s['site_class']}，"
                f"对应地震基本烈度为{s['basic_intensity']}。地勘综合评价表明{s['liquefaction']}；"
                f"本工程护岸与排水涵均为5级建筑物，依据GB 51247—2018与GB 50286—2013规定，{s['design_requirement']}。"
            ),
        ),
    )

    sec_3_2 = SectionSpec(
        "3.2 勘察工作量、地层岩性与岩土力学参数",
        (
            ParagraphBlock(
                f"{g['survey_unit']}于2023年3月开展初设阶段详细地质勘察，完成1:1000工程地质测绘"
                f"{g['mapping_area_km2']:.3f} km²，布设勘探钻孔{g['borehole_count']}个（ZK1～ZK6，表3.1），"
                f"累计进尺{g['total_drilling_m']:.2f} m，开展标准贯入试验{g['total_spt_count']}次、"
                f"注水试验18 m及原状/扰动土工常规试验20组。工程区地下水为孔隙潜水，勘察期间埋深{g['groundwater_depth_m']}。"
            ),
            TableBlock(
                caption="表3.1  黄场坑治理工程地质勘察钻孔一览表（地勘表1-2）",
                headers=("序号", "孔号", "孔深(m)", "孔口高程(m)", "CGCS2000 X(m)", "CGCS2000 Y(m)", "标贯(次)"),
                rows=bh_rows,
                col_widths_cm=(1.2, 1.5, 1.8, 2.2, 3.1, 3.06, 1.8),
                right_align_cols=(2, 3, 4, 5, 6),
                center_align_cols=(0, 1),
                note=f"6孔累计进尺{g['total_drilling_m']:.2f} m，总标贯仍为{g['total_spt_count']}次；ZK5标贯次数栏按地勘原表1-2处理保持空白（不填0）；坐标为2000国家大地坐标系。",
            ),
            ParagraphBlock(
                "钻探揭露工程区岩土层自上而下分为第四系人工填筑层（①-1素填土）、第四系冲积层（②-1细砂、②-2粉质黏土、"
                "②-3粗砂）、第四系残积层（③残积砂质黏土）及燕山期侵入花岗岩（④-1全风化、④-2强风化花岗岩）。"
                f"各土层物理力学参数建议值（地勘表3-13）汇总于表3.2。{g['param_usage_note']}"
            ),
            TableBlock(
                caption="表3.2  工程区各岩土层物理力学参数建议值表（地勘表3-13）",
                headers=("岩土层", "密度(g/cm³)", "C(kPa)", "φ(°)", "I允", "f", "K(cm/s)", "fak(kPa)", "渗透变形"),
                rows=soil_rows,
                col_widths_cm=(2.2, 1.4, 1.25, 1.1, 1.1, 1.65, 1.86, 1.65, 2.45),
                right_align_cols=(1, 2, 3, 4, 6, 7),
                center_align_cols=(0, 5, 8),
                note="①-1素填土、④-1全风化及④-2强风化花岗岩密度/强度含经验建议值；②-1细砂基底摩擦系数通用/护岸值取0.45（地勘表3-13及3.8.2节），排水涵基底专项值取0.40（地勘4.2节）；表内参数作设计重要参考依据，须结合规范与工况综合复核选用。",
            ),
            ParagraphBlock(
                "按地勘揭示性状，各主要土层工程特性分述如下：①-1素填土属新近人工堆填，成分杂乱、未经碾压压实，具有高至中等"
                "压缩性且均匀性差，严禁作为永久建筑物持力层，基础开挖时应全部清除；②-1细砂呈松散状，分布连续稳定，厚1.8～3.2 m，"
                "虽具备基本承载能力，但渗透系数高达6.57×10⁻³ cm/s且抗冲性能极差，易在渗流作用下产生管涌破坏；②-2粉质黏土与"
                "③残积砂质黏土呈可塑至硬塑状，属流土型弱透水层，力学性能较优，但遇水浸泡易软化导致强度衰减，基坑开挖须及时排水"
                "并严禁超挖扰动。依据地勘报告建议，临时基坑开挖允许边坡按土层分别控制：素填土取1:1.50～1:1.75，细砂取1:2.5～1:3.0，"
                "粉质黏土取1:1.5～1:1.75，确保施工期基坑边坡不发生滑塌。"
            ),
        ),
    )

    sec_3_3 = SectionSpec(
        "3.3 堤基工程地质分类与天然建筑材料评价",
        (
            ParagraphBlock(
                "综合地层结构、承载力、抗渗与抗冲特性，将全河段护岸堤基划分为两类工程地质单元："
                "（1）HCK0+000～HCK1+070段与HCK1+220～HCK2+313段（左右岸）为多层结构，护岸基础坐落于②-1细砂层，"
                "虽承载力特征值（120～130 kPa）满足5级护岸基本承载要求且无软土不均匀沉降隐患，但细砂松散、中等透水、"
                "允许水力坡降仅0.15，抗冲刷及抗管涌性能极差，综合评定为C类堤基，设计必须采取加深护脚埋深、底部换填及"
                "铺设反滤土工布等防冲防渗措施；（2）HCK1+070～HCK1+220段（左右岸）为单层结构，基础坐落于③残积砂质黏土"
                "（fak=220～240 kPa、弱透水），工程地质条件相对较好，评定为B类堤基，但仍须做好表层抗冲防护与基坑排水防软化。"
            ),
            ParagraphBlock(
                f"对于穿堤建筑物，地勘报告4.2节按“新建排水涵3座”评价基础条件（建议坐落于②-1细砂中下部并加深换填防管涌），"
                f"并明确②-1细砂基底摩擦系数在排水涵基底工况下专项取0.40（区别于通用/护岸基底的0.45，结构抗滑验算须分场景严格核用）；"
                f"本项目按指导书统一执行“重建排水涵{PROJECT_META['culvert_rebuild_count']}座”，第4座排水涵同类参照执行。"
                f"天然建筑材料方面：{g['borrow_materials']['earth_borrow']}，各项指标均满足填筑规范；"
                f"{g['borrow_materials']['stone_sand_gravel']}，运输便捷，可充分满足双层格宾填充石料、埋石砼及桥涵混凝土用量需求。"
            ),
        ),
    )

    return ChapterSpec(
        chapter_no=3,
        title="第3章 工程地质",
        owner=iface.member_name,
        dropin_filename=iface.dropin_docx_filename,
        sections=(sec_3_1, sec_3_2, sec_3_3),
    )


def _build_chapter_4(mode: str) -> ChapterSpec:
    m = PROJECT_META
    h = HYDROLOGY_DATA
    ws = h["waterline_summary"]
    ds = DREDGING_SCHEME_META
    m1, m2 = h["design_flood_table_4"]

    dredge_rows = tuple(
        (
            str(d.seq),
            d.station,
            f"{d.existing_bed_m:.2f}",
            f"{d.design_bed_m:.2f}",
            f"{d.dredging_depth_m:.2f}",
            "—" if d.segment_slope_permille is None else f"{d.segment_slope_permille:.2f}",
            d.note,
        )
        for d in DREDGING_TABLE_1
    )
    rev_rows = tuple(
        (
            str(r.seq),
            r.bank,
            r.station_range,
            f"{r.length_m:.0f}",
            r.form_code,
            r.structure_type,
            r.slope_ratio,
        )
        for r in REVETMENT_TABLE_2
    )
    # 选取代表性控制断面（起点、卡口桥1/桥3/村庄段、中游、B类堤基、上游终点）对比归槽与漫滩水面线
    key_indices = (0, 4, 7, 11, 14, 17, 22, 23)
    wl_rows = tuple(
        (
            h["waterline_floodplain_table_7"][i].station,
            f"{h['waterline_floodplain_table_7'][i].p20_existing_m:.2f}",
            f"{h['waterline_floodplain_table_7'][i].p20_design_m:.2f}",
            f"{h['waterline_floodplain_table_7'][i].p20_drop_m:.2f}",
            f"{h['waterline_channel_table_6'][i].p20_existing_m:.2f}",
            f"{h['waterline_channel_table_6'][i].p20_design_m:.2f}",
            f"{h['waterline_channel_table_6'][i].p20_drop_m:.2f}",
            f"{h['waterline_floodplain_table_7'][i].right_bank_m:.2f}",
        )
        for i in key_indices
    )

    sec_4_1 = SectionSpec(
        "4.1 区域经济社会概况与防洪排涝现状问题",
        (
            ParagraphBlock(
                f"黄场坑治理工程位于{m['location']}。城郊街道紧邻从化城区，交通网络发达，区域面积"
                f"{m['subdistrict_area_km2']:.0f} km²，2022年常住人口{m['subdistrict_resident_pop_2022_wan']:.2f}万人、"
                f"户籍人口{m['subdistrict_hukou_pop_2022_wan']:.2f}万人（需要说明的是，地勘与测量报告沿用了2020年末"
                f"6.98万人的历史统计口径，本报告统一采纳指导书给定的最新2022年数据，并与工程直接防护人口"
                f"{m['protected_population_wan']}万人严格区分）。工程沿线土地利用以基本农田、果林及零星分布的自然村落为主，"
                f"是城郊街道落实乡村振兴与农村人居环境整治的重点片区。"
            ),
            ParagraphBlock(
                "通过梳理现场查勘记录、1:500实测地形断面及水文水力计算成果，现状黄场坑河道存在以下四类突出短板：",
                indent_chars=2,
            ),
            ParagraphBlock(
                f"由于长期缺乏系统清淤管护，全长{m['governed_length_km']:.3f} km河段内泥沙淤积、滩槽草木丛生，"
                f"河道综合糙率高达{h['roughness_before']:.3f}，需结合新方案系统清疏{m['dredging_depth_range_m']}以恢复设计过水断面，"
                f"否则汛期行洪排涝将长期受阻。",
                bold_prefix="（1）河床淤积与行洪阻力偏大：",
            ),
            ParagraphBlock(
                f"位于K0+679.704处的现状机耕桥（桥3）净宽仅2.21 m、净空仅1.48 m，与上下游河宽严重不匹配，"
                f"汛期产生孔流顶托，P=20%归槽壅水高达1.19 m（P=10%达1.51 m），直接抬高上游HCK0+700村庄段洪水位。",
                bold_prefix="（2）跨河桥梁卡口阻水突出：",
            ),
            ParagraphBlock(
                "现状两岸绝大部分为天然素填土与松散②-1细砂土坡，未经任何护脚与护坡加固，在山区“峰大流急”洪水"
                "反复淘刷下，凹岸顶冲段与农田临水侧普遍出现冲刷坎与岸坡坍塌，造成耕地流失并危及沿岸机耕路安全。",
                bold_prefix="（3）岸坡抗冲能力差、坍塌频发：",
            ),
            ParagraphBlock(
                "既有4座农田排水涵结构老化、过流不畅或进出口冲刷毁损，遇强降雨时农田内涝积水难以顺畅排入主槽，"
                "同时河岸杂乱无序，水生态环境与乡村风貌亟待系统改善。",
                bold_prefix="（4）穿堤排水设施老化且水生态退化：",
            ),
        ),
    )

    sec_4_2 = SectionSpec(
        "4.2 工程建设的必要性与综合任务",
        (
            ParagraphBlock(
                "实施黄场坑综合治理工程，一是贯彻落实国家乡村振兴战略“产业兴旺、生态宜居、乡风文明、治理有效、"
                "生活富裕”总体要求以及广东省中小河流治理和农村水系综合整治部署的迫切举措；二是消除桥3卡口壅水隐患、"
                "保障HCK0+700村庄段居民生命财产安全及0.25万亩农田果林防洪排涝安全的现实需要；三是通过柔性生态护岸"
                "替代硬质硬化、恢复岸坡植被生境，实现“河畅、水清、岸绿、景美”农村水系长效治理目标的关键工程。"
            ),
            ParagraphBlock(
                "据此确定本工程核心任务：以提高河道行洪排涝能力及稳定两岸河岸抗冲能力为主，兼顾改善农村水生态环境"
                "与人居景观条件。通过全河段清淤疏浚、生态型双层格宾护岸建设、局部陡窄段挡墙支护、卡口机耕桥扩孔重建"
                "及排水涵改造，构建顺畅稳定的山区中小河流防洪减灾体系。"
            ),
            ParagraphBlock(
                "本工程建设亦与上位区域规划及水利发展部署高度衔接：一是契合《广州市流溪河流域综合规划》及从化区农村水系"
                "综合整治“防洪保安全、生态促宜居”的总体格局，通过打通黄场坑卡口节点与恢复自然生态岸线，改善白岗水上游"
                f"支流汇流条件；二是统筹评估了对下游白岗水的防洪影响，由于黄场坑流域规模小、新方案全段平均纵坡约"
                f"{ds['avg_slope_permille']:.2f}‰且总体顺应原河势，农田区保留自然漫滩滞蓄空间，工程实施主要通过消除桥3局部壅水"
                f"降低治理段内洪水位，不会对下游白岗水干流造成不利洪峰叠加或顶托风险。"
            ),
        ),
    )

    sec_4_3 = SectionSpec(
        "4.3 工程等别、建筑物级别与分区防洪标准",
        (
            ParagraphBlock(
                f"依据《防洪标准》（GB 50201—2014）第4.3.1条及《水利水电工程等级划分及洪水标准》（SL 252—2017）"
                f"第3.0.1条规定，本工程保护范围内防护人口为{m['protected_population_wan']}万人（<5万人）、"
                f"保护耕地面积为{m['protected_farmland_wan_mu']}万亩（<5万亩），对应的工程等别核定为{m['engineering_grade']}，"
                f"河道护岸、排水涵、重建机耕桥等永久主要建筑物级别为5级，次要建筑物及施工期临时建筑物级别均为5级。"
            ),
            ParagraphBlock(
                f"防洪标准确定充分遵循《广东省农村水系综合整治工程技术指引》与《广东省中小河流治理工程设计指南》"
                f"“因地制宜、分区分段、防冲不防淹”的务实原则：对于桩号HCK0+700右岸存在零星分散民房的村庄段，"
                f"按5年一遇（P=20%）防洪标准设防；对于其余广布农田与果林的生产区河段，允许超标洪水在农作物耐淹历时内"
                f"短暂漫滩滞洪，不刻意加高修筑高堤大墙，按不设防标准考虑，重点通过清淤拓槽与护脚护坡提升过流与抗冲稳定性。"
            ),
        ),
    )

    sec_4_4 = SectionSpec(
        "4.4 设计洪水与水面线“第二种方法”工程论证",
        (
            ParagraphBlock(
                f"在工程任务和规模复核中，水文与水面线计算口径的合理选定直接决定防洪达标判定结论。"
                f"针对本次毕业设计高度关注的两项“第二种方法”核心技术选择，系统论证如下："
            ),
            ParagraphBlock(
                f"虽然《广东省中小河流治理工程设计指南》第3.3.4条指出集水面积小于1000 km²流域原则上采用方法①"
                f"{m1.method_name}，但指导书4.4.3节结合黄场坑地形坡降变化较大的山区小型工程实际特征，明确选定"
                f"方法②{m2.method_name}（P=20%洪峰{m2.p20_q_m3s:.1f} m³/s、P=10%洪峰{m2.p10_q_m3s:.1f} m³/s）。"
                f"对比表2.1可知，两法P=20%仅差0.1 m³/s（印制差值{h['design_flood_printed_diff_pct']['p20']:.2f}%），"
                f"P=10%仅差0.6 m³/s（印制差值{h['design_flood_printed_diff_pct']['p10']:.2f}%），推理公式法在P=10%工况下"
                f"取值略偏安全且更贴合山区短历时汇流规律，采纳方法②科学稳妥。",
                bold_prefix="一、设计洪水采纳方法②（推理公式法）：",
            ),
            ParagraphBlock(
                f"指导书原表6（归槽水面线）与表7（漫滩水面线）基于原清淤方案水力条件同步推求，代表性控制断面参考对比见表4.1。"
                f"在归槽假设下，洪水被强行约束在低矮两岸堤顶之间，原参考口径下P=20%水位平均下降{ws['channel_p20_avg_drop_m']:.2f} m"
                f"（HCK0+693.203处P=20%最大降幅达{ws['channel_p20_max_drop_m']:.2f} m，P=10%最大降幅达{ws['channel_p10_max_drop_m']:.2f} m），"
                f"但该断面归槽设计水位44.64 m仍高于两岸堤顶（左岸43.07 m、右岸43.50 m），说明实际洪水必然漫上滩地行洪。"
                f"改用更符合实测地形的工况②漫滩水面线后，原参考口径P=20%沿程水位平均下降{ws['floodplain_p20_avg_drop_m']:.2f} m"
                f"（上游HCK2+202.133最大降幅{ws['floodplain_p20_max_drop_m']:.2f} m），关键防洪控制点"
                f"{ws['village_station']}P=20%参考设计水位降至{ws['village_floodplain_p20_design_m']:.2f} m，"
                f"低于现状房屋地面高程{ws['village_house_ground_min_m']:.2f}～{ws['village_house_ground_max_m']:.2f} m，"
                f"最小安全富余高程达{ws['village_freeboard_min_m']:.2f} m。必须独立且显式提示：{ws['applicability_warning']}"
                f"下表4.1保留指导书原表6/表7代表性断面参考成果，待罗焕恒复核起点39.86 m与涵洞1底板40.71 m接顺方案后同步更新。",
                bold_prefix="二、水面线达标判定采纳工况②（漫滩水面线为主、归槽对照）及新方案适用性警示：",
            ),
            TableBlock(
                caption="表4.1  黄场坑关键控制断面指导书原表6/表7参考水面线降幅对比表（P=20%）",
                headers=("控制桩号", "漫滩现状(m)", "漫滩设计(m)", "漫滩降幅(m)", "归槽现状(m)", "归槽设计(m)", "归槽降幅(m)", "右岸堤顶(m)"),
                rows=wl_rows,
                col_widths_cm=(2.3, 1.75, 1.75, 1.65, 1.75, 1.75, 1.65, 2.06),
                right_align_cols=(1, 2, 3, 4, 5, 6, 7),
                center_align_cols=(0,),
                note="本表为指导书原表6/表7参考成果（HCK0+693.203紧邻桥3及0+700右岸村庄段，漫滩参考设计水位43.24 m低于房屋地面43.69～43.78 m）；因新13断面方案起点设计河底39.86 m低于下游箱涵（涵洞1）进口底板40.71 m，原水面线不可直接套用，待罗焕恒复核接顺后更新。",
            ),
        ),
    )

    sec_4_5 = SectionSpec(
        "4.5 河道清淤、护岸与穿河建筑物治理规模",
        (
            ParagraphBlock(
                f"依据防洪排涝与河势稳定目标，并严格遵守“{m['design_redline_note']}”的核心设计红线，核定全工程四大建设规模如下："
                f"（1）全河段清淤疏浚{m['dredging_length_km']:.3f} km（HCK0+000～HCK2+313），全面采用罗焕恒"
                f"{ds['nominal_spacing_m']} m间距新方案（共{ds['section_count']}个断面，{m['station_rounding_rule']}），"
                f"清疏深度{m['dredging_depth_range_m']}，起点设计河底高程{ds['start_design_bed_m']:.2f} m、"
                f"终点设计河底高程{ds['end_design_bed_m']:.2f} m、全段平均纵坡约{ds['avg_slope_permille']:.2f}‰。"
                f"13断面清疏设计明细见表4.2（正式采用{ds['source_label']}，按地勘第5章分段淤积厚度取中值：下游0～1187 m取0.85 m、中游1187～1910 m取1.25 m、上游1910～2313 m取0.85 m，全长加权平均清疏深度{ds['weighted_avg_depth_m']:.2f} m）；且因起点设计河底{ds['start_design_bed_m']:.2f} m"
                f"低于下游箱涵（涵洞1）进口底板{ds['outlet_culvert_invert_m']:.2f} m，原指导书表6/表7参考水面线不可直接套用，"
                f"已与表4.2清疏明细解耦并单列说明，待罗焕恒复核出口接顺与分区过渡并更新水面线。"
            ),
            TableBlock(
                caption="表4.2  黄场坑全河段13断面新方案清疏设计明细表（罗焕恒200 m间距原表）",
                headers=("序号", "设计桩号", "现状河底(m)", "设计河底(m)", "清疏深度(m)", "相邻纵坡(‰)", "地勘分区与备注"),
                rows=dredge_rows,
                col_widths_cm=(1.0, 1.85, 1.75, 1.75, 1.75, 1.75, 4.81),
                right_align_cols=(2, 3, 4, 5),
                center_align_cols=(0, 1),
                note=f"数据来源：{ds['source_label']}；除起终点（HCK0+000、HCK2+313）外，中间桩号统一取10的整数倍且不带小数；清疏深度按地勘第5章分段淤积中值确定（下游/上游0.85 m、中游1.25 m，加权均深{ds['weighted_avg_depth_m']:.2f} m，全段平均纵坡约{ds['avg_slope_permille']:.2f}‰）。{ds['outlet_culvert_invert_conflict']}",
            ),
            ParagraphBlock(
                f"（2）新建护岸工程总长{m['revetment_total_km']:.3f} km（即{m['revetment_left_m'] + m['revetment_right_m']:.0f} m，其中左岸{m['revetment_left_m']:.0f} m、"
                f"右岸{m['revetment_right_m']:.0f} m），分段长度汇总见表4.3。"
                f"结构选型以“生态优先、柔性抗冲、因地制宜、按规范自主验算”为原则：主体82.43%河岸（{m['revetment_gabion_m']:.0f} m）"
                f"采用双层格宾垫护脚（底层1.5 m×0.8 m、上层1.0 m×1.0 m）+ 草皮护坡；全部永久坡式护岸边坡坡比按老师要求"
                f"优先采用1:1设计，并必须通过岸坡稳定计算，确保稳定系数满足规范要求（若局部②-1细砂高边坡验算不达标，再按计算结果"
                f"调缓坡比或采取护脚加深、反滤加固措施）；生态景观过渡段设仿木桩护岸{m['revetment_imitation_pile_m']:.0f} m（6.08%，坡比优先1:1并经稳定验算）；"
                f"右岸K1+187～K1+702高岸受限段设埋石砼挡墙{m['revetment_rubble_concrete_m']:.0f} m（11.49%，统一按表2执行，替代地勘表1-1的441 m）。"
            ),
            TableBlock(
                caption="表4.3  黄场坑治理工程左右岸护岸分段与结构型式统计表（指导书表2）",
                headers=("序号", "岸别", "起止桩号", "岸线长(m)", "护岸形式", "采用结构型式", "推荐坡比"),
                rows=rev_rows,
                col_widths_cm=(1.0, 1.2, 2.8, 1.65, 1.95, 3.86, 2.2),
                right_align_cols=(3,),
                center_align_cols=(0, 1, 4, 6),
                note=f"合计：左岸{m['revetment_left_m']:.0f} m + 右岸{m['revetment_right_m']:.0f} m = {m['revetment_total_km']:.3f} km；格宾{m['revetment_gabion_m']:.0f} m、仿木桩{m['revetment_imitation_pile_m']:.0f} m、埋石砼{m['revetment_rubble_concrete_m']:.0f} m。",
            ),
            ParagraphBlock(
                f"（3）穿河建筑物重建规模：拆除并按标准重建农田排水涵{m['culvert_rebuild_count']}座（改善两岸农田自排内涝条件，"
                f"统一按指导书4座口径执行）；拆除严重阻水的现状{m['bridge_rebuild_name']}，按净宽4.0 m×净空2.0 m标准"
                f"原址重建机耕桥{m['bridge_rebuild_count']}座，兼顾农机通行安全与行洪畅通。护岸分类占比与投资结构见图4.1。"
            ),
            ParagraphBlock(
                "河道清疏断面宽深关系兼顾了河床造床稳定与两岸既有建构筑物安全：清疏底宽、岸顶高程及边坡坡比均按规范自行设计计算，"
                "不照搬指导书参考表、不随意编造；清疏底高程按罗焕恒13断面正式原表（表4.2，清疏深度0.85～1.25 m，加权均深0.98 m）"
                "控制，同时重点复核起点设计河底39.86 m与下游箱涵（涵洞1）进口底板40.71 m的接顺过渡，防止深挖诱发既有箱涵、民房与桥台基础失稳。"
                "通过全段清疏与生态护岸协同实施，既可提升5年一遇行洪能力，又能在枯水期维持适宜过水深槽，实现河道长效冲淤平衡。"
            ),
            FigureBlock(
                image_key="budget_chart_png",
                caption="图4.1  黄场坑治理工程投资概算构成及护岸分段统计图",
                width_cm=13.8,
                placeholder_note="[投资概算与护岸分段统计图：由 build_maps.py 自动生成后嵌入]",
            ),
        ),
    )

    return ChapterSpec(
        chapter_no=4,
        title="第4章 工程任务和规模",
        owner=STUDENT_INFO.name,
        dropin_filename=None,
        sections=(sec_4_1, sec_4_2, sec_4_3, sec_4_4, sec_4_5),
    )


def _build_chapter_5(mode: str) -> ChapterSpec:
    m = PROJECT_META
    iface_hs = TEAM_INTERFACES[1]
    iface_hyb = TEAM_INTERFACES[2]
    iface_cys = TEAM_INTERFACES[3]

    lead_note = (
        f"本章在小组分工中由{iface_hs.member_name}（5.1～5.6节布置与结构）、{iface_hyb.member_name}（5.7节横断面与工程量）"
        f"及{iface_cys.member_name}（岸坡稳定与结构安全专题）协同承担。本人在个人独立报告中基于指导书设计条件、地勘表3-13参数"
        f"与《堤防工程设计规范》独立梳理全章技术逻辑，并显式标出待队友CAD与计算书定稿后更新的定量接口。"
        if mode == "personal"
        else f"本章整合{iface_hs.member_name}（工程布置与护岸结构）、{iface_hyb.member_name}（横断面与工程量）"
        f"及{iface_cys.member_name}（岸坡稳定分析）三部分专业设计成果，在队友定稿文件放入 chapters/ 目录后可一键自动替换合流。"
    )

    sec_5_1 = SectionSpec(
        "5.1 工程总体布置原则与轴线规划",
        (
            ParagraphBlock(
                f"{lead_note}工程总体布置严格遵循“维持天然河势、宜弯则弯、宜滩则滩、不侵占行洪断面”原则，并严守设计红线："
                f"{m['design_redline_note']}。沿现状1:500实测CAD弯曲河道中心线（376顶点，弧长2313.06 m）布设全长"
                f"{m['governed_length_km']:.3f} km治理轴线（HCK0+000～HCK2+313），按200 m间距布设13个设计控制断面"
                f"（除起终点外中间桩号统一取10的整数倍且不带小数）。对局部明显缩窄卡口段（尤其是桥3所在K0+679.704附近）"
                f"按上下游平顺过渡宽度适当拓宽，对下游宽阔滩地尽量保留自然滞洪空间，避免过度渠化破坏乡村水系原有形态。"
            ),
        ),
    )

    sec_5_2 = SectionSpec(
        "5.2 河道清淤疏浚与冲刷深度防护",
        (
            ParagraphBlock(
                f"河道清淤疏浚全面采用罗焕恒200 m间距（13个断面，除起终点外中间桩号统一取10的整数倍且不带小数）、"
                f"清疏深度{m['dredging_depth_range_m']}新方案（起点设计河底{DREDGING_SCHEME_META['start_design_bed_m']:.2f} m、"
                f"终点{DREDGING_SCHEME_META['end_design_bed_m']:.2f} m、全段平均纵坡约{DREDGING_SCHEME_META['avg_slope_permille']:.2f}‰，"
                f"{DREDGING_SCHEME_META['source_label']}），并须重点复核起点39.86 m低于下游箱涵（涵洞1）进口底板40.71 m的出口接顺及HCK1+187/HCK1+910分区过渡。"
                f"清疏底宽与边坡按规范自主设计计算并与两侧护脚顺接；遇现有完好挡墙段预留足够安全距离，严禁掏空既有基础。"
                f"由于清淤除草后糙率由{HYDROLOGY_DATA['roughness_before']:.3f}降至{HYDROLOGY_DATA['roughness_after']:.3f}，"
                f"局部行洪流速有所增大，且河床下伏②-1细砂抗冲能力较差，护脚埋深必须大于河床最大局部冲刷深度。"
                f"按《堤防工程设计规范》（GB 50286—2013）附录D及《广东省中小河流治理工程设计指南》附录C平顺护岸公式复核："
            ),
            FormulaBlock("hs = H0 × [(Ucp / Uc)^n - 1]", "5-1"),
            ParagraphBlock(
                "式中：hs为护岸局部冲刷深度（m）；H0为冲刷处计算水深（m）；Ucp为近岸垂线平均流速（m/s）；"
                "Uc为泥沙起动流速（m/s，黄场坑属细砂质河床，采用张瑞瑾起动公式计算）；n为平面形态系数（取1/4～1/6）。"
                "[待黄山定稿核对：结合各典型断面P=20%实测水深与流速填入最终冲刷深度hs及护脚埋深复核表]。"
            ),
        ),
    )

    sec_5_3 = SectionSpec(
        "5.3 护岸方案比选与典型断面结构设计",
        (
            ParagraphBlock(
                "结合从化区类似工程（吕田镇三村段）设计经验与黄场坑C类细砂堤基特点，对浆砌石硬质护岸、混凝土植草砖、"
                "雷诺护垫、双层格宾石笼+草皮护坡、仿木桩护岸及埋石砼挡墙进行了抗冲性、适应变形能力、透水反滤性能、"
                "生态亲水性、施工便利度及经济造价综合比选。双层格宾石笼属柔性透水结构，能自动适应②-1细砂地基微小不均匀变形，"
                "有效消散岸坡孔隙水压力，枯水期无需复杂围堰即可干地或浅水快速施工，且网箱覆土后可与草皮护坡形成连续生态廊道，"
                "综合技术经济优势最为突出，故作为全河段主推护岸型式。"
            ),
            ParagraphBlock(
                f"典型护岸结构参数按规范设计并结合工程实际确定：（1）护岸形式一（{m['revetment_gabion_m']:.0f} m）："
                f"底层格宾石笼尺寸1.5 m（宽）×0.8 m（高），上层格宾石笼尺寸1.0 m（宽）×1.0 m（高），内填坚硬耐风化块石/卵石，"
                f"网箱背后及底部铺设300 g/m²无纺反滤土工布与碎石砂砾垫层，防止②-1细砂发生管涌流失；格宾顶以上接草皮护坡至设计岸顶，"
                f"永久护岸边坡坡比{m['preferred_slope_ratio']}（若局部②-1细砂高边坡稳定验算不达标，再按计算结果调缓或采取加固措施）。"
                f"（2）护岸形式二（{m['revetment_imitation_pile_m']:.0f} m）：采用钢筋混凝土仿木桩护脚配反滤层与草皮护坡，"
                f"坡比同样优先采用1:1并经稳定验算达标，兼顾村庄周边亲水景观。（3）护岸形式三"
                f"（{m['revetment_rubble_concrete_m']:.0f} m）：右岸K1+187～K1+702段受地形高差与用地限制，采用重力式埋石砼挡墙，"
                f"墙背设排水孔与级配反滤包，基底坐落于换填密实砂卵石垫层或残积黏土层上。"
            ),
            ParagraphBlock(
                "参照同区三村段施工图册格宾网箱质量控制标准，双层格宾网片应采用高镀锌覆塑防腐钢丝机制编织，"
                "网面裁剪后末端与边端钢丝须采用专业翻边机缠绕不少于2.5圈，严禁手工简单绞合；相邻网箱拼装采用同材质绑扎丝"
                "按10～15 cm间隔单双圈交替连续绞合形成柔性整体。填充块石须质地坚硬、不易风化水解，外露迎水面块石人工"
                "砌平嵌紧以提升抗冲刷性能；格宾护脚顶面覆植耕植土后与优先按1:1设计（经岸坡稳定计算验算达标）的草皮护坡顺接，"
                "护岸与现状桥梁翼墙及4座重建排水涵连接段设置渐变扭面过渡段与防冲齿墙，防止水流绕渗淘刷结合部。"
            ),
        ),
    )

    sec_5_4 = SectionSpec(
        "5.4 穿河建筑物重建、岸坡稳定分析与主要工程量综述",
        (
            ParagraphBlock(
                f"穿河建筑物包括拆除重建机耕桥1座与排水涵{m['culvert_rebuild_count']}座。其中{m['bridge_rebuild_name']}"
                f"采用钢筋混凝土简支板桥结构，净宽由2.21 m扩至4.0 m、梁底净空由1.48 m抬高至2.0 m，满足农村农机单向会车"
                f"及5年一遇行洪不产生孔流顶托要求；4座排水涵采用钢筋混凝土箱涵或管涵结构，进出口设扭面翼墙、防冲海漫及"
                f"消能防渗齿墙，基础坐落于②-1细砂段一律采取换填砂砾石垫层处理[待黄山定稿核对：4座排水涵精确桩号与孔径尺寸]。"
            ),
            ParagraphBlock(
                "岸坡稳定与结构安全验算依据《堤防工程设计规范》（GB 50286—2013）第9章、附录E/F及《广东省中小河流治理工程"
                "设计指南》附录D，以地勘表3-13岩土力学参数为重要参考并结合规范与工况综合复核选用（其中②-1细砂基底摩擦系数"
                "通用/护岸工况取0.45，排水涵基底专项取0.40），分别针对优先采用1:1坡比的双层格宾坡式护岸、右岸埋石砼挡墙及"
                "②-1细砂堤基开展三类公式验算：（1）坡式护岸抗滑稳定采用瑞典圆弧法或简化毕肖普法，按1:1设计坡比重点验算确保"
                "5级土堤正常运用允许安全系数分别不小于1.15/1.20（局部细砂高边坡若不达标再按计算调缓或加固）；"
                "（2）埋石砼挡墙核算施工期无水、设计洪水位及水位骤降工况下的沿基底抗滑（土基正常运用允许K≥1.20）、抗倾覆"
                "（允许K≥1.40）及基底最大压应力（≤持力层承载力特征值fak）；（3）堤基渗透稳定校核出逸水力比降是否小于"
                "②-1细砂允许比降0.15及②-2粉质黏土允许比降0.58。[待陈益铖定稿核对：各典型控制断面按1:1坡比的分步计算过程与最终最小安全系数K值]。"
            ),
            ParagraphBlock(
                "主要工程量计算严格遵循《水利水电工程设计工程量计算规定》（SL 328—2005），参照《4-工程量计算表.xlsx》"
                "表格体例（严禁套用模板内“龙潭河”数据，亦严禁照搬指导书参考表），基于测量断面DWG沿2.313 km按200 m间距"
                "绘制13个控制横断面（除起终点外中间桩号统一取10的整数倍且不带小数），叠加13断面新方案清疏线（清疏深度0.85～1.25 m）"
                "与双层格宾/优先1:1草皮护坡设计断面后逐断面量测清疏、开挖、回填及草皮截面积/坡长，按平均断面法汇总全河段"
                "主体建筑工程量、4涵1桥工程量及施工临时工程量。[待黄盈斌定稿核对：按13断面与1:1坡比重算的清淤方量、土方开挖/回填方量、"
                "格宾石笼m³、反滤土工布m²、草皮护坡m²及混凝土/钢筋最终汇总数量表]。"
            ),
        ),
    )

    return ChapterSpec(
        chapter_no=5,
        title="第5章 工程布置及建筑物",
        owner=f"{iface_hs.member_name} / {iface_hyb.member_name} / {iface_cys.member_name}",
        dropin_filename=iface_hs.dropin_docx_filename,
        sections=(sec_5_1, sec_5_2, sec_5_3, sec_5_4),
    )


def _build_chapter_6(mode: str) -> ChapterSpec:
    g = GEOLOGY_DATA
    iface = TEAM_INTERFACES[4]
    coord_tail = (
        "本人在交叉互审中将重点核对本章临时工程量与第11章第四部分63.27万元投资及第8章弃渣水保措施的口径闭合。"
        if mode == "personal"
        else f"本章由{iface.member_name}主责编制，冯宇浩复核其与综合说明及临时工程概算的一致性。"
    )

    sec_6_1 = SectionSpec(
        "6.1 施工条件与天然建筑材料",
        (
            ParagraphBlock(
                f"工程位于广州市从化区城郊街道，对外有省道、县道及各村水泥硬化村道连通工程区边缘，物资进场条件便利；"
                f"场内可沿河岸既有田间机耕路修整并补充局部临时施工便道连接各工作面。施工与生活用电可就近T接周边村镇"
                f"10 kV/380 V农网供电线路，施工用水可由河道经简易沉淀抽取，生活饮用水接入村镇自来水管网。{coord_tail}"
            ),
            ParagraphBlock(
                f"建筑材料规划坚持“挖填平衡、就近取材”原则：河道及基槽开挖料经筛选剔除淤泥与杂草后，合格砂性土与黏性土"
                f"优先用于岸后回填；不足土料取自{g['borrow_materials']['earth_borrow']}；块石、碎石及中砂由"
                f"{g['borrow_materials']['stone_sand_gravel']}；商品混凝土全部外购搅拌站罐车运至工作面；"
                f"不符合回填要求的淤泥及弃土统一按{g['borrow_materials']['spoil_haul_distance_km']:.0f} km运距外运至指定合规弃渣场或消纳点。"
            ),
        ),
    )

    sec_6_2 = SectionSpec(
        "6.2 施工导流与主体工程施工方法",
        (
            ParagraphBlock(
                "参照同区山区性河道（吕田镇三村段）成熟经验，黄场坑洪水来势迅猛、历时较短，而枯水期（10月至次年3月）"
                "基流水深浅、流量小，因此主体清淤、格宾护脚基础及桥涵基础施工应集中安排在枯水期分段实施。"
                "护岸基础采用装土草袋临时围堰分段挡水、配合污水泵明沟集水井抽排基坑积水；遇突发性施工期降雨涨水时，"
                "遵循“及时撤离机具人员、待洪峰过后再复工”的安全经济原则，不修建高造价过水围堰[待植秀坚定稿核对：围堰顶宽、边坡及具体分段长度]。"
            ),
            ParagraphBlock(
                "主体工程施工方法要点如下：（1）河道清淤采用1.0 m³反铲挖掘机配合自卸汽车自下游向上游分段开挖，人工修整坡面，"
                "作业时严密保护现状保留桥梁及沿线管线；（2）基础开挖在②-1细砂层段严格控制临时边坡（1:2.5～1:3.0）并做好降水支护，"
                "防止流砂塌方；（3）双层格宾网箱须采用符合防腐镀层国标的机制网片，现场平整铺设300 g/m²反滤土工布后人工组装绑扎、"
                "分层填石压实并封盖绞合；（4）埋石砼挡墙、排水涵与桥3采用定型模板与商品混凝土浇筑，高频振捣密实并洒水养护不少于14天；"
                "（5）岸坡整形压实度不低于0.91后及时铺植适生草皮并浇水养护成活。"
            ),
        ),
    )

    sec_6_3 = SectionSpec(
        "6.3 施工总布置与总进度计划",
        (
            ParagraphBlock(
                "施工总布置结合河道2.313 km线状特征，就近租用村边闲置空地设置1处集中施工管理及生活营造区（临时房屋投资"
                "3.00万元），沿线按施工分段布设临时材料堆场、钢筋模板加工场及临时便道（施工交通投资10.61万元），尽量减少"
                "占用基本农田。施工总进度拟按工程筹建期、施工准备期、枯水期主体工程施工期与汛前收尾验收四个阶段统筹排布，"
                "初拟总工期6～8个月[待植秀坚定稿核对：具体施工总进度横道图、月度高峰强度及土石方平衡最终弃渣量]。"
            ),
            ParagraphBlock(
                "施工工厂设施坚持“就近依托社会资源、精简场内临建”原则：全部混凝土采用周边成熟商品混凝土搅拌站供应，"
                "现场不设大型拌和站以减少粉尘与噪声污染；场内仅在施工营造区布置小型钢筋模板加工棚、格宾网片组装区、"
                "机械停放保养区及防汛应急物资库。土石方平衡坚持先用后弃：基槽与清淤开挖料经含水率与土质检验合格后优先"
                "用于岸后回填碾压（压实度≥0.91），不合格淤泥及富余弃方统一按5 km运距外运消纳，做到挖填衔接紧凑、降低施工能耗。"
            ),
        ),
    )

    return ChapterSpec(
        chapter_no=6,
        title="第6章 施工组织设计",
        owner=iface.member_name,
        dropin_filename=iface.dropin_docx_filename,
        sections=(sec_6_1, sec_6_2, sec_6_3),
    )


def _build_chapter_7(mode: str) -> ChapterSpec:
    iface = TEAM_INTERFACES[5]
    sec_7_1 = SectionSpec(
        "7.1 环境现状与施工期主要环境影响分析",
        (
            ParagraphBlock(
                f"黄场坑流经城郊街道农村居民点与基本农田，区域内无重大工业污染源，现状水环境与大气声环境质量总体良好。"
                f"本工程属典型生态防洪公益项目，建成运行期本身不产生工业废气、废水或固体废物，反而可通过清淤疏浚与"
                f"生态格宾草皮护岸改善水体流动性与岸坡微生境。工程不利环境影响主要集中在施工期，且具有局部性、阶段性和"
                f"可逆性特征，主要表现为：河道清淤扰动底泥引起的局部悬浮物（SS）升高、基坑排水与机械冲洗含油废水、"
                f"土方挖运及建材装卸产生的施工扬尘、挖掘机与运输车辆产生的局部噪声，以及清淤弃渣临时堆放对周边农田的影响。"
            ),
        ),
    )
    sec_7_2 = SectionSpec(
        "7.2 环境保护防治措施与环境管理监测",
        (
            ParagraphBlock(
                "针对上述施工期影响，采取全过程分类管控措施：（1）水环境保护：基坑排水经围堰背水侧三级沉淀池静置达标"
                "（SS≤60 mg/L，满足广东省DB44/26—2001标准）后优先回用于场内洒水降尘，机械冲洗废水设隔油沉淀池处理，"
                "施工人员生活污水依托租用民房既有化粪池或移动环保厕所收集，严禁未经处理直排河道；（2）大气与声环境保护："
                "施工便道每日定时洒水抑尘，运土车辆全密闭篷布覆盖，临近HCK0+700村庄段严禁夜间（22:00～次日6:00）高噪声施工；"
                "（3）固废与生态保护：清淤淤泥沥干后密闭外运5 km至指定消纳点，严格划定施工作业红线保护沿岸古树与农田耕作层，"
                "施工结束后及时开展草皮复绿与河岸生态修复，由监理单位定期巡检落实环保验收[待肖晟昱定稿核对：环保监测点位及细化投资]。"
            ),
            ParagraphBlock(
                "环境监测与管理纳入工程施工监理日常考核体系：施工期在治理段上下游断面（HCK0+000与HCK2+313）及"
                "HCK0+700村庄敏感点布设水质悬浮物（SS）、环境空气颗粒物（PM10）及场界噪声巡测点位，施工高峰期定期开展"
                "抽检记录；对施工废水沉淀池污泥与机械废机油实行台账化合规处置，严禁随地倾倒。综合环境影响评价表明，"
                "本工程不存在制约性环境敏感因素，落实上述防治措施后施工期不利影响可控，运行期生态正效益显著。"
            ),
        ),
    )
    return ChapterSpec(
        chapter_no=7,
        title="第7章 环境保护设计",
        owner=iface.member_name,
        dropin_filename=iface.dropin_docx_filename,
        sections=(sec_7_1, sec_7_2),
    )


def _build_chapter_8(mode: str) -> ChapterSpec:
    b_map = _budget_by_code()
    iface = TEAM_INTERFACES[5]
    sec_8_1 = SectionSpec(
        "8.1 水土流失防治责任范围与分区布局",
        (
            ParagraphBlock(
                "工程区地处广州市北部丘陵平原过渡带，降雨充沛且汛期暴雨集中，施工期清淤开挖、护岸削坡、施工便道修筑"
                "及营造区场地平整均会短暂扰动原地貌与地表植被，易引发以面蚀和细沟侵蚀为主的水力侵蚀。"
                "依据《生产建设项目水土保持技术标准》（GB 50433—2018），结合工程总布置将水土流失防治责任范围划分为"
                "主体工程防治区、施工营造区及临时施工道路防治区三个重点分区，坚持“预防为主、工程措施与植物措施结合、"
                "临时防护同步跟进”原则控制新增水土流失[待肖晟昱定稿核对：各防治分区精确扰动面积hm²与土壤流失预测量]。"
            ),
        ),
    )
    sec_8_2 = SectionSpec(
        "8.2 水土保持措施设计与专项投资控制",
        (
            ParagraphBlock(
                f"各分区重点布设以下水土保持措施：（1）主体工程防治区：施工前剥离表层耕植土集中堆存苫盖，完工后用于"
                f"格宾顶面与岸坡覆土植草；开挖及临时堆土坡脚设编织袋土临时拦挡与简易排水沟、沉沙池；（2）施工营造区与"
                f"临时道路区：周边布设截排水沟与洗车沉沙池，完工后拆除临建、翻松压实土地并恢复耕地或播撒草籽绿化。"
                f"按指导书附件5核定，本工程专项水土保持工程投资为{b_map['SPEC_SWC']:.2f}万元，纳入专项工程投资统筹保障实施。"
            ),
            ParagraphBlock(
                "水土保持施工组织与监测管理与主体工程同步实施：临时拦挡、沉沙池与截排水沟须在主体土方开挖前先行布设到位，"
                "遵循“先拦后弃、边开挖边防护、完工即复绿”原则，严防强降雨期裸露坡面发生冲沟泥沙下河。"
                "施工期由建设单位委托或结合工程监理开展水土保持巡查监测，重点记录扰动面积控制、表土保护、临时苫盖落实"
                "及草皮成活率指标，竣工前同步完成水土保持设施专项验收，确保新增水土流失得到全面有效治理。"
            ),
        ),
    )
    return ChapterSpec(
        chapter_no=8,
        title="第8章 水土保持设计",
        owner=iface.member_name,
        dropin_filename=iface.dropin_docx_filename,
        sections=(sec_8_1, sec_8_2),
    )


def _build_chapter_9(mode: str) -> ChapterSpec:
    b_map = _budget_by_code()
    iface = TEAM_INTERFACES[5]
    sec_9_1 = SectionSpec(
        "9.1 建设征地与临时占地概述",
        (
            ParagraphBlock(
                f"工程占地由永久占地与施工临时占地两部分组成：永久占地主要用于护岸扩坡、新建埋石砼挡墙及重建桥涵"
                f"结构范围；临时占地主要用于施工营造区、临时施工便道与材料周转场地，地类以河道滩地、农田及林地为主，"
                f"不涉及大规模村庄房屋拆迁与人口迁移。设计中已通过优选生态紧凑型双层格宾断面、合理利用既有村道等措施"
                f"最大限度压减耕地占用。依据指导书附件5概算控制指标，工程建设征地与占地专项投资核定为{b_map['SPEC_LAND']:.2f}万元"
                f"[待肖晟昱定稿核对：永久占地与临时占地精确亩数及青苗补偿实物指标明细表]。"
            ),
        ),
    )
    sec_9_2 = SectionSpec(
        "9.2 劳动安全、工业卫生与节能评价",
        (
            ParagraphBlock(
                "本工程运行期为露天河道水工建筑物，无易燃易爆及有毒有害工艺源，劳动安全与工业卫生防护重点在施工期。"
                "施工现场严格执行水利水电施工安全规程：临水及基坑作业人员必须穿戴救生衣与安全帽，设置明显警示标志与防汛逃生通道；"
                "②-1细砂基坑开挖严格按安全坡比放坡并安排专人巡测边坡变形；机电设备执行“一机一闸一漏一箱”用电保护，"
                "夏季高温落实防暑降温与错峰作息制度，安全生产措施费已单列14.93万元专款专用。"
            ),
            ParagraphBlock(
                "节能降耗贯穿工程设计与施工全过程：平面布置顺应自然河势减少大挖大填，优先利用合格开挖土方回填降低外购运距，"
                "护岸主推双层格宾石笼与草皮护坡等低能耗柔性材料，大幅减少高耗能水泥与钢材消耗；施工期优先选用高效低耗机械"
                "并避开汛期重复围堰抽水作业，综合节能减排效果良好。"
            ),
            ParagraphBlock(
                "在具体占地补偿与风险管控方面，建设单位应会同城郊街道办及沿线村委在开工前完成永久与临时占地界桩放样"
                "与青苗实物复核，依法公开补偿标准并签订用地协议；临时施工便道与营造区使用期满后，施工单位须按合同约定"
                "及时拆除临时硬化层、清理建筑垃圾并复耕复绿归还村集体。在施工安全专项管理上，建立项目经理安全生产第一责任制"
                "与班前安全技术交底制度，针对桥3拆除重建吊装、基坑深挖支护及汛前围堰撤离编制专项应急预案并开展演练。"
            ),
        ),
    )
    return ChapterSpec(
        chapter_no=9,
        title="第9章 建设占地、劳动安全与节能评价",
        owner=iface.member_name,
        dropin_filename=iface.dropin_docx_filename,
        sections=(sec_9_1, sec_9_2),
    )


def _build_chapter_10(mode: str) -> ChapterSpec:
    iface = TEAM_INTERFACES[4]
    sec_10_1 = SectionSpec(
        "10.1 管理体制、管理范围与保护范围",
        (
            ParagraphBlock(
                "按照水利部《中小河流治理工程初步设计指导意见》“依托既有机构、不重复增设机构”原则，黄场坑治理工程建成后"
                "仍由广州市从化区城郊街道水利管理机构负责日常专业运维，并纳入区、街、村三级河长制长效巡查管护体系，"
                "实现工程设施养护、水面保洁与涉河违建管控一体化运作。"
            ),
            ParagraphBlock(
                "依据《广东省河道管理条例》与《堤防工程设计规范》（GB 50286—2013）第13.2条，结合本工程5级河道护岸特点，"
                "河道工程管理范围划定为两岸护岸迎水侧之间的水域、滩地及护岸顶外缘向陆域延伸5～10 m的区域（具体以地方河湖"
                "管理范围划界成果为准）；工程保护范围自管理范围边界线向外延伸15～20 m，严禁在管理与保护范围内乱堆弃渣、"
                "擅自挖沙取土、设障阻水或破坏格宾网箱与草皮护坡。"
            ),
        ),
    )
    sec_10_2 = SectionSpec(
        "10.2 工程运行维护与防汛抢险方案",
        (
            ParagraphBlock(
                "工程运行期建立“汛前全面排查、汛中加密巡堤、汛后修复清淤”常态化管护制度：重点检查桥3及4座排水涵过流是否"
                "被漂浮物堵塞、②-1细砂C类堤基段格宾护脚有无局部淘空沉陷、埋石砼挡墙排水孔是否畅通及草皮长势情况。"
                "汛前依托城郊街道应急物资仓库提前储备编织袋、土工布、抛石块石、木桩、抽水泵及应急照明等防汛抢险物料，"
                "针对强降雨可能诱发的局部岸坡滑塌或管涌险情制定分级预警与快速抢护预案，确保工程长期安全发挥效益。"
            ),
            ParagraphBlock(
                "工程建设期全面实行项目法人责任制、招标投标制、建设监理制与合同管理制，强化隐蔽工程（特别是②-1细砂基底"
                "换填厚度、300 g/m²反滤土工布搭接质量、格宾石笼装填密实度及桥涵钢筋保护层）的旁站监理与单元工程质量评定。"
                "运行期明确日常维修养护资金纳入区街年度水利管护经费预算保障，每季度开展一次全河段2.313 km步巡台账记录，"
                "重点清理桥涵阻水杂物、修补局部破损草皮并核查护脚冲刷变位情况，保障工程设计使用寿命内持续安全运行。"
            ),
        ),
    )
    return ChapterSpec(
        chapter_no=10,
        title="第10章 工程管理设计",
        owner=iface.member_name,
        dropin_filename=iface.dropin_docx_filename,
        sections=(sec_10_1, sec_10_2),
    )


def _build_chapter_11(mode: str) -> ChapterSpec:
    b = BUDGET_TABLE
    r = b["rates"]
    p = b["base_prices"]
    b_map = _budget_by_code()
    iface = TEAM_INTERFACES[5]

    audit_note = (
        f"本人作为项目组长重点终审了指导书参考总概算表加和勾稽关系，核实了原表第四部分施工房屋建筑工程截断值（3.00万元）"
        f"以及建安费与独立费±0.01万元的四舍五入尾差，确认参考总投资838.19万元与综合说明完全闭合；同时明确{PROJECT_META['budget_reference_note']}。"
        if mode == "personal"
        else f"本章由{iface.member_name}主责编制，经组长冯宇浩终审指导书参考总投资口径并核验与第8、9章专项投资完全闭合；"
        f"{PROJECT_META['budget_reference_note']}。"
    )

    budget_rows = tuple(
        (
            item.seq or "—",
            item.name,
            "" if item.construction_wan == 0 else f"{item.construction_wan:.2f}",
            "" if item.independent_wan == 0 else f"{item.independent_wan:.2f}",
            f"{item.total_wan:.2f}",
            item.remark,
        )
        for item in b["items"]
    )

    sec_11_1 = SectionSpec(
        "11.1 编制原则、依据及基础单价费率",
        (
            ParagraphBlock(
                f"本工程设计概算统一执行指导书附件5规定的{b['standard']}（注：指导书第一部分曾提及水总[2014]429号与"
                f"部颁[2002]定额，全组已统一口径以附件5的广东2017省编规与省定额为准）。材料预算价格采用{b['price_level_date']}，"
                f"次要材料执行广东省2022年次要材料价格信息文件。{audit_note}"
            ),
            ParagraphBlock(
                f"基础单价与主要取费标准如下：（1）一类工资区人工预算单价：普工{p['labor_general_yuan_per_day']:.1f}元/工日、"
                f"技工{p['labor_skilled_yuan_per_day']:.1f}元/工日；（2）主要材料预算价：42.5R水泥{p['cement_425r_yuan_per_t']:.0f}元/t、"
                f"钢筋{p['rebar_yuan_per_t']:.2f}元/t、中砂{p['sand_medium_yuan_per_m3']:.0f}元/m³、"
                f"碎石{p['crushed_stone_yuan_per_m3']:.0f}元/m³、块石{p['block_stone_yuan_per_m3']:.0f}元/m³、"
                f"柴油{p['diesel_yuan_per_t']:.2f}元/t、汽油{p['gasoline_yuan_per_t']:.2f}元/t；"
                f"（3）电风水单价：电{p['electricity_yuan_per_kwh']:.2f}元/度、风{p['air_yuan_per_m3']:.2f}元/m³、"
                f"水{p['water_yuan_per_m3']:.2f}元/m³；（4）取费费率：建筑工程其他直接费{r['other_direct_building_pct']:.1f}%，"
                f"间接费按工程类别取{r['indirect_rebar_pct']:.0f}%～{r['indirect_rock_excavation_pct']:.1f}%"
                f"（其中土方开挖{r['indirect_earth_excavation_pct']:.0f}%、填筑与砼{r['indirect_earth_fill_pct']:.1f}%），"
                f"企业利润{r['profit_pct']:.0f}%，税金{r['tax_pct']:.0f}%，基本预备费按一至五部分合计的"
                f"{r['basic_reserve_pct']:.0f}%计取；土方弃土运距按5 km计。"
            ),
        ),
    )

    sec_11_2 = SectionSpec(
        "11.2 工程总投资概算成果与口径核验",
        (
            ParagraphBlock(
                f"经逐项汇总核验，{PROJECT_META['project_name']}指导书参考概算总投资为{b_map['TOTAL']:.2f}万元（表11.1）。"
                f"其中：第一部分建筑工程{b_map['P1']:.2f}万元（占总投资66.20%），第四部分施工临时工程{b_map['P4']:.2f}万元"
                f"（占7.55%），第五部分独立费用{b_map['P5']:.2f}万元（占9.05%），一至五部分合计{b_map['SUB']:.2f}万元，"
                f"基本预备费{b_map['RES']:.2f}万元，主体工程投资合计{b_map['MAIN']:.2f}万元（占86.94%）；"
                f"专项工程投资合计{b_map['SPEC']:.2f}万元（占13.06%，含占地投资{b_map['SPEC_LAND']:.2f}万元与水土保持投资"
                f"{b_map['SPEC_SWC']:.2f}万元）。需要说明，{PROJECT_META['budget_reference_note']}。"
                f"[待肖晟昱定稿核对：对接黄盈斌新13断面与1:1坡比最终工程量后的分部工程概算明细单价表及弃土费用]。"
            ),
            ParagraphBlock(
                "从投资结构合理性分析，第一部分主体建筑工程占总投资66.20%，资金高度聚焦于河道清淤、4.507 km护岸及"
                "4涵1桥等核心防洪实体建设；第四部分临时工程占7.55%（其中导流工程28.61万元与安全生产措施费14.93万元占主导，"
                "符合山区河道枯水期分段围堰施工特点）；第五部分独立费用严格按国家及广东省现行收费文件分项计列，其中科研勘测"
                "设计费31.23万元、建设监理费15.08万元、建设管理费10.01万元均在规范合理区间；专项投资中占地补偿104.17万元"
                "和水土保持5.30万元与第8、9章方案完全闭合，整体造价控制科学严谨。"
            ),
            TableBlock(
                caption="表11.1  从化区城郊街黄场坑治理工程总概算表（单位：万元）",
                headers=("序号", "工程或费用名称", "建安工程费", "独立费用", "合计", "备注与核验说明"),
                rows=budget_rows,
                col_widths_cm=(1.1, 4.3, 1.85, 1.75, 1.85, 3.81),
                right_align_cols=(2, 3, 4),
                center_align_cols=(0,),
                note=b["rounding_notes"]["explanation"],
            ),
        ),
    )

    return ChapterSpec(
        chapter_no=11,
        title="第11章 投资概算",
        owner=iface.member_name,
        dropin_filename=iface.dropin_docx_filename,
        sections=(sec_11_1, sec_11_2),
    )


def _build_chapter_12(mode: str) -> ChapterSpec:
    m = PROJECT_META
    ws = HYDROLOGY_DATA["waterline_summary"]
    ds = DREDGING_SCHEME_META
    b_map = _budget_by_code()

    disc_rows = tuple(
        (str(d.seq), d.topic, d.source_conflict, d.unified_convention, d.owner)
        for d in DISCREPANCIES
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

    sec_12_1 = SectionSpec(
        "12.1 工程治理主要结论",
        (
            ParagraphBlock(
                f"通过对{m['project_name']}水文水面线、工程地质、工程任务与规模、总体布置、护岸结构、施工组织、"
                f"环境保护、水土保持、工程管理及投资概算全专业的系统初步设计分析，严格遵循“{m['design_redline_note']}”"
                f"核心设计红线，得出以下主要结论："
            ),
            ParagraphBlock(
                f"工程规模确定为Ⅴ等5级，全段清淤疏浚{m['dredging_length_km']:.3f} km——全面切换罗焕恒"
                f"{ds['nominal_spacing_m']} m间距（{ds['section_count']}个断面，除起终点外中间桩号统一取10的整数倍且不带小数）、"
                f"清疏深度{m['dredging_depth_range_m']}新方案（起点设计河底{ds['start_design_bed_m']:.2f} m、终点"
                f"{ds['end_design_bed_m']:.2f} m、平均纵坡约{ds['avg_slope_permille']:.2f}‰，已正式接入{ds['source_label']}，加权均深{ds['weighted_avg_depth_m']:.2f} m）；"
                f"新建生态及结构护岸{m['revetment_total_km']:.3f} km、重建排水涵{m['culvert_rebuild_count']}座、"
                f"拆除重建机耕桥{m['bridge_rebuild_count']}座（桥3扩至4.0 m×2.0 m）。水文采纳方法②推理公式法"
                f"（P=20%洪峰26.0 m³/s、P=10%洪峰31.5 m³/s）；在指导书原表6/表7参考口径下，漫滩水面线P=20%沿程水位"
                f"平均下降{ws['floodplain_p20_avg_drop_m']:.2f} m（最大0.70 m），HCK0+700村庄段参考设计水位"
                f"{ws['village_floodplain_p20_design_m']:.2f} m低于房屋地面高程{ws['village_house_ground_min_m']:.2f}～"
                f"{ws['village_house_ground_max_m']:.2f} m，归槽对照P=20%最大降幅{ws['channel_p20_max_drop_m']:.2f} m、"
                f"P=10%最大降幅{ws['channel_p10_max_drop_m']:.2f} m；因新方案起点河底{ds['start_design_bed_m']:.2f} m低于"
                f"下游箱涵（涵洞1）进口底板{ds['outlet_culvert_invert_m']:.2f} m，原水面线不可直接套用，须由罗焕恒复核接顺后更新。",
                bold_prefix="（1）治理规模清晰、新13断面清疏与防洪复核路径明确：",
            ),
            ParagraphBlock(
                f"针对全河段以②-1细砂为主的C类堤基抗冲抗渗薄弱特征，全河主推双层格宾垫（1.5×0.8+1.0×1.0 m）+"
                f"草皮护坡（占82.43%），配合局部仿木桩（6.08%）与右岸高陡段埋石砼挡墙（11.49%），全部永久坡式护岸按老师要求"
                f"优先采用1:1边坡坡比设计，并必须通过岸坡稳定计算确保稳定系数满足规范要求（局部细砂高边坡若验算不达标再按计算调缓或加固），"
                f"辅以反滤土工布与基础加深换填措施，兼顾结构柔性抗变形能力、防管涌安全与农村生态亲水景观，技术方案成熟可靠。",
                bold_prefix="（2）护岸结构选型适配地质与优先1:1稳定验算要求：",
            ),
            ParagraphBlock(
                f"按广东省2017省编规核算的指导书参考总投资为{b_map['TOTAL']:.2f}万元（主体{b_map['MAIN']:.2f}万元、专项"
                f"{b_map['SPEC']:.2f}万元，新方案工程概算及弃土费用待肖晟昱按新工程量重新核算）；"
                f"工程实施可有效保护1.1万人及0.25万亩农田安全，改善乡村水生态环境，社会、经济与生态综合效益优良，工程建设切实可行。",
                bold_prefix="（3）参考投资口径闭合、综合效益突出：",
            ),
            ParagraphBlock(
                "总体而言，本初步设计在严格遵循SL/T 619—2021与广东省中小河流治理设计指南的基础上，做到了基础资料翔实、"
                "设计红线明确（不照搬指导书参考表、全部关键设计参数按规范自主验算）、方案体系清晰（罗焕恒13断面新清疏方案"
                "与双层格宾优先1:1草皮护坡经稳定计算把关）以及跨文件口径透明可溯源，已具备指导下一阶段复核联调与审批的技术基础。"
            ),
        ),
    )

    sec_12_2 = SectionSpec(
        "12.2 原始资料跨文件差异核查与统一口径说明",
        (
            ParagraphBlock(
                f"在通读指导书、地勘报告、测量报告、工程量模板及新13断面方案联调过程中，本人牵头识别出全部{len(DISCREPANCIES)}处"
                f"跨文件细节差异、方案衔接冲突或印刷瑕疵，并在小组内建立了统一执行口径（表12.1），确保报告文字、特性表、附图与概算表全链路口径一致。"
            ),
            TableBlock(
                caption=f"表12.1  黄场坑治理工程原始资料跨文件差异核查与统一口径汇总表（共{len(DISCREPANCIES)}项）",
                headers=("序号", "差异主题", "跨文件核查发现", "本报告统一执行口径", "核实责任人"),
                rows=disc_rows,
                col_widths_cm=(1.0, 2.5, 4.4, 4.86, 1.9),
                center_align_cols=(0, 4),
                note="本表同步收录于工程特性Excel台账及附录A，供下阶段施工图审查及指导教师答疑逐项确认。",
            ),
        ),
    )

    sec_12_3 = SectionSpec(
        "12.3 下阶段设计与全组同步配合建议",
        (
            ParagraphBlock(
                "在进入施工图设计、现场实施及毕业设计第5～6周全组终稿联调前，建议重点抓好以下四项工作，并严格对照表12.2落实6名队友同步配合任务：",
                indent_chars=2,
            ),
            ParagraphBlock(
                "重点由罗焕恒复核13断面正式原表起点设计河底高程39.86 m低于下游箱涵（涵洞1）进口底板高程40.71 m的出口接顺问题"
                "以及HCK1+187/HCK1+910分区过渡与原HCK0+101.310局部低点，并重新推求更新沿程水面线；全组严格遵守“原始资料与水文数据可用、"
                "河底/岸顶高程与底宽坡比须按规范自主计算”红线；对4座重建排水涵结合实测河岸圆涵管点位与村委农田排涝渠实际出口精确放样核号。",
                bold_prefix="（1）优先复核起点接顺、分区过渡水面线与核定排水涵坐标：",
            ),
            ParagraphBlock(
                "鉴于②-1细砂层属中等透水、抗冲极差的管涌型C类堤基（基底摩擦系数通用/护岸0.45、排水涵专项0.40），"
                "设计阶段须对优先采用的1:1永久护坡坡比逐典型断面完成岸坡抗滑稳定验算确保达标；施工期间必须严格落实基坑分层降水、"
                "地勘建议临时开挖边坡控制（素填土1:1.50～1:1.75、细砂1:2.5～1:3.0、粉质黏土1:1.5～1:1.75）、基底换填及300 g/m²反滤土工布满铺搭接验收。",
                bold_prefix="（2）严控1:1护坡稳定验算与细砂堤基防渗换填安全：",
            ),
            ParagraphBlock(
                "建议地方政府及早启动施工营造区、临时便道及局部扩坡征地协调，确保主体工程抢抓枯水期连续施工并于主汛期"
                "来临前完成格宾护脚与桥3主体度汛节点，同时将草皮护坡养护与河长制日常保洁纳入村镇长效管护考核。",
                bold_prefix="（3）抢抓枯水期窗口并落实长效管护：",
            ),
            ParagraphBlock(
                "在本毕业设计第5～6周小组联调阶段，各队友应按表12.2所列同步配合事项完成新13断面与优先1:1坡比对应图纸、计算书与定稿章节，"
                "将定稿 .docx 放入 chapters/ 热插拔目录后触发统稿脚本重新合流输出终版文档，并在Word中执行自动目录域刷新（F9）与逐页人工复核，确保答辩交付零差错。",
                bold_prefix="（4）对照全组配合清单完成新方案联动与热插拔终审：",
            ),
            TableBlock(
                caption="表12.2  新13断面与优先1:1坡比方案全组6名队友同步配合事项清单",
                headers=("序号", "队友姓名", "学号", "责任章节", "新方案同步配合事项"),
                rows=sync_rows,
                col_widths_cm=(1.0, 1.6, 2.1, 3.1, 6.86),
                center_align_cols=(0, 1, 2),
                note="罗焕恒学号已补齐为2413070331；其余队友学号待补充。本清单与附录B附表B.2保持单一数据源同步。",
            ),
        ),
    )

    return ChapterSpec(
        chapter_no=12,
        title="第12章 结论与建议",
        owner=STUDENT_INFO.name,
        dropin_filename=None,
        sections=(sec_12_1, sec_12_2, sec_12_3),
    )


def _build_characteristics_table(caption: str) -> TableBlock:
    rows: list[tuple[str, str, str, str, str]] = []
    for sec in CHARACTERISTICS_SECTIONS:
        rows.append((sec.section_no, f"【{sec.title}】", "", "", ""))
        for item in sec.items:
            rows.append((item.code, item.name, item.unit, item.value, item.remark))
    return TableBlock(
        caption=caption,
        headers=("序号", "项目名称", "单位", "数量 / 指标", "备注与数据来源"),
        rows=tuple(rows),
        col_widths_cm=(1.1, 3.8, 1.5, 4.16, 4.1),
        center_align_cols=(0, 2),
        note="表内标有“[待...]”者为队友专业定量接口待定稿核对项，其余为指导书/地勘/测量及罗焕恒13断面原表冻结口径。",
    )


def _budget_by_code() -> dict[str, float]:
    items = BUDGET_TABLE["items"]
    return {
        "P1": next(i.total_wan for i in items if i.part_code == "P1" and i.is_subtotal),
        "P4": next(i.total_wan for i in items if i.part_code == "P4" and i.is_subtotal),
        "P5": next(i.total_wan for i in items if i.part_code == "P5" and i.is_subtotal),
        "SUB": next(i.total_wan for i in items if i.part_code == "SUB"),
        "RES": next(i.total_wan for i in items if i.part_code == "RES"),
        "MAIN": next(i.total_wan for i in items if i.part_code == "MAIN"),
        "SPEC": next(i.total_wan for i in items if i.part_code == "SPEC" and i.is_subtotal),
        "SPEC_LAND": next(i.total_wan for i in items if i.part_code == "SPEC" and i.seq == "一"),
        "SPEC_SWC": next(i.total_wan for i in items if i.part_code == "SPEC" and i.seq == "二"),
        "TOTAL": next(i.total_wan for i in items if i.part_code == "TOTAL"),
    }


def _count_blocks_cjk(blocks: Sequence[ContentBlock]) -> int:
    count = 0
    for blk in blocks:
        if isinstance(blk, ParagraphBlock):
            count += _count_cjk(blk.text) + _count_cjk(blk.bold_prefix or "")
        elif isinstance(blk, TableBlock):
            count += _count_cjk(blk.caption) + _count_cjk(blk.note)
        elif isinstance(blk, FigureBlock):
            count += _count_cjk(blk.caption)
    return count


def _count_cjk(text: str) -> int:
    return sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
