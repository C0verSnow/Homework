"""Generator for 作业15: 习题册 P44-46 剖视图（CAD绘图，区分粗细实线、虚线、剖面线、点划线）.

Covers:
- Sheet 1 (P44): 5-3 第1题 (1)-(6) 补绘剖视图所缺图线（6幅，金属45°剖面线）
- Sheet 2 (P45): 5-3 第2题（1-1全剖，钢筋混凝土）& 第3题（1-1全剖，金属）
- Sheet 3 (P46): 5-3 第4题（2-2半剖，混凝土）& 第5题（1-1半剖 + 2-2全剖，混凝土）
"""

from __future__ import annotations

import math
from pathlib import Path

from cad_lib import (
    L_CENTER,
    L_DIM,
    L_HATCH,
    L_HIDDEN,
    L_THICK,
    L_THIN,
    STUDENT_FILE_TAG,
    DrawCtx,
    draw_a3_frame,
    draw_title_block_2026,
    new_cad_doc,
    save_and_render,
)


def _cut_symbol(ctx: DrawCtx, p1: tuple[float, float], p2: tuple[float, float], label: str, arrow_dir: tuple[float, float]):
    """Draw GB section cutting-plane symbol (thick short bars + direction arrows + label)."""
    x1, y1 = p1
    x2, y2 = p2
    dx, dy = x2 - x1, y2 - y1
    dist = math.hypot(dx, dy) or 1.0
    ux, uy = dx / dist, dy / dist
    ax, ay = arrow_dir
    bar = 6.0
    arr = 5.0
    # Thick end bars
    ctx.line((x1, y1), (x1 + ux * bar, y1 + uy * bar), layer=L_THICK)
    ctx.line((x2 - ux * bar, y2 - uy * bar), (x2, y2), layer=L_THICK)
    # Direction ticks + labels
    for px, py in ((x1 + ux * 2.0, y1 + uy * 2.0), (x2 - ux * 2.0, y2 - uy * 2.0)):
        ctx.line((px, py), (px + ax * arr, py + ay * arr), layer=L_THICK)
        ctx.text(label, (px + ax * (arr + 3.2), py + ay * (arr + 3.2)), height=3.2, layer=L_DIM)


# ---------------------------------------------------------------------------
# P44: 5-3 第1题 (1)-(6)
# ---------------------------------------------------------------------------

def _draw_p44_1(ctx: DrawCtx):
    """P44 1(1): Ø36x28 cylinder with Ø18 chamfer + Ø12 blind conical bore."""
    # Front full section
    left_sec = [(-18, 0), (0, 0), (0, 6.5), (-6, 10), (-6, 25), (-9, 28), (-18, 28)]
    right_sec = [(18, 0), (0, 0), (0, 6.5), (6, 10), (6, 25), (9, 28), (18, 28)]
    ctx.poly(left_sec, closed=True)
    ctx.poly(right_sec, closed=True)
    ctx.hatch_poly([left_sec, right_sec], pattern="ANSI31", scale=1.4)
    # Missing horizontal visible lines (added!)
    ctx.line((-9, 28), (9, 28))
    ctx.line((-6, 25), (6, 25))
    ctx.line((-6, 10), (6, 10))
    ctx.line((0, -3), (0, 31), layer=L_CENTER)

    # Top view
    ty = -26.0
    ctx.circle((0, ty), 18)
    ctx.circle((0, ty), 9)
    ctx.circle((0, ty), 6)
    ctx.center_cross((0, ty), 18, ext=2.5)
    ctx.text("1(1)", (0, ty - 24), height=3.5)


def _draw_p44_2(ctx: DrawCtx):
    """P44 1(2): Ø36x30 cylinder with rotated square top hole, Ø24 middle cavity, Ø11.3 bottom hole."""
    left_sec = [(-18, 0), (-5.65, 0), (-5.65, 7), (-12, 7), (-12, 23), (-8, 23), (-8, 30), (-18, 30)]
    right_sec = [(18, 0), (5.65, 0), (5.65, 7), (12, 7), (12, 23), (8, 23), (8, 30), (18, 30)]
    ctx.poly(left_sec, closed=True)
    ctx.poly(right_sec, closed=True)
    ctx.hatch_poly([left_sec, right_sec], pattern="ANSI31", scale=1.4)
    # Missing visible lines: horizontal openings + center vertical ridge of rotated square
    ctx.line((-8, 30), (8, 30))
    ctx.line((-8, 23), (8, 23))
    ctx.line((0, 23), (0, 30))  # back corner ridge of 45°-rotated square hole
    ctx.line((-5.65, 7), (5.65, 7))
    ctx.line((-5.65, 0), (5.65, 0))
    ctx.line((0, -3), (0, 22), layer=L_CENTER)

    ty = -26.0
    ctx.circle((0, ty), 18)
    ctx.circle((0, ty), 12, layer=L_HIDDEN)
    ctx.poly([(0, ty + 8), (8, ty), (0, ty - 8), (-8, ty)], closed=True)
    ctx.circle((0, ty), 5.65)
    ctx.center_cross((0, ty), 18, ext=2.5)
    ctx.text("1(2)", (0, ty - 24), height=3.5)


def _draw_p44_3(ctx: DrawCtx):
    """P44 1(3): Half-section stepped cylinder Ø36/Ø32/Ø24 with conical-stepped bore."""
    # Left half: exterior
    ctx.poly([
        (0, 0), (-12, 0), (-16, 4), (-16, 11), (-18, 11), (-18, 25),
        (-16, 25), (-16, 32), (-12, 36), (0, 36),
    ], closed=False)
    # Missing exterior horizontal lines on left half
    ctx.line((-16, 32), (0, 32))
    ctx.line((-18, 25), (0, 25))
    ctx.line((-18, 11), (0, 11))
    ctx.line((-16, 4), (0, 4))

    # Right half: section
    r_sec = [
        (7, 0), (12, 0), (16, 4), (16, 11), (18, 11), (18, 25),
        (16, 25), (16, 32), (12, 36), (6, 36), (11, 22), (11, 12), (7, 12),
    ]
    ctx.poly(r_sec, closed=True)
    ctx.hatch_poly([r_sec], pattern="ANSI31", scale=1.4)
    # Missing interior horizontal lines on right half
    ctx.line((0, 36), (6, 36))
    ctx.line((0, 22), (11, 22))
    ctx.line((0, 12), (7, 12))
    ctx.line((0, 0), (7, 0))
    ctx.line((0, -3), (0, 39), layer=L_CENTER)

    ty = -26.0
    ctx.circle((0, ty), 18)
    ctx.circle((0, ty), 16)
    ctx.circle((0, ty), 12)
    ctx.circle((0, ty), 6)
    ctx.center_cross((0, ty), 18, ext=2.5)
    ctx.text("1(3)", (0, ty - 24), height=3.5)


def _draw_p44_4(ctx: DrawCtx):
    """P44 1(4): Ø36x28 cylinder with Ø22 upper bore & Ø12 lower through-hole."""
    left_sec = [(-18, 0), (-6, 0), (-6, 8), (-11, 8), (-11, 28), (-18, 28)]
    right_sec = [(18, 0), (6, 0), (6, 8), (11, 8), (11, 28), (18, 28)]
    ctx.poly(left_sec, closed=True)
    ctx.poly(right_sec, closed=True)
    ctx.hatch_poly([left_sec, right_sec], pattern="ANSI31", scale=1.4)
    ctx.line((-11, 28), (11, 28))
    ctx.line((-6, 8), (6, 8))  # missing step line!
    ctx.line((-6, 0), (6, 0))
    ctx.line((0, -3), (0, 31), layer=L_CENTER)

    ty = -26.0
    ctx.circle((0, ty), 18)
    ctx.circle((0, ty), 11)
    ctx.circle((0, ty), 6)
    ctx.center_cross((0, ty), 18, ext=2.5)
    ctx.text("1(4)", (0, ty - 24), height=3.5)


def _draw_p44_5(ctx: DrawCtx):
    """P44 1(5): Ø38x34 cylinder with top obround slot (27x10, depth 7) intersecting Ø14 bore."""
    x_int = math.sqrt(7.0**2 - 5.0**2)  # ~4.899
    left_sec = [(-19, 0), (-7, 0), (-7, 27), (-13.5, 27), (-13.5, 34), (-19, 34)]
    right_sec = [(19, 0), (7, 0), (7, 27), (13.5, 27), (13.5, 34), (19, 34)]
    ctx.poly(left_sec, closed=True)
    ctx.poly(right_sec, closed=True)
    ctx.hatch_poly([left_sec, right_sec], pattern="ANSI31", scale=1.4)
    # Missing intersection lines of Ø14 hole with obround slot back wall
    ctx.line((-13.5, 34), (13.5, 34))
    ctx.line((-7, 27), (-x_int, 27))
    ctx.line((x_int, 27), (7, 27))
    ctx.line((-x_int, 27), (-x_int, 34))
    ctx.line((x_int, 27), (x_int, 34))
    ctx.line((-7, 0), (7, 0))
    ctx.line((-8.5, 25), (-8.5, 36), layer=L_CENTER)
    ctx.line((8.5, 25), (8.5, 36), layer=L_CENTER)
    ctx.line((0, -3), (0, 37), layer=L_CENTER)

    ty = -26.0
    ctx.circle((0, ty), 19)
    ctx.circle((0, ty), 7)
    ctx.arc((-8.5, ty), 5, 90, 270)
    ctx.arc((8.5, ty), 5, -90, 90)
    ctx.line((-8.5, ty + 5), (-x_int, ty + 5))
    ctx.line((x_int, ty + 5), (8.5, ty + 5))
    ctx.line((-8.5, ty - 5), (-x_int, ty - 5))
    ctx.line((x_int, ty - 5), (8.5, ty - 5))
    ctx.center_cross((0, ty), 19, ext=2.5)
    ctx.text("1(5)", (0, ty - 24), height=3.5)


def _draw_p44_6(ctx: DrawCtx):
    """P44 1(6): Half-section base plate (54x30x10) with T-slots & Ø28 stepped-bore boss."""
    # Left half: exterior
    ctx.poly([
        (0, 0), (-27, 0), (-27, 10), (-14, 10), (-14, 24), (0, 24),
    ], closed=False)
    ctx.line((-24, 0), (-24, 10), layer=L_HIDDEN)
    ctx.line((-21, 0), (-21, 4), layer=L_HIDDEN)
    ctx.line((-24, 4), (-21, 4), layer=L_HIDDEN)

    # Right half: section (base + upper boss BOTH hatched!)
    r_sec = [
        (6, 0), (21, 0), (21, 4), (24, 4), (24, 10), (14, 10),
        (14, 24), (10, 24), (10, 10), (6, 10),
    ]
    ctx.poly(r_sec, closed=True)
    ctx.hatch_poly([r_sec], pattern="ANSI31", scale=1.4)
    # Missing visible lines on right half: step at y=10, T-slot back step at x=24, y=4..10, outer edge x=27
    ctx.line((0, 24), (10, 24))
    ctx.line((0, 10), (6, 10))
    ctx.line((0, 0), (6, 0))
    ctx.line((24, 10), (27, 10))
    ctx.line((27, 0), (27, 10))
    ctx.line((21, 0), (27, 0))
    ctx.line((0, -3), (0, 27), layer=L_CENTER)

    ty = -24.0
    ctx.rect(-27, ty - 15, 54, 30)
    ctx.circle((0, ty), 14)
    ctx.circle((0, ty), 10)
    ctx.circle((0, ty), 6)
    ctx.center_cross((0, ty), 27, 15, ext=2.5)
    ctx.text("1(6)", (0, ty - 22), height=3.5)


# ---------------------------------------------------------------------------
# P45: 5-3 第2题 (钢筋混凝土全剖) & 第3题 (金属全剖)
# ---------------------------------------------------------------------------

def _draw_p45_q2(ctx: DrawCtx):
    """P45 第2题: 1-1 全剖视图（钢筋混凝土）."""
    # Completed 1-1 full section (W66 x H38, feet W10 x H8, slab y=8..13, central cruciform opening)
    left_sec = [(0, 0), (10, 0), (10, 8), (20, 8), (20, 34), (0, 34)]
    right_sec = [(46, 8), (56, 8), (56, 0), (66, 0), (66, 38), (46, 38)]
    ctx.poly(left_sec, closed=True)
    ctx.poly(right_sec, closed=True)
    ctx.hatch_poly([left_sec, right_sec], pattern="ANSI31", scale=1.15)
    # Visible back edges of recessed opening & upper step
    ctx.line((0, 34), (0, 38))
    ctx.line((0, 38), (46, 38))
    ctx.line((20, 8), (46, 8))
    ctx.line((38, 8), (38, 38))  # cruciform cross-bar back vertical edge
    ctx.text("1-1", (33, 44), height=4.2)

    # Top view below with 1-1 cut symbol
    ty = -42.0
    ctx.rect(0, ty - 30, 66, 60)
    ctx.line((10, ty - 30), (10, ty + 30), layer=L_HIDDEN)
    ctx.line((56, ty - 30), (56, ty + 30), layer=L_HIDDEN)
    # Cruciform through-opening in top view
    ctx.poly([
        (20, ty - 8), (38, ty - 8), (38, ty - 14), (46, ty - 14),
        (46, ty + 14), (38, ty + 14), (38, ty + 8), (20, ty + 8),
    ], closed=True)
    ctx.line((-4, ty), (70, ty), layer=L_CENTER)
    _cut_symbol(ctx, (-6, ty), (72, ty), "1", (0.0, 1.0))
    ctx.text("P45-2 (钢筋混凝土)", (33, ty - 38), height=3.8)


def _draw_p45_q3(ctx: DrawCtx):
    """P45 第3题: 1-1 全剖视图（金属）."""
    # Base W96 x H10 with open U-slot on left (x=0..17), boss on right centered at x=70 (Ø46, H54, bore Ø30, cross-hole Ø18)
    left_sec = [(17, 0), (55, 0), (55, 54), (47, 54), (47, 10), (17, 10)]
    right_sec = [(85, 0), (96, 0), (96, 10), (93, 10), (93, 54), (85, 54)]
    ctx.poly(left_sec, closed=True)
    ctx.poly(right_sec, closed=True)
    ctx.hatch_poly([left_sec, right_sec], pattern="ANSI31", scale=1.5)
    # Left U-slot open front/back edge
    ctx.poly([(0, 0), (17, 0), (17, 10), (0, 10)], closed=True)
    # Open bore & cross-hole Ø18 visible circle on back wall
    ctx.line((55, 54), (85, 54))
    ctx.line((55, 0), (85, 0))
    ctx.circle((70, 32), 9.0)
    ctx.center_cross((70, 32), 9.0, ext=2.5)
    ctx.line((70, -4), (70, 58), layer=L_CENTER)
    ctx.text("1-1", (48, 60), height=4.2)

    # Top view below
    ty = -44.0
    ctx.arc((70, ty), 28, -90, 90)
    ctx.line((0, ty + 15), (70, ty + 28))
    ctx.line((0, ty - 15), (70, ty - 28))
    ctx.line((0, ty - 15), (0, ty - 7))
    ctx.line((0, ty + 7), (0, ty + 15))
    ctx.line((0, ty + 7), (10, ty + 7))
    ctx.line((0, ty - 7), (10, ty - 7))
    ctx.arc((10, ty), 7, -90, 90)
    ctx.circle((70, ty), 23)
    ctx.circle((70, ty), 15)
    ctx.center_cross((70, ty), 28, ext=3.0)
    ctx.line((-6, ty), (104, ty), layer=L_CENTER)
    _cut_symbol(ctx, (-6, ty), (104, ty), "1", (0.0, 1.0))
    ctx.text("P45-3 (金属)", (48, ty - 36), height=3.8)


# ---------------------------------------------------------------------------
# P46: 5-3 第4题 (2-2半剖, 混凝土) & 第5题 (1-1半剖 + 2-2全剖, 混凝土)
# ---------------------------------------------------------------------------

def _draw_p46_q4(ctx: DrawCtx):
    """P46 第4题: 1-1半剖 + 补绘2-2半剖视图（混凝土）."""
    # Given 1-1 half-section (W64 x H34)
    # Left exterior
    ctx.poly([(0, 0), (-21, 0), (-21, 12), (-32, 18), (-18, 18), (-18, 34), (0, 34)], closed=False)
    # Right section
    r1 = [(14, 0), (21, 0), (21, 12), (32, 18), (18, 18), (18, 34), (10, 34), (7, 16), (14, 10)]
    ctx.poly(r1, closed=True)
    ctx.hatch_poly([r1], pattern="AR-CONC", scale=0.25)
    ctx.line((0, 34), (10, 34))
    ctx.line((0, 16), (7, 16))
    ctx.line((0, 10), (14, 10))
    ctx.line((0, -3), (0, 38), layer=L_CENTER)
    ctx.text("1-1", (0, 41), height=3.8)

    # Completed 2-2 half-section to the right (W46 x H34, centered at x=68)
    cx2 = 68.0
    # Left exterior
    ctx.poly([
        (cx2, 0), (cx2 - 15, 0), (cx2 - 15, 12), (cx2 - 23, 18),
        (cx2 - 14, 18), (cx2 - 14, 34), (cx2, 34),
    ], closed=False)
    # Right section
    r2 = [
        (cx2 + 10, 0), (cx2 + 15, 0), (cx2 + 15, 12), (cx2 + 23, 18),
        (cx2 + 14, 18), (cx2 + 14, 34), (cx2 + 8, 34), (cx2 + 5, 16), (cx2 + 10, 10),
    ]
    ctx.poly(r2, closed=True)
    ctx.hatch_poly([r2], pattern="AR-CONC", scale=0.25)
    ctx.line((cx2, 34), (cx2 + 8, 34))
    ctx.line((cx2, 16), (cx2 + 5, 16))
    ctx.line((cx2, 10), (cx2 + 10, 10))
    ctx.line((cx2, -3), (cx2, 38), layer=L_CENTER)
    ctx.text("2-2", (cx2, 41), height=3.8)

    # Top view below 1-1
    ty = -36.0
    ctx.rect(-32, ty - 23, 64, 46)
    ctx.rect(-18, ty - 14, 36, 28)
    ctx.rect(-10, ty - 8, 20, 16)
    ctx.center_cross((0, ty), 32, 23, ext=3.0)
    _cut_symbol(ctx, (-36, ty), (36, ty), "1", (0.0, 1.0))
    _cut_symbol(ctx, (0, ty - 27), (0, ty + 27), "2", (-1.0, 0.0))
    ctx.text("P46-4 (混凝土)", (30, ty - 33), height=3.8)


def _draw_p46_q5(ctx: DrawCtx):
    """P46 第5题: 1-1半剖视图 + 2-2全剖视图（混凝土）."""
    # Completed 1-1 half-section (W68 x H34)
    ctx.poly([(0, 0), (-34, 0), (-34, 10), (-17, 34), (0, 34)], closed=False)
    r1 = [(0, 0), (34, 0), (34, 10), (17, 34), (12, 34), (7, 14), (0, 14)]
    ctx.poly(r1, closed=True)
    ctx.hatch_poly([r1], pattern="AR-CONC", scale=0.25)
    ctx.line((0, 34), (12, 34))
    ctx.line((0, -3), (0, 38), layer=L_CENTER)
    ctx.text("1-1", (0, 41), height=3.8)

    # Completed 2-2 full-section (W46 x H34, centered at x=72)
    cx2 = 72.0
    sec2 = [
        (cx2 - 23, 0), (cx2 + 23, 0), (cx2 + 23, 10), (cx2 + 14, 34),
        (cx2 + 6, 34), (cx2 + 3, 14), (cx2 - 3, 14), (cx2 - 6, 34),
        (cx2 - 14, 34), (cx2 - 23, 10),
    ]
    ctx.poly(sec2, closed=True)
    ctx.hatch_poly([sec2], pattern="AR-CONC", scale=0.25)
    ctx.line((cx2 - 6, 34), (cx2 + 6, 34))
    ctx.line((cx2, -3), (cx2, 38), layer=L_CENTER)
    ctx.text("2-2", (cx2, 41), height=3.8)

    # Top view below 1-1
    ty = -36.0
    ctx.rect(-34, ty - 23, 68, 46)
    ctx.rect(-17, ty - 14, 34, 28)
    ctx.rect(-12, ty - 6, 24, 12)
    ctx.rect(-7, ty - 3, 14, 6)
    ctx.center_cross((0, ty), 34, 23, ext=3.0)
    _cut_symbol(ctx, (-38, ty), (38, ty), "1", (0.0, 1.0))
    _cut_symbol(ctx, (0, ty - 27), (0, ty + 27), "2", (-1.0, 0.0))
    ctx.text("P46-5 (混凝土)", (32, ty - 33), height=3.8)


def build_hw15(out_dir: Path) -> list[Path]:
    """Build 作业15 (3 A3 sheets for P44, P45, P46; show_lineweight=True)."""
    folder = out_dir / "作业15"
    outputs: list[Path] = []

    # Sheet 1: P44 (6 sub-problems in 3x2 grid)
    doc1 = new_cad_doc()
    msp1 = doc1.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp1)
    draw_title_block_2026(msp1, ix1, iy0, drawing_no="15-1")
    p44_fns = [
        (_draw_p44_1, (90.0, 222.0, 1.05)),
        (_draw_p44_2, (205.0, 222.0, 1.05)),
        (_draw_p44_3, (320.0, 218.0, 1.00)),
        (_draw_p44_4, (90.0, 118.0, 1.05)),
        (_draw_p44_5, (198.0, 114.0, 1.00)),
        (_draw_p44_6, (305.0, 125.0, 0.90)),
    ]
    for fn, (ox, oy, sc) in p44_fns:
        fn(DrawCtx(msp1, ox, oy, scale=sc))
    dxf1 = folder / f"作业15_P44_{STUDENT_FILE_TAG}.dxf"
    png1 = folder / f"作业15_P44_{STUDENT_FILE_TAG}.png"
    save_and_render(doc1, dxf1, png1, show_lineweight=True)
    outputs.extend([dxf1, png1])

    # Sheet 2: P45 (Q2 + Q3)
    doc2 = new_cad_doc()
    msp2 = doc2.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp2)
    draw_title_block_2026(msp2, ix1, iy0, drawing_no="15-2")
    _draw_p45_q2(DrawCtx(msp2, 65.0, 168.0, scale=1.35))
    _draw_p45_q3(DrawCtx(msp2, 220.0, 165.0, scale=1.25))
    dxf2 = folder / f"作业15_P45_{STUDENT_FILE_TAG}.dxf"
    png2 = folder / f"作业15_P45_{STUDENT_FILE_TAG}.png"
    save_and_render(doc2, dxf2, png2, show_lineweight=True)
    outputs.extend([dxf2, png2])

    # Sheet 3: P46 (Q4 + Q5)
    doc3 = new_cad_doc()
    msp3 = doc3.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp3)
    draw_title_block_2026(msp3, ix1, iy0, drawing_no="15-3")
    _draw_p46_q4(DrawCtx(msp3, 98.0, 178.0, scale=1.18))
    _draw_p46_q5(DrawCtx(msp3, 270.0, 178.0, scale=1.12))
    dxf3 = folder / f"作业15_P46_{STUDENT_FILE_TAG}.dxf"
    png3 = folder / f"作业15_P46_{STUDENT_FILE_TAG}.png"
    save_and_render(doc3, dxf3, png3, show_lineweight=True)
    outputs.extend([dxf3, png3])

    return outputs
