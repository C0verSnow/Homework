"""White-background GB-style CAD sheets for 作业9 (P18-21), 作业10 (P22-23), 作业11 (P24-25)."""

from __future__ import annotations

import math
from pathlib import Path

from cad_lib import L_CENTER, L_HIDDEN, L_THICK, L_THIN, DrawCtx
from wb_cad_common import (
    cell_label,
    draw_3view_guides,
    draw_dot,
    new_wb_sheet,
    save_wb_sheet,
)


# ---------------------------------------------------------------------------
# 作业9: P18, P19, P20, P21
# ---------------------------------------------------------------------------

def build_p18(out_dir: Path) -> list[Path]:
    """P18: 2-7 补绘平面体的三视图 (Q1-Q4, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW9-P18", rows=2, cols=2)

    # Q1: Regular pentagonal prism along X (L=28, scaled 1.6 -> 44.8)
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 46.0, 40.0, 42.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    draw_3view_guides(c, fx, fy, L, H, W, gap, with_axes=True)
    # W: regular pentagon (single apex up)
    h_sh = 0.618 * H
    bw = 0.618 * W
    b_off = (W - bw) / 2.0
    c.poly([(lx + b_off, fy), (lx + W - b_off, fy), (lx + W, fy + h_sh), (lx + W / 2.0, fy + H), (lx, fy + h_sh)], closed=True)
    # V: rect + shoulder solid line
    c.rect(0.0, fy, L, H)
    c.line((0.0, fy + h_sh), (L, fy + h_sh), layer=L_THICK)
    # H: rect + center apex solid line + 2 symmetric hidden base lines
    c.rect(0.0, 0.0, L, W)
    c.line((0.0, W / 2.0), (L, W / 2.0), layer=L_THICK)
    c.line((0.0, b_off), (L, b_off), layer=L_HIDDEN)
    c.line((0.0, W - b_off), (L, W - b_off), layer=L_HIDDEN)

    # Q2: C-channel prism along Y (D=20 -> 34)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 48.0, 42.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    tw, tf = 0.35 * L, 0.275 * H
    draw_3view_guides(c, fx, fy, L, H, W, gap, with_axes=True)
    # V: C-shape opening right
    c.poly([(0, fy), (L, fy), (L, fy + tf), (tw, fy + tf), (tw, fy + H - tf), (L, fy + H - tf), (L, fy + H), (0, fy + H)], closed=True)
    # H: rect + hidden web inner face
    c.rect(0.0, 0.0, L, W)
    c.line((tw, 0.0), (tw, W), layer=L_HIDDEN)
    # W: rect + 2 hidden slot walls
    c.rect(lx, fy, W, H)
    c.line((lx, fy + tf), (lx + W, fy + tf), layer=L_HIDDEN)
    c.line((lx, fy + H - tf), (lx + W, fy + H - tf), layer=L_HIDDEN)

    # Q3: Frustum of square pyramid + triangular prism (both H=20 -> 36)
    cell_label(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 32.0, y0 + 16.0)
    L1, L2, H, W, gap = 36.0, 26.0, 36.0, 36.0, 16.0
    L = L1 + L2
    fx, fy, lx = 0.0, W + gap, L + gap
    ins = 9.0
    draw_3view_guides(c, fx, fy, L, H, W, gap, with_axes=True)
    # H: frustum (left) + triangle (right)
    c.rect(0.0, 0.0, L1, W)
    c.rect(ins, ins, L1 - 2 * ins, W - 2 * ins)
    for p1, p2 in [((0, 0), (ins, ins)), ((L1, 0), (L1 - ins, ins)), ((L1, W), (L1 - ins, W - ins)), ((0, W), (ins, W - ins))]:
        c.line(p1, p2)
    c.poly([(L1, 0.0), (L, W / 2.0), (L1, W)], closed=False)
    # V: trapezoid (left) + rect (right)
    c.poly([(0, fy), (L1, fy), (L1 - ins, fy + H), (ins, fy + H)], closed=True)
    c.poly([(L1, fy), (L, fy), (L, fy + H), (L1, fy + H)], closed=True)
    # W: outer rect + visible frustum sloped edges + center hidden apex edge
    c.rect(lx, fy, W, H)
    c.line((lx, fy), (lx + ins, fy + H))
    c.line((lx + W, fy), (lx + W - ins, fy + H))
    c.line((lx + W / 2.0, fy), (lx + W / 2.0, fy + H), layer=L_HIDDEN)

    # Q4: Horizontal triangular prism (front half, H=15 -> 27) + rotated square pyramid (H=20 -> 36)
    cell_label(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 32.0, y0 + 16.0)
    L1, L2, H, H1, W, gap = 26.0, 36.0, 36.0, 27.0, 36.0, 16.0
    L = L1 + L2
    fx, fy, lx = 0.0, W + gap, L + gap
    draw_3view_guides(c, fx, fy, L, H, W, gap, with_axes=True)
    # H: prism on front half y in [0, W/2], pyramid diamond on right [L1, L] x [0, W]
    c.rect(0.0, 0.0, L1, W / 2.0)
    c.line((L1 / 2.0, 0.0), (L1 / 2.0, W / 2.0))
    px = L1 + L2 / 2.0
    c.poly([(L1, W / 2.0), (px, 0.0), (L, W / 2.0), (px, W)], closed=True)
    c.line((L1, W / 2.0), (L, W / 2.0))
    c.line((px, 0.0), (px, W))
    # V: left triangle H1 + right triangle H with vertical center ridge
    c.poly([(0.0, fy), (L1, fy), (L1 / 2.0, fy + H1)], closed=True)
    c.poly([(L1, fy), (L, fy), (px, fy + H)], closed=True)
    c.line((px, fy), (px, fy + H))
    # W: full pyramid + front-half visible prism rect [lx+W/2 .. lx+W, fy..fy+H1]
    c.rect(lx + W / 2.0, fy, W / 2.0, H1)
    c.line((lx, fy), (lx + W / 2.0, fy))
    c.line((lx, fy), (lx + W / 2.0, fy + H))
    c.line((lx + W / 2.0, fy + H1), (lx + W / 2.0, fy + H))
    # Right sloped edge of pyramid: upper part solid, lower part inside prism hidden
    x_int = lx + W / 2.0 + (W / 2.0) * (1.0 - H1 / H)
    c.line((lx + W / 2.0, fy + H), (x_int, fy + H1), layer=L_THICK)
    c.line((x_int, fy + H1), (lx + W, fy), layer=L_HIDDEN)

    return save_wb_sheet(doc, out_dir, "作业9", "P18")


def build_p19(out_dir: Path) -> list[Path]:
    """P19: 2-8 补绘平面体的第三面投影 (Q1-Q6, 2x3)."""
    doc, msp, cells = new_wb_sheet("HW9-P19", rows=2, cols=3)

    # Q1: T-prism (V, H -> W)
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 18.0, y0 + 16.0)
    L, H, W, gap = 42.0, 38.0, 32.0, 14.0
    fx, fy, lx = 0.0, W + gap, L + gap
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, H); c.line((14, fy), (14, fy + H)); c.line((28, fy), (28, fy + H))
    c.poly([(0, W), (L, W), (L, W - 14), (28, W - 14), (28, 0), (14, 0), (14, W - 14), (0, W - 14)], closed=True)
    c.rect(lx, fy, W, H); c.line((lx + 14, fy), (lx + 14, fy + H))

    # Q2: Vertical-back frustum (V, H -> W)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 18.0, y0 + 16.0)
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L - 10, fy + H), (10, fy + H)], closed=True)
    c.rect(0, 0, L, W); c.rect(10, W - 16, L - 20, 16)
    c.line((0, 0), (10, W - 16)); c.line((L, 0), (L - 10, W - 16))
    c.poly([(lx, fy), (lx + W, fy), (lx + 16, fy + H), (lx, fy + H)], closed=True)

    # Q3: Ridge frustum (V, H -> W)
    cell_label(msp, cells[0][2], "3.")
    x0, y0, _, _ = cells[0][2]
    c = DrawCtx(msp, x0 + 18.0, y0 + 16.0)
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L - 10, fy + H), (10, fy + H)], closed=True)
    c.rect(0, 0, L, W); c.line((10, W / 2), (L - 10, W / 2))
    for p1, p2 in [((0, 0), (10, W / 2)), ((0, W), (10, W / 2)), ((L, 0), (L - 10, W / 2)), ((L, W), (L - 10, W / 2))]:
        c.line(p1, p2)
    c.poly([(lx, fy), (lx + W, fy), (lx + W / 2, fy + H)], closed=True)

    # Q4: Z-prism (V, W -> H)
    cell_label(msp, cells[1][0], "4.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 18.0, y0 + 16.0)
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy + H), (28, fy + H), (28, fy + 14), (L, fy + 14), (L, fy), (14, fy), (14, fy + H - 14), (0, fy + H - 14)], closed=True)
    c.rect(lx, fy, W, H); c.line((lx, fy + 14), (lx + W, fy + 14)); c.line((lx, fy + H - 14), (lx + W, fy + H - 14))
    c.rect(0, 0, L, W); c.line((14, 0), (14, W), layer=L_HIDDEN); c.line((28, 0), (28, W), layer=L_THICK)

    # Q5: Dovetail boss on base (V, W -> H)
    cell_label(msp, cells[1][1], "5.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 18.0, y0 + 16.0)
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + 14), (30, fy + 14), (36, fy + H), (6, fy + H), (12, fy + 14), (0, fy + 14)], closed=True)
    c.rect(lx, fy, W, H); c.line((lx, fy + 14), (lx + W, fy + 14))
    c.rect(0, 0, L, W)
    c.line((6, 0), (6, W), layer=L_THICK); c.line((36, 0), (36, W), layer=L_THICK)
    c.line((12, 0), (12, W), layer=L_HIDDEN); c.line((30, 0), (30, W), layer=L_HIDDEN)

    # Q6: Regular hexagonal pyramid (V, H -> W)
    cell_label(msp, cells[1][2], "6.")
    x0, y0, _, _ = cells[1][2]
    c = DrawCtx(msp, x0 + 18.0, y0 + 16.0)
    R = 19.0
    L6, W6 = 2 * R, math.sqrt(3) * R
    fx6, fy6, lx6 = 0.0, W6 + gap, L6 + gap
    draw_3view_guides(c, fx6, fy6, L6, H, W6, gap)
    c.poly([(0, fy6), (L6, fy6), (R, fy6 + H)], closed=True)
    c.line((R / 2, fy6), (R, fy6 + H)); c.line((1.5 * R, fy6), (R, fy6 + H))
    hpts = [(R + R * math.cos(math.radians(k * 60)), W6 / 2 + R * math.sin(math.radians(k * 60))) for k in range(6)]
    c.poly(hpts, closed=True)
    for p in hpts:
        c.line((R, W6 / 2), p)
    # W: isosceles triangle + 2 symmetric ridges at 1/4 and 3/4 of base
    c.poly([(lx6, fy6), (lx6 + W6, fy6), (lx6 + W6 / 2, fy6 + H)], closed=True)
    c.line((lx6 + W6 / 4, fy6), (lx6 + W6 / 2, fy6 + H))
    c.line((lx6 + 3 * W6 / 4, fy6), (lx6 + W6 / 2, fy6 + H))

    return save_wb_sheet(doc, out_dir, "作业9", "P19")


def build_p20(out_dir: Path) -> list[Path]:
    """P20: 2-9 补绘曲面体的三视图 (Q1-Q4, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW9-P20", rows=2, cols=2)

    # Q1: Vertical cone (H=20 -> 36)
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    D, H, gap = 38.0, 38.0, 16.0
    fx, fy, lx = 0.0, D + gap, D + gap
    draw_3view_guides(c, fx, fy, D, H, D, gap, with_axes=True)
    c.circle((D / 2, D / 2), D / 2); c.center_cross((D / 2, D / 2), D / 2)
    c.poly([(0, fy), (D, fy), (D / 2, fy + H)], closed=True)
    c.line((D / 2, fy - 3), (D / 2, fy + H + 3), layer=L_CENTER)
    c.poly([(lx, fy), (lx + D, fy), (lx + D / 2, fy + H)], closed=True)
    c.line((lx + D / 2, fy - 3), (lx + D / 2, fy + H + 3), layer=L_CENTER)

    # Q2: Horizontal hollow cylinder (L=20 -> 38)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    L, D, d_in, gap = 38.0, 38.0, 20.0, 16.0
    fx, fy, lx = 0.0, D + gap, L + gap
    draw_3view_guides(c, fx, fy, L, D, D, gap, with_axes=True)
    c.circle((lx + D / 2, fy + D / 2), D / 2); c.circle((lx + D / 2, fy + D / 2), d_in / 2)
    c.center_cross((lx + D / 2, fy + D / 2), D / 2)
    for y0_box in (fy, 0.0):
        c.rect(0, y0_box, L, D)
        c.line((-3, y0_box + D / 2), (L + 3, y0_box + D / 2), layer=L_CENTER)
        c.line((0, y0_box + (D - d_in) / 2), (L, y0_box + (D - d_in) / 2), layer=L_HIDDEN)
        c.line((0, y0_box + (D + d_in) / 2), (L, y0_box + (D + d_in) / 2), layer=L_HIDDEN)

    # Q3: Horizontal frustum along Y (small circle in front)
    cell_label(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    D, d_sm, W, gap = 40.0, 22.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, D + gap
    off = (D - d_sm) / 2.0
    draw_3view_guides(c, fx, fy, D, D, W, gap, with_axes=True)
    c.circle((D / 2, fy + D / 2), D / 2); c.circle((D / 2, fy + D / 2), d_sm / 2)
    c.center_cross((D / 2, fy + D / 2), D / 2)
    # H: top(rear)=D, bottom(front)=d_sm
    c.poly([(0, W), (D, W), (D - off, 0), (off, 0)], closed=True)
    c.line((D / 2, -3), (D / 2, W + 3), layer=L_CENTER)
    # W: left(rear)=D, right(front)=d_sm
    c.poly([(lx, fy), (lx, fy + D), (lx + W, fy + D - off), (lx + W, fy + off)], closed=True)
    c.line((lx - 3, fy + D / 2), (lx + W + 3, fy + D / 2), layer=L_CENTER)

    # Q4: Hemisphere (rear) + cylinder (front)
    cell_label(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    R, r_cyl, lc, gap = 20.0, 10.0, 18.0, 16.0
    D, W = 2 * R, R + lc
    fx, fy, lx = 0.0, W + gap, D + gap
    draw_3view_guides(c, fx, fy, D, D, W, gap, with_axes=True)
    c.circle((R, fy + R), R); c.circle((R, fy + R), r_cyl); c.center_cross((R, fy + R), R)
    # H: rear semicircle + front cylinder rect
    c.arc((R, lc), R, 0.0, 180.0)
    c.line((0, lc), (D, lc))
    c.poly([(R - r_cyl, lc), (R - r_cyl, 0), (R + r_cyl, 0), (R + r_cyl, lc)], closed=False)
    c.line((R, -3), (R, W + 3), layer=L_CENTER)
    # W: left semicircle + right cylinder rect
    c.arc((lx + R, fy + R), R, 90.0, 270.0)
    c.line((lx + R, fy), (lx + R, fy + D))
    c.poly([(lx + R, fy + R - r_cyl), (lx + W, fy + R - r_cyl), (lx + W, fy + R + r_cyl), (lx + R, fy + R + r_cyl)], closed=False)
    c.line((lx - 3, fy + R), (lx + W + 3, fy + R), layer=L_CENTER)

    return save_wb_sheet(doc, out_dir, "作业9", "P20")


def build_p21(out_dir: Path) -> list[Path]:
    """P21: 2-10 补绘曲面体的第三面投影 (Q1-Q6, 2x3)."""
    doc, msp, cells = new_wb_sheet("HW9-P21", rows=2, cols=3)

    # Q1: Horizontal frustum (V, W -> H)
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 18.0, y0 + 16.0)
    L, D, d_sm, gap = 42.0, 34.0, 18.0, 14.0
    off = (D - d_sm) / 2.0
    fx, fy, lx = 0.0, D + gap, L + gap
    draw_3view_guides(c, fx, fy, L, D, D, gap)
    c.poly([(0, fy + off), (L, fy), (L, fy + D), (0, fy + D - off)], closed=True)
    c.line((-3, fy + D / 2), (L + 3, fy + D / 2), layer=L_CENTER)
    c.circle((lx + D / 2, fy + D / 2), D / 2); c.circle((lx + D / 2, fy + D / 2), d_sm / 2)
    c.center_cross((lx + D / 2, fy + D / 2), D / 2)
    c.poly([(0, off), (L, 0), (L, D), (0, D - off)], closed=True)
    c.line((-3, D / 2), (L + 3, D / 2), layer=L_CENTER)

    # Q2: Upper hemisphere (V, W -> H)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 20.0, y0 + 16.0)
    R, gap = 18.0, 14.0
    D = 2 * R
    fx, fy, lx = 0.0, D + gap, D + gap
    draw_3view_guides(c, fx, fy, D, R, D, gap)
    c.arc((R, fy), R, 0, 180); c.line((0, fy), (D, fy)); c.line((R, fy - 3), (R, fy + R + 3), layer=L_CENTER)
    c.arc((lx + R, fy), R, 0, 180); c.line((lx, fy), (lx + D, fy)); c.line((lx + R, fy - 3), (lx + R, fy + R + 3), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R)

    # Q3: Quarter cone (axis at rear-right) (V, H -> W)
    cell_label(msp, cells[0][2], "3.")
    x0, y0, _, _ = cells[0][2]
    c = DrawCtx(msp, x0 + 22.0, y0 + 16.0)
    R, H, gap = 28.0, 36.0, 14.0
    fx, fy, lx = 0.0, R + gap, R + gap
    draw_3view_guides(c, fx, fy, R, H, R, gap)
    c.poly([(0, fy), (R, fy), (R, fy + H)], closed=True)
    c.arc((R, R), R, 180.0, 270.0); c.line((0, R), (R, R)); c.line((R, 0), (R, R))
    c.poly([(lx, fy), (lx + R, fy), (lx, fy + H)], closed=True)

    # Q4: Short cylinder + frustum (V, H -> W)
    cell_label(msp, cells[1][0], "4.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 20.0, y0 + 16.0)
    D, d_t, h1, H, gap = 36.0, 18.0, 12.0, 36.0, 14.0
    off = (D - d_t) / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    for bx in (0.0, lx):
        c.poly([(bx, fy), (bx + D, fy), (bx + D, fy + h1), (bx + D - off, fy + H), (bx + off, fy + H), (bx, fy + h1)], closed=True)
        c.line((bx, fy + h1), (bx + D, fy + h1))
        c.line((bx + D / 2, fy - 3), (bx + D / 2, fy + H + 3), layer=L_CENTER)
    c.circle((D / 2, D / 2), D / 2); c.circle((D / 2, D / 2), d_t / 2); c.center_cross((D / 2, D / 2), D / 2)

    # Q5: Frustum + upper hemisphere (V, H -> W)
    cell_label(msp, cells[1][1], "5.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 20.0, y0 + 16.0)
    D, d_m, h1, gap = 36.0, 22.0, 22.0, 14.0
    H = h1 + d_m / 2.0
    off = (D - d_m) / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    for bx in (0.0, lx):
        c.poly([(bx, fy), (bx + D, fy), (bx + D - off, fy + h1), (bx + off, fy + h1)], closed=True)
        c.arc((bx + D / 2, fy + h1), d_m / 2, 0, 180)
        c.line((bx + D / 2, fy - 3), (bx + D / 2, fy + H + 3), layer=L_CENTER)
    c.circle((D / 2, D / 2), D / 2); c.circle((D / 2, D / 2), d_m / 2); c.center_cross((D / 2, D / 2), D / 2)

    # Q6: Short cylinder + dome-top cylinder (tangent, no seam line at dome!) (V, H -> W)
    cell_label(msp, cells[1][2], "6.")
    x0, y0, _, _ = cells[1][2]
    c = DrawCtx(msp, x0 + 20.0, y0 + 16.0)
    D, d_m, h1, h2, gap = 36.0, 20.0, 12.0, 26.0, 14.0
    H = h2 + d_m / 2.0
    off = (D - d_m) / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    for bx in (0.0, lx):
        c.rect(bx, fy, D, h1)
        c.line((bx + off, fy + h1), (bx + off, fy + h2))
        c.line((bx + D - off, fy + h1), (bx + D - off, fy + h2))
        c.arc((bx + D / 2, fy + h2), d_m / 2, 0, 180)
        c.line((bx + D / 2, fy - 3), (bx + D / 2, fy + H + 3), layer=L_CENTER)
    c.circle((D / 2, D / 2), D / 2); c.circle((D / 2, D / 2), d_m / 2); c.center_cross((D / 2, D / 2), D / 2)

    return save_wb_sheet(doc, out_dir, "作业9", "P21")


# ---------------------------------------------------------------------------
# 作业10: P22, P23
# ---------------------------------------------------------------------------

def build_p22(out_dir: Path) -> list[Path]:
    """P22: 2-11 补绘平面体第三面投影及表面取点 (Q1-Q4, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW10-P22", rows=2, cols=2)

    # Q1: Trapezoidal horizontal prism + points a (left slope), b (top), c (front face)
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 58.0, 38.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L - 12, fy + H), (14, fy + H)], closed=True)
    c.rect(0, 0, L, W); c.line((14, 0), (14, W)); c.line((L - 12, 0), (L - 12, W))
    c.rect(lx, fy, W, H)
    # Points
    # a on left slope: x=8 -> z = H * 8/14, y=10 (front half -> W x = lx + W - 10)
    za = H * (8.0 / 14.0)
    draw_dot(c, (8.0, fy + za), "a'", -3.5, 2.5); draw_dot(c, (8.0, 10.0), "a", -3.5, -3.0); draw_dot(c, (lx + W - 10.0, fy + za), "a''", 3.5, 2.5)
    # b on top: x=30, y=24 (rear half -> W x = lx + W - 24)
    draw_dot(c, (30.0, fy + H), "b'", 0.0, 3.2); draw_dot(c, (30.0, 24.0), "b", 3.0, 2.0); draw_dot(c, (lx + W - 24.0, fy + H), "b''", 0.0, 3.2)
    # c on front face: x=34, z=16, y=0 (frontmost -> W right edge lx+W)
    draw_dot(c, (34.0, fy + 16.0), "c'", 3.0, 2.5); draw_dot(c, (34.0, 0.0), "c", 3.0, -3.5); draw_dot(c, (lx + W, fy + 16.0), "c''", 4.0, 2.5)

    # Q2: Regular hexagonal prism + a', b', (c'), d
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    R, H, gap = 22.0, 40.0, 16.0
    L, W = 2 * R, math.sqrt(3) * R
    fx, fy, lx = 0.0, W + gap, L + gap
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, H); c.line((R / 2, fy), (R / 2, fy + H)); c.line((1.5 * R, fy), (1.5 * R, fy + H))
    hpts = [(R + R * math.cos(math.radians(k * 60)), W / 2 + R * math.sin(math.radians(k * 60))) for k in range(6)]
    c.poly(hpts, closed=True)
    c.rect(lx, fy, W, H); c.line((lx + W / 2, fy), (lx + W / 2, fy + H))
    # a on leftmost edge
    draw_dot(c, (0, fy + 26), "a'", -4.0, 2.0); draw_dot(c, (0, W / 2), "a", -4.0, 2.0); draw_dot(c, (lx + W / 2, fy + 26), "a''", 4.0, 2.0)
    # b on front face
    draw_dot(c, (24, fy + 16), "b'", 3.0, 2.0); draw_dot(c, (24, 0), "b", 3.0, -3.5); draw_dot(c, (lx + W, fy + 16), "b''", 4.0, 2.0)
    # (c) on rear-right oblique face
    draw_dot(c, (38, fy + 22), "(c')", 5.0, 2.0); draw_dot(c, (38, W - (38 - 1.5 * R) * math.sqrt(3)), "c", 3.5, 2.5)
    yc_rear = (38 - 1.5 * R) * math.sqrt(3)
    draw_dot(c, (lx + yc_rear, fy + 22), "(c'')", -6.5, 2.5)
    # d on top face
    draw_dot(c, (16, fy + H), "d'", 0.0, 3.2); draw_dot(c, (16, W * 0.72), "d", 3.0, 2.0); draw_dot(c, (lx + W * 0.28, fy + H), "d''", 0.0, 3.2)

    # Q3: Regular pentagonal pyramid (front edge horizontal, single vertex rear)
    cell_label(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    R, H, gap = 21.0, 40.0, 16.0
    # Regular pentagon vertices with apex at 90 deg (rear/top in H)
    raw = [(R * math.cos(math.radians(90 + k * 72)), R * math.sin(math.radians(90 + k * 72))) for k in range(5)]
    min_x, max_x = min(p[0] for p in raw), max(p[0] for p in raw)
    min_y, max_y = min(p[1] for p in raw), max(p[1] for p in raw)
    L, W = max_x - min_x, max_y - min_y
    pts_h = [(p[0] - min_x, p[1] - min_y) for p in raw]
    cx_p, cy_p = -min_x, -min_y
    fx, fy, lx = 0.0, W + gap, L + gap
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly(pts_h, closed=True)
    for p in pts_h:
        c.line((cx_p, cy_p), p)
    # V: outer triangle + 2 front ridges (solid) + rear center ridge (hidden)
    c.poly([(0, fy), (L, fy), (cx_p, fy + H)], closed=True)
    c.line((pts_h[2][0], fy), (cx_p, fy + H), layer=L_THICK)
    c.line((pts_h[3][0], fy), (cx_p, fy + H), layer=L_THICK)
    c.line((cx_p, fy), (cx_p, fy + H), layer=L_HIDDEN)
    # W: apex at x_w = lx + (W - cy_p), shoulder ridge at x_sh = lx + (W - pts_h[1][1])
    xw_apex = lx + (W - cy_p)
    xw_sh = lx + (W - pts_h[1][1])
    c.poly([(lx, fy), (lx + W, fy), (xw_apex, fy + H)], closed=True)
    c.line((xw_sh, fy), (xw_apex, fy + H), layer=L_THICK)
    # Representative surface points a, b, c, d
    # a on front face (t=0.45 from apex)
    draw_dot(c, (cx_p + 2, fy + 0.55 * H), "a'", 3.5, 2.0)
    ya_h = cy_p - 0.45 * cy_p
    draw_dot(c, (cx_p + 2, ya_h), "a", 3.5, -2.5)
    draw_dot(c, (lx + W - ya_h, fy + 0.55 * H), "a''", 4.0, 2.0)
    # d on rear center ridge (t=0.55 from apex)
    draw_dot(c, (cx_p, fy + 0.45 * H), "(d')", -5.5, 2.0)
    yd_h = cy_p + 0.55 * (W - cy_p)
    draw_dot(c, (cx_p, yd_h), "d", 3.5, 2.0)
    draw_dot(c, (lx + W - yd_h, fy + 0.45 * H), "d''", -4.5, 2.0)

    # Q4: Rotated 45-deg square frustum + a', (b'), c
    cell_label(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    D, d_t, H, gap = 42.0, 20.0, 38.0, 16.0
    fx, fy, lx = 0.0, D + gap, D + gap
    off = (D - d_t) / 2.0
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    for bx in (0.0, lx):
        c.poly([(bx, fy), (bx + D, fy), (bx + D - off, fy + H), (bx + off, fy + H)], closed=True)
        c.line((bx + D / 2, fy), (bx + D / 2, fy + H))
    c.poly([(0, D / 2), (D / 2, 0), (D, D / 2), (D / 2, D)], closed=True)
    c.poly([(off, D / 2), (D / 2, off), (D - off, D / 2), (D / 2, D - off)], closed=True)
    c.line((0, D / 2), (off, D / 2)); c.line((D, D / 2), (D - off, D / 2))
    c.line((D / 2, 0), (D / 2, off)); c.line((D / 2, D), (D / 2, D - off))
    # a on front center ridge (z = 0.5H)
    ra = 0.5 * (D / 2 + d_t / 2)
    draw_dot(c, (D / 2, fy + 0.5 * H), "a'", 3.5, 2.0)
    draw_dot(c, (D / 2, D / 2 - ra), "a", 3.5, -2.5)
    draw_dot(c, (lx + D / 2 + ra, fy + 0.5 * H), "a''", 4.0, 2.0)
    # c on front-left face (z = 0.4H)
    rc = D / 2 - 0.4 * off
    draw_dot(c, (D / 2 - 0.5 * rc, fy + 0.4 * H), "c'", -3.5, 2.0)
    draw_dot(c, (D / 2 - 0.5 * rc, D / 2 - 0.5 * rc), "c", -3.5, -3.0)
    draw_dot(c, (lx + D / 2 + 0.5 * rc, fy + 0.4 * H), "c''", 3.5, 2.0)

    return save_wb_sheet(doc, out_dir, "作业10", "P22")


def build_p23(out_dir: Path) -> list[Path]:
    """P23: 2-12 补绘曲面体第三面投影及表面取点 (Q1-Q4, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW10-P23", rows=2, cols=2)

    # Q1: Vertical cylinder + a, b, (c''), d
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    R, H, gap = 19.0, 38.0, 16.0
    D = 2 * R
    fx, fy, lx = 0.0, D + gap, D + gap
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    for bx in (0.0, lx):
        c.rect(bx, fy, D, H); c.line((bx + R, fy - 3), (bx + R, fy + H + 3), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R)
    # a on front-left (-135 deg)
    xa, ya = R + R * math.cos(math.radians(-135)), R + R * math.sin(math.radians(-135))
    draw_dot(c, (xa, fy + 26), "a'", -3.5, 2.0); draw_dot(c, (xa, ya), "a", -4.0, -3.0); draw_dot(c, (lx + D - ya, fy + 26), "a''", 3.5, 2.0)
    # b on frontmost
    draw_dot(c, (R, fy + 16), "b'", 3.5, 2.0); draw_dot(c, (R, 0), "b", 3.5, -3.2); draw_dot(c, (lx + D, fy + 16), "b''", 4.0, 2.0)
    # c on rightmost
    draw_dot(c, (D, fy + 22), "c'", 3.5, 2.0); draw_dot(c, (D, R), "c", 3.5, 2.0); draw_dot(c, (lx + R, fy + 22), "(c'')", -6.5, 2.0)
    # d on bottom
    draw_dot(c, (R - 6, fy), "d'", -3.5, -3.5); draw_dot(c, (R - 6, R + 6), "(d)", -5.0, 2.5); draw_dot(c, (lx + R - 6, fy), "d''", 3.0, -3.5)

    # Q2: Horizontal 1/4 frustum (upper-front quadrant)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, R1, R2, gap = 46.0, 16.0, 32.0, 16.0
    fx, fy, lx = 0.0, R2 + gap, L + gap
    draw_3view_guides(c, fx, fy, L, R2, R2, gap)
    # V: right trapezoid
    c.poly([(0, fy), (L, fy), (L, fy + R2), (0, fy + R1)], closed=True)
    # H: right trapezoid (rear straight at y=R2, front sloped)
    c.poly([(0, R2), (L, R2), (L, 0), (0, R2 - R1)], closed=True)
    # W: 2 quarter arcs (center at lx, fy)
    c.arc((lx, fy), R2, 0, 90); c.arc((lx, fy), R1, 0, 90)
    c.line((lx, fy), (lx + R2, fy)); c.line((lx, fy), (lx, fy + R2))
    # Point b on curved surface at x = L/2 -> R_mid = (R1+R2)/2 = 24, Y_B = 14 -> z_B = sqrt(24^2 - 14^2)
    rm = (R1 + R2) / 2.0
    yb = 14.0
    zb = math.sqrt(rm * rm - yb * yb)
    draw_dot(c, (L / 2, fy + zb), "b'", 3.0, 2.5); draw_dot(c, (L / 2, R2 - yb), "b", 3.0, -3.0); draw_dot(c, (lx + yb, fy + zb), "b''", 3.5, 2.5)
    # a on front bottom sloped edge at x = L/3
    ra = R1 + (R2 - R1) / 3.0
    draw_dot(c, (L / 3, fy), "a'", 0, -3.8); draw_dot(c, (L / 3, R2 - ra), "a", -3.5, -3.2); draw_dot(c, (lx + ra, fy), "a''", 0, -3.8)
    # c on right large end face
    draw_dot(c, (L, fy + 18), "c'", 3.5, 2.0); draw_dot(c, (L, R2 - 12), "c", 3.5, 2.0); draw_dot(c, (lx + 12, fy + 18), "(c'')", 5.5, 2.0)

    # Q3: Horizontal cone (apex left, base right)
    cell_label(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, R, gap = 46.0, 19.0, 16.0
    D = 2 * R
    fx, fy, lx = 0.0, D + gap, L + gap
    draw_3view_guides(c, fx, fy, L, D, D, gap)
    c.poly([(0, fy + R), (L, fy), (L, fy + D)], closed=True); c.line((-3, fy + R), (L + 3, fy + R), layer=L_CENTER)
    c.poly([(0, R), (L, 0), (L, D)], closed=True); c.line((-3, R), (L + 3, R), layer=L_CENTER)
    c.circle((lx + R, fy + R), R); c.center_cross((lx + R, fy + R), R)
    # a on bottom generator (x=0.6L)
    ra = 0.6 * R
    draw_dot(c, (0.6 * L, fy + R - ra), "a'", -3.5, -3.2); draw_dot(c, (0.6 * L, R), "(a)", -4.5, 2.8); draw_dot(c, (lx + R, fy + R - ra), "a''", 4.0, -2.0)
    # b on front-upper surface (x=0.72L, r=0.72R, z=+7)
    rb = 0.72 * R
    zb = 7.0
    yb = math.sqrt(rb * rb - zb * zb)
    draw_dot(c, (0.72 * L, fy + R + zb), "b'", -3.5, 2.5); draw_dot(c, (0.72 * L, R - yb), "b", -3.5, -3.2); draw_dot(c, (lx + R + yb, fy + R + zb), "b''", 4.0, 2.0)

    # Q4: Upper hemisphere + a', b, (c')/(c'')
    cell_label(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    R, gap = 20.0, 16.0
    D = 2 * R
    fx, fy, lx = 0.0, D + gap, D + gap
    draw_3view_guides(c, fx, fy, D, R, D, gap)
    c.arc((R, fy), R, 0, 180); c.line((0, fy), (D, fy)); c.line((R, fy - 3), (R, fy + R + 3), layer=L_CENTER)
    c.arc((lx + R, fy), R, 0, 180); c.line((lx, fy), (lx + D, fy)); c.line((lx + R, fy - 3), (lx + R, fy + R + 3), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R)
    # a on left profile circle (z=12)
    xa = R - math.sqrt(R * R - 12 * 12)
    draw_dot(c, (xa, fy + 12), "a'", -4.0, 2.5); draw_dot(c, (xa, R), "a", -3.5, -3.5); draw_dot(c, (lx + R, fy + 12), "a''", 4.0, 2.0)
    # b on front meridian (y_front = 13 -> z = sqrt(R^2 - 13^2))
    zb = math.sqrt(R * R - 13 * 13)
    draw_dot(c, (R, fy + zb), "b'", 3.5, 2.5); draw_dot(c, (R, R - 13), "b", 3.5, -3.0); draw_dot(c, (lx + R + 13, fy + zb), "b''", 4.0, 2.0)
    # c in rear-right quadrant (dx=9, dy_rear=10 -> z = sqrt(R^2 - 81 - 100))
    zc = math.sqrt(R * R - 81 - 100)
    draw_dot(c, (R + 9, fy + zc), "(c')", 5.0, 2.0); draw_dot(c, (R + 9, R + 10), "c", 3.5, 2.5); draw_dot(c, (lx + R - 10, fy + zc), "(c'')", -6.5, 2.0)

    return save_wb_sheet(doc, out_dir, "作业10", "P23")


# ---------------------------------------------------------------------------
# 作业11: P24, P25
# ---------------------------------------------------------------------------

def build_p24(out_dir: Path) -> list[Path]:
    """P24: 2-13 绘制立体的表面交线1 (Q1-Q4, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW11-P24", rows=2, cols=2)

    # Q1: Rotated square pyramid cut by inclined plane (left low -> right high)
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    D, H, gap = 42.0, 42.0, 16.0
    R = D / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    # Cut plane: z = 14 + (x / D) * 18 -> intersects left ridge at t1, mid ridges at t24, right ridge at t3
    # Left ridge: x = R*(1-z/H) => z1 = 14 + 0.5*(1-z1/42)*18 -> solve cleanly:
    z_l, z_m, z_r = 16.0, 24.0, 31.0
    x1 = R * (z_l / H)
    x3 = D - R * (z_r / H)
    r24 = R * (1.0 - z_m / H)
    # V: cut pentagon
    c.poly([(0, fy), (D, fy), (x3, fy + z_r), (x1, fy + z_l)], closed=True)
    c.line((R, fy), (R, fy + z_m))
    # H: diamond + kite cut section 1-2-3-4 + residual ridges
    c.poly([(0, R), (R, 0), (D, R), (R, D)], closed=True)
    p1, p2, p3, p4 = (x1, R), (R, R - r24), (x3, R), (R, R + r24)
    c.poly([p1, p2, p3, p4], closed=True)
    c.line((0, R), p1); c.line((R, 0), p2); c.line((D, R), p3); c.line((R, D), p4)
    # W: pointed pentagon outer + visible V-cut 4''-1''-2'' + center lower solid / upper hidden
    c.poly([(lx, fy), (lx + D, fy), (lx + R + r24, fy + z_m), (lx + R, fy + z_r), (lx + R - r24, fy + z_m)], closed=True)
    c.poly([(lx + R - r24, fy + z_m), (lx + R, fy + z_l), (lx + R + r24, fy + z_m)], closed=False)
    c.line((lx + R, fy), (lx + R, fy + z_l), layer=L_THICK)
    c.line((lx + R, fy + z_l), (lx + R, fy + z_r), layer=L_HIDDEN)

    # Q2: Triangular prism with oblique cut + right vertical notch
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 50.0, 40.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    x_n, z1, z2, z3 = 34.0, 14.0, 26.0, 26.0
    y3 = W * (1.0 - (x_n - L / 2) / (L / 2))
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + z3), (x_n, fy + z3), (x_n, fy + H), (0, fy + H)], closed=True)
    c.line((0, fy + z1), (L / 2, fy + z2))
    c.line((L / 2, fy), (L / 2, fy + H))
    c.poly([(0, W), (L, W), (L / 2, 0)], closed=True)
    c.line((x_n, W), (x_n, W - y3))
    # W: stepped profile + oblique cut + shelf line
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + z2), (lx + y3, fy + z3), (lx + y3, fy + H), (lx, fy + H)], closed=True)
    c.line((lx, fy + z1), (lx + W, fy + z2))
    c.line((lx, fy + z3), (lx + y3, fy + z3))

    # Q3: Sloped-left trapezoidal-channel block (V, W -> H)
    cell_label(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 54.0, 38.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    x_top, h_slot = 22.0, 18.0
    x_mid = x_top * (h_slot / H)
    y2, y3, y4, y5 = 8.0, 13.0, 23.0, 28.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (x_top, fy + H)], closed=True)
    c.line((x_mid, fy + h_slot), (L, fy + h_slot), layer=L_HIDDEN)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + H), (lx + y5, fy + H), (lx + y4, fy + h_slot), (lx + y3, fy + h_slot), (lx + y2, fy + H), (lx, fy + H)], closed=True)
    # H (corrected exact intersections)
    c.rect(0, 0, L, W)
    c.line((x_top, 0), (x_top, y2)); c.line((x_top, y5), (x_top, W))
    c.line((x_top, y2), (L, y2)); c.line((x_top, y5), (L, y5))
    c.line((x_mid, y3), (x_mid, y4))
    c.line((x_mid, y3), (L, y3)); c.line((x_mid, y4), (L, y4))
    c.line((x_top, y2), (x_mid, y3)); c.line((x_top, y5), (x_mid, y4))

    # Q4: Sloped-left I-beam (V, W -> H)
    cell_label(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 54.0, 38.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    tf, tw = 9.0, 10.0
    x3 = 24.0
    x1 = x3 * (tf / H)
    x2 = x3 * ((H - tf) / H)
    yw1, yw2 = (W - tw) / 2.0, (W + tw) / 2.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (x3, fy + H)], closed=True)
    c.line((x1, fy + tf), (L, fy + tf)); c.line((x2, fy + H - tf), (L, fy + H - tf))
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + tf), (lx + yw2, fy + tf), (lx + yw2, fy + H - tf), (lx + W, fy + H - tf), (lx + W, fy + H), (lx, fy + H), (lx, fy + H - tf), (lx + yw1, fy + H - tf), (lx + yw1, fy + tf), (lx, fy + tf)], closed=True)
    # H (corrected: x3 full, x1/x2 outer segments, web visible x1..x2 and hidden x2..L)
    c.rect(0, 0, L, W)
    c.line((x3, 0), (x3, W))
    for xv in (x1, x2):
        c.line((xv, 0), (xv, yw1)); c.line((xv, yw2), (xv, W))
    for yv in (yw1, yw2):
        c.line((x1, yv), (x2, yv), layer=L_THICK)
        c.line((x2, yv), (L, yv), layer=L_HIDDEN)

    return save_wb_sheet(doc, out_dir, "作业11", "P24")


def build_p25(out_dir: Path) -> list[Path]:
    """P25: 2-13 绘制立体的表面交线1 (Q5-Q8, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW11-P25", rows=2, cols=2)

    # Q5: U-notched triangular prism (V, H -> W)
    cell_label(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 52.0, 40.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    xn1, xn2, zn = 15.0, 37.0, 22.0
    yn = W * (1.0 - (L / 2 - xn1) / (L / 2))
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (xn2, fy + H), (xn2, fy + zn), (xn1, fy + zn), (xn1, fy + H), (0, fy + H)], closed=True)
    c.line((L / 2, fy), (L / 2, fy + zn))
    c.poly([(0, W), (L, W), (L / 2, 0)], closed=True)
    c.line((xn1, W), (xn1, W - yn)); c.line((xn2, W), (xn2, W - yn))
    # W: L-profile + hidden notch bottom from rear to yn
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + zn), (lx + yn, fy + zn), (lx + yn, fy + H), (lx, fy + H)], closed=True)
    c.line((lx, fy + zn), (lx + yn, fy + zn), layer=L_HIDDEN)

    # Q6: Triangular pyramid with horizontal + inclined apex cutout
    cell_label(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 50.0, 42.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    sx, sy = 26.0, 24.0
    z1 = 20.0
    t1 = 1.0 - z1 / H
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    # V: cutout on left-top
    x_l1 = sx * (1.0 - t1)
    c.poly([(0, fy), (L, fy), (sx, fy + H), (sx, fy + z1), (x_l1, fy + z1)], closed=True)
    c.line((sx, fy), (sx, fy + z1))
    # H: base triangle + cut quad at z1 + ridges
    b1, b2, b3 = (0.0, W), (L, W), (sx, 0.0)
    c.poly([b1, b2, b3], closed=True)
    p1 = (sx + t1 * (b1[0] - sx), sy + t1 * (b1[1] - sy))
    p2 = (sx + t1 * (b3[0] - sx), sy + t1 * (b3[1] - sy))
    p3 = (sx, sy + t1 * (W - sy))
    p4 = (sx, p2[1])
    c.poly([p1, p2, p3], closed=True)
    c.line(b1, p1); c.line(b3, p2); c.line(b2, (sx, sy)); c.line(p3, (sx, sy))
    # W: cutout on right-top
    c.poly([(lx, fy), (lx + W, fy), (lx + W - p2[1], fy + z1), (lx + W - sy, fy + z1), (lx + W - sy, fy + H)], closed=True)
    c.line((lx + W - p3[1], fy + z1), (lx + W - sy, fy + z1))

    # Q7: U-notched square frustum (V -> H, W)
    cell_label(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    D, d_t, H, gap = 46.0, 26.0, 38.0, 16.0
    off = (D - d_t) / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    xl, xr, z1 = 17.0, 29.0, 22.0
    off_z = off * (z1 / H)
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    c.poly([(0, fy), (D, fy), (D - off, fy + H), (xr, fy + H), (xr, fy + z1), (xl, fy + z1), (xl, fy + H), (off, fy + H)], closed=True)
    # H: outer square + split top square + wider notch floor
    c.rect(0, 0, D, D)
    c.poly([(xl, off), (off, off), (off, D - off), (xl, D - off)], closed=False)
    c.poly([(xr, off), (D - off, off), (D - off, D - off), (xr, D - off)], closed=False)
    c.line((xl, off_z), (xr, off_z)); c.line((xl, D - off_z), (xr, D - off_z))
    c.line((xl, off_z), (xl, D - off_z)); c.line((xr, off_z), (xr, D - off_z))
    for p1, p2 in [((0, 0), (off, off)), ((D, 0), (D - off, off)), ((D, D), (D - off, D - off)), ((0, D), (off, D - off))]:
        c.line(p1, p2)
    # W: trapezoid + hidden horizontal notch bottom
    c.poly([(lx, fy), (lx + D, fy), (lx + D - off, fy + H), (lx + off, fy + H)], closed=True)
    c.line((lx + off_z, fy + z1), (lx + D - off_z, fy + z1), layer=L_HIDDEN)

    # Q8: Regular triangular pyramid with frontal-perpendicular triangular through-hole
    cell_label(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, W, gap = 46.0, 42.0, 40.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    sx, sy = L / 2.0, W * 2.0 / 3.0
    z1, z2 = 12.0, 26.0
    hw = 8.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    # V: triangle + inner hole triangle
    c.poly([(0, fy), (L, fy), (sx, fy + H)], closed=True)
    c.line((sx, fy), (sx, fy + z1)); c.line((sx, fy + z2), (sx, fy + H))
    c.poly([(sx - hw, fy + z1), (sx + hw, fy + z1), (sx, fy + z2)], closed=True)
    # H: base triangle + rear opening + front kite + 3 vertical hidden lines
    c.poly([(0, W), (L, W), (sx, 0)], closed=True)
    y_b1 = sy + (1.0 - z2 / H) * (W - sy)
    y_b2 = sy + (1.0 - z1 / H) * (W - sy)
    y_f1 = sy * (z2 / H)
    y_f4 = sy * (z1 / H)
    y_f2 = y_f4 + hw * (W / (L / 2.0)) * 0.55
    c.poly([(sx, y_b1), (sx - hw, y_b2), (sx + hw, y_b2)], closed=True)
    c.poly([(sx, y_f1), (sx - hw, y_f2), (sx, y_f4), (sx + hw, y_f2)], closed=True)
    c.line((sx, y_b1), (sx, y_f1), layer=L_HIDDEN)
    c.line((sx - hw, y_b2), (sx - hw, y_f2), layer=L_HIDDEN)
    c.line((sx + hw, y_b2), (sx + hw, y_f2), layer=L_HIDDEN)
    c.line((0, W), (sx, sy)); c.line((L, W), (sx, sy)); c.line((sx, 0), (sx, y_f4)); c.line((sx, y_f1), (sx, sy))
    # W: visible notch on right (front) slope + 2 horizontal hidden lines
    c.poly(
        [
            (lx, fy),
            (lx + W, fy),
            (lx + W - y_f4, fy + z1),
            (lx + W - y_f2, fy + z1),
            (lx + W - y_f1, fy + z2),
            (lx + W - sy, fy + H),
        ],
        closed=True,
    )
    c.line((lx + W - y_b1, fy + z2), (lx + W - y_f1, fy + z2), layer=L_HIDDEN)
    c.line((lx + W - y_b2, fy + z1), (lx + W - y_f2, fy + z1), layer=L_HIDDEN)

    return save_wb_sheet(doc, out_dir, "作业11", "P25")


def build_hw9_to_11(out_dir: Path) -> list[Path]:
    outputs: list[Path] = []
    for fn in (build_p18, build_p19, build_p20, build_p21, build_p22, build_p23, build_p24, build_p25):
        outputs.extend(fn(out_dir))
    return outputs


if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "output"
    for p in build_hw9_to_11(root):
        print("Generated:", p)
