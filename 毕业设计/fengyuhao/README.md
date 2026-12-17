# 从化区城郊街黄场坑治理工程初步设计报告（冯宇浩组长交付流水线）

> **姓名**：冯宇浩 ｜ **学号**：`2413100114` ｜ **班级**：`24水工4班` ｜ **届别**：`2027届` ｜ **指导教师**：`黄亚梅`  
> **学校 / 学院**：广东水利电力职业技术学院 · 水利工程学院  
> **角色定位**：7 人毕业设计项目组长（总体统筹、任务规模、核心章节撰写、全组统稿排版与答辩总框架）

本目录为独立自动化工程交付目录（与上级 `毕业设计/分工责任报告.pdf` 及 `ago/` 流水线完全隔离），采用**单一数据源 (`project_data.py`) → 原生 Office / 高清工程图 → 远端 Ubuntu CI 无头 LibreOffice 转 PDF 与 150 DPI 逐页视觉质检**闭环架构。

---

## 一、交付文件总清单（生成于 `output/`）

### 1. 小组共享文件（5 份）与个人必交万字报告（1 份）

| 序号 | 分类 | 文件名（位于 `output/`） | 用途说明 |
| :-: | --- | --- | --- |
| 1 | 小组共享（1/5） | `01_黄场坑治理工程地理位置图.png` | 300 DPI 高清工程区位图（默认自动拉取 Esri World Imagery WGS84 原生无偏移高清卫星底图 + 叠加实测 CAD 376 顶点弯曲河道轴线，精准标注 HCK0+000/HCK2+313 起终点、CGCS2000 T9～T13 控制点、桥 1～桥 5 含桥 3/T10 避让标注、4 座实测河岸排水涵管点位、二级区位缩略图、指北针与分段比例尺；支持 `--basemap` 本地奥维高清截图直接覆写） |
| 2 | 小组共享（2/5） | `黄场坑工程特性汇总表及6周进度甘特图.xlsx` | 5 个专业 Sheet（工程特性汇总表、6周协同进度甘特图、13 断面新清疏与水面线核验表、4507 m 优先 1:1 护岸分段与 838.19 万参考概算表、9 条跨文件差异与 6 名队友同步接口台账，含罗焕恒学号 `2413070331`、ZK5 标贯留空、细砂 `0.45/0.40`），含真实 Excel 公式与横向打印适配 |
| 3 | 小组共享（3/5） | `第1章综合说明_第4章工程任务规模_第12章结论建议.docx` | 冯宇浩主责三大核心章节精编交付稿（`2027届` / 指导教师 `黄亚梅`），供全组共享与引用 |
| 4 | 小组共享（4/5） | `从化区城郊街黄场坑治理工程初步设计报告_小组统稿排版终版.docx` | 完整 8 段式（扉页 `2027届`/黄亚梅→成绩评语保留空白手签横线→摘要→目录→第1～12章→18条参考文献→致谢→附录）小组统稿版，支持 `chapters/` 热插拔替换队友章节，暂未定稿占位符暂缓保留，CI 同步导出 `.pdf` |
| 5 | 小组共享（5/5） | `黄场坑治理工程毕业设计答辩汇报.pptx` | 22 页 16:9 水利工程风答辩汇报 PPT（`2027届` 新方案口径、队友补页占位页与 6 名队友同步事项、全链路中文字体绑定），CI 同步导出 `.pdf` 与逐页预览 PNG |
| 6 | **个人必交** | `2413100114_冯宇浩_从化区城郊街黄场坑治理工程初步设计报告.docx` | 冯宇浩个人独立提交版（`2027届` / 指导教师 `黄亚梅`、完整 8 段式、正文中文字数 ≥ 10,000 字、内嵌 3 张高清工程图），CI 同步导出 `.pdf` |

### 2. 配套高清工程图件与 CI 质检产物

- `图_黄场坑治理前后水面线对比图.png`：300 DPI 双子图（结合新 13 断面设计河底 `39.86～46.17 m` 与原表 6/表 7 参考水面线对比，显式加注起点 `39.86 m` 低于下游箱涵底板 `40.71 m` 接顺警示，并严格区分归槽 `P=20%` 最大降幅 `1.25 m` 与 `P=10%` 最大降幅 `1.38 m`）。
- `图_黄场坑投资概算构成及护岸分段统计图.png`：300 DPI 双子图（左：指导书原 `838.19 万元` 参考概算分部构成并注明新概算待肖晟昱重算；右：`4507 m` 护岸左右岸及三型式优先 `1:1` 坡比分段统计）。
- `output/pdf/` 与 `output/previews/`：由远端 GitHub Actions CI 自动经 LibreOffice 渲染生成的 PDF 与 150 DPI 逐页 PNG 预览图，通过 Actions Artifact 下载复核。

---

## 二、已锁定的核心工程口径与新方案同步要点

1. **届别、师资与自行设计核心红线**：
   - 全目录封面、扉页与页眉统一为 **`2027届`**、指导教师 **`黄亚梅`**（成绩评语与审核签字栏仍保持空白手签横线）；
   - 严守核心红线：指导书原始资料与水文数据可用，但**河底/岸顶高程、底宽、边坡坡比、护岸类型与工程量必须按规范自行设计计算，不照搬参考表、不随意编造**；终版报告中待队友定稿核补的占位符暂缓保留不动。
2. **13 断面新清疏方案与水面线适用性**：
   - 治理总长保持 `2.313 km`（实测 CAD 376 顶点中心线弧长 `2313.06 m`），正式接入罗焕恒 **`200 m` 间距原表《黄场坑各片区河道清疏设计特性表_200m.xlsx》（13 个断面，除起终点外中间桩号取 10 的整数倍不带小数）**、按地勘第 5 章分区淤积厚度取中值确定清疏深度 **`0.85～1.25 m`**（下游 `0～1187 m` 取 `0.85 m`、中游 `1187～1910 m` 取 `1.25 m`、上游 `1910～2313 m` 取 `0.85 m`，全长加权均深 `0.98 m`）、设计河底起点 **`39.86 m`** / 终点 **`46.17 m`**（平均纵坡 **`2.73‰`**）；
   - 设计洪水保持采纳**②推理公式法**（`P=20%` `26.0 m³/s`，`P=10%` `31.5 m³/s`，与综合单位线法 `26.1 / 30.9 m³/s` 偏差 `0.54% / 2.03% < 20%`）；原参考漫滩水面线（表 7）`P=20%` 均降 `0.32 m`（最大 `0.70 m`），原参考归槽水面线（表 6）严格区分 **`P=20%` 均降 `0.60 m`（最大 `1.25 m`）** 与 **`P=10%` 均降 `0.65 m`（最大 `1.38 m`）**；
   - **接顺警示**：新方案起点设计河底 **`39.86 m`** 低于紧邻下游箱涵（涵洞 1）进口底板 **`40.71 m`**（低 `0.85 m`），原表 6/表 7 水面线不能直接套用，待罗焕恒复核接顺方案并更新水面线。
3. **护岸规模、优先 1:1 坡比与桥涵水系**：
   - 护岸总长严格保留 `4.507 km`（左岸 `2279 m` + 右岸 `2228 m`），三型式分段严格保留：双层格宾石笼+草皮 `3715 m`（82.43%，底层 `1.5×0.8 m` + 上层 `1.0×1.0 m`）+ 埋石砼挡墙 `518 m`（11.49%）+ 仿木桩 `274 m`（6.08%）；**护坡坡比按老师要求优先采用 `1:1` 设计，并须通过陈益铖岸坡稳定计算确保稳定系数满足规范要求**；
   - 重建排水涵统一按指导书为 **4 座**（纠偏地勘误记 3 座；CAD 现状测量图未标明设计编号，现已锚定 4 处紧邻河道中心线的实测河岸圆涵管坐标待总平面最终核号）；拆除重建机耕桥 **1 座**（桥 3，`K0+679.704`，由 `2.21×1.48 m` 扩至 `4.0×2.0 m`）；
   - 下游承泄河道统一作**白岗水**（纠偏附件 4 偶印“白坑水”）；区分城郊街道 2022 年常住人口 `10.57 万` 与本工程直接保护人口 `1.1 万` / 耕地 `0.25 万亩`。
4. **地勘参数修正与概算参考口径**：
   - 勘察钻孔保留 `6` 孔、总进尺 `142.50 m`、总标贯 `25` 次，**`ZK5` 标贯次数按地勘原表保持空白**（不得输出 `0` 或 `0 次`）；
   - `②-1 细砂`基底摩擦系数同时载明**通用/护岸 `0.45`、排水涵专项 `0.40`**；地勘表 3-13 建议值作为设计重要参考依据，结合规范与工况综合复核选用；
   - 造价统一执行**粤水建管【2017】37 号《广东省水利工程设计概（估）算编制规定》**及 2017 省定额，指导书原 **`838.19 万元` 仅作参考**（含施工房建补全 `3.00 万` 与 `±0.01 万` 原表四舍五入尾差），新方案工程概算及弃土费用待肖晟昱按新工程量重新核算。

> 全部 9 处跨文件原始资料差异、新方案接顺与参数口径已沉淀在 `project_data.py` 的 `DISCREPANCIES`、Excel Sheet 5、Word 报告附录与 PPT 第 18 页。

### 6 名队友同步配合事项速查

| 队友姓名 | 学号 | 最新同步调整与复核配合事项 |
| :-: | :-: | --- |
| 罗焕恒 | `2413070331` | 复核新方案起点河底 `39.86 m` 低于下游箱涵进口底板 `40.71 m` 的接顺问题（原水面线不能直接套用）；更新清疏特性表、水面线适用性说明及个人报告 |
| 黄山 | 待补 | 按 `200 m` 间距（13 断面，中间桩号取 10 的整数倍）重画清淤纵断面图，同步更新护岸（优先 `1:1` 坡比）及冲刷设计，并配合确认 4 座排水涵设计编号 |
| 黄盈斌 | `2413070120` | 按 `200 m` 间距（13 断面，中间桩号取 10 的整数倍）和 `1:1` 坡比切横断面图，重新计算工程量 |
| 陈益铖 | 待补 | 按 `1:1` 坡比做岸坡稳定计算及基础埋深验算（`②-1 细砂`通用 `0.45` / 排水涵专项 `0.40`），确保稳定系数满足规范要求 |
| 植秀坚 | 待补 | 按 13 断面新方案重新做土石方平衡及施工组织设计 |
| 肖晟昱 | 待补 | 按新方案重新核算工程概算及弃土相关费用（原 `838.19 万元` 仅作指导书参考） |

---

## 三、开源方案调研与借鉴记录

遵循仓库《不熟悉功能的实现流程》，开工前已通过 GitHub CLI 检索维护活跃且许可证明确的同类开源项目，仅借鉴其经验证的设计思路、OOXML/Fontconfig 标准与避坑范式（无不明来源代码拷贝）：

| 领域 | 借鉴项目名称 | 项目链接 | 许可证 | 借鉴要点 |
| --- | --- | --- | --- | --- |
| Word 排版 | `python-openxml/python-docx` | https://github.com/python-openxml/python-docx | MIT | 主选 `.docx` 引擎与 `oxml` 底层元素构造 |
| Word 排版 | `ianlinkstudy/chinese-formal-document-format` | https://github.com/ianlinkstudy/chinese-formal-document-format | MIT | `w:rFonts` 剥离 `*Theme` 属性、双写 `firstLineChars`+`firstLine`、`w:tblHeader` 重复表头 |
| Word 排版 | `AfishInLake/WordFormat` | https://github.com/AfishInLake/WordFormat | Apache-2.0 | 中西文字体分离（宋体/黑体 + Times New Roman）与章标题段前分页 |
| Word 排版 | `Gostyan/docx-skill-4-cn-paper` | https://github.com/Gostyan/docx-skill-4-cn-paper | MIT | 中文毕业论文版式与三线表检查清单 |
| Word 质检 | `zxyasfas/paper_format_agent` | https://github.com/zxyasfas/paper_format_agent | MIT | 输出文档内容完整性与格式自动化校验思路 |
| Excel 建模 | `openpyxl` | https://foss.heptapod.net/openpyxl/openpyxl | MIT | 主选 `.xlsx` 引擎、原生公式写入与页面打印适配 |
| Excel 排版 | `alchaincyf/huashu-excel` | https://github.com/alchaincyf/huashu-excel | MIT | 区分报告型 Sheet 与数据型 Sheet、中文列宽估算与公式对账检验 |
| Excel 规范 | `jmcnamara/XlsxWriter` | https://github.com/jmcnamara/XlsxWriter | BSD-2-Clause | Excel 英文公式语法与打印适配参数对照 |
| PPT 生成 | `scanny/python-pptx` | https://github.com/scanny/python-pptx | MIT | 主选 `.pptx` 引擎与 DrawingML `a:ea` 东亚字体绑定 |
| PPT 防崩坏 | `likaku/Mck-ppt-design-skill` | https://github.com/likaku/Mck-ppt-design-skill | Apache-2.0 | 底栏间距 ≥0.15 in、动态栏宽计算与边界溢出机读门禁 |
| 答辩结构 | `zouchenzhen/thesis-defense-pptx-skill` | https://github.com/zouchenzhen/thesis-defense-pptx-skill | Apache-2.0 | 毕业设计答辩章节结构规划与逐页渲染复核流程 |
| 工程制图 | `matplotlib/matplotlib` | https://github.com/matplotlib/matplotlib | PSF-based | 300 DPI 无头 `Agg` 制图、`inset_axes` 区位嵌套与 `--basemap` 底图叠加 |
| 比例尺 | `ppinard/matplotlib-scalebar` | https://github.com/ppinard/matplotlib-scalebar | BSD-2-Clause | 黑白交替分段工程比例尺绘制规范参考 |
| CAD 解析 | `LibreDWG/libredwg` | https://github.com/LibreDWG/libredwg | GPL-3.0 | 远端 CI 命令行工具 `dwg2dxf` 将实测 `.dwg` 转为 `.dxf`（仅作 CI 提取工具调用，不链接进业务代码） |
| DXF 提取 | `mozman/ezdxf` | https://github.com/mozman/ezdxf | MIT | `extract_cad_info.py` 解析 DXF 图层、`LWPOLYLINE` 376 顶点实测河道中心线及 `TEXT/INSERT` 桥涵与控制点标注 |
| 卫星底图 | `geopandas/contextily` | https://github.com/geopandas/contextily | BSD-3-Clause | 借鉴 Web Mercator（EPSG:3857）卫星瓦片拼接与 `Esri.WorldImagery` 原生 WGS84 无偏移高清底图接入架构 |
| 瓦片换算 | `mapbox/mercantile` | https://github.com/mapbox/mercantile | BSD-3-Clause | 借鉴 Slippy Map 经纬度↔瓦片 `(z, x, y)` 换算公式，以零重依赖方式用标准库 + Pillow 拼接高清卫星瓦片并支持 `--basemap` 本地奥维截图覆写 |
| 无头转 PDF | `gotenberg/gotenberg` | https://github.com/gotenberg/gotenberg | MIT | Ubuntu LibreOffice 字体保真包组合、独立 `UserInstallation` 隔离与 `fonts.conf` 配置 |
| 字体与校验 | `notofonts/noto-cjk` / `py-pdf/pypdf` | https://github.com/notofonts/noto-cjk · https://github.com/py-pdf/pypdf | SIL OFL-1.1 / BSD-3-Clause | 宋体/黑体映射至 Noto Serif/Sans CJK SC 及 CI 自动 PDF 抽字验收 |

---

## 四、目录结构、热插拔合流与底图叠加用法

```text
毕业设计/fengyuhao/
├── project_data.py        # 唯一数据源与入口校验（2027届/黄亚梅、13断面新方案、376顶点CAD轴线、9条差异台账）
├── extract_cad_info.py    # 独立 CAD/DXF 实测河道中心线、桥涵与控制点解析脚本（基于 LibreDWG + ezdxf）
├── build_maps.py          # 3 张 300 DPI 高清工程图生成器（默认 Esri World Imagery 卫星底图 + 376 顶点轴线，支持 --basemap 覆写）
├── build_excel.py         # 5 Sheet 工程特性汇总表与 6 周进度甘特图生成器
├── docx_styles.py         # 学院 Word 排版样式与 OOXML 工具集
├── content_chapters.py    # 12 章正文与第一人称个人版内容模块
├── build_docx.py          # 3 份 Word 交付物生成与 chapters/ 热插拔合流引擎
├── build_pptx.py          # 22 页 16:9 答辩汇报 PPT 生成器
├── generate_all.py        # 一键串联总入口
├── chapters/              # 6 名队友定稿 .docx 热插拔放入目录（详见 chapters/README.md）
├── tests/
│   └── test_fengyuhao.py  # 端到端真实产物、热插拔与 CI PDF 校验测试
└── requirements.txt       # Python 3.12 依赖清单
```

### 1. 队友定稿章节热插拔合流

将 6 位队友定稿 `.docx` 按 [`chapters/README.md`](chapters/README.md) 中的精确文件名存入 `chapters/` 目录（支持分批放入，无需等 6 人齐备），推送到分支后远端 CI 自动优先替换对应基准章节、统一学院格式并更新附录合流状态表。

### 2. 高清卫星底图与奥维截图覆写（`--basemap`）

`build_maps.py` 默认自动拉取 **Esri World Imagery（WGS84 原生无偏移）高清卫星瓦片**并叠加实测 CAD 376 顶点弯曲河道轴线；如需使用本地奥维互动地图高清截图覆写默认卫星底图，可通过 `--basemap` 参数直接传入（CI 或具备运行环境时执行）：

```bash
python3 generate_all.py --basemap /path/to/ovital_satellite.png
```

### 3. 远端 GitHub Actions CI 自动验证

推送代码至 `feat/**` 或 `main` 后，`.github/workflows/ci.yml` 中的并行 Job `fengyuhao-deliverables` 将在 `ubuntu-latest` 自动完成：
1. 安装 `libreoffice`、`fonts-noto-cjk`、`fonts-liberation`、`fonts-crosextra-*` 与 `poppler-utils`；
2. 写入 `~/.config/fontconfig/fonts.conf` 将 `SimSun/宋体` → `Noto Serif CJK SC`、`SimHei/黑体` → `Noto Sans CJK SC` 并经 `fc-match` 断言生效；
3. 执行 `python3 generate_all.py` 生成全部交付物；
4. 使用隔离 `UserInstallation` 调用无头 `soffice --headless --convert-to pdf` 导出 5 份 PDF，并用 `pdffonts` + `pdftoppm -r 150` 验证字体嵌入与逐页视觉预览；
5. 运行 `FENGYUHAO_PDF_DIR=output/pdf pytest -v tests/test_fengyuhao.py` 并上传 `fengyuhao-deliverables` Artifact。

---

## 五、交付打印前仍需人工完成的 4 项收尾清单

1. **Windows Word 刷新自动目录与分页微调**：在 Microsoft Word（或 WPS）打开终版 `.docx` 后，按 `Ctrl + A` → `F9` 更新全部域（自动刷新目录真实页码与交叉编号），顺便目视检查图题/表题是否落页合理。
2. **审阅日期与人工签字填项**：扉页与页眉已统一为 `2027届`、指导教师 `黄亚梅`，打印后仅需由指导教师/评阅教师在成绩评语与审核签字空白横线处手签、填日期或盖章。
3. **可选本地奥维高清截图覆写**：地理位置图默认已采用 Esri World Imagery 高清卫星底图 + 实测 CAD 376 顶点弯曲河道轴线；如指导教师要求改用本地奥维高清截图，通过 `--basemap` 传入截图即可覆写重出图。
4. **催收 6 位队友新方案定稿并替换占位符**：终版底稿中待核补的占位符暂缓保留；对照 `chapters/README.md` 回收罗焕恒（13 断面清疏原表、起点 `39.86 m` / 箱涵 `40.71 m` 接顺复核及更新水面线）、黄山（`200 m` 间距 13 断面纵断面、`1:1` 护岸大样及 4 座排水涵编号）、黄盈斌（13 断面 `1:1` 坡比横断面图及新方案实测工程量表）、陈益铖（`1:1` 坡比岸坡稳定与基础埋深计算书）、植秀坚（新方案土石方平衡与施工组织）及肖晟昱（新方案概算及弃土费用重算表），补替换 `chapters/` 与 PPT 对应占位区。
