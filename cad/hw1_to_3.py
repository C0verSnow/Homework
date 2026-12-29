"""Generators for 作业1, 作业2, and 第3次作业.

- 作业1: 9 standard layers + 7 horizontal lines using the 7 drawing layers, show lineweight.
- 作业2 Q1: 140x32 title block (no text) inside A3 frame, show lineweight.
- 作业2 Q2: 9 layers + A4 rectangle (297x210) on 5细实线 with bottom-left at (0, 0), show lineweight.
- 第3次作业: SL/T 73.1-2026 A3 frame + 120x58 title block with text (设计=冯宇浩), show lineweight.
"""

from __future__ import annotations

from pathlib import Path

from cad_lib import (
    CLASS_NAME,
    L_CENTER,
    L_DIM,
    L_HATCH,
    L_HIDDEN,
    L_MEDIUM,
    L_THICK,
    L_THIN,
    STUDENT_FILE_TAG,
    STUDENT_ID,
    STUDENT_NAME,
    DrawCtx,
    draw_a3_frame,
    draw_a4_frame_origin,
    draw_student_stamp,
    draw_title_block_2026,
    draw_title_block_hw2,
    new_cad_doc,
    save_and_render,
)


def build_hw1(out_dir: Path) -> list[Path]:
    """作业1: 7 lines across the 7 drawing layers (with layer labels on left)."""
    doc = new_cad_doc(ltscale=2.0)
    msp = doc.modelspace()
    ctx = DrawCtx(msp, 0.0, 0.0)

    seven_layers = [
        (L_THICK, "1粗实线 (红, Continuous, 0.70mm)"),
        (L_CENTER, "2点划线 (洋红, CENTER2, 0.18mm)"),
        (L_HATCH, "3剖面线 (蓝, Continuous, 0.18mm)"),
        (L_DIM, "4文字尺寸 (绿, Continuous, 0.18mm)"),
        (L_THIN, "5细实线 (白, Continuous, 0.18mm)"),
        (L_HIDDEN, "6虚线 (青, ACAD_ISO02W100, 0.35mm)"),
        (L_MEDIUM, "7中粗线 (紫202, Continuous, 0.35mm)"),
    ]
    for idx, (layer_name, desc) in enumerate(seven_layers):
        y = 100.0 - idx * 14.0
        ctx.line((20.0, y), (200.0, y), layer=layer_name)
        ctx.text(desc, (20.0, y + 3.5), height=3.0, layer=L_DIM)
    draw_student_stamp(msp, (20.0, 2.0), height=3.5)

    # Naming per 作业1 requirement: 班级+学号+姓名 / 学号+姓名+日期
    folder = out_dir / "第1次作业" / f"{CLASS_NAME}+{STUDENT_ID}+{STUDENT_NAME}"
    dxf_path = folder / f"{STUDENT_FILE_TAG}.dxf"
    png_path = out_dir / "第1次作业" / f"第1次作业_{STUDENT_FILE_TAG}.png"
    save_and_render(doc, dxf_path, png_path, show_lineweight=True)
    return [dxf_path, png_path]


def build_hw2(out_dir: Path) -> list[Path]:
    """第2次作业: Q1 (A3 + 140x32 title block without text) + Q2 (A4 297x210 at origin)."""
    outputs: list[Path] = []

    # Q1: A3 frame + 140x32 title block (no text), show lineweight
    doc1 = new_cad_doc()
    msp1 = doc1.modelspace()
    _, iy0, ix1, _ = draw_a3_frame(msp1)
    draw_title_block_hw2(msp1, ix1, iy0, with_text=False)
    draw_student_stamp(msp1, (30.0, 10.0), height=3.5)
    dxf1 = out_dir / "第2次作业" / f"第2次作业_1_{STUDENT_FILE_TAG}.dxf"
    png1 = out_dir / "第2次作业" / f"第2次作业_1_{STUDENT_FILE_TAG}.png"
    save_and_render(doc1, dxf1, png1, show_lineweight=True)
    outputs.extend([dxf1, png1])

    # Q2: A4 297x210 on 5细实线 with vertex at (0,0), show lineweight
    doc2 = new_cad_doc()
    msp2 = doc2.modelspace()
    draw_a4_frame_origin(msp2, layer=L_THIN)
    draw_student_stamp(msp2, (10.0, 8.0), height=3.5)
    dxf2 = out_dir / "第2次作业" / f"第2次作业_2_{STUDENT_FILE_TAG}.dxf"
    png2 = out_dir / "第2次作业" / f"第2次作业_2_{STUDENT_FILE_TAG}.png"
    save_and_render(doc2, dxf2, png2, show_lineweight=True)
    outputs.extend([dxf2, png2])

    return outputs


def build_hw3(out_dir: Path) -> list[Path]:
    """第3次作业: 2026新标准 A3图框 + 120x58 标题栏（含文字，设计栏含姓名），显示线宽."""
    doc = new_cad_doc()
    msp = doc.modelspace()
    _, iy0, ix1, _ = draw_a3_frame(msp)
    draw_title_block_2026(
        msp,
        ix1,
        iy0,
        drawing_name="",
        drawing_no="03",
        scale_str="1:1",
        designer=STUDENT_NAME,
    )
    dxf_path = out_dir / "第3次作业" / f"第3次作业_{STUDENT_FILE_TAG}.dxf"
    png_path = out_dir / "第3次作业" / f"第3次作业_{STUDENT_FILE_TAG}.png"
    save_and_render(doc, dxf_path, png_path, show_lineweight=True)
    return [dxf_path, png_path]
