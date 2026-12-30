"""White-background GB-style CAD sheets for 作业6 (P10-11), 作业7 (P12-14), 作业8 (P15-17)."""

from __future__ import annotations

import math
from pathlib import Path

from cad_lib import L_DIM, L_THICK, L_THIN, DrawCtx
from wb_cad_common import (
    cell_label,
    draw_axes_3p,
    draw_dot,
    new_wb_sheet,
    plot_point_3p,
    save_wb_sheet,
)


def _line_intersect(p1, p2, p3, p4) -> tuple[float, float]:
    """Exact 2D intersection of lines (p1,p2) and (p3,p4)."""
    x1, y1 = p1
    x2, y2 = p2
    x3, y3 = p3
    x4, y4 = p4
    denom = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / denom
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def _x_at_y(p1, p2, y: float) -> float:
    t = (y - p1[1]) / (p2[1] - p1[1])
    return p1[0] + t * (p2[0] - p1[0])


def _y_at_x(p1, p2, x: float) -> float:
    t = (x - p1[0]) / (p2[0] - p1[0])
    return p1[1] + t * (p2[1] - p1[1])


# ---------------------------------------------------------------------------
# 作业6: P10, P11
# ---------------------------------------------------------------------------

def build_p10(out_dir: Path) -> list[Path]:
    doc, msp, cells = new_wb_sheet("HW6-P10", rows=2, cols=2)

    # Q1 (TL): Complete 3rd projection of A, B, C
    cell_label(msp, cells[0][0], "1.")
    x0, y0, x1, y1 = cells[0][0]
    c1 = DrawCtx(msp, (x0 + x1) / 2.0 + 10.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c1, 0.0, 0.0, lx=52.0, lz=44.0, ly=44.0)
    for name, x, y, z in [("a", 16, 16, 14), ("b", 22, 14, 19), ("c", 8, 24, 6)]:
        plot_point_3p(c1, 0.0, 0.0, x, y, z, name, scale=1.5)

    # Q2 (TR): Plot A(15,18,22), B(20,12,15), C(10,20,0), D(0,0,18)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, x1, y1 = cells[0][1]
    c2 = DrawCtx(msp, (x0 + x1) / 2.0 + 12.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c2, 0.0, 0.0, lx=54.0, lz=46.0, ly=44.0)
    s = 1.5
    plot_point_3p(c2, 0.0, 0.0, 15, 18, 22, "a", scale=s)
    plot_point_3p(c2, 0.0, 0.0, 20, 12, 15, "b", scale=s)
    # C(10, 20, 0)
    cv, ch, cw = (-10 * s, 0.0), (-10 * s, -20 * s), (20 * s, 0.0)
    cm = (20 * s, -20 * s)
    c2.line(cv, ch, layer=L_THIN)
    c2.line(ch, cm, layer=L_THIN)
    c2.line(cm, cw, layer=L_THIN)
    draw_dot(c2, cv, "c'", -3.0, 3.2)
    draw_dot(c2, ch, "c", -3.2, -3.5)
    draw_dot(c2, cw, "c''", 3.5, 3.2)
    # D(0, 0, 18)
    draw_dot(c2, (0.0, 18 * s), "d'(d'')", 7.0, 2.5)
    draw_dot(c2, (0.0, 0.0), "d", -4.0, -4.0)

    # Q3 (BL): Label A, B, C on 3 views of stepped block
    cell_label(msp, cells[1][0], "3.")
    x0, y0, x1, y1 = cells[1][0]
    c3 = DrawCtx(msp, x0 + 36.0, y0 + 18.0)
    L, H, W, gap = 64.0, 44.0, 36.0, 16.0
    fx, fy = 0.0, W + gap
    lx = L + gap
    h_base, h_boss = 12.0, 26.0
    x_boss = 34.0
    d_wall = 15.0
    # Front view
    c3.rect(0.0, fy, L, H)
    c3.line((0.0, fy + h_base), (x_boss, fy + h_base))
    c3.poly([(x_boss, fy + h_base), (x_boss, fy + h_boss), (L, fy + h_boss)], closed=False)
    # Top view
    c3.rect(0.0, 0.0, L, W)
    c3.line((0.0, W - d_wall), (L, W - d_wall))
    c3.line((x_boss, 0.0), (x_boss, W - d_wall))
    # Left view
    c3.poly([(lx, fy), (lx + W, fy), (lx + W, fy + h_boss), (lx + d_wall, fy + h_boss), (lx + d_wall, fy + H), (lx, fy + H)], closed=True)
    c3.line((lx + d_wall, fy + h_base), (lx + W, fy + h_base))
    # Labels A, B, C
    draw_dot(c3, (0.0, fy + H), "a'", -4.5, 2.5)
    draw_dot(c3, (0.0, W - d_wall), "a", -4.5, 0.0)
    draw_dot(c3, (lx + d_wall, fy + H), "a''", 4.0, 2.5)
    draw_dot(c3, (x_boss, fy + h_boss), "c'", -4.0, 2.8)
    draw_dot(c3, (x_boss, W - d_wall), "c", -3.8, -3.5)
    draw_dot(c3, (lx + d_wall, fy + h_boss), "c''", 4.2, 2.5)
    draw_dot(c3, (L, fy + h_boss), "b'", 4.0, 2.5)
    draw_dot(c3, (L, 0.0), "b", 4.0, -3.0)
    draw_dot(c3, (lx + W, fy + h_boss), "b''", 4.5, 2.5)

    # Q4 (BR): Distance table + reference projections
    cell_label(msp, cells[1][1], "4.")
    x0, y0, x1, y1 = cells[1][1]
    c4 = DrawCtx(msp, x0 + 52.0, (y0 + y1) / 2.0 + 2.0)
    draw_axes_3p(c4, 0.0, 0.0, lx=36.0, lz=34.0, ly=36.0)
    s4 = 1.0
    for name, x, y, z in [("a", 24, 18, 20), ("b", 10, 25, 15)]:
        plot_point_3p(c4, 0.0, 0.0, x, y, z, name, scale=s4, dot_r=0.7)
    draw_dot(c4, (-18 * s4, 0.0), "c'", -3.0, 2.5, r=0.7)
    draw_dot(c4, (-18 * s4, -6 * s4), "c", -3.0, -3.2, r=0.7)
    draw_dot(c4, (6 * s4, 0.0), "c''", 2.8, 2.5, r=0.7)
    draw_dot(c4, (0.0, -30 * s4), "d", -3.5, -2.5, r=0.7)
    draw_dot(c4, (30 * s4, 0.0), "d''", 2.5, 2.5, r=0.7)
    # Clean numeric table on right half of cell
    ct = DrawCtx(msp, x0 + 106.0, y0 + 28.0)
    cols_x = [0.0, 18.0, 36.0, 54.0, 72.0]
    row_h = 14.0
    for r in range(6):
        ct.line((0.0, r * row_h), (72.0, r * row_h), layer=L_THICK if r in (0, 5) else L_THIN)
    for xv in cols_x:
        ct.line((xv, 0.0), (xv, 5 * row_h), layer=L_THICK if xv in (0.0, 72.0) else L_THIN)
    headers = ["", "H", "V", "W"]
    for i, h in enumerate(headers):
        if h:
            ct.text(h, (cols_x[i] + 9.0, 4.5 * row_h), height=4.0)
    data = [("A", "20", "18", "24"), ("B", "15", "25", "10"), ("C", "0", "6", "18"), ("D", "0", "30", "0")]
    for idx, row in enumerate(data):
        ym = (3.5 - idx) * row_h
        for j, val in enumerate(row):
            ct.text(val, (cols_x[j] + 9.0, ym), height=3.8)

    return save_wb_sheet(doc, out_dir, "作业6", "P10")


def build_p11(out_dir: Path) -> list[Path]:
    doc, msp, cells = new_wb_sheet("HW6-P11", rows=2, cols=2)

    # Q5 (TL): Special points on planes/axes
    cell_label(msp, cells[0][0], "5.")
    x0, y0, x1, y1 = cells[0][0]
    c5 = DrawCtx(msp, (x0 + x1) / 2.0 + 10.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c5, 0.0, 0.0, lx=52.0, lz=42.0, ly=42.0)
    s = 1.4
    # A(12,16,0)
    c5.line((-12 * s, 0), (-12 * s, -16 * s), layer=L_THIN)
    c5.line((-12 * s, -16 * s), (16 * s, -16 * s), layer=L_THIN)
    c5.line((16 * s, -16 * s), (16 * s, 0), layer=L_THIN)
    draw_dot(c5, (-12 * s, 0), "a'", -3.0, 3.0)
    draw_dot(c5, (-12 * s, -16 * s), "a", -3.0, -3.5)
    draw_dot(c5, (16 * s, 0), "a''", 3.0, 3.0)
    # B(18,0,16)
    c5.line((-18 * s, 16 * s), (0, 16 * s), layer=L_THIN)
    c5.line((-18 * s, 16 * s), (-18 * s, 0), layer=L_THIN)
    draw_dot(c5, (-18 * s, 16 * s), "b'", -3.5, 2.8)
    draw_dot(c5, (0, 16 * s), "b''", 4.0, 2.8)
    draw_dot(c5, (-18 * s, 0), "b", -3.0, -3.8)
    # C(0,22,0) & D(26,0,0)
    c5.line((0, -22 * s), (22 * s, -22 * s), layer=L_THIN)
    c5.line((22 * s, -22 * s), (22 * s, 0), layer=L_THIN)
    draw_dot(c5, (0, -22 * s), "c", -3.5, -2.5)
    draw_dot(c5, (22 * s, 0), "c''", 3.0, 3.0)
    draw_dot(c5, (-26 * s, 0), "d'(d)", -3.0, 3.5)
    draw_dot(c5, (0, 0), "c'(d'')", 7.5, -4.5)

    # Q6 (TR): A(25,5,10), B(15,15,20), C(9,9,14) (corrected!)
    cell_label(msp, cells[0][1], "6.")
    x0, y0, x1, y1 = cells[0][1]
    c6 = DrawCtx(msp, (x0 + x1) / 2.0 + 12.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c6, 0.0, 0.0, lx=54.0, lz=44.0, ly=42.0)
    for name, x, y, z in [("a", 25, 5, 10), ("b", 15, 15, 20), ("c", 9, 9, 14)]:
        plot_point_3p(c6, 0.0, 0.0, x, y, z, name, scale=1.5)

    # Q7 (BL): A(20,15,10), B(10,7,20), C(10,15,10) with W-coincident a''(c'')
    cell_label(msp, cells[1][0], "7.")
    x0, y0, x1, y1 = cells[1][0]
    c7 = DrawCtx(msp, (x0 + x1) / 2.0 + 10.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c7, 0.0, 0.0, lx=50.0, lz=44.0, ly=42.0)
    s7 = 1.6
    plot_point_3p(c7, 0.0, 0.0, 10, 7, 20, "b", scale=s7)
    # A & C share W projection at (15*s7, 10*s7)
    for name, x in [("a", 20), ("c", 10)]:
        pv, ph = (-x * s7, 10 * s7), (-x * s7, -15 * s7)
        c7.line(pv, ph, layer=L_THIN)
        draw_dot(c7, pv, f"{name}'", -3.2, 2.8)
        draw_dot(c7, ph, name, -3.2, -3.5)
    c7.line((-20 * s7, 10 * s7), (15 * s7, 10 * s7), layer=L_THIN)
    c7.line((-20 * s7, -15 * s7), (15 * s7, -15 * s7), layer=L_THIN)
    c7.line((15 * s7, -15 * s7), (15 * s7, 10 * s7), layer=L_THIN)
    draw_dot(c7, (15 * s7, 10 * s7), "a''(c'')", 8.0, 2.8)

    # Q8 (BR): E(10,10,20) and F(25,20,8)
    cell_label(msp, cells[1][1], "8.")
    x0, y0, x1, y1 = cells[1][1]
    c8 = DrawCtx(msp, (x0 + x1) / 2.0 + 12.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c8, 0.0, 0.0, lx=54.0, lz=44.0, ly=44.0)
    plot_point_3p(c8, 0.0, 0.0, 10, 10, 20, "e", scale=1.5)
    plot_point_3p(c8, 0.0, 0.0, 25, 20, 8, "f", scale=1.5)

    return save_wb_sheet(doc, out_dir, "作业6", "P11")


# ---------------------------------------------------------------------------
# 作业7: P12, P13, P14
# ---------------------------------------------------------------------------

def build_p12(out_dir: Path) -> list[Path]:
    doc, msp, cells = new_wb_sheet("HW7-P12", rows=2, cols=2)

    # Q1 (TL): Line AB from A(22,12,6) to B(5,18,20)
    cell_label(msp, cells[0][0], "1.")
    x0, y0, x1, y1 = cells[0][0]
    c1 = DrawCtx(msp, (x0 + x1) / 2.0 + 10.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c1, 0.0, 0.0, lx=52.0, lz=44.0, ly=44.0)
    av, ah, aw = plot_point_3p(c1, 0.0, 0.0, 22, 12, 6, "a", scale=1.5)
    bv, bh, bw = plot_point_3p(c1, 0.0, 0.0, 5, 18, 20, "b", scale=1.5)
    for p1, p2 in ((av, bv), (ah, bh), (aw, bw)):
        c1.line(p1, p2, layer=L_THICK)

    # Q2 (TR): True lengths of horizontal AB (26) and frontal CD (25)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, x1, y1 = cells[0][1]
    c2 = DrawCtx(msp, x0 + 20.0, (y0 + y1) / 2.0, show_dims=True)
    # Left sub-problem: AB (horizontal line, TL=26)
    c2.line((0.0, 0.0), (66.0, 0.0), layer=L_THIN)
    c2.text("X", (-4.0, 0.0), height=3.6)
    c2.text("O", (69.0, 0.0), height=3.6)
    a_v, b_v = (12.0, 20.0), (52.0, 20.0)
    a_h, b_h = (12.0, -8.0), (52.0, -24.0)
    c2.line(a_v, b_v, layer=L_THICK)
    c2.line(a_h, b_h, layer=L_THICK)
    c2.line(a_v, a_h, layer=L_THIN)
    c2.line(b_v, b_h, layer=L_THIN)
    draw_dot(c2, a_v, "a'", -3.5, 2.5)
    draw_dot(c2, b_v, "b'", 3.5, 2.5)
    draw_dot(c2, a_h, "a", -3.5, -3.0)
    draw_dot(c2, b_h, "b", 3.5, -3.0)
    c2.dim_aligned(a_h, b_h, -10.0, text="26")
    # Right sub-problem: CD (frontal line, TL=25)
    ox_r = 90.0
    c2.line((ox_r, 0.0), (ox_r + 64.0, 0.0), layer=L_THIN)
    c2.text("X", (ox_r - 4.0, 0.0), height=3.6)
    c2.text("O", (ox_r + 67.0, 0.0), height=3.6)
    c_v, d_v = (ox_r + 14.0, 8.0), (ox_r + 44.0, 36.0)
    c_h, d_h = (ox_r + 14.0, -18.0), (ox_r + 44.0, -18.0)
    c2.line(c_v, d_v, layer=L_THICK)
    c2.line(c_h, d_h, layer=L_THICK)
    c2.line(c_v, c_h, layer=L_THIN)
    c2.line(d_v, d_h, layer=L_THIN)
    draw_dot(c2, c_v, "c'", -3.5, 2.5)
    draw_dot(c2, d_v, "d'", 3.5, 2.5)
    draw_dot(c2, c_h, "c", -3.5, -3.2)
    draw_dot(c2, d_h, "d", 3.5, -3.2)
    c2.dim_aligned(c_v, d_v, 10.0, text="25")

    # Q3 (BL): Frontal line AB at Y=16mm
    cell_label(msp, cells[1][0], "3.")
    x0, y0, x1, y1 = cells[1][0]
    c3 = DrawCtx(msp, (x0 + x1) / 2.0 + 10.0, (y0 + y1) / 2.0 + 4.0, show_dims=True)
    draw_axes_3p(c3, 0.0, 0.0, lx=52.0, lz=42.0, ly=42.0)
    av, ah, aw = plot_point_3p(c3, 0.0, 0.0, 28, 16, 6, "a", scale=1.4)
    bv, bh, bw = plot_point_3p(c3, 0.0, 0.0, 6, 16, 22, "b", scale=1.4)
    for p1, p2 in ((av, bv), (ah, bh), (aw, bw)):
        c3.line(p1, p2, layer=L_THICK)
    c3.dim_linear((-44.0, 0.0), (-44.0, -16 * 1.4), (-50.0, -11.2), angle=90, text="16")

    # Q4 (BR): Label BC, DE, EF on 3 views of sloped block
    cell_label(msp, cells[1][1], "4.")
    x0, y0, x1, y1 = cells[1][1]
    c4 = DrawCtx(msp, x0 + 36.0, y0 + 18.0)
    L, H, W, gap = 64.0, 42.0, 34.0, 16.0
    fx, fy = 0.0, W + gap
    lx = L + gap
    xs = 28.0
    # Front view: sloped left side + vertical right block
    c4.poly([(0, fy), (L, fy), (L, fy + H), (xs, fy + H)], closed=True)
    c4.line((xs, fy), (xs, fy + H))
    # Top view
    c4.rect(0.0, 0.0, L, W)
    c4.line((xs, 0.0), (xs, W))
    # Left view
    c4.rect(lx, fy, W, H)
    # Labels BC, DE, EF (plus reference AB)
    draw_dot(c4, (L, fy + H), "a'", 3.5, 2.0)
    draw_dot(c4, (L, fy), "b'", 3.5, -2.5)
    draw_dot(c4, (xs, fy), "c'", 0.0, -4.5)
    draw_dot(c4, (0.0, fy), "d'", -4.0, -2.5)
    draw_dot(c4, (xs, fy + H), "e'(f')", -2.0, 3.8)
    draw_dot(c4, (L, 0.0), "a(b)", 6.0, -2.5)
    draw_dot(c4, (xs, 0.0), "c", 0.0, -4.5)
    draw_dot(c4, (0.0, 0.0), "d", -4.0, -2.5)
    draw_dot(c4, (xs, 0.0 + 3.0), "e", -4.0, 3.0)
    draw_dot(c4, (xs, W), "f", 0.0, 3.5)
    draw_dot(c4, (lx + W, fy + H), "a''", 4.5, 2.0)
    draw_dot(c4, (lx + W, fy), "c''(b'')", 8.5, -2.5)
    draw_dot(c4, (lx + W, fy + H), "e''", -6.0, 3.5)
    draw_dot(c4, (lx, fy + H), "f''", -4.5, 2.0)
    draw_dot(c4, (lx + W, fy), "d''", -5.5, -4.0)

    return save_wb_sheet(doc, out_dir, "作业7", "P12")


def build_p13(out_dir: Path) -> list[Path]:
    """P13: 2-5 Q5 6 sub-problems (2x3 grid), complete 3rd projection of lines."""
    doc, msp, cells = new_wb_sheet("HW7-P13", rows=2, cols=3)
    specs = [
        ("1.", "a", (24, 8, 6), "b", (5, 22, 22)),
        ("2.", "c", (24, 16, 8), "d", (6, 16, 20)),
        ("3.", "e", (16, 14, 22), "f", (16, 14, 5)),
        ("4.", "g", (24, 6, 16), "h", (6, 22, 16)),
        ("5.", "j", (16, 24, 24), "k", (16, 6, 5)),
        ("6.", "m", (24, 14, 16), "n", (5, 14, 16)),
    ]
    for idx, (lbl, n1, p1, n2, p2) in enumerate(specs):
        r, c = divmod(idx, 3)
        cell_label(msp, cells[r][c], lbl)
        x0, y0, x1, y1 = cells[r][c]
        ctx = DrawCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 + 4.0)
        draw_axes_3p(ctx, 0.0, 0.0, lx=42.0, lz=38.0, ly=38.0)
        s = 1.25
        v1, h1, w1 = plot_point_3p(ctx, 0.0, 0.0, *p1, n1, scale=s, dot_r=0.75)
        v2, h2, w2 = plot_point_3p(ctx, 0.0, 0.0, *p2, n2, scale=s, dot_r=0.75)
        for a, b in ((v1, v2), (h1, h2), (w1, w2)):
            if math.hypot(a[0] - b[0], a[1] - b[1]) > 1e-3:
                ctx.line(a, b, layer=L_THICK)
    return save_wb_sheet(doc, out_dir, "作业7", "P13")


def build_p14(out_dir: Path) -> list[Path]:
    """P14: Q6 (5 line-pair checks), Q7 (2 point-on-line checks), Q8 (divide AB 3:2)."""
    doc, msp, cells = new_wb_sheet("HW7-P14", rows=2, cols=2)

    # Q6 spans top row visually: place (1)-(3) in TL, (4)-(5) in TR
    cell_label(msp, cells[0][0], "6.(1)-(3)")
    x0, y0, x1, y1 = cells[0][0]
    for i, (lines_v, lines_h) in enumerate([
        ([((6, 6), (34, 24)), ((12, 2), (40, 20))], [((6, -22), (34, -6)), ((12, -26), (40, -10))]),  # parallel
        ([((6, 8), (36, 26)), ((10, 24), (34, 6))], [((6, -8), (36, -24)), ((14, -26), (38, -8))]),  # skew
        ([((6, 6), (36, 26)), ((10, 24), (34, 6))], [((6, -24), (36, -6)), ((10, -8), (34, -26))]),  # intersect
    ]):
        ctx = DrawCtx(msp, x0 + 14.0 + i * 58.0, (y0 + y1) / 2.0)
        ctx.text(f"({i+1})", (18.0, 38.0), height=3.8)
        ctx.line((0.0, 0.0), (46.0, 0.0), layer=L_THIN)
        for seg in lines_v + lines_h:
            ctx.line(seg[0], seg[1], layer=L_THICK)
        if i == 2:
            pv = _line_intersect(lines_v[0][0], lines_v[0][1], lines_v[1][0], lines_v[1][1])
            ph = _line_intersect(lines_h[0][0], lines_h[0][1], lines_h[1][0], lines_h[1][1])
            ctx.line(pv, ph, layer=L_THIN)
            draw_dot(ctx, pv, "k'", 2.5, 2.5, r=0.6)
            draw_dot(ctx, ph, "k", 2.5, -3.0, r=0.6)

    cell_label(msp, cells[0][1], "6.(4)-(5)")
    x0, y0, x1, y1 = cells[0][1]
    for i, (lines_v, lines_h) in enumerate([
        ([((8, 6), (46, 26)), ((16, 24), (48, 8))], [((8, -10), (46, -26)), ((24, -26), (48, -6))]),
        ([((20, 6), (20, 28)), ((38, 8), (38, 28))], [((20, -6), (20, -26)), ((38, -26), (38, -8))]),
    ]):
        ctx = DrawCtx(msp, x0 + 24.0 + i * 78.0, (y0 + y1) / 2.0)
        ctx.text(f"({i+4})", (24.0, 38.0), height=3.8)
        ctx.line((0.0, 0.0), (56.0, 0.0), layer=L_THIN)
        for seg in lines_v + lines_h:
            ctx.line(seg[0], seg[1], layer=L_THICK)

    # Q7 (BL): Point on line checks (1) & (2)
    cell_label(msp, cells[1][0], "7.")
    x0, y0, x1, y1 = cells[1][0]
    c7a = DrawCtx(msp, x0 + 18.0, (y0 + y1) / 2.0)
    c7a.text("(1)", (30.0, 38.0), height=3.8)
    c7a.line((0.0, 0.0), (66.0, 0.0), layer=L_THIN)
    c7a.line((8, 6), (56, 28), layer=L_THICK)
    c7a.line((8, -10), (56, -28), layer=L_THICK)
    # N on line (t=0.6)
    nx = 8 + 0.6 * 48
    nv, nh = (nx, 6 + 0.6 * 22), (nx, -10 - 0.6 * 18)
    c7a.line(nv, nh, layer=L_THIN)
    draw_dot(c7a, nv, "n'", 2.5, 2.5, r=0.65)
    draw_dot(c7a, nh, "n", 2.5, -3.0, r=0.65)
    # M not on line
    draw_dot(c7a, (24, 18), "m'", -3.0, 2.5, r=0.65)
    draw_dot(c7a, (24, -14), "m", -3.0, -3.2, r=0.65)

    c7b = DrawCtx(msp, x0 + 106.0, (y0 + y1) / 2.0)
    c7b.text("(2)", (28.0, 38.0), height=3.8)
    c7b.line((0.0, 0.0), (60.0, 0.0), layer=L_THIN)
    c7b.line((28, 6), (28, 30), layer=L_THICK)
    c7b.line((28, -6), (28, -30), layer=L_THICK)
    draw_dot(c7b, (28, 22), "m'", 3.5, 0.0, r=0.65)
    draw_dot(c7b, (28, -12), "m", 3.5, 0.0, r=0.65)

    # Q8 (BR): Divide AB in ratio AC:CB = 3:2 by auxiliary ray
    cell_label(msp, cells[1][1], "8.")
    x0, y0, x1, y1 = cells[1][1]
    c8 = DrawCtx(msp, x0 + 28.0, (y0 + y1) / 2.0)
    c8.line((0.0, 0.0), (132.0, 0.0), layer=L_THIN)
    c8.text("X", (-4.0, 0.0), height=3.6)
    c8.text("O", (135.0, 0.0), height=3.6)
    av, bv = (16.0, 10.0), (106.0, 42.0)
    ah, bh = (16.0, -14.0), (106.0, -40.0)
    c8.line(av, bv, layer=L_THICK)
    c8.line(ah, bh, layer=L_THICK)
    c8.line(av, ah, layer=L_THIN)
    c8.line(bv, bh, layer=L_THIN)
    draw_dot(c8, av, "a'", -4.0, 2.5)
    draw_dot(c8, bv, "b'", 4.0, 2.5)
    draw_dot(c8, ah, "a", -4.0, -3.0)
    draw_dot(c8, bh, "b", 4.0, -3.0)
    # 5 equal ticks along auxiliary ray from a'
    ray_dx, ray_dy = 15.0, 1.5
    p5 = (av[0] + 5 * ray_dx, av[1] + 5 * ray_dy)
    c8.line(av, p5, layer=L_THIN)
    for k in range(1, 6):
        pk = (av[0] + k * ray_dx, av[1] + k * ray_dy)
        draw_dot(c8, pk, str(k), 0.0, -4.2, r=0.55, height=3.2)
    p3 = (av[0] + 3 * ray_dx, av[1] + 3 * ray_dy)
    c8.line(p5, bv, layer=L_THIN)
    cv = (av[0] + 0.6 * (bv[0] - av[0]), av[1] + 0.6 * (bv[1] - av[1]))
    ch = (ah[0] + 0.6 * (bh[0] - ah[0]), ah[1] + 0.6 * (bh[1] - ah[1]))
    c8.line(p3, cv, layer=L_THIN)
    c8.line(cv, ch, layer=L_THIN)
    draw_dot(c8, cv, "c'", -2.5, 3.5)
    draw_dot(c8, ch, "c", -2.5, -4.0)

    return save_wb_sheet(doc, out_dir, "作业7", "P14")


# ---------------------------------------------------------------------------
# 作业8: P15, P16, P17
# ---------------------------------------------------------------------------

def build_p15(out_dir: Path) -> list[Path]:
    """P15: 2-6 Q1 6 sub-problems (2x3 grid), complete 3rd projection of planes."""
    doc, msp, cells = new_wb_sheet("HW8-P15", rows=2, cols=3)

    # (1) 铅垂面 ABC
    cell_label(msp, cells[0][0], "1.")
    x0, y0, x1, y1 = cells[0][0]
    c = DrawCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c, 0, 0, 42, 38, 38)
    s = 1.2
    pts = [("a", 26, 8, 18), ("b", 16, 16, 28), ("c", 6, 24, 6)]
    v_pts, h_pts, w_pts = [], [], []
    for n, x, y, z in pts:
        v, h, w = plot_point_3p(c, 0, 0, x, y, z, n, scale=s, dot_r=0.65)
        v_pts.append(v); h_pts.append(h); w_pts.append(w)
    c.poly(v_pts, closed=True)
    c.line(h_pts[0], h_pts[2], layer=L_THICK)
    c.poly(w_pts, closed=True)

    # (2) 侧垂面 ABC (right triangle in V & H -> inclined segment in W)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, x1, y1 = cells[0][1]
    c = DrawCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c, 0, 0, 42, 38, 38)
    pts = [("a", 26, 8, 8), ("b", 6, 24, 26), ("c", 6, 8, 8)]
    v_pts, h_pts, w_pts = [], [], []
    for n, x, y, z in pts:
        v, h, w = plot_point_3p(c, 0, 0, x, y, z, n, scale=s, dot_r=0.65)
        v_pts.append(v); h_pts.append(h); w_pts.append(w)
    c.poly(v_pts, closed=True)
    c.poly(h_pts, closed=True)
    c.line(w_pts[0], w_pts[1], layer=L_THICK)

    # (3) 侧垂面 V-notched polygon (V & W given -> H completed)
    cell_label(msp, cells[0][2], "3.")
    x0, y0, x1, y1 = cells[0][2]
    c = DrawCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c, 0, 0, 42, 38, 38)
    # Plane: y = 8 + (z - 6) * 0.8
    poly_xz = [(28, 6), (6, 6), (6, 26), (17, 16), (28, 26)]
    v_p = [(-x * s, z * s) for x, z in poly_xz]
    h_p = [(-x * s, -(8 + (z - 6) * 0.8) * s) for x, z in poly_xz]
    c.poly(v_p, closed=True)
    c.poly(h_p, closed=True)
    c.line((8 * s, 6 * s), ((8 + 20 * 0.8) * s, 26 * s), layer=L_THICK)
    for pv, ph in zip(v_p, h_p):
        c.line(pv, ph, layer=L_THIN)

    # (4) 正平面 (trapezoid in V, vertical line in W -> horizontal line in H)
    cell_label(msp, cells[1][0], "4.")
    x0, y0, x1, y1 = cells[1][0]
    c = DrawCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c, 0, 0, 42, 38, 38)
    y0_p = 15.0 * s
    c.poly([(-28 * s, 6 * s), (-6 * s, 6 * s), (-11 * s, 24 * s), (-23 * s, 24 * s)], closed=True)
    c.line((-28 * s, -y0_p), (-6 * s, -y0_p), layer=L_THICK)
    c.line((y0_p, 6 * s), (y0_p, 24 * s), layer=L_THICK)
    c.line((-28 * s, 6 * s), (-28 * s, -y0_p), layer=L_THIN)
    c.line((-6 * s, 6 * s), (-6 * s, -y0_p), layer=L_THIN)
    c.line((-6 * s, -y0_p), (y0_p, -y0_p), layer=L_THIN)
    c.line((y0_p, -y0_p), (y0_p, 6 * s), layer=L_THIN)

    # (5) 水平面 (pentagram in H, horizontal line in V -> horizontal line in W)
    cell_label(msp, cells[1][1], "5.")
    x0, y0, x1, y1 = cells[1][1]
    c = DrawCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c, 0, 0, 42, 38, 38)
    z0_p = 16.0 * s
    cx_s, cy_s, r_out, r_in = -20.0, -18.0, 12.0, 4.8
    star = []
    for k in range(10):
        ang = math.radians(90.0 + k * 36.0)
        rr = r_out if k % 2 == 0 else r_in
        star.append((cx_s + rr * math.cos(ang), cy_s + rr * math.sin(ang)))
    c.poly(star, closed=True)
    xmin, xmax = min(p[0] for p in star), max(p[0] for p in star)
    ymin, ymax = min(p[1] for p in star), max(p[1] for p in star)
    c.line((xmin, z0_p), (xmax, z0_p), layer=L_THICK)
    c.line((-ymax, z0_p), (-ymin, z0_p), layer=L_THICK)
    c.line((xmin, z0_p), (xmin, cy_s), layer=L_THIN)
    c.line((xmax, z0_p), (xmax, cy_s), layer=L_THIN)
    c.line((xmax, ymin), (-ymin, ymin), layer=L_THIN)
    c.line((-ymin, ymin), (-ymin, z0_p), layer=L_THIN)
    c.line((xmax, ymax), (-ymax, ymax), layer=L_THIN)
    c.line((-ymax, ymax), (-ymax, z0_p), layer=L_THIN)

    # (6) 一般位置平面 ABC (V & H given -> W completed)
    cell_label(msp, cells[1][2], "6.")
    x0, y0, x1, y1 = cells[1][2]
    c = DrawCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c, 0, 0, 42, 38, 38)
    pts = [("a", 8, 8, 26), ("b", 26, 8, 8), ("c", 16, 24, 12)]
    v_pts, h_pts, w_pts = [], [], []
    for n, x, y, z in pts:
        v, h, w = plot_point_3p(c, 0, 0, x, y, z, n, scale=s, dot_r=0.65)
        v_pts.append(v); h_pts.append(h); w_pts.append(w)
    c.poly(v_pts, closed=True)
    c.poly(h_pts, closed=True)
    c.poly(w_pts, closed=True)

    return save_wb_sheet(doc, out_dir, "作业8", "P15")


def build_p16(out_dir: Path) -> list[Path]:
    """P16: 2-6 Q2-Q5 (lines/points on planes & face labels)."""
    doc, msp, cells = new_wb_sheet("HW8-P16", rows=2, cols=2)

    # Q2 (TL): Find horizontal projection mn of segment MN on triangle ABC
    cell_label(msp, cells[0][0], "2.")
    x0, y0, x1, y1 = cells[0][0]
    c2 = DrawCtx(msp, x0 + 30.0, (y0 + y1) / 2.0)
    c2.line((0.0, 0.0), (130.0, 0.0), layer=L_THIN)
    c2.text("X", (-4.0, 0.0), height=3.6)
    c2.text("O", (133.0, 0.0), height=3.6)
    av, bv, cv = (16.0, 10.0), (62.0, 46.0), (112.0, 18.0)
    ah, bh, ch = (16.0, -34.0), (62.0, -10.0), (112.0, -40.0)
    c2.poly([av, bv, cv], closed=True)
    c2.poly([ah, bh, ch], closed=True)
    for p1, p2, lbl_v, lbl_h in ((av, ah, "a'", "a"), (bv, bh, "b'", "b"), (cv, ch, "c'", "c")):
        c2.line(p1, p2, layer=L_THIN)
        draw_dot(c2, p1, lbl_v, -3.5, 2.5, r=0.65)
        draw_dot(c2, p2, lbl_h, -3.5, -3.2, r=0.65)
    mv = (av[0] + 0.45 * (bv[0] - av[0]), av[1] + 0.45 * (bv[1] - av[1]))
    nv = (bv[0] + 0.55 * (cv[0] - bv[0]), bv[1] + 0.55 * (cv[1] - bv[1]))
    mh = (mv[0], _y_at_x(ah, bh, mv[0]))
    nh = (nv[0], _y_at_x(bh, ch, nv[0]))
    c2.line(mv, nv, layer=L_THICK)
    c2.line(mh, nh, layer=L_THICK)
    c2.line(mv, mh, layer=L_THIN)
    c2.line(nv, nh, layer=L_THIN)
    draw_dot(c2, mv, "m'", -3.5, 2.5, r=0.65)
    draw_dot(c2, nv, "n'", 3.5, 2.5, r=0.65)
    draw_dot(c2, mh, "m", -3.5, -3.2, r=0.65)
    draw_dot(c2, nh, "n", 3.5, -3.2, r=0.65)

    # Q3 (TR): Point K on triangle ABC via auxiliary line A-K-1
    cell_label(msp, cells[0][1], "3.")
    x0, y0, x1, y1 = cells[0][1]
    c3 = DrawCtx(msp, (x0 + x1) / 2.0 + 10.0, (y0 + y1) / 2.0 + 4.0)
    draw_axes_3p(c3, 0.0, 0.0, lx=54.0, lz=44.0, ly=44.0)
    s = 1.4
    av, ah, aw = plot_point_3p(c3, 0, 0, 28, 8, 26, "a", scale=s, dot_r=0.65)
    bv, bh, bw = plot_point_3p(c3, 0, 0, 18, 24, 6, "b", scale=s, dot_r=0.65)
    cv, ch, cw = plot_point_3p(c3, 0, 0, 6, 12, 18, "c", scale=s, dot_r=0.65)
    c3.poly([av, bv, cv], closed=True)
    c3.poly([ah, bh, ch], closed=True)
    c3.poly([aw, bw, cw], closed=True)
    # K = 0.35 A + 0.35 B + 0.30 C (strictly on plane ABC)
    kx = 0.35 * 28 + 0.35 * 18 + 0.30 * 6
    ky = 0.35 * 8 + 0.35 * 24 + 0.30 * 12
    kz = 0.35 * 26 + 0.35 * 6 + 0.30 * 18
    kv, kh, kw = plot_point_3p(c3, 0, 0, kx, ky, kz, "k", scale=s, dot_r=0.75)
    p1v = _line_intersect(av, kv, bv, cv)
    p1h = (p1v[0], _y_at_x(bh, ch, p1v[0]))
    c3.line(av, p1v, layer=L_THIN)
    c3.line(p1v, p1h, layer=L_THIN)
    c3.line(ah, p1h, layer=L_THIN)
    draw_dot(c3, p1v, "1'", 3.0, -3.0, r=0.6)
    draw_dot(c3, p1h, "1", 3.0, -3.0, r=0.6)

    # Q4 (BL): Label faces Q, R, S on 3 views
    cell_label(msp, cells[1][0], "4.")
    x0, y0, x1, y1 = cells[1][0]
    c4 = DrawCtx(msp, x0 + 36.0, y0 + 18.0)
    L, H, W, gap = 64.0, 42.0, 34.0, 16.0
    fx, fy = 0.0, W + gap
    lx = L + gap
    # Front view
    c4.rect(0.0, fy, L, H)
    c4.line((0.0, fy + 16.0), (L, fy + 16.0))
    # Top view
    c4.rect(0.0, 0.0, L, W)
    c4.line((0.0, 16.0), (L, 16.0))
    # Left view (sloped front face R)
    c4.poly([(lx, fy), (lx + W, fy), (lx + W, fy + 16.0), (lx + 16.0, fy + H), (lx, fy + H)], closed=True)
    c4.text("q'", (-5.0, fy + 22.0), height=4.2)
    c4.text("r'", (32.0, fy + 28.0), height=4.2)
    c4.text("s'", (32.0, fy + 8.0), height=4.2)
    c4.text("q", (-5.0, 17.0), height=4.2)
    c4.text("r", (32.0, 8.0), height=4.2)
    c4.text("s", (32.0, -5.0), height=4.2)
    c4.text("q''", (lx + 14.0, fy + 16.0), height=4.2)
    c4.text("r''", (lx + 29.0, fy + 32.0), height=4.2)
    c4.text("s''", (lx + W + 5.0, fy + 8.0), height=4.2)

    # Q5 (BR): Label faces B, C on stepped block 3 views
    cell_label(msp, cells[1][1], "5.")
    x0, y0, x1, y1 = cells[1][1]
    c5 = DrawCtx(msp, x0 + 36.0, y0 + 18.0)
    L, H, W, gap = 64.0, 42.0, 34.0, 16.0
    fx, fy = 0.0, W + gap
    lx = L + gap
    c5.rect(0.0, fy, L, H)
    c5.line((0.0, fy + 20.0), (L, fy + 20.0))
    c5.rect(0.0, 0.0, L, W)
    c5.line((0.0, 16.0), (L, 16.0))
    c5.poly([(lx, fy), (lx + W, fy), (lx + W, fy + 20.0), (lx + 18.0, fy + 20.0), (lx + 18.0, fy + H), (lx, fy + H)], closed=True)
    c5.text("b'", (-5.0, fy + 22.0), height=4.2)
    c5.text("c'", (32.0, fy + 10.0), height=4.2)
    c5.text("b", (-5.0, 17.0), height=4.2)
    c5.text("c", (32.0, -5.0), height=4.2)
    c5.text("b''", (lx + 12.0, fy + 14.0), height=4.2)
    c5.text("c''", (lx + W + 5.0, fy + 10.0), height=4.2)

    return save_wb_sheet(doc, out_dir, "作业8", "P16")


def build_p17(out_dir: Path) -> list[Path]:
    """P17: 2-6 Q6-Q9 exact intersection & diagonal plane constructions."""
    doc, msp, cells = new_wb_sheet("HW8-P17", rows=2, cols=2)

    # Q6 (TL): Horizontal line EF at Z=18 and frontal line MN at Y=19 on triangle ABC
    cell_label(msp, cells[0][0], "6.")
    x0, y0, x1, y1 = cells[0][0]
    c6 = DrawCtx(msp, x0 + 28.0, (y0 + y1) / 2.0, show_dims=True)
    c6.line((0.0, 0.0), (132.0, 0.0), layer=L_THIN)
    c6.text("X", (-4.0, 0.0), height=3.6)
    c6.text("O", (135.0, 0.0), height=3.6)
    s = 1.6
    av, bv, cv = (18.0, 4 * s), (68.0, 28 * s), (108.0, 12 * s)
    ah, bh, ch = (18.0, -12 * s), (68.0, -28 * s), (108.0, -4 * s)
    c6.poly([av, bv, cv], closed=True)
    c6.poly([ah, bh, ch], closed=True)
    for p1, p2, lv, lh in ((av, ah, "a'", "a"), (bv, bh, "b'", "b"), (cv, ch, "c'", "c")):
        c6.line(p1, p2, layer=L_THIN)
        draw_dot(c6, p1, lv, -3.5, 2.5, r=0.6)
        draw_dot(c6, p2, lh, -3.5, -3.2, r=0.6)
    # EF at Z=18
    z18 = 18 * s
    ev = (_x_at_y(av, bv, z18), z18)
    fv = (_x_at_y(bv, cv, z18), z18)
    eh = (ev[0], _y_at_x(ah, bh, ev[0]))
    fh = (fv[0], _y_at_x(bh, ch, fv[0]))
    c6.line(ev, fv, layer=L_THICK)
    c6.line(eh, fh, layer=L_THICK)
    c6.line(ev, eh, layer=L_THIN)
    c6.line(fv, fh, layer=L_THIN)
    draw_dot(c6, ev, "e'", -3.5, 2.8, r=0.65)
    draw_dot(c6, fv, "f'", 3.5, 2.8, r=0.65)
    draw_dot(c6, eh, "e", -3.5, -3.5, r=0.65)
    draw_dot(c6, fh, "f", 3.5, -3.5, r=0.65)
    c6.dim_linear((118.0, 0.0), (118.0, z18), (124.0, z18 / 2.0), angle=90, text="18")
    # MN at Y=19
    y19 = -19 * s
    mh = (_x_at_y(ah, bh, y19), y19)
    nh = (_x_at_y(bh, ch, y19), y19)
    mv = (mh[0], _y_at_x(av, bv, mh[0]))
    nv = (nh[0], _y_at_x(bv, cv, nh[0]))
    c6.line(mh, nh, layer=L_THICK)
    c6.line(mv, nv, layer=L_THICK)
    c6.line(mv, mh, layer=L_THIN)
    c6.line(nv, nh, layer=L_THIN)
    draw_dot(c6, mh, "m", -3.5, -3.5, r=0.65)
    draw_dot(c6, nh, "n", 3.5, -3.5, r=0.65)
    draw_dot(c6, mv, "m'", -3.5, 2.8, r=0.65)
    draw_dot(c6, nv, "n'", 3.5, 2.8, r=0.65)
    c6.dim_linear((118.0, 0.0), (118.0, y19), (124.0, y19 / 2.0), angle=90, text="19")

    # Q7 (TR): Segment AB on triangle EFG via extended line 1-2
    cell_label(msp, cells[0][1], "7.")
    x0, y0, x1, y1 = cells[0][1]
    c7 = DrawCtx(msp, x0 + 28.0, (y0 + y1) / 2.0)
    c7.line((0.0, 0.0), (132.0, 0.0), layer=L_THIN)
    gv, fv, ev = (18.0, 12.0), (112.0, 12.0), (62.0, 48.0)
    gh, fh, eh = (18.0, -14.0), (112.0, -14.0), (62.0, -46.0)
    c7.poly([gv, fv, ev], closed=True)
    c7.poly([gh, fh, eh], closed=True)
    for p1, p2, lv, lh in ((gv, gh, "g'", "g"), (fv, fh, "f'", "f"), (ev, eh, "e'", "e")):
        c7.line(p1, p2, layer=L_THIN)
        draw_dot(c7, p1, lv, -3.5, 2.5, r=0.6)
        draw_dot(c7, p2, lh, -3.5, -3.2, r=0.6)
    p1v = (gv[0] + 0.45 * (ev[0] - gv[0]), gv[1] + 0.45 * (ev[1] - gv[1]))
    p2v = (ev[0] + 0.50 * (fv[0] - ev[0]), ev[1] + 0.50 * (fv[1] - ev[1]))
    av = (p1v[0] + 0.22 * (p2v[0] - p1v[0]), p1v[1] + 0.22 * (p2v[1] - p1v[1]))
    bv = (p1v[0] + 0.78 * (p2v[0] - p1v[0]), p1v[1] + 0.78 * (p2v[1] - p1v[1]))
    p1h = (p1v[0], _y_at_x(gh, eh, p1v[0]))
    p2h = (p2v[0], _y_at_x(eh, fh, p2v[0]))
    ah = (av[0], _y_at_x(p1h, p2h, av[0]))
    bh = (bv[0], _y_at_x(p1h, p2h, bv[0]))
    c7.line(p1v, p2v, layer=L_THIN)
    c7.line(p1h, p2h, layer=L_THIN)
    c7.line(p1v, p1h, layer=L_THIN)
    c7.line(p2v, p2h, layer=L_THIN)
    c7.line(av, bv, layer=L_THICK)
    c7.line(ah, bh, layer=L_THICK)
    c7.line(av, ah, layer=L_THIN)
    c7.line(bv, bh, layer=L_THIN)
    for pt, lbl, dy in ((p1v, "1'", 2.5), (p2v, "2'", 2.5), (p1h, "1", -3.2), (p2h, "2", -3.2), (av, "a'", 2.5), (bv, "b'", 2.5), (ah, "a", -3.2), (bh, "b", -3.2)):
        draw_dot(c7, pt, lbl, -2.5, dy, r=0.6)

    # Q8 (BL): Triangle ABC inside tilted rectangle DEFG via diagonal DF
    cell_label(msp, cells[1][0], "8.")
    x0, y0, x1, y1 = cells[1][0]
    c8 = DrawCtx(msp, x0 + 30.0, (y0 + y1) / 2.0)
    c8.line((0.0, 0.0), (130.0, 0.0), layer=L_THIN)
    dv, ev, fv, gv = (22.0, 44.0), (108.0, 44.0), (108.0, 10.0), (22.0, 10.0)
    gh, fh, eh, dh = (22.0, -10.0), (108.0, -10.0), (108.0, -44.0), (22.0, -44.0)
    c8.poly([dv, ev, fv, gv], closed=True)
    c8.poly([gh, fh, eh, dh], closed=True)
    c8.line(dv, fv, layer=L_THIN)
    c8.line(dh, fh, layer=L_THIN)
    for pt, lbl, dy in ((dv, "d'", 2.5), (ev, "e'", 2.5), (fv, "f'", -3.5), (gv, "g'", -3.5), (gh, "g", 2.5), (fh, "f", 2.5), (eh, "e", -3.5), (dh, "d", -3.5)):
        draw_dot(c8, pt, lbl, -3.0, dy, r=0.6)
    # Small triangle a'b'c' in V -> inverted abc in H via exact diagonal transfer
    av, bv, cv = (42.0, 18.0), (65.0, 36.0), (88.0, 18.0)
    c8.poly([av, bv, cv], closed=True)
    p1v = (_x_at_y(dv, fv, bv[1]), bv[1])
    p1h = (p1v[0], _y_at_x(dh, fh, p1v[0]))
    bh = (bv[0], p1h[1])
    p2v = (_x_at_y(dv, fv, av[1]), av[1])
    p2h = (p2v[0], _y_at_x(dh, fh, p2v[0]))
    ah, ch = (av[0], p2h[1]), (cv[0], p2h[1])
    c8.poly([ah, bh, ch], closed=True)
    for seg in ((bv, p1v), (p1v, p1h), (p1h, bh), (bv, bh), (av, p2v), (p2v, p2h), (p2h, ah), (av, ah), (cv, ch)):
        c8.line(seg[0], seg[1], layer=L_THIN)
    for pt, lbl, dy in ((av, "a'", -3.5), (bv, "b'", 2.8), (cv, "c'", -3.5), (ah, "a", 2.8), (bh, "b", -3.5), (ch, "c", 2.8), (p1v, "1'", 2.5), (p1h, "1", -3.2), (p2v, "2'", 2.5), (p2h, "2", 2.5)):
        draw_dot(c8, pt, lbl, 2.5, dy, r=0.6)

    # Q9 (BR): Complete V projection of planar quadrilateral ABCD via diagonals AC & BD
    cell_label(msp, cells[1][1], "9.")
    x0, y0, x1, y1 = cells[1][1]
    c9 = DrawCtx(msp, x0 + 28.0, (y0 + y1) / 2.0)
    c9.line((0.0, 0.0), (132.0, 0.0), layer=L_THIN)
    ah, bh, ch, dh = (18.0, -24.0), (54.0, -44.0), (112.0, -28.0), (68.0, -10.0)
    av, bv, dv = (18.0, 14.0), (54.0, 42.0), (68.0, 10.0)
    kh = _line_intersect(ah, ch, bh, dh)
    kv = (kh[0], _y_at_x(bv, dv, kh[0]))
    cv = (ch[0], _y_at_x(av, kv, ch[0]))
    c9.poly([ah, bh, ch, dh], closed=True)
    c9.poly([av, bv, cv, dv], closed=True)
    for seg in ((ah, ch), (bh, dh), (bv, dv), (av, cv), (kh, kv), (ah, av), (bh, bv), (ch, cv), (dh, dv)):
        c9.line(seg[0], seg[1], layer=L_THIN)
    for pt, lbl, dy in ((av, "a'", 2.5), (bv, "b'", 2.8), (cv, "c'", 2.5), (dv, "d'", -3.5), (kv, "k'", 2.5), (ah, "a", -3.2), (bh, "b", -3.5), (ch, "c", -3.2), (dh, "d", 2.5), (kh, "k", -3.2)):
        draw_dot(c9, pt, lbl, 2.5, dy, r=0.6)

    return save_wb_sheet(doc, out_dir, "作业8", "P17")


def build_hw6_to_8(out_dir: Path) -> list[Path]:
    outputs: list[Path] = []
    for fn in (build_p10, build_p11, build_p12, build_p13, build_p14, build_p15, build_p16, build_p17):
        outputs.extend(fn(out_dir))
    return outputs


if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "output"
    for p in build_hw6_to_8(root):
        print("Generated:", p)
