# 本文档为4象限的任务清单，全文书写大白话

## 问题1及解决模板：仓库旧代码移入 ago/ 后根目录 CI 路径失效

- [1797305712] 遇到的问题：旧造价实训文件被整体移动到 `ago/` 目录后，`.github/workflows/ci.yml` 仍在仓库根目录运行 `pytest` 和 `export_reports.py`，导致 `main` 分支最新 CI 报错；通用解决步骤：将 CI 拆成按目录隔离的并行 Job（新任务 `graduation-report` 设 `working-directory: 毕业设计`，历史回归 `legacy-budget-ago` 设 `working-directory: ago`），既不丢旧测试又隔离依赖。

## 问题2及解决模板：原始工程资料存在跨文件口径差异与模板项目名混用

- [1797305712] 遇到的问题：通读《1-毕业设计指导书》、地勘报告与《4-工程量计算表.xlsx》后发现，排水涵数量（4 座 vs 3 座）、埋石砼挡墙长度（518m vs 441m）及造价编规版本存在轻微差异，且工程量参考表中的样例数据属于“龙潭河”项目而非黄场坑；通用解决步骤：以《毕业设计指导书》正文及表 2 作为唯一统一口径，同时在分工报告中专设“原始资料差异核验清单”指定核实责任人，严禁直接套用参考模板数值。

## 想做：

- [1797305712] 远端 CI 跑通后下载 150 DPI 逐页预览图做逐页视觉质检，确认无错位/溢页/乱码后归档最终 `毕业设计/分工责任报告.pdf`。
- [1797305712] 按四象限最终整理 `tasklist.md`（第 n-1 步），再归档终版 PDF（第 n 步），最后提 PR、等全部 CI 变绿、合并 PR 并确认 Issue #18 关闭。

## 做完：

- [1797305300] 同步本地仓库 `/Users/troy/Desktop/2/Homework` 至最新 `origin/main`（`9d87666`），切出 `feat/issue-18` 分支。
- [1797305450] 完整提取《1-毕业设计指导书-24水工4班-2026.11.21.doc》、地勘/测量报告、《4-工程量计算表.xlsx》、学院排版规范及三村参考报告与 55 页施工图册的核心参数与结构。
- [1797305600] 结合 GitHub 开源检索结果（`typst/typst`、`messense/typst-py`、`nju-lug/modern-nju-thesis`、`py-pdf/pypdf`），设计 7 人均衡分工与四维度量化模型（418 标准工时，单人 59～61h，偏差 -1.20%～+2.15%）。
- [1797305712] 编写 `毕业设计/report_data.py`、`毕业设计/report_template.typ`、`毕业设计/generate_report.py`、`毕业设计/tests/test_report.py`、`毕业设计/.gitignore`、`毕业设计/README.md`，并升级 `.github/workflows/ci.yml` 为双 Job 并行流程。

## 没做：

## 在做：

- [1797305712] 静态语法与模板逻辑检查后推送 `feat/issue-18`，等待远端 GitHub Actions CI 编译 PDF、执行 pytest 并生成逐页视觉质检图。
