"""Pure CAD (ezdxf) blank workbook sheets: P07–P17 (11 pages).

Covers:
- P07: 任务2 绘制基本体的三视图 / 2-1 根据例题完成题目 (例 + Q1–Q3)
- P08: 2-2 根据立体图补绘三视图中所缺图线 (Q1–Q4)
- P09: 2-3 根据立体图绘制三视图（尺寸在立体图上量取） (Q1–Q4)
- P10: 2-4 绘制点的投影（单位：mm） (Q1–Q4)
- P11: 2-4 绘制点的投影（单位：mm） (Q5–Q8)
- P12: 2-5 绘制直线的投影（单位：mm） (Q1–Q4)
- P13: 2-5 绘制直线的投影（单位：mm） (Q5: 6 sub-problems)
- P14: 2-5 绘制直线的投影（单位：mm） (Q6–Q8)
- P15: 2-6 绘制平面的投影 (Q1: 6 sub-problems)
- P16: 2-6 绘制平面的投影 (Q2–Q5)
- P17: 2-6 绘制平面的投影 (Q6–Q9)
"""

from __future__ import annotations

import math
from ezdxf.enums import TextEntityAlignment

from cad_wb_engine import (
    FRAME_H,
    FRAME_W,
    FRAME_X0,
    FRAME_X1,
    FRAME_Y0,
    FRAME_Y1,
    L_CENTER,
    L_HIDDEN,
    L_THICK,
    L_THIN,
    BlankCtx,
    IsoCtx,
    cell_prompt,
    new_blank_sheet,
)


def _blank_lines_p07(c: BlankCtx, x: float, y_top: float):
    """Draw the 3 fill-in-the-blank lines for P07 Q1–Q3."""
    rows = [
        ("P平面", "于投影面，", "；"),
        ("Q平面", "于投影面，", "；"),
        ("AB直线", "于投影面，", "。"),
    ]
    for i, (lhs, mid, end_p) in enumerate(rows):
        y = y_top - i * 8.2
        c.text(lhs, (x, y), height=3.1, align=TextEntityAlignment.BOTTOM_LEFT)
        c.line((x + 14.0, y - 0.5), (x + 28.0, y - 0.5), layer=L_THIN)
        c.text(mid, (x + 29.0, y), height=3.1, align=TextEntityAlignment.BOTTOM_LEFT)
        c.line((x + 48.0, y - 0.5), (x + 96.0, y - 0.5), layer=L_THIN)
        c.text(end_p, (x + 97.0, y), height=3.1, align=TextEntityAlignment.BOTTOM_LEFT)


# ---------------------------------------------------------------------------
# P07: 任务2 绘制基本体的三视图 / 2-1 根据例题完成题目 (2x2)
# ---------------------------------------------------------------------------

def build_blank_p07():
    doc, msp, cells = new_blank_sheet(
        7, "2-1  根据例题完成题目", rows=2, cols=2, super_title="任务2  绘制基本体的三视图"
    )

    # TL (例): completed 2D example + isometric + underlined pre-filled answers
    cell_prompt(msp, cells[0][0], "例")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0, y0)
    # 2D front projection example on left
    c.poly([(14, 52), (38, 52), (38, 66), (22, 66), (14, 59)], closed=True)
    c.text("p'", (26, 58), height=3.1)
    c.text("q'", (15.5, 65.5), height=3.0)
    c.text("a'", (40.5, 66.5), height=3.0)
    c.text("b'", (40.5, 52.0), height=3.0)
    # Isometric beveled block on right (front_right cabinet oblique)
    iso = IsoCtx(c, 68.0, 48.0, scale=0.82, mode="front_right")
    L, W, H, x_b, z_b = 26.0, 16.0, 16.0, 9.0, 8.0
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, H), (x_b, 0, H), (0, 0, z_b)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, z_b)); iso.seg((0, 0, z_b), (0, W, z_b))
    iso.seg((x_b, 0, H), (x_b, W, H)); iso.seg((0, W, z_b), (x_b, W, H))
    iso.seg((L, 0, H), (L, W, H)); iso.seg((x_b, W, H), (L, W, H))
    iso.text3("P", (15, 0, 7), height=3.0)
    iso.text3("Q", (4.5, 8, 12.5), height=3.0)
    iso.text3("A", (L, 0, H), height=3.0, dx=2.5, dy=0.5)
    iso.text3("B", (L, 0, 0), height=3.0, dx=2.5, dy=0.0)
    c.arrow((82, 36), (76, 43))
    # Pre-filled example sentences with underlines
    ex_rows = [
        ("P平面", "平行", "于投影面，", "投影反映实形；"),
        ("Q平面", "垂直", "于投影面，", "投影积聚为直线；"),
        ("AB直线", "平行", "于投影面，", "投影反映实长。"),
    ]
    for i, (lhs, ans1, mid, ans2) in enumerate(ex_rows):
        y = 26.0 - i * 8.2
        c.text(lhs, (12, y), height=3.1, align=TextEntityAlignment.BOTTOM_LEFT)
        c.text(ans1, (26.5, y), height=3.1, align=TextEntityAlignment.BOTTOM_LEFT)
        c.line((25.5, y - 0.5), (34.5, y - 0.5), layer=L_THIN)
        c.text(mid, (35.5, y), height=3.1, align=TextEntityAlignment.BOTTOM_LEFT)
        c.text(ans2, (54.5, y), height=3.1, align=TextEntityAlignment.BOTTOM_LEFT)
        c.line((54.0, y - 0.5), (84.0, y - 0.5), layer=L_THIN)

    # TR (1.): U-slot block isometric + front arrow + 3 blank lines
    cell_prompt(msp, cells[0][1], "1.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 58.0, 48.0, scale=0.82, mode="front_right")
    L, W, H, s1, s2, hs = 28.0, 15.0, 17.0, 9.0, 19.0, 8.5
    # Front U-face P
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, H), (s2, 0, H), (s2, 0, hs), (s1, 0, hs), (s1, 0, H), (0, 0, H)], closed=True)
    # Left side wall
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, H)); iso.seg((0, 0, H), (0, W, H))
    # Left top face Q
    iso.seg((s1, 0, H), (s1, W, H)); iso.seg((0, W, H), (s1, W, H))
    # Right top face & edge AB (A front, B rear)
    iso.seg((s2, 0, H), (s2, W, H)); iso.seg((L, 0, H), (L, W, H)); iso.seg((s2, W, H), (L, W, H))
    # Visible inner slot wall (strictly clipped behind left wing!)
    iso.seg((s1, 0, hs), (s1, 4.8, hs))
    iso.seg((s2, 0, hs), (s2, 4.8, hs))
    iso.seg((s1, 4.8, hs), (s2, 4.8, hs))
    iso.seg((s2, 4.8, hs), (s2, 4.8, H))
    iso.text3("P", (14, 0, 4.2), height=3.0)
    iso.text3("Q", (4.5, 7.5, H), height=2.9)
    iso.text3("A", (L, 0, H), height=2.9, dx=2.4, dy=0.0)
    iso.text3("B", (L, W, H), height=2.9, dx=1.5, dy=2.2)
    c.arrow((74, 36), (68, 43))
    _blank_lines_p07(c, 12.0, 26.0)

    # BL (2.): Stepped L-block with left-front recess + vertical downward arrow + 3 blank lines
    cell_prompt(msp, cells[1][0], "2.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 56.0, 46.0, scale=0.80, mode="front_right")
    L, W, H, h1, x_r = 28.0, 16.0, 18.0, 8.0, 18.0
    # Front face Q (full base front + right riser front)
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, H), (x_r, 0, H), (x_r, 0, h1), (0, 0, h1)], closed=True)
    # Left base side & platform P
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, h1)); iso.seg((0, 0, h1), (0, W, h1))
    iso.seg((0, W, h1), (x_r, W, h1))
    # Right tall riser top & inner vertical wall
    iso.seg((x_r, 0, h1), (x_r, W, h1)); iso.seg((x_r, W, h1), (x_r, W, H))
    iso.seg((x_r, 0, H), (x_r, W, H)); iso.seg((L, 0, H), (L, W, H)); iso.seg((x_r, W, H), (L, W, H))
    iso.text3("P", (9.0, 8.0, h1), height=3.0)
    iso.text3("Q", (14.0, 0.0, 4.0), height=3.0)
    iso.text3("A", (L, 0, H), height=2.9, dx=2.4, dy=0.0)
    iso.text3("B", (L, W, H), height=2.9, dx=1.5, dy=2.2)
    c.arrow((66, 75), (66, 66))
    _blank_lines_p07(c, 12.0, 26.0)

    # BR (3.): Block with inverted-U top face P and central front inclined ramp Q + downward arrow + 3 blanks
    cell_prompt(msp, cells[1][1], "3.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 58.0, 46.0, scale=0.80, mode="front_right")
    L, W, H, s1, s2, y_top = 28.0, 17.0, 17.0, 9.0, 19.0, 9.0
    # Front face (left & right pillars + bottom edge of ramp)
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, H), (s2, 0, H), (s2, 0, 0)], closed=False)
    iso.poly3([(0, 0, 0), (0, 0, H), (s1, 0, H), (s1, 0, 0)], closed=False)
    # Central inclined ramp Q from (s1..s2, 0, 0) up to (s1..s2, y_top, H)
    iso.seg((s1, 0, 0), (s1, y_top, H))
    iso.seg((s2, 0, 0), (s2, y_top, H))
    iso.seg((s1, y_top, H), (s2, y_top, H))
    # Inverted-U top face P
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, H)); iso.seg((0, 0, H), (0, W, H))
    iso.seg((0, W, H), (L, W, H)); iso.seg((L, 0, H), (L, W, H))
    iso.seg((s1, 0, H), (s1, y_top, H)); iso.seg((s2, 0, H), (s2, y_top, H))
    iso.text3("P", (4.5, 11.0, H), height=3.0)
    iso.text3("Q", (14.0, 4.0, 8.0), height=3.0)
    iso.text3("A", (L, 0, H), height=2.9, dx=2.4, dy=0.0)
    iso.text3("B", (L, 0, 0), height=2.9, dx=2.4, dy=0.0)
    c.arrow((68, 75), (68, 66))
    _blank_lines_p07(c, 12.0, 26.0)

    return doc


# ---------------------------------------------------------------------------
# P08: 2-2 根据立体图补绘三视图中所缺图线 (2x2 — missing lines stripped + isometrics!)
# ---------------------------------------------------------------------------

def build_blank_p08():
    doc, msp, cells = new_blank_sheet(8, "2-2  根据立体图补绘三视图中所缺图线", rows=2, cols=2)
    L, H, W, gap = 28.0, 19.0, 16.0, 7.5
    fy, lx = W + gap, L + gap

    # Q1 (TL): Front complete; Top outer rect only; Left outer rect only + isometric
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 18.0, y0 + 22.0)
    hs, x1, x2, x3 = 9.0, 7.0, 16.0, 22.0
    c.poly([(0, fy), (L, fy), (L, fy + hs), (x3, fy + hs), (x3, fy + H), (x2, fy + H), (x1, fy + hs), (0, fy + hs)], closed=True)
    c.rect(0, 0, L, W)
    c.rect(lx, fy, W, H)
    # Isometric in bottom-right (clean occluded cabinet oblique)
    c0 = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c0, 92.0, 14.0, scale=0.80, mode="front_right")
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, hs), (x3, 0, hs), (x3, 0, H), (x2, 0, H), (x1, 0, hs), (0, 0, hs)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, hs)); iso.seg((0, 0, hs), (0, W, hs))
    iso.seg((0, W, hs), (x1, W, hs)); iso.seg((x1, 0, hs), (x1, W, hs))
    iso.seg((x2, 0, H), (x2, W, H)); iso.seg((x1, W, hs), (x2, W, H))
    iso.seg((x3, 0, H), (x3, W, H)); iso.seg((x2, W, H), (x3, W, H))
    iso.seg((x3, W, H), (x3, W, hs)); iso.seg((L, 0, hs), (L, W, hs)); iso.seg((x3, W, hs), (L, W, hs))
    c0.arrow((109, 5), (102, 11))

    # Q2 (TR): Front complete (rect+hole); Top outer rect only; Left outer rect only + isometric
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 18.0, y0 + 22.0)
    hx0, hx1, hy0, hy1 = 7.0, 21.0, 5.0, 14.0
    c.rect(0, fy, L, H); c.rect(hx0, fy + hy0, hx1 - hx0, hy1 - hy0)
    c.rect(0, 0, L, W)
    c.rect(lx, fy, W, H)
    c0 = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c0, 92.0, 14.0, scale=0.80, mode="front_right")
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, H), (0, 0, H)], closed=True)
    iso.poly3([(hx0, 0, hy0), (hx1, 0, hy0), (hx1, 0, hy1), (hx0, 0, hy1)], closed=True)
    # Visible inner bottom-right corner of through-hole (y goes up-left -> right wall & floor visible inside opening!)
    # Clip at left wall x=hx0 or top wall z=hy1: dy_max = min((hx1-hx0)/0.46, (hy1-hy0)/0.42) -> use y_vis = 9.0
    iso.seg((hx1, 0, hy0), (hx1, 9.0, hy0)); iso.seg((hx1, 9.0, hy0), (hx1, 9.0, hy1))
    iso.seg((hx1, 9.0, hy0), (hx0 + 4.2, 9.0, hy0))
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, H)); iso.seg((0, 0, H), (0, W, H))
    iso.seg((0, W, H), (L, W, H)); iso.seg((L, 0, H), (L, W, H))
    c0.arrow((109, 5), (102, 11))

    # Q3 (BL): Front outer inverted-T ONLY (no stem-base line); Top outer rect ONLY; Left COMPLETE (keep base line!) + isometric
    cell_prompt(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 18.0, y0 + 22.0)
    hb, rx0, rx1 = 7.0, 10.0, 18.0
    c.poly([(0, fy), (L, fy), (L, fy + hb), (rx1, fy + hb), (rx1, fy + H), (rx0, fy + H), (rx0, fy + hb), (0, fy + hb)], closed=True)
    c.rect(0, 0, L, W)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hb), (lx, fy + H)], closed=True)
    c.line((lx, fy + hb), (lx + W, fy + hb))  # KEPT per audit!
    c0 = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c0, 92.0, 14.0, scale=0.80, mode="front_right")
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, hb), (0, 0, hb)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, hb)); iso.seg((0, 0, hb), (0, W, hb))
    iso.seg((0, W, hb), (rx0, W, hb))
    iso.seg((L, 0, hb), (L, W, hb)); iso.seg((rx1, W, hb), (L, W, hb))
    # Triangular rib (left vertical triangle + front sloped rectangle)
    iso.poly3([(rx0, 0, hb), (rx1, 0, hb), (rx1, W, H), (rx0, W, H)], closed=True)
    iso.seg((rx0, 0, hb), (rx0, W, hb)); iso.seg((rx0, W, hb), (rx0, W, H))
    c0.arrow((109, 5), (102, 11))

    # Q4 (BR): Front outer rect ONLY; Top outer rect ONLY; Left COMPLETE (keep top-right cutout step!) + isometric
    cell_prompt(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 18.0, y0 + 22.0)
    cx, cy, cd = 17.0, 9.5, 8.0
    c.rect(0, fy, L, H)
    c.rect(0, 0, L, W)
    c.rect(lx, fy, W, H)
    c.poly([(lx + W - cd, fy + H), (lx + W - cd, fy + cy), (lx + W, fy + cy)], closed=False)  # KEPT per audit!
    c0 = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c0, 92.0, 14.0, scale=0.80, mode="front_right")
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, H), (cx, 0, H), (cx, 0, cy), (0, 0, cy)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, H))
    iso.seg((0, 0, cy), (0, cd, cy)); iso.seg((cx, 0, cy), (cx, cd, cy)); iso.seg((0, cd, cy), (cx, cd, cy))
    iso.seg((0, cd, cy), (0, cd, H)); iso.seg((cx, cd, cy), (cx, cd, H)); iso.seg((cx, 0, H), (cx, cd, H))
    iso.seg((0, cd, H), (cx, cd, H))
    iso.seg((0, cd, H), (0, W, H)); iso.seg((0, W, H), (L, W, H)); iso.seg((L, 0, H), (L, W, H))
    c0.arrow((109, 5), (102, 11))

    return doc


# ---------------------------------------------------------------------------
# P09: 2-3 根据立体图绘制三视图（尺寸在立体图上量取） (2x2 — blank axes Q1-Q2, empty Q3-Q4, 4 isometrics!)
# ---------------------------------------------------------------------------

def build_blank_p09():
    doc, msp, cells = new_blank_sheet(9, "2-3  根据立体图绘制三视图（尺寸在立体图上量取）", rows=2, cols=2)

    # Q1 (TL): Blank axes + isometric (base + rear-right sloped riser)
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(56.0, 42.0, lx=38.0, lz=29.0, ly=28.0)
    iso = IsoCtx(c, 92.0, 14.0, scale=0.78, mode="front_right")
    L, W, H, hb, xs0, xs1, dr = 28.0, 18.0, 20.0, 7.5, 13.0, 20.0, 8.0
    ym = W - dr
    # Base front & left
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, hb), (0, 0, hb)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, hb)); iso.seg((0, 0, hb), (0, W, hb))
    iso.seg((0, W, hb), (xs0, W, hb))
    iso.seg((L, 0, hb), (L, ym, hb)); iso.seg((xs0, ym, hb), (L, ym, hb))
    # Rear-right sloped riser (y in [ym, W])
    iso.poly3([(xs0, ym, hb), (L, ym, hb), (L, ym, H), (xs1, ym, H)], closed=True)
    iso.seg((xs0, ym, hb), (xs0, W, hb)); iso.seg((xs1, ym, H), (xs1, W, H)); iso.seg((xs0, W, hb), (xs1, W, H))
    iso.seg((L, ym, H), (L, W, H)); iso.seg((xs1, W, H), (L, W, H))
    c.arrow((109, 4), (102, 11))

    # Q2 (TR): Blank axes + isometric (block with front-left-top step notch)
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(56.0, 42.0, lx=38.0, lz=29.0, ly=28.0)
    iso = IsoCtx(c, 92.0, 14.0, scale=0.78, mode="front_right")
    L, W, H, nx, ny, nd = 28.0, 18.0, 20.0, 16.0, 10.5, 9.0
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, H), (nx, 0, H), (nx, 0, ny), (0, 0, ny)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, H))
    iso.seg((0, 0, ny), (0, nd, ny)); iso.seg((nx, 0, ny), (nx, nd, ny)); iso.seg((0, nd, ny), (nx, nd, ny))
    iso.seg((0, nd, ny), (0, nd, H)); iso.seg((nx, nd, ny), (nx, nd, H)); iso.seg((nx, 0, H), (nx, nd, H))
    iso.seg((0, nd, H), (nx, nd, H))
    iso.seg((0, nd, H), (0, W, H)); iso.seg((0, W, H), (L, W, H)); iso.seg((L, 0, H), (L, W, H))
    c.arrow((109, 4), (102, 11))

    # Q3 (BL): NO axes + isometric (block with central semicircular top trough + centerlines)
    cell_prompt(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 92.0, 14.0, scale=0.78, mode="front_right")
    L, W, H, ra = 28.0, 17.0, 19.0, 7.5
    xc = L / 2.0
    # Front face with semicircular trough
    iso.poly3([(xc - ra, 0, H), (0, 0, H), (0, 0, 0), (L, 0, 0), (L, 0, H), (xc + ra, 0, H)], closed=False)
    iso.arc_xz(xc, 0, H, ra, 180, 360, n=28)
    # Left wall & top surfaces
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, H)); iso.seg((0, 0, H), (0, W, H))
    iso.seg((0, W, H), (xc - ra, W, H)); iso.seg((xc - ra, 0, H), (xc - ra, W, H))
    iso.seg((xc + ra, 0, H), (xc + ra, W, H)); iso.seg((L, 0, H), (L, W, H)); iso.seg((xc + ra, W, H), (L, W, H))
    # Rear trough arc (visible lower-right part)
    iso.arc_xz(xc, W, H, ra, 230, 360, n=20)
    # Centerlines at front trough center
    iso.seg((xc, 0, H - ra - 3), (xc, 0, H + 4), layer=L_CENTER)
    iso.seg((xc - ra - 3, 0, H), (xc + ra + 3, 0, H), layer=L_CENTER)
    c.arrow((109, 4), (102, 11))

    # Q4 (BR): NO axes + isometric (trapezoidal prism with central U-slot)
    cell_prompt(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 92.0, 14.0, scale=0.78, mode="front_right")
    L, W, H, tin, sw, sd = 28.0, 17.0, 19.0, 5.5, 8.0, 9.5
    xc = L / 2.0
    sx0, sx1 = xc - sw / 2.0, xc + sw / 2.0
    iso.poly3([(0, 0, 0), (L, 0, 0), (L - tin, 0, H), (sx1, 0, H), (sx1, 0, H - sd), (sx0, 0, H - sd), (sx0, 0, H), (tin, 0, H)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (tin, W, H)); iso.seg((tin, 0, H), (tin, W, H))
    iso.seg((tin, W, H), (sx0, W, H)); iso.seg((sx0, 0, H), (sx0, W, H))
    iso.seg((sx1, 0, H), (sx1, W, H)); iso.seg((L - tin, 0, H), (L - tin, W, H)); iso.seg((sx1, W, H), (L - tin, W, H))
    # Visible inner slot edge (clipped strictly inside U-slot!)
    iso.seg((sx1, 0, H - sd), (sx1, 6.0, H - sd)); iso.seg((sx0, 0, H - sd), (sx0, 6.0, H - sd))
    iso.seg((sx0, 6.0, H - sd), (sx1, 6.0, H - sd)); iso.seg((sx1, 6.0, H - sd), (sx1, 6.0, H))
    c.arrow((109, 4), (102, 11))

    return doc


# ---------------------------------------------------------------------------
# P10: 2-4 绘制点的投影（单位：mm） (Q1–Q4, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p10():
    doc, msp, cells = new_blank_sheet(10, "2-4  绘制点的投影（单位：mm）", rows=2, cols=2)

    # Q1 (TL): Given ONLY 2 projections per point: A(a',a), B(b',b''), C(c,c'')
    cell_prompt(msp, cells[0][0], "1. 已知A、B、C三点的两面投影，试求其第三面投影。")
    x0, y0, x1, y1 = cells[0][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 1.0)
    c.axes_3p(0, 0, lx=38, lz=29, ly=29)
    s = 1.0
    # A(16, 16, 14): a' & a + vertical connector
    av, ah = (-16 * s, 14 * s), (-16 * s, -16 * s)
    c.line(av, ah, layer=L_THIN)
    c.dot(av, "a'", -3.0, 2.0); c.dot(ah, "a", -3.0, -2.5)
    # B(22, 14, 19): b' & b'' + horizontal connector
    bv, bw = (-22 * s, 19 * s), (14 * s, 19 * s)
    c.line(bv, bw, layer=L_THIN)
    c.dot(bv, "b'", -3.0, 2.2); c.dot(bw, "b''", 3.2, 2.2)
    # C(8, 24, 6): c & c'' + H->45->W connector
    ch, cm, cw = (-8 * s, -24 * s), (24 * s, -24 * s), (24 * s, 6 * s)
    c.line(ch, cm, layer=L_THIN); c.line(cm, cw, layer=L_THIN)
    c.dot(ch, "c", -3.0, -2.5); c.dot(cw, "c''", 3.2, 2.2)

    # Q2 (TR): Blank axes + coordinate table (A, B, C, D)
    cell_prompt(msp, cells[0][1], "2. 已知表中各点的坐标，试求各点的三面投影。")
    x0, y0, x1, y1 = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(44.0, 39.0, lx=30.0, lz=28.0, ly=27.0)
    c.table(
        78.0, 18.0,
        [14.0, 9.5, 9.5, 9.5],
        [8.5, 7.5, 7.5, 7.5, 7.5],
        [
            ["", "X", "Y", "Z"],
            ["A", "15", "18", "22"],
            ["B", "20", "12", "15"],
            ["C", "10", "20", "0"],
            ["D", "0", "0", "18"],
        ],
        text_h=2.7,
        diag_top_left=("空间点", "坐标"),
    )

    # Q3 (BL): Unlabeled 3 views + isometric labeled A, B, C
    cell_prompt(msp, cells[1][0], "3. 已知形体的直观图和投影图，在投影图上标出点A、B、C的投影。", height=2.65)
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 14.0, y0 + 11.0)
    L, H, W, gap = 28.0, 19.0, 16.0, 7.5
    fy, lx = W + gap, L + gap
    hb, hboss, xboss, dw = 5.5, 11.5, 15.0, 6.8
    # Front
    c.rect(0, fy, L, H)
    c.line((0, fy + hb), (xboss, fy + hb))
    c.poly([(xboss, fy + hb), (xboss, fy + hboss), (L, fy + hboss)], closed=False)
    # Top
    c.rect(0, 0, L, W)
    c.line((0, W - dw), (L, W - dw))
    c.line((xboss, 0), (xboss, W - dw))
    # Left
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hboss), (lx + dw, fy + hboss), (lx + dw, fy + H), (lx, fy + H)], closed=True)
    c.line((lx + dw, fy + hb), (lx + W, fy + hb))
    # Isometric bottom-right with A, B, C
    c0 = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c0, 88.0, 15.0, scale=0.88, mode="front_right")
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, hboss), (xboss, 0, hboss), (xboss, 0, hb), (0, 0, hb)], closed=True)
    # Base left & rear tall wall (y in [W-dw, W])
    ym = W - dw
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, H)); iso.seg((0, 0, hb), (0, ym, hb))
    iso.seg((0, ym, hb), (0, ym, H)); iso.seg((0, ym, H), (0, W, H)); iso.seg((0, W, H), (L, W, H))
    iso.seg((0, ym, H), (L, ym, H)); iso.seg((L, ym, H), (L, W, H)); iso.seg((L, ym, H), (L, ym, hboss))
    # Boss top & left face
    iso.seg((xboss, 0, hboss), (xboss, ym, hboss)); iso.seg((L, 0, hboss), (L, ym, hboss))
    iso.seg((xboss, ym, hboss), (L, ym, hboss)); iso.seg((0, ym, hb), (xboss, ym, hb))
    # Points A, B, C
    iso.text3("A", (0, ym, H), height=3.0, dx=-3.4, dy=2.2)
    iso.text3("C", (xboss, ym, hboss), height=3.0, dx=-2.2, dy=2.5)
    iso.text3("B", (L, 0, hboss), height=3.0, dx=2.5, dy=1.0)

    # Q4 (BR): Complete 3-projection diagram of A, B, C, D + EMPTY distance table
    cell_prompt(msp, cells[1][1], "4. 已知各点的三面投影，在表中填写其到投影面的距离。")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0, y0)
    ox, oy = 42.0, 39.0
    c.axes_3p(ox, oy, lx=29.0, lz=27.0, ly=28.0)
    s4 = 0.80
    for name, x, y, z in [("a", 24, 18, 20), ("b", 10, 25, 15)]:
        pv, ph, pw, pm = (ox - x * s4, oy + z * s4), (ox - x * s4, oy - y * s4), (ox + y * s4, oy + z * s4), (ox + y * s4, oy - y * s4)
        c.line(pv, ph, layer=L_THIN); c.line(pv, pw, layer=L_THIN); c.line(ph, pm, layer=L_THIN); c.line(pm, pw, layer=L_THIN)
        c.dot(pv, f"{name}'", -2.6, 2.0, r=0.55); c.dot(ph, name, -2.6, -2.6, r=0.55); c.dot(pw, f"{name}''", 3.0, 2.0, r=0.55)
    # C(18, 6, 0)
    cv, ch, cm, cw = (ox - 18 * s4, oy), (ox - 18 * s4, oy - 6 * s4), (ox + 6 * s4, oy - 6 * s4), (ox + 6 * s4, oy)
    c.line(cv, ch, layer=L_THIN); c.line(ch, cm, layer=L_THIN); c.line(cm, cw, layer=L_THIN)
    c.dot(cv, "c'", -2.4, 2.2, r=0.55); c.dot(ch, "c", -2.6, -2.5, r=0.55); c.dot(cw, "c''", 2.6, 2.2, r=0.55)
    # D(0, 30, 0)
    dh, dm, dw_p = (ox, oy - 30 * s4), (ox + 30 * s4, oy - 30 * s4), (ox + 30 * s4, oy)
    c.line(dh, dm, layer=L_THIN); c.line(dm, dw_p, layer=L_THIN)
    c.dot((ox, oy), "d'", -3.8, 2.2, r=0.55); c.dot(dh, "d", -2.8, -1.0, r=0.55); c.dot(dw_p, "d''", 2.5, 2.2, r=0.55)
    # EMPTY distance table
    c.table(
        78.0, 18.0,
        [14.0, 9.5, 9.5, 9.5],
        [8.5, 7.5, 7.5, 7.5, 7.5],
        [
            ["", "H", "V", "W"],
            ["A", "", "", ""],
            ["B", "", "", ""],
            ["C", "", "", ""],
            ["D", "", "", ""],
        ],
        text_h=2.7,
        diag_top_left=("空间点", "距离"),
    )

    return doc


# ---------------------------------------------------------------------------
# P11: 2-4 绘制点的投影（单位：mm） (Q5–Q8, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p11():
    doc, msp, cells = new_blank_sheet(11, "2-4  绘制点的投影（单位：mm）", rows=2, cols=2)

    # Q5 (TL): Given 2 projections per point (A: a',a; B: b',b''; C: c,c''; D: d'/d coincident on X) + 4 blanks
    cell_prompt(msp, cells[0][0], "5. 已知各点的两面投影，试求其第三面投影，并判断其空间位置。")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0, y0)
    ox, oy = 48.0, 41.0
    c.axes_3p(ox, oy, lx=36.0, lz=27.0, ly=28.0)
    s = 0.95
    # A(12,16,0)
    c.line((ox - 12 * s, oy), (ox - 12 * s, oy - 16 * s), layer=L_THIN)
    c.dot((ox - 12 * s, oy), "a'", -2.4, 2.5); c.dot((ox - 12 * s, oy - 16 * s), "a", -2.8, -2.5)
    # B(18,0,16)
    c.line((ox - 18 * s, oy + 16 * s), (ox, oy + 16 * s), layer=L_THIN)
    c.dot((ox - 18 * s, oy + 16 * s), "b'", -2.8, 2.2); c.dot((ox, oy + 16 * s), "b''", 3.4, 2.2)
    # C(0,22,0)
    c.line((ox, oy - 22 * s), (ox + 22 * s, oy - 22 * s), layer=L_THIN)
    c.line((ox + 22 * s, oy - 22 * s), (ox + 22 * s, oy), layer=L_THIN)
    c.dot((ox, oy - 22 * s), "c", -2.8, -1.5); c.dot((ox + 22 * s, oy), "c''", 2.8, 2.4)
    # D(26,0,0) coincident on X
    c.dot((ox - 26 * s, oy), "d'", -0.5, 2.8)
    c.text("d", (ox - 26 * s - 0.5, oy - 3.0), height=3.0)
    # 4 blanks bottom-right
    for idx, pt_name in enumerate(["A", "B", "C", "D"]):
        yb = 29.0 - idx * 6.5
        c.text(f"{pt_name}点在", (83.0, yb), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)
        c.line((93.5, yb - 0.4), (110.0, yb - 0.4), layer=L_THIN)
        c.text("上", (111.0, yb), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    # Q6 (TR): Prompt wrapped cleanly inside cell + blank axes ONLY
    cell_prompt(msp, cells[0][1], "6. 已知点A（25，5，10），点B在点A的右、前、上方各10mm，", height=2.55)
    cell_prompt(msp, cells[0][1], "    点C在点B的右、后、下方各6mm，试求各点的三面投影。", dy=-7.8, height=2.55)
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(62.0, 38.0, lx=42.0, lz=26.0, ly=27.0)

    # Q7 (BL): Prompt wrapped cleanly inside cell + blank axes + 3 relative-position blanks
    cell_prompt(msp, cells[1][0], "7. 已知点A（20，15，10），点B（10，7，20），点C（10，15，10），", height=2.55)
    cell_prompt(msp, cells[1][0], "    求各点的三面投影，并判断其相对位置。", dy=-7.8, height=2.55)
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(48.0, 38.0, lx=36.0, lz=25.0, ly=26.0)
    for idx, (p1, p2) in enumerate([("A", "B"), ("B", "C"), ("C", "A")]):
        yb = 25.0 - idx * 7.2
        c.text(f"{p1}点在{p2}点的", (76.0, yb), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)
        c.line((93.5, yb - 0.4), (111.0, yb - 0.4), layer=L_THIN)
        c.text("方", (112.0, yb), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    # Q8 (BR): Prompt wrapped cleanly inside cell + axes + ONLY e' and e
    cell_prompt(msp, cells[1][1], "8. 已知点E的两面投影，求点E的第三面投影。点F在点E的左方", height=2.55)
    cell_prompt(msp, cells[1][1], "    15mm、前方10mm、下方12mm，求点F的三面投影。", dy=-7.8, height=2.55)
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0, y0)
    ox, oy = 62.0, 38.0
    c.axes_3p(ox, oy, lx=42.0, lz=27.0, ly=28.0)
    c.dot((ox - 10.0, oy + 20.0), "e'", -3.0, 2.2)
    c.dot((ox - 10.0, oy - 10.0), "e", -3.0, -2.6)

    return doc


# ---------------------------------------------------------------------------
# P12: 2-5 绘制直线的投影（单位：mm） (Q1–Q4, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p12():
    doc, msp, cells = new_blank_sheet(12, "2-5  绘制直线的投影（单位：mm）", rows=2, cols=2)

    # Q1 (TL): Blank axes ONLY
    cell_prompt(msp, cells[0][0], "1. 已知点A（22，12，6）、点B（5，18，20），试求直线AB的三面投影。", height=2.6)
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(62.0, 39.0, lx=42.0, lz=28.0, ly=28.0)

    # Q2 (TR): Two side-by-side 2-projection diagrams + AB长/CD长 blanks (NO dims, NO connectors)
    cell_prompt(msp, cells[0][1], "2. 测定直线的实长。")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    # Left: AB (horizontal line)
    c.axis_xo(12.0, 56.0, 42.0)
    c.line((18.0, 56.0), (48.0, 56.0), layer=L_THICK)
    c.line((18.0, 34.0), (48.0, 22.0), layer=L_THICK)
    c.text("a'", (15.5, 58.0), height=3.0); c.text("b'", (50.5, 58.0), height=3.0)
    c.text("a", (15.5, 32.0), height=3.0); c.text("b", (50.5, 20.0), height=3.0)
    c.text("AB长", (14.0, 10.0), height=3.0, align=TextEntityAlignment.BOTTOM_LEFT)
    c.line((24.0, 9.5), (52.0, 9.5), layer=L_THIN)
    # Right: CD (frontal line)
    c.axis_xo(70.0, 114.0, 42.0)
    c.line((78.0, 48.0), (104.0, 66.0), layer=L_THICK)
    c.line((78.0, 28.0), (104.0, 28.0), layer=L_THICK)
    c.text("c'", (75.5, 49.0), height=3.0); c.text("d'", (106.5, 67.0), height=3.0)
    c.text("c", (75.5, 25.5), height=3.0); c.text("d", (106.5, 25.5), height=3.0)
    c.text("CD长", (72.0, 10.0), height=3.0, align=TextEntityAlignment.BOTTOM_LEFT)
    c.line((82.0, 9.5), (110.0, 9.5), layer=L_THIN)

    # Q3 (BL): Axes + ONLY a'b' in V (no ab, no a''b'', no dim 16)
    cell_prompt(msp, cells[1][0], "3. 已知正平线AB距V面16mm，试求其水平投影和侧面投影。", height=2.9)
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0, y0)
    ox, oy = 62.0, 39.0
    c.axes_3p(ox, oy, lx=42.0, lz=28.0, ly=28.0)
    c.line((ox - 34.0, oy + 7.0), (ox - 10.0, oy + 23.0), layer=L_THICK)
    c.text("a'", (ox - 36.5, oy + 6.5), height=3.0)
    c.text("b'", (ox - 8.0, oy + 24.5), height=3.0)

    # Q4 (BR): 3-views (with ONLY AB labeled) + isometric (A-F) + table (AB pre-filled 铅垂线)
    cell_prompt(msp, cells[1][1], "4. 在投影图中标出立体图上各直线的三面投影，并写出其空间位置。", height=2.8)
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 10.0, y0 + 10.0)
    L, H, W, gap = 28.0, 20.0, 16.0, 7.0
    fy, lx = W + gap, L + gap
    xs, hb, x_step, d_step = 11.0, 9.0, 18.0, 8.0
    # Front view: sloped left + lower front-mid step + tall right block
    c.poly([(0, fy), (L, fy), (L, fy + H), (xs, fy + H)], closed=True)
    c.line((xs, fy), (xs, fy + H))
    c.line((x_step, fy), (x_step, fy + hb)); c.line((xs, fy + hb), (x_step, fy + hb))
    # Top view: L-cutout at front-middle
    c.rect(0, 0, L, W)
    c.line((xs, 0), (xs, W))
    c.line((xs, d_step), (x_step, d_step)); c.line((x_step, 0), (x_step, d_step))
    # Left view
    c.rect(lx, fy, W, H)
    c.line((lx + W - d_step, fy + hb), (lx + W, fy + hb))
    c.line((lx + W - d_step, fy), (lx + W - d_step, fy + hb))
    # Pre-filled AB labels ONLY
    c.text("a'", (L + 2.2, fy + H + 0.5), height=2.8)
    c.text("b'", (L + 2.2, fy - 0.5), height=2.8)
    c.text("a(b)", (L + 4.5, -1.0), height=2.8)
    c.text("a''", (lx + W + 2.5, fy + H + 0.5), height=2.8)
    c.text("b''", (lx + W + 2.5, fy - 0.5), height=2.8)

    # Table top-right
    c0 = BlankCtx(msp, x0, y0)
    c0.table(
        82.0, 40.0,
        [14.0, 22.0],
        [6.5, 6.2, 6.2, 6.2, 6.2],
        [
            ["直线", "空间位置"],
            ["AB", "铅垂线"],
            ["BC", ""],
            ["DE", ""],
            ["EF", ""],
        ],
        text_h=2.5,
    )
    # Isometric bottom-right with vertices A, B, C, D, E, F
    iso = IsoCtx(c0, 82.0, 12.0, scale=0.82, mode="front_right")
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, H), (xs, 0, H)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (xs, W, H))
    iso.seg((xs, 0, H), (xs, W, H)); iso.seg((L, 0, H), (L, W, H)); iso.seg((xs, W, H), (L, W, H))
    iso.seg((xs, 0, 0), (xs, 0, H))
    iso.text3("A", (L, 0, H), height=2.8, dx=2.2, dy=0.5)
    iso.text3("B", (L, 0, 0), height=2.8, dx=2.2, dy=0.0)
    iso.text3("C", (xs, 0, 0), height=2.8, dx=0.0, dy=-2.8)
    iso.text3("D", (0, 0, 0), height=2.8, dx=-2.2, dy=-2.2)
    iso.text3("E", (xs, 0, H), height=2.8, dx=-2.5, dy=2.6)
    iso.text3("F", (xs, W, H), height=2.8, dx=0.0, dy=2.2)

    return doc


# ---------------------------------------------------------------------------
# P13: 2-5 Q5 (2x3 grid, ONLY horizontal divider, NO vertical dividers, 6 sub-problems)
# ---------------------------------------------------------------------------

def build_blank_p13():
    doc, msp, cells = new_blank_sheet(
        13, "2-5  绘制直线的投影（单位：mm）", rows=2, cols=3, custom_dividers=True
    )
    # Single horizontal divider across the middle
    c_all = BlankCtx(msp, 0, 0)
    c_all.line((FRAME_X0, (FRAME_Y0 + FRAME_Y1) / 2.0), (FRAME_X1, (FRAME_Y0 + FRAME_Y1) / 2.0), layer=L_THIN)
    cell_prompt(msp, cells[0][0], "5. 已知各直线的两面投影，试求其第三面投影，并判断其对投影面的相对位置。", height=2.9)

    # Specs: (name_pair, given_views, n1, p1, n2, p2)
    # given_views subset of {'V','H','W'}
    specs = [
        ("AB", ("V", "H"), "a", (22, 8, 6), "b", (5, 21, 21)),
        ("CD", ("V", "H"), "c", (23, 15, 7), "d", (6, 15, 20)),
        ("EF", ("V", "W"), "e", (15, 14, 21), "f", (15, 14, 5)),
        ("GH", ("V", "W"), "g", (23, 6, 15), "h", (6, 21, 15)),
        ("JK", ("V", "H"), "j", (15, 22, 22), "k", (15, 6, 5)),
        ("MN", ("V", "H"), "m", (23, 14, 15), "n", (5, 14, 15)),
    ]
    for idx, (pair, given, n1, p1, n2, p2) in enumerate(specs):
        r, col = divmod(idx, 3)
        x0, y0, x1, y1 = cells[r][col]
        c = BlankCtx(msp, x0, y0)
        ox, oy = (x1 - x0) / 2.0 + 3.0, (y1 - y0) / 2.0 + 1.0
        c.axes_3p(ox, oy, lx=30.0, lz=24.0, ly=24.0)
        s = 0.90
        v1, h1, w1 = (ox - p1[0] * s, oy + p1[2] * s), (ox - p1[0] * s, oy - p1[1] * s), (ox + p1[1] * s, oy + p1[2] * s)
        v2, h2, w2 = (ox - p2[0] * s, oy + p2[2] * s), (ox - p2[0] * s, oy - p2[1] * s), (ox + p2[1] * s, oy + p2[2] * s)
        if "V" in given:
            c.line(v1, v2, layer=L_THICK)
            c.text(f"{n1}'", (v1[0] - 2.6, v1[1] + 2.0), height=2.8)
            c.text(f"{n2}'", (v2[0] - 2.4 if v2[0] > ox - 7.0 else v2[0] + 2.5, v2[1] + 2.0), height=2.8)
        if "H" in given:
            c.line(h1, h2, layer=L_THICK)
            c.text(n1, (h1[0] - 2.5, h1[1] - 2.2), height=2.8)
            c.text(n2, (h2[0] + 2.5, h2[1] - 2.2), height=2.8)
        if "W" in given:
            c.line(w1, w2, layer=L_THICK)
            c.text(f"{n1}''", (w1[0] - 2.5, w1[1] + 2.2), height=2.8)
            c.text(f"{n2}''", (w2[0] + 2.8, w2[1] + 2.2), height=2.8)
        # Blank answer line below
        c.text(f"{pair}是", (22.0, 5.5), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)
        c.line((32.0, 5.0), (58.0, 5.0), layer=L_THIN)
        c.text("线", (59.5, 5.5), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    return doc


# ---------------------------------------------------------------------------
# P14: 2-5 Q6 (5 sub-diagrams top row), Q7 (BL 2 diagrams), Q8 (BR)
# ---------------------------------------------------------------------------

def build_blank_p14():
    doc, msp, cells = new_blank_sheet(
        14, "2-5  绘制直线的投影（单位：mm）", rows=2, cols=2, custom_dividers=True
    )
    c_all = BlankCtx(msp, 0, 0)
    ym = (FRAME_Y0 + FRAME_Y1) / 2.0
    c_all.line((FRAME_X0, ym), (FRAME_X1, ym), layer=L_THIN)

    # Top row: Q6 (5 side-by-side diagrams, matching exact audit geometry!)
    cell_prompt(msp, cells[0][0], "6. 判别直线AB与CD的相对位置（平行、相交、交叉）。", height=2.9)
    col_w = FRAME_W / 5.0
    for i in range(5):
        cx0 = FRAME_X0 + i * col_w
        c = BlankCtx(msp, cx0, ym)
        c.axis_xo(8.0, col_w - 8.0, 42.0)
        if i == 0:
            # Col 1: V parallel up-right; H collinear overlapping down-right (a, c, b, d)
            c.line((10, 49), (34, 63)); c.line((14, 46), (38, 60))
            c.text("a'", (8, 49), height=2.5); c.text("b'", (36, 64), height=2.5)
            c.text("c'", (11.5, 45.2), height=2.5); c.text("d'", (40, 59), height=2.5)
            c.line((10, 35), (38, 21))
            for xp, yp, lb in [(10, 35, "a"), (18, 31, "c"), (30, 25, "b"), (38, 21, "d")]:
                c.dot((xp, yp), lb, 0.0, -3.0, r=0.45, height=2.5)
        elif i == 1:
            # Col 2: ab vertical; cd sloping from c on ab
            c.line((18, 46), (18, 66)); c.line((18, 50), (38, 63))
            c.text("a'", (15, 66), height=2.5); c.text("b'", (15, 45), height=2.5)
            c.text("c'", (15, 51), height=2.5); c.text("d'", (40, 64), height=2.5)
            c.line((18, 37), (18, 19)); c.line((18, 28), (38, 20))
            c.text("b", (15, 37), height=2.5); c.text("a", (15, 18), height=2.5)
            c.text("c", (15, 28), height=2.5); c.text("d", (40, 19), height=2.5)
        elif i == 2:
            # Col 3: V collinear down-right; H crossing X
            c.line((10, 64), (38, 48))
            for xp, yp, lb in [(10, 64, "a'"), (18, 59.4, "c'"), (30, 52.6, "b'"), (38, 48, "d'")]:
                c.dot((xp, yp), lb, 1.5, 2.5, r=0.45, height=2.5)
            c.line((10, 35), (34, 21)); c.line((14, 21), (38, 35))
            c.text("a", (8, 36), height=2.5); c.text("b", (35, 19), height=2.5)
            c.text("c", (12, 19), height=2.5); c.text("d", (40, 36), height=2.5)
        elif i == 3:
            # Col 4: V crossing X, H crossing X (slightly offset)
            c.line((10, 48), (38, 64)); c.line((14, 63), (38, 47))
            c.text("a'", (8, 47), height=2.5); c.text("b'", (40, 65), height=2.5)
            c.text("c'", (12, 64), height=2.5); c.text("d'", (40, 46), height=2.5)
            c.line((10, 35), (36, 20)); c.line((12, 20), (38, 35))
            c.text("a", (8, 36), height=2.5); c.text("b", (37, 19), height=2.5)
            c.text("c", (10, 19), height=2.5); c.text("d", (40, 36), height=2.5)
        else:
            # Col 5: Both vertical
            c.line((18, 47), (18, 64)); c.line((32, 49), (32, 64))
            c.text("a'", (15, 65), height=2.5); c.text("b'", (15, 46), height=2.5)
            c.text("d'", (35, 65), height=2.5); c.text("c'", (35, 48), height=2.5)
            c.line((18, 36), (18, 20)); c.line((32, 36), (32, 20))
            c.text("a", (15, 36), height=2.5); c.text("b", (15, 19), height=2.5)
            c.text("c", (35, 36), height=2.5); c.text("d", (35, 19), height=2.5)
        # Blank underline below each
        c.line((12.0, 9.0), (col_w - 12.0, 9.0), layer=L_THIN)

    # Bottom-Left: Q7 (2 sub-diagrams)
    cell_prompt(msp, cells[1][0], "7. 判别下列各点是否在直线上。", height=2.9)
    c7 = BlankCtx(msp, FRAME_X0, FRAME_Y0)
    # Left diagram
    c7.axis_xo(12.0, 62.0, 44.0)
    c7.line((16, 48), (56, 66)); c7.line((16, 36), (56, 20))
    c7.text("a'", (13.5, 48), height=2.8); c7.text("b'", (58, 67), height=2.8)
    c7.text("a", (13.5, 36), height=2.8); c7.text("b", (58, 19), height=2.8)
    # M above a'b', on ab; N on both
    c7.dot((28, 59), "m'", -2.5, 2.2, r=0.55); c7.dot((28, 31.2), "m", -2.5, -2.6, r=0.55)
    c7.dot((42, 59.7), "n'", 2.5, -2.2, r=0.55); c7.dot((42, 25.6), "n", 2.5, -2.5, r=0.55)
    c7.text("点M", (14, 12), height=2.7, align=TextEntityAlignment.BOTTOM_LEFT)
    c7.line((22, 11.5), (34, 11.5), layer=L_THIN)
    c7.text("直线AB上", (35, 12), height=2.7, align=TextEntityAlignment.BOTTOM_LEFT)
    c7.text("点N", (14, 5.5), height=2.7, align=TextEntityAlignment.BOTTOM_LEFT)
    c7.line((22, 5.0), (34, 5.0), layer=L_THIN)
    c7.text("直线AB上", (35, 5.5), height=2.7, align=TextEntityAlignment.BOTTOM_LEFT)
    # Right diagram (profile vertical line)
    c7.axis_xo(78.0, 120.0, 44.0)
    c7.line((99, 48), (99, 68)); c7.line((99, 38), (99, 18))
    c7.text("b'", (96, 68), height=2.8); c7.text("a'", (96, 47), height=2.8)
    c7.text("a", (96, 38), height=2.8); c7.text("b", (96, 17), height=2.8)
    c7.dot((99, 61), "m'", 3.0, 0.0, r=0.55); c7.dot((99, 32), "m", 3.0, 0.0, r=0.55)
    c7.text("点M", (80, 6.5), height=2.7, align=TextEntityAlignment.BOTTOM_LEFT)
    c7.line((88, 6.0), (100, 6.0), layer=L_THIN)
    c7.text("直线AB上", (101, 6.5), height=2.7, align=TextEntityAlignment.BOTTOM_LEFT)

    # Bottom-Right: Q8 (only X-O + a'b' + ab, NO auxiliary ray/ticks/C)
    cell_prompt(msp, cells[1][1], "8. 在直线AB上求一点C，使AC∶CB＝3∶2。", height=2.9)
    x0, y0, _, _ = cells[1][1]
    c8 = BlankCtx(msp, x0, y0)
    c8.axis_xo(18.0, 108.0, 41.0)
    c8.line((28.0, 47.0), (92.0, 67.0), layer=L_THICK)
    c8.line((28.0, 32.0), (92.0, 14.0), layer=L_THICK)
    c8.text("a'", (25.0, 47.5), height=3.0); c8.text("b'", (95.0, 68.0), height=3.0)
    c8.text("a", (25.0, 32.0), height=3.0); c8.text("b", (95.0, 13.0), height=3.0)

    return doc


# ---------------------------------------------------------------------------
# P15: 2-6 Q1 (2x3 grid, ONLY horizontal divider, 6 plane projection problems)
# ---------------------------------------------------------------------------

def build_blank_p15():
    doc, msp, cells = new_blank_sheet(
        15, "2-6  绘制平面的投影", rows=2, cols=3, custom_dividers=True
    )
    c_all = BlankCtx(msp, 0, 0)
    c_all.line((FRAME_X0, (FRAME_Y0 + FRAME_Y1) / 2.0), (FRAME_X1, (FRAME_Y0 + FRAME_Y1) / 2.0), layer=L_THIN)
    cell_prompt(msp, cells[0][0], "1. 已知各平面的两面投影，试求其第三面投影，并判断其对投影面的相对位置。", height=2.9)

    s = 0.85
    # (1) R1C1: H segment abc + W triangle a''b''c''; V missing
    x0, y0, x1, y1 = cells[0][0]
    c = BlankCtx(msp, x0, y0)
    ox, oy = (x1 - x0) / 2.0 + 3.0, (y1 - y0) / 2.0 + 1.0
    c.axes_3p(ox, oy, 30, 24, 24)
    pts = [("a", 25, 7, 17), ("b", 15, 15, 26), ("c", 6, 23, 6)]
    h_p = [(ox - x * s, oy - y * s) for _, x, y, _ in pts]
    w_p = [(ox + y * s, oy + z * s) for _, _, y, z in pts]
    c.line(h_p[0], h_p[2], layer=L_THICK)
    for (n, _, _, _), hp, wp in zip(pts, h_p, w_p):
        c.text(n, (hp[0] - 2.4, hp[1] - 2.0), height=2.6)
        wx_off = -3.0 if n == "a" else 2.8
        c.text(f"{n}''", (wp[0] + wx_off, wp[1] + 1.4), height=2.6)
    c.poly(w_p, closed=True)
    c.line((25, 5.0), (52, 5.0), layer=L_THIN); c.text("面", (55, 5.5), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    # (2) R1C2: V right triangle a'b'c' + H right triangle abc; W missing
    x0, y0, x1, y1 = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(ox, oy, 30, 24, 24)
    pts = [("a", 25, 7, 7), ("b", 6, 23, 25), ("c", 6, 7, 7)]
    v_p = [(ox - x * s, oy + z * s) for _, x, _, z in pts]
    h_p = [(ox - x * s, oy - y * s) for _, x, y, _ in pts]
    c.poly(v_p, closed=True); c.poly(h_p, closed=True)
    for (n, _, _, _), vp, hp in zip(pts, v_p, h_p):
        c.text(f"{n}'", (vp[0] - 2.5, vp[1] + 2.0), height=2.6)
        c.text(n, (hp[0] - 2.5, hp[1] - 2.2), height=2.6)
    c.line((25, 5.0), (52, 5.0), layer=L_THIN); c.text("面", (55, 5.5), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    # (3) R1C3: V V-notched pentagon + W inclined segment; H missing
    x0, y0, x1, y1 = cells[0][2]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(ox, oy, 30, 24, 24)
    poly_xz = [(26, 6), (6, 6), (6, 24), (16, 15), (26, 24)]
    c.poly([(ox - x * s, oy + z * s) for x, z in poly_xz], closed=True)
    c.line((ox + 7 * s, oy + 6 * s), (ox + 22 * s, oy + 24 * s), layer=L_THICK)
    c.line((25, 5.0), (52, 5.0), layer=L_THIN); c.text("面", (55, 5.5), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    # (4) R2C1: V isosceles trapezoid + W vertical segment; H missing
    x0, y0, x1, y1 = cells[1][0]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(ox, oy, 30, 24, 24)
    c.poly([(ox - 26 * s, oy + 6 * s), (ox - 6 * s, oy + 6 * s), (ox - 10 * s, oy + 22 * s), (ox - 22 * s, oy + 22 * s)], closed=True)
    c.line((ox + 14 * s, oy + 6 * s), (ox + 14 * s, oy + 22 * s), layer=L_THICK)
    c.line((25, 5.0), (52, 5.0), layer=L_THIN); c.text("面", (55, 5.5), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    # (5) R2C2: H 5-pointed star + V horizontal segment; W missing
    x0, y0, x1, y1 = cells[1][1]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(ox, oy, 30, 24, 24)
    cx_s, cy_s, ro, ri = ox - 16.0, oy - 14.0, 9.5, 3.8
    star = [(cx_s + (ro if k % 2 == 0 else ri) * math.cos(math.radians(90 + k * 36)),
             cy_s + (ro if k % 2 == 0 else ri) * math.sin(math.radians(90 + k * 36))) for k in range(10)]
    c.poly(star, closed=True)
    c.line((min(p[0] for p in star), oy + 14 * s), (max(p[0] for p in star), oy + 14 * s), layer=L_THICK)
    c.line((25, 5.0), (52, 5.0), layer=L_THIN); c.text("面", (55, 5.5), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    # (6) R2C3: V triangle a'b'c' + H triangle abc; W missing
    x0, y0, x1, y1 = cells[1][2]
    c = BlankCtx(msp, x0, y0)
    c.axes_3p(ox, oy, 30, 24, 24)
    pts = [("a", 7, 7, 24), ("b", 25, 7, 7), ("c", 15, 23, 11)]
    v_p = [(ox - x * s, oy + z * s) for _, x, _, z in pts]
    h_p = [(ox - x * s, oy - y * s) for _, x, y, _ in pts]
    c.poly(v_p, closed=True); c.poly(h_p, closed=True)
    for (n, _, _, _), vp, hp in zip(pts, v_p, h_p):
        vx_off, vy_off = (2.6, -2.4) if n == "c" else (-2.4, 2.0)
        c.text(f"{n}'", (vp[0] + vx_off, vp[1] + vy_off), height=2.6)
        c.text(n, (hp[0] - 2.4, hp[1] - 2.2), height=2.6)
    c.line((25, 5.0), (52, 5.0), layer=L_THIN); c.text("面", (55, 5.5), height=2.9, align=TextEntityAlignment.BOTTOM_LEFT)

    return doc


# ---------------------------------------------------------------------------
# P16: 2-6 Q2–Q5 (2x2)
# ---------------------------------------------------------------------------

def build_blank_p16():
    doc, msp, cells = new_blank_sheet(16, "2-6  绘制平面的投影", rows=2, cols=2)

    # Q2 (TL): X-O; V triangle a'b'c' + m'n'; H triangle abc ONLY
    cell_prompt(msp, cells[0][0], "2. 直线MN在三角形ABC所决定的平面上，求其俯视图。", height=2.8)
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0, y0)
    c.axis_xo(16.0, 108.0, 41.0)
    av, bv, cv = (26, 47), (60, 69), (94, 52)
    ah, bh, ch = (26, 17), (60, 34), (94, 14)
    c.poly([av, bv, cv], closed=True); c.poly([ah, bh, ch], closed=True)
    for pt, lb, dy in [(av, "a'", 2.4), (bv, "b'", 2.4), (cv, "c'", 2.4), (ah, "a", -2.8), (bh, "b", 2.4), (ch, "c", -2.8)]:
        c.text(lb, (pt[0] - 2.0, pt[1] + dy), height=2.8)
    mv = (av[0] + 0.45 * (bv[0] - av[0]), av[1] + 0.45 * (bv[1] - av[1]))
    nv = (bv[0] + 0.55 * (cv[0] - bv[0]), bv[1] + 0.55 * (cv[1] - bv[1]))
    c.line(mv, nv, layer=L_THICK)
    c.text("m'", (mv[0] - 3.0, mv[1] + 2.2), height=2.8); c.text("n'", (nv[0] + 3.0, nv[1] + 2.2), height=2.8)

    # Q3 (TR): Axes + ALL 3 triangle projections + ONLY k' inside a'b'c'
    cell_prompt(msp, cells[0][1], "3. 已知点K在三角形ABC平面上，完成其三面投影。", height=2.8)
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    ox, oy = 62.0, 40.0
    c.axes_3p(ox, oy, 38, 28, 28)
    s = 0.92
    pts = [("a", 27, 8, 25), ("b", 17, 23, 6), ("c", 6, 12, 17)]
    vp = [(ox - x * s, oy + z * s) for _, x, _, z in pts]
    hp = [(ox - x * s, oy - y * s) for _, x, y, _ in pts]
    wp = [(ox + y * s, oy + z * s) for _, _, y, z in pts]
    c.poly(vp, closed=True); c.poly(hp, closed=True); c.poly(wp, closed=True)
    for (n, _, _, _), v, h, w in zip(pts, vp, hp, wp):
        vx_o = 3.0 if n == "c" else -2.6
        hx_o = 3.0 if n == "c" else -2.6
        c.text(f"{n}'", (v[0] + vx_o, v[1] + 1.8), height=2.6)
        c.text(n, (h[0] + hx_o, h[1] - 2.4), height=2.6)
        c.text(f"{n}''", (w[0] + 3.2, w[1] + 1.8), height=2.6)
    kx = 0.35 * 27 + 0.35 * 17 + 0.30 * 6
    kz = 0.35 * 25 + 0.35 * 6 + 0.30 * 17
    c.dot((ox - kx * s, oy + kz * s), "k'", 2.8, 1.8, r=0.6)

    # Q4 (BL): L-footprint sloped-front block 3-views (P labeled ONLY) + isometric (P,Q,R,S) + table (P pre-filled 水平面)
    cell_prompt(msp, cells[1][0], "4. 标出立体图上各平面的三面投影，并判断其空间位置。", height=2.7)
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 12.0, y0 + 29.0)
    L, H, W, gap = 25.0, 16.0, 15.0, 5.5
    fy, lx = W + gap, L + gap
    # Front view
    c.rect(0, fy, L, H); c.line((13, fy), (13, fy + H))
    c.text("p'", (6.5, fy + H + 2.2), height=2.8)
    # Top view (L-shaped footprint)
    c.poly([(0, 0), (13, 0), (13, 8), (L, 8), (L, W), (0, W)], closed=True)
    c.line((13, 8), (13, W))
    c.text("p", (6.5, 8.0), height=2.8)
    # Left view (right-trapezoid with sloped front)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + 8), (lx + 8, fy + H), (lx, fy + H)], closed=True)
    c.line((lx + 8, fy), (lx + 8, fy + H))
    c.text("p''", (lx + 4.0, fy + H + 2.2), height=2.8)
    # Isometric bottom-left (P, Q, R, S)
    c0 = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c0, 22.0, 10.0, scale=0.72, mode="front_left")
    iso.poly3([(0, 0, 0), (13, 0, 0), (13, 0, H), (0, 0, H)], closed=True)
    iso.seg((0, 0, H), (0, W, H)); iso.seg((13, 0, H), (13, W, H)); iso.seg((0, W, H), (L, W, H))
    iso.poly3([(13, 0, 0), (13, 8, 0), (L, 8, 0), (L, 8, 8), (13, 8, 8)], closed=False)
    iso.poly3([(13, 8, 8), (L, 8, 8), (L, W, H), (13, W, H)], closed=True)
    iso.seg((L, 8, 0), (L, W, 0)); iso.seg((L, W, 0), (L, W, H))
    iso.text3("P", (6.5, 8.0, H), height=2.8)
    iso.text3("Q", (6.5, 0.0, 8.5), height=2.8)
    iso.text3("R", (19.5, 11.5, 12.5), height=2.8)
    iso.text3("S", (19.5, 8.0, 4.0), height=2.8)
    # Table on right
    c0.table(
        82.0, 14.0,
        [14.0, 24.0],
        [7.0, 6.5, 6.5, 6.5, 6.5],
        [
            ["平面", "空间位置"],
            ["P", "水平面"],
            ["Q", ""],
            ["R", ""],
            ["S", ""],
        ],
        text_h=2.5,
    )

    # Q5 (BR): 3-step staircase block (A labeled ONLY) + isometric (A,B,C) + 2-level merged-header table
    cell_prompt(msp, cells[1][1], "5. 标出立体图上各平面的三面投影，判断其空间位置和投影特征。", height=2.6)
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 10.0, y0 + 36.0)
    L, H, W, gap = 23.0, 14.0, 13.0, 4.5
    fy, lx = W + gap, L + gap
    # Front (3 steps)
    c.poly([(0, fy), (L, fy), (L, fy + 5), (16, fy + 5), (16, fy + 10), (8, fy + 10), (8, fy + H), (0, fy + H)], closed=True)
    c.text("a'", (4.0, fy + H + 2.0), height=2.6)
    # Top
    c.rect(0, 0, L, W); c.line((8, 0), (8, W)); c.line((16, 0), (16, W))
    c.text("a", (4.0, W / 2.0), height=2.6)
    # Left
    c.rect(lx, fy, W, H); c.line((lx, fy + 5), (lx + W, fy + 5)); c.line((lx, fy + 10), (lx + W, fy + 10))
    c.text("a''", (lx + W / 2.0, fy + H + 2.0), height=2.6)
    # Isometric top-right (A, B, C)
    c0 = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c0, 82.0, 44.0, scale=0.72, mode="front_right")
    iso.poly3([(0, 0, 0), (L, 0, 0), (L, 0, 5), (16, 0, 5), (16, 0, 10), (8, 0, 10), (8, 0, H), (0, 0, H)], closed=True)
    iso.seg((0, 0, 0), (0, W, 0)); iso.seg((0, W, 0), (0, W, H)); iso.seg((0, 0, H), (0, W, H))
    iso.seg((0, W, H), (8, W, H)); iso.seg((8, 0, H), (8, W, H))
    iso.seg((8, W, H), (8, W, 10)); iso.seg((8, W, 10), (16, W, 10)); iso.seg((16, 0, 10), (16, W, 10))
    iso.seg((16, W, 10), (16, W, 5)); iso.seg((16, W, 5), (L, W, 5)); iso.seg((L, 0, 5), (L, W, 5))
    iso.text3("A", (4, 8, H), height=2.6, dx=1.0, dy=1.5)
    iso.text3("B", (0, 7, 7), height=2.6)
    iso.text3("C", (12, 0, 3), height=2.6)
    # 2-level merged-header table at bottom (Row A pre-filled per audit!)
    tx0, ty0 = 6.0, 5.0
    cw = [10.0, 16.0, 33.0, 33.0, 22.0]
    rh = [5.5, 5.5, 6.2, 6.2, 6.2]  # top->bottom: Header1, Header2, A, B, C
    xs = [tx0]
    for w_i in cw:
        xs.append(xs[-1] + w_i)
    tot_h = sum(rh)
    ys = [ty0 + tot_h]
    for h_i in rh:
        ys.append(ys[-1] - h_i)
    # Outer & horizontal lines (skip ys[1] across cols 0 and 1 because they rowspan 2!)
    c0.line((xs[0], ys[0]), (xs[-1], ys[0]), layer=L_THIN)
    c0.line((xs[2], ys[1]), (xs[-1], ys[1]), layer=L_THIN)
    for r_i in (2, 3, 4, 5):
        c0.line((xs[0], ys[r_i]), (xs[-1], ys[r_i]), layer=L_THIN)
    # Vertical lines (cols 3 & 4 start at ys[1] because col 2..4 merged in header row 1!)
    for c_i in (0, 1, 2, 5):
        c0.line((xs[c_i], ys[-1]), (xs[c_i], ys[0]), layer=L_THIN)
    for c_i in (3, 4):
        c0.line((xs[c_i], ys[-1]), (xs[c_i], ys[1]), layer=L_THIN)
    # Header labels
    c0.text("平面", ((xs[0] + xs[1]) / 2, (ys[0] + ys[2]) / 2), height=2.2)
    c0.text("空间位置", ((xs[1] + xs[2]) / 2, (ys[0] + ys[2]) / 2), height=2.2)
    c0.text("投影特征", ((xs[2] + xs[5]) / 2, (ys[0] + ys[1]) / 2), height=2.2)
    for c_i, lbl in [(2, "主视图"), (3, "左视图"), (4, "俯视图")]:
        c0.text(lbl, ((xs[c_i] + xs[c_i + 1]) / 2, (ys[1] + ys[2]) / 2), height=2.1)
    # Data rows A (pre-filled), B, C
    rows_q5 = [
        ["A", "水平面", "积聚成平行于X轴的直线", "积聚成平行于Y轴的直线", "反应真实性"],
        ["B", "", "", "", ""],
        ["C", "", "", "", ""],
    ]
    for r_idx, row in enumerate(rows_q5):
        ym_r = (ys[2 + r_idx] + ys[3 + r_idx]) / 2.0
        for c_i, val in enumerate(row):
            if val:
                c0.text(val, ((xs[c_i] + xs[c_i + 1]) / 2.0, ym_r), height=2.0)

    return doc


# ---------------------------------------------------------------------------
# P17: 2-6 Q6–Q9 (2x2 — X-O axis only, NO connectors, NO answer lines/diagonals)
# ---------------------------------------------------------------------------

def build_blank_p17():
    doc, msp, cells = new_blank_sheet(17, "2-6  绘制平面的投影", rows=2, cols=2)

    # Q6 (TL): Triangle a'b'c' & abc ONLY (prompt wrapped cleanly into 2 lines)
    cell_prompt(msp, cells[0][0], "6. 在三角形ABC上作一条距离H面18mm的水平线EF和一条距离", height=2.55)
    cell_prompt(msp, cells[0][0], "    V面19mm的正平线MN。", dy=-7.6, height=2.55)
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0, y0)
    c.axis_xo(18.0, 108.0, 40.0)
    av, bv, cv = (32, 45), (66, 68), (94, 52)
    ah, bh, ch = (32, 26), (66, 10), (94, 34)
    c.poly([av, bv, cv], closed=True); c.poly([ah, bh, ch], closed=True)
    for pt, lb, dx, dy in [(av, "a'", -3, 1.5), (bv, "b'", 0, 2.5), (cv, "c'", 3, 1.0), (ah, "a", -3, -1.5), (bh, "b", 0, -2.8), (ch, "c", 3, 1.0)]:
        c.text(lb, (pt[0] + dx, pt[1] + dy), height=2.8)

    # Q7 (TR): Triangle e'f'g' + interior a'b'; triangle efg ONLY (no ab, no 1,2)
    cell_prompt(msp, cells[0][1], "7. 已知直线AB在三角形EFG上，试求AB的水平投影。", height=2.8)
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    c.axis_xo(18.0, 108.0, 40.0)
    gv, fv, ev = (30, 47), (96, 47), (62, 68)
    gh, fh, eh = (30, 32), (96, 32), (62, 11)
    c.poly([gv, fv, ev], closed=True); c.poly([gh, fh, eh], closed=True)
    for pt, lb, dx, dy in [(gv, "g'", -3, 0), (fv, "f'", 3, 0), (ev, "e'", 0, 2.5), (gh, "g", -3, 0), (fh, "f", 3, 0), (eh, "e", 0, -2.8)]:
        c.text(lb, (pt[0] + dx, pt[1] + dy), height=2.8)
    # Interior segment a'b' strictly inside triangle e'f'g'
    av, bv = (49, 53), (71, 58)
    c.line(av, bv, layer=L_THICK)
    c.text("a'", (av[0] - 2.8, av[1] + 1.2), height=2.7); c.text("b'", (bv[0] - 1.0, bv[1] - 2.6), height=2.7)

    # Q8 (BL): Rect d'e'f'g' + interior triangle a'b'c'; rect defg ONLY (no abc, no diagonals)
    cell_prompt(msp, cells[1][0], "8. 已知三角形ABC在矩形DEFG上，试求ABC的水平投影。", height=2.8)
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0, y0)
    c.axis_xo(18.0, 108.0, 40.0)
    dv, ev, fv, gv = (34, 67), (92, 67), (92, 46), (34, 46)
    gh, fh, eh, dh = (34, 33), (92, 33), (92, 12), (34, 12)
    c.poly([dv, ev, fv, gv], closed=True); c.poly([gh, fh, eh, dh], closed=True)
    for pt, lb, dx, dy in [(dv, "d'", -3, 1.5), (ev, "e'", 3, 1.5), (fv, "f'", 3, -1.5), (gv, "g'", -3, -1.5),
                           (gh, "g", -3, 1.5), (fh, "f", 3, 1.5), (eh, "e", 3, -1.5), (dh, "d", -3, -1.5)]:
        c.text(lb, (pt[0] + dx, pt[1] + dy), height=2.7)
    av, bv, cv = (47, 51), (63, 63), (79, 51)
    c.poly([av, bv, cv], closed=True)
    c.text("a'", (av[0] - 2.8, av[1] - 0.5), height=2.6); c.text("b'", (bv[0], bv[1] + 2.4), height=2.6); c.text("c'", (cv[0] + 2.8, cv[1] - 0.5), height=2.6)

    # Q9 (BR): V = ONLY 2-segment polyline d'-a'-b'; H = complete quad abcd (matching audit!)
    cell_prompt(msp, cells[1][1], "9. 根据已知投影，完成四边形ABCD的正面投影。", height=2.8)
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0, y0)
    c.axis_xo(18.0, 108.0, 41.0)
    dv, av, bv = (43, 67), (34, 56), (72, 46)
    ah, bh, ch, dh = (34, 28), (72, 34), (92, 11), (43, 16)
    c.poly([dv, av, bv], closed=False)  # OPEN 2-segment polyline only!
    c.poly([ah, bh, ch, dh], closed=True)
    for pt, lb, dx, dy in [(dv, "d'", 0, 2.6), (av, "a'", -3.0, 0), (bv, "b'", 2.8, 1.2),
                           (ah, "a", -3.0, 0.5), (bh, "b", 1.5, 2.4), (ch, "c", 2.8, -1.0), (dh, "d", -2.8, -2.0)]:
        c.text(lb, (pt[0] + dx, pt[1] + dy), height=2.8)

    return doc


PAGES_P07_P17 = [
    (7, "2-1 根据例题完成题目", build_blank_p07),
    (8, "2-2 根据立体图补绘三视图中所缺图线", build_blank_p08),
    (9, "2-3 根据立体图绘制三视图", build_blank_p09),
    (10, "2-4 绘制点的投影 (1-4)", build_blank_p10),
    (11, "2-4 绘制点的投影 (5-8)", build_blank_p11),
    (12, "2-5 绘制直线的投影 (1-4)", build_blank_p12),
    (13, "2-5 绘制直线的投影 (5)", build_blank_p13),
    (14, "2-5 绘制直线的投影 (6-8)", build_blank_p14),
    (15, "2-6 绘制平面的投影 (1)", build_blank_p15),
    (16, "2-6 绘制平面的投影 (2-5)", build_blank_p16),
    (17, "2-6 绘制平面的投影 (6-9)", build_blank_p17),
]
