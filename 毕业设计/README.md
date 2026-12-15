# 24水工4班毕业设计分工责任报告（黄场坑治理工程）

基于目录 `毕业设计指导书-24水工4班-2026.11.21/` 原始资料（《1-毕业设计指导书-24水工4班-2026.11.21.doc》、地勘与测量报告、工程量参考模板、学院排版格式规范及三村参考案例），使用 **Python + Typst** 从同一份单一数据源自动生成：

1. 正式排版版 [`毕业设计/分工责任报告.pdf`](分工责任报告.pdf)
2. 面向组内直接照单执行的大白话版 [`毕业设计/各人员产出文件清单.md`](各人员产出文件清单.md)（逐人写明 `.docx`、`.xlsx`、`.dwg` CAD 图、`.pdf`、`.pptx` 等具体文件、用途与交接周次）

## 7 人分工与工作量均衡概览

全组 6 周总投入 **418 标准工时**（人均 **59.71 h**），单人纯工时极差仅 2 h（偏差 `-1.20% ～ +2.15%`，最大/最小比 `1.034`，变异系数 `1.5%`）；按工程计算与 CAD 制图难度系数 `1.10` 加权后偏差 `-1.49% ～ +4.43%`，全部控制在 ±5% 以内：

| 序号 | 姓名 | 角色定位 | 主责报告章节 | 核心交付物 | 核定工时 | 占比 | 较均值偏差 |
| :-: | :-: | --- | --- | --- | :-: | :-: | :-: |
| 1 | 冯宇浩 | 项目组长 / 总体统筹、任务规模与统稿排版 | 第1、4、12章及全组格式终审 | 地理位置图、工程特性表、甘特图、答辩框架 | 60 h | 14.35% | +0.48% |
| 2 | 罗焕恒 | 水文地质专业负责人与总平面制图 | 第2章水文、第3章工程地质 | 1:500 总平面布置图、水面线对比图、地质参数表 | 59 h | 14.11% | -1.20% |
| 3 | 黄山 | 工程布置与护岸结构设计负责人 | 第5章 5.1～5.6节（清淤/护岸/桥涵） | 清淤纵断面图、双层格宾等结构大样图、冲刷计算 | 61 h | 14.59% | +2.15% |
| 4 | 黄盈斌 | 横断面 CAD 制图与工程量计算负责人 | 第5章 5.7节及工程量计算说明 | 9～12 个控制横断面 CAD 图、工程量计算表 Excel | 61 h | 14.59% | +2.15% |
| 5 | 陈益铖 | 岸坡稳定分析与结构安全计算负责人 | 第5章 岸坡稳定与结构安全专题 | 坡式/墙式/渗流三类公式计算书与受力滑弧简图 | 59 h | 14.11% | -1.20% |
| 6 | 植秀坚 | 施工组织设计与工程管理负责人 | 第6章施工组织、第10章工程管理 | 施工总平面布置图、施工进度横道图、土石方平衡 | 59 h | 14.11% | -1.20% |
| 7 | 肖晟昱 | 投资概算、环保水保与附属专题负责人 | 第7、8、9、11章（环保/水保/占地/概算） | 总概算与分部概算表（838.19 万）、设计概算书 | 59 h | 14.11% | -1.20% |

## 目录结构

```text
毕业设计/
├── .gitignore
├── README.md                  # 本文档
├── report_data.py             # 单一数据源、入口一次性校验与工作量均衡统计
├── report_template.typ        # Typst 中文工程报告模板（含矢量堆叠柱状图与 6 周甘特图）
├── generate_report.py         # 主入口脚本：加载校验数据并同步编译 PDF 与大白话文件清单 MD
├── tests/
│   └── test_report.py         # 真实端到端测试（数据均衡断言 + pypdf 校验 + MD 清单校验）
├── 分工责任报告.pdf            # 远端 CI 编译并逐页视觉核验后归档的最终 PDF
├── 各人员产出文件清单.md        # 远端 CI 同步生成并归档的大白话版逐人产出文件清单
└── fengyuhao/                 # 冯宇浩（项目组长）全套毕业设计交付流水线与终版归档（详见 fengyuhao/README.md）
```

## 冯宇浩组长全套交付入口（`毕业设计/fengyuhao/`）

独立子目录 [`毕业设计/fengyuhao/`](fengyuhao/README.md) 包含冯宇浩名下全部 5 份小组共享文件、个人独立提交版（≥ 10,000 字）初步设计报告及 2 张 300 DPI 配套统计图的自动生成脚本与 CI 验证归档成品（位于 `fengyuhao/output/`），支持队友定稿 `.docx` 放入 `fengyuhao/chapters/` 一键热插拔合流。

## 使用方式与远端 CI 流程

- 生成报告命令（在 `毕业设计/` 目录下执行）：`python generate_report.py --output output/分工责任报告.pdf --md-output output/各人员产出文件清单.md`
- 推送或提交 PR 后，GitHub Actions（`.github/workflows/ci.yml`）并行执行：
  1. `graduation-report`：安装 `fonts-noto-cjk` 与 `poppler-utils`，运行 `python -m pytest -v --ignore=fengyuhao`、编译 PDF、核验 Noto CJK 字体嵌入并渲染 150 DPI 逐页 PNG 预览图，上传产物 `graduation-division-report`；
  2. `fengyuhao-deliverables`：在 `毕业设计/fengyuhao` 生成全部原生 Office 文件与 300 DPI 图件，经 Ubuntu 无头 LibreOffice 导出 PDF、核验中文字体嵌入、渲染 150 DPI 预览图并跑通端到端测试；
  3. `legacy-budget-ago`：保留 `ago/` 目录既有造价实训回归测试与导出流程。

## 借鉴的开源项目

本项目在技术选型与排版设计阶段于 GitHub 检索并借鉴了以下维护活跃、许可证明确的开源项目（仅借鉴架构与设计思路，未直接复制源码）：

- **Typst** (`typst/typst`)：[https://github.com/typst/typst](https://github.com/typst/typst)（Apache-2.0）——高性能现代排版引擎，原生支持 CJK 标点挤压与中西文混排间距。
- **typst-py** (`messense/typst-py`)：[https://github.com/messense/typst-py](https://github.com/messense/typst-py)（Apache-2.0）——Typst 的 Python 原生绑定，支持确定性时间戳与 `sys_inputs` JSON 注入编译。
- **modern-nju-thesis** (`nju-lug/modern-nju-thesis`)：[https://github.com/nju-lug/modern-nju-thesis](https://github.com/nju-lug/modern-nju-thesis)（MIT）、**thuthesis-typst** (`tuna/thuthesis-typst`)：[https://github.com/tuna/thuthesis-typst](https://github.com/tuna/thuthesis-typst)（MIT）、**modern-sjtu-thesis** (`sjtug/modern-sjtu-thesis`)：[https://github.com/sjtug/modern-sjtu-thesis](https://github.com/sjtug/modern-sjtu-thesis)（MIT）——参考中国高校 Typst 扉页、中文字体映射、页码重置与三线表设计规范。
- **pypdf** (`py-pdf/pypdf`)：[https://github.com/py-pdf/pypdf](https://github.com/py-pdf/pypdf)（BSD-3-Clause）——用于自动化测试中真实解析 PDF 页数、文本完整性与中文字体嵌入情况。
