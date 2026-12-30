"""Main entrypoint generating all 25 CAD & paper workbook assignments."""

from __future__ import annotations

from pathlib import Path

from hw1_to_3 import build_hw1, build_hw2, build_hw3
from hw4_to_6_p197_200 import build_hw4, build_hw5, build_hw6
from hw4_workbook import build_hw4_workbook
from hw7_to_8_p201_205 import build_hw7, build_hw8
from hw9_1_exercises import build_hw9_1
from hw10_1_views import build_hw10_1
from hw12_1_arch import build_hw12_1
from hw15_sections import build_hw15
from hw16_sections import build_hw16
from workbook_handdraw import build_all_workbooks


def generate_all(out_dir: Path | None = None) -> list[Path]:
    out = out_dir or (Path(__file__).resolve().parent / "output")
    out.mkdir(parents=True, exist_ok=True)

    generated: list[Path] = []
    # Existing 10 CAD assignments
    generated.extend(build_hw1(out))
    generated.extend(build_hw2(out))
    generated.extend(build_hw3(out))
    generated.extend(build_hw4(out, show_dims=False))
    generated.extend(build_hw5(out, show_dims=False))
    generated.extend(build_hw6(out, show_dims=False))
    generated.extend(build_hw7(out, show_dims=False))
    generated.extend(build_hw8(out, show_dims=False))
    generated.extend(build_hw9_1(out))
    # 第9-2次作业: 课本 P197-205 全套尺寸标注（不显示线宽）
    generated.extend(build_hw4(out, show_dims=True))
    generated.extend(build_hw5(out, show_dims=True))
    generated.extend(build_hw6(out, show_dims=True))
    generated.extend(build_hw7(out, show_dims=True))
    generated.extend(build_hw8(out, show_dims=True))

    # Newly completed 5 CAD assignments (作业4, 第10-1次作业, 第12-1次作业, 作业15, 作业16)
    generated.extend(build_hw4_workbook(out))
    generated.extend(build_hw10_1(out))
    generated.extend(build_hw12_1(out))
    generated.extend(build_hw15(out))
    generated.extend(build_hw16(out))

    # Newly completed 10 paper workbook assignments (作业5 - 作业14, 27 full-res hand-drawn pages)
    generated.extend(build_all_workbooks(out))
    return generated


if __name__ == "__main__":
    files = generate_all()
    print(f"Generated {len(files)} CAD & workbook files:")
    for f in files:
        print(f"  - {f}")
