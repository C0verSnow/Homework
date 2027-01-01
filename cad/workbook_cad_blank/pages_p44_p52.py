"""Pure CAD (ezdxf) blank workbook sheets: P44–P47, P49–P52 (8 pages).

Covers:
- P44: 5-3 绘制剖视图 (Q1 (1)–(6) missing-line sections — hatched per blank photo, answer lines stripped!)
- P45: 5-3 绘制剖视图 (Q2, Q3 — original front view + blank 1-1 silhouette + top view with cut symbol)
- P46: 5-3 绘制剖视图 (Q4: 1-1 given, 2-2 blank; Q5: original front + top + blank 1-1 & 2-2)
- P47: 5-3 绘制剖视图 (Q6, Q7 — original front + blank 1-1 silhouette + top view with stepped cut)
- P49: 5-3 绘制剖视图 (Q10, Q11 — original front + blank 1-1 space + top view with rotated/compound cut)
- P50: 5-4 绘制断面图 (Q1 column + top view + blank 1-1/2-2; Q2 beam + end view + blank 1-1/2-2)
- P51: 5-4 绘制断面图 (Q3 stairs + side view + blank 1-1; Q4 dam + side/top views + blank 1-1)
- P52: 5-4 绘制断面图 (Q5 waterstop timber + given 1-1 + blank 2-2; Q6 concrete beam + given 1-1 + blank 2-2/3-3)
"""

from __future__ import annotations

import math

from cad_wb_engine import (
    FRAME_X0,
    FRAME_X1,
    FRAME_Y0,
    FRAME_Y1,
    L_CENTER,
    L_CUT,
    L_HATCH,
    L_HIDDEN,
    L_THICK,
    L_THIN,
    BlankCtx,
    cell_prompt,
    new_blank_sheet,
)


def _break_zig(c: BlankCtx, x: float, y0: float, y1: float):
    """Draw a standard architectural/mechanical break line at right end of a beam."""
    ym = (y0 + y1) / 2.0
    c.poly([(x, y0 - 2.0), (x, ym - 2.0), (x - 1.8, ym - 0.8), (x + 1.8, ym + 0.8), (x, ym + 2.0), (x, y1 + 2.0)], closed=False, layer=L_THIN)


# ---------------------------------------------------------------------------
# P44: 5-3 第1题 (1)–(6) 补绘下面剖视图中所缺的图线 (2x3, single horizontal divider)
# ---------------------------------------------------------------------------

def build_blank_p44():
    doc, msp, cells = new_blank_sheet(44, "5-3  绘制剖视图", rows=2, cols=3, custom_dividers=True)
    c_all = BlankCtx(msp, 0, 0)
    c_all.line((FRAME_X0, (FRAME_Y0 + FRAME_Y1) / 2.0), (FRAME_X1, (FRAME_Y0 + FRAME_Y1) / 2.0), layer=L_THIN)
    cell_prompt(msp, cells[0][0], "1. 补绘下面剖视图中所缺的图线。", height=2.9)

    s = 0.62

    # (1): hatched walls + top view; ALL 3 horizontal bore lines stripped!
    cell_prompt(msp, cells[0][0], "(1)", dx=5.0, dy=-9.5, height=2.9)
    x0, y0, x1, _ = cells[0][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0, y0 + 36.0, scale=s)
    l1 = [(-18, 0), (0, 0), (0, 6.5), (-6, 10), (-6, 25), (-9, 28), (-18, 28)]
    r1 = [(18, 0), (0, 0), (0, 6.5), (6, 10), (6, 25), (9, 28), (18, 28)]
    c.poly(l1, closed=True); c.poly(r1, closed=True)
    c.hatch_poly([l1, r1], pattern="ANSI31", scale=1.5)
    c.line((0, -3), (0, 31), layer=L_CENTER)
    ty = -25.0
    c.circle((0, ty), 18); c.circle((0, ty), 9); c.circle((0, ty), 6); c.center_cross((0, ty), 18, ext=2.5)

    # (2): hatched walls + top view; ALL 5 interior/opening lines stripped!
    cell_prompt(msp, cells[0][1], "(2)", dx=5.0, dy=-9.5, height=2.9)
    x0, y0, x1, _ = cells[0][1]
    c = BlankCtx(msp, (x0 + x1) / 2.0, y0 + 36.0, scale=s)
    l2 = [(-18, 0), (-5.65, 0), (-5.65, 7), (-12, 7), (-12, 23), (-8, 23), (-8, 30), (-18, 30)]
    r2 = [(18, 0), (5.65, 0), (5.65, 7), (12, 7), (12, 23), (8, 23), (8, 30), (18, 30)]
    c.poly(l2, closed=True); c.poly(r2, closed=True)
    c.hatch_poly([l2, r2], pattern="ANSI31", scale=1.5)
    c.line((0, -3), (0, 33), layer=L_CENTER)
    c.circle((0, ty), 18); c.circle((0, ty), 12, layer=L_HIDDEN)
    c.poly([(0, ty + 8), (8, ty), (0, ty - 8), (-8, ty)], closed=True)
    c.circle((0, ty), 5.65); c.center_cross((0, ty), 18, ext=2.5)

    # (3): half-section; keep outer silhouette + right hatched wall + top (0,36)-(6,36) & bottom (0,0)-(7,0); strip 4 left + 2 right step lines!
    cell_prompt(msp, cells[0][2], "(3)", dx=5.0, dy=-9.5, height=2.9)
    x0, y0, x1, _ = cells[0][2]
    c = BlankCtx(msp, (x0 + x1) / 2.0, y0 + 35.0, scale=0.58)
    c.poly([(0, 0), (-12, 0), (-16, 4), (-16, 11), (-18, 11), (-18, 25), (-16, 25), (-16, 32), (-12, 36), (0, 36)], closed=False)
    r3 = [(7, 0), (12, 0), (16, 4), (16, 11), (18, 11), (18, 25), (16, 25), (16, 32), (12, 36), (6, 36), (11, 22), (11, 12), (7, 12)]
    c.poly(r3, closed=True); c.hatch_poly([r3], pattern="ANSI31", scale=1.5)
    c.line((0, 36), (6, 36)); c.line((0, 0), (7, 0))
    c.line((0, -3), (0, 39), layer=L_CENTER)
    c.circle((0, ty), 18); c.circle((0, ty), 16); c.circle((0, ty), 12); c.circle((0, ty), 6); c.center_cross((0, ty), 18, ext=2.5)

    # (4): hatched walls + keep bottom (-6,0)-(6,0); strip top & middle step!
    cell_prompt(msp, cells[1][0], "(4)", dx=5.0, dy=-4.0, height=2.9)
    x0, y0, x1, _ = cells[1][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0, y0 + 38.0, scale=s)
    l4 = [(-18, 0), (-6, 0), (-6, 8), (-11, 8), (-11, 28), (-18, 28)]
    r4 = [(18, 0), (6, 0), (6, 8), (11, 8), (11, 28), (18, 28)]
    c.poly(l4, closed=True); c.poly(r4, closed=True)
    c.hatch_poly([l4, r4], pattern="ANSI31", scale=1.5)
    c.line((-6, 0), (6, 0)); c.line((0, -3), (0, 31), layer=L_CENTER)
    c.circle((0, ty), 18); c.circle((0, ty), 11); c.circle((0, ty), 6); c.center_cross((0, ty), 18, ext=2.5)

    # (5): hatched walls + keep top & bottom; strip 2 vertical + 2 short horizontal bore-slot intersections!
    cell_prompt(msp, cells[1][1], "(5)", dx=5.0, dy=-4.0, height=2.9)
    x0, y0, x1, _ = cells[1][1]
    c = BlankCtx(msp, (x0 + x1) / 2.0, y0 + 36.0, scale=0.58)
    x_int = math.sqrt(7.0**2 - 5.0**2)
    l5 = [(-19, 0), (-7, 0), (-7, 27), (-13.5, 27), (-13.5, 34), (-19, 34)]
    r5 = [(19, 0), (7, 0), (7, 27), (13.5, 27), (13.5, 34), (19, 34)]
    c.poly(l5, closed=True); c.poly(r5, closed=True)
    c.hatch_poly([l5, r5], pattern="ANSI31", scale=1.5)
    c.line((-13.5, 34), (13.5, 34)); c.line((-7, 0), (7, 0)); c.line((0, -3), (0, 37), layer=L_CENTER)
    c.circle((0, ty), 19); c.circle((0, ty), 7)
    c.arc((-8.5, ty), 5, 90, 270); c.arc((8.5, ty), 5, -90, 90)
    c.line((-8.5, ty + 5), (-x_int, ty + 5)); c.line((x_int, ty + 5), (8.5, ty + 5))
    c.line((-8.5, ty - 5), (-x_int, ty - 5)); c.line((x_int, ty - 5), (8.5, ty - 5))
    c.center_cross((0, ty), 19, ext=2.5)

    # (6): half-section; left exterior NO hidden lines; right ONLY base hatched (boss wall UNHATCHED w/ y=10 divider); bore step stripped!
    cell_prompt(msp, cells[1][2], "(6)", dx=5.0, dy=-4.0, height=2.9)
    x0, y0, x1, _ = cells[1][2]
    c = BlankCtx(msp, (x0 + x1) / 2.0, y0 + 38.0, scale=0.58)
    c.poly([(0, 0), (-27, 0), (-27, 10), (-14, 10), (-14, 24), (0, 24)], closed=False)
    # Right base hatched ONLY
    r_base = [(6, 0), (21, 0), (21, 4), (24, 4), (24, 10), (6, 10)]
    c.poly(r_base, closed=True); c.hatch_poly([r_base], pattern="ANSI31", scale=1.5)
    # Right upper boss outline UNHATCHED
    c.rect(10, 10, 4, 14)
    c.line((0, 24), (10, 24)); c.line((0, 0), (6, 0))
    c.line((24, 10), (27, 10)); c.line((27, 0), (27, 10)); c.line((21, 0), (27, 0))
    c.line((0, -3), (0, 27), layer=L_CENTER)
    ty6 = -22.0
    c.rect(-27, ty6 - 14, 54, 28); c.circle((0, ty6), 14); c.circle((0, ty6), 10); c.circle((0, ty6), 6)
    c.center_cross((0, ty6), 27, 14, ext=2.5)

    return doc


# ---------------------------------------------------------------------------
# P45: 5-3 Q2 & Q3 (1x2 — Top: original front; Mid: blank 1-1 silhouette; Bot: top view + cut 1-1)
# ---------------------------------------------------------------------------

def build_blank_p45():
    doc, msp, cells = new_blank_sheet(45, "5-3  绘制剖视图", rows=1, cols=2)

    # Q2 (Left)
    cell_prompt(msp, cells[0][0], "2. 在指定位置将主视图绘制成1-1全剖视图（材料为钢筋混凝土）。", height=2.7)
    x0, y0, x1, _ = cells[0][0]
    cx = (x0 + x1) / 2.0
    s = 0.65
    # Top: original Front view (with hidden lines)
    c_top = BlankCtx(msp, cx - 33 * s, y0 + 124.0, scale=s)
    c_top.poly([(0, 0), (10, 0), (10, 8), (56, 8), (56, 0), (66, 0), (66, 38), (0, 38)], closed=True)
    c_top.line((0, 34), (20, 34), layer=L_HIDDEN)
    c_top.line((20, 8), (20, 38), layer=L_HIDDEN); c_top.line((38, 8), (38, 38), layer=L_HIDDEN); c_top.line((46, 8), (46, 38), layer=L_HIDDEN)
    # Middle: blank 1-1 outer silhouette ONLY + underlined 1-1
    c_mid = BlankCtx(msp, cx - 33 * s, y0 + 82.0, scale=s)
    c_mid.poly([(0, 0), (10, 0), (10, 8), (56, 8), (56, 0), (66, 0), (66, 38), (0, 38)], closed=True)
    c_mid.underlined_label("1-1", (33, 44), height=4.5, line_w=12.0)
    # Bottom: Top view + cut symbol 1-1 looking UP
    c_bot = BlankCtx(msp, cx - 33 * s, y0 + 36.0, scale=s)
    c_bot.rect(0, -28, 66, 56)
    c_bot.line((10, -28), (10, 28), layer=L_HIDDEN); c_bot.line((56, -28), (56, 28), layer=L_HIDDEN)
    c_bot.poly([(20, -8), (38, -8), (38, -14), (46, -14), (46, 14), (38, 14), (38, 8), (20, 8)], closed=True)
    c_bot.line((-4, 0), (70, 0), layer=L_CENTER)
    c_bot.cut_symbol((-5, 0), (71, 0), (0, 1), label="1", bar_len=7.0, arm_len=5.5)

    # Q3 (Right)
    cell_prompt(msp, cells[0][1], "3. 在指定位置将主视图绘制成1-1全剖视图（材料为金属）。", height=2.7)
    x0, y0, x1, _ = cells[0][1]
    cx = (x0 + x1) / 2.0
    s3 = 0.56
    # Top: original Front view
    c_top = BlankCtx(msp, cx - 48 * s3, y0 + 118.0, scale=s3)
    c_top.poly([(0, 0), (96, 0), (96, 10), (93, 10), (93, 54), (47, 54), (47, 10), (0, 10)], closed=True)
    c_top.line((17, 0), (17, 10), layer=L_HIDDEN)
    c_top.line((55, 0), (55, 54), layer=L_HIDDEN); c_top.line((85, 0), (85, 54), layer=L_HIDDEN)
    c_top.circle((70, 32), 9.0); c_top.center_cross((70, 32), 9.0, ext=2.5)
    c_top.line((70, -4), (70, 58), layer=L_CENTER)
    # Middle: blank 1-1 outer silhouette ONLY + vertical centerline + underlined 1-1
    c_mid = BlankCtx(msp, cx - 48 * s3, y0 + 73.0, scale=s3)
    c_mid.poly([(0, 0), (96, 0), (96, 10), (93, 10), (93, 54), (47, 54), (47, 10), (0, 10)], closed=True)
    c_mid.line((70, -4), (70, 58), layer=L_CENTER)
    c_mid.underlined_label("1-1", (48, 61), height=5.0, line_w=13.0)
    # Bottom: Top view + cut 1-1
    c_bot = BlankCtx(msp, cx - 48 * s3, y0 + 34.0, scale=s3)
    c_bot.arc((70, 0), 28, -90, 90)
    c_bot.line((0, 15), (70, 28)); c_bot.line((0, -15), (70, -28))
    c_bot.line((0, -15), (0, -7)); c_bot.line((0, 7), (0, 15))
    c_bot.line((0, 7), (10, 7)); c_bot.line((0, -7), (10, -7)); c_bot.arc((10, 0), 7, -90, 90)
    c_bot.circle((70, 0), 23); c_bot.circle((70, 0), 15); c_bot.center_cross((70, 0), 28, ext=3.0)
    c_bot.line((-6, 0), (104, 0), layer=L_CENTER)
    c_bot.cut_symbol((-5, 0), (103, 0), (0, 1), label="1", bar_len=7.0, arm_len=5.5)

    return doc


# ---------------------------------------------------------------------------
# P46: 5-3 Q4 (1-1 given, 2-2 BLANK) & Q5 (original front + top + 1-1 & 2-2 BLANK)
# ---------------------------------------------------------------------------

def build_blank_p46():
    doc, msp, cells = new_blank_sheet(46, "5-3  绘制剖视图", rows=1, cols=2)

    # Q4 (Left): 1-1 half-section GIVEN + 2-2 BLANK SPACE + Top view with cuts 1-1 & 2-2
    cell_prompt(msp, cells[0][0], "4. 在指定位置绘制2-2半剖视图。", height=2.8)
    x0, y0, _, _ = cells[0][0]
    s = 0.65
    c = BlankCtx(msp, x0 + 38.0, y0 + 96.0, scale=s)
    # Given 1-1 half-section
    c.poly([(0, 0), (-21, 0), (-21, 12), (-32, 18), (-18, 18), (-18, 34), (0, 34)], closed=False)
    r1 = [(14, 0), (21, 0), (21, 12), (32, 18), (18, 18), (18, 34), (10, 34), (7, 16), (14, 10)]
    c.poly(r1, closed=True); c.hatch_poly([r1], pattern="AR-CONC", scale=0.06)
    c.line((0, 34), (10, 34)); c.line((0, 16), (7, 16)); c.line((0, 10), (14, 10))
    c.line((0, -3), (0, 38), layer=L_CENTER)
    c.underlined_label("1-1", (0, 44), height=4.6, line_w=12.0)
    # 2-2 BLANK SPACE on right
    c.underlined_label("2-2", (76, 44), height=4.6, line_w=12.0)
    # Top view below 1-1
    ty = -48.0
    c.rect(-32, ty - 23, 64, 46); c.rect(-18, ty - 14, 36, 28); c.rect(-10, ty - 8, 20, 16)
    c.rect(-21, ty - 15, 42, 30, layer=L_HIDDEN)
    c.center_cross((0, ty), 32, 23, ext=3.0)
    c.cut_symbol((-34, ty), (34, ty), (0, 1), label="1", bar_len=7.0, arm_len=5.5)
    c.cut_symbol((0, ty - 25), (0, ty + 25), (1, 0), label="2", bar_len=7.0, arm_len=5.5)

    # Q5 (Right): Original Front view + Top view + BOTH 1-1 and 2-2 BLANK!
    cell_prompt(msp, cells[0][1], "5. 在指定位置绘制1-1半剖视图、2-2全剖视图（材料为混凝土）。", height=2.65)
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 38.0, y0 + 122.0, scale=0.62)
    # Given original Front view
    c.poly([(-34, 0), (34, 0), (34, 10), (17, 34), (-17, 34), (-34, 10)], closed=True)
    c.poly([(-12, 34), (-7, 14), (7, 14), (12, 34)], closed=False, layer=L_HIDDEN)
    c.line((0, -3), (0, 38), layer=L_CENTER)
    # 1-1 and 2-2 BLANK labels
    c.underlined_label("1-1", (0, -14), height=4.6, line_w=12.0)
    c.underlined_label("2-2", (76, -14), height=4.6, line_w=12.0)
    # Top view at bottom
    ty5 = -108.0
    c.rect(-34, ty5 - 23, 68, 46); c.rect(-17, ty5 - 14, 34, 28)
    c.rect(-12, ty5 - 6, 24, 12); c.rect(-7, ty5 - 3, 14, 6)
    c.center_cross((0, ty5), 34, 23, ext=3.0)
    c.cut_symbol((-36, ty5), (36, ty5), (0, 1), label="1", bar_len=7.0, arm_len=5.5)
    c.cut_symbol((0, ty5 - 25), (0, ty5 + 25), (1, 0), label="2", bar_len=7.0, arm_len=5.5)

    return doc


# ---------------------------------------------------------------------------
# P47: 5-3 Q6 & Q7 (1x2 — stepped section: original front + blank 1-1 silhouette + top view)
# ---------------------------------------------------------------------------

def build_blank_p47():
    doc, msp, cells = new_blank_sheet(47, "5-3  绘制剖视图", rows=1, cols=2)

    # Q6 (Left)
    cell_prompt(msp, cells[0][0], "6. 在指定位置绘制1-1阶梯剖视图（材料为钢筋混凝土）。", height=2.7)
    x0, y0, x1, _ = cells[0][0]
    cx = (x0 + x1) / 2.0
    s = 0.62
    # Top: original Front view
    ct = BlankCtx(msp, cx - 38 * s, y0 + 120.0, scale=s)
    ct.poly([(0, 0), (76, 0), (76, 12), (72, 12), (72, 44), (38, 44), (38, 12), (0, 12)], closed=True)
    for xv in (8, 16, 24, 32):
        ct.line((xv, 0), (xv, 12), layer=L_HIDDEN)
    ct.line((46, 20), (46, 44), layer=L_HIDDEN); ct.line((64, 20), (64, 44), layer=L_HIDDEN)
    ct.line((49, 0), (49, 20), layer=L_HIDDEN); ct.line((61, 0), (61, 20), layer=L_HIDDEN)
    ct.line((46, 20), (64, 20), layer=L_HIDDEN)
    ct.line((55, -3), (55, 48), layer=L_CENTER)
    # Mid: blank 1-1 outer silhouette ONLY + boss centerline
    cm = BlankCtx(msp, cx - 38 * s, y0 + 75.0, scale=s)
    cm.poly([(0, 0), (76, 0), (76, 12), (72, 12), (72, 44), (38, 44), (38, 12), (0, 12)], closed=True)
    cm.line((55, -3), (55, 48), layer=L_CENTER)
    cm.underlined_label("1-1", (38, 52), height=4.8, line_w=12.0)
    # Bot: Top view + stepped cut symbols 1-1-1-1
    cb = BlankCtx(msp, cx - 38 * s, y0 + 36.0, scale=s)
    cb.line((0, -21), (55, -21)); cb.line((0, 21), (55, 21)); cb.line((0, -21), (0, 21))
    cb.arc((55, 0), 21, -90, 90)
    for bx in (12, 28):
        for by in (-11, 11):
            cb.circle((bx, by), 4); cb.center_cross((bx, by), 4, ext=1.5)
    cb.circle((55, 0), 17); cb.circle((55, 0), 9); cb.circle((55, 0), 6); cb.center_cross((55, 0), 21, ext=3.0)
    # Stepped cut marks
    cb.line((-6, -11), (0, -11), layer=L_CUT); cb.line((-3, -11), (-3, -5), layer=L_THICK); cb.text("1", (-3, -1.5), height=3.8)
    cb.poly([(17, -11), (21, -11), (21, -7)], closed=False, layer=L_CUT); cb.text("1", (24, -13), height=3.5)
    cb.poly([(21, -3), (21, 0), (25, 0)], closed=False, layer=L_CUT); cb.text("1", (17, 3), height=3.5)
    cb.line((76, 0), (82, 0), layer=L_CUT); cb.line((79, 0), (79, 6), layer=L_THICK); cb.text("1", (79, 9.5), height=3.8)

    # Q7 (Right)
    cell_prompt(msp, cells[0][1], "7. 在指定位置绘制1-1阶梯剖视图（材料为钢筋混凝土）。", height=2.7)
    x0, y0, x1, _ = cells[0][1]
    cx = (x0 + x1) / 2.0
    # Top: original Front view
    ct = BlankCtx(msp, cx - 32 * s, y0 + 120.0, scale=s)
    ct.poly([(0, 0), (64, 0), (64, 44), (30, 44), (30, 32), (24, 32), (24, 22), (8, 22), (0, 14)], closed=True)
    ct.line((14, 0), (14, 22), layer=L_HIDDEN); ct.line((24, 0), (24, 22), layer=L_HIDDEN)
    ct.line((38, 0), (38, 12), layer=L_HIDDEN); ct.line((52, 0), (52, 12), layer=L_HIDDEN)
    ct.line((38, 12), (52, 12), layer=L_HIDDEN); ct.line((38, 12), (46, 44), layer=L_HIDDEN); ct.line((52, 12), (58, 44), layer=L_HIDDEN)
    # Mid: blank 1-1 silhouette ONLY
    cm = BlankCtx(msp, cx - 32 * s, y0 + 75.0, scale=s)
    cm.poly([(0, 0), (64, 0), (64, 44), (30, 44), (30, 32), (24, 32), (24, 22), (8, 22), (0, 14)], closed=True)
    cm.underlined_label("1-1", (32, 52), height=4.8, line_w=12.0)
    # Bot: Top view + stepped cut symbols
    cb = BlankCtx(msp, cx - 32 * s, y0 + 36.0, scale=s)
    cb.rect(0, -26, 64, 52); cb.rect(14, 6, 10, 14); cb.rect(42, -20, 16, 18); cb.rect(46, -16, 8, 10)
    cb.line((42, -20), (46, -16)); cb.line((58, -20), (54, -16)); cb.line((58, -2), (54, -6)); cb.line((42, -2), (46, -6))
    cb.line((-6, 13), (0, 13), layer=L_CUT); cb.line((-3, 13), (-3, 19), layer=L_THICK); cb.text("1", (-3, 22.5), height=3.8)
    cb.poly([(28, 13), (32, 13), (32, 9)], closed=False, layer=L_CUT); cb.text("1", (35, 13), height=3.5)
    cb.poly([(32, -7), (32, -11), (36, -11)], closed=False, layer=L_CUT); cb.text("1", (28, -11), height=3.5)
    cb.line((64, -11), (70, -11), layer=L_CUT); cb.line((67, -11), (67, -5), layer=L_THICK); cb.text("1", (67, -1.5), height=3.8)

    return doc


# ---------------------------------------------------------------------------
# P49: 5-3 Q10 (旋转剖) & Q11 (复合剖) (1x2 — original front + BLANK 1-1 + top view)
# ---------------------------------------------------------------------------

def build_blank_p49():
    doc, msp, cells = new_blank_sheet(49, "5-3  绘制剖视图", rows=1, cols=2)

    # Q10 (Left)
    cell_prompt(msp, cells[0][0], "10. 在指定位置处绘制1-1旋转剖视图（材料为金属）。", height=2.7)
    x0, y0, x1, _ = cells[0][0]
    cx = (x0 + x1) / 2.0
    s = 0.62
    # Top: original Front view
    ct = BlankCtx(msp, cx, y0 + 124.0, scale=s)
    ct.poly([(-35, 0), (35, 0), (35, 10), (19, 10), (19, 32), (-19, 32), (-19, 10), (-35, 10)], closed=True)
    for xv in (-30, -22, -13, -10, 10, 22, 30):
        ct.line((xv, 0), (xv, 10 if abs(xv) > 15 else 32), layer=L_HIDDEN)
    ct.line((0, -3), (0, 36), layer=L_CENTER)
    # Mid: BLANK 1-1 space
    BlankCtx(msp, cx, y0 + 105.0, scale=s).underlined_label("1-1", (0, 0), height=4.8, line_w=12.0)
    # Bot: Top view + rotated cut marks 1-1-1
    cb = BlankCtx(msp, cx, y0 + 38.0, scale=s)
    cb.circle((0, 0), 35); cb.circle((0, 0), 26, layer=L_CENTER); cb.circle((0, 0), 19); cb.circle((0, 0), 10)
    cb.poly([(-9.5, 3), (-13, 3), (-13, -3), (-9.5, -3)], closed=False)
    for ad in (180.0, 60.0, -60.0):
        a = math.radians(ad)
        cb.circle((26 * math.cos(a), 26 * math.sin(a)), 4)
    cb.center_cross((0, 0), 35, ext=3.0)
    # Cut marks: 180 deg left, center bend, -60 deg bottom-right
    cb.line((-42, 0), (-35, 0), layer=L_CUT); cb.line((-39, 0), (-39, 6), layer=L_THICK); cb.text("1", (-39, 9.5), height=3.8)
    cb.line((0, 0), (42 * math.cos(math.radians(-60)), 42 * math.sin(math.radians(-60))), layer=L_CENTER)
    p_end = (35 * math.cos(math.radians(-60)), 35 * math.sin(math.radians(-60)))
    p_out = (42 * math.cos(math.radians(-60)), 42 * math.sin(math.radians(-60)))
    cb.line(p_end, p_out, layer=L_CUT)
    cb.text("1", (p_out[0] + 4, p_out[1] + 4), height=3.8)

    # Q11 (Right)
    cell_prompt(msp, cells[0][1], "11. 在指定位置处绘制1-1复合剖视图（材料为金属）。", height=2.7)
    x0, y0, x1, _ = cells[0][1]
    cx = (x0 + x1) / 2.0
    s11 = 0.56
    # Top: original Front view
    ct = BlankCtx(msp, cx, y0 + 124.0, scale=s11)
    ct.poly([(-53, 15), (-25, 15), (-25, 6), (25, 6), (25, 15), (53, 15), (53, 26), (33, 26), (33, 30), (-33, 30), (-33, 26), (-53, 26)], closed=True)
    for xv, y_lo, y_hi in [(-48, 15, 26), (-38, 15, 26), (-18, 6, 30), (-4.5, 10, 30), (4.5, 10, 30), (18, 6, 30), (38, 15, 26), (48, 15, 26)]:
        ct.line((xv, y_lo), (xv, y_hi), layer=L_HIDDEN)
    ct.line((0, 3), (0, 34), layer=L_CENTER)
    # Mid: BLANK 1-1 space
    BlankCtx(msp, cx, y0 + 105.0, scale=s11).underlined_label("1-1", (0, 0), height=5.0, line_w=13.0)
    # Bot: Top view (rounded corners + holes + compound cut symbols)
    cb = BlankCtx(msp, cx, y0 + 38.0, scale=s11)
    cb.rect(-53, -33, 106, 66)
    cb.circle((0, 0), 25, layer=L_HIDDEN); cb.circle((0, 0), 14, layer=L_CENTER); cb.circle((0, 0), 4.5)
    for ad in (45, 135, -135, -45):
        a = math.radians(ad)
        cb.circle((14 * math.cos(a), 14 * math.sin(a)), 4.5)
    for sx in (-43, 43):
        cb.circle((sx, 20), 5); cb.circle((sx, 0), 3.5); cb.circle((sx, -20), 5)
    cb.center_cross((0, 0), 53, 33, ext=3.0)
    # Compound cut marks
    cb.line((-60, -20), (-53, -20), layer=L_CUT); cb.line((-57, -20), (-57, -14), layer=L_THICK); cb.text("1", (-57, -10), height=3.8)
    cb.line((53, 0), (60, 0), layer=L_CUT); cb.line((57, 0), (57, 6), layer=L_THICK); cb.text("1", (57, 10), height=3.8)

    return doc


# ---------------------------------------------------------------------------
# P50: 5-4 绘制断面图 (Q1 column + Q2 beam, 1x2)
# ---------------------------------------------------------------------------

def build_blank_p50():
    doc, msp, cells = new_blank_sheet(50, "5-4  绘制断面图", rows=1, cols=2)

    # Q1 (Left): Column front elevation + top view + BLANK 1-1 & 2-2
    cell_prompt(msp, cells[0][0], "1. 在指定位置绘制柱的1-1、2-2断面图（材料为钢筋混凝土）。", height=2.65)
    x0, y0, _, _ = cells[0][0]
    s = 0.78
    c = BlankCtx(msp, x0 + 36.0, y0 + 52.0, scale=s)
    c.poly([(-18, 0), (18, 0), (18, 54), (23, 58), (23, 62), (11, 62), (11, 92), (-11, 92), (-11, 62), (-23, 62), (-23, 58), (-18, 54)], closed=True)
    c.rect(-7, 6, 14, 42)
    c.line((0, -4), (0, 96), layer=L_CENTER)
    # Cut position bars 1-1 & 2-2 (numbers below -> looking DOWN)
    c.line((-19, 76), (-12, 76), layer=L_CUT); c.line((12, 76), (19, 76), layer=L_CUT)
    c.text("1", (-17, 72), height=3.5); c.text("1", (17, 72), height=3.5)
    c.line((-25, 28), (-19, 28), layer=L_CUT); c.line((19, 28), (25, 28), layer=L_CUT)
    c.text("2", (-23, 24), height=3.5); c.text("2", (23, 24), height=3.5)
    # Top view below column
    ty = -26.0
    c.rect(-23, ty - 10, 46, 20)
    c.line((-18, ty - 10), (-18, ty + 10), layer=L_HIDDEN); c.line((18, ty - 10), (18, ty + 10), layer=L_HIDDEN)
    c.line((-11, ty - 10), (-11, ty + 10)); c.line((11, ty - 10), (11, ty + 10))
    c.rect(-7, ty - 10, 14, 5, layer=L_HIDDEN); c.rect(-7, ty + 5, 14, 5, layer=L_HIDDEN)
    # BLANK 1-1 and 2-2 labels on right
    c.underlined_label("1-1", (64, 84), height=4.2, line_w=11.0)
    c.underlined_label("2-2", (64, 34), height=4.2, line_w=11.0)

    # Q2 (Right): T-beam front elevation + end view + BLANK 1-1 & 2-2
    cell_prompt(msp, cells[0][1], "2. 在指定位置绘制梁的1-1、2-2断面图（材料为钢筋混凝土）。", height=2.65)
    x0, y0, _, _ = cells[0][1]
    s2 = 0.85
    c = BlankCtx(msp, x0 + 16.0, y0 + 114.0, scale=s2)
    c.line((0, 0), (14, 0)); c.line((0, 0), (0, 26)); c.line((0, 26), (72, 26)); c.line((0, 21), (72, 21))
    c.line((14, 0), (24, 15)); c.line((24, 15), (72, 15)); c.line((0, 0), (72, 0))
    _break_zig(c, 72.0, 0.0, 26.0)
    # Cut bars 1-1 & 2-2 (numbers on right)
    c.line((9, 27), (9, 32), layer=L_CUT); c.line((9, -5), (9, -1), layer=L_CUT)
    c.text("1", (12.5, 30), height=3.5); c.text("1", (12.5, -3.5), height=3.5)
    c.line((46, 27), (46, 32), layer=L_CUT); c.line((46, -5), (46, -1), layer=L_CUT)
    c.text("2", (49.5, 30), height=3.5); c.text("2", (49.5, -3.5), height=3.5)
    # End/Side view to the right
    ex = 94.0
    c.poly([(ex - 9, 26), (ex + 9, 26), (ex + 9, 21), (ex + 6, 21), (ex + 6, 0), (ex - 6, 0), (ex - 6, 21), (ex - 9, 21)], closed=True)
    c.line((ex - 3, 0), (ex - 3, 15), layer=L_HIDDEN); c.line((ex + 3, 0), (ex + 3, 15), layer=L_HIDDEN)
    c.line((ex - 6, 21), (ex - 3, 15), layer=L_HIDDEN); c.line((ex + 6, 21), (ex + 3, 15), layer=L_HIDDEN)
    # BLANK 1-1 and 2-2 below
    c.underlined_label("1-1", (26, -34), height=4.0, line_w=10.5)
    c.underlined_label("2-2", (74, -34), height=4.0, line_w=10.5)

    return doc


# ---------------------------------------------------------------------------
# P51: 5-4 Q3 (台阶) & Q4 (坝) (1x2)
# ---------------------------------------------------------------------------

def build_blank_p51():
    doc, msp, cells = new_blank_sheet(51, "5-4  绘制断面图", rows=1, cols=2)

    # Q3 (Left): Stairs front + side view + BLANK 1-1
    cell_prompt(msp, cells[0][0], "3. 绘制台阶的1-1断面图（材料为混凝土）。", height=2.8)
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 10.0, y0 + 114.0, scale=0.80)
    c.rect(0, 0, 74, 20); c.line((6, 0), (6, 20)); c.line((68, 0), (68, 20))
    c.line((10, 0), (10, 10)); c.line((64, 0), (64, 10))
    for ys in (3.33, 6.67, 10.0):
        c.line((10, ys), (64, ys))
    c.line((37, 21), (37, 26), layer=L_CUT); c.line((37, -6), (37, -1), layer=L_CUT)
    c.text("1", (40.5, 24), height=3.6); c.text("1", (40.5, -4), height=3.6)
    # Given Side view on right
    sx = 84.0
    c.rect(sx, 0, 36, 20)
    c.poly([(sx, 10), (sx + 18, 10), (sx + 18, 6.67), (sx + 27, 6.67), (sx + 27, 3.33), (sx + 36, 3.33)], closed=False, layer=L_HIDDEN)
    # BLANK 1-1 below
    c.underlined_label("1-1", (48, -32), height=4.2, line_w=11.0)

    # Q4 (Right): Dam front + side + top views + BLANK 1-1
    cell_prompt(msp, cells[0][1], "4. 在指定位置绘制坝的1-1断面图（材料为混凝土）。", height=2.8)
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 36.0, y0 + 100.0, scale=0.72)
    # Front view
    c.poly([(-28, 0), (28, 0), (6, 36), (6, 46), (-6, 46), (-6, 36)], closed=True)
    c.poly([(-16, 0), (-4, 22), (4, 22), (16, 0)], closed=False)
    c.line((-35, 14), (-29, 14), layer=L_CUT); c.line((29, 14), (35, 14), layer=L_CUT)
    c.text("1", (-33, 10), height=3.8); c.text("1", (33, 10), height=3.8)
    # Side view on right
    sx = 56.0
    c.rect(sx, 0, 30, 46); c.line((sx, 36), (sx + 30, 36))
    c.line((sx + 6, 0), (sx + 6, 22), layer=L_HIDDEN); c.line((sx + 24, 0), (sx + 24, 22), layer=L_HIDDEN)
    c.line((sx + 6, 22), (sx + 24, 22), layer=L_HIDDEN)
    # Top view below front
    ty = -44.0
    c.rect(-28, ty - 15, 56, 30); c.line((-6, ty - 15), (-6, ty + 15)); c.line((6, ty - 15), (6, ty + 15))
    c.rect(-16, ty - 15, 32, 6, layer=L_HIDDEN); c.rect(-16, ty + 9, 32, 6, layer=L_HIDDEN)
    # BLANK 1-1 bottom-right
    c.underlined_label("1-1", (71, ty + 20), height=4.4, line_w=12.0)

    return doc


# ---------------------------------------------------------------------------
# P52: 5-4 Q5 (止水木 2-2) & Q6 (混凝土梁 2-2, 3-3) (2x1 horizontal split!)
# ---------------------------------------------------------------------------

def build_blank_p52():
    doc, msp, cells = new_blank_sheet(52, "5-4  绘制断面图", rows=2, cols=1)

    # Q5 (Top row): Waterstop timber — Front + Top + GIVEN 1-1 (wood hatched) + BLANK 2-2
    cell_prompt(msp, cells[0][0], "5. 绘制止水木的2-2断面图。", height=2.9)
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 3.0)
    # Front view (top-left, clear below prompt!)
    c.poly([(0, 40), (82, 40), (82, 60), (48, 60), (48, 54), (22, 54), (22, 60), (0, 60)], closed=True)
    c.line((0, 50), (82, 50))
    c.cut_symbol((18, 38), (18, 62), (1, 0), label="1", bar_len=3.5, arm_len=3.2)
    c.cut_symbol((54, 38), (54, 62), (1, 0), label="2", bar_len=3.5, arm_len=3.2)
    # Top view (bottom-left)
    c.rect(0, 5, 82, 22); c.line((0, 16), (82, 16))
    c.line((22, 5), (22, 16)); c.line((48, 5), (48, 16))
    c.line((14, 16), (14, 27), layer=L_HIDDEN)
    # GIVEN 1-1 cross-section (middle-right, wood grain arcs strictly inside box!)
    gx, gy = 122.0, 20.0
    c.underlined_label("1-1", (gx + 13, gy + 36), height=3.2, line_w=8.5)
    c.rect(gx, gy, 26, 28); c.line((gx, gy + 14), (gx + 26, gy + 14)); c.line((gx + 14, gy), (gx + 14, gy + 28))
    for rr in (2.5, 4.8, 6.8):
        c.arc((gx + 7, gy + 14), rr, 0, 180, layer=L_HATCH)
        c.arc((gx + 13, gy), rr, 0, 180, layer=L_HATCH)
    # BLANK 2-2 label (far right)
    c.underlined_label("2-2", (184.0, gy + 36), height=3.2, line_w=8.5)

    # Q6 (Bottom row): Concrete beam — Front + Hatched Horizontal Plan + GIVEN 1-1 + BLANK 2-2 & 3-3
    cell_prompt(msp, cells[1][0], "6. 在指定位置绘制混凝土梁的2-2、3-3断面图。", height=2.9)
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 18.0, y0 + 3.0)
    # Front elevation (top-left, clear below prompt!)
    c.poly([(0, 41), (88, 41)], closed=False); c.poly([(0, 59), (88, 59)], closed=False)
    c.line((0, 41), (0, 59)); c.line((0, 53.5), (88, 53.5)); c.line((18, 41), (18, 53.5)); c.line((44, 41), (44, 53.5))
    _break_zig(c, 88.0, 41.0, 59.0)
    for xv, lbl in [(11, "1"), (34, "2"), (62, "3")]:
        c.line((xv, 60), (xv, 64), layer=L_CUT); c.line((xv, 36), (xv, 40), layer=L_CUT)
        c.text(lbl, (xv + 3.2, 62.5), height=3.0); c.text(lbl, (xv + 3.2, 37.5), height=3.0)
    # Horizontal sectional plan (bottom-left, concrete hatched)
    c.rect(0, 5, 12, 24)
    web_poly = [(12, 9), (88, 14), (88, 20), (12, 25)]
    c.poly(web_poly, closed=True); c.hatch_poly([web_poly], pattern="AR-CONC", scale=0.055)
    c.line((12, 5), (88, 5)); c.line((12, 29), (88, 29))
    _break_zig(c, 88.0, 5.0, 29.0)
    # GIVEN 1-1 T-section (concrete hatched)
    cx1, cy1 = 126.0, 16.0
    c.underlined_label("1-1", (cx1, cy1 + 36), height=3.2, line_w=8.5)
    t1 = [(cx1 - 11, cy1 + 26), (cx1 + 11, cy1 + 26), (cx1 + 11, cy1 + 20), (cx1 + 7, cy1 + 20),
          (cx1 + 7, cy1), (cx1 - 7, cy1), (cx1 - 7, cy1 + 20), (cx1 - 11, cy1 + 20)]
    c.poly(t1, closed=True); c.hatch_poly([t1], pattern="AR-CONC", scale=0.055)
    # BLANK 2-2 & 3-3
    c.underlined_label("2-2", (166.0, cy1 + 36), height=3.2, line_w=8.5)
    c.underlined_label("3-3", (202.0, cy1 + 36), height=3.2, line_w=8.5)

    return doc


PAGES_P44_P52 = [
    (44, "5-3 绘制剖视图 (1)", build_blank_p44),
    (45, "5-3 绘制剖视图 (2-3)", build_blank_p45),
    (46, "5-3 绘制剖视图 (4-5)", build_blank_p46),
    (47, "5-3 绘制剖视图 (6-7)", build_blank_p47),
    (49, "5-3 绘制剖视图 (10-11)", build_blank_p49),
    (50, "5-4 绘制断面图 (1-2)", build_blank_p50),
    (51, "5-4 绘制断面图 (3-4)", build_blank_p51),
    (52, "5-4 绘制断面图 (5-6)", build_blank_p52),
]
