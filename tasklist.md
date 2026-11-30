# 本文档为4象限的任务清单，全文书写大白话

## 问题1及解决模板：远端 CI 运行 pytest 找不到根目录模块

- [1796037580] 遇到的问题：在 GitHub Actions 中直接运行 `pytest -v` 报错 `ModuleNotFoundError: No module named 'budget_calc'`，因为 `pytest` 命令默认不把仓库根目录加入 `sys.path`；通用解决步骤：在 CI 中改用 `python -m pytest -v`（或在项目配置 `pythonpath = ["."]`），确保当前工作目录自动加入模块搜索路径。

## 想做：

- [1796040219] 等待最终推送的 CI 通过后合并 PR #4 并关闭 issue #3。

## 做完：

- [1796036762] 克隆 `C0verSnow/Homework` 仓库到本地 `/Users/troy/Desktop/2/Homework` 并创建 `feat/issue-1` 分支。
- [1796036762] 读取实训任务分配表与实训指导书，明确两位同学参数及所有需产出的表格清单。
- [1796037200] 查阅 2025 版《水利工程设计概(估)算编制规定（工程部分）》、概算定额上下册及安装定额，提取人工工资区单价、高海拔调整系数、费率、混凝土砂浆配合比和各分项工程定额。
- [1796037200] 在 GitHub 检索同类水利概算开源项目（无现成匹配仓库），结合 2025 编规自行编写 `budget_data.py`、`budget_calc.py`、`export_reports.py`、`tests/test_budget.py`、`.github/workflows/ci.yml` 与 `README.md`。
- [1796037500] 完成静态语法检查并提交推送 `feat/issue-1`，创建 PR #2。
- [1796037580] 修复 CI `python -m pytest -v` 路径问题，20 份 xlsx/docx 导出测试跑通。
- [1796037800] 修正 `tests/test_budget.py` 第10题基本费用合计断言数值（247817.0），PR #2 已合并。
- [1796040140] 创建 `feat/issue-3` 分支，下载上次 CI（run 46410511517）生成的 `budget-reports` 成果到 `doc/` 目录。
- [1796040140] 参考 `土方开挖运输工程.docx`、`土方填筑工程.docx` 与《实训指导书》样板，重构 `budget_calc.py` 明细输出与 `export_reports.py` 中 `建筑工程单价表.xlsx`（首 Sheet 为 `施工机械台时费表`，分项 Sheet 为标准六列单价分析表，含人工/材料/机械/补差明细）。
- [1796040140] 补充 `tests/test_budget.py` 对新版 `建筑工程单价表.xlsx` 结构与单价合计的断言，更新 `README.md`，并通过 `ast.parse` 静态语法检查。
- [1796040219] 推送 `feat/issue-3` 并创建 PR #4，远端 CI（run 46414839301）全部通过；下载最新 `budget-reports` 更新 `doc/` 目录并校验新版 `建筑工程单价表.xlsx` 六列结构无误。
- [1796042213] 核对《水利建筑工程概算定额》第一章说明第十三条与一-21（Ⅳ类土），将 `土方开挖(4m³挖掘机25t汽车运2km)` 定额由 `010387`（Ⅰ～Ⅱ类土、1m³）改为 `010399`（Ⅳ类土、100m³），同步调整 `budget_calc.py` 概算表单位折算、`export_reports.py` 单位说明与 `tests/test_budget.py` 断言，并通过 `ast.parse` 静态语法检查。

## 没做：

## 在做：

- [1796040219] 按四象限整理 `tasklist.md` 并推送最终提交，准备合并 PR #4。
