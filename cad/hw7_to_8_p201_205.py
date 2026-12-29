"""Generators for textbook P201-P205 (图6-3, 图6-4, 图6-5, 图6-6, 图6-7, 图6-8 a-e).

Covers:
- 第7次作业: P201-202 (图6-3 a-d, 图6-4 a-d, 图6-5 a-b, 图6-6 a-b — 12 figs), A3 frame, NO lineweight.
- 第8次作业: P203-205 (图6-7 a-d, 图6-8 a-e — 9 figs, skipping 6-8(f)), A3 frame, NO lineweight.
- Also reused with show_dims=True for 第9-2次作业 (P197-205 full dimensions, NO lineweight).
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
    DrawCtx,
    add_arc_by_points,
    angle_deg,
    draw_a3_frame,
    draw_title_block_2026,
    external_tangent_points,
    fillet_arc_between_circles,
    new_cad_doc,
    save_and_render,
)


def _regular_polygon_pts(cx: float, cy: float, n: int, r_circum: float, start_deg: float) -> list[tuple[float, float]]:
    return [
        (cx + r_circum * math.cos(math.radians(start_deg + 360.0 * k / n)),
         cy + r_circum * math.sin(math.radians(start_deg + 360.0 * k / n)))
        for k in range(n)
    ]


# ---------------------------------------------------------------------------
# P201: 图 6-3 (a)-(d) & 图 6-4 (a)-(b)
# ---------------------------------------------------------------------------

def draw_6_3a(ctx: DrawCtx):
    # Top ellipse 48x25 at (0,0)
    ctx.ellipse((0, 0), (24.0, 0.0), 12.5 / 24.0)
    ctx.center_cross((0, 0), 26, 15, ext=2)
    # Regular hexagon width across flats 12 (r_in=6 -> r_circum=6/cos30) rotated 45 deg
    r_hex = 6.0 / math.cos(math.radians(30.0))
    ctx.poly(_regular_polygon_pts(0, 0, 6, r_hex, 45.0 + 30.0), closed=True)
    # Left vertical wall (-24, 0) -> (-24, -39)
    p_bl = (-24.0, -39.0)
    p_br = (p_bl[0] + 15.0 * math.cos(math.radians(-30.0)), p_bl[1] + 15.0 * math.sin(math.radians(-30.0)))
    ctx.poly([(-24.0, 0.0), p_bl, p_br], closed=False)
    # Right slanted wall from p_br tangent to right side of ellipse (x/24)^2 + (y/12.5)^2 = 1
    # Transform ellipse to unit circle: u = x/24, v = y/12.5
    u0, v0 = p_br[0] / 24.0, p_br[1] / 12.5
    d2 = u0 * u0 + v0 * v0
    s = math.sqrt(max(0.0, d2 - 1.0))
    # Two tangent points on unit circle; pick right-most (larger u)
    cands = [
        ((u0 + v0 * s) / d2, (v0 - u0 * s) / d2),
        ((u0 - v0 * s) / d2, (v0 + u0 * s) / d2),
    ]
    ut, vt = max(cands, key=lambda p: p[0])
    ctx.line(p_br, (ut * 24.0, vt * 12.5))
    # Front inclined ellipse at (-13, -33), major 15 at -30 deg, minor 8
    ax = 7.5 * math.cos(math.radians(-30.0))
    ay = 7.5 * math.sin(math.radians(-30.0))
    ctx.ellipse((-13.0, -33.0), (ax, ay), 4.0 / 7.5)

    ctx.dim_linear((-24, 12.5), (24, 12.5), (0, 20))
    ctx.dim_linear((24, -12.5), (24, 12.5), (32, 0), angle=90)
    ctx.dim_linear((-24, -39), (-24, 0), (-36, -19.5), angle=90)
    ctx.dim_linear((-24, -33), (-24, 0), (-30, -16.5), angle=90)
    ctx.dim_aligned(p_bl, p_br, -8)
    ctx.dim_angle_text((10, 7), "45°")
    ctx.dim_angle_text((-18, -46), "60°")
    ctx.text("6-3(a)", (0, -56), height=4.0)


def draw_6_3b(ctx: DrawCtx):
    # Outer ellipse 140x100 at (0,0)
    ctx.ellipse((0, 0), (70.0, 0.0), 50.0 / 70.0)
    ctx.center_cross((0, 0), 74, 54, ext=2)
    # Right boss at (37, 0): outer φ50 (R25), inner φ30 (R15) with right keyway width 8
    bx = 37.0
    ctx.circle((bx, 0), 25.0)
    ctx.center_cross((bx, 0), 27, 27, ext=2)
    yk = 4.0
    xk = math.sqrt(15.0**2 - yk**2)
    ak = math.degrees(math.atan2(yk, xk))
    ctx.arc((bx, 0), 15.0, ak, 360.0 - ak)
    ctx.poly([(bx + xk, yk), (bx + 18.5, yk), (bx + 18.5, -yk), (bx + xk, -yk)], closed=False)

    # Top & bottom symmetric offset pockets (offset 9 inward from ellipse -> ~61x41, rib y=±10, left of boss R25)
    # Approximate clean pocket curves using polyline sampled on offset ellipse trimmed at y=±10 and boss circle
    a_in, b_in = 61.0, 41.0
    for sy in (1, -1):
        pts = []
        # Walk along inner ellipse from y=10*sy up/down until intersecting boss outer circle (R25 + 6 wall -> R31)
        for deg in range(180, -1, -3):
            rad = math.radians(deg)
            x = a_in * math.cos(rad)
            y = sy * b_in * math.sin(rad)
            if abs(y) >= 10.0 and math.hypot(x - bx, y) >= 28.0:
                pts.append((x, y))
        if len(pts) >= 2:
            # Close back along y = 10*sy
            x_left = pts[0][0]
            x_right = pts[-1][0]
            # Connect right end down to boss-adjacent point on y=10*sy
            x_rib_r = bx - math.sqrt(max(1.0, 28.0**2 - 10.0**2))
            pts.append((x_rib_r, sy * 10.0))
            pts.append((x_left, sy * 10.0))
            ctx.poly(pts, closed=True)

    ctx.dim_linear((-70, 50), (70, 50), (0, 62))
    ctx.dim_linear((-70, -50), (-70, 50), (-82, 0), angle=90)
    ctx.dim_linear((bx, 50), (70, 50), (53.5, 56))
    ctx.dim_linear((0, -10), (0, 10), (-14, 0), angle=90)
    ctx.dim_diameter((bx, 0), 25.0, -45)
    ctx.dim_diameter((bx, 0), 15.0, -65)
    ctx.dim_linear((bx + 18.5, -4), (bx + 18.5, 4), (bx + 36, 0), angle=90)
    ctx.text("6-3(b)", (0, -64), height=4.5)


def draw_6_3c(ctx: DrawCtx):
    ctx.circle((0, 0), 30.0)
    ctx.circle((0, 0), 28.0)
    ctx.rect(-10, -10, 20, 20)
    ctx.circle((0, 0), 10.0)
    blades = [
        ((0, 10), (0, 28), (10, 10)),
        ((10, 0), (28, 0), (10, -10)),
        ((0, -10), (0, -28), (-10, -10)),
        ((-10, 0), (-28, 0), (-10, 10)),
    ]
    for p1, p2, p3 in blades:
        ctx.line(p1, p2)
        ctx.line(p2, p3)
    ctx.dim_linear((-30, 0), (30, 0), (0, -39), text="φ60")
    ctx.dim_linear((28, 0), (30, 0), (38, 0), text="2")
    ctx.text("6-3(c)", (0, -48), height=4.0)


def draw_6_3d(ctx: DrawCtx):
    c_l, c_r = (0.0, 0.0), (44.0, 0.0)
    ctx.center_cross(c_l, 16, 16, ext=2)
    ctx.center_cross(c_r, 22, 22, ext=2)
    # Left hexagon across flats 16 (r_in=8 -> r_c=8/cos30), rotated so flat normal at 143 deg -> vertex at 143+30
    ctx.poly(_regular_polygon_pts(0, 0, 6, 8.0 / math.cos(math.radians(30.0)), 143.0 + 30.0), closed=True)
    # Right octagon across flats 25 (r_in=12.5 -> r_c=12.5/cos22.5), flat horizontal/vertical -> vertex at 22.5
    ctx.poly(_regular_polygon_pts(44, 0, 8, 12.5 / math.cos(math.radians(22.5)), 22.5), closed=True)

    # Top external tangent line
    pt1, pt2 = external_tangent_points(c_l, 13.0, c_r, 19.0, side=1)
    ctx.line(pt1, pt2)
    # Bottom concave R50 arc externally tangent to R13 and R19
    fc50, pb1, pb2 = fillet_arc_between_circles(c_l, 13.0, c_r, 19.0, 50.0, True, True, pick_hint=(20, -60))
    add_arc_by_points(ctx, fc50, 50.0, pb1, pb2, short=True)

    ctx.arc(c_l, 13.0, angle_deg(c_l, pt1), angle_deg(c_l, pb1))
    ctx.arc(c_r, 19.0, angle_deg(c_r, pb2), angle_deg(c_r, pt2))

    ctx.dim_linear(c_l, c_r, (22, 28))
    ctx.dim_diameter(c_l, 13.0, 210)
    ctx.dim_diameter(c_r, 19.0, 35)
    ctx.dim_radius(fc50, 50.0, 100)
    ctx.dim_linear((44 - 12.5, -12.5), (44 + 12.5, -12.5), (44, -27))
    ctx.dim_angle_text((-12, 16), "143°")
    ctx.text("6-3(d)", (22, -37), height=4.0)


def draw_6_4a(ctx: DrawCtx):
    ctx.rect(0, 0, 120, 100)
    ctx.rect(12, 12, 96, 76)
    ctx.line((92, 12), (92, 88))
    ctx.poly([(12, 78), (72, 78), (72, 22), (12, 22)], closed=False)
    ctx.poly([(12, 66), (60, 66), (60, 34), (12, 34)], closed=False)
    ctx.dim_linear((0, 0), (120, 0), (60, -18))
    ctx.dim_linear((0, 0), (12, 0), (6, -9))
    ctx.dim_linear((12, 0), (60, 0), (36, -9))
    ctx.dim_linear((108, 0), (120, 0), (114, -9))
    ctx.dim_linear((0, 0), (0, 100), (-12, 50), angle=90)
    ctx.dim_linear((12, 100), (72, 100), (42, 109))
    ctx.dim_linear((92, 100), (120, 100), (106, 109))
    ctx.dim_linear((120, 12), (120, 88), (138, 50), angle=90)
    ctx.dim_linear((120, 22), (120, 78), (130, 50), angle=90)
    ctx.dim_linear((60, 34), (60, 66), (48, 50), angle=90)
    ctx.text("6-4(a)", (60, -28), height=4.5)


def draw_6_4b(ctx: DrawCtx):
    ctx.rect(-50, 0, 100, 22)
    ctx.rect(-38, 22, 76, 100)
    ctx.line((-38, 106), (38, 106))
    ctx.poly([(-28, 122), (-28, 62), (28, 62), (28, 122)], closed=False)
    ctx.line((-16, 22), (-16, 62))
    ctx.line((16, 22), (16, 62))
    ctx.dim_linear((-38, 122), (38, 122), (0, 134))
    ctx.dim_linear((-38, 122), (-28, 122), (-33, 127))
    ctx.dim_linear((28, 122), (38, 122), (33, 127))
    ctx.dim_linear((-38, 106), (-38, 122), (-48, 114), angle=90)
    ctx.dim_linear((38, 62), (38, 122), (48, 92), angle=90)
    ctx.dim_linear((50, 22), (50, 122), (58, 72), angle=90)
    ctx.dim_linear((50, 0), (50, 22), (58, 11), angle=90)
    ctx.dim_linear((-50, 0), (-38, 0), (-44, -9))
    ctx.dim_linear((-38, 0), (-16, 0), (-27, -9))
    ctx.dim_linear((16, 0), (38, 0), (27, -9))
    ctx.dim_linear((38, 0), (50, 0), (44, -9))
    ctx.dim_linear((-50, 0), (50, 0), (0, -18))
    ctx.text("6-4(b)", (0, -28), height=4.5)


# ---------------------------------------------------------------------------
# P202: 图 6-4 (c)-(d), 图 6-5 (a)-(b), 图 6-6 (a)-(b)
# ---------------------------------------------------------------------------

def draw_6_4c(ctx: DrawCtx):
    R = 45.0
    ctx.circle((0, 0), R)
    up = _regular_polygon_pts(0, 0, 3, R, 90.0)
    ctx.poly(up, closed=True)
    # Inverted triangle outer 3 star tips (outside upright triangle)
    inv = _regular_polygon_pts(0, 0, 3, R, 270.0)
    # Each edge of inverted triangle meets upright triangle at 1/3 and 2/3 along its length
    for i in range(3):
        p0, p1 = inv[i], inv[(i + 1) % 3]
        q1 = (p0[0] + (p1[0] - p0[0]) / 3.0, p0[1] + (p1[1] - p0[1]) / 3.0)
        q2 = (p0[0] + 2.0 * (p1[0] - p0[0]) / 3.0, p0[1] + 2.0 * (p1[1] - p0[1]) / 3.0)
        ctx.line(p0, q1)
        ctx.line(q2, p1)
    # 6-petal rosette arcs R=45 centered at 6 vertices passing through (0,0)
    for k in range(6):
        ang = 30.0 + 60.0 * k
        cx, cy = R * math.cos(math.radians(ang)), R * math.sin(math.radians(ang))
        # Arc spanning 120 deg facing origin
        ctx.arc((cx, cy), R, (ang + 120.0) % 360.0, (ang + 240.0) % 360.0)
    ctx.dim_diameter((0, 0), R, 45)
    ctx.text("6-4(c)", (0, -56), height=4.0)


def draw_6_4d(ctx: DrawCtx):
    ctx.rect(-50, -50, 100, 100)
    # Two interlocking stadium rings (R25 outer, R13 inner)
    # Vertical ring: ends at (0, ±25), x = ±25 and x = ±13
    # Horizontal ring: ends at (±25, 0), y = ±25 and y = ±13
    ctx.arc((0, 25), 25.0, 0.0, 180.0)
    ctx.arc((0, 25), 13.0, 0.0, 180.0)
    ctx.arc((0, -25), 25.0, 180.0, 360.0)
    ctx.arc((0, -25), 13.0, 180.0, 360.0)
    ctx.arc((25, 0), 25.0, 270.0, 90.0)
    ctx.arc((25, 0), 13.0, 270.0, 90.0)
    ctx.arc((-25, 0), 25.0, 90.0, 270.0)
    ctx.arc((-25, 0), 13.0, 90.0, 270.0)

    # Over/under weave segments at the 4 crossings:
    # Top-left: H over V; Top-right: V over H; Bottom-right: H over V; Bottom-left: V over H
    # Vertical straight edges x ∈ {-25, -13, +13, +25}:
    for x in (-25, -13):
        ctx.line((x, -25), (x, 13))  # bottom-left V over H, stops under top-left H
    for x in (13, 25):
        ctx.line((x, -13), (x, 25))  # top-right V over H, stops under bottom-right H
    # Horizontal straight edges y ∈ {-25, -13, +13, +25}:
    for y in (13, 25):
        ctx.line((-25, y), (13, y))  # top-left H over V, stops under top-right V
    for y in (-25, -13):
        ctx.line((-13, y), (25, y))  # bottom-right H over V, stops under bottom-left V

    ctx.dim_linear((-50, -50), (50, -50), (0, -60))
    ctx.dim_linear((-50, -50), (-50, 50), (-60, 0), angle=90)
    ctx.dim_radius((25, 0), 25.0, 35)
    ctx.dim_radius((25, 0), 13.0, 145)
    ctx.text("6-4(d)", (0, -70), height=4.0)


def draw_6_5a(ctx: DrawCtx):
    ctx.rect(-40, -40, 80, 80)
    r_in = 20.0 / math.cos(math.radians(15.0))
    for k in range(12):
        a0 = math.radians(30.0 * k)
        a_l = math.radians(30.0 * k - 15.0)
        a_r = math.radians(30.0 * k + 15.0)
        p_tip = (40.0 * math.cos(a0), 40.0 * math.sin(a0))
        p_l = (r_in * math.cos(a_l), r_in * math.sin(a_l))
        p_r = (r_in * math.cos(a_r), r_in * math.sin(a_r))
        ctx.poly([(0, 0), p_l, p_tip, p_r], closed=True)
    ctx.dim_linear((-40, -40), (40, -40), (0, -50))
    ctx.dim_linear((40, -40), (40, 40), (50, 0), angle=90)
    ctx.text("6-5(a)", (0, -60), height=4.0)


def draw_6_5b(ctx: DrawCtx):
    r0 = 11.0
    ctx.circle((0, 0), r0)
    ctx.poly(_regular_polygon_pts(0, 0, 3, r0, 90.0), closed=True)
    # 6 regular pentagons outward on each edge of hexagon circumscribed about R11
    s = 22.0 / math.sqrt(3.0)
    # Center of regular pentagon on edge at angle theta (inward normal -theta, outward +theta):
    # apothem of pentagon = s / (2*tan(36))
    a_pent = s / (2.0 * math.tan(math.radians(36.0)))
    r_pent = s / (2.0 * math.sin(math.radians(36.0)))
    r_out = r0 + a_pent + r_pent
    for k in range(6):
        th = 60.0 * k
        rad = math.radians(th)
        pcx = (r0 + a_pent) * math.cos(rad)
        pcy = (r0 + a_pent) * math.sin(rad)
        ctx.poly(_regular_polygon_pts(pcx, pcy, 5, r_pent, th), closed=True)
    ctx.circle((0, 0), r_out)
    ctx.rect(-r_out, -r_out, 2 * r_out, 2 * r_out)
    ctx.dim_diameter((0, 0), r0, 45)
    ctx.text("6-5(b)", (0, -r_out - 12), height=4.0)


def draw_6_6a(ctx: DrawCtx):
    ctx.rect(-25, -17.5, 50, 35)
    ctx.circle((0, 0), 9.0)
    ctx.circle((0, 0), 6.0)
    ctx.line((-25, 13.0), (25, 13.0), layer=L_HIDDEN)
    ctx.line((-25, -13.0), (25, -13.0), layer=L_HIDDEN)
    ctx.line((-30, 0), (30, 0), layer=L_CENTER)
    ctx.line((0, -21), (0, 21), layer=L_CENTER)
    ctx.dim_linear((-25, -17.5), (25, -17.5), (0, -26))
    ctx.dim_linear((25, -13), (25, 13), (33, 0), angle=90, text="φ26")
    ctx.dim_linear((25, -17.5), (25, 17.5), (41, 0), angle=90, text="φ35")
    ctx.dim_diameter((0, 0), 9.0, 135)
    ctx.dim_diameter((0, 0), 6.0, 35)
    ctx.text("6-6(a)", (0, -35), height=4.0)


def draw_6_6b(ctx: DrawCtx):
    # Left two bosses at (0, ±41), hole φ20 (R10), outer R20
    ctx.line((-26, 0), (142, 0), layer=L_CENTER)
    ctx.line((0, -66), (0, 66), layer=L_CENTER)
    for cy in (-41.0, 41.0):
        ctx.circle((0, cy), 10.0)
        ctx.line((-24, cy), (24, cy), layer=L_CENTER)

    # Tangent from (90, 15) to top R20 at (0, 41)
    dx, dy = 90.0, 15.0 - 41.0
    d = math.hypot(dx, dy)
    ang_base = math.atan2(dy, dx)
    # Normal from (0,41) to tangent point on upper-right side
    ang_t = ang_base + math.acos(20.0 / d)
    pt_top = (20.0 * math.cos(ang_t), 41.0 + 20.0 * math.sin(ang_t))
    pt_bot = (pt_top[0], -pt_top[1])

    ctx.line((-20, -41), (-20, 41))
    ctx.arc((0, 41), 20.0, angle_deg((0, 41), pt_top), 180.0)
    ctx.arc((0, -41), 20.0, 180.0, angle_deg((0, -41), pt_bot))
    ctx.poly([pt_top, (90, 15), (135, 15), (135, -15), (90, -15), pt_bot], closed=False)

    # Hidden lines: x=20 back edge + through-hole at x=115 (±8)
    y_at_20 = pt_top[1] + (15.0 - pt_top[1]) * (20.0 - pt_top[0]) / (90.0 - pt_top[0])
    ctx.line((20, -y_at_20), (20, y_at_20), layer=L_HIDDEN)
    ctx.line((107, -15), (107, 15), layer=L_HIDDEN)
    ctx.line((123, -15), (123, 15), layer=L_HIDDEN)
    ctx.line((115, -20), (115, 20), layer=L_CENTER)

    ctx.dim_linear((0, -41), (0, 41), (-32, 0), angle=90)
    ctx.dim_linear((0, 0), (135, 0), (67.5, -62))
    ctx.dim_linear((90, -15), (135, -15), (112.5, -36))
    ctx.dim_linear((115, -15), (135, -15), (125, -26))
    ctx.dim_linear((135, -15), (135, 15), (146, 0), angle=90)
    ctx.dim_radius((0, 41), 20.0, 135)
    ctx.dim_diameter((0, 41), 10.0, 45)
    ctx.text("6-6(b)", (55, -74), height=4.5)


# ---------------------------------------------------------------------------
# P203: 图 6-7 (a)-(d)
# ---------------------------------------------------------------------------

def _draw_6_7ab_common(ctx: DrawCtx, flip: bool, label: str):
    R_out, R_in = 42.0, 38.0
    ctx.circle((0, 0), R_out)
    ctx.circle((0, 0), R_in)
    ctx.center_cross((0, 0), R_out + 4, R_out + 4, ext=2)

    # 8-pointed star polyline (4 cardinal r=19, 4 diagonal r=15)
    star = []
    for k in range(16):
        ang = math.radians(k * 22.5)
        if k % 4 == 0:
            r = 19.0
        elif k % 4 == 2:
            r = 16.0
        else:
            r = 12.0
        star.append((r * math.cos(ang), r * math.sin(ang)))
    ctx.poly(star, closed=True)

    # Hatch 4 quadrants separately with opposing 45 deg angles
    for q in range(4):
        a_start = q * 90.0
        a_end = (q + 1) * 90.0
        arc_pts = [
            (R_in * math.cos(math.radians(a)), R_in * math.sin(math.radians(a)))
            for a in range(int(a_start), int(a_end) + 1, 5)
        ]
        # Inner boundary along star in this quadrant
        i0 = q * 4
        inner_pts = [star[(i0 + j) % 16] for j in range(4, -1, -1)]
        poly_q = arc_pts + inner_pts
        ang_h = 0.0 if ((q % 2 == 0) ^ flip) else 90.0
        ctx.hatch_poly([poly_q], pattern="ANSI31", scale=1.5, angle=ang_h)

    ctx.text(label, (0, -52), height=4.0)


def draw_6_7a(ctx: DrawCtx):
    _draw_6_7ab_common(ctx, flip=False, label="6-7(a)")


def draw_6_7b(ctx: DrawCtx):
    _draw_6_7ab_common(ctx, flip=True, label="6-7(b)")


def draw_6_7c(ctx: DrawCtx):
    # House elevation: roof trapezoid + brick wall + window + door + text islands
    roof = [(-55, 42), (55, 42), (35, 65), (-35, 65)]
    wall = [(-40, 0), (40, 0), (40, 42), (-40, 42)]
    win = [(-25, 22), (-10, 22), (-10, 35), (-25, 35)]
    door = [(10, 0), (26, 0), (26, 26), (10, 26)]
    t_roof = [(-28, 50), (-10, 50), (-10, 58), (-28, 58)]
    t_wall = [(2, 30), (18, 30), (18, 38), (2, 38)]

    ctx.poly(roof, closed=True)
    ctx.poly(wall, closed=True)
    ctx.poly(win, closed=True)
    ctx.line((-17.5, 22), (-17.5, 35))
    ctx.line((-25, 28.5), (-10, 28.5))
    ctx.poly(door, closed=True)
    ctx.circle((13.0, 12.0), 1.3)

    ctx.hatch_poly([roof, t_roof], pattern="ANSI31", scale=1.4, angle=45.0)
    ctx.hatch_poly([wall, win, door, t_wall], pattern="AR-BRSTD", scale=0.45, angle=0.0)
    ctx.text("屋顶", (-19, 54), height=3.8, layer=L_DIM)
    ctx.text("外墙", (10, 34), height=3.8, layer=L_DIM)
    ctx.text("6-7(c)", (0, -10), height=4.0)


def draw_6_7d(ctx: DrawCtx):
    # Full section of stepped flanged housing (total L=295, red-pen chamfer 10x45°)
    ctx.line((-12, 0), (308, 0), layer=L_CENTER)
    for sy in (1, -1):
        # Upper/lower main hatched solid wall (broken into two regions by bolt hole y ∈ [110, 130])
        # Main lower/inner solid region (from bore up to outer profile, stopping at bolt hole bottom y=110)
        poly_main = [
            (0, sy * 65), (10, sy * 75), (140, sy * 75), (140, sy * 95),
            (186, sy * 95), (186, sy * 110), (211, sy * 110), (211, sy * 95),
            (285, sy * 95), (295, sy * 85), (295, sy * 70), (186, sy * 70),
            (186, sy * 42.5), (163, sy * 42.5), (163, sy * 58), (153, sy * 58),
            (153, sy * 42.5), (105, sy * 42.5), (105, sy * 58), (85, sy * 58),
            (85, sy * 42.5), (40, sy * 42.5), (40, sy * 58), (30, sy * 58),
            (30, sy * 42.5), (0, sy * 42.5),
        ]
        poly_flange_top = [
            (186, sy * 130), (211, sy * 130), (211, sy * 140), (186, sy * 140),
        ]
        ctx.poly(poly_main, closed=True)
        ctx.poly(poly_flange_top, closed=True)
        ctx.hatch_poly([poly_main], pattern="ANSI31", scale=4.0, angle=0.0)
        ctx.hatch_poly([poly_flange_top], pattern="ANSI31", scale=4.0, angle=0.0)
        # Bolt hole vertical walls & centerline
        ctx.line((186, sy * 110), (186, sy * 130))
        ctx.line((211, sy * 110), (211, sy * 130))
        ctx.line((178, sy * 120), (220, sy * 120), layer=L_CENTER)

    # Bore left/right closing lines & groove vertical lines across bore
    ctx.line((0, -42.5), (0, 42.5))
    ctx.line((186, -70), (186, 70))
    ctx.line((295, -70), (295, 70))
    for x in (30, 40, 85, 105, 153, 163):
        ctx.line((x, -42.5), (x, 42.5))

    ctx.dim_linear((0, -140), (295, -140), (147.5, -172))
    ctx.dim_linear((0, -140), (140, -140), (70, -156))
    ctx.dim_linear((140, -140), (186, -140), (163, -156))
    ctx.dim_linear((186, -140), (211, -140), (198.5, -156))
    ctx.dim_linear((0, 95), (30, 95), (15, 112))
    ctx.dim_linear((30, 95), (85, 95), (57.5, 112))
    ctx.dim_linear((85, 95), (153, 95), (119, 112))
    ctx.dim_linear((0, -42.5), (0, 42.5), (-18, 0), angle=90, text="φ85")
    ctx.dim_linear((0, -75), (0, 75), (-34, 0), angle=90, text="φ150")
    ctx.dim_linear((295, -70), (295, 70), (312, 0), angle=90, text="φ140")
    ctx.dim_linear((295, -95), (295, 95), (328, 0), angle=90, text="φ190")
    ctx.dim_linear((211, -120), (211, 120), (344, 0), angle=90, text="φ240")
    ctx.dim_linear((211, -140), (211, 140), (360, 0), angle=90, text="φ280")
    ctx.dim_angle_text((35, -90), "10×45°")
    ctx.text("6-7(d)", (147, -190), height=7.0)


# ---------------------------------------------------------------------------
# P204-205: 图 6-8 (a)-(e) (skipping (f) per requirement)
# ---------------------------------------------------------------------------

def draw_6_8a(ctx: DrawCtx):
    ctx.center_cross((0, 0), 32, 42, ext=2)
    ctx.arc((0, 0), 20.0, 215.0, 325.0, layer=L_CENTER)
    # Lower outer R28 & tips R8 at (±20, 0)
    ctx.arc((0, 0), 28.0, 180.0, 360.0)
    for sx in (-1, 1):
        ctx.arc((sx * 20.0, 0.0), 8.0, 0.0, 180.0)
        hx = sx * 20.0 * math.cos(math.radians(45.0))
        hy = -20.0 * math.sin(math.radians(45.0))
        ctx.circle((hx, hy), 4.0)
        ctx.center_cross((hx, hy), 6, 6, ext=1.5)

    # Upper lug R10 at (0, 29), inner slot R6 length 16 (centers (0, 29) and (0, 13))
    ctx.arc((0, 29.0), 10.0, 0.0, 180.0)
    ctx.arc((0, 29.0), 6.0, 0.0, 180.0)
    ctx.arc((0, 13.0), 6.0, 180.0, 360.0)
    ctx.line((-6.0, 13.0), (-6.0, 29.0))
    ctx.line((6.0, 13.0), (6.0, 29.0))

    # R5 fillets blending x=±10 to R8 tips at (±20, 0)
    # Fillet center at (±15, yc) where (15-20)^2 + yc^2 = (8+5)^2 -> yc = 12.0
    for sx in (-1, 1):
        fc = (sx * 15.0, 12.0)
        p_lug = (sx * 10.0, 12.0)
        p_tip = (sx * (20.0 - 8.0 * 5.0 / 13.0), 8.0 * 12.0 / 13.0)
        ctx.line((sx * 10.0, 29.0), p_lug)
        add_arc_by_points(ctx, fc, 5.0, p_lug, p_tip, short=True)
        # Inner crescent segment from tip down to inner valley
        ctx.arc((0, 0), 12.0, 180.0, 360.0)

    ctx.dim_linear((0, 13), (0, 29), (22, 21), angle=90)
    ctx.dim_linear((0, 0), (0, 29), (34, 14.5), angle=90)
    ctx.dim_radius((0, 29), 10.0, 45)
    ctx.dim_radius((0, 29), 6.0, 135)
    ctx.dim_radius((20, 0), 8.0, 45)
    ctx.dim_radius((0, 0), 28.0, 210)
    ctx.dim_diameter((14.14, -14.14), 4.0, -45, text="2×φ8")
    ctx.dim_angle_text((0, -10), "90°")
    ctx.text("6-8(a)", (0, -39), height=4.0)


def draw_6_8b(ctx: DrawCtx):
    ctx.line((-5, 0), (96, 0), layer=L_CENTER)
    ctx.poly([(16, 10), (0, 10), (0, -10), (16, -10)], closed=False)
    ctx.line((16, -15), (16, 15))
    ctx.circle((8.0, 0.0), 2.5)
    ctx.center_cross((8.0, 0.0), 5, 5, ext=1.5)

    # Upper & lower symmetric handle contours
    c15 = (16.0, 0.0)
    c50_u = (61.0, -20.0 * math.sqrt(3.0))
    c10 = (81.0, 0.0)
    fc12_u, p12_15, p12_50 = fillet_arc_between_circles(c15, 15.0, c50_u, 50.0, 12.0, True, True, pick_hint=(30, 20))
    # Tangent point between R50 (c50_u) and R10 (c10)
    dx, dy = c10[0] - c50_u[0], c10[1] - c50_u[1]
    d = math.hypot(dx, dy)
    p50_10 = (c50_u[0] + 50.0 * dx / d, c50_u[1] + 50.0 * dy / d)

    for sy in (1, -1):
        add_arc_by_points(ctx, c15, 15.0, (16.0, sy * 15.0), (p12_15[0], sy * p12_15[1]), short=True)
        add_arc_by_points(ctx, (fc12_u[0], sy * fc12_u[1]), 12.0, (p12_15[0], sy * p12_15[1]), (p12_50[0], sy * p12_50[1]), short=True)
        add_arc_by_points(ctx, (c50_u[0], sy * c50_u[1]), 50.0, (p12_50[0], sy * p12_50[1]), (p50_10[0], sy * p50_10[1]), short=True)
    ctx.arc(c10, 10.0, angle_deg(c10, (p50_10[0], -p50_10[1])), angle_deg(c10, p50_10))

    ctx.dim_linear((0, -10), (0, 10), (-11, 0), angle=90, text="φ20")
    ctx.dim_linear((8, -10), (16, -10), (12, -24))
    ctx.dim_linear((16, -10), (61, -10), (38.5, -24))
    ctx.dim_linear((0, -10), (16, -10), (8, -32))
    ctx.dim_linear((16, -10), (91, -10), (53.5, -32))
    ctx.dim_diameter((8, 0), 2.5, 125)
    ctx.dim_radius(fc12_u, 12.0, 50)
    ctx.dim_radius(c50_u, 50.0, 75)
    ctx.dim_radius(c10, 10.0, 30)
    ctx.text("6-8(b)", (45, -42), height=4.0)


def draw_6_8c(ctx: DrawCtx):
    ctx.center_cross((0, 0), 44, 44, ext=2)
    ctx.circle((0, 0), 31.0)

    # Two small lugs centered on R40 at +30 deg and 195 deg
    lug_angs = [30.0, 195.0]
    lug_centers = [(40.0 * math.cos(math.radians(a)), 40.0 * math.sin(math.radians(a))) for a in lug_angs]
    for c, a in zip(lug_centers, lug_angs):
        ctx.circle(c, 5.0)
        ctx.center_cross(c, 9, 9, ext=1.5)
        # Outer R8 arc outside R40 (intersects R40 at ±acos(4/40) ~ ±84 deg from radial)
        ctx.arc(c, 8.0, a - 84.3, a + 84.3)

    # Main R40 circle arcs between lugs & connecting arm
    # Upper arm vertical x=40 meets R40 at (40, 0) -> angle 0
    # Lower arm -30 deg tangent to R40 at (-20, -34.641) -> angle 240
    # Lug 1 at 30 deg spans ~30 ± 11.5 deg on R40; Lug 2 at 195 deg spans ~195 ± 11.5 deg on R40
    ctx.arc((0, 0), 40.0, 0.0, 18.5)
    ctx.arc((0, 0), 40.0, 41.5, 183.5)
    ctx.arc((0, 0), 40.0, 206.5, 240.0)

    # Upper arm vertical x=40 filleted with R20 to y=-42 -> center (60, -22)
    ctx.line((40, 0), (40, -22))
    ctx.arc((60, -22), 20.0, 180.0, 270.0)
    ctx.line((60, -42), (111, -42))

    # Right flange edge x=114 with red-pen R3 corner fillets
    ctx.arc((111, -45), 3.0, 0.0, 90.0)
    ctx.line((114, -45), (114, -63))
    ctx.arc((111, -63), 3.0, 270.0, 360.0)

    # Lower arm -30 deg tangent to R40 at (-20, -34.641), filleted with R20 to y=-66
    # Line direction (cos(-30), sin(-30)), outward normal (-0.5, -sqrt3/2)
    # Offset inward by 20: distance from origin = 20 -> line (-0.5)x + (-sqrt3/2)y = 20
    # Intersect with y = -66 + 20 = -46 -> -0.5*x + 46*sqrt3/2 = 20 -> x = 46*sqrt3 - 40 = 39.6743
    fc_low = (46.0 * math.sqrt(3.0) - 40.0, -46.0)
    p_low_tan = (fc_low[0] - 20.0 * 0.5, fc_low[1] - 20.0 * math.sqrt(3.0) / 2.0)
    ctx.line((-20.0, -20.0 * math.sqrt(3.0)), p_low_tan)
    add_arc_by_points(ctx, fc_low, 20.0, p_low_tan, (fc_low[0], -66.0), short=True)
    ctx.line((fc_low[0], -66.0), (111.0, -66.0))

    # 3 x φ12 holes on flange at y=-54, x=54, 78, 102
    for hx in (54.0, 78.0, 102.0):
        ctx.circle((hx, -54.0), 6.0)
        ctx.center_cross((hx, -54.0), 8, 8, ext=1.5)

    ctx.dim_diameter((0, 0), 40.0, 135)
    ctx.dim_diameter((0, 0), 31.0, 225)
    ctx.dim_linear((0, -66), (114, -66), (57, -86))
    ctx.dim_linear((54, -54), (78, -54), (66, -75))
    ctx.dim_linear((78, -54), (102, -54), (90, -75))
    ctx.dim_linear((102, -54), (114, -54), (108, -75))
    ctx.dim_linear((114, -66), (114, -42), (126, -54), angle=90)
    ctx.dim_linear((114, -66), (114, 0), (138, -33), angle=90)
    ctx.dim_radius((60, -22), 20.0, 225)
    ctx.dim_radius((111, -45), 3.0, 45)
    ctx.dim_diameter((78, -54), 6.0, 60, text="3×φ12")
    ctx.text("6-8(c)", (50, -96), height=4.5)


def draw_6_8d(ctx: DrawCtx):
    # Wrench / connecting rod: centers (0,0) and (132,0)
    c_l, c_r = (0.0, 0.0), (132.0, 0.0)
    ctx.line((-20, 0), (180, 0), layer=L_CENTER)
    ctx.center_cross(c_l, 16, 16, ext=2)
    ctx.center_cross(c_r, 46, 46, ext=2)

    ctx.circle(c_l, 7.5)
    ctx.circle(c_r, 22.0)
    # Inscribed hexagon in φ44 (width across flats = 38.11 per red-pen correction)
    ctx.poly(_regular_polygon_pts(132, 0, 6, 22.0, 90.0), closed=True)

    # Outer contour: left R14, tapered arm (span 44 -> y=±22 at head junction), R33 top & R22 bottom fillets into right R44
    # Top fillet R33 tangent to y=+22 (yc=55) and externally tangent to R44 at (132,0) (dist=77)
    fc_top = (132.0 - math.sqrt(77.0**2 - 55.0**2), 55.0)
    pt_arm = (fc_top[0], 22.0)
    d_t = math.hypot(fc_top[0] - 132.0, fc_top[1])
    pt_r = (132.0 + 44.0 * (fc_top[0] - 132.0) / d_t, 44.0 * fc_top[1] / d_t)

    # Bottom fillet R22 tangent to y=-22 (yc=-44) and externally tangent to R44 at (132,0) (dist=66)
    fc_bot = (132.0 - math.sqrt(66.0**2 - 44.0**2), -44.0)
    pb_arm = (fc_bot[0], -22.0)
    d_b = math.hypot(fc_bot[0] - 132.0, fc_bot[1])
    pb_r = (132.0 + 44.0 * (fc_bot[0] - 132.0) / d_b, 44.0 * fc_bot[1] / d_b)

    # Tangent lines from left R14 to pt_arm and pb_arm
    ctx.arc(c_l, 14.0, 82.0, 278.0)
    p_l_top = (14.0 * math.cos(math.radians(82.0)), 14.0 * math.sin(math.radians(82.0)))
    p_l_bot = (14.0 * math.cos(math.radians(278.0)), 14.0 * math.sin(math.radians(278.0)))
    ctx.line(p_l_top, pt_arm)
    ctx.line(p_l_bot, pb_arm)
    add_arc_by_points(ctx, fc_top, 33.0, pt_arm, pt_r, short=True)
    add_arc_by_points(ctx, fc_bot, 22.0, pb_arm, pb_r, short=True)
    ctx.arc(c_r, 44.0, angle_deg(c_r, pb_r), angle_deg(c_r, pt_r))

    ctx.dim_linear(c_l, c_r, (66, -54))
    ctx.dim_diameter(c_l, 7.5, 45)
    ctx.dim_radius(c_l, 14.0, 145)
    ctx.dim_diameter(c_r, 22.0, 35)
    ctx.dim_radius(c_r, 44.0, 130)
    ctx.dim_radius(fc_top, 33.0, 240)
    ctx.dim_radius(fc_bot, 22.0, 110)
    ctx.dim_aligned((132 - 19.05, 11), (132 + 19.05, -11), 24, text="38.11")
    ctx.text("6-8(d)", (66, -66), height=4.5)


def draw_6_8e(ctx: DrawCtx):
    # Crane hook / latch bracket on flat base (length 175: x in [-80, 95], thickness 15)
    ctx.line((0, -6), (0, 125), layer=L_CENTER)
    ctx.line((-70, 74), (100, 74), layer=L_CENTER)

    # Base plate with R5 top-left and top-right corners
    ctx.poly([(-80, 10), (-80, 0), (95, 0), (95, 10)], closed=False)
    ctx.arc((-75, 10), 5.0, 90.0, 180.0)
    ctx.arc((90, 10), 5.0, 0.0, 90.0)
    ctx.line((-75, 15), (-50, 15))

    # Inner hook arc R40 centered at (5, 71)
    c40 = (5.0, 71.0)
    # Left nose R10: top at y=96 -> center (-50, 86)
    c10 = (-50.0, 86.0)
    # Right outer arc R80: tangent to inner hook top & curving down to right wall at x=85 (R5 fillet to y=15)
    c80 = (5.0, 71.0)  # concentric with inner arc for clean wall thickness 40
    # Upper-left outer arc R60 (red-pen correction): externally/internally blending nose R10 to top of R80
    # Center of R60 passing over nose (-50, 86, R10) and blending to top of hook:
    c60 = (0.0, 56.0)  # R60 reaches y=116, dist to (-50, 86) = sqrt(2500+900)=58.3 -> close blend
    # Use exact fillet_arc_between_circles for R60 enclosing R10 at (-50,86) and R40 at (5,71)
    fc60, p60_n, p60_t = fillet_arc_between_circles(c10, 10.0, c40, 40.0, 60.0, False, False, pick_hint=(-15, 55))
    # Right outer R80 from top down to x=85, y=20, then R5 fillet to y=15 -> (90, 15)
    ctx.arc(c80, 80.0, -39.6, 85.0)
    p_r80_bot = (c80[0] + 80.0 * math.cos(math.radians(-39.6)), c80[1] + 80.0 * math.sin(math.radians(-39.6)))
    ctx.line(p_r80_bot, (66.6, 20.0))
    ctx.arc((71.6, 20.0), 5.0, 180.0, 270.0)
    ctx.line((71.6, 15.0), (90.0, 15.0))

    # Top R60 arc & nose R10
    p_r80_top = (c80[0] + 80.0 * math.cos(math.radians(85.0)), c80[1] + 80.0 * math.sin(math.radians(85.0)))
    add_arc_by_points(ctx, fc60, 60.0, p60_n, p_r80_top, short=True)
    ctx.arc(c10, 10.0, 130.0, 310.0)

    # Inner hook R40 & lower neck to (-50, 15)
    ctx.arc(c40, 40.0, -100.0, 135.0)
    p_in_top = (c40[0] + 40.0 * math.cos(math.radians(135.0)), c40[1] + 40.0 * math.sin(math.radians(135.0)))
    p_n_bot = (c10[0] + 10.0 * math.cos(math.radians(310.0)), c10[1] + 10.0 * math.sin(math.radians(310.0)))
    ctx.line(p_n_bot, p_in_top)
    p_in_bot = (c40[0] + 40.0 * math.cos(math.radians(-100.0)), c40[1] + 40.0 * math.sin(math.radians(-100.0)))
    ctx.line(p_in_bot, (-50.0, 15.0))

    ctx.dim_linear((-80, 0), (95, 0), (7.5, -18))
    ctx.dim_linear((0, 0), (95, 0), (47.5, -9))
    ctx.dim_linear((-80, 0), (-80, 74), (-95, 37), angle=90)
    ctx.dim_linear((-80, 74), (-80, 96), (-95, 85), angle=90)
    ctx.dim_linear((-50, 15), (0, 15), (-25, 28))
    ctx.dim_radius(c10, 10.0, 180)
    ctx.dim_radius(fc60, 60.0, 120)
    ctx.dim_radius(c40, 40.0, 50)
    ctx.dim_radius(c80, 80.0, 20)
    ctx.text("6-8(e)", (10, -30), height=5.0)


# ---------------------------------------------------------------------------
# Sheet builders
# ---------------------------------------------------------------------------

def build_hw7(out_dir: Path, show_dims: bool = False) -> list[Path]:
    """第7次作业: P201-202 (图6-3, 6-4, 6-5, 6-6, 12 figs) in A3 (3 sheets), NO lineweight."""
    folder = "第9-2次作业" if show_dims else "第7次作业"
    sheets = [
        (
            f"{folder}_P201_图6-3_a-d",
            "课本P201 图6-3(a)-(d)" + (" 标注" if show_dims else ""),
            "07-1" if not show_dims else "09-2-7",
            [
                (draw_6_3a, 95.0, 238.0, 1.35),
                (draw_6_3b, 275.0, 212.0, 0.95),
                (draw_6_3c, 95.0, 88.0, 1.35),
                (draw_6_3d, 205.0, 95.0, 1.25),
            ],
        ),
        (
            f"{folder}_P201-202_图6-4_a-d",
            "课本P201-202 图6-4(a)-(d)" + (" 标注" if show_dims else ""),
            "07-2" if not show_dims else "09-2-8",
            [
                (draw_6_4a, 52.0, 178.0, 0.88),
                (draw_6_4b, 295.0, 165.0, 0.82),
                (draw_6_4c, 105.0, 82.0, 1.05),
                (draw_6_4d, 230.0, 88.0, 0.85),
            ],
        ),
        (
            f"{folder}_P202_图6-5_6-6",
            "课本P202 图6-5、图6-6" + (" 标注" if show_dims else ""),
            "07-3" if not show_dims else "09-2-9",
            [
                (draw_6_5a, 95.0, 215.0, 1.15),
                (draw_6_5b, 265.0, 215.0, 1.40),
                (draw_6_6a, 95.0, 88.0, 1.55),
                (draw_6_6b, 210.0, 105.0, 0.78),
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


def build_hw8(out_dir: Path, show_dims: bool = False) -> list[Path]:
    """第8次作业: P203-205 (图6-7 a-d, 图6-8 a-e — 9 figs, skip 6-8f), NO lineweight."""
    folder = "第9-2次作业" if show_dims else "第8次作业"
    # Note: 图6-8 itself asks "并标注尺寸", so show_dims=True for 图6-8 in 第9-2次作业 (and also helpful in 第8次作业)
    dims_6_7 = show_dims
    dims_6_8 = True if show_dims else True

    sheets = [
        (
            f"{folder}_P203_图6-7_a-d",
            "课本P203 图6-7(a)-(d)" + (" 标注" if show_dims else ""),
            "08-1" if not show_dims else "09-2-10",
            [
                (draw_6_7a, 92.0, 225.0, 1.05, dims_6_7),
                (draw_6_7b, 212.0, 225.0, 1.05, dims_6_7),
                (draw_6_7c, 338.0, 195.0, 1.05, dims_6_7),
                (draw_6_7d, 65.0, 95.0, 0.42, dims_6_7),
            ],
        ),
        (
            f"{folder}_P204_图6-8_a-c",
            "课本P204 图6-8(a)-(c)" + (" 标注" if show_dims else ""),
            "08-2" if not show_dims else "09-2-11",
            [
                (draw_6_8a, 92.0, 205.0, 1.35, dims_6_8),
                (draw_6_8b, 205.0, 215.0, 1.50, dims_6_8),
                (draw_6_8c, 108.0, 118.0, 0.92, dims_6_8),
            ],
        ),
        (
            f"{folder}_P205_图6-8_d-e",
            "课本P205 图6-8(d)-(e)" + (" 标注" if show_dims else ""),
            "08-3" if not show_dims else "09-2-12",
            [
                (draw_6_8d, 72.0, 215.0, 1.15, dims_6_8),
                (draw_6_8e, 148.0, 62.0, 0.85, dims_6_8),
            ],
        ),
    ]
    outputs: list[Path] = []
    for fname, title, dno, items in sheets:
        doc = new_cad_doc(ltscale=1.5)
        msp = doc.modelspace()
        _, iy0, ix1, _ = draw_a3_frame(msp)
        draw_title_block_2026(msp, ix1, iy0, drawing_name=title, drawing_no=dno, scale_str="1:1")
        for fn, ox, oy, sc, dflag in items:
            fn(DrawCtx(msp, ox, oy, scale=sc, show_dims=dflag))
        dxf_p = out_dir / folder / f"{fname}.dxf"
        png_p = out_dir / folder / f"{fname}_不显示线宽.png"
        save_and_render(doc, dxf_p, png_p, show_lineweight=False)
        outputs.extend([dxf_p, png_p])
    return outputs
