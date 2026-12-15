# 本文档为4象限的任务清单，全文书写大白话

## 问题1及解决模板：仓库旧代码移入 ago/ 后根目录 CI 路径失效

- [1797305712] 遇到的问题：旧造价实训文件被整体移动到 `ago/` 目录后，`.github/workflows/ci.yml` 仍在仓库根目录运行 `pytest` 和 `export_reports.py`，导致 `main` 分支最新 CI 报错；通用解决步骤：将 CI 拆成按目录隔离的并行 Job（新任务 `graduation-report` 设 `working-directory: 毕业设计`，历史回归 `legacy-budget-ago` 设 `working-directory: ago`），既不丢旧测试又隔离依赖。

## 问题2及解决模板：原始工程资料存在跨文件口径差异与模板项目名混用

- [1797305712] 遇到的问题：通读《1-毕业设计指导书》、地勘报告与《4-工程量计算表.xlsx》后发现，排水涵数量（4 座 vs 3 座）、埋石砼挡墙长度（518m vs 441m）及造价编规版本存在轻微差异，且工程量参考表中的样例数据属于“龙潭河”项目而非黄场坑；通用解决步骤：以《毕业设计指导书》正文及表 2 作为唯一统一口径，同时在分工报告中专设“原始资料差异核验清单”指定核实责任人，严禁直接套用参考模板数值。

## 问题3及解决模板：Typst 中西文混排间距导致 pypdf 文本提取出现视觉空格

- [1797306120] 遇到的问题：Typst 开启 `cjk-latin-spacing: auto` 且封面标题加字距后，生成的 PDF 视觉美观，但 `pypdf` 文本提取会把 `24水工4班` 抽成 `24 水工 4 班`，导致测试直接做子串断言失败；通用解决步骤：在 `pytest` 校验中文关键词前先用 `re.sub(r"\s+", "", text)` 去空白归一化，同时保留原始文本用于检查是否出现乱码或模板变量泄漏。

## 问题4及解决模板：Typst 目录标题受一级标题样式影响且长表格跨页断行

- [1797306450] 遇到的问题：逐页检查 CI 渲染的 150 DPI PNG 时发现，`#outline(title: ...)` 内部生成的标题吃到了自定义一级标题样式导致“目录”左对齐带下划线，且多行表格行跨页时会被腰斩、成员卡片长标题出现换行；通用解决步骤：目录改用独立居中标题块 + `#outline(title: none)`，宽表添加 `#set table.cell(breakable: false)` 防止单行劈裂，长标题卡片调小字号并加列间距，确保逐页视觉整洁。

## 问题5及解决模板：父目录 CI 运行 pytest 时误收集独立子目录的新增测试

- [1797324400] 遇到的问题：在 `毕业设计/fengyuhao/` 新增独立交付流水线与 `tests/test_fengyuhao.py` 后，原有的 `graduation-report` CI Job 在上级目录 `毕业设计/` 下直接跑 `python -m pytest -v`，递归扫描误收集了 `fengyuhao/tests/test_fengyuhao.py`，因为该 Job 没装 `openpyxl` 导致报错退出（CI run `49498490291`）；通用解决步骤：父目录既有 CI Job 跑 `pytest` 时显式加 `--ignore=<独立子目录>`（本例为 `--ignore=fengyuhao`），让各流水线测试与依赖彻底隔离互不干扰。

## 问题6及解决模板：Ubuntu 无头 LibreOffice 转 Word/PPT/Excel 易丢宋体黑体与目录空白

- [1797324400] 遇到的问题：用脚本生成 `.docx`/`.pptx`/`.xlsx` 在远端 Linux CI 经 LibreOffice 转 PDF 时，直接写 `SimSun/SimHei` 容易触发主题字体覆盖变成豆腐块，且 Word 自动目录 `TOC` 域在无头转换时不会自动算页码导致目录页一片空白；通用解决步骤：Word 层写 `w:rFonts` 时同时清掉 `*Theme` 属性，PPT 层补写 DrawingML `a:ea` 东亚字体，在 CI 里配 `~/.config/fontconfig/fonts.conf` 把 `SimSun/宋体` 和 `SimHei/黑体` 映射到 `Noto Serif/Sans CJK SC` 并用 `fc-match` 和 `pdffonts` 双断言；Word 目录域的 `separate..end` 之间预填静态章节条目，同时开启 `w:updateFields` 兼顾无头预览和 Windows Word `Ctrl+A` → `F9` 一键刷新。

## 问题7及解决模板：跨图件/Word/Excel/PPT 视觉质检暴露的典型排版毛病

- [1797324400] 遇到的问题：下载 CI 150 DPI 预览图肉眼复查后发现 4 类靠单测抓不到的视觉毛病——Matplotlib 副标题与子图标题间距过紧发生轻碰、Word 扉页长题名末尾孤立换行出单字“告”、Excel 多子表 Sheet 设了 `print_title_rows="1:4"` 把第一张子表的列头错印到第二张子表分页顶部、PPT 表格用 `[:N]` 硬切字符串导致单元格文字半截断词；通用解决步骤：所有办公产物交付前必须在 CI 渲染 PNG 并逐类目真看图；Matplotlib 主副标题与 `GridSpec` 顶边留足 0.04 以上间距，Word 扉页长标题显式按语义换行，Excel 多子表分页仅重复 Sheet 顶栏或不设重复表头，PPT 表格一律禁止按字数硬切片并按行密度调小字号自动换行。

## 想做：

## 做完：

- [1797305300] 同步本地仓库 `/Users/troy/Desktop/2/Homework` 至最新 `origin/main`（`9d87666`），切出 `feat/issue-18` 分支。
- [1797305450] 完整提取《1-毕业设计指导书-24水工4班-2026.11.21.doc》、地勘/测量报告、《4-工程量计算表.xlsx》、学院排版规范及三村参考报告与 55 页施工图册的核心参数与结构。
- [1797305600] 在 GitHub 检索并对比开源方案，选定 `typst/typst` + `messense/typst-py` + `py-pdf/pypdf`（参考 `nju-lug/modern-nju-thesis` 等高校排版规范），设计 7 人均衡分工与四维度量化模型（418 标准工时，单人 59～61h，偏差 -1.20%～+2.15%）。
- [1797305712] 编写 `毕业设计/report_data.py`、`毕业设计/report_template.typ`、`毕业设计/generate_report.py`、`毕业设计/tests/test_report.py`、`毕业设计/.gitignore`、`毕业设计/README.md`，并升级 `.github/workflows/ci.yml` 为 `graduation-report` 与 `legacy-budget-ago` 双 Job 并行流程（提交 `addbd34`）。
- [1797306120] 修复远端 CI（run `49456897087`）中 `pypdf` CJK 视觉空格断言并优化表头列宽与签字页分页（提交 `93e6235`），CI run `49457334086` 双 Job 全部变绿。
- [1797306450] 下载 12 页 150 DPI 预览图完成逐页视觉质检，针对发现的目录对齐、表 2-1 断行、KPI 卡片等高、成员卡片单行标题、章首分页与封面双下划线共 7 处细节完成精修（提交 `2ed26cc`），CI run `49457797113` 双 Job 全部变绿。
- [1797306780] 按新增需求在 `report_data.py` 与 `generate_report.py` 中同源扩展大白话版《各人员产出文件清单.md》（含 7 人 25 项共享 `.docx`/`.xlsx`/`.dwg`/`.pdf`/`.pptx`/`.png` 文件、按格式汇总、6 周交接轴与个人打包清单），同步补齐 pytest 校验、CI 上传及目录标题居中修复（提交 `ff2e0a2`），CI run `49458458414` 双 Job 全部变绿并复核 12 页预览图与 224 行 MD 内容无误。
- [1797307016] 完成 Issue #18 第 n-1 步整理与终版归档合入 `main`。
- [1797324400] 接手 Issue #20（第一人称冯宇浩毕业设计全部交付），同步最新 `origin/main`（`c697abf`）切出 `feat/issue-20` 分支，逐字核查指导书、地勘、测量、《广东指南 2019》附录 B、GB 50286-2013 与 SL/T 619-2021，与主人一次对齐并锁定 4 项核心口径：②推理公式法（26.0/31.5 m³/s）+ ②漫滩水面线表 7 主口径（0+700 处 43.24 m < 43.69 m 达标）、个人万字报告 + 5 份小组共享文件 + 队友章节热插拔机制、冯宇浩个人信息（学号 2413100114 / 24水工4班）、以及 7 处跨文件差异统一口径（总投资 838.19 万、房建补全 3.00 万、4 涵 1 桥、白岗水等）。
- [1797324400] 在 GitHub 调研对比维护活跃且许可明确的开源方案（`python-docx`、`chinese-formal-document-format`、`openpyxl`、`huashu-excel`、`python-pptx`、`Mck-ppt-design-skill`、`matplotlib`、`gotenberg`、`noto-cjk`、`pypdf` 等），在独立目录 `毕业设计/fengyuhao/` 落地单一数据源 `project_data.py` 与 4 条生成流水线（`build_maps.py`、`build_excel.py`、`docx_styles.py` / `content_chapters.py` / `build_docx.py`、`build_pptx.py`、`generate_all.py`、`tests/test_fengyuhao.py`、`README.md`、`chapters/README.md`），并在 `.github/workflows/ci.yml` 新增并行 Job `fengyuhao-deliverables`（提交 `520dce7`，PR #21）。
- [1797324400] 依据首轮远端 CI（run `49498490291`）日志与 150 DPI 预览图肉眼质检结果，一次性修复 `graduation-report` 误收集子目录测试及 3 张工程图标题间距、Word 扉页单字换行、Excel 多子表分页表头错印、PPT 表格硬切片截断等问题（提交 `0696a50`），远端 CI run `49499796302` 三路并行 Job（`fengyuhao-deliverables`、`graduation-report`、`legacy-budget-ago`）全部变绿、7 项端到端测试全过，二次下载产物逐类目复看确认视觉全部干净达标。
- [1797324400] 按四象限完成 Issue #20 第 n-1 步 `tasklist.md` 整理与踩坑模板沉淀，准备执行第 n 步归档 CI 验证通过的终版交付物至 `毕业设计/fengyuhao/output/` 并更新 `毕业设计/README.md`，等最终 CI 全绿后合并 PR #21 并关闭 Issue #20。

## 没做：

- [1797324400] 本机人工收尾 4 项（需主人后续在 Windows/本地手动完成）：① Windows Word 打开终版 `.docx` 按 `Ctrl+A` → `F9` 刷新真实页码目录；② 扉页与成绩评语补填指导教师姓名与手签盖章；③ 按需截取奥维高清卫星图通过 `--basemap` 叠加底图；④ 催收 6 名队友的文字稿（放 `chapters/` 一键热插拔）、CAD 图册（02～07 号图）、黄盈斌实测工程量及陈益山稳定计算书定稿。

## 在做：
