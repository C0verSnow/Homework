"""Pure CAD (ezdxf) blank workbook sheets: P18–P27 (10 pages).

Covers:
- P18: 2-7 补绘平面体的三视图
- P19: 2-8 补绘平面体的第三面投影
- P20: 2-9 补绘曲面体的三视图
- P21: 2-10 补绘曲面体的第三面投影
- P22: 2-11 补绘平面体的第三面投影，并补绘立体表面上点的投影
- P23: 2-12 补绘曲面体的第三面投影，并补绘立体表面上点的投影
- P24: 2-13 绘制立体的表面交线1 (Q1–Q4)
- P25: 2-13 绘制立体的表面交线1 (Q5–Q8)
- P26: 2-14 绘制立体的表面交线2 (Q1–Q4)
- P27: 2-14 绘制立体的表面交线2 (Q5–Q8)
"""

from __future__ import annotations

import math

from cad_wb_engine import (
    L_CENTER,
    L_HIDDEN,
    L_PHANTOM,
    L_THICK,
    L_THIN,
    BlankCtx,
    cell_prompt,
    new_blank_sheet,
)


def _plain_cross(c: BlankCtx, ox: float, oy: float, lx: float = 42.0, rx: float = 42.0, up: float = 30.0, dn: float = 30.0):
    """Plain thin perpendicular projection cross (no labels, no 45-deg line, matching P18/P20)."""
    c.line((ox - lx, oy), (ox + rx, oy), layer=L_THIN)
    c.line((ox, oy - dn), (ox, oy + up), layer=L_THIN)


# ---------------------------------------------------------------------------
# P18: 2-7 补绘平面体的三视图 (2x2)
# ---------------------------------------------------------------------------

def build_blank_p18():
    doc, msp, cells = new_blank_sheet(18, "2-7  补绘平面体的三视图", rows=2, cols=2)

    # Q1: W only (regular pentagon, single apex up, upper-right quadrant)
    cell_prompt(msp, cells[0][0], "1. 两底面距离为28mm的五棱柱。")
    x0, y0, x1, y1 = cells[0][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 2.0)
    _plain_cross(c, 0, 0, lx=46, rx=40, up=31, dn=31)
    # Regular pentagon in upper-right quadrant
    W, H = 22.0, 21.0
    lx, fy = 10.0, 5.5
    h_sh = 0.618 * H
    bw = 0.618 * W
    b_off = (W - bw) / 2.0
    c.poly([(lx + b_off, fy), (lx + W - b_off, fy), (lx + W, fy + h_sh), (lx + W / 2.0, fy + H), (lx, fy + h_sh)], closed=True)

    # Q2: V only (C-channel opening right, upper-left quadrant)
    cell_prompt(msp, cells[0][1], "2. 两底面距离为20mm的直棱柱。")
    x0, y0, x1, y1 = cells[0][1]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 2.0)
    _plain_cross(c, 0, 0, lx=46, rx=40, up=31, dn=31)
    L, H = 28.0, 22.0
    fx, fy = -38.0, 5.0
    tw, tf = 0.35 * L, 0.275 * H
    c.poly([
        (fx, fy), (fx + L, fy), (fx + L, fy + tf), (fx + tw, fy + tf),
        (fx + tw, fy + H - tf), (fx + L, fy + H - tf), (fx + L, fy + H), (fx, fy + H),
    ], closed=True)

    # Q3: H only (square frustum left + triangular prism pointing right, lower-left quadrant)
    cell_prompt(msp, cells[1][0], "3. 高度均为20mm的四棱台和三棱柱。")
    x0, y0, x1, y1 = cells[1][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 2.0)
    _plain_cross(c, 0, 0, lx=48, rx=38, up=31, dn=31)
    L1, L2, W = 20.0, 15.0, 20.0
    ins = 5.0
    hx, hy = -42.0, -25.0
    c.rect(hx, hy, L1, W)
    c.rect(hx + ins, hy + ins, L1 - 2 * ins, W - 2 * ins)
    for p1, p2 in [
        ((hx, hy), (hx + ins, hy + ins)),
        ((hx + L1, hy), (hx + L1 - ins, hy + ins)),
        ((hx + L1, hy + W), (hx + L1 - ins, hy + W - ins)),
        ((hx, hy + W), (hx + ins, hy + W - ins)),
    ]:
        c.line(p1, p2)
    c.poly([(hx + L1, hy), (hx + L1 + L2, hy + W / 2.0), (hx + L1, hy + W)], closed=False)

    # Q4: H only (front-left prism rect + right 45-deg square pyramid diamond)
    cell_prompt(msp, cells[1][1], "4. 高度为20mm的四棱锥和底面三角形高15mm的三棱柱。")
    x0, y0, x1, y1 = cells[1][1]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 2.0)
    _plain_cross(c, 0, 0, lx=48, rx=38, up=31, dn=31)
    L1, L2, W = 15.0, 22.0, 22.0
    hx, hy = -43.0, -26.5
    c.rect(hx, hy, L1, W / 2.0)
    c.line((hx + L1 / 2.0, hy), (hx + L1 / 2.0, hy + W / 2.0))
    px = hx + L1 + L2 / 2.0
    c.poly([(hx + L1, hy + W / 2.0), (px, hy), (hx + L1 + L2, hy + W / 2.0), (px, hy + W)], closed=True)
    c.line((hx + L1, hy + W / 2.0), (hx + L1 + L2, hy + W / 2.0))
    c.line((px, hy), (px, hy + W))

    return doc


# ---------------------------------------------------------------------------
# P19: 2-8 补绘平面体的第三面投影 (2x3)
# ---------------------------------------------------------------------------

def build_blank_p19():
    doc, msp, cells = new_blank_sheet(19, "2-8  补绘平面体的第三面投影", rows=2, cols=3)
    L, H, W, gap = 26.0, 24.0, 20.0, 10.0

    # Q1: V + H given; W blank (T-prism)
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 16.0, y0 + 12.0)
    fy = W + gap
    c.rect(0, fy, L, H); c.line((L / 3, fy), (L / 3, fy + H)); c.line((2 * L / 3, fy), (2 * L / 3, fy + H))
    c.poly([(0, W), (L, W), (L, W - 8.5), (2 * L / 3, W - 8.5), (2 * L / 3, 0), (L / 3, 0), (L / 3, W - 8.5), (0, W - 8.5)], closed=True)

    # Q2: V + H given; W blank (vertical-back frustum)
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 16.0, y0 + 12.0)
    c.poly([(0, fy), (L, fy), (L - 6.0, fy + H), (6.0, fy + H)], closed=True)
    c.rect(0, 0, L, W); c.rect(6.0, W - 10.0, L - 12.0, 10.0)
    c.line((0, 0), (6.0, W - 10.0)); c.line((L, 0), (L - 6.0, W - 10.0))

    # Q3: V + H given; W blank (ridge frustum)
    cell_prompt(msp, cells[0][2], "3.")
    x0, y0, _, _ = cells[0][2]
    c = BlankCtx(msp, x0 + 16.0, y0 + 12.0)
    c.poly([(0, fy), (L, fy), (L - 6.0, fy + H), (6.0, fy + H)], closed=True)
    c.rect(0, 0, L, W); c.line((6.0, W / 2), (L - 6.0, W / 2))
    for p1, p2 in [((0, 0), (6.0, W / 2)), ((0, W), (6.0, W / 2)), ((L, 0), (L - 6.0, W / 2)), ((L, W), (L - 6.0, W / 2))]:
        c.line(p1, p2)

    # Q4: V + W given; H blank (Z-prism; W upper inner solid, lower inner hidden!)
    cell_prompt(msp, cells[1][0], "4.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 14.0, y0 + 12.0)
    lx = L + gap
    c.poly([(0, fy + H), (17.5, fy + H), (17.5, fy + 8.5), (L, fy + 8.5), (L, fy), (8.5, fy), (8.5, fy + H - 8.5), (0, fy + H - 8.5)], closed=True)
    c.rect(lx, fy, W, H)
    c.line((lx, fy + H - 8.5), (lx + W, fy + H - 8.5), layer=L_THICK)
    c.line((lx, fy + 8.5), (lx + W, fy + 8.5), layer=L_HIDDEN)

    # Q5: V + W given; H blank (dovetail boss on base)
    cell_prompt(msp, cells[1][1], "5.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 14.0, y0 + 12.0)
    c.poly([(0, fy), (L, fy), (L, fy + 8.5), (18.5, fy + 8.5), (22.5, fy + H), (3.5, fy + H), (7.5, fy + 8.5), (0, fy + 8.5)], closed=True)
    c.rect(lx, fy, W, H)
    c.line((lx, fy + 8.5), (lx + W, fy + 8.5))

    # Q6: V + H given; W blank (point-up/point-down regular hex pyramid with 1 center ridge in V!)
    cell_prompt(msp, cells[1][2], "6.")
    x0, y0, _, _ = cells[1][2]
    c = BlankCtx(msp, x0 + 18.0, y0 + 10.0)
    R = 13.0
    L6, W6 = math.sqrt(3) * R, 2.0 * R
    fy6 = W6 + 8.0
    c.poly([(0, fy6), (L6, fy6), (L6 / 2.0, fy6 + H)], closed=True)
    c.line((L6 / 2.0, fy6), (L6 / 2.0, fy6 + H))
    # Point-up/point-down hexagon (vertices at 90, 150, 210, 270, 330, 30 deg)
    hpts = [(L6 / 2.0 + R * math.cos(math.radians(90 + k * 60)), R + R * math.sin(math.radians(90 + k * 60))) for k in range(6)]
    c.poly(hpts, closed=True)
    for p in hpts:
        c.line((L6 / 2.0, R), p)

    return doc


# ---------------------------------------------------------------------------
# P20: 2-9 补绘曲面体的三视图 (2x2)
# ---------------------------------------------------------------------------

def build_blank_p20():
    doc, msp, cells = new_blank_sheet(20, "2-9  补绘曲面体的三视图", rows=2, cols=2)

    # Q1: H only (circle + center crosshairs, lower-left)
    cell_prompt(msp, cells[0][0], "1. 高度为20mm的圆锥。")
    x0, y0, x1, y1 = cells[0][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 2.0)
    _plain_cross(c, 0, 0, lx=46, rx=40, up=31, dn=31)
    R = 11.5
    c.circle((-24.0, -16.5), R)
    c.center_cross((-24.0, -16.5), R, ext=2.5)

    # Q2: W only (2 concentric circles + crosshairs, upper-right)
    cell_prompt(msp, cells[0][1], "2. 两底面距离为20mm的圆筒。")
    x0, y0, x1, y1 = cells[0][1]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 2.0)
    _plain_cross(c, 0, 0, lx=46, rx=40, up=31, dn=31)
    c.circle((20.0, 16.5), 11.5)
    c.circle((20.0, 16.5), 6.2)
    c.center_cross((20.0, 16.5), 11.5, ext=2.5)

    # Q3: V only (2 concentric circles + crosshairs, upper-left)
    cell_prompt(msp, cells[1][0], "3. 两底面距离为20mm的圆台。")
    x0, y0, x1, y1 = cells[1][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 2.0)
    _plain_cross(c, 0, 0, lx=46, rx=40, up=31, dn=31)
    c.circle((-24.0, 16.5), 12.0)
    c.circle((-24.0, 16.5), 6.5)
    c.center_cross((-24.0, 16.5), 12.0, ext=2.5)

    # Q4: V + H BOTH given; W only blank (hemisphere + cylinder)
    cell_prompt(msp, cells[1][1], "4. 半球体与圆柱叠加。")
    x0, y0, x1, y1 = cells[1][1]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 2.0)
    _plain_cross(c, 0, 0, lx=46, rx=40, up=31, dn=31)
    R, r_cyl, lc = 11.5, 5.8, 10.0
    xc = -24.0
    # V: 2 concentric circles
    c.circle((xc, 16.5), R)
    c.circle((xc, 16.5), r_cyl)
    c.center_cross((xc, 16.5), R, ext=2.5)
    # H: rear semicircle + front cylinder rect
    y_split = -16.5
    c.arc((xc, y_split), R, 0.0, 180.0)
    c.line((xc - R, y_split), (xc + R, y_split))
    c.poly([(xc - r_cyl, y_split), (xc - r_cyl, y_split - lc), (xc + r_cyl, y_split - lc), (xc + r_cyl, y_split)], closed=False)
    c.line((xc, y_split - lc - 2.5), (xc, y_split + R + 2.5), layer=L_CENTER)

    return doc


# ---------------------------------------------------------------------------
# P21: 2-10 补绘曲面体的第三面投影 (2x3)
# ---------------------------------------------------------------------------

def build_blank_p21():
    doc, msp, cells = new_blank_sheet(21, "2-10  补绘曲面体的第三面投影", rows=2, cols=3)

    # Q1: V + W given; H blank (horizontal frustum)
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 11.0, y0 + 14.0)
    L, D, d_sm, gap = 26.0, 22.0, 11.5, 9.0
    off = (D - d_sm) / 2.0
    fy, lx = D + gap, L + gap
    c.poly([(0, fy + off), (L, fy), (L, fy + D), (0, fy + D - off)], closed=True)
    c.line((-2.5, fy + D / 2), (L + 2.5, fy + D / 2), layer=L_CENTER)
    c.circle((lx + D / 2, fy + D / 2), D / 2); c.circle((lx + D / 2, fy + D / 2), d_sm / 2)
    c.center_cross((lx + D / 2, fy + D / 2), D / 2, ext=2.0)

    # Q2: V + W given; H blank (upper hemisphere)
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 14.0, y0 + 22.0)
    R, gap = 12.0, 10.0
    D = 2 * R
    fy, lx = D + 4.0, D + gap
    c.arc((R, fy), R, 0, 180); c.line((0, fy), (D, fy)); c.line((R, fy - 2.0), (R, fy + R + 2.5), layer=L_CENTER)
    c.arc((lx + R, fy), R, 0, 180); c.line((lx, fy), (lx + D, fy)); c.line((lx + R, fy - 2.0), (lx + R, fy + R + 2.5), layer=L_CENTER)

    # Q3: V + H given; W blank (quarter cone)
    cell_prompt(msp, cells[0][2], "3.")
    x0, y0, _, _ = cells[0][2]
    c = BlankCtx(msp, x0 + 18.0, y0 + 12.0)
    R, H, gap = 18.0, 24.0, 10.0
    fy = R + gap
    c.poly([(0, fy), (R, fy), (R, fy + H)], closed=True)
    c.arc((R, R), R, 180.0, 270.0); c.line((0, R), (R, R)); c.line((R, 0), (R, R))

    # Q4: V + H given; W blank (short cylinder + frustum)
    cell_prompt(msp, cells[1][0], "4.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 16.0, y0 + 10.0)
    D, d_t, h1, H, gap = 24.0, 12.0, 8.0, 25.0, 9.0
    off = (D - d_t) / 2.0
    fy = D + gap
    c.poly([(0, fy), (D, fy), (D, fy + h1), (D - off, fy + H), (off, fy + H), (0, fy + h1)], closed=True)
    c.line((0, fy + h1), (D, fy + h1))
    c.line((D / 2, fy - 2.5), (D / 2, fy + H + 2.5), layer=L_CENTER)
    c.circle((D / 2, D / 2), D / 2); c.circle((D / 2, D / 2), d_t / 2); c.center_cross((D / 2, D / 2), D / 2, ext=2.0)

    # Q5: V + H given; W blank (frustum + upper hemisphere)
    cell_prompt(msp, cells[1][1], "5.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 16.0, y0 + 10.0)
    D, d_m, h1, gap = 24.0, 15.0, 15.0, 9.0
    H = h1 + d_m / 2.0
    off = (D - d_m) / 2.0
    fy = D + gap
    c.poly([(0, fy), (D, fy), (D - off, fy + h1), (off, fy + h1)], closed=True)
    c.arc((D / 2, fy + h1), d_m / 2, 0, 180)
    c.line((D / 2, fy - 2.5), (D / 2, fy + H + 2.5), layer=L_CENTER)
    c.circle((D / 2, D / 2), D / 2); c.circle((D / 2, D / 2), d_m / 2); c.center_cross((D / 2, D / 2), D / 2, ext=2.0)

    # Q6: V + H given; W blank (short cylinder + tangent dome cylinder, no seam at dome)
    cell_prompt(msp, cells[1][2], "6.")
    x0, y0, _, _ = cells[1][2]
    c = BlankCtx(msp, x0 + 16.0, y0 + 10.0)
    D, d_m, h1, h2, gap = 24.0, 13.5, 8.0, 17.5, 9.0
    H = h2 + d_m / 2.0
    off = (D - d_m) / 2.0
    fy = D + gap
    c.rect(0, fy, D, h1)
    c.line((off, fy + h1), (off, fy + h2))
    c.line((D - off, fy + h1), (D - off, fy + h2))
    c.arc((D / 2, fy + h2), d_m / 2, 0, 180)
    c.line((D / 2, fy - 2.5), (D / 2, fy + H + 2.5), layer=L_CENTER)
    c.circle((D / 2, D / 2), D / 2); c.circle((D / 2, D / 2), d_m / 2); c.center_cross((D / 2, D / 2), D / 2, ext=2.0)

    return doc


# ---------------------------------------------------------------------------
# P22: 2-11 补绘平面体的第三面投影，并补绘立体表面上点的投影 (2x2)
# ---------------------------------------------------------------------------

def build_blank_p22():
    doc, msp, cells = new_blank_sheet(22, "2-11  补绘平面体的第三面投影，并补绘立体表面上点的投影", rows=2, cols=2)

    # Q1: V + H given; W blank (Trapezoidal prism + c' in V, a & b in H)
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 11.0)
    L, H, W, gap = 40.0, 25.0, 22.0, 11.0
    fy = W + gap
    c.poly([(0, fy), (L, fy), (L - 8.5, fy + H), (9.5, fy + H)], closed=True)
    c.rect(0, 0, L, W); c.line((9.5, 0), (9.5, W)); c.line((L - 8.5, 0), (L - 8.5, W))
    c.dot((28.0, fy + 9.0), "c'", dx=-3.2, dy=1.5)
    c.dot((5.5, 6.0), "a", dx=-3.2, dy=0.5)
    c.dot((21.0, 15.0), "b", dx=-3.2, dy=0.5)

    # Q2: V + H given; W blank (Regular hex prism + a', b', (c') in V, d in H)
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    R, H, gap = 15.0, 27.0, 10.0
    L, W = 2 * R, math.sqrt(3) * R
    fy = W + gap
    c.rect(0, fy, L, H); c.line((R / 2, fy), (R / 2, fy + H)); c.line((1.5 * R, fy), (1.5 * R, fy + H))
    c.line((R, fy - 2.5), (R, fy + H + 2.5), layer=L_CENTER)
    hpts = [(R + R * math.cos(math.radians(k * 60)), W / 2 + R * math.sin(math.radians(k * 60))) for k in range(6)]
    c.poly(hpts, closed=True)
    c.center_cross((R, W / 2), R, W / 2, ext=2.0)
    c.dot((0.0, fy + 10.0), "a'", dx=-3.4, dy=0.5)
    c.dot((11.5, fy + 16.5), "b'", dx=-3.2, dy=1.2)
    c.dot((26.0, fy + 20.0), "(c')", dx=0.0, dy=3.4)
    c.dot((7.0, W * 0.65), "d", dx=3.2, dy=0.5)

    # Q3: V + H given; W blank (Regular pentagonal pyramid + a', b' in V, c, d in H)
    cell_prompt(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 9.0)
    R, H, gap = 15.5, 29.0, 9.0
    raw = [(R * math.cos(math.radians(90 + k * 72)), R * math.sin(math.radians(90 + k * 72))) for k in range(5)]
    min_x, max_x = min(p[0] for p in raw), max(p[0] for p in raw)
    min_y, max_y = min(p[1] for p in raw), max(p[1] for p in raw)
    L, W = max_x - min_x, max_y - min_y
    pts_h = [(p[0] - min_x, p[1] - min_y) for p in raw]
    cx_p, cy_p = -min_x, -min_y
    fy = W + gap
    c.poly(pts_h, closed=True)
    for p in pts_h:
        c.line((cx_p, cy_p), p)
    c.poly([(0, fy), (L, fy), (cx_p, fy + H)], closed=True)
    c.line((pts_h[2][0], fy), (cx_p, fy + H), layer=L_THICK)
    c.line((pts_h[3][0], fy), (cx_p, fy + H), layer=L_THICK)
    c.line((cx_p, fy), (cx_p, fy + H), layer=L_HIDDEN)
    # Exact given points: a' (mid front face), b' (right outline), c (lower-left face), d (rear vertical ridge)
    c.dot((cx_p + 2.5, fy + 10.0), "a'", dx=-2.2, dy=2.8)
    t_b = 0.52
    pb = (cx_p + (1 - t_b) * (L - cx_p), fy + t_b * H)
    c.dot(pb, "b'", dx=3.2, dy=1.2)
    c.dot((6.0, 10.0), "c", dx=-2.8, dy=1.2)
    c.dot((cx_p, cy_p + 0.55 * (W - cy_p)), "d", dx=-3.2, dy=0.5)

    # Q4: V + H given; W blank (45-deg square frustum + a', (b') in V, c in H)
    cell_prompt(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 9.0)
    D, d_t, H, gap = 30.0, 14.0, 27.0, 9.0
    off = (D - d_t) / 2.0
    fy = D + gap
    c.poly([(0, fy), (D, fy), (D - off, fy + H), (off, fy + H)], closed=True)
    c.line((D / 2, fy), (D / 2, fy + H))
    c.poly([(0, D / 2), (D / 2, 0), (D, D / 2), (D / 2, D)], closed=True)
    c.poly([(off, D / 2), (D / 2, off), (D - off, D / 2), (D / 2, D - off)], closed=True)
    c.line((0, D / 2), (off, D / 2)); c.line((D, D / 2), (D - off, D / 2))
    c.line((D / 2, 0), (D / 2, off)); c.line((D / 2, D), (D / 2, D - off))
    c.dot((D / 2, fy + 10.0), "a'", dx=-3.4, dy=0.5)
    c.dot((D / 2 + 5.5, fy + 18.0), "(b')", dx=-0.5, dy=3.4)
    c.dot((9.0, 11.0), "c", dx=-3.2, dy=0.5)

    return doc


# ---------------------------------------------------------------------------
# P23: 2-12 补绘曲面体的第三面投影，并补绘立体表面上点的投影 (2x2)
# ---------------------------------------------------------------------------

def build_blank_p23():
    doc, msp, cells = new_blank_sheet(23, "2-12  补绘曲面体的第三面投影，并补绘立体表面上点的投影", rows=2, cols=2)

    # Q1: V + H given; W blank (vertical cylinder + a', b', c' in V, (d) in H)
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 26.0, y0 + 10.0)
    R, H, gap = 13.5, 27.0, 10.0
    D = 2 * R
    fy = D + gap
    c.rect(0, fy, D, H); c.line((R, fy - 2.5), (R, fy + H + 2.5), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R, ext=2.0)
    c.dot((5.0, fy + 19.0), "a'", dx=-2.6, dy=2.2)
    c.dot((R, fy + 13.5), "b'", dx=3.0, dy=1.0)
    c.dot((D, fy + 10.5), "c'", dx=3.2, dy=0.5)
    c.dot((8.0, R + 5.0), "(d)", dx=-3.6, dy=2.2)

    # Q2: H + W given; V BLANK! (horizontal 1/4 frustum + a, b in H, (c'') in W)
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    L, R1, R2, gap = 34.0, 11.0, 22.0, 12.0
    fy, lx = R2 + gap, L + gap
    # H (lower-left)
    c.poly([(0, R2), (L, R2), (L, 0), (0, R2 - R1)], closed=True)
    # W (upper-right)
    c.arc((lx, fy), R2, 0, 90); c.arc((lx, fy), R1, 0, 90)
    c.line((lx, fy), (lx + R2, fy)); c.line((lx, fy), (lx, fy + R2))
    c.dot((11.0, R2 - (R1 + (R2 - R1) * 11.0 / L)), "a", dx=-2.0, dy=-3.0)
    c.dot((23.0, R2 - 8.5), "b", dx=2.8, dy=1.0)
    c.dot((lx + 11.0, fy + 13.0), "(c'')", dx=4.0, dy=1.5)

    # Q3: V + W given; H BLANK! (horizontal cone + a', b' in V, c'' in W)
    cell_prompt(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 20.0, y0 + 12.0)
    L, R, gap = 35.0, 14.0, 12.0
    D = 2 * R
    fy, lx = D + 6.0, L + gap
    c.poly([(0, fy + R), (L, fy), (L, fy + D)], closed=True)
    c.line((-2.5, fy + R), (L + 2.5, fy + R), layer=L_CENTER)
    c.circle((lx + R, fy + R), R); c.center_cross((lx + R, fy + R), R, ext=2.0)
    c.dot((0.45 * L, fy + R - 0.45 * R), "a'", dx=-2.5, dy=-2.8)
    c.dot((0.72 * L, fy + R + 5.0), "b'", dx=-2.5, dy=2.2)
    c.dot((lx + R + 7.0, fy + R + 3.5), "c''", dx=3.5, dy=1.2)

    # Q4: V + H given; W blank (upper hemisphere + a' in V, b, c in H)
    cell_prompt(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 26.0, y0 + 10.0)
    R, gap = 15.0, 11.0
    D = 2 * R
    fy = D + gap
    c.arc((R, fy), R, 0, 180); c.line((0, fy), (D, fy)); c.line((R, fy - 2.0), (R, fy + R + 2.5), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R, ext=2.0)
    c.dot((R - R * math.cos(math.radians(45)), fy + R * math.sin(math.radians(45))), "a'", dx=-3.2, dy=2.2)
    c.dot((R, R - 8.0), "b", dx=2.8, dy=-1.0)
    c.dot((R + 6.5, R + 6.5), "c", dx=3.0, dy=1.2)

    return doc


# ---------------------------------------------------------------------------
# P24: 2-13 绘制立体的表面交线1 (Q1-Q4, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p24():
    doc, msp, cells = new_blank_sheet(24, "2-13  绘制立体的表面交线1", rows=2, cols=2)

    # Q1: Cut rotated square pyramid (V complete + phantom apex; H outer diamond + phantom diagonals; W blank)
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 24.0, y0 + 9.0)
    D, H, gap = 30.0, 30.0, 9.0
    R = D / 2.0
    fy = D + gap
    z_l, z_m, z_r = 11.5, 17.0, 22.0
    x1 = R * (z_l / H)
    x3 = D - R * (z_r / H)
    # V: solid cut + phantom top apex
    c.poly([(0, fy), (D, fy), (x3, fy + z_r), (x1, fy + z_l)], closed=True)
    c.line((R, fy), (R, fy + z_m))
    c.poly([(x1, fy + z_l), (R, fy + H), (x3, fy + z_r)], closed=False, layer=L_PHANTOM)
    c.line((R, fy + z_m), (R, fy + H), layer=L_PHANTOM)
    # H: solid diamond + phantom diagonals
    c.poly([(0, R), (R, 0), (D, R), (R, D)], closed=True)
    c.line((0, R), (D, R), layer=L_PHANTOM)
    c.line((R, 0), (R, D), layer=L_PHANTOM)

    # Q2: Cut triangular prism (V complete + phantom upper-left; H complete; W blank)
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    L, H, W, gap = 34.0, 28.0, 23.0, 10.0
    fy = W + gap
    x_n, z1, z2, z3 = 23.0, 10.0, 18.0, 18.0
    y3 = W * (1.0 - (x_n - L / 2) / (L / 2))
    c.poly([(0, fy), (L, fy), (L, fy + z3), (x_n, fy + z3), (x_n, fy + H), (L / 2, fy + H), (L / 2, fy + z2), (0, fy + z1)], closed=True)
    c.line((L / 2, fy), (L / 2, fy + z2))
    c.poly([(0, fy + z1), (0, fy + H), (L / 2, fy + H)], closed=False, layer=L_PHANTOM)
    c.poly([(x_n, fy + H), (L, fy + H), (L, fy + z3)], closed=False, layer=L_PHANTOM)
    c.poly([(0, W), (L, W), (L / 2, 0)], closed=True)
    c.line((x_n, W), (x_n, W - y3))

    # Q3: V + W complete; H blank (sloped-left trapezoidal channel block)
    cell_prompt(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 20.0, y0 + 14.0)
    L, H, W, gap = 36.0, 26.0, 25.0, 12.0
    fy, lx = W + 6.0, L + gap
    x_top, h_slot = 15.0, 12.0
    x_mid = x_top * (h_slot / H)
    y2, y3, y4, y5 = 5.5, 9.0, 16.0, 19.5
    c.poly([(0, fy), (L, fy), (L, fy + H), (x_top, fy + H)], closed=True)
    c.line((x_mid, fy + h_slot), (L, fy + h_slot), layer=L_HIDDEN)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + H), (lx + y5, fy + H), (lx + y4, fy + h_slot), (lx + y3, fy + h_slot), (lx + y2, fy + H), (lx, fy + H)], closed=True)

    # Q4: V + W complete; H blank (sloped-left I-beam)
    cell_prompt(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 20.0, y0 + 14.0)
    L, H, W, gap = 36.0, 26.0, 23.0, 12.0
    fy, lx = W + 6.0, L + gap
    tf, tw, x3 = 6.2, 6.8, 16.5
    x1 = x3 * (tf / H)
    x2 = x3 * ((H - tf) / H)
    yw1, yw2 = (W - tw) / 2.0, (W + tw) / 2.0
    c.poly([(0, fy), (L, fy), (L, fy + H), (x3, fy + H)], closed=True)
    c.line((x1, fy + tf), (L, fy + tf)); c.line((x2, fy + H - tf), (L, fy + H - tf))
    c.poly([
        (lx, fy), (lx + W, fy), (lx + W, fy + tf), (lx + yw2, fy + tf),
        (lx + yw2, fy + H - tf), (lx + W, fy + H - tf), (lx + W, fy + H), (lx, fy + H),
        (lx, fy + H - tf), (lx + yw1, fy + H - tf), (lx + yw1, fy + tf), (lx, fy + tf),
    ], closed=True)

    return doc


# ---------------------------------------------------------------------------
# P25: 2-13 绘制立体的表面交线1 (Q5-Q8, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p25():
    doc, msp, cells = new_blank_sheet(25, "2-13  绘制立体的表面交线1", rows=2, cols=2)

    # Q5: V + H complete; W blank (U-notched triangular prism)
    cell_prompt(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    L, H, W, gap = 36.0, 27.0, 23.0, 10.0
    fy = W + gap
    xn1, xn2, zn = 10.5, 25.5, 15.0
    yn = W * (1.0 - (L / 2 - xn1) / (L / 2))
    c.poly([(0, fy), (L, fy), (L, fy + H), (xn2, fy + H), (xn2, fy + zn), (xn1, fy + zn), (xn1, fy + H), (0, fy + H)], closed=True)
    c.line((L / 2, fy), (L / 2, fy + zn))
    c.poly([(0, W), (L, W), (L / 2, 0)], closed=True)
    c.line((xn1, W), (xn1, W - yn)); c.line((xn2, W), (xn2, W - yn))

    # Q6: Cut triangular pyramid (V complete + phantom upper-left; H solid triangle + phantom ridges; W blank)
    cell_prompt(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 9.0)
    L, H, W, gap = 36.0, 29.0, 25.0, 9.0
    fy = W + gap
    sx, sy = 18.5, 16.5
    z1 = 13.5
    t1 = 1.0 - z1 / H
    x_l1 = sx * (1.0 - t1)
    c.poly([(0, fy), (L, fy), (sx, fy + H), (sx, fy + z1), (x_l1, fy + z1)], closed=True)
    c.line((sx, fy), (sx, fy + z1))
    c.line((x_l1, fy + z1), (sx, fy + H), layer=L_PHANTOM)
    b1, b2, b3 = (0.0, W), (L, W), (sx, 0.0)
    c.poly([b1, b2, b3], closed=True)
    for bp in (b1, b2, b3):
        c.line(bp, (sx, sy), layer=L_PHANTOM)

    # Q7: U-notched rectangular frustum (V complete; H partial + phantom middle top edges; W blank)
    cell_prompt(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 20.0, y0 + 10.0)
    L, W, H, gap = 42.0, 24.0, 26.0, 10.0
    ox, oy = 7.0, 5.5
    fy = W + gap
    xl, xr, z1 = 16.0, 26.0, 14.5
    c.poly([(0, fy), (L, fy), (L - ox, fy + H), (xr, fy + H), (xr, fy + z1), (xl, fy + z1), (xl, fy + H), (ox, fy + H)], closed=True)
    c.rect(0, 0, L, W)
    # 4 corner ridges solid
    for p1, p2 in [((0, 0), (ox, oy)), ((L, 0), (L - ox, oy)), ((L, W), (L - ox, W - oy)), ((0, W), (ox, W - oy))]:
        c.line(p1, p2)
    # Left & right ends of top rect solid; middle span phantom
    c.poly([(xl, oy), (ox, oy), (ox, W - oy), (xl, W - oy)], closed=False)
    c.poly([(xr, oy), (L - ox, oy), (L - ox, W - oy), (xr, W - oy)], closed=False)
    c.line((xl, oy), (xr, oy), layer=L_PHANTOM)
    c.line((xl, W - oy), (xr, W - oy), layer=L_PHANTOM)

    # Q8: Regular triangular pyramid with triangular through-hole (V complete; H outer + phantom ridges; W blank)
    cell_prompt(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 9.0)
    L, H, W, gap = 34.0, 29.0, 27.0, 9.0
    fy = W + gap
    sx, sy = L / 2.0, W * 2.0 / 3.0
    z1, z2, hw = 8.5, 19.0, 6.0
    c.poly([(0, fy), (L, fy), (sx, fy + H)], closed=True)
    c.line((sx, fy), (sx, fy + z1)); c.line((sx, fy + z2), (sx, fy + H))
    c.poly([(sx - hw, fy + z1), (sx + hw, fy + z1), (sx, fy + z2)], closed=True)
    c.poly([(0, W), (L, W), (sx, 0)], closed=True)
    for bp in ((0, W), (L, W), (sx, 0)):
        c.line(bp, (sx, sy), layer=L_PHANTOM)

    return doc


# ---------------------------------------------------------------------------
# P26: 2-14 绘制立体的表面交线2 (Q1-Q4, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p26():
    doc, msp, cells = new_blank_sheet(26, "2-14  绘制立体的表面交线2", rows=2, cols=2)

    # Q1: V solid; W circle only (no chords); H PHANTOM full rect + center
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    L, D, gap = 36.0, 25.0, 11.0
    R = D / 2.0
    fy, lx = D + gap, L + gap
    xcut, hc = 0.40 * L, 0.25 * D
    c.poly([(0, fy + R - hc), (xcut, fy + R - hc), (xcut, fy), (L, fy), (L, fy + D), (xcut, fy + D), (xcut, fy + R + hc), (0, fy + R + hc)], closed=True)
    c.line((-2.5, fy + R), (L + 2.5, fy + R), layer=L_CENTER)
    c.circle((lx + R, fy + R), R); c.center_cross((lx + R, fy + R), R, ext=2.0)
    c.rect(0, 0, L, D, layer=L_PHANTOM); c.line((-2.5, R), (L + 2.5, R), layer=L_CENTER)

    # Q2: V solid; H solid circle + right chord; W PHANTOM rect + center
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    D, H, gap = 26.0, 29.0, 10.0
    R = D / 2.0
    fy, lx = D + gap, D + gap
    z_l, x_t = 0.20 * H, 0.78 * D
    y_top = math.sqrt(max(0.0, R * R - (x_t - R) ** 2))
    c.poly([(0, fy), (D, fy), (D, fy + H), (x_t, fy + H), (0, fy + z_l)], closed=True)
    c.line((R, fy - 2.5), (R, fy + H + 2.5), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R, ext=2.0)
    c.line((x_t, R - y_top), (x_t, R + y_top))
    c.rect(lx, fy, D, H, layer=L_PHANTOM); c.line((lx + R, fy - 2.5), (lx + R, fy + H + 2.5), layer=L_CENTER)

    # Q3: V solid; H circle only (no chord); W PHANTOM rect + center
    cell_prompt(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    D, H, gap = 26.0, 29.0, 10.0
    R = D / 2.0
    fy, lx = D + gap, D + gap
    z_l, x_s, z_s = 0.22 * H, 0.85 * D, 0.78 * H
    c.poly([(0, fy), (D, fy), (D, fy + H), (x_s, fy + H), (x_s, fy + z_s), (0, fy + z_l)], closed=True)
    c.line((R, fy - 2.5), (R, fy + H + 2.5), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R, ext=2.0)
    c.rect(lx, fy, D, H, layer=L_PHANTOM); c.line((lx + R, fy - 2.5), (lx + R, fy + H + 2.5), layer=L_CENTER)

    # Q4: V solid + triangle hole; H circle + 2 vertical hidden lines; W PHANTOM rect + center
    cell_prompt(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    D, H, gap = 26.0, 29.0, 10.0
    R = D / 2.0
    fy, lx = D + gap, D + gap
    x1, x2 = 0.20 * D, 0.80 * D
    z1, z2 = 0.18 * H, 0.82 * H
    yh = math.sqrt(R * R - (x2 - R) ** 2)
    c.rect(0, fy, D, H); c.poly([(x1, fy + z1), (x2, fy + z1), (x2, fy + z2)], closed=True)
    c.line((R, fy - 2.5), (R, fy + H + 2.5), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R, ext=2.0)
    c.line((x1, R - yh), (x1, R + yh), layer=L_HIDDEN); c.line((x2, R - yh), (x2, R + yh), layer=L_HIDDEN)
    c.rect(lx, fy, D, H, layer=L_PHANTOM); c.line((lx + R, fy - 2.5), (lx + R, fy + H + 2.5), layer=L_CENTER)

    return doc


# ---------------------------------------------------------------------------
# P27: 2-14 绘制立体的表面交线2 (Q5-Q8, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p27():
    doc, msp, cells = new_blank_sheet(27, "2-14  绘制立体的表面交线2", rows=2, cols=2)

    # Q5: Horizontal cone (V solid cut + phantom apex; W solid circle only; H PHANTOM cone triangle)
    cell_prompt(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    L, D, gap = 35.0, 25.0, 11.0
    R = D / 2.0
    fy, lx = D + gap, L + gap
    x_bot = 0.25 * L
    c.poly([(L, fy), (L, fy + D), (x_bot, fy + R - 0.25 * R)], closed=True)
    c.line((0, fy + R), (x_bot, fy + R - 0.25 * R), layer=L_PHANTOM)
    c.line((0, fy + R), (L, fy + D), layer=L_PHANTOM)
    c.line((-2.5, fy + R), (L + 2.5, fy + R), layer=L_CENTER)
    c.circle((lx + R, fy + R), R); c.center_cross((lx + R, fy + R), R, ext=2.0)
    c.poly([(0, R), (L, 0), (L, D)], closed=True, layer=L_PHANTOM)
    c.line((-2.5, R), (L + 2.5, R), layer=L_CENTER)

    # Q6: Vertical cone (V solid cut + phantom top; H solid circle only; W PHANTOM cone triangle)
    cell_prompt(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    D, H, gap = 26.0, 29.0, 11.0
    R = D / 2.0
    fy, lx = D + gap, D + gap
    z1, z2, z3 = 0.15 * H, 0.42 * H, 0.65 * H
    x_v = 0.36 * D
    x_l = R * (z1 / H)
    x_r = D - R * (z3 / H)
    c.poly([(0, fy), (D, fy), (x_r, fy + z3), (x_v, fy + z2), (x_v, fy + z1), (x_l, fy + z1)], closed=True)
    c.poly([(x_l, fy + z1), (R, fy + H), (x_r, fy + z3)], closed=False, layer=L_PHANTOM)
    c.line((R, fy - 2.5), (R, fy + H + 2.5), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R, ext=2.0)
    c.poly([(lx, fy), (lx + D, fy), (lx + R, fy + H)], closed=True, layer=L_PHANTOM)
    c.line((lx + R, fy - 2.5), (lx + R, fy + H + 2.5), layer=L_CENTER)

    # Q7: Sphere cut obliquely (V solid lower-right + phantom upper-left; H & W PHANTOM full circles)
    cell_prompt(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    R, gap = 14.0, 10.0
    D = 2 * R
    fy, lx = D + gap, D + gap
    a_l, a_r = 205.0, 35.0
    pl = (R + R * math.cos(math.radians(a_l)), fy + R + R * math.sin(math.radians(a_l)))
    pr = (R + R * math.cos(math.radians(a_r)), fy + R + R * math.sin(math.radians(a_r)))
    c.arc((R, fy + R), R, a_l, a_r); c.line(pl, pr)
    c.arc((R, fy + R), R, a_r, a_l, layer=L_PHANTOM)
    c.center_cross((R, fy + R), R, ext=2.0)
    c.circle((R, R), R, layer=L_PHANTOM); c.center_cross((R, R), R, ext=2.0)
    c.circle((lx + R, fy + R), R, layer=L_PHANTOM); c.center_cross((lx + R, fy + R), R, ext=2.0)

    # Q8: Slotted hemisphere (V solid complete; H solid base circle only; W solid base + PHANTOM upper semicircle)
    cell_prompt(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    R, gap = 14.5, 11.0
    D = 2 * R
    fy, lx = D + gap, D + gap
    xs, zs = 0.34 * R, 0.36 * R
    rs = math.sqrt(R * R - xs * xs)
    ang_s = math.degrees(math.acos(xs / R))
    c.line((0, fy), (D, fy))
    c.arc((R, fy), R, 0.0, ang_s); c.arc((R, fy), R, 180.0 - ang_s, 180.0)
    c.poly([(R - xs, fy + rs), (R - xs, fy + zs), (R + xs, fy + zs), (R + xs, fy + rs)], closed=False)
    c.line((R, fy - 2.0), (R, fy + R + 2.5), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R, ext=2.0)
    c.line((lx, fy), (lx + D, fy))
    c.arc((lx + R, fy), R, 0.0, 180.0, layer=L_PHANTOM)
    c.line((lx + R, fy - 2.0), (lx + R, fy + R + 2.5), layer=L_CENTER)

    return doc


PAGES_P18_P27 = [
    (18, "2-7 补绘平面体的三视图", build_blank_p18),
    (19, "2-8 补绘平面体的第三面投影", build_blank_p19),
    (20, "2-9 补绘曲面体的三视图", build_blank_p20),
    (21, "2-10 补绘曲面体的第三面投影", build_blank_p21),
    (22, "2-11 补绘平面体的第三面投影及表面取点", build_blank_p22),
    (23, "2-12 补绘曲面体的第三面投影及表面取点", build_blank_p23),
    (24, "2-13 绘制立体的表面交线1 (1-4)", build_blank_p24),
    (25, "2-13 绘制立体的表面交线1 (5-8)", build_blank_p25),
    (26, "2-14 绘制立体的表面交线2 (1-4)", build_blank_p26),
    (27, "2-14 绘制立体的表面交线2 (5-8)", build_blank_p27),
]
