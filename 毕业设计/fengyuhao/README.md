# 从化区城郊街黄场坑治理工程初步设计报告（冯宇浩组长交付流水线）

> **姓名**：冯宇浩 ｜ **学号**：`2413100114` ｜ **班级**：`24水工4班` ｜ **届别**：`2026届`  
> **学校 / 学院**：广东水利电力职业技术学院 · 水利工程学院  
> **角色定位**：7 人毕业设计项目组长（总体统筹、任务规模、核心章节撰写、全组统稿排版与答辩总框架）

本目录为独立自动化工程交付目录（与上级 `毕业设计/分工责任报告.pdf` 及 `ago/` 流水线完全隔离），采用**单一数据源 (`project_data.py`) → 原生 Office / 高清工程图 → 远端 Ubuntu CI 无头 LibreOffice 转 PDF 与 150 DPI 逐页视觉质检**闭环架构。

---

## 一、交付文件总清单（生成于 `output/`）

### 1. 小组共享文件（5 份）与个人必交万字报告（1 份）

| 序号 | 分类 | 文件名（位于 `output/`） | 用途说明 |
| :-: | --- | --- | --- |
| 1 | 小组共享（1/5） | `01_黄场坑治理工程地理位置图.png` | 300 DPI 高清工程区位图（含 CGCS2000 T9～T13 控制点、二级区位缩略图、指北针、分段比例尺、标准图签，支持 `--basemap` 叠加奥维底图） |
| 2 | 小组共享（2/5） | `黄场坑工程特性汇总表及6周进度甘特图.xlsx` | 5 个专业 Sheet（工程特性汇总表、6周协同进度甘特图、清淤与水面线核验表、护岸分段与838.19万概算表、跨文件差异与接口台账），含真实 Excel 公式与横向打印适配 |
| 3 | 小组共享（3/5） | `第1章综合说明_第4章工程任务规模_第12章结论建议.docx` | 冯宇浩主责三大核心章节精编交付稿，供全组共享与引用 |
| 4 | 小组共享（4/5） | `从化区城郊街黄场坑治理工程初步设计报告_小组统稿排版终版.docx` | 完整 8 段式（扉页→成绩评语→摘要→目录→第1～12章→18条参考文献→致谢→附录）小组统稿版，支持 `chapters/` 热插拔替换队友章节，CI 同步导出 `.pdf` |
| 5 | 小组共享（5/5） | `黄场坑治理工程毕业设计答辩汇报.pptx` | 22 页 16:9 水利工程风答辩汇报 PPT（含队友补页占位页与全链路中文字体绑定），CI 同步导出 `.pdf` 与逐页预览 PNG |
| 6 | **个人必交** | `2413100114_冯宇浩_从化区城郊街黄场坑治理工程初步设计报告.docx` | 冯宇浩个人独立提交版（完整 8 段式、正文中文字数 ≥ 10,000 字、内嵌 3 张高清工程图），CI 同步导出 `.pdf` |

### 2. 配套高清工程图件与 CI 质检产物

- `图_黄场坑治理前后水面线对比图.png`：300 DPI 双子图（上：漫滩表 7 治理前后水面线及 0+700 达标余量 `0.45 m`；下：归槽表 6 降幅对比及桥 3 卡口消除）。
- `图_黄场坑投资概算构成及护岸分段统计图.png`：300 DPI 双子图（左：838.19 万元分部构成；右：4507 m 护岸左右岸及三型式分段统计）。
- `output/pdf/` 与 `output/previews/`：由远端 GitHub Actions CI 自动经 LibreOffice 渲染生成的 PDF 与 150 DPI 逐页 PNG 预览图，通过 Actions Artifact 下载复核。

---

## 二、已锁定的 4 项核心工程口径

1. **设计洪水与水面线口径**：
   - 严格按指导书原文采纳**②推理公式法**（`P=20%` `26.0 m³/s`，`P=10%` `31.5 m³/s`，与综合单位线法 `26.1 / 30.9 m³/s` 偏差 `0.54% / 2.03% < 20%` 校验通过）；
   - 以**②漫滩水面线（表 7）**作为防洪达标主判定口径（`HCK0+700` 村庄段设计水位 `43.24 m <` 民房地面 `43.69～43.78 m`，安全余量 `0.45 m`，满足 5 年一遇），同时附**归槽水面线（表 6）**作降幅对照（均降 `0.60 / 0.65 m`，最大降 `1.38 m`）。
2. **护岸与清淤工程规模**：
   - 清淤治理总长 `2.313 km`（`HCK0+000～HCK2+313`，24 个断面），清淤河底高程统一以指导书**表 1**为主基准（显式注明表 1 与表 6/7 的 `0.08～0.21 m` 差异）；
   - 护岸总长 `4.507 km`（左岸 `2279 m` + 右岸 `2228 m`），优先 `1:1.5` 缓坡（局部受限段 `1:1`），三型式分段严格按表 2：双层格宾石笼+草皮 `3715 m`（82.43%，底层 `1.5×0.8 m` + 上层 `1.0×1.0 m`）+ 埋石砼挡墙 `518 m`（11.49%）+ 仿木桩 `274 m`（6.08%）。
3. **桥涵、人口与水系统一口径**：
   - 重建排水涵统一按指导书为 **4 座**（纠偏地勘误记 3 座）；拆除重建机耕桥 **1 座**（桥 3，`K0+679.704`，由 `2.21×1.48 m` 扩至 `4.0×2.0 m`）；
   - 下游承泄河道统一作**白岗水**（纠偏附件 4 偶印“白坑水”）；清晰区分城郊街道 2022 年宏观常住人口 `10.57 万` 与本工程直接保护人口 `1.1 万` / 耕地 `0.25 万亩`。
4. **造价编规与概算闭合**：
   - 统一执行**粤水建管【2017】37 号《广东省水利工程设计概（估）算编制规定》**及 2017 省定额，总投资 **`838.19 万元`**（主体 `728.72 万元` + 专项 `109.47 万元`）；
   - 补全原表截断的施工房屋建筑工程为 `3.00 万元`，并如实注明建安与独立费分项 `±0.01 万元` 原始四舍五入尾差。

> 全部 7 处跨文件原始资料差异详情已沉淀在 `project_data.py` 的 `DISCREPANCIES`、Excel Sheet 5、Word 报告附录与 PPT 第 18 页。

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
| 无头转 PDF | `gotenberg/gotenberg` | https://github.com/gotenberg/gotenberg | MIT | Ubuntu LibreOffice 字体保真包组合、独立 `UserInstallation` 隔离与 `fonts.conf` 配置 |
| 字体与校验 | `notofonts/noto-cjk` / `py-pdf/pypdf` | https://github.com/notofonts/noto-cjk · https://github.com/py-pdf/pypdf | SIL OFL-1.1 / BSD-3-Clause | 宋体/黑体映射至 Noto Serif/Sans CJK SC 及 CI 自动 PDF 抽字验收 |

---

## 四、目录结构、热插拔合流与底图叠加用法

```text
毕业设计/fengyuhao/
├── project_data.py        # 唯一数据源与入口校验（所有工程数字、表1~7、地勘、测绘、概算、文献）
├── build_maps.py          # 3 张 300 DPI 高清工程图生成器（支持 --basemap）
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

### 2. 叠加外部奥维卫星底图（`--basemap`）

如需在地理位置图中叠加奥维互动地图高清截图，可将截图文件传给 `--basemap` 参数（CI 或具备运行环境时执行）：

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
2. **扉页与成绩评语人工签字填项**：在扉页与成绩评语页补填指导教师姓名、审阅日期，并由指导教师/评阅教师手签或盖章。
3. **可选奥维卫星截图叠加**：如指导教师希望地理位置图带真实卫星影像底图，截取城郊街黄场坑段奥维高清图并通过 `--basemap` 重出图即可。
4. **催收队友图册与工程量定稿**：对照 `chapters/README.md` 回收 6 位队友的 CAD 图册（`02`～`07` 号图）、黄盈斌实测工程量表（严禁引用原龙潭河样例）、陈益山稳定计算书与安全系数 `K`、植秀坚施工工期横道图及肖晟晟占地亩数，补替换 `chapters/` 与 PPT 第 13～16 页占位区。
