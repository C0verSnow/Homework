"""编译生成《毕业设计分工责任报告.pdf》与大白话版《各人员产出文件清单.md》主入口脚本。

开源技术栈与设计参考：
- Typst 排版引擎：https://github.com/typst/typst (Apache-2.0)
- Python 绑定 typst-py：https://github.com/messense/typst-py (Apache-2.0)
- 中文高校 Typst 排版规范参考：https://github.com/nju-lug/modern-nju-thesis (MIT)
"""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from typing import Any

import typst

from report_data import build_validated_payload

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "report_template.typ"
DEFAULT_OUTPUT_PATH = BASE_DIR / "output" / "分工责任报告.pdf"
DEFAULT_MD_OUTPUT_PATH = BASE_DIR / "output" / "各人员产出文件清单.md"
# 固定 UTC 时间戳确保相同数据下编译生成的 PDF 字节稳定可复现
FIXED_CREATION_TIMESTAMP = datetime(2026, 12, 15, 0, 0, 0, tzinfo=timezone.utc)


def generate_report(output_path: Path = DEFAULT_OUTPUT_PATH) -> Path:
    """加载校验后的分工数据，调用 Typst 编译生成 PDF 并返回输出路径。"""
    payload = build_validated_payload()
    resolved_output = Path(output_path).resolve()
    resolved_output.parent.mkdir(parents=True, exist_ok=True)

    sys_inputs = {"data": json.dumps(payload, ensure_ascii=False)}
    typst.compile(
        str(TEMPLATE_PATH),
        output=str(resolved_output),
        root=str(BASE_DIR),
        sys_inputs=sys_inputs,
        timestamp=FIXED_CREATION_TIMESTAMP,
    )
    return resolved_output


def generate_deliverables_md(output_path: Path = DEFAULT_MD_OUTPUT_PATH) -> Path:
    """基于同一份校验数据源生成大白话版《各人员产出文件清单.md》。"""
    payload = build_validated_payload()
    resolved_output = Path(output_path).resolve()
    resolved_output.parent.mkdir(parents=True, exist_ok=True)
    resolved_output.write_text(render_file_deliverables_md(payload), encoding="utf-8")
    return resolved_output


def render_file_deliverables_md(payload: dict[str, Any]) -> str:
    """将结构化分工与文件清单渲染为通俗易懂的大白话 Markdown 文档。"""
    meta = payload["meta"]
    members = payload["members"]
    summary = payload["workload_summary"]
    deliverables = payload["file_deliverables"]
    plain_intros = payload["member_plain_intros"]
    personal_pack = payload["personal_submission_pack"]

    lines: list[str] = [
        f"# {meta['class_name']}毕业设计各人员产出文件清单（大白话版）",
        "",
        f"> 对应课题：**{meta['project_name']}**（设计周期：第 1 周～第 {meta['total_weeks']} 周，共 {summary['member_count']} 人，人均 {summary['mean_hours']} 标准工时）",
        "> 本文档与 [`分工责任报告.pdf`](分工责任报告.pdf) 由同一份数据源自动生成，专门用大白话写清楚**每个人具体要交哪些 `.docx`、`.xlsx`、`.dwg` CAD 图、`.pdf` 和 `.pptx` 文件**，照着清单一项项勾完就能稳妥交差。",
        "",
        "## 先说大前提：小组共享文件 + 每人必须单交的文件",
        "",
        "按《1-毕业设计指导书》规定，咱们 7 个人是“**小组分工干重活 + 个人独立交报告**”双轨制，千万别搞混：",
        "",
        "1. **小组分工产出文件（下面每人清单里的文件）**：最费时间的 CAD 图纸（`.dwg`）、工程量/稳定/概算 Excel（`.xlsx`）和各专业章节 Word（`.docx`）拆给 7 个人各自负责，做完交叉检查后放群里共享，保证全组数据完全统一（治理河长 `2.313 km`、护岸 `4.507 km`、重建排水涵 `4 座`、重建机耕桥 `1 座`、参考总投资 `838.19 万元`）。",
        f"2. **个人最终必须单交的文件（第 6 周每人一份）**：哪怕你是画图或算量的，最后学院要求**每个人自己都要交 1 份完整毕业设计成果报告（正文不少于 {meta['min_individual_words']} 字）**。自己负责的章节写透，其余章节拿小组共享成果用自己的话重新组织，千万不要直接整段复制队友的 Word。",
        "",
        "## 7 个人要交的文件一眼看全",
        "",
        "| 序号 | 姓名 | 主责方向（大白话） | 需产出的共享文件数 | 涉及文件格式 | 核定工时 | 交叉帮谁复核 |",
        "| :-: | :-: | --- | :-: | --- | :-: | :-: |",
    ]

    for m in members:
        own_files = [f for f in deliverables if f["owner"] == m["name"]]
        exts = "、".join(_unique_in_order(f["file_ext"] for f in own_files))
        lines.append(
            f"| {m['seq']} | **{m['name']}** | {m['role']} | {len(own_files)} 个 | {exts} | {m['total_hours']} h | {m['reviewer_of'].split('（')[0]} |"
        )

    lines.append("")
    lines.append("## 逐人详细文件清单（照表干活、逐项打勾）")
    lines.append("")

    for m in members:
        own_files = [f for f in deliverables if f["owner"] == m["name"]]
        lines.extend(
            [
                f"### {m['seq']}. {m['name']}（{m['role']}｜{m['total_hours']} h）",
                "",
                f"- **一句话看懂你干啥**：{plain_intros[m['name']]}",
                f"- **互审搭档**：你负责帮 **{m['reviewer_of']}** 把关；你交出来的文件由 **{m['reviewed_by']}** 帮你复核。",
                "",
                "| 序号 | 建议文件名 | 文件格式 | 里面要写/画啥（大白话） | 做好给谁用 | 什么时候交 |",
                "| :-: | --- | :-: | --- | --- | :-: |",
            ]
        )
        for idx, f in enumerate(own_files, start=1):
            lines.append(
                f"| {idx} | `{f['filename']}` | `{f['file_ext']}` | {f['plain_desc']} | {f['downstream']} | {f['due_label']} |"
            )
        lines.append("")
        lines.append(
            f"- **个人最终提醒**：以上 {len(own_files)} 个文件是你的小组主责交付；第 6 周还要按下面《每人必交个人打包清单》整出一份属于你自己的 ≥{meta['min_individual_words']} 字个人版 `.docx` / `.pdf` 报告。"
        )
        lines.append("")

    lines.extend(
        [
            "## 按文件类型汇总（全组一共要收齐多少个共享文件）",
            "",
            f"全组共有 **{len(deliverables)} 个**核心共享文件，按格式归类方便组长（冯宇浩）收档核数：",
            "",
        ]
    )

    category_order = _unique_in_order(f["category"] for f in deliverables)
    for cat in category_order:
        cat_files = [f for f in deliverables if f["category"] == cat]
        lines.extend(
            [
                f"### {cat}（共 {len(cat_files)} 个）",
                "",
                "| 负责人 | 建议文件名 | 文件格式 | 截止时间 | 用途简述 |",
                "| :-: | --- | :-: | :-: | --- |",
            ]
        )
        for f in cat_files:
            lines.append(
                f"| {f['owner']} | `{f['filename']}` | `{f['file_ext']}` | {f['due_label']} | {f['downstream']} |"
            )
        lines.append("")

    lines.extend(
        [
            "## 第 1 周～第 6 周文件交接时间轴（第几周谁交啥）",
            "",
            "按时间顺序排好了谁先交、谁接着用，卡住不交后面同学就没法开工：",
            "",
        ]
    )

    for week in range(1, meta["total_weeks"] + 1):
        week_files = [f for f in deliverables if f["due_week"] == week]
        lines.append(f"### 第 {week} 周")
        lines.append("")
        if not week_files:
            lines.append("- 本周无新增定稿文件，集中推进图纸绘制与公式验算。")
        else:
            for f in week_files:
                lines.append(
                    f"- **{f['due_label']}｜{f['owner']}** 交 `{f['filename']}`（`{f['file_ext']}`） → 给 **{f['downstream']}**"
                )
        lines.append("")

    lines.extend(
        [
            "## 第 6 周每人必交个人打包清单（7 个人都要交）",
            "",
            "除上面各自负责的小组共享文件外，最后答辩前每个人自己的文件夹里都必须备齐以下文件：",
            "",
        ]
    )
    for idx, item in enumerate(personal_pack, start=1):
        lines.append(f"{idx}. **`{item['filename']}`**：{item['desc']}")
    lines.append("")

    return "\n".join(lines)


def _unique_in_order(items: Any) -> list[str]:
    seen: set[str] = set()
    result: list[str] = []
    for item in items:
        if item not in seen:
            seen.add(item)
            result.append(item)
    return result


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="生成《从化区城郊街黄场坑治理工程初步设计报告编制》分工责任报告 PDF 及大白话文件清单 MD"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"输出 PDF 路径（默认：{DEFAULT_OUTPUT_PATH}）",
    )
    parser.add_argument(
        "--md-output",
        type=Path,
        default=DEFAULT_MD_OUTPUT_PATH,
        help=f"输出大白话文件清单 Markdown 路径（默认：{DEFAULT_MD_OUTPUT_PATH}）",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    pdf_file = generate_report(args.output)
    md_file = generate_deliverables_md(args.md_output)
    print(f"Generated PDF: {pdf_file} ({pdf_file.stat().st_size} bytes)")
    print(f"Generated MD:  {md_file} ({md_file.stat().st_size} bytes)")
