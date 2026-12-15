"""编译生成《毕业设计分工责任报告.pdf》主入口脚本。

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

import typst

from report_data import build_validated_payload

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_PATH = BASE_DIR / "report_template.typ"
DEFAULT_OUTPUT_PATH = BASE_DIR / "output" / "分工责任报告.pdf"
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


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="生成《从化区城郊街黄场坑治理工程初步设计报告编制》7人分工责任报告 PDF"
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT_PATH,
        help=f"输出 PDF 路径（默认：{DEFAULT_OUTPUT_PATH}）",
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = _parse_args()
    out_file = generate_report(args.output)
    print(f"Generated: {out_file} ({out_file.stat().st_size} bytes)")
