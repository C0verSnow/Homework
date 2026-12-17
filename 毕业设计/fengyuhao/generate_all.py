"""冯宇浩毕业设计全部交付物一键编排总入口。

按固定依赖顺序生成全部原生 Office 与高清图件：
1. `validate_project_data()` 单一入口数据校验
2. `build_maps()` 生成 3 张 300 DPI 高清工程图（供 Word 与 PPTX 嵌入）
3. `build_excel()` 生成工程特性汇总表与 6 周进度甘特图（5 个 Sheet）
4. `build_all_docx()` 生成 3 份规范 Word 报告（支持 `chapters/` 队友章节热插拔合流）
5. `build_pptx()` 生成 22 页 16:9 答辩汇报 PPTX
"""

from __future__ import annotations

import argparse
from pathlib import Path

try:
    from build_docx import build_all_docx
    from build_excel import build_excel
    from build_maps import build_maps
    from build_pptx import build_pptx
    from project_data import CHAPTERS_DIR, OUTPUT_DIR, OUTPUT_FILES, validate_project_data
except ImportError:
    from .build_docx import build_all_docx
    from .build_excel import build_excel
    from .build_maps import build_maps
    from .build_pptx import build_pptx
    from .project_data import CHAPTERS_DIR, OUTPUT_DIR, OUTPUT_FILES, validate_project_data


def generate_all(
    output_dir: Path | None = None,
    chapters_dir: Path | None = None,
    basemap: Path | None = None,
) -> dict[str, Path]:
    """顺序执行全部生成器并返回 8 项成品路径映射。"""
    validate_project_data()
    out_dir = Path(output_dir) if output_dir is not None else OUTPUT_DIR
    chap_dir = Path(chapters_dir) if chapters_dir is not None else CHAPTERS_DIR
    out_dir.mkdir(parents=True, exist_ok=True)

    results: dict[str, Path] = {}
    results.update(build_maps(output_dir=out_dir, basemap=basemap))
    results["characteristics_xlsx"] = build_excel(output_dir=out_dir)
    results.update(build_all_docx(output_dir=out_dir, chapters_dir=chap_dir))
    results["defense_pptx"] = build_pptx(output_dir=out_dir)

    _verify_expected_outputs(results)
    return results


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="一键生成冯宇浩毕业设计全部原生 Office 与工程图件")
    parser.add_argument("--output-dir", type=Path, default=None, help="自定义输出目录（默认 project_data.OUTPUT_DIR）")
    parser.add_argument("--chapters-dir", type=Path, default=None, help="队友章节热插拔目录（默认 project_data.CHAPTERS_DIR）")
    parser.add_argument("--basemap", type=Path, default=None, help="可选外部奥维卫星底图路径（叠加到地理位置图）")
    args = parser.parse_args(argv)

    stats = validate_project_data()
    outputs = generate_all(
        output_dir=args.output_dir,
        chapters_dir=args.chapters_dir,
        basemap=args.basemap,
    )
    print(
        f"数据契约核验通过：{stats['graduation_year']} | 指导教师：{stats['advisor_name']} | "
        f"清疏断面 {stats['station_count']} 个（原水面线参考 {stats['waterline_ref_station_count']} 个） | "
        f"实测中心线 {stats['centerline_vertex_count']} 顶点（{stats['centerline_arc_length_m']:.2f} m） | "
        f"差异台账 {stats['discrepancy_count']} 条"
    )
    print(f"全部 {len(outputs)} 项毕业设计交付物生成完成：")
    for key, path in outputs.items():
        print(f"  - [{key}] {path} ({path.stat().st_size:,} bytes)")


def _verify_expected_outputs(results: dict[str, Path]) -> None:
    expected_keys = set(OUTPUT_FILES.keys())
    missing_keys = expected_keys - set(results.keys())
    if missing_keys:
        raise RuntimeError(f"流水线缺少预期输出键：{sorted(missing_keys)}")
    for key, path in results.items():
        if not path.is_file() or path.stat().st_size == 0:
            raise RuntimeError(f"交付文件未生成或为空：[{key}] {path}")


if __name__ == "__main__":
    main()
