// 毕业设计分工责任报告 Typst 模板
// 排版规范参照《水利工程学院学生毕业设计说明书（论文）文本格式要求及排版案例》
// 开源排版设计参考：
// - typst/typst (Apache-2.0): https://github.com/typst/typst
// - nju-lug/modern-nju-thesis (MIT): https://github.com/nju-lug/modern-nju-thesis
// - tuna/thuthesis-typst (MIT): https://github.com/tuna/thuthesis-typst

#let data = json(bytes(sys.inputs.data))
#let meta = data.meta
#let summary = data.workload_summary

#let font-serif = ("Noto Serif CJK SC", "Songti SC", "SimSun")
#let font-sans = ("Noto Sans CJK SC", "PingFang SC", "SimHei")

#let navy = rgb("#1B365D")
#let steel = rgb("#2B5B84")
#let cyan = rgb("#3A8FB7")
#let amber = rgb("#E08E45")
#let sage = rgb("#5B9A68")
#let tint-bg = rgb("#F4F7FB")
#let callout-bg = rgb("#EEF4FA")
#let warn-bg = rgb("#FDF6EC")
#let warn-border = rgb("#D9822B")
#let border-gray = rgb("#CBD5E1")
#let ink = rgb("#1E293B")
#let muted = rgb("#526071")

#let cn-digits = ("零", "一", "二", "三", "四", "五", "六", "七", "八", "九", "十")
#let zh-numbering(..nums) = {
  let arr = nums.pos()
  if arr.len() == 1 {
    "第" + cn-digits.at(arr.at(0)) + "章"
  } else {
    arr.map(str).join(".")
  }
}

#let fmt-dev(v) = {
  if v > 0 { "+" + str(v) + "%" } else { str(v) + "%" }
}

#set document(
  title: meta.project_name + "——" + meta.doc_title,
  author: meta.class_name + "毕业设计项目组",
)

// 学院排版要求：A4 纸张，页边距上下 2.54cm、左右 3.17cm、页眉 1.5cm、页脚 1.75cm
#set page(
  paper: "a4",
  margin: (top: 2.54cm, bottom: 2.54cm, left: 3.17cm, right: 3.17cm),
  header-ascent: 0.7cm,
  footer-descent: 0.65cm,
)

#set text(
  font: font-serif,
  size: 10.5pt,
  fill: ink,
  lang: "zh",
  region: "cn",
  cjk-latin-spacing: auto,
)

#set par(
  leading: 0.78em,
  spacing: 0.8em,
  first-line-indent: (amount: 2em, all: true),
  justify: true,
)

#set heading(numbering: zh-numbering)

#show heading.where(level: 1): it => {
  if it.numbering == none {
    it
  } else {
    v(10pt, weak: true)
    block(
      width: 100%,
      sticky: true,
      below: 10pt,
      stroke: (bottom: 1.2pt + navy),
      inset: (bottom: 5pt),
    )[
      #set par(first-line-indent: 0pt, justify: false)
      #text(font: font-sans, size: 14pt, weight: "bold", fill: navy)[#it]
    ]
  }
}

#show heading.where(level: 2): it => {
  v(8pt, weak: true)
  block(sticky: true, below: 6pt)[
    #set par(first-line-indent: 0pt, justify: false)
    #text(font: font-sans, size: 11.5pt, weight: "bold", fill: steel)[#it]
  ]
}

#let table-caption(label-text) = {
  v(6pt, weak: true)
  block(width: 100%, sticky: true, below: 4pt)[
    #set par(first-line-indent: 0pt, justify: false)
    #align(center, text(font: font-sans, size: 9.5pt, weight: "bold", fill: navy)[#label-text])
  ]
}

#let figure-caption(label-text) = {
  v(4pt, weak: true)
  block(width: 100%, above: 3pt, below: 8pt)[
    #set par(first-line-indent: 0pt, justify: false)
    #align(center, text(font: font-sans, size: 9.5pt, weight: "bold", fill: navy)[#label-text])
  ]
}

#let info-callout(title, body) = {
  v(4pt, weak: true)
  block(
    width: 100%,
    breakable: false,
    fill: callout-bg,
    stroke: (left: 3pt + steel, top: 0.4pt + border-gray, right: 0.4pt + border-gray, bottom: 0.4pt + border-gray),
    radius: (right: 3pt),
    inset: (x: 10pt, y: 8pt),
  )[
    #set par(first-line-indent: 0pt, leading: 0.65em, spacing: 0.45em)
    #text(font: font-sans, size: 9.5pt, weight: "bold", fill: navy)[#title]
    #v(2pt)
    #text(size: 9.2pt, fill: ink)[#body]
  ]
  v(4pt, weak: true)
}

// ============================================================
// 扉页（封面，无页眉页脚）
// ============================================================
#set page(header: none, footer: none)

#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false)
  #v(1.2cm)
  #align(center)[
    #text(font: font-sans, size: 16pt, weight: "bold", fill: navy, tracking: 2pt)[#meta.school]
    #v(4pt)
    #text(font: font-sans, size: 13pt, weight: "bold", fill: steel, tracking: 3pt)[#meta.college]
    #v(0.8cm)
    #line(length: 82%, stroke: 1.6pt + navy)
    #v(2pt)
    #line(length: 82%, stroke: 0.5pt + steel)
    #v(1.4cm)
    #text(font: font-sans, size: 22pt, weight: "bold", fill: navy, tracking: 2pt)[#meta.academic_year 毕业设计分工责任报告]
    #v(0.7cm)
    #block(
      width: 90%,
      fill: tint-bg,
      stroke: (top: 1pt + steel, bottom: 1pt + steel),
      inset: (x: 14pt, y: 12pt),
    )[
      #text(font: font-serif, size: 15pt, weight: "bold", fill: ink)[#meta.project_name]
    ]
    #v(1.8cm)

    #box(width: 84%)[
      #table(
        columns: (3.6cm, 1fr),
        inset: (x: 8pt, y: 7pt),
        align: (right + horizon, left + horizon),
        stroke: (x, y) => (
          bottom: if x == 1 { 0.7pt + muted } else { none },
          top: none,
          left: none,
          right: none,
        ),
        [#text(font: font-sans, size: 11.5pt, weight: "bold", fill: navy)[专业班级：]],
        [#text(font: font-serif, size: 11.5pt)[#meta.class_name（水利水电建筑工程）]],

        [#text(font: font-sans, size: 11.5pt, weight: "bold", fill: navy)[项目组长：]],
        [#text(font: font-serif, size: 11.5pt)[#meta.leader_display]],

        [#text(font: font-sans, size: 11.5pt, weight: "bold", fill: navy)[小组成员：]],
        [#text(font: font-serif, size: 11.5pt)[#data.members.slice(0, 4).map(m => m.name).join("、")、\ #data.members.slice(4).map(m => m.name).join("、")（共 #summary.member_count 人）]],

        [#text(font: font-sans, size: 11.5pt, weight: "bold", fill: navy)[设计周期：]],
        [#text(font: font-serif, size: 11.5pt)[第 1 周～第 #meta.total_weeks 周（合计 #summary.total_hours 标准工时，人均 #summary.mean_hours 工时）]],

        [#text(font: font-sans, size: 11.5pt, weight: "bold", fill: navy)[指导教师：]],
        [#text(font: font-serif, size: 11.5pt)[#meta.advisor_display]],

        [#text(font: font-sans, size: 11.5pt, weight: "bold", fill: navy)[编制日期：]],
        [#text(font: font-serif, size: 11.5pt)[#meta.report_date]],
      )
    ]

    #v(2.0cm)
    #text(font: font-serif, size: 10pt, fill: muted)[依据：《1-毕业设计指导书-24水工4班-2026.11.21》及学院毕业设计格式规范编制]
  ]
]

#pagebreak()

// ============================================================
// 目录页（罗马页码）
// ============================================================
#counter(page).update(1)
#set page(
  header: none,
  footer: align(center, text(font: font-serif, size: 9pt, fill: muted, context counter(page).display("I"))),
)

#show outline.entry.where(level: 1): it => {
  v(4pt, weak: true)
  text(font: font-sans, size: 10.5pt, weight: "bold", fill: navy)[#it]
}
#show outline.entry.where(level: 2): it => {
  text(font: font-serif, size: 10pt, fill: ink)[#it]
}

#block(width: 100%, below: 12pt)[
  #set par(first-line-indent: 0pt, justify: false)
  #align(center, text(font: font-sans, size: 15pt, weight: "bold", fill: navy)[目　　录])
]

#outline(
  title: none,
  indent: 1.6em,
  depth: 2,
)

#pagebreak()

// ============================================================
// 正文开始（从第 1 页起编阿拉伯页码并启用页眉）
// ============================================================
#counter(page).update(1)
#set page(
  header: block(width: 100%, stroke: (bottom: 0.6pt + border-gray), inset: (bottom: 4pt))[
    #set par(first-line-indent: 0pt)
    #align(center, text(font: font-serif, size: 9pt, fill: muted)[#meta.header_text])
  ],
  footer: align(
    center,
    text(font: font-serif, size: 9pt, fill: muted)[
      #context [第 #counter(page).display("1") 页　共 #counter(page).final().first() 页]
    ],
  ),
)

// ============================================================
// 第一章 工程概况与分工编制依据
// ============================================================
= 工程概况与分工编制依据

== 工程概况与核心设计参数

本次毕业设计课题为《#meta.project_name》，工程位于广州市从化区城郊街道。该区域属亚热带季风气候，暴雨集中、洪水“峰大流急”，现状河道草木丛生、泥沙淤积、局部卡口壅水明显，部分天然土质岸坡冲刷崩塌严重。工程建设任务以提高河道行洪排涝能力及稳定河岸为主，兼顾改善农村水生态环境与人居环境。

根据《1-毕业设计指导书-24水工4班-2026.11.21.doc》及配套地勘、测量报告，全组所有专业设计、制图、工程量量测与造价核算均须严格统一于表 1-1 所列核心控制指标。

#table-caption("表 1-1  黄场坑治理工程核心设计指标与资料依据一览表")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.6em)
  #table(
    columns: (2.5cm, 2.5cm, 1fr, 2.5cm),
    inset: (x: 5pt, y: 5pt),
    align: (left + horizon, left + horizon, left + horizon, left + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8.8pt, weight: "bold", fill: white)[类别],
      text(font: font-sans, size: 8.8pt, weight: "bold", fill: white)[控制项],
      text(font: font-sans, size: 8.8pt, weight: "bold", fill: white)[核定设计指标与技术参数],
      text(font: font-sans, size: 8.8pt, weight: "bold", fill: white)[资料来源],
    ),
    ..data.engineering_indicators.map(item => (
      text(font: font-sans, size: 8.5pt, weight: "bold", fill: navy)[#item.category],
      text(size: 8.5pt)[#item.item],
      text(size: 8.5pt)[#item.value],
      text(size: 8.2pt, fill: muted)[#item.source],
    )).flatten(),
    table.hline(stroke: 1.3pt + navy),
  )
]

== 分工编制依据与基本原则

本分工责任报告严格遵循以下设计依据与学院规范：《水利水电工程初步设计报告编制规程》（SL/T 619-2021）、《堤防工程设计规范》（GB 50286-2013）、《广东省中小河流治理工程设计指南（最新版 2019.9）》、广东省水利厅《广东省水利工程设计概（估）算编制规定》（粤水建管【2017】37 号），以及《水利工程学院学生毕业设计说明书（论文）文本格式要求及排版案例（2024.11.22）》。

针对指导书“每组不少于 5 人，按图件制作、工程布置、施工组织、岸坡稳定、工程量计算和概算等分工，且每人提交 1 份完整毕业设计成果报告”的要求，本组 7 人（#data.members.map(m => m.name).join("、")）按以下四项原则完成任务拆解：

1. #strong[全覆盖零遗漏]：指导书要求的 9 项核心工作内容、4 类应提交设计成果及 SL/T 619-2021 对应章节均明确唯一第一责任人。
2. #strong[拆重均摊防过载]：将工作量最大的“CAD 制图”（拆为地理位置图、总平面图、纵断面与结构大样、200 m 间距 13 个控制横断面、施工总平面图）与“核心计算”（拆为水文地勘参数复核、冲刷计算、岸坡稳定三类验算、平均断面算量、概算核编）解耦分配，确保 7 人任务量高度均衡。
3. #strong[上下游接口闭环]：明确数据提供方、接收方与冻结时间节点，避免“图未定稿导致算量与概算停摆”。
4. #strong[交叉互审责任到人]：为每位成员指定独立校核人（校核人与主责人互不重叠），保证数据、公式、图纸与排版口径全程一致。

// ============================================================
// 第二章 7 人核心分工与职责矩阵
// ============================================================
= 7 人核心分工与职责矩阵

== 团队组织架构与总分工矩阵

项目组暂由名单首位成员 #meta.leader_display 统筹进度协调与统稿排版，其余 6 名成员分别担任水文地质与总平面、工程布置与结构设计、横断面制图与算量、岸坡稳定分析、施工组织与工程管理、投资概算与环保水保专项负责人。全员核心职责与互审矩阵见表 2-1。

#table-caption("表 2-1  24水工4班毕业设计 7 人核心分工与交叉互审总表")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.56em)
  #set table.cell(breakable: false)
  #table(
    columns: (0.95cm, 1.35cm, 2.35cm, 3.25cm, 3.15cm, 2.35cm, 1.26cm),
    inset: (x: 4pt, y: 4.5pt),
    align: (center + horizon, center + horizon, left + horizon, left + horizon, left + horizon, left + horizon, center + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[序号],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[姓名],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[角色定位],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[主责报告章节],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[核心计算/分析],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[图件与表格],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[校核人],
    ),
    ..data.members.map(m => (
      text(size: 8pt)[#m.seq],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: navy)[#m.name],
      text(size: 7.8pt)[#m.role],
      text(size: 7.8pt)[#m.chapters],
      text(size: 7.8pt)[#m.calculations],
      text(size: 7.8pt)[#m.drawings_tables],
      text(font: font-sans, size: 8pt, fill: steel)[#m.reviewed_by],
    )).flatten(),
    table.hline(stroke: 1.3pt + navy),
  )
]

== 指导书应提交成果归属映射

对照《1-毕业设计指导书》第二部分规定的四大设计成果，明确各类交付物的牵头责任人与协同配合人（见表 2-2），确保最终归档资料齐全规范。其中《工程设计概算书》虽在指导书第二部分标注“非必须”，但在工作内容与第 1 周分工清单中均明确列入，因此纳入肖晟昱主责范围作为重要完整性附件。

#table-caption("表 2-2  指导书四大应提交成果与责任归属对应表")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.58em)
  #table(
    columns: (1.35cm, 3.6cm, 4.95cm, 2.3cm, 2.46cm),
    inset: (x: 4.5pt, y: 5pt),
    align: (center + horizon, left + horizon, left + horizon, left + horizon, left + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[编号],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[应提交设计成果名称],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[内容与深度要求],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[牵头责任人],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[协同配合],
    ),
    ..data.deliverables.map(d => (
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[#d.id],
      text(font: font-sans, size: 8.2pt, weight: "bold")[#d.name],
      text(size: 8pt)[#d.requirement],
      text(font: font-sans, size: 8pt, fill: steel)[#d.lead],
      text(size: 8pt)[#d.contributors],
    )).flatten(),
    table.hline(stroke: 1.3pt + navy),
  )
]

// ============================================================
// 第三章 工作量量化模型与均衡性评估
// ============================================================
= 工作量量化模型与均衡性评估

== 四维度定量评估口径

为客观验证 7 人任务量“大体相同”，避免仅凭定性描述出现隐性苦乐不均，本报告结合 6 周总周期（按人均每周约 10 标准工时计）建立四维度工作量量化模型：

- #strong[报告撰写与资料整理]（难度系数 1.00）：含原始报告消化、正文编制、条款综述与图表说明撰写；
- #strong[工程计算与分析]（难度系数 1.10）：含水文/地勘参数复核、冲刷计算、岸坡稳定公式验算、平均断面工程量量测与概算套算；
- #strong[CAD 制图与工程制表]（难度系数 1.10）：含高清卫星底图+CAD 轴线地理位置图、1:500 平面图、纵断面、结构大样、13 个控制横断面、施工平面图与 Excel 建模；
- #strong[统筹校核与统稿排版]（难度系数 1.00）：含进度协调、上下游数据互审、专家辅导整改记录与学院格式终检。

== 7 人工作量核算表与统计学检验

全组 6 周总投入 #strong[#summary.total_hours 标准工时]（人均 #strong[#summary.mean_hours h]），各成员分项工时、占比及综合加权分值见表 3-1。

#table-caption("表 3-1  7 人分项工时、占比与难度加权均衡性核算表")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.56em)
  #table(
    columns: (1.65cm, 1.3cm, 1.3cm, 1.5cm, 1.4cm, 1.35cm, 1.45cm, 1.45cm, 1.55cm, 1.71cm),
    inset: (x: 3.5pt, y: 4.5pt),
    align: (center + horizon, right + horizon, right + horizon, right + horizon, right + horizon, right + horizon, right + horizon, right + horizon, right + horizon, right + horizon),
    fill: (x, y) => if y == 0 { navy } else if y == data.members.len() + 1 { callout-bg } else if calc.odd(y) { white } else { tint-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 or y == data.members.len() + 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[姓名],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[撰写(h)],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[计算(h)],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[制图表(h)],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[校核(h)],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[总工时],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[工时占比],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[均值偏差],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[加权分],
      text(font: font-sans, size: 8pt, weight: "bold", fill: white)[加权偏差],
    ),
    ..data.members.map(m => (
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[#m.name],
      text(size: 8.2pt)[#m.hours_writing],
      text(size: 8.2pt)[#m.hours_calculation],
      text(size: 8.2pt)[#m.hours_drawing],
      text(size: 8.2pt)[#m.hours_coordination],
      text(font: font-sans, size: 8.2pt, weight: "bold")[#m.total_hours],
      text(size: 8.2pt)[#m.share_pct%],
      text(size: 8.2pt, fill: steel)[#fmt-dev(m.dev_pct)],
      text(size: 8.2pt)[#m.weighted_score],
      text(size: 8.2pt, fill: steel)[#fmt-dev(m.weighted_dev_pct)],
    )).flatten(),
    text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[合计/均值],
    text(font: font-sans, size: 8.2pt, weight: "bold")[#summary.total_writing_hours],
    text(font: font-sans, size: 8.2pt, weight: "bold")[#summary.total_calculation_hours],
    text(font: font-sans, size: 8.2pt, weight: "bold")[#summary.total_drawing_hours],
    text(font: font-sans, size: 8.2pt, weight: "bold")[#summary.total_coordination_hours],
    text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[#summary.total_hours],
    text(font: font-sans, size: 8.2pt, weight: "bold")[100.0%],
    text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[均 #summary.mean_hours],
    text(font: font-sans, size: 8.2pt, weight: "bold")[#summary.total_weighted_score],
    text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[CV #summary.cv_weighted_pct%],
    table.hline(stroke: 1.3pt + navy),
  )
]

#v(4pt)
#grid(
  columns: (1fr, 1fr, 1fr, 1fr),
  column-gutter: 6pt,
  ..((
    ("纯工时极差", str(summary.min_hours) + "～" + str(summary.max_hours) + " h", "最大/最小比 " + str(summary.max_min_ratio)),
    ("工时均值偏差", fmt-dev(summary.min_dev_pct) + "～" + fmt-dev(summary.max_dev_pct), "远优于 ±5% 控制红线"),
    ("工时变异系数", str(summary.cv_hours_pct) + "%", "标准差仅 " + str(summary.std_hours) + " h"),
    ("加权分偏差", fmt-dev(summary.min_weighted_dev_pct) + "～" + fmt-dev(summary.max_weighted_dev_pct), "加权 CV " + str(summary.cv_weighted_pct) + "%"),
  ).map(card => block(
    width: 100%,
    breakable: false,
    fill: tint-bg,
    stroke: (top: 2pt + steel, left: 0.4pt + border-gray, right: 0.4pt + border-gray, bottom: 0.4pt + border-gray),
    radius: (bottom: 3pt),
    inset: (x: 6pt, y: 6pt),
  )[
    #set par(first-line-indent: 0pt, justify: false)
    #align(center)[
      #text(font: font-sans, size: 8pt, fill: muted)[#card.at(0)]
      #v(2pt)
      #text(font: font-sans, size: 9.8pt, weight: "bold", fill: navy)[#card.at(1)]
      #v(1pt)
      #text(size: 7.5pt, fill: steel)[#card.at(2)]
    ]
  ]))
)

== 工作量均衡性可视化对比

图 3-1 直观展示了 7 名成员在四个工作维度上的堆叠工时构成。红色虚线代表全组人均工时基准（#summary.mean_hours h），7 根柱体末端高度几乎齐平，体现“总工时高度一致、各有所长、协同互补”的分配特征。

#let chart-max = 70.0
#let track-w = 9.2cm
#let mean-x = (summary.mean_hours / chart-max) * track-w

#block(
  width: 100%,
  breakable: false,
  fill: white,
  stroke: 0.6pt + border-gray,
  radius: 4pt,
  inset: (x: 10pt, y: 9pt),
)[
  #set par(first-line-indent: 0pt, justify: false)
  // 图例行
  #align(center)[
    #stack(
      dir: ltr,
      spacing: 12pt,
      ..((
        (steel, "报告撰写"),
        (cyan, "工程计算"),
        (amber, "CAD制图/制表"),
        (sage, "统筹/校核/排版"),
      ).map(leg => box(
        stack(
          dir: ltr,
          spacing: 4pt,
          align(horizon, rect(width: 9pt, height: 9pt, radius: 1.5pt, fill: leg.at(0))),
          align(horizon, text(font: font-sans, size: 8.2pt, fill: ink)[#leg.at(1)]),
        )
      ))),
      box(
        stack(
          dir: ltr,
          spacing: 4pt,
          align(horizon, line(length: 12pt, stroke: (paint: rgb("#C0392B"), thickness: 1.1pt, dash: "dashed"))),
          align(horizon, text(font: font-sans, size: 8.2pt, fill: rgb("#C0392B"))[人均基准（#summary.mean_hours h）]),
        )
      ),
    )
  ]
  #v(8pt)

  // 7 条成员堆叠柱
  #for m in data.members {
    let w1 = (m.hours_writing / chart-max) * track-w
    let w2 = (m.hours_calculation / chart-max) * track-w
    let w3 = (m.hours_drawing / chart-max) * track-w
    let w4 = (m.hours_coordination / chart-max) * track-w

    grid(
      columns: (1.5cm, track-w, 1fr),
      column-gutter: 5pt,
      align: (right + horizon, left + horizon, left + horizon),
      text(font: font-sans, size: 8.8pt, weight: "bold", fill: navy)[#m.name],
      box(width: track-w, height: 18pt, fill: tint-bg, radius: 2pt)[
        #place(top + left)[
          #stack(
            dir: ltr,
            rect(width: w1, height: 18pt, inset: 0pt, fill: steel, align(center + horizon, if m.hours_writing >= 7 { text(fill: white, size: 7.5pt, font: font-sans, weight: "bold")[#m.hours_writing] })),
            rect(width: w2, height: 18pt, inset: 0pt, fill: cyan, align(center + horizon, if m.hours_calculation >= 6 { text(fill: white, size: 7.5pt, font: font-sans, weight: "bold")[#m.hours_calculation] })),
            rect(width: w3, height: 18pt, inset: 0pt, fill: amber, align(center + horizon, if m.hours_drawing >= 7 { text(fill: white, size: 7.5pt, font: font-sans, weight: "bold")[#m.hours_drawing] })),
            rect(width: w4, height: 18pt, inset: 0pt, fill: sage, align(center + horizon, if m.hours_coordination >= 6 { text(fill: white, size: 7.5pt, font: font-sans, weight: "bold")[#m.hours_coordination] })),
          )
        ]
        #place(top + left, dx: mean-x)[
          #line(start: (0pt, -2pt), end: (0pt, 20pt), stroke: (paint: rgb("#C0392B"), thickness: 1pt, dash: "dashed"))
        ]
      ],
      text(font: font-sans, size: 8pt, fill: ink)[
        #strong[#(m.total_hours)h] #text(fill: muted)[(#m.share_pct%, #fmt-dev(m.dev_pct))]
      ],
    )
    v(4.5pt)
  }

  // 底部刻度轴
  #grid(
    columns: (1.5cm, track-w, 1fr),
    column-gutter: 5pt,
    [],
    box(width: track-w, height: 14pt, stroke: (top: 0.7pt + muted))[
      #for tick in (0, 10, 20, 30, 40, 50, 60, 70) {
        let tx = (tick / chart-max) * track-w
        place(top + left, dx: tx)[
          #line(start: (0pt, 0pt), end: (0pt, 3pt), stroke: 0.6pt + muted)
        ]
        place(top + left, dx: tx - if tick == 0 { 2pt } else { 8pt }, dy: 4pt)[
          #text(size: 7.5pt, fill: muted)[#(tick)h]
        ]
      }
    ],
    [],
  )
]
#figure-caption("图 3-1  7 名成员四维度工作量堆叠对比图（含人均工时基准虚线）")

// ============================================================
// 第四章 成员个人详细职责与验收标准
// ============================================================
#pagebreak(weak: true)
= 成员个人详细职责与验收标准

为确保每名成员拿表即可直接开工，本章逐人明确主责报告章节、核心工程计算、CAD 图件/表格交付物、交叉互审关系及阶段验收标准。

#for m in data.members {
  block(
    width: 100%,
    breakable: false,
    stroke: 0.7pt + border-gray,
    radius: 4pt,
    clip: true,
    below: 7pt,
  )[
    #set par(first-line-indent: 0pt, justify: false, leading: 0.56em)
    // 卡片顶栏
    #block(width: 100%, fill: navy, inset: (x: 8pt, y: 5pt))[
      #grid(
        columns: (1fr, auto),
        column-gutter: 8pt,
        align: (left + horizon, right + horizon),
        text(font: font-sans, size: 9pt, weight: "bold", fill: white)[成员 #m.seq：#m.name　|　#m.role],
        text(font: font-sans, size: 8pt, fill: rgb("#D8E6F5"))[#(m.total_hours)h | #m.share_pct% | 加权 #m.weighted_score 分],
      )
    ]
    // 卡片明细
    #table(
      columns: (2.6cm, 1fr),
      inset: (x: 7.5pt, y: 4.2pt),
      align: (left + top, left + top),
      fill: (x, y) => if x == 0 { tint-bg } else { white },
      stroke: (x, y) => (
        top: if y == 0 { none } else { 0.4pt + border-gray },
        bottom: none,
        left: none,
        right: if x == 0 { 0.4pt + border-gray } else { none },
      ),
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: navy)[主责报告章节],
      text(size: 8.5pt)[#m.chapters],

      text(font: font-sans, size: 8.3pt, weight: "bold", fill: navy)[工程计算/分析],
      text(size: 8.5pt)[#m.calculations],

      text(font: font-sans, size: 8.3pt, weight: "bold", fill: navy)[图件与表格],
      text(size: 8.5pt)[#m.drawings_tables],

      text(font: font-sans, size: 8.3pt, weight: "bold", fill: navy)[交叉互审关系],
      text(size: 8.5pt)[负责校核：#m.reviewer_of；本岗成果由 #strong[#m.reviewed_by] 交叉校核。],

      text(font: font-sans, size: 8.3pt, weight: "bold", fill: navy)[工时拆解与验收],
      text(size: 8.5pt)[撰写 #m.hours_writing h + 计算 #m.hours_calculation h + 制图制表 #m.hours_drawing h + 校核 #m.hours_coordination h。#strong[验收标准]：#m.acceptance_criteria],
    )
  ]
}

// ============================================================
// 第五章 6 周协同进度计划与专业接口管理
// ============================================================
#pagebreak(weak: true)
= 6 周协同进度计划与专业接口管理

== 6 周协同进度甘特图与阶段里程碑

严格对齐《1-毕业设计指导书》第 1 周（分组与资料消化）、第 2～5 周（方案确定、专业设计计算制图与答疑）、第 6 周（校外专家辅导、统稿与答辩准备）三阶段要求，制定全组 6 周协同进度甘特图（图 5-1）及四大关键控制里程碑（表 5-1）。

#block(width: 100%, breakable: false)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.52em)
  #table(
    columns: (5.2cm, 1fr, 1fr, 1fr, 1fr, 1fr, 1fr),
    inset: (x: 4pt, y: 4.5pt),
    align: (left + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon, center + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: 0.45pt + border-gray,
    table.header(
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[阶段任务与责任人],
      ..range(1, 7).map(w => text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[第#(w)周]),
    ),
    ..data.schedule_tasks.map(t => {
      let span = t.end_week - t.start_week + 1
      let span-label = if t.start_week == t.end_week { "W" + str(t.start_week) } else { "W" + str(t.start_week) + "–W" + str(t.end_week) }
      (
        [#text(font: font-sans, size: 8pt, weight: "bold", fill: navy)[#t.phase] #text(size: 7.6pt, fill: steel)[（#t.owner）] \ #text(size: 7.7pt, fill: ink)[#t.task]],
        ..range(1, t.start_week).map(_ => []),
        table.cell(
          colspan: span,
          inset: (x: 3pt, y: 4pt),
          box(
            width: 100%,
            height: 16pt,
            radius: 3pt,
            fill: rgb(t.color),
            align(center + horizon, text(font: font-sans, size: 7.8pt, weight: "bold", fill: white)[#span-label]),
          ),
        ),
        ..range(t.end_week + 1, 7).map(_ => []),
      )
    }).flatten(),
  )
]
#figure-caption("图 5-1  黄场坑治理工程毕业设计 6 周协同进度甘特图")
#v(6pt)
#table-caption("表 5-1  毕业设计四大关键里程碑控制表")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.58em)
  #table(
    columns: (1.1cm, 4.1cm, 1fr),
    inset: (x: 5pt, y: 4.5pt),
    align: (center + horizon, left + horizon, left + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[节点],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[里程碑名称],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[冻结条件与交付验收要求],
    ),
    ..data.milestones.map(ms => (
      text(font: font-sans, size: 8.5pt, weight: "bold", fill: steel)[#ms.code],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: navy)[#ms.name],
      text(size: 8.3pt)[#ms.criteria],
    )).flatten(),
    table.hline(stroke: 1.3pt + navy),
  )
]

== 跨专业上下游数据交接接口清单

水利工程初步设计具有强专业耦合特性（地勘参数制约稳定计算，横断面制约工程量，工程量制约施工土石方平衡与投资概算）。全组严格执行表 5-2 所列 6 项核心交接接口，做到“按期交接、签字确认、变更联动”。

#table-caption("表 5-2  跨专业上下游数据与图件交接接口清单")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.56em)
  #set table.cell(breakable: false)
  #table(
    columns: (1.5cm, 1.85cm, 5.55cm, 1.65cm, 1fr),
    inset: (x: 4.5pt, y: 4.5pt),
    align: (center + horizon, center + horizon, left + horizon, center + horizon, left + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[提供方],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[接收方],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[交接数据 / 图件内容],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[截止节点],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: white)[核验要点],
    ),
    ..data.handoff_interfaces.map(h => (
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[#h.from_member],
      text(font: font-sans, size: 8.2pt, fill: steel)[#h.to_member],
      text(size: 8.1pt)[#h.artifact],
      text(font: font-sans, size: 8pt, weight: "bold")[#h.deadline],
      text(size: 8pt)[#h.check_point],
    )).flatten(),
    table.hline(stroke: 1.3pt + navy),
  )
]

// ============================================================
// 第六章 原始资料差异核验与风险预案
// ============================================================
= 原始资料差异核验与风险预案

== 原始资料跨文件差异核验清单

在对《1-毕业设计指导书》《01地勘报告-A3.doc》《4-工程量计算表.xlsx》等全套原始资料进行交叉通读后，识别出 #data.discrepancy_notes.len() 处细节口径差异与核心设计约束（见表 6-1）。全组按表中“统一执行口径”执行，并由对应责任人在第 1 周答疑中向指导教师复核确认，避免各章节前后打架。

#table-caption("表 6-1  原始资料已识别差异及统一执行口径核验表")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.56em)
  #table(
    columns: (2.55cm, 4.95cm, 4.95cm, 2.21cm),
    inset: (x: 4.5pt, y: 5pt),
    align: (left + horizon, left + horizon, left + horizon, center + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { warn-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[差异项],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[跨文件核查发现],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[本组统一执行口径],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[核实责任人],
    ),
    ..data.discrepancy_notes.map(d => (
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[#d.topic],
      text(size: 8.1pt)[#d.detail],
      text(size: 8.1pt)[#d.convention],
      text(font: font-sans, size: 8.1pt, fill: steel)[#d.owner],
    )).flatten(),
    table.hline(stroke: 1.3pt + navy),
  )
]

== 进度与技术风险防控预案

针对 6 周毕业设计中易发生的制图延误、计算返工与格式混乱三类高频风险，预先制定触发条件与处置对策（表 6-2）。

#table-caption("表 6-2  毕业设计关键风险识别与应对预案表")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.58em)
  #table(
    columns: (3.8cm, 1.1cm, 1fr),
    inset: (x: 5pt, y: 5pt),
    align: (left + horizon, center + horizon, left + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[风险场景],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[等级],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[预防与应急处置措施],
    ),
    ..data.risk_measures.map(r => (
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: navy)[#r.risk],
      text(font: font-sans, size: 8.2pt, weight: "bold", fill: if r.impact == "高" { rgb("#C0392B") } else { warn-border })[#r.impact],
      text(size: 8.2pt)[#r.mitigation],
    )).flatten(),
    table.hline(stroke: 1.3pt + navy),
  )
]

// ============================================================
// 第七章 双轨提交机制、质量控制与排版规范
// ============================================================
#pagebreak(weak: true)
= 双轨提交机制、质量控制与排版规范

== “小组共享 + 个人独立报告”双轨执行细则

《1-毕业设计指导书》明确规定：“分组开展毕业设计，每人提交一份毕业设计成果报告……除了分工内容外，其余报告内容每个人需自行完成。”同时《学院格式要求》规定正文总字数不少于 #meta.min_individual_words 字。为此，全组统一执行以下双轨制度：

#info-callout("双轨协同与防雷同核心约定")[
  #for (idx, rule) in data.dual_track_rules.enumerate() {
    [#strong[（#(idx + 1)）] #rule]
    if idx < data.dual_track_rules.len() - 1 { linebreak() }
  }
]

== 学院毕业设计格式与排版验收清单

全员个人版毕业设计报告及统稿终版均须严格对照《5-水利工程学院毕业设计论文格式要求及排版案例-2024.11.22.docx》完成表 7-1 所列 6 大项格式核查，由冯宇浩在第 6 周组织终审签收。

#table-caption("表 7-1  水利工程学院毕业设计排版格式验收清单")
#block(width: 100%)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.58em)
  #table(
    columns: (3.0cm, 1fr),
    inset: (x: 6pt, y: 5pt),
    align: (left + horizon, left + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: (x, y) => (
      top: if y == 0 { 1.3pt + navy } else if y == 1 { 0.8pt + navy } else { 0.4pt + border-gray },
      bottom: 0.4pt + border-gray,
      left: none,
      right: none,
    ),
    table.header(
      text(font: font-sans, size: 8.4pt, weight: "bold", fill: white)[排版核查项],
      text(font: font-sans, size: 8.4pt, weight: "bold", fill: white)[学院规定标准（依据 2024.11.22 规范）],
    ),
    ..data.formatting_checklist.map(f => (
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: navy)[#f.item],
      text(size: 8.3pt)[#f.standard],
    )).flatten(),
    table.hline(stroke: 1.3pt + navy),
  )
]

// ============================================================
// 第八章 团队分工责任确认与指导教师意见
// ============================================================
#pagebreak(weak: true)
= 团队分工责任确认与指导教师意见

== 小组成员责任承诺与签字确认

全体 7 名成员已充分阅读并知晓本分工责任报告中的任务边界、量化工作量（人均 #summary.mean_hours h，偏差 #fmt-dev(summary.min_dev_pct)～#fmt-dev(summary.max_dev_pct)）、跨专业交接节点、交叉互审职责及个人 ≥#meta.min_individual_words 字报告提交要求，承诺按期保质完成各自任务并积极配合小组联调与答辩准备。

#table-caption("表 8-1  24水工4班毕业设计小组成员分工责任签字确认表")
#block(width: 100%, breakable: false)[
  #set par(first-line-indent: 0pt, justify: false, leading: 0.55em)
  #table(
    columns: (0.95cm, 1.5cm, 2.1cm, 4.11cm, 1.7cm, 2.3cm, 2.0cm),
    inset: (x: 4pt, y: 7pt),
    align: (center + horizon, center + horizon, center + horizon, left + horizon, center + horizon, center + horizon, center + horizon),
    fill: (x, y) => if y == 0 { navy } else if calc.odd(y) { white } else { tint-bg },
    stroke: 0.5pt + border-gray,
    table.header(
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[序号],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[姓名],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[学号],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[主责岗位],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[承诺工时],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[本人签字],
      text(font: font-sans, size: 8.3pt, weight: "bold", fill: white)[日期],
    ),
    ..data.members.map(m => (
      text(size: 8.3pt)[#m.seq],
      text(font: font-sans, size: 8.6pt, weight: "bold", fill: navy)[#m.name],
      text(size: 8.3pt, fill: ink)[#m.student_id],
      text(size: 8pt)[#m.role],
      text(font: font-sans, size: 8.3pt, weight: "bold")[#m.total_hours h],
      [],
      text(size: 8pt, fill: muted)[2026.　　.　　],
    )).flatten(),
  )
]

== 指导教师审核意见

#block(
  width: 100%,
  breakable: false,
  stroke: 0.8pt + navy,
  radius: 3pt,
  inset: (x: 12pt, y: 10pt),
)[
  #set par(first-line-indent: 0pt, justify: false)
  #text(font: font-sans, size: 9.5pt, weight: "bold", fill: navy)[指导教师对本组 7 人分工方案、进度计划及技术路线的审核与修改意见：]
  #v(3.0cm)
  #align(right)[
    #text(font: font-serif, size: 10pt)[指导教师签字：#box(width: 3.4cm, stroke: (bottom: 0.7pt + ink))[]　　　审核日期：2026 年　　月　　日]
  ]
]
