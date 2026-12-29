"""Main entrypoint generating all 10 CAD assignments (DXF + black-bg CAD PNGs)."""

from __future__ import annotations

from pathlib import Path

from hw1_to_3 import build_hw1, build_hw2, build_hw3
from hw4_to_6_p197_200 import build_hw4, build_hw5, build_hw6
from hw7_to_8_p201_205 import build_hw7, build_hw8
from hw9_1_exercises import build_hw9_1


def generate_all(out_dir: Path | None = None) -> list[Path]:
    out = out_dir or (Path(__file__).resolve().parent / "output")
    out.mkdir(parents=True, exist_ok=True)

    generated: list[Path] = []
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
    return generated


if __name__ == "__main__":
    files = generate_all()
    print(f"Generated {len(files)} CAD files:")
    for f in files:
        print(f"  - {f}")
