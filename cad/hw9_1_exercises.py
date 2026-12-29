"""Generator for 第9-1次作业: 《CAD二维绘图练习》前18题 (NO.01 - NO.18).

Requirements:
- Placed in A3 frames (split across 3 A3 sheets, 6 exercises per sheet for clear legibility).
- Full dimensions matching exercise drawings (values, style, placement).
- Rendered WITHOUT lineweight display (不显示线宽).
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
    fillet_arc_between_circles,
    new_cad_doc,
    save_and_render,
)


def draw_no01(ctx: DrawCtx):
    """NO.01: Rectilinear C-slot bracket."""
    pts = [
        (0, 0), (13, 0), (13, 15), (64, 15), (64, 41),
        (50, 41), (50, 35), (57, 35), (57, 27), (14, 27),
        (14, 35), (27, 35), (27, 41), (0, 41),
    ]
    ctx.poly(pts, closed=True)
    ctx.dim_linear((0, 41), (14, 41), (7, 47))
    ctx.dim_linear((14, 41), (27, 41), (20, 47))
    ctx.dim_linear((50, 41), (57, 41), (53, 47))
    ctx.dim_linear((57, 41), (64, 41), (60, 47))
    ctx.dim_linear((14, 27), (57, 27), (35, 31))
    ctx.dim_linear((64, 35), (64, 41), (71, 38), angle=90)
    ctx.dim_linear((64, 27), (64, 35), (71, 31), angle=90)
    ctx.dim_linear((0, 15), (0, 41), (-7, 28), angle=90)
    ctx.dim_linear((0, 0), (0, 15), (-7, 7), angle=90)
    ctx.dim_linear((0, 0), (13, 0), (6, -7))
    ctx.dim_linear((13, 0), (64, 0), (38, -7))
    ctx.text("NO.01", (32, -16), height=4.0)


def draw_no02(ctx: DrawCtx):
    """NO.02: 5-lobe flange with double keyway bore."""
    ctx.center_cross((0, 0), 48, 48, ext=3)
    ctx.circle((0, 0), 35, layer=L_CENTER)

    # Central bore R15 with top & bottom keyways (width 6, total height 40)
    y_k = math.sqrt(15.0**2 - 3.0**2)
    a_k = math.degrees(math.atan2(y_k, 3.0))
    ctx.arc((0, 0), 15, -(a_k), a_k)
    ctx.arc((0, 0), 15, 180.0 - a_k, 180.0 + a_k)
    ctx.poly([(-3, y_k), (-3, 20), (3, 20), (3, y_k)], closed=False)
    ctx.poly([(-3, -y_k), (-3, -20), (3, -20), (3, -y_k)], closed=False)

    # 5 lobes at 270 + k*72 deg
    ang_list = [270.0 + k * 72.0 for k in range(5)]
    lobe_arcs_on_outer = []
    for ang in ang_list:
        rad = math.radians(ang)
        cx, cy = 35.0 * math.cos(rad), 35.0 * math.sin(rad)
        ctx.circle((cx, cy), 6.0)
        ctx.center_cross((cx, cy), 8, 8, ext=2)
        inters = circle_circle_intersections((0, 0), 43.0, (cx, cy), 15.0)
        if len(inters) == 2:
            a1 = angle_deg((cx, cy), inters[0])
            a2 = angle_deg((cx, cy), inters[1])
            # pick outer arc (passing through ang)
            mid_dir = (ang % 360.0)
            span12 = (a2 - a1) % 360.0
            in_12 = ((mid_dir - a1) % 360.0) < span12
            if in_12:
                ctx.arc((cx, cy), 15.0, a1, a2)
            else:
                ctx.arc((cx, cy), 15.0, a2, a1)
            oa1 = angle_deg((0, 0), inters[0])
            oa2 = angle_deg((0, 0), inters[1])
            # store interval blocked by this lobe on R43
            if ((oa2 - oa1) % 360.0) < 180.0:
                lobe_arcs_on_outer.append((oa1, oa2))
            else:
                lobe_arcs_on_outer.append((oa2, oa1))

    # Draw the 5 R43 outer segments between lobes
    lobe_arcs_on_outer.sort(key=lambda t: t[0])
    for i in range(len(lobe_arcs_on_outer)):
        _, end_i = lobe_arcs_on_outer[i]
        start_next, _ = lobe_arcs_on_outer[(i + 1) % len(lobe_arcs_on_outer)]
        ctx.arc((0, 0), 43.0, end_i, start_next)

    # Dimensions
    c_tr = (35.0 * math.cos(math.radians(54)), 35.0 * math.sin(math.radians(54)))
    c_br = (35.0 * math.cos(math.radians(-18)), 35.0 * math.sin(math.radians(-18)))
    ctx.dim_radius(c_tr, 6.0, 45)
    ctx.dim_radius((0, 0), 35.0, 22)
    ctx.dim_radius((0, 0), 43.0, 12)
    ctx.dim_radius((0, 0), 15.0, -35)
    ctx.dim_radius(c_br, 15.0, -30)
    ctx.dim_linear((-3, -20), (-3, 20), (-26, 0), angle=90)
    ctx.dim_linear((-3, -20), (3, -20), (0, -26))
    ctx.text("NO.02", (0, -58), height=4.0)


def draw_no03(ctx: DrawCtx):
    """NO.03: 3-boss rocker link."""
    c_l, c_r, c_t = (-21.0, 0.0), (21.0, 0.0), (0.0, 11.0)
    for c in (c_l, c_r, c_t):
        ctx.circle(c, 6.0)
        ctx.circle(c, 9.0)
        ctx.center_cross(c, 10, 10, ext=2)

    # Upper-left & upper-right R24 concave arcs externally tangent to R9 bosses
    fc_ul, p1, p2 = fillet_arc_between_circles(c_l, 9.0, c_t, 9.0, 24.0, True, True, pick_hint=(-20, 25))
    add_arc_by_points(ctx, fc_ul, 24.0, p1, p2, short=True)
    fc_ur, p3, p4 = fillet_arc_between_circles(c_r, 9.0, c_t, 9.0, 24.0, True, True, pick_hint=(20, 25))
    add_arc_by_points(ctx, fc_ur, 24.0, p3, p4, short=True)

    # Bottom R16 concave arc externally tangent to c_l and c_r R9
    fc_b, pb1, pb2 = fillet_arc_between_circles(c_l, 9.0, c_r, 9.0, 16.0, True, True, pick_hint=(0, -20))
    add_arc_by_points(ctx, fc_b, 16.0, pb1, pb2, short=True)

    ctx.dim_linear(c_l, c_r, (0, -18))
    ctx.dim_linear(c_l, c_t, (-36, 5), angle=90)
    ctx.dim_radius(fc_ul, 24.0, -55)
    ctx.dim_radius(fc_ur, 24.0, -125)
    ctx.dim_radius(c_t, 6.0, 50)
    ctx.dim_radius(c_r, 9.0, 25)
    ctx.dim_radius(c_r, 6.0, -35)
    ctx.dim_radius(fc_b, 16.0, 80)
    ctx.text("NO.03", (0, -28), height=4.0)


def draw_no04(ctx: DrawCtx):
    """NO.04: Multi-arc Taiji / S-curve circle (R45)."""
    ctx.circle((0, 0), 45.0)
    for k in range(1, 6):
        r = 7.5 * k
        ctx.arc((-45.0 + r, 0.0), r, 0.0, 180.0)
        ctx.arc((45.0 - r, 0.0), r, 180.0, 360.0)
    ctx.dim_radius((0, 0), 45.0, 40)
    ctx.text("NO.04", (0, -55), height=4.0)


def draw_no05(ctx: DrawCtx):
    """NO.05: Inscribed hexagon, 4 diagonals, square & inner circle (D=50)."""
    R = 25.0
    ctx.center_cross((0, 0), R, R, ext=3)
    ctx.circle((0, 0), R)
    hex_pts = [
        (R * math.cos(math.radians(90 - 60 * i)), R * math.sin(math.radians(90 - 60 * i)))
        for i in range(6)
    ]
    ctx.poly(hex_pts, closed=True)
    # 4 internal diagonal chords
    ctx.line(hex_pts[0], hex_pts[2])
    ctx.line(hex_pts[0], hex_pts[4])
    ctx.line(hex_pts[3], hex_pts[1])
    ctx.line(hex_pts[3], hex_pts[5])
    # Inscribed square & circle
    a = R / (1.0 + math.sqrt(3.0))
    ctx.rect(-a, -a, 2 * a, 2 * a)
    ctx.circle((0, 0), a)
    ctx.dim_linear((0, -R), (0, R), (-33, 0), angle=90)
    ctx.text("NO.05", (0, -35), height=4.0)


def draw_no06(ctx: DrawCtx):
    """NO.06: 4-petal interlocking concentric knot (R35)."""
    def rot(pt, k):
        x, y = pt
        for _ in range(k % 4):
            x, y = -y, x
        return (x, y)

    for k in range(4):
        c = rot((5.0, 40.0), k)
        for r in (5.0, 15.0, 25.0, 35.0):
            ctx.arc(c, r, (0.0 + 90.0 * k) % 360.0, (180.0 + 90.0 * k) % 360.0)
        for x in (0.0, 10.0, 20.0, 30.0, 40.0):
            ctx.line(rot((x, 0.0), k), rot((x, 40.0), k))

    ctx.dim_radius((5.0, 40.0), 35.0, 25)
    ctx.text("NO.06", (0, -86), height=4.5)


def draw_no07(ctx: DrawCtx):
    """NO.07: Right triangle (base 74, hypotenuse 91)."""
    h = math.sqrt(91.0**2 - 74.0**2)
    ctx.poly([(0, 0), (74, 0), (0, h)], closed=True)
    ctx.dim_linear((0, 0), (74, 0), (37, -10))
    ctx.dim_aligned((0, h), (74, 0), 10)
    ctx.dim_angle_text((10, 8), "90°")
    ctx.text("NO.07", (37, -20), height=4.0)


def draw_no08(ctx: DrawCtx):
    """NO.08: Scalene triangle (sides 51, 40, 23)."""
    h = math.sqrt(304.0)
    ctx.poly([(0, 0), (51, 0), (36, h)], closed=True)
    ctx.dim_linear((0, 0), (51, 0), (25, -9))
    ctx.dim_aligned((0, 0), (36, h), 8)
    ctx.dim_aligned((36, h), (51, 0), 8)
    ctx.text("NO.08", (25, -19), height=4.0)


def draw_no09(ctx: DrawCtx):
    """NO.09: Central R21 + 8 tangent outer circles."""
    R = 21.0
    ctx.circle((0, 0), R)
    s = math.sin(math.pi / 8.0)
    r = R * s / (1.0 - s)
    rp = R + r
    for k in range(8):
        ang = math.radians(k * 45.0)
        ctx.circle((rp * math.cos(ang), rp * math.sin(ang)), r)
    ctx.dim_radius((0, 0), R, 25)
    ctx.text("NO.09", (0, -56), height=4.0)


def draw_no10(ctx: DrawCtx):
    """NO.10: Central R21 + 13 tangent outer circles."""
    R = 21.0
    ctx.circle((0, 0), R)
    s = math.sin(math.pi / 13.0)
    r = R * s / (1.0 - s)
    rp = R + r
    for k in range(13):
        ang = math.radians(180.0 + k * (360.0 / 13.0))
        ctx.circle((rp * math.cos(ang), rp * math.sin(ang)), r)
    ctx.dim_radius((0, 0), R, 25)
    ctx.text("NO.10", (0, -44), height=4.0)


def draw_no11(ctx: DrawCtx):
    """NO.11: Circle R35 with top rectangular lug (w=22, h=16 above intersection)."""
    R = 35.0
    y_int = math.sqrt(R**2 - 11.0**2)
    y_top = y_int + 16.0
    a_int = math.degrees(math.atan2(y_int, 11.0))
    ctx.arc((0, 0), R, 180.0 - a_int, a_int)
    ctx.poly([(-11, y_int), (-11, y_top), (11, y_top), (11, y_int)], closed=False)
    ctx.dim_linear((-11, y_top), (11, y_top), (0, y_top + 7))
    ctx.dim_linear((-11, y_int), (-11, y_top), (-20, y_int + 8), angle=90)
    ctx.dim_radius((0, 0), R, 25)
    ctx.text("NO.11", (0, -44), height=4.0)


def draw_no12(ctx: DrawCtx):
    """NO.12: 6-lug wheel (R27.5, outer span 65, lug width 11)."""
    R = 27.5
    half_w = 5.5
    r_out = 32.5
    r_int = math.sqrt(R**2 - half_w**2)
    half_ang = math.degrees(math.atan2(half_w, r_int))

    for k in range(6):
        base_deg = 90.0 - k * 60.0
        base_rad = math.radians(base_deg)
        ux, uy = math.cos(base_rad), math.sin(base_rad)
        nx, ny = -uy, ux

        p1 = (r_int * ux - half_w * nx, r_int * uy - half_w * ny)
        p2 = (r_out * ux - half_w * nx, r_out * uy - half_w * ny)
        p3 = (r_out * ux + half_w * nx, r_out * uy + half_w * ny)
        p4 = (r_int * ux + half_w * nx, r_int * uy + half_w * ny)
        ctx.poly([p1, p2, p3, p4], closed=False)

        # Arc segment between this lug and next lug (CCW)
        ctx.arc((0, 0), R, (base_deg + half_ang) % 360.0, (base_deg + 60.0 - half_ang) % 360.0)

    ctx.dim_linear((0, -r_out), (0, r_out), (-40, 0), angle=90)
    ctx.dim_radius((0, 0), R, 55)
    # 11 across 30 deg lug
    rad30 = math.radians(30.0)
    ux, uy = math.cos(rad30), math.sin(rad30)
    nx, ny = -uy, ux
    q1 = (r_out * ux - half_w * nx, r_out * uy - half_w * ny)
    q2 = (r_out * ux + half_w * nx, r_out * uy + half_w * ny)
    ctx.dim_aligned(q1, q2, 8)
    ctx.text("NO.12", (0, -44), height=4.0)


def draw_no13(ctx: DrawCtx):
    """NO.13: Circle R32 on curved stem (R55/R75, 35 deg sweep)."""
    ctx.line((-75, 0), (-55, 0))
    ctx.arc((0, 0), 55.0, 145.0, 180.0)
    ctx.arc((0, 0), 75.0, 145.0, 180.0)

    rad145 = math.radians(145.0)
    p1 = (75.0 * math.cos(rad145), 75.0 * math.sin(rad145))
    p2 = (55.0 * math.cos(rad145), 55.0 * math.sin(rad145))
    mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
    d = math.sqrt(32.0**2 - 10.0**2)
    rad55 = math.radians(55.0)
    c = (mx + d * math.cos(rad55), my + d * math.sin(rad55))
    # Draw major arc of R32 (trimmed between p1 and p2)
    a1 = angle_deg(c, p1)
    a2 = angle_deg(c, p2)
    if (a2 - a1) % 360.0 < 180.0:
        ctx.arc(c, 32.0, a2, a1)
    else:
        ctx.arc(c, 32.0, a1, a2)

    ctx.dim_linear((-75, 0), (-55, 0), (-65, -10))
    ctx.dim_radius((0, 0), 55.0, 162)
    ctx.dim_radius(c, 32.0, 15)
    ctx.dim_angle_text((-85, 18), "35°")
    ctx.text("NO.13", (-45, -20), height=4.0)


def draw_no14(ctx: DrawCtx):
    """NO.14: Tilted 97x53 brick grid (5 rows, 8 bricks, 23 deg CCW)."""
    ang = math.radians(23.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def tf(u, v):
        return (u * ca - v * sa, u * sa + v * ca)

    W, H = 97.0, 53.0
    ctx.poly([tf(0, 0), tf(W, 0), tf(W, H), tf(0, H)], closed=True)
    rh = H / 5.0
    bw = W / 8.0
    for r in range(1, 5):
        ctx.line(tf(0, r * rh), tf(W, r * rh))
    for r in range(5):
        y0, y1 = r * rh, (r + 1) * rh
        if r % 2 == 0:
            for k in range(1, 8):
                ctx.line(tf(k * bw, y0), tf(k * bw, y1))
        else:
            for k in range(1, 9):
                x = (k - 0.5) * bw
                ctx.line(tf(x, y0), tf(x, y1))

    ctx.line((0, 0), (50, 0), layer=L_CENTER)
    ctx.dim_aligned(tf(0, H), tf(W, H), 8)
    ctx.dim_aligned(tf(0, 0), tf(0, H), -9)
    ctx.dim_angle_text((32, 6), "23°")
    ctx.text("NO.14", (40, -14), height=4.0)


def draw_no15(ctx: DrawCtx):
    """NO.15: Gabled polygon (68x26, 70 deg apex) with internal V at 2/5 base."""
    y_apex = 26.0 + 34.0 / math.tan(math.radians(35.0))
    ctx.poly([(0, 0), (68, 0), (68, 26), (34, y_apex), (0, 26)], closed=True)
    ctx.line((0, 26), (27.2, 0))
    ctx.line((68, 26), (27.2, 0))
    ctx.line((34, 26), (34, y_apex), layer=L_CENTER)

    ctx.dim_linear((0, y_apex), (34, y_apex), (17, y_apex + 6))
    ctx.dim_linear((0, 0), (0, 26), (-9, 13), angle=90)
    ctx.dim_linear((0, 0), (68, 0), (34, -14))
    for k in range(5):
        ctx.dim_linear((k * 13.6, 0), ((k + 1) * 13.6, 0), ((k + 0.5) * 13.6, -6), text="=")
    ctx.dim_angle_text((34, y_apex - 16), "70°")
    ctx.text("NO.15", (34, -24), height=4.0)


def draw_no16(ctx: DrawCtx):
    """NO.16: Symmetric 73x73 X-cross (arm width 17) with central square."""
    H = 36.5
    d = 17.0 / math.sqrt(2.0)  # 12.020815
    c = H - d  # 24.479185

    # Central square [-d, d] x [-d, d]
    ctx.rect(-d, -d, 2 * d, 2 * d)
    # 4 corner arms clipped to [-H, H]^2
    arms = [
        # Top-right arm
        [(d, 0), (H, c), (H, H), (c, H), (0, d)],
        # Top-left arm
        [(0, d), (-c, H), (-H, H), (-H, c), (-d, 0)],
        # Bottom-left arm
        [(-d, 0), (-H, -c), (-H, -H), (-c, -H), (0, -d)],
        # Bottom-right arm
        [(0, -d), (c, -H), (H, -H), (H, -c), (d, 0)],
    ]
    for arm in arms:
        # start/end on square corners/midpoints: outer 45-deg edges start from square vertices (±d, ±d)
        pass
    # Exact outer boundary of each diagonal strip starts at (0, d) -> (c, H) -> (H, H) -> (H, c) -> (d, 0)
    # Wait: line y = x + d passes through (0, d) and (c, H); line y = x - d passes through (d, 0) and (H, c)!
    # Both (0, d) and (d, 0) lie on the central square's edges!
    for arm in arms:
        ctx.poly(arm, closed=False)

    ctx.dim_linear((-H, -H), (-H, H), (-H - 9, 0), angle=90)
    ctx.dim_linear((-H, -H), (H, -H), (0, -H - 9))
    ctx.dim_aligned((-20, 20 + d), (-20 - d, 20), 6, text="17")
    ctx.text("NO.16", (0, -H - 19), height=4.0)


def draw_no17(ctx: DrawCtx):
    """NO.17: Bracket with R18 boss, R3 fillet, rib & inclined oblong slot."""
    # Base plate 69x9
    ctx.rect(0, 0, 69, 9)
    # Boss at (45, 69)
    boss = (45.0, 69.0)
    ctx.circle(boss, 9.0)
    ctx.circle(boss, 18.0)
    ctx.center_cross(boss, 20, 20, ext=2)

    # Right rib wall x=63 (y=9..69)
    ctx.line((63, 9), (63, 69))

    # Left rib wall x=57 with R3 concave fillet to R18 boss
    fc_y = 69.0 - math.sqrt(21.0**2 - 9.0**2)
    fc = (54.0, fc_y)
    t_line = (57.0, fc_y)
    dx, dy = fc[0] - boss[0], fc[1] - boss[1]
    dist = math.hypot(dx, dy)
    t_boss = (boss[0] + 18.0 * dx / dist, boss[1] + 18.0 * dy / dist)
    ctx.line((57, 9), t_line)
    add_arc_by_points(ctx, fc, 3.0, t_line, t_boss, short=True)

    # Left slanted wall from (0, 9) tangent to upper-left of R18
    ang_base = math.atan2(60.0, 45.0)
    ang_tan = ang_base + math.asin(18.0 / 75.0)
    # Tangent point on R18 is at ang_tan + 90 deg from boss center
    tp_left = (boss[0] + 18.0 * math.cos(ang_tan + math.pi / 2.0), boss[1] + 18.0 * math.sin(ang_tan + math.pi / 2.0))
    ctx.line((0, 9), tp_left)

    # Inclined oblong slot along line through boss parallel to left slanted wall
    ux, uy = math.cos(ang_tan), math.sin(ang_tan)
    nx, ny = -uy, ux
    c1_y = 21.0
    c1_x = 45.0 - (69.0 - c1_y) / math.tan(ang_tan)
    c1 = (c1_x, c1_y)
    c2 = (c1_x + 15.0 * ux, c1_y + 15.0 * uy)
    a_dir = math.degrees(ang_tan)
    ctx.arc(c1, 4.5, (a_dir + 90.0) % 360.0, (a_dir + 270.0) % 360.0)
    ctx.arc(c2, 4.5, (a_dir - 90.0) % 360.0, (a_dir + 90.0) % 360.0)
    ctx.line((c1[0] + 4.5 * nx, c1[1] + 4.5 * ny), (c2[0] + 4.5 * nx, c2[1] + 4.5 * ny))
    ctx.line((c1[0] - 4.5 * nx, c1[1] - 4.5 * ny), (c2[0] - 4.5 * nx, c2[1] - 4.5 * ny))
    ctx.line((c1[0] - 6 * ux, c1[1] - 6 * uy), boss, layer=L_CENTER)

    # Dimensions
    ctx.dim_linear((0, 0), (69, 0), (34, -9))
    ctx.dim_linear((69, 0), (69, 9), (77, 4.5), angle=90)
    ctx.dim_linear((63, 9), (69, 9), (66, 15))
    ctx.dim_linear((57, 9), (63, 9), (60, 15))
    ctx.dim_linear((63, 9), (63, 69), (79, 39), angle=90)
    ctx.dim_radius(boss, 18.0, 35)
    ctx.dim_radius(boss, 9.0, 145)
    ctx.dim_radius(fc, 3.0, -45)
    ctx.dim_radius(c2, 4.5, 25)
    ctx.dim_aligned(c1, c2, 10)
    ctx.dim_linear((c1[0], 9), c1, (c1[0] + 15, 15), angle=90)
    ctx.text("NO.17", (34, -19), height=4.0)


def draw_no18(ctx: DrawCtx):
    """NO.18: Pendulum lever with curved slot."""
    ctx.center_cross((0, 0), 15, 15, ext=2)
    ctx.circle((0, 0), 9.0)

    # Top fillets R6 between x=±5 and R12
    fy_top = -math.sqrt(18.0**2 - 11.0**2)
    f_tl, f_tr = (-11.0, fy_top), (11.0, fy_top)
    t_top_l = (-12.0 * 11.0 / 18.0, 12.0 * fy_top / 18.0)
    t_top_r = (12.0 * 11.0 / 18.0, 12.0 * fy_top / 18.0)
    # Outer R12 arc from t_top_r CCW to t_top_l
    ctx.arc((0, 0), 12.0, angle_deg((0, 0), t_top_r), angle_deg((0, 0), t_top_l))
    add_arc_by_points(ctx, f_tl, 6.0, (-5.0, fy_top), t_top_l, short=True)
    add_arc_by_points(ctx, f_tr, 6.0, (5.0, fy_top), t_top_r, short=True)

    # Bottom fillets internally tangent to R60
    fy_bl = -math.sqrt(54.0**2 - 11.0**2)
    f_bl = (-11.0, fy_bl)
    d_bl = math.hypot(*f_bl)
    t_bl_60 = (60.0 * f_bl[0] / d_bl, 60.0 * f_bl[1] / d_bl)

    fy_br = -math.sqrt(45.0**2 - 20.0**2)
    f_br = (20.0, fy_br)
    d_br = math.hypot(*f_br)
    t_br_60 = (60.0 * f_br[0] / d_br, 60.0 * f_br[1] / d_br)

    # Stem vertical walls
    ctx.line((-5.0, fy_top), (-5.0, fy_bl))
    ctx.line((5.0, fy_top), (5.0, fy_br))
    add_arc_by_points(ctx, f_bl, 6.0, (-5.0, fy_bl), t_bl_60, short=True)
    add_arc_by_points(ctx, f_br, 15.0, (5.0, fy_br), t_br_60, short=True)

    # Bottom curved arm (pitch R69, outer R78, inner R60) from -115 deg to -45 deg
    a_l, a_r = 245.0, 315.0
    ctx.arc((0, 0), 69.0, a_l - 5, a_r + 5, layer=L_CENTER)
    ctx.arc((0, 0), 78.0, a_l, a_r)
    ctx.arc((0, 0), 60.0, a_l, angle_deg((0, 0), t_bl_60))
    ctx.arc((0, 0), 60.0, angle_deg((0, 0), t_br_60), a_r)

    c_left = (69.0 * math.cos(math.radians(a_l)), 69.0 * math.sin(math.radians(a_l)))
    c_right = (69.0 * math.cos(math.radians(a_r)), 69.0 * math.sin(math.radians(a_r)))
    ctx.arc(c_left, 9.0, a_l - 180.0, a_l)
    ctx.circle(c_left, 5.0)
    ctx.arc(c_right, 9.0, a_r, a_r + 180.0)

    # Curved slot along R69 from 270 deg (-90) to 315 deg (-45), R64 & R74, R5 ends
    ctx.arc((0, 0), 64.0, 270.0, 315.0)
    ctx.arc((0, 0), 74.0, 270.0, 315.0)
    ctx.arc((0, -69.0), 5.0, 90.0, 270.0)
    ctx.arc(c_right, 5.0, 315.0, 135.0)

    # Radial centerlines
    ctx.line((0, 0), (0, -82), layer=L_CENTER)
    ctx.line((0, 0), (c_left[0] * 1.15, c_left[1] * 1.15), layer=L_CENTER)
    ctx.line((0, 0), (c_right[0] * 1.15, c_right[1] * 1.15), layer=L_CENTER)

    # Dimensions
    ctx.dim_radius((0, 0), 9.0, 45)
    ctx.dim_radius((0, 0), 12.0, 20)
    ctx.dim_radius(f_tr, 6.0, 135)
    ctx.dim_linear((-5, -30), (5, -30), (0, -30))
    ctx.dim_radius(f_bl, 6.0, -30)
    ctx.dim_radius(f_br, 15.0, -140)
    ctx.dim_radius((0, 0), 64.0, 292)
    ctx.dim_radius((0, 0), 78.0, 260)
    ctx.dim_radius(c_left, 5.0, 220)
    ctx.dim_radius(c_right, 9.0, 35)
    ctx.dim_angle_text((-14, -46), "25°")
    ctx.dim_angle_text((20, -48), "45°")
    ctx.text("NO.18", (10, -90), height=4.0)


def build_hw9_1(out_dir: Path) -> list[Path]:
    """Build 3 A3 sheets covering NO.01 - NO.18 with full dimensions, no lineweight."""
    sheets = [
        (
            "第9-1次作业_1_NO01-06",
            "二维绘图练习 NO.01-06",
            "09-1-1",
            [
                (draw_no01, 55.0, 210.0, 0.95),
                (draw_no02, 205.0, 222.0, 0.78),
                (draw_no03, 338.0, 222.0, 1.05),
                (draw_no04, 88.0, 92.0, 0.95),
                (draw_no05, 208.0, 92.0, 1.15),
                (draw_no06, 332.0, 128.0, 0.55),
            ],
        ),
        (
            "第9-1次作业_2_NO07-12",
            "二维绘图练习 NO.07-12",
            "09-1-2",
            [
                (draw_no07, 48.0, 205.0, 0.95),
                (draw_no08, 178.0, 215.0, 1.15),
                (draw_no09, 332.0, 222.0, 0.88),
                (draw_no10, 88.0, 95.0, 1.05),
                (draw_no11, 205.0, 95.0, 0.95),
                (draw_no12, 332.0, 122.0, 0.95),
            ],
        ),
        (
            "第9-1次作业_3_NO13-18",
            "二维绘图练习 NO.13-18",
            "09-1-3",
            [
                (draw_no13, 120.0, 195.0, 0.85),
                (draw_no14, 175.0, 195.0, 0.85),
                (draw_no15, 315.0, 210.0, 0.80),
                (draw_no16, 88.0, 92.0, 0.95),
                (draw_no17, 172.0, 62.0, 0.95),
                (draw_no18, 322.0, 152.0, 0.80),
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
            ctx = DrawCtx(msp, ox, oy, scale=sc, show_dims=True)
            fn(ctx)
        dxf_p = out_dir / "第9-1次作业" / f"{fname}.dxf"
        png_p = out_dir / "第9-1次作业" / f"{fname}_不显示线宽.png"
        save_and_render(doc, dxf_p, png_p, show_lineweight=False)
        outputs.extend([dxf_p, png_p])
    return outputs
