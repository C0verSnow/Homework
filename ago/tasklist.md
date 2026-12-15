# 本文档为4象限的任务清单，全文书写大白话

## 问题1及解决模板：远端 CI 运行 pytest 找不到根目录模块

- [1796037580] 遇到的问题：在 GitHub Actions 中直接运行 `pytest -v` 报错 `ModuleNotFoundError: No module named 'budget_calc'`，因为 `pytest` 命令默认不把仓库根目录加入 `sys.path`；通用解决步骤：在 CI 中改用 `python -m pytest -v`（或在项目配置 `pythonpath = ["."]`），确保当前工作目录自动加入模块搜索路径。

## 问题2及解决模板：子代理扫描百兆扫描版 PDF 耗时过长与权限等待卡顿

- [1796125345] 遇到的问题：让子代理一次性读取数百页扫描版定额 PDF 时图片上下文达到五十万 token 以上，且只读子代理若误调 shell 命令会卡在 60 秒权限弹窗等待，拖慢整体进度；通用解决步骤：扫描版大体积 PDF 只按目录定位目标页码小范围读取（无必要时直接跳过整本扫描），并在子代理提示词中明确禁止调用 shell 命令，发现子代理卡住立即终止清理。

## 问题3及解决模板：OpenPyXL 双层合并表头取列宽报错

- [1796125345] 遇到的问题：在双层合并表头（如“单价（元）”跨两列）中通过 `ws.cell(row=2, column=col_idx).column_letter` 获取列名时，被合并右侧单元格属于 `MergedCell` 对象，没有 `column_letter` 属性会报错；通用解决步骤：统一使用 `openpyxl.utils.get_column_letter(col_idx)` 计算列字母，且只对合并区域左上角主单元格赋文本值。

## 问题4及解决模板：Python 浮点噪声/银行家舍入与 Excel ROUND 及 %g 截断导致 0.01 偏差

- [1796889285] 遇到的问题：将 Excel 公式求值转写到 Word 时，若用二进制浮点计算 `16.467*1.75` 会得到 `28.817249999999998`（且 Python `round()` 采用银行家舍入），导致四舍五入后与真实 Excel `ROUND`（十进制精确乘法 `28.81725` 再远离零四舍五入得 `28.8173`）差 `0.01`；同时旧脚本用 `{raw_h:g}` 拼公式会把超过 6 位有效数字的定额量（如 `15.673875`）截成 `15.6739`；通用解决步骤：Excel 公式求值器全程使用 `Decimal` 做加减乘除并用 `ROUND_HALF_UP` 实现 `ROUND`，公式数字字面量用 `f"{val:.6f}".rstrip("0").rstrip(".")` 替代 `%g`。

## 想做：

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
- [1796121959] 同步 `origin/main` 并切出 `feat/issue-5` 分支，与用户一次性对齐单独导出文件范围、命名、台时费置顶排版及安装定额处理方案，并把“沟通与信息对称”流程整理写入 `/Users/troy/Desktop/2/AGENTS.md`。
- [1796125345] 终止卡在扫描大体积 PDF 的子代理，更新 `budget_data.py` 与 `budget_calc.py`：全部建筑与安装定额统一改为 `100m³`、`100m²`、`100m`、`100根`、`100m/单相` 等原定额单位，更新 2025 版施工机械台时费基价与柴油/汽油材料补差、引水隧洞五项定额（通风系数 1.80、边挖边衬 1.10、圆形/半圆隧洞钢模板 `050065+050068`、固结灌浆及钻孔）、工程保险费基数与第 9 题挡土墙砂浆定额 `34.4 m³`。
- [1796125345] 重构 `export_reports.py`、`tests/test_budget.py` 与 `README.md`：去掉独立台时费 Sheet，将本项专属《施工机械台时费计算表》放到建筑与安装各单价 Sheet 上方，单独产出 `学号+姓名+石方工程、混凝土工程、模板工程、钻孔、灌浆工程单价表.xlsx`，并统一升级单价汇总表与各概算表的双层表头和分部小计样式。
- [1796187819] 在 GitHub 检索 PDF/DOCX 转 Markdown 开源项目（`microsoft/markitdown`、`RapidAI/RapidOCR`、`opendatalab/MinerU`、`datalab-to/marker` 等），结合目标目录 9 个纯扫描 PDF（共 3,744 页）与 1 个旧版 `.doc` 的实测情况，编写 `convert_to_md.py`（`pymupdf` + `RapidOCR` + `textutil` + `markitdown`）并将全部 10 个文件批量转换为 Markdown 输出至 `水利工程造价定额（2025版）/md_output/`（共 102,112 行）。
- [1796192061] 对照 `水利工程造价定额（2025版）/md_output/` 逐项核验编制规定、机械台时费及引水隧洞等定额参数；补充 `学号+姓名+总概算表.xlsx` 导出并修复 `budget_data.py` Python 3.9 类型注解兼容，更新 `tests/test_budget.py`（24 份产出校验）与 `README.md`，通过 `ast.parse` 静态检查后推送 `feat/issue-5`（`5cfe25d`）。
- [1796192061] 远端 CI（run `46822934985`）全部通过，下载最新 `budget-reports`（24 份文件）归档至 `doc/` 目录，整理完成四象限 `tasklist.md` 准备合并 PR #6 并关闭 issue #5。
- [1796202913] 切出 `feat/issue-7` 分支，在 `budget_data.py` 中为 `安-02 母线(带形铜母线 750mm²)`（定额 `07017`）补上铝母线定额人工系数 `1.4`，与高海拔人工系数（`1.35` / `1.20`）连乘而非替换，另两张安装单价表保持不变；同步补充 `tests/test_budget.py` 单元测试与 `README.md` 说明。
- [1796203028] 提交 PR #8 后远端 CI（run `46849248628`）全部通过，下载最新 `budget-reports`（24 份文件）更新归档至 `doc/` 目录，按四象限整理完成 `tasklist.md`，准备合并 PR #8 并关闭 issue #7。
- [1796292370] 读取 issue #9 要求并与用户对齐三项方案：全部单价表与汇总表统一改成公式版、汇总表单价列放 `=ROUND(SUM(F:M), 2)`、所有金额公式嵌套 `=ROUND(..., 2)`；切出 `feat/issue-9` 分支。
- [1796292572] 在 `budget_calc.py` 补充原始人工/机械定额消耗量字段，修改 `export_reports.py` 将全部单价表与单价汇总表改为 Excel 公式版（人工/机械系数写入数量公式，`安-02` 保留 `23.8` 不重复叠加 `1.4`，各项小计/合计与汇总表单价列均使用 `=ROUND(..., 2)` 公式），同步更新 `tests/test_budget.py` 与 `README.md`。
- [1796292572] 提交 PR #10 后远端 CI（run `47083134931`）全部通过，下载最新 `budget-reports`（24 份文件）更新归档至 `doc/` 目录，按四象限整理完成 `tasklist.md`，准备合并 PR #10 并关闭 issue #9。
- [1796295069] 读取 issue #11 要求并与用户对齐三项方案：输出目录与 24 份文件统一改用 `44`/`51` 序号前缀、全部 11 张 xlsx 表下方及 docx 同步标注 `md_output` 数据来源、单价表数量列显示格式改为 `0.00` 两位小数（底层公式精确值不变）；切出 `feat/issue-11` 分支。
- [1796295069] 修改 `budget_data.py`（增加 `seq_no`）、`export_reports.py`（序号命名、`0.00` 两位小数显示格式、每张表下方 `_append_source_note` 标注 `md_output` 具体文件与定额编号）、`tests/test_budget.py` 与 `README.md`，通过 `ast.parse` 静态语法检查。
- [1796295069] 推送 `feat/issue-11` 并创建 PR #12，远端 CI（run `47090057972`）全部通过；清理旧学号目录后下载最新 `budget-reports`（`44黄盈斌/`、`51冯宇浩/` 共 24 份文件）归档至 `doc/`，按四象限整理完成 `tasklist.md`，准备合并 PR #12 并关闭 issue #11。
- [1796298998] 回退 PR #14 并重新打开 issue #13，切出 `feat/issue-13` 分支；依据 `水利工程造价定额（2025版）/md_output/《水利工程设计概(估)算编制规定（工程部分）》.md` 核对“直接费 / 基本直接费 / 人工费”对应页码（第66页费用构成、第79页表4-1人工预算单价、第86/87页建筑/安装单价编制公式）。
- [1796298998] 修改 `export_reports.py`、`tests/test_budget.py` 与 `README.md`：清理全部 `.md` 与 `md_output` 字样，并在所有 11 个 `.xlsx` 右侧独立溯源小表 `数据来源` 行填入上述具体书名与页码/表号；通过 `ast.parse` 静态语法检查。
- [1796298998] 推送 `feat/issue-13` 并创建 PR #15，远端 CI（run `47100647787`）全部通过；下载最新 `budget-reports`（24 份文件）归档至 `doc/`，按四象限整理完成 `tasklist.md` 随 PR #15 推送待合并。
- [1796888744] 克隆 `C0verSnow/Homework` 到本地并切出 `feat/issue-16` 分支；读取 issue #16 与《水利工程造价》实训指导书-2026ZWY.doc，并与用户一次性对齐 3 项方案（每人目录只保留 2 个汇总文件、保留指导书第 1 页封面并填入 24水工4班/姓名/学号、自动去重跳过 5 项隧洞重复表、Word 自动对 Excel 公式求值且宽表切横向排版）。
- [1796888994] 在 GitHub 检索同类开源参考（`python-openxml/python-docx`、`vinci1it2000/formulas`、`bradbase/xlcalculator`），新增 `consolidate_reports.py`，同步修改 `budget_data.py`（补 `class_name`）、`export_reports.py`（支持默认全量汇总与 `--from-doc` 目录汇总）、`tests/test_budget.py` 与 `README.md`，通过 `ast.parse` 静态检查后推送并创建 PR #17。
- [1796889285] 排查远端 CI 单价公式 0.01/0.02 差异，发现 Python 二进制浮点噪声及银行家舍入与真实 Excel `ROUND` 差异及旧脚本 `%g` 截断问题，改用 `Decimal` + `ROUND_HALF_UP` 求值并修复 `%g` 格式化，沉淀为顶部问题4解决模板。
- [1796889907] 远端 CI（run `48500624209`）全部通过；下载 `budget-reports` 校验 29 个 Sheet、55 张 Word 表、封面信息及横向分节无误，清理 `doc/` 下旧的 24 个分散文件并归档最新 4 个汇总文件，按四象限整理 `tasklist.md` 准备提交最终归档并合并 PR #17、关闭 issue #16。

## 没做：

## 在做：
