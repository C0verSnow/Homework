"""Generator for 作业16: 习题册 P47、P49-51、P52第6题 剖视图与断面图（CAD绘图）.

Covers:
- Sheet 1 (P47): 5-3 第6、7题 1-1阶梯剖视图（钢筋混凝土）
- Sheet 2 (P49): 5-3 第10题 1-1旋转剖视图 & 第11题 1-1复合剖视图（金属）
- Sheet 3 (P50): 5-4 第1题 柱1-1/2-2断面图 & 第2题 梁1-1/2-2断面图（钢筋混凝土）
- Sheet 4 (P51-P52): 5-4 第3题 台阶1-1断面图、第4题 坝1-1断面图、第6题 混凝土梁2-2/3-3断面图（混凝土）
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


# ---------------------------------------------------------------------------
# P47: 阶梯剖视图 (Q6, Q7, 钢筋混凝土)
# ---------------------------------------------------------------------------

def _draw_p47_q6(ctx: DrawCtx):
    """P47 第6题: 1-1 阶梯剖视图（钢筋混凝土，无转折处画线）."""
    # Base plate W76 x H12, left bolt hole Ø8 at x=12 (y=0..12), right boss center x=55 (Ø34, H44, bore Ø18/Ø12)
    s1 = [(0, 0), (8, 0), (8, 12), (0, 12)]
    s2 = [(16, 0), (49, 0), (49, 20), (46, 20), (46, 44), (38, 44), (38, 12), (16, 12)]
    s3 = [(61, 0), (76, 0), (76, 12), (72, 12), (72, 44), (64, 44), (64, 20), (61, 20)]
    for poly in (s1, s2, s3):
        ctx.poly(poly, closed=True)
    ctx.hatch_poly([s1, s2, s3], pattern="ANSI31", scale=1.15)
    ctx.line((8, 0), (16, 0))
    ctx.line((8, 12), (16, 12))
    ctx.line((46, 44), (64, 44))
    ctx.line((49, 20), (61, 20))
    ctx.line((49, 0), (61, 0))
    ctx.line((12, -3), (12, 16), layer=L_CENTER)
    ctx.line((55, -3), (55, 48), layer=L_CENTER)
    ctx.text("1-1 (阶梯剖)", (38, 51), height=4.0)

    # Top view with stepped cutting path
    ty = -42.0
    ctx.line((0, ty - 21), (55, ty - 21))
    ctx.line((0, ty + 21), (55, ty + 21))
    ctx.line((0, ty - 21), (0, ty + 21))
    ctx.arc((55, ty), 21, -90, 90)
    for bx in (12, 28):
        for by in (-11, 11):
            ctx.circle((bx, ty + by), 4)
    ctx.circle((55, ty), 17)
    ctx.circle((55, ty), 9)
    ctx.circle((55, ty), 6)
    ctx.center_cross((55, ty), 21, ext=3.0)
    # Stepped cut-plane trace (1-1)
    ctx.poly([(-5, ty - 11), (20, ty - 11), (20, ty), (81, ty)], closed=False, layer=L_CENTER)
    ctx.line((-5, ty - 11), (2, ty - 11), layer=L_THICK)
    ctx.line((74, ty), (81, ty), layer=L_THICK)
    ctx.text("P47-6 (钢筋混凝土)", (38, ty - 30), height=3.8)


def _draw_p47_q7(ctx: DrawCtx):
    """P47 第7题: 1-1 阶梯剖视图（钢筋混凝土，无转折线）."""
    # Stepped-bevel outer profile W64 x H44 with left pocket & right tapered hopper
    s1 = [(0, 0), (14, 0), (14, 22), (8, 22), (0, 14)]
    s2 = [(24, 0), (38, 0), (38, 12), (46, 44), (30, 44), (30, 32), (24, 32)]
    s3 = [(52, 12), (52, 0), (64, 0), (64, 44), (58, 44)]
    for poly in (s1, s2, s3):
        ctx.poly(poly, closed=True)
    ctx.hatch_poly([s1, s2, s3], pattern="ANSI31", scale=1.15)
    # Connecting floor & pocket outlines
    ctx.line((14, 22), (24, 22))
    ctx.line((14, 0), (24, 0))
    ctx.line((38, 12), (52, 12))
    ctx.line((38, 0), (52, 0))
    ctx.line((46, 44), (58, 44))
    ctx.text("1-1 (阶梯剖)", (32, 51), height=4.0)

    # Top view below
    ty = -42.0
    ctx.rect(0, ty - 28, 64, 56)
    ctx.rect(14, ty + 6, 10, 14)
    ctx.rect(42, ty - 20, 16, 18)
    ctx.rect(46, ty - 16, 8, 10)
    ctx.poly([(-5, ty + 13), (32, ty + 13), (32, ty - 11), (69, ty - 11)], closed=False, layer=L_CENTER)
    ctx.text("P47-7 (钢筋混凝土)", (32, ty - 36), height=3.8)


# ---------------------------------------------------------------------------
# P49: 旋转剖 & 复合剖 (Q10, Q11, 金属)
# ---------------------------------------------------------------------------

def _draw_p49_q10(ctx: DrawCtx):
    """P49 第10题: 1-1 旋转剖视图（金属）."""
    # Flange Ø70 x H10, hub Ø38 x H22 (total H32), bore Ø20 + keyway left to x=-13, bolt holes Ø8 at x=±26
    s1 = [(-35, 0), (-30, 0), (-30, 10), (-35, 10)]
    s2 = [(-22, 0), (-13, 0), (-13, 32), (-19, 32), (-19, 10), (-22, 10)]
    s3 = [(10, 0), (22, 0), (22, 10), (19, 10), (19, 32), (10, 32)]
    s4 = [(30, 0), (35, 0), (35, 10), (30, 10)]
    for poly in (s1, s2, s3, s4):
        ctx.poly(poly, closed=True)
    ctx.hatch_poly([s1, s2, s3, s4], pattern="ANSI31", scale=1.4)
    ctx.line((-30, 0), (-22, 0))
    ctx.line((-30, 10), (-22, 10))
    ctx.line((-13, 32), (10, 32))
    ctx.line((-13, 0), (10, 0))
    ctx.line((22, 0), (30, 0))
    ctx.line((22, 10), (30, 10))
    ctx.line((0, -4), (0, 36), layer=L_CENTER)
    ctx.line((-26, -3), (-26, 13), layer=L_CENTER)
    ctx.line((26, -3), (26, 13), layer=L_CENTER)
    ctx.text("1-1 (旋转剖)", (0, 40), height=4.0)

    # Top view below
    ty = -44.0
    ctx.circle((0, ty), 35)
    ctx.circle((0, ty), 26, layer=L_CENTER)
    ctx.circle((0, ty), 19)
    ctx.circle((0, ty), 10)
    # Keyway on left (x=-13..-10, y=ty±3)
    ctx.poly([(-9.5, ty + 3), (-13, ty + 3), (-13, ty - 3), (-9.5, ty - 3)], closed=False)
    for ang_deg in (180.0, 60.0, -60.0):
        ang = math.radians(ang_deg)
        ctx.circle((26 * math.cos(ang), ty + 26 * math.sin(ang)), 4)
    ctx.center_cross((0, ty), 35, ext=3.0)
    # Rotated cutting plane: 180 deg to center, then -60 deg
    ctx.line((-40, ty), (0, ty), layer=L_CENTER)
    ctx.line((0, ty), (40 * math.cos(math.radians(-60)), ty + 40 * math.sin(math.radians(-60))), layer=L_CENTER)
    ctx.text("P49-10 (金属)", (0, ty - 42), height=3.8)


def _draw_p49_q11(ctx: DrawCtx):
    """P49 第11题: 1-1 复合剖视图（金属）."""
    # Overall W106 (x in [-53, 53]), H30: wings y=15..26, center raised y=15..30, bottom boss Ø50 y=6..15
    # Cut holes: left wing Ø10 at x=-43, center Ø9 at x=0, right-of-center Ø9 at x=+14, right wing Ø7 at x=+43
    s1 = [(-53, 15), (-48, 15), (-48, 26), (-53, 26)]
    s2 = [(-38, 15), (-25, 15), (-25, 6), (-18, 6), (-18, 10), (-4.5, 10), (-4.5, 30), (-33, 30), (-33, 26), (-38, 26)]
    s3 = [(4.5, 10), (9.5, 10), (9.5, 30), (4.5, 30)]
    s4 = [(18.5, 6), (25, 6), (25, 15), (39.5, 15), (39.5, 26), (33, 26), (33, 30), (18.5, 30)]
    s5 = [(46.5, 15), (53, 15), (53, 26), (46.5, 26)]
    for poly in (s1, s2, s3, s4, s5):
        ctx.poly(poly, closed=True)
    ctx.hatch_poly([s1, s2, s3, s4, s5], pattern="ANSI31", scale=1.4)
    # Open hole boundaries
    ctx.line((-48, 15), (-38, 15))
    ctx.line((-48, 26), (-38, 26))
    ctx.line((-4.5, 30), (4.5, 30))
    ctx.line((-4.5, 10), (4.5, 10))
    ctx.line((9.5, 30), (18.5, 30))
    ctx.line((9.5, 10), (18.5, 10))
    ctx.line((39.5, 15), (46.5, 15))
    ctx.line((39.5, 26), (46.5, 26))
    ctx.line((-18, 6), (18.5, 6))
    for cx in (-43, 0, 14, 43):
        ctx.line((cx, 4), (cx, 33), layer=L_CENTER)
    ctx.text("1-1 (复合剖)", (0, 38), height=4.0)

    # Top view below
    ty = -44.0
    ctx.rect(-53, ty - 33, 106, 66)
    ctx.circle((0, ty), 25, layer=L_HIDDEN)
    ctx.circle((0, ty), 14, layer=L_CENTER)
    ctx.circle((0, ty), 4.5)
    for ang_deg in (45, 135, -135, -45):
        a = math.radians(ang_deg)
        ctx.circle((14 * math.cos(a), ty + 14 * math.sin(a)), 4.5)
    for sx in (-43, 43):
        ctx.circle((sx, ty + 20), 5)
        ctx.circle((sx, ty), 3.5)
        ctx.circle((sx, ty - 20), 5)
    ctx.center_cross((0, ty), 53, 33, ext=3.0)
    ctx.text("P49-11 (金属)", (0, ty - 41), height=3.8)


# ---------------------------------------------------------------------------
# P50: 柱与梁断面图 (Q1, Q2, 钢筋混凝土)
# ---------------------------------------------------------------------------

def _draw_p50_q1(ctx: DrawCtx):
    """P50 第1题: 柱的 1-1、2-2 断面图（钢筋混凝土）."""
    # Given front elevation of precast column (H92)
    ctx.poly([
        (-18, 0), (18, 0), (18, 54), (23, 58), (23, 62), (11, 62),
        (11, 92), (-11, 92), (-11, 62), (-23, 62), (-23, 58), (-18, 54),
    ], closed=True)
    ctx.rect(-7, 6, 14, 42)  # front/back central recess
    ctx.line((0, -4), (0, 96), layer=L_CENTER)
    # Cut lines 1-1 (y=76) and 2-2 (y=28)
    ctx.line((-18, 76), (18, 76), layer=L_CENTER)
    ctx.text("1", (-20, 74), height=3.5)
    ctx.text("1", (20, 74), height=3.5)
    ctx.line((-24, 28), (24, 28), layer=L_CENTER)
    ctx.text("2", (-26, 26), height=3.5)
    ctx.text("2", (26, 26), height=3.5)

    # Completed 1-1 cross-section (solid 22 x 20)
    s1 = [(48, 66), (70, 66), (70, 86), (48, 86)]
    ctx.poly(s1, closed=True)
    ctx.hatch_poly([s1], pattern="ANSI31", scale=1.1)
    ctx.text("1-1", (59, 60), height=4.0)

    # Completed 2-2 cross-section (I-shape 36 x 20, recesses 14 x 5 front/back)
    cx2, cy2 = 59.0, 28.0
    s2 = [
        (cx2 - 18, cy2 - 10), (cx2 - 7, cy2 - 10), (cx2 - 7, cy2 - 5),
        (cx2 + 7, cy2 - 5), (cx2 + 7, cy2 - 10), (cx2 + 18, cy2 - 10),
        (cx2 + 18, cy2 + 10), (cx2 + 7, cy2 + 10), (cx2 + 7, cy2 + 5),
        (cx2 - 7, cy2 + 5), (cx2 - 7, cy2 + 10), (cx2 - 18, cy2 + 10),
    ]
    ctx.poly(s2, closed=True)
    ctx.hatch_poly([s2], pattern="ANSI31", scale=1.1)
    ctx.text("2-2", (cx2, cy2 - 16), height=4.0)
    ctx.text("P50-1 (钢筋混凝土)", (30, -14), height=3.8)


def _draw_p50_q2(ctx: DrawCtx):
    """P50 第2题: 梁的 1-1、2-2 断面图（钢筋混凝土）."""
    # Given front elevation of variable-section T-beam (L72 x H26)
    ctx.rect(0, 0, 72, 26)
    ctx.line((0, 21), (72, 21))
    ctx.line((14, 0), (24, 15))
    ctx.line((24, 15), (72, 15))
    ctx.line((8, -4), (8, 30), layer=L_CENTER)
    ctx.text("1", (10, 30), height=3.5)
    ctx.line((46, -4), (46, 30), layer=L_CENTER)
    ctx.text("2", (48, 30), height=3.5)

    # Completed 1-1 cross-section (rectangular-web T: flange 18x5, web 12x21)
    cx1, cy = 22.0, -44.0
    s1 = [
        (cx1 - 9, cy + 26), (cx1 + 9, cy + 26), (cx1 + 9, cy + 21), (cx1 + 6, cy + 21),
        (cx1 + 6, cy), (cx1 - 6, cy), (cx1 - 6, cy + 21), (cx1 - 9, cy + 21),
    ]
    ctx.poly(s1, closed=True)
    ctx.hatch_poly([s1], pattern="ANSI31", scale=1.1)
    ctx.text("1-1", (cx1, cy - 8), height=4.0)

    # Completed 2-2 cross-section (haunched T: flange 18x5, haunch 12->6 over y=21..15, web 6x15)
    cx2 = 56.0
    s2 = [
        (cx2 - 9, cy + 26), (cx2 + 9, cy + 26), (cx2 + 9, cy + 21), (cx2 + 6, cy + 21),
        (cx2 + 3, cy + 15), (cx2 + 3, cy), (cx2 - 3, cy), (cx2 - 3, cy + 15),
        (cx2 - 6, cy + 21), (cx2 - 9, cy + 21),
    ]
    ctx.poly(s2, closed=True)
    ctx.hatch_poly([s2], pattern="ANSI31", scale=1.1)
    ctx.text("2-2", (cx2, cy - 8), height=4.0)
    ctx.text("P50-2 (钢筋混凝土)", (36, cy - 18), height=3.8)


# ---------------------------------------------------------------------------
# P51 (Q3 台阶, Q4 坝) & P52 Q6 (混凝土梁 2-2, 3-3)
# ---------------------------------------------------------------------------

def _draw_p51_q3(ctx: DrawCtx):
    """P51 第3题: 台阶的 1-1 断面图（混凝土，仅画剖切到的3级台阶）."""
    # Given front view (W78 x H20)
    ctx.rect(0, 0, 78, 20)
    ctx.line((6, 0), (6, 20))
    ctx.line((72, 0), (72, 20))
    ctx.line((10, 0), (10, 10))
    ctx.line((68, 0), (68, 10))
    for y_step in (3.33, 6.67, 10.0):
        ctx.line((10, y_step), (68, y_step))
    ctx.line((39, -4), (39, 24), layer=L_CENTER)
    ctx.text("1", (41, 24), height=3.5)

    # Completed 1-1 cross-section (3 steps descending from landing D9, H10 to D36, H0)
    ox, oy = 18.0, -34.0
    steps = [
        (ox, oy), (ox + 36, oy), (ox + 36, oy + 3.33), (ox + 27, oy + 3.33),
        (ox + 27, oy + 6.67), (ox + 18, oy + 6.67), (ox + 18, oy + 10.0), (ox, oy + 10.0),
    ]
    ctx.poly(steps, closed=True)
    ctx.hatch_poly([steps], pattern="AR-CONC", scale=0.22)
    ctx.text("1-1", (ox + 18, oy - 8), height=4.0)
    ctx.text("P51-3 (混凝土)", (39, oy - 18), height=3.8)


def _draw_p51_q4(ctx: DrawCtx):
    """P51 第4题: 坝的 1-1 断面图（混凝土，工字形断面）."""
    # Given front view of dam (base 56, crest 12x10, height 46)
    ctx.poly([(-28, 0), (28, 0), (6, 36), (6, 46), (-6, 46), (-6, 36)], closed=True)
    ctx.poly([(-16, 0), (-4, 22), (4, 22), (16, 0)], closed=False)
    ctx.line((-32, 14), (32, 14), layer=L_CENTER)
    ctx.text("1", (-34, 12), height=3.5)
    ctx.text("1", (34, 12), height=3.5)

    # Completed 1-1 cross-section at y=14 (I-section: W39 x D30, front/back notches W16.7 x D6)
    ox, oy = 68.0, 22.0
    hw, hd = 19.5, 15.0
    nw, nd = 8.35, 6.0
    dam_sec = [
        (ox - hw, oy - hd), (ox - nw, oy - hd), (ox - nw, oy - hd + nd),
        (ox + nw, oy - hd + nd), (ox + nw, oy - hd), (ox + hw, oy - hd),
        (ox + hw, oy + hd), (ox + nw, oy + hd), (ox + nw, oy + hd - nd),
        (ox - nw, oy + hd - nd), (ox - nw, oy + hd), (ox - hw, oy + hd),
    ]
    ctx.poly(dam_sec, closed=True)
    ctx.hatch_poly([dam_sec], pattern="AR-CONC", scale=0.25)
    ctx.text("1-1", (ox, oy - hd - 8), height=4.0)
    ctx.text("P51-4 (混凝土)", (34, -14), height=3.8)


def _draw_p52_q6(ctx: DrawCtx):
    """P52 第6题: 混凝土梁的 1-1（已知）、2-2、3-3 断面图（混凝土）."""
    # Given 1-1 (flange 22x6, web 15x22), completed 2-2 (web 10x22), completed 3-3 (web 5x22)
    configs = [("1-1 (已知)", 0.0, 15.0), ("2-2", 38.0, 10.0), ("3-3", 76.0, 5.0)]
    for label, cx, web_w in configs:
        hw = web_w / 2.0
        poly = [
            (cx - 11, 28), (cx + 11, 28), (cx + 11, 22), (cx + hw, 22),
            (cx + hw, 0), (cx - hw, 0), (cx - hw, 22), (cx - 11, 22),
        ]
        ctx.poly(poly, closed=True)
        ctx.hatch_poly([poly], pattern="AR-CONC", scale=0.22)
        ctx.text(label, (cx, -7), height=3.8)
    ctx.text("P52-6 (混凝土梁断面)", (38, -17), height=3.8)


def build_hw16(out_dir: Path) -> list[Path]:
    """Build 作业16 (4 A3 sheets covering P47, P49, P50, P51 & P52 Q6; show_lineweight=True)."""
    folder = out_dir / "作业16"
    outputs: list[Path] = []

    # Sheet 1: P47 (Q6 + Q7)
    doc1 = new_cad_doc()
    msp1 = doc1.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp1)
    draw_title_block_2026(msp1, ix1, iy0, drawing_no="16-1")
    _draw_p47_q6(DrawCtx(msp1, 62.0, 172.0, scale=1.3))
    _draw_p47_q7(DrawCtx(msp1, 232.0, 172.0, scale=1.3))
    dxf1 = folder / f"作业16_P47_{STUDENT_FILE_TAG}.dxf"
    png1 = folder / f"作业16_P47_{STUDENT_FILE_TAG}.png"
    save_and_render(doc1, dxf1, png1, show_lineweight=True)
    outputs.extend([dxf1, png1])

    # Sheet 2: P49 (Q10 + Q11)
    doc2 = new_cad_doc()
    msp2 = doc2.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp2)
    draw_title_block_2026(msp2, ix1, iy0, drawing_no="16-2")
    _draw_p49_q10(DrawCtx(msp2, 112.0, 185.0, scale=1.25))
    _draw_p49_q11(DrawCtx(msp2, 275.0, 185.0, scale=1.12))
    dxf2 = folder / f"作业16_P49_{STUDENT_FILE_TAG}.dxf"
    png2 = folder / f"作业16_P49_{STUDENT_FILE_TAG}.png"
    save_and_render(doc2, dxf2, png2, show_lineweight=True)
    outputs.extend([dxf2, png2])

    # Sheet 3: P50 (Q1 + Q2)
    doc3 = new_cad_doc()
    msp3 = doc3.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp3)
    draw_title_block_2026(msp3, ix1, iy0, drawing_no="16-3")
    _draw_p50_q1(DrawCtx(msp3, 86.0, 108.0, scale=1.45))
    _draw_p50_q2(DrawCtx(msp3, 240.0, 198.0, scale=1.45))
    dxf3 = folder / f"作业16_P50_{STUDENT_FILE_TAG}.dxf"
    png3 = folder / f"作业16_P50_{STUDENT_FILE_TAG}.png"
    save_and_render(doc3, dxf3, png3, show_lineweight=True)
    outputs.extend([dxf3, png3])

    # Sheet 4: P51 (Q3 + Q4) + P52 Q6
    doc4 = new_cad_doc()
    msp4 = doc4.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp4)
    draw_title_block_2026(msp4, ix1, iy0, drawing_no="16-4")
    _draw_p51_q3(DrawCtx(msp4, 58.0, 212.0, scale=1.35))
    _draw_p51_q4(DrawCtx(msp4, 240.0, 192.0, scale=1.35))
    _draw_p52_q6(DrawCtx(msp4, 92.0, 56.0, scale=1.55))
    dxf4 = folder / f"作业16_P51_52_{STUDENT_FILE_TAG}.dxf"
    png4 = folder / f"作业16_P51_52_{STUDENT_FILE_TAG}.png"
    save_and_render(doc4, dxf4, png4, show_lineweight=True)
    outputs.extend([dxf4, png4])

    return outputs
