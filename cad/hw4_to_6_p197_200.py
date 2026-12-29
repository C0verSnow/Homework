"""Generators for textbook P197-P200 (图6-1 a-i, 图6-2 a-m).

Covers:
- 第4次作业: P197-198 图6-1 (a)-(i) (9 figs), A3 frame, show_lineweight=True, show_dims=False.
- 第5次作业: P198-199 图6-2 (a)-(g) (7 figs), A3 frame, show_lineweight=True, show_dims=False.
- 第6次作业: P200 图6-2 (h)-(m) (6 figs), A3 frame, show_lineweight=False, show_dims=False.
- Also reused with show_dims=True, show_lineweight=False for 第9-2次作业.
"""

from __future__ import annotations

import math
from pathlib import Path

from cad_lib import (
    L_CENTER,
    L_DIM,
    L_THICK,
    DrawCtx,
    add_arc_by_points,
    angle_deg,
    circle_circle_intersections,
    draw_a3_frame,
    draw_title_block_2026,
    external_tangent_points,
    fillet_arc_between_circles,
    new_cad_doc,
    save_and_render,
)


# ---------------------------------------------------------------------------
# P197-198: 图 6-1 (a)-(i)
# ---------------------------------------------------------------------------

def draw_6_1a(ctx: DrawCtx):
    ctx.rect(0, 0, 70, 20)
    ctx.poly([(15, 20), (55, 20), (55, 100), (30, 100)], closed=True)
    ctx.dim_linear((30, 100), (55, 100), (42, 107))
    ctx.dim_linear((55, 20), (55, 100), (77, 60), angle=90)
    ctx.dim_linear((70, 0), (70, 20), (77, 10), angle=90)
    ctx.dim_linear((0, 0), (15, 0), (7, -8))
    ctx.dim_linear((15, 0), (55, 0), (35, -8))
    ctx.dim_linear((55, 0), (70, 0), (62, -8))
    ctx.text("6-1(a)", (35, -18), height=4.0)


def draw_6_1b(ctx: DrawCtx):
    outer = [
        (0, 75), (120, 75), (120, 35), (100, 35), (100, 0), (80, 0),
        (80, 35), (40, 35), (40, 0), (20, 0), (20, 35), (0, 35),
    ]
    ctx.poly(outer, closed=True)
    ctx.poly([(10, 75), (10, 50), (110, 50), (110, 75)], closed=False)
    ctx.line((55, 35), (55, 50))
    ctx.line((65, 35), (65, 50))
    ctx.dim_linear((10, 75), (110, 75), (60, 83))
    ctx.dim_linear((120, 50), (120, 75), (129, 62), angle=90)
    ctx.dim_linear((120, 35), (120, 50), (129, 42), angle=90)
    ctx.dim_linear((120, 0), (120, 35), (129, 17), angle=90)
    xs = [0, 20, 40, 55, 65, 80, 100, 120]
    for i in range(len(xs) - 1):
        ctx.dim_linear((xs[i], 0), (xs[i + 1], 0), ((xs[i] + xs[i + 1]) / 2, -9))
    ctx.text("6-1(b)", (60, -19), height=4.0)


def draw_6_1c(ctx: DrawCtx):
    ctx.rect(0, 0, 75, 142)
    ctx.poly([(0, 71), (20, 71), (20, 124), (55, 124), (55, 71), (75, 71)], closed=False)
    ctx.dim_linear((0, 0), (75, 0), (37, -10))
    ctx.dim_linear((75, 0), (75, 142), (86, 71), angle=90)
    ctx.dim_linear((0, 124), (0, 142), (-9, 133), angle=90)
    ctx.dim_linear((0, 142), (20, 142), (10, 150))
    ctx.dim_linear((55, 142), (75, 142), (65, 150))
    ctx.text("6-1(c)", (37, -20), height=4.0)


def draw_6_1d(ctx: DrawCtx):
    R = 50.0 / math.sin(math.radians(72.0))
    pts = [(R * math.cos(math.radians(90 - 72 * k)), R * math.sin(math.radians(90 - 72 * k))) for k in range(5)]
    for i, j in [(0, 2), (2, 4), (4, 1), (1, 3), (3, 0)]:
        ctx.line(pts[i], pts[j])
    ctx.dim_aligned(pts[0], pts[2], 12)
    ctx.text("6-1(d)", (0, -60), height=4.0)


def draw_6_1e(ctx: DrawCtx):
    ctx.poly([(0, 0), (400, 0), (400, 50), (395, 55), (5, 55), (0, 50)], closed=True)
    ctx.line((0, 50), (400, 50))
    ctx.dim_linear((0, 0), (400, 0), (200, -14))
    ctx.dim_linear((0, 0), (0, 50), (-14, 25), angle=90)
    ctx.dim_linear((0, 50), (0, 55), (-14, 52.5), angle=90)
    ctx.dim_angle_text((398, 63), "45°")
    ctx.text("6-1(e)", (200, -28), height=6.0)


def draw_6_1f(ctx: DrawCtx):
    pts = [
        (0, 0), (0, 32), (23, 32), (23, 26), (10, 26), (10, 18),
        (52, 18), (52, 26), (44, 26), (44, 32), (59, 32), (59, 6),
        (9, 6), (9, 0),
    ]
    ctx.poly(pts, closed=True)
    ctx.dim_linear((0, 32), (23, 32), (11, 39))
    ctx.dim_linear((10, 32), (23, 32), (16, 35))
    ctx.dim_linear((44, 32), (59, 32), (51, 39))
    ctx.dim_linear((44, 32), (52, 32), (48, 35))
    ctx.dim_linear((0, 0), (0, 32), (-8, 16), angle=90)
    ctx.dim_linear((59, 26), (59, 32), (66, 29), angle=90)
    ctx.dim_linear((59, 18), (59, 26), (66, 22), angle=90)
    ctx.dim_linear((10, 18), (52, 18), (31, 14))
    ctx.dim_linear((0, 0), (9, 0), (4.5, -7))
    ctx.dim_linear((9, 0), (59, 0), (34, -7))
    ctx.text("6-1(f)", (30, -16), height=4.0)


def draw_6_1g(ctx: DrawCtx):
    ctx.poly([(0, 0), (67, 0), (67, 30), (57, 40), (0, 40)], closed=True)
    ctx.poly([(11, 8), (23, 8), (23, 17), (39, 17), (39, 23), (54, 23), (54, 31), (11, 31)], closed=True)
    ctx.dim_linear((0, 40), (67, 40), (33, 52))
    ctx.dim_linear((11, 40), (54, 40), (32, 46))
    ctx.dim_linear((57, 40), (67, 40), (62, 46))
    ctx.dim_linear((67, 0), (67, 30), (74, 15), angle=90)
    ctx.dim_linear((67, 0), (67, 40), (81, 20), angle=90)
    ctx.dim_linear((0, 8), (0, 31), (-8, 19), angle=90)
    ctx.dim_linear((0, 0), (0, 8), (-8, 4), angle=90)
    ctx.dim_linear((0, 0), (11, 0), (5.5, -7))
    ctx.dim_linear((11, 0), (23, 0), (17, -7))
    ctx.dim_linear((23, 0), (39, 0), (31, -7))
    ctx.dim_linear((39, 0), (54, 0), (46.5, -7))
    ctx.text("6-1(g)", (33, -17), height=4.0)


def draw_6_1h(ctx: DrawCtx):
    a158 = math.radians(158.0)
    a68 = math.radians(68.0)
    p_bot = (38.0, 14.0)
    p_end = (p_bot[0] + 23.0 * math.cos(a158), p_bot[1] + 23.0 * math.sin(a158))
    p_up = (p_end[0] + 5.0 * math.cos(a68), p_end[1] + 5.0 * math.sin(a68))
    pts = [
        (0, 47), (18, 47), (30, 41), (49, 41), (49, 47), (65, 47),
        (65, 25), (28, 25), p_up, p_end, p_bot, (38, 0), (12, 0), (0, 22),
    ]
    ctx.poly(pts, closed=True)
    ctx.dim_linear((0, 47), (18, 47), (9, 54))
    ctx.dim_linear((18, 47), (30, 47), (24, 54))
    ctx.dim_linear((30, 47), (49, 47), (39, 54))
    ctx.dim_linear((49, 47), (65, 47), (57, 54))
    ctx.dim_linear((65, 25), (65, 47), (73, 36), angle=90)
    ctx.dim_linear((28, 25), (65, 25), (46, 19))
    ctx.dim_linear((0, 22), (0, 47), (-8, 34), angle=90)
    ctx.dim_linear((0, 0), (0, 22), (-8, 11), angle=90)
    ctx.dim_linear((0, 0), (12, 0), (6, -7))
    ctx.dim_linear((12, 0), (38, 0), (25, -7))
    ctx.dim_linear((38, 0), (38, 14), (45, 7), angle=90)
    ctx.dim_aligned(p_bot, p_end, -6)
    ctx.dim_angle_text((24, 30), "158°")
    ctx.text("6-1(h)", (32, -17), height=4.0)


def draw_6_1i(ctx: DrawCtx):
    for y in (30, 40, 50, 60):
        ctx.line((0, y), (30, y))
    for x in (30, 40, 50, 60):
        ctx.line((x, 30), (x, 60))
    for y in (0, 10, 20, 30):
        ctx.line((30, y), (60, y))
    for x in (0, 10, 20, 30):
        ctx.line((x, 0), (x, 30))
    ctx.dim_linear((0, 60), (30, 60), (15, 67))
    ctx.dim_linear((30, 60), (40, 60), (35, 67))
    ctx.text("6-1(i)", (30, -10), height=4.0)


# ---------------------------------------------------------------------------
# P198-199: 图 6-2 (a)-(g)
# ---------------------------------------------------------------------------

def draw_6_2a(ctx: DrawCtx):
    ctx.circle((0, 0), 30.0)
    ctx.arc((-15, 0), 15.0, 0.0, 180.0)
    ctx.arc((15, 0), 15.0, 180.0, 360.0)
    ctx.dim_diameter((0, 0), 30.0, 45)
    ctx.text("6-2(a)", (0, -40), height=4.0)


def draw_6_2b(ctx: DrawCtx):
    ctx.poly([(-55, 27.5), (-55, 0), (-12.5, 0), (-12.5, 8), (12.5, 8), (12.5, 0), (55, 0), (55, 27.5)], closed=False)
    ctx.arc((37.5, 27.5), 17.5, 0.0, 90.0)
    ctx.line((37.5, 45.0), (-37.5, 45.0))
    ctx.arc((-37.5, 27.5), 17.5, 90.0, 180.0)
    for cx in (-37.5, 37.5):
        ctx.circle((cx, 27.5), 10.0)
        ctx.center_cross((cx, 27.5), 13, 13, ext=2)
    ctx.dim_linear((-37.5, 27.5), (37.5, 27.5), (0, 53))
    ctx.dim_linear((-55, 0), (-55, 45), (-64, 22.5), angle=90)
    ctx.dim_linear((-12.5, 0), (12.5, 0), (0, -7))
    ctx.dim_linear((-55, 0), (55, 0), (0, -15))
    ctx.dim_linear((12.5, 0), (12.5, 8), (22, 4), angle=90)
    ctx.dim_radius((37.5, 27.5), 17.5, 35)
    ctx.dim_diameter((37.5, 27.5), 10.0, -25)
    ctx.text("6-2(b)", (0, -25), height=4.0)


def draw_6_2c(ctx: DrawCtx):
    x1 = 8.0
    x2 = 8.0 + 4.0 * math.cos(math.radians(30.0))
    x3 = x2 + 3.0
    x_end = x3 + 60.0
    x_tip = x_end - 36.0
    pts = [
        (0, 0), (x1, 0), (x2, 2), (x3, 2), (x3, 0), (x_end, 0), (x_end, 5),
        (x_tip, 8), (x_end, 11), (x_end, 16), (x3, 16), (x3, 14), (x2, 14), (x1, 16), (0, 16),
    ]
    ctx.poly(pts, closed=True)
    ctx.circle((22.0, 8.0), 4.0)
    ctx.center_cross((22.0, 8.0), 6, 6, ext=2)
    ctx.line((-3, 8), (x_end + 3, 8), layer=L_CENTER)
    ctx.dim_linear((0, 16), (x1, 16), (4, 24))
    ctx.dim_linear((x3, 16), (x_end, 16), ((x3 + x_end) / 2, 24))
    ctx.dim_linear((x_end, 0), (x_end, 16), (x_end + 10, 8), angle=90)
    ctx.dim_linear((x_end, 11), (x_end, 16), (x_end + 5, 13.5), angle=90)
    ctx.dim_linear((0, 0), (22, 0), (11, -9))
    ctx.dim_linear((x_tip, 0), (x_end, 0), ((x_tip + x_end) / 2, -9))
    ctx.dim_diameter((22, 8), 4.0, 50)
    ctx.dim_angle_text((5, -6), "150°")
    ctx.text("6-2(c)", (37, -19), height=4.0)


def draw_6_2d(ctx: DrawCtx):
    outer = [
        (0, 14), (0, 40), (23, 40), (23, 18), (38, 33), (48, 33),
        (53, 29), (53, 6), (57, 6), (57, 0), (16, 0),
    ]
    ctx.poly(outer, closed=True)
    ctx.circle((26.0, 14.0), 5.0)
    ctx.center_cross((26.0, 14.0), 7, 7, ext=2)
    # Left inner pocket
    ctx.poly([(6, 14), (6, 33), (20, 33), (20, 17), (26, 17), (26, 6), (18, 6)], closed=True)
    # Right inner pocket
    ctx.poly([(36, 6), (48, 6), (48, 27), (36, 27)], closed=True)
    ctx.dim_linear((0, 0), (0, 40), (-12, 20), angle=90)
    ctx.dim_linear((0, 14), (0, 33), (-6, 23.5), angle=90)
    ctx.dim_linear((0, 0), (16, 0), (8, -7))
    ctx.dim_linear((26, 0), (57, 0), (41.5, -7))
    ctx.dim_linear((0, 0), (57, 0), (28.5, -14))
    ctx.dim_linear((57, 0), (57, 33), (65, 16.5), angle=90)
    ctx.dim_linear((23, 40), (53, 40), (38, 47))
    ctx.dim_diameter((26, 14), 5.0, 45)
    ctx.text("6-2(d)", (28, -24), height=4.0)


def draw_6_2e(ctx: DrawCtx):
    ctx.rect(0, 0, 68, 50)
    for cx, cy in [(6, 6), (62, 6), (6, 44), (62, 44)]:
        ctx.circle((cx, cy), 4.5)
        ctx.center_cross((cx, cy), 6, 6, ext=1.5)
    ctx.arc((0, 0), 16.0, 0.0, 90.0)
    ctx.arc((68, 0), 16.0, 90.0, 180.0)
    # Teacher red-pen correction: φ20 central circle
    ctx.circle((34.0, 25.0), 10.0)
    ctx.center_cross((34.0, 25.0), 12, 12, ext=2)
    ctx.dim_linear((0, 50), (68, 50), (34, 62))
    ctx.dim_linear((6, 44), (62, 44), (34, 56))
    ctx.dim_linear((0, 0), (0, 50), (-11, 25), angle=90)
    ctx.dim_linear((0, 0), (0, 25), (-5, 12.5), angle=90)
    ctx.dim_linear((62, 6), (62, 44), (75, 25), angle=90)
    ctx.dim_linear((0, 0), (34, 0), (17, -8))
    ctx.dim_radius((0, 0), 16.0, 35)
    ctx.dim_diameter((34, 25), 10.0, 35)
    ctx.dim_diameter((6, 44), 4.5, 135, text="4×φ9")
    ctx.text("6-2(e)", (34, -18), height=4.0)


def draw_6_2f(ctx: DrawCtx):
    c0, c_bl, c_r, c_t = (0.0, 0.0), (-35.0, -20.0), (40.0, 0.0), (0.0, 30.0)
    ctx.circle(c0, 15.0)
    ctx.circle(c0, 10.0)
    ctx.center_cross(c0, 18, 18, ext=2)
    bosses = [(c_bl, 10.0, 6.0), (c_r, 10.0, 6.0), (c_t, 7.0, 4.0)]
    for c, ro, ri in bosses:
        ctx.circle(c, ri)
        ctx.center_cross(c, ro + 2, ro + 2, ext=1.5)

    # Convex hull tangents between the 3 outer circles
    p_bl_t1, p_bl_t2 = external_tangent_points(c_bl, 10.0, c_t, 7.0, side=1)
    p_t_r1, p_t_r2 = external_tangent_points(c_t, 7.0, c_r, 10.0, side=1)
    p_r_bl1, p_r_bl2 = external_tangent_points(c_r, 10.0, c_bl, 10.0, side=1)

    ctx.line(p_bl_t1, p_bl_t2)
    ctx.line(p_t_r1, p_t_r2)
    ctx.line(p_r_bl1, p_r_bl2)

    ctx.arc(c_bl, 10.0, angle_deg(c_bl, p_bl_t1), angle_deg(c_bl, p_r_bl2))
    ctx.arc(c_t, 7.0, angle_deg(c_t, p_t_r1), angle_deg(c_t, p_bl_t2))
    ctx.arc(c_r, 10.0, angle_deg(c_r, p_r_bl1), angle_deg(c_r, p_t_r2))

    ctx.dim_linear(c_bl, (0, -20), (-17.5, -36))
    ctx.dim_linear((0, -20), (40, -20), (20, -36))
    ctx.dim_linear((-35, -20), (-35, 0), (-52, -10), angle=90)
    ctx.dim_linear((-35, 0), (-35, 30), (-52, 15), angle=90)
    ctx.dim_diameter(c0, 15.0, -45)
    ctx.dim_diameter(c0, 10.0, 45)
    ctx.dim_diameter(c_t, 7.0, 35)
    ctx.dim_diameter(c_r, 10.0, 20, text="2×φ20")
    ctx.dim_diameter(c_bl, 6.0, 210, text="2×φ12")
    ctx.text("6-2(f)", (0, -46), height=4.0)


def draw_6_2g(ctx: DrawCtx):
    R = 25.0
    ctx.circle((0, 0), R)
    ctx.center_cross((0, 0), R, R, ext=3)
    r = R / (1.0 + math.sqrt(2.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            ctx.circle((sx * r, sy * r), r)
    ctx.rect(-r, -r, 2 * r, 2 * r)
    rs = r / 2.0
    d = (R - rs) / math.sqrt(2.0)
    for sx in (-1, 1):
        for sy in (-1, 1):
            ctx.circle((sx * d, sy * d), rs)
    ctx.dim_linear((0, -R), (0, R), (R + 10, 0), angle=90, text="φ50")
    ctx.text("6-2(g)", (0, -35), height=4.0)


# ---------------------------------------------------------------------------
# P200: 图 6-2 (h)-(m)
# ---------------------------------------------------------------------------

def draw_6_2h(ctx: DrawCtx):
    c0 = (0.0, 0.0)
    c_r = (52.0, 0.0)
    a83 = math.radians(83.0)
    c_u = (52.0 * math.cos(a83), 52.0 * math.sin(a83))
    r0, ri0, rb, rib = 15.5, 9.5, 7.5, 5.5

    for c, ri in [(c0, ri0), (c_r, rib), (c_u, rib)]:
        ctx.circle(c, ri)
        ctx.center_cross(c, 10, 10, ext=2)
    ctx.line(c0, c_r, layer=L_CENTER)
    ctx.line(c0, c_u, layer=L_CENTER)

    # Outer tangents on bottom of right arm & left of upper arm
    pr_bot1, pr_bot2 = external_tangent_points(c0, r0, c_r, rb, side=-1)
    pr_top1, pr_top2 = external_tangent_points(c0, r0, c_r, rb, side=1)
    pu_left1, pu_left2 = external_tangent_points(c0, r0, c_u, rb, side=1)
    pu_right1, pu_right2 = external_tangent_points(c0, r0, c_u, rb, side=-1)

    ctx.line(pr_bot1, pr_bot2)
    ctx.line(pu_left1, pu_left2)

    # Inner corner fillet R8 between pr_top and pu_right lines
    # Compute intersection of the two inner tangent lines and offset by R8
    def line_abc(p1, p2):
        # unit normal pointing into the interior (+angle side)
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(dx, dy)
        return (-dy / L, dx / L, (dy * p1[0] - dx * p1[1]) / L)

    # Solve offset lines at distance 8 toward first quadrant (towards (20, 20))
    def offset_line(p1, p2, dist, toward):
        dx, dy = p2[0] - p1[0], p2[1] - p1[1]
        L = math.hypot(dx, dy)
        nx, ny = -dy / L, dx / L
        if (toward[0] - p1[0]) * nx + (toward[1] - p1[1]) * ny < 0:
            nx, ny = -nx, -ny
        return (p1[0] + dist * nx, p1[1] + dist * ny), (p2[0] + dist * nx, p2[1] + dist * ny), (nx, ny)

    o1a, o1b, n1 = offset_line(pr_top1, pr_top2, 8.0, (25, 25))
    o2a, o2b, n2 = offset_line(pu_right1, pu_right2, 8.0, (25, 25))
    # Intersect o1 and o2
    x1, y1 = o1a
    x2, y2 = o1b
    x3, y3 = o2a
    x4, y4 = o2b
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    fcx = ((x1 * y2 - y1 * x2) * (x3 - x4) - (x1 - x2) * (x3 * y4 - y3 * x4)) / den
    fcy = ((x1 * y2 - y1 * x2) * (y3 - y4) - (y1 - y2) * (x3 * y4 - y3 * x4)) / den
    fc = (fcx, fcy)
    ft1 = (fcx - 8.0 * n1[0], fcy - 8.0 * n1[1])
    ft2 = (fcx - 8.0 * n2[0], fcy - 8.0 * n2[1])

    ctx.line(ft1, pr_top2)
    ctx.line(ft2, pu_right2)
    add_arc_by_points(ctx, fc, 8.0, ft1, ft2, short=True)

    # Outer arcs on the 3 bosses
    ctx.arc(c0, r0, angle_deg(c0, pu_left1), angle_deg(c0, pr_bot1))
    ctx.arc(c_r, rb, angle_deg(c_r, pr_bot2), angle_deg(c_r, pr_top2))
    ctx.arc(c_u, rb, angle_deg(c_u, pu_right2), angle_deg(c_u, pu_left2))

    # Central ribs (width 5) on both arms
    for ang_arm in (0.0, a83):
        ux, uy = math.cos(ang_arm), math.sin(ang_arm)
        nx, ny = -uy, ux
        d_start = math.sqrt(r0**2 - 2.5**2)
        d_end = 52.0 - math.sqrt(rb**2 - 2.5**2)
        for s in (-1, 1):
            p1 = (d_start * ux + s * 2.5 * nx, d_start * uy + s * 2.5 * ny)
            p2 = (d_end * ux + s * 2.5 * nx, d_end * uy + s * 2.5 * ny)
            ctx.line(p1, p2)

    ctx.dim_linear(c0, c_r, (26, -24))
    ctx.dim_aligned(c0, c_u, 22)
    ctx.dim_diameter(c0, r0, 210)
    ctx.dim_diameter(c0, ri0, 235)
    ctx.dim_radius(fc, 8.0, 45)
    ctx.dim_diameter(c_r, rb, -35, text="2×φ15")
    ctx.dim_diameter(c_r, rib, 35, text="2×φ11")
    ctx.dim_angle_text((-12, 16), "83°")
    ctx.text("6-2(h)", (24, -34), height=4.0)


def draw_6_2i(ctx: DrawCtx):
    ctx.center_cross((0, 0), 48, 60, ext=2)
    ctx.circle((0, 0), 18.0)
    for cx in (-36, 36):
        ctx.circle((cx, 0), 6.0)
        ctx.center_cross((cx, 0), 10, 10, ext=2)
    for cy in (-48, 48):
        ctx.circle((0, cy), 6.0)
        ctx.center_cross((0, cy), 10, 10, ext=2)

    # Tangent lines between central R24 and side R13 lugs
    t_ur1, t_ur2 = external_tangent_points((0, 0), 24.0, (36, 0), 13.0, side=1)
    t_dr1, t_dr2 = external_tangent_points((0, 0), 24.0, (36, 0), 13.0, side=-1)
    t_ul1, t_ul2 = external_tangent_points((0, 0), 24.0, (-36, 0), 13.0, side=-1)
    t_dl1, t_dl2 = external_tangent_points((0, 0), 24.0, (-36, 0), 13.0, side=1)

    # Intersect vertical x=±14 with those tangent lines
    def y_on_line(p1, p2, x):
        return p1[1] + (p2[1] - p1[1]) * (x - p1[0]) / (p2[0] - p1[0])

    y_tr = y_on_line(t_ur1, t_ur2, 14.0)
    # Top lug
    ctx.arc((0, 48), 14.0, 0.0, 180.0)
    ctx.line((14, 48), (14, y_tr))
    ctx.line((-14, 48), (-14, y_tr))
    # Bottom lug
    ctx.arc((0, -48), 14.0, 180.0, 360.0)
    ctx.line((14, -48), (14, -y_tr))
    ctx.line((-14, -48), (-14, -y_tr))
    # 4 tangent walls
    ctx.line((14, y_tr), t_ur2)
    ctx.line((14, -y_tr), t_dr2)
    ctx.line((-14, y_tr), t_ul2)
    ctx.line((-14, -y_tr), t_dl2)
    # Left & right R13 outer arcs
    ctx.arc((36, 0), 13.0, angle_deg((36, 0), t_dr2), angle_deg((36, 0), t_ur2))
    ctx.arc((-36, 0), 13.0, angle_deg((-36, 0), t_ul2), angle_deg((-36, 0), t_dl2))

    ctx.dim_linear((-36, 0), (36, 0), (0, -32))
    ctx.dim_linear((0, -48), (0, 48), (58, 0), angle=90)
    ctx.dim_linear((-14, 48), (14, 48), (0, 68))
    ctx.dim_diameter((0, 0), 18.0, 45)
    ctx.dim_radius((36, 0), 13.0, 30)
    ctx.dim_diameter((0, 48), 6.0, 140, text="4×φ12")
    ctx.text("6-2(i)", (0, -72), height=4.0)


def draw_6_2j(ctx: DrawCtx):
    c_top = (0.0, 0.0)
    c_bot = (0.0, -95.0)
    ctx.center_cross(c_top, 28, 28, ext=2)
    ctx.center_cross(c_bot, 40, 40, ext=2)
    ctx.circle(c_top, 13.5)

    # Right concave arc R62 externally tangent to R25 (top) and R65 (bot)
    fc62, p62_t, p62_b = fillet_arc_between_circles(c_top, 25.0, c_bot, 65.0, 62.0, True, True, pick_hint=(90, 0))
    add_arc_by_points(ctx, fc62, 62.0, p62_t, p62_b, short=True)

    # Internal tangent from bottom-left of R25 to top-right of R32 (dist=95, rsum=57 -> exact 3-4-5)
    # Direction along vector from c_top to c_bot is -90 deg; normal of internal tangent at angle -90 - acos(57/95)
    alpha = math.acos(57.0 / 95.0)  # 53.1301 deg -> normal at -143.1301 deg (bottom-left of top, top-right of bot)
    n_ang = -math.pi / 2.0 - alpha
    p_neck_t = (25.0 * math.cos(n_ang), 25.0 * math.sin(n_ang))
    p_neck_b = (c_bot[0] - 32.0 * math.cos(n_ang), c_bot[1] - 32.0 * math.sin(n_ang))
    ctx.line(p_neck_t, p_neck_b)

    # Hook tip R7: tangent to left parallel line (offset 32 from c_bot in +n_ang) and internally tangent to R65
    # Unit normal pointing to left tip is (cos(n_ang), sin(n_ang)) -> perpendicular dist of R7 center from c_bot = 32 + 7 = 39
    # Radial dist of R7 center from c_bot = 65 - 7 = 58
    nx, ny = math.cos(n_ang), math.sin(n_ang)
    tx, ty = -ny, nx  # tangent along neck pointing up-left
    # ensure tx, ty points upward (positive y)
    if ty < 0:
        tx, ty = -tx, -ty
    along = math.sqrt(58.0**2 - 39.0**2)
    c_tip = (c_bot[0] + 39.0 * nx + along * tx, c_bot[1] + 39.0 * ny + along * ty)
    p_tip_inner = (c_tip[0] - 7.0 * nx, c_tip[1] - 7.0 * ny)
    p_tip_line_end = (c_bot[0] + 32.0 * nx, c_bot[1] + 32.0 * ny)
    d_ct = math.hypot(c_tip[0] - c_bot[0], c_tip[1] - c_bot[1])
    p_tip_outer = (c_bot[0] + 65.0 * (c_tip[0] - c_bot[0]) / d_ct, c_bot[1] + 65.0 * (c_tip[1] - c_bot[1]) / d_ct)

    ctx.line(p_tip_line_end, p_tip_inner)
    add_arc_by_points(ctx, c_tip, 7.0, p_tip_inner, p_tip_outer, short=True)

    # Top eye R25 outer arc (from p62_t CCW to p_neck_t)
    ctx.arc(c_top, 25.0, angle_deg(c_top, p62_t), angle_deg(c_top, p_neck_t))
    # Inner bowl R32 (from p_tip_line_end CCW to p_neck_b)
    ctx.arc(c_bot, 32.0, angle_deg(c_bot, p_tip_line_end), angle_deg(c_bot, p_neck_b))
    # Outer bowl R65 (from p_tip_outer CCW to p62_b)
    ctx.arc(c_bot, 65.0, angle_deg(c_bot, p_tip_outer), angle_deg(c_bot, p62_b))

    ctx.dim_diameter(c_top, 25.0, 145)
    ctx.dim_diameter(c_top, 13.5, 40)
    ctx.dim_linear(c_top, c_bot, (78, -47), angle=90)
    ctx.dim_radius(fc62, 62.0, 195)
    ctx.dim_radius(c_bot, 32.0, 10)
    ctx.dim_radius(c_bot, 65.0, -45)
    ctx.dim_radius(c_tip, 7.0, 150)
    ctx.text("6-2(j)", (0, -172), height=4.5)


def draw_6_2k(ctx: DrawCtx):
    c_eye = (-42.0, 108.0)
    c_r35 = (24.0, 80.0)
    ctx.circle(c_eye, 12.5)
    ctx.center_cross(c_eye, 28, 28, ext=2)
    ctx.center_cross(c_r35, 38, 38, ext=2)

    # Top outer R85 internally tangent to R25 at c_eye and R35 at c_r35
    fc85, p85_e, p85_r = fillet_arc_between_circles(c_eye, 25.0, c_r35, 35.0, 85.0, False, False, pick_hint=(-10, 50))
    add_arc_by_points(ctx, fc85, 85.0, p85_e, p85_r, short=True)

    # Bottom-right concave R30 tangent to x=14 and externally tangent to R35 at (24, 80)
    y30 = 80.0 - math.sqrt(65.0**2 - (44.0 - 24.0) ** 2)
    fc30 = (44.0, y30)
    p30_line = (14.0, y30)
    d30 = math.hypot(fc30[0] - c_r35[0], fc30[1] - c_r35[1])
    p30_r = (c_r35[0] + 35.0 * (fc30[0] - c_r35[0]) / d30, c_r35[1] + 35.0 * (fc30[1] - c_r35[1]) / d30)
    add_arc_by_points(ctx, fc30, 30.0, p30_line, p30_r, short=True)
    ctx.arc(c_r35, 35.0, angle_deg(c_r35, p30_r), angle_deg(c_r35, p85_r))

    # Left 60-deg from vertical (150 deg) line tangent to bottom-left of R25 at c_eye
    # Outward normal at -120 deg (240 deg)
    n_ang = math.radians(240.0)
    p_eye_tan = (c_eye[0] + 25.0 * math.cos(n_ang), c_eye[1] + 25.0 * math.sin(n_ang))
    # Line equation: (x - px)*cos240 + (y - py)*sin240 = 0
    # R20 fillet between x=0 (left side -> x_c = -20) and this line (offset 20 toward -n -> -20)
    # (-20 - px)*(-0.5) + (yc - py)*(-sqrt3/2) = 20
    yc20 = p_eye_tan[1] - (20.0 - (-20.0 - p_eye_tan[0]) * (-0.5)) / (math.sqrt(3.0) / 2.0)
    fc20 = (-20.0, yc20)
    p20_line = (0.0, yc20)
    p20_slant = (fc20[0] - 20.0 * math.cos(n_ang), fc20[1] - 20.0 * math.sin(n_ang))

    ctx.line(p_eye_tan, p20_slant)
    add_arc_by_points(ctx, fc20, 20.0, p20_slant, p20_line, short=True)
    ctx.arc(c_eye, 25.0, angle_deg(c_eye, p85_e), angle_deg(c_eye, p_eye_tan))

    # Stem
    ctx.poly([(0, yc20), (0, 0), (14, 0), (14, y30)], closed=False)
    ctx.line((0, 40), (14, 40))

    ctx.dim_diameter(c_eye, 25.0, 60)
    ctx.dim_diameter(c_eye, 12.5, 150)
    ctx.dim_linear((0, 0), (0, 108), (-72, 54), angle=90)
    ctx.dim_linear((-42, 0), (0, 0), (-21, -12))
    ctx.dim_linear((0, 0), (14, 0), (7, -12))
    ctx.dim_linear((0, 0), (0, 40), (22, 20), angle=90)
    ctx.dim_linear((24, 0), (24, 80), (68, 40), angle=90)
    ctx.dim_radius(fc85, 85.0, 60)
    ctx.dim_radius(c_r35, 35.0, 15)
    ctx.dim_radius(fc30, 30.0, 145)
    ctx.dim_radius(fc20, 20.0, 25)
    ctx.text("6-2(k)", (0, -22), height=4.5)


def draw_6_2l(ctx: DrawCtx):
    # Symmetric bell/anvil profile, bottom-center (0, 0), top width 100, height 76
    ctx.line((0, -4), (0, 82), layer=L_CENTER)
    # Central hole φ30 at (0, 41) per red-pen 35 above y=6
    ctx.circle((0, 41.0), 15.0)
    ctx.center_cross((0, 41.0), 17, 17, ext=2)

    # Bottom notch
    ctx.poly([(-40, 0), (-26, 0), (-26, 6), (26, 6), (26, 0), (40, 0)], closed=False)

    # Top dome R98 centered at (0, -22); right shoulder R16 tangent to x=50 and internally to R98
    c98 = (0.0, -22.0)
    y_sh = -22.0 + math.sqrt(82.0**2 - 34.0**2)
    c_sh_r = (34.0, y_sh)
    c_sh_l = (-34.0, y_sh)
    # Tangent point between R98 and shoulder R16
    p_dome_r = (98.0 * 34.0 / 82.0, -22.0 + 98.0 * (y_sh + 22.0) / 82.0)
    p_dome_l = (-p_dome_r[0], p_dome_r[1])
    ctx.arc(c98, 98.0, angle_deg(c98, p_dome_r), angle_deg(c98, p_dome_l))

    # Right waist R16 (concave) & foot R14 (convex) from shoulder R16 down to (40, 0)
    # Foot R14 centered at (40 - 14, 0) -> Wait: foot curve curves outward to (40, 0), center at (40, 14) or (26, 0)?
    # Actually concave waist R16 tangent to upper shoulder R16 and foot R14 ending at (40, 0):
    c_ft_r = (40.0, 14.0)  # concave foot corner? Let's use smooth S-curve: foot convex center (26, 14) -> (40, 14) vertical?
    # Better: foot arc R14 passes through (40, 0) with horizontal tangent or center (40, 14):
    # Wait: if foot center is (40, 14), arc from 270 deg (40, 0) going up-left curves inward (concave)!
    # Let's check: waist R16 externally tangent to upper shoulder (34, 52.62, R16) and lower foot (40, 14, R14)
    # Distance between (34, 52.62) and (40, 14) is sqrt(36 + 1491.5) = 39.08;
    # External tangent to upper R16 (dist 32) and lower R14 (dist 30) gives clean concave waist!
    fc_w_r, pw1, pw2 = fillet_arc_between_circles(c_sh_r, 16.0, (26.0, 14.0), 14.0, 16.0, True, True, pick_hint=(60, 32))
    # Draw right side & mirror to left side
    for sx in (1, -1):
        csh = (sx * c_sh_r[0], c_sh_r[1])
        cft = (sx * 26.0, 14.0)
        fcw = (sx * fc_w_r[0], fc_w_r[1])
        q_dome = (sx * p_dome_r[0], p_dome_r[1])
        q_w1 = (sx * pw1[0], pw1[1])
        q_w2 = (sx * pw2[0], pw2[1])
        q_bot = (sx * 40.0, 0.0)
        add_arc_by_points(ctx, csh, 16.0, q_dome, q_w1, short=True)
        add_arc_by_points(ctx, fcw, 16.0, q_w1, q_w2, short=True)
        add_arc_by_points(ctx, cft, 14.0, q_w2, (sx * 40.0, 14.0), short=True)
        ctx.line((sx * 40.0, 14.0), q_bot)

    ctx.dim_linear((-50, 76), (50, 76), (0, 86))
    ctx.dim_linear((50, 0), (50, 76), (62, 38), angle=90)
    ctx.dim_linear((-26, 0), (26, 0), (0, -8))
    ctx.dim_linear((-40, 0), (40, 0), (0, -16))
    ctx.dim_linear((0, 6), (0, 41), (-16, 23.5), angle=90)
    ctx.dim_diameter((0, 41), 15.0, 30)
    ctx.dim_radius(c98, 98.0, 80)
    ctx.dim_radius(c_sh_r, 16.0, 35)
    ctx.text("6-2(l)", (0, -26), height=4.0)


def draw_6_2m(ctx: DrawCtx):
    ctx.line((0, -5), (0, 126), layer=L_CENTER)
    # Bottom recess & lower vertical walls
    ctx.poly([(-78, 32), (-78, 0), (-48, 0), (-48, 7), (48, 7), (48, 0), (78, 0), (78, 32)], closed=False)
    # Top horizontal edges & top vertical walls
    ctx.poly([(-39, 94), (-39, 120), (-13, 120), (-13, 94)], closed=False)
    ctx.poly([(39, 94), (39, 120), (13, 120), (13, 94)], closed=False)
    ctx.arc((0, 94), 13.0, 180.0, 360.0)
    # Outer U-boss
    ctx.line((-25, 120), (-25, 94))
    ctx.line((25, 120), (25, 94))
    ctx.arc((0, 94), 25.0, 180.0, 360.0)

    # Side concave arcs R83 connecting (39, 94) and (78, 32)
    cands = circle_circle_intersections((39, 94), 83.0, (78, 32), 83.0)
    c83_r = max(cands, key=lambda p: p[0])
    c83_l = (-c83_r[0], c83_r[1])
    add_arc_by_points(ctx, c83_r, 83.0, (39, 94), (78, 32), short=True)
    add_arc_by_points(ctx, c83_l, 83.0, (-39, 94), (-78, 32), short=True)

    # Internal window: floor y=22, sides R98 concentric with c83, top arc R31 concentric with (0,94), R12 fillets
    r_side = 98.0
    r_top = 31.0
    # Bottom-right R12 fillet between y=22 (y_c=34) and R98 internally (dist = 98 + 12 = 110? No, outside R98 -> dist = 98 + 12)
    # Wait: c83_r is to the RIGHT of the window, so window side is LEFT of c83_r (at dist 98 from c83_r).
    # Fillet R12 is INSIDE the window (further LEFT of c83_r -> dist = 98 + 12 = 110 from c83_r!).
    fb_x = c83_r[0] - math.sqrt(110.0**2 - (34.0 - c83_r[1]) ** 2)
    fb_r = (fb_x, 34.0)
    d_br = math.hypot(fb_r[0] - c83_r[0], fb_r[1] - c83_r[1])
    tb_side_r = (c83_r[0] + r_side * (fb_r[0] - c83_r[0]) / d_br, c83_r[1] + r_side * (fb_r[1] - c83_r[1]) / d_br)
    tb_bot_r = (fb_x, 22.0)

    # Top-right R12 fillet externally tangent to R31 at (0,94) (dist 43) and outside R98 at c83_r (dist 110)
    ft_r, tt_top_r, tt_side_r = fillet_arc_between_circles((0, 94), r_top, c83_r, r_side, 12.0, True, True, pick_hint=(25, 55))

    ctx.line((-fb_x, 22.0), (fb_x, 22.0))
    ctx.arc((0, 94), r_top, angle_deg((0, 94), (-tt_top_r[0], tt_top_r[1])), angle_deg((0, 94), tt_top_r))
    for sx in (1, -1):
        c83 = (sx * c83_r[0], c83_r[1])
        add_arc_by_points(ctx, (sx * fb_r[0], fb_r[1]), 12.0, (sx * tb_bot_r[0], tb_bot_r[1]), (sx * tb_side_r[0], tb_side_r[1]), short=True)
        add_arc_by_points(ctx, c83, r_side, (sx * tb_side_r[0], tb_side_r[1]), (sx * tt_side_r[0], tt_side_r[1]), short=True)
        add_arc_by_points(ctx, (sx * ft_r[0], ft_r[1]), 12.0, (sx * tt_side_r[0], tt_side_r[1]), (sx * tt_top_r[0], tt_top_r[1]), short=True)

    ctx.dim_linear((-39, 120), (39, 120), (0, 140))
    ctx.dim_linear((-25, 120), (25, 120), (0, 133))
    ctx.dim_linear((-13, 120), (13, 120), (0, 126))
    ctx.dim_linear((78, 0), (78, 120), (92, 60), angle=90)
    ctx.dim_linear((-78, 0), (-78, 32), (-88, 16), angle=90)
    ctx.dim_linear((-48, 0), (48, 0), (0, -10))
    ctx.dim_linear((-78, 0), (78, 0), (0, -19))
    ctx.dim_radius(c83_l, 83.0, -25)
    ctx.dim_radius(ft_r, 12.0, 210)
    ctx.dim_radius((-fb_r[0], fb_r[1]), 12.0, 45)
    ctx.text("6-2(m)", (0, -29), height=4.5)


# ---------------------------------------------------------------------------
# Sheet builders
# ---------------------------------------------------------------------------

def build_hw4(out_dir: Path, show_dims: bool = False) -> list[Path]:
    """第4次作业: P197-198 图6-1 (a)-(i), 9 figs in A3 (2 sheets for clarity)."""
    folder = "第9-2次作业" if show_dims else "第4次作业"
    suffix = "不显示线宽" if show_dims else "显示线宽"
    show_lw = not show_dims

    sheets = [
        (
            f"{folder}_P197_图6-1_a-e",
            "课本P197 图6-1(a)-(e)" + (" 标注" if show_dims else ""),
            "04-1" if not show_dims else "09-2-1",
            [
                (draw_6_1a, 45.0, 178.0, 0.85),
                (draw_6_1b, 145.0, 188.0, 0.80),
                (draw_6_1c, 285.0, 155.0, 0.82),
                (draw_6_1d, 378.0, 218.0, 0.65),
                (draw_6_1e, 45.0, 82.0, 0.60),
            ],
        ),
        (
            f"{folder}_P198_图6-1_f-i",
            "课本P198 图6-1(f)-(i)" + (" 标注" if show_dims else ""),
            "04-2" if not show_dims else "09-2-2",
            [
                (draw_6_1f, 55.0, 200.0, 1.45),
                (draw_6_1g, 215.0, 195.0, 1.45),
                (draw_6_1h, 55.0, 75.0, 1.45),
                (draw_6_1i, 195.0, 85.0, 1.45),
            ],
        ),
    ]
    outputs: list[Path] = []
    for fname, title, dno, items in sheets:
        doc = new_cad_doc(ltscale=1.5)
        msp = doc.modelspace()
        _, iy0, ix1, _ = draw_a3_frame(msp)
        draw_title_block_2026(msp, ix1, iy0, drawing_name=title, drawing_no=dno, scale_str="1:1")
        for fn, ox, oy, sc in items:
            fn(DrawCtx(msp, ox, oy, scale=sc, show_dims=show_dims))
        dxf_p = out_dir / folder / f"{fname}.dxf"
        png_p = out_dir / folder / f"{fname}_{suffix}.png"
        save_and_render(doc, dxf_p, png_p, show_lineweight=show_lw)
        outputs.extend([dxf_p, png_p])
    return outputs


def build_hw5(out_dir: Path, show_dims: bool = False) -> list[Path]:
    """第5次作业: P198-199 图6-2 (a)-(g), 7 figs in A3 (2 sheets)."""
    folder = "第9-2次作业" if show_dims else "第5次作业"
    suffix = "不显示线宽" if show_dims else "显示线宽"
    show_lw = not show_dims

    sheets = [
        (
            f"{folder}_P198-199_图6-2_a-d",
            "课本P198-199 图6-2(a)-(d)" + (" 标注" if show_dims else ""),
            "05-1" if not show_dims else "09-2-3",
            [
                (draw_6_2a, 90.0, 222.0, 1.25),
                (draw_6_2b, 275.0, 198.0, 1.20),
                (draw_6_2c, 55.0, 95.0, 1.35),
                (draw_6_2d, 200.0, 82.0, 1.35),
            ],
        ),
        (
            f"{folder}_P199_图6-2_e-g",
            "课本P199 图6-2(e)-(g)" + (" 标注" if show_dims else ""),
            "05-2" if not show_dims else "09-2-4",
            [
                (draw_6_2e, 55.0, 175.0, 1.35),
                (draw_6_2f, 248.0, 205.0, 1.15),
                (draw_6_2g, 115.0, 88.0, 1.50),
            ],
        ),
    ]
    outputs: list[Path] = []
    for fname, title, dno, items in sheets:
        doc = new_cad_doc(ltscale=1.5)
        msp = doc.modelspace()
        _, iy0, ix1, _ = draw_a3_frame(msp)
        draw_title_block_2026(msp, ix1, iy0, drawing_name=title, drawing_no=dno, scale_str="1:1")
        for fn, ox, oy, sc in items:
            fn(DrawCtx(msp, ox, oy, scale=sc, show_dims=show_dims))
        dxf_p = out_dir / folder / f"{fname}.dxf"
        png_p = out_dir / folder / f"{fname}_{suffix}.png"
        save_and_render(doc, dxf_p, png_p, show_lineweight=show_lw)
        outputs.extend([dxf_p, png_p])
    return outputs


def build_hw6(out_dir: Path, show_dims: bool = False) -> list[Path]:
    """第6次作业: P200 图6-2 (h)-(m), 6 figs in A3 (2 sheets), NO lineweight."""
    folder = "第9-2次作业" if show_dims else "第6次作业"
    sheets = [
        (
            f"{folder}_P200_图6-2_h-j",
            "课本P200 图6-2(h)-(j)" + (" 标注" if show_dims else ""),
            "06-1" if not show_dims else "09-2-5",
            [
                (draw_6_2h, 80.0, 185.0, 1.20),
                (draw_6_2i, 225.0, 180.0, 1.05),
                (draw_6_2j, 340.0, 232.0, 0.85),
            ],
        ),
        (
            f"{folder}_P200_图6-2_k-m",
            "课本P200 图6-2(k)-(m)" + (" 标注" if show_dims else ""),
            "06-2" if not show_dims else "09-2-6",
            [
                (draw_6_2k, 118.0, 115.0, 0.95),
                (draw_6_2l, 248.0, 155.0, 1.05),
                (draw_6_2m, 348.0, 115.0, 0.72),
            ],
        ),
    ]
    outputs: list[Path] = []
    for fname, title, dno, items in sheets:
        doc = new_cad_doc(ltscale=1.5)
        msp = doc.modelspace()
        _, iy0, ix1, _ = draw_a3_frame(msp)
        draw_title_block_2026(msp, ix1, iy0, drawing_name=title, drawing_no=dno, scale_str="1:1")
        for fn, ox, oy, sc in items:
            fn(DrawCtx(msp, ox, oy, scale=sc, show_dims=show_dims))
        dxf_p = out_dir / folder / f"{fname}.dxf"
        png_p = out_dir / folder / f"{fname}_不显示线宽.png"
        save_and_render(doc, dxf_p, png_p, show_lineweight=False)
        outputs.extend([dxf_p, png_p])
    return outputs
