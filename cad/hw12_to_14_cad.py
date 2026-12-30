"""White-background GB-style CAD sheets for 作业12 (P26-27), 作业13 (P32, P34-35), 作业14 (P36-38)."""

from __future__ import annotations

import math
from pathlib import Path

from cad_lib import L_CENTER, L_HIDDEN, L_THICK, L_THIN, DrawCtx
from wb_cad_common import (
    cell_label,
    draw_3view_guides,
    draw_sampled_curve,
    new_wb_sheet,
    save_wb_sheet,
)


def _ellipse_pts(cx: float, cy: float, rx: float, ry: float, a0: float, a1: float, n: int = 36):
    return [
        (
            cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]


# ---------------------------------------------------------------------------
# 作业12: P26, P27 (曲面体截交线)
# ---------------------------------------------------------------------------

def build_p26(out_dir: Path) -> list[Path]:
    """P26: 2-14 圆柱截交线 (Q1-Q4, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW12-P26", rows=2, cols=2)

    # Q1: Horizontal cylinder with symmetric top/bottom flats on left 40%
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, D, gap = 52.0, 36.0, 16.0
    R = D / 2.0
    fx, fy, lx = 0.0, D + gap, L + gap
    xcut = 0.40 * L
    hc = 0.25 * D
    yc = math.sqrt(R * R - hc * hc)
    draw_3view_guides(c, fx, fy, L, D, D, gap)
    # V
    c.poly([(0, fy + R - hc), (xcut, fy + R - hc), (xcut, fy), (L, fy), (L, fy + D), (xcut, fy + D), (xcut, fy + R + hc), (0, fy + R + hc)], closed=True)
    c.line((-3, fy + R), (L + 3, fy + R), layer=L_CENTER)
    # W: circle + 2 horizontal chord cuts
    c.circle((lx + R, fy + R), R); c.center_cross((lx + R, fy + R), R)
    c.line((lx + R - yc, fy + R + hc), (lx + R + yc, fy + R + hc))
    c.line((lx + R - yc, fy + R - hc), (lx + R + yc, fy + R - hc))
    # H: full rect + 2 horizontal solid lines at R ± yc on left + vertical step line
    c.rect(0, 0, L, D); c.line((-3, R), (L + 3, R), layer=L_CENTER)
    c.line((0, R + yc), (xcut, R + yc)); c.line((0, R - yc), (xcut, R - yc))
    c.line((xcut, R - yc), (xcut, R + yc))

    # Q2: Vertical cylinder cut obliquely on top-left
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    D, H, gap = 38.0, 42.0, 16.0
    R = D / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    z_l, x_t = 0.20 * H, 0.78 * D
    z_mid = z_l + (H - z_l) * (R / x_t)
    b_el = z_mid - z_l
    y_top = math.sqrt(max(0.0, R * R - (x_t - R) ** 2))
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    c.poly([(0, fy), (D, fy), (D, fy + H), (x_t, fy + H), (0, fy + z_l)], closed=True)
    c.line((R, fy - 3), (R, fy + H + 3), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R)
    c.line((x_t, R - y_top), (x_t, R + y_top))
    # W: truncated ellipse + top horizontal chord
    c.line((lx, fy), (lx + D, fy))
    c.line((lx, fy), (lx, fy + z_mid)); c.line((lx + D, fy), (lx + D, fy + z_mid))
    c.line((lx + R - y_top, fy + H), (lx + R + y_top, fy + H))
    ang_t = math.degrees(math.acos(y_top / R))
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_mid, R, b_el, 180.0, 360.0))
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_mid, R, b_el, 0.0, ang_t))
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_mid, R, b_el, 180.0 - ang_t, 180.0))
    c.line((lx + R, fy - 3), (lx + R, fy + H + 3), layer=L_CENTER)

    # Q3: Vertical cylinder with vertical side cut + oblique cut
    cell_label(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    D, H, gap = 38.0, 42.0, 16.0
    R = D / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    z_l, x_s, z_s = 0.22 * H, 0.85 * D, 0.78 * H
    z_mid = z_l + (z_s - z_l) * (R / x_s)
    b_el = z_mid - z_l
    y_s = math.sqrt(max(0.0, R * R - (x_s - R) ** 2))
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    c.poly([(0, fy), (D, fy), (D, fy + H), (x_s, fy + H), (x_s, fy + z_s), (0, fy + z_l)], closed=True)
    c.line((R, fy - 3), (R, fy + H + 3), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R); c.line((x_s, R - y_s), (x_s, R + y_s))
    # W: bottom + side vertical lines to z_mid + top boss + horizontal step at z_s + ellipse arcs
    c.line((lx, fy), (lx + D, fy))
    c.line((lx, fy), (lx, fy + z_mid)); c.line((lx + D, fy), (lx + D, fy + z_mid))
    c.poly([(lx + R - y_s, fy + z_s), (lx + R - y_s, fy + H), (lx + R + y_s, fy + H), (lx + R + y_s, fy + z_s)], closed=True)
    ang_s = math.degrees(math.acos(y_s / R))
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_mid, R, b_el, 180.0, 360.0))
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_mid, R, b_el, 0.0, ang_s))
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_mid, R, b_el, 180.0 - ang_s, 180.0))
    c.line((lx + R, fy - 3), (lx + R, fy + H + 3), layer=L_CENTER)

    # Q4: Vertical cylinder with front-to-back right-triangular through-hole
    cell_label(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    D, H, gap = 38.0, 42.0, 16.0
    R = D / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    x1, x2 = 0.20 * D, 0.80 * D
    z1, z2 = 0.18 * H, 0.82 * H
    z_m = 0.50 * H
    yh = math.sqrt(R * R - (x2 - R) ** 2)  # 0.8*R
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    c.rect(0, fy, D, H); c.poly([(x1, fy + z1), (x2, fy + z1), (x2, fy + z2)], closed=True)
    c.line((R, fy - 3), (R, fy + H + 3), layer=L_CENTER)
    c.circle((R, R), R); c.center_cross((R, R), R)
    c.line((x1, R - yh), (x1, R + yh), layer=L_HIDDEN); c.line((x2, R - yh), (x2, R + yh), layer=L_HIDDEN)
    # W: exact visible/hidden split
    c.line((lx, fy), (lx + D, fy)); c.line((lx, fy + H), (lx + D, fy + H))
    for bx in (lx, lx + D):
        c.line((bx, fy), (bx, fy + z1)); c.line((bx, fy + z_m), (bx, fy + H))
    c.line((lx, fy + z1), (lx + R - yh, fy + z1)); c.line((lx + R + yh, fy + z1), (lx + D, fy + z1))
    c.line((lx + R - yh, fy + z1), (lx + R + yh, fy + z1), layer=L_HIDDEN)
    c.line((lx + R - yh, fy + z2), (lx + R + yh, fy + z2), layer=L_HIDDEN)
    c.line((lx + R - yh, fy + z1), (lx + R - yh, fy + z2), layer=L_HIDDEN)
    c.line((lx + R + yh, fy + z1), (lx + R + yh, fy + z2), layer=L_HIDDEN)
    # Oblique face intersection arcs: left half solid, right half hidden
    b_tri = (z2 - z1) / (x2 - x1) * R
    ang_h = math.degrees(math.acos(yh / R))
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_m, R, b_tri, 180.0, 180.0 + ang_h), layer=L_THICK)
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_m, R, b_tri, 360.0 - ang_h, 360.0), layer=L_THICK)
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_m, R, b_tri, 0.0, ang_h), layer=L_HIDDEN)
    draw_sampled_curve(c, _ellipse_pts(lx + R, fy + z_m, R, b_tri, 180.0 - ang_h, 180.0), layer=L_HIDDEN)
    c.line((lx + R, fy - 3), (lx + R, fy + H + 3), layer=L_CENTER)

    return save_wb_sheet(doc, out_dir, "作业12", "P26")


def build_p27(out_dir: Path) -> list[Path]:
    """P27: 2-14 圆锥与球截交线 (Q5-Q8, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW12-P27", rows=2, cols=2)

    # Q5: Horizontal cone cut obliquely (full ellipse)
    cell_label(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, D, gap = 48.0, 36.0, 16.0
    R = D / 2.0
    fx, fy, lx = 0.0, D + gap, L + gap
    x_bot = 0.25 * L
    draw_3view_guides(c, fx, fy, L, D, D, gap)
    # V: cut cone + thin apex continuation
    c.poly([(L, fy), (L, fy + D), (x_bot, fy + R - 0.25 * R)], closed=True)
    c.line((0, fy + R), (x_bot, fy + R - 0.25 * R), layer=L_THIN)
    c.line((0, fy + R), (L, fy + D), layer=L_THIN)
    c.line((-3, fy + R), (L + 3, fy + R), layer=L_CENTER)
    # H: base line + full ellipse + 2 tangent generators
    xc_e, rx_e, ry_e = (x_bot + L) / 2.0, (L - x_bot) / 2.0, 0.58 * R
    c.line((L, 0), (L, D)); c.line((-3, R), (L + 3, R), layer=L_CENTER)
    draw_sampled_curve(c, _ellipse_pts(xc_e, R, rx_e, ry_e, 0, 360), closed=True)
    # Tangent lines from (L, R±R) to ellipse
    c.line((L, 0), (xc_e - 0.2 * rx_e, R - ry_e * 0.98))
    c.line((L, D), (xc_e - 0.2 * rx_e, R + ry_e * 0.98))
    # W: outer circle + internal ellipse tangent at top (0, +R)
    c.circle((lx + R, fy + R), R); c.center_cross((lx + R, fy + R), R)
    z_top, z_bot = fy + D, fy + R - 0.25 * R
    draw_sampled_curve(c, _ellipse_pts(lx + R, (z_top + z_bot) / 2.0, ry_e, (z_top - z_bot) / 2.0, 0, 360), closed=True)

    # Q6: Vertical cone with stepped horizontal + vertical + oblique cut
    cell_label(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    D, H, gap = 38.0, 42.0, 16.0
    R = D / 2.0
    fx, fy, lx = 0.0, D + gap, D + gap
    z1, z2, z3 = 0.15 * H, 0.42 * H, 0.65 * H
    x_v = 0.36 * D
    x_l = R * (z1 / H)
    x_r = D - R * (z3 / H)
    r1 = R * (1.0 - z1 / H)
    r2 = R * (1.0 - z2 / H)
    y1 = math.sqrt(max(0.0, r1 * r1 - (x_v - R) ** 2))
    y2 = math.sqrt(max(0.0, r2 * r2 - (x_v - R) ** 2))
    draw_3view_guides(c, fx, fy, D, H, D, gap)
    c.poly([(0, fy), (D, fy), (x_r, fy + z3), (x_v, fy + z2), (x_v, fy + z1), (x_l, fy + z1)], closed=True)
    c.line((R, fy - 3), (R, fy + H + 3), layer=L_CENTER)
    # H: base circle + left concentric arc + 2 vertical segments + right curved arc
    c.circle((R, R), R); c.center_cross((R, R), R)
    ang1 = math.degrees(math.atan2(y1, x_v - R))
    c.arc((R, R), r1, ang1, 360.0 - ang1)
    c.line((x_v, R + y2), (x_v, R + y1)); c.line((x_v, R - y1), (x_v, R - y2))
    # Smooth parabolic/elliptic right arc from (x_v, R+y2) via (x_r, R) to (x_v, R-y2)
    pts_h = [(x_v + (x_r - x_v) * (1.0 - t * t), R + y2 * t) for t in [-1.0 + 2.0 * i / 24 for i in range(25)]]
    draw_sampled_curve(c, pts_h)
    # W: base + side slopes + z1 line + symmetric hyperbola arcs + z2 line + top arch
    c.line((lx, fy), (lx + D, fy))
    z_tan = 0.52 * H
    y_tan = R * (1.0 - z_tan / H)
    c.line((lx, fy), (lx + R - y_tan, fy + z_tan)); c.line((lx + D, fy), (lx + R + y_tan, fy + z_tan))
    c.line((lx + R - y1, fy + z1), (lx + R + y1, fy + z1))
    c.line((lx + R - y2, fy + z2), (lx + R + y2, fy + z2))
    # Hyperbola arcs between z1 and z2
    for sgn in (-1.0, 1.0):
        h_arc = []
        for i in range(13):
            z = z1 + (z2 - z1) * i / 12.0
            rz = R * (1.0 - z / H)
            yz = math.sqrt(max(0.0, rz * rz - (x_v - R) ** 2))
            h_arc.append((lx + R + sgn * yz, fy + z))
        draw_sampled_curve(c, h_arc)
    # Top arch from (-y2, z2) through (0, z3) to (+y2, z2)
    arch = [(lx + R + y2 * t, fy + z3 - (z3 - z2) * t * t) for t in [-1.0 + 2.0 * i / 24 for i in range(25)]]
    draw_sampled_curve(c, arch)
    c.line((lx + R, fy - 3), (lx + R, fy + H + 3), layer=L_CENTER)

    # Q7: Sphere cut obliquely on top-left (retain lower-right)
    cell_label(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    R, gap = 20.0, 16.0
    D = 2 * R
    fx, fy, lx = 0.0, D + gap, D + gap
    a_l, a_r = 205.0, 35.0
    pl = (R + R * math.cos(math.radians(a_l)), fy + R + R * math.sin(math.radians(a_l)))
    pr = (R + R * math.cos(math.radians(a_r)), fy + R + R * math.sin(math.radians(a_r)))
    draw_3view_guides(c, fx, fy, D, D, D, gap)
    c.arc((R, fy + R), R, a_l, a_r); c.line(pl, pr); c.center_cross((R, fy + R), R)
    # H: full cut ellipse + right equator arc
    xc_h = (pl[0] + pr[0]) / 2.0
    rx_h = abs(pr[0] - pl[0]) / 2.0
    draw_sampled_curve(c, _ellipse_pts(xc_h, R, rx_h, R, 0, 360), closed=True)
    c.arc((R, R), R, -90.0, 90.0); c.center_cross((R, R), R)
    # W: full cut ellipse + lower profile arc
    yc_w = (pl[1] + pr[1]) / 2.0
    ry_w = abs(pr[1] - pl[1]) / 2.0
    draw_sampled_curve(c, _ellipse_pts(lx + R, yc_w, R, ry_w, 0, 360), closed=True)
    c.arc((lx + R, fy + R), R, 180.0, 360.0); c.center_cross((lx + R, fy + R), R)

    # Q8: Hemisphere with central front-to-back rectangular slot
    cell_label(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 38.0, y0 + 16.0)
    R, gap = 21.0, 16.0
    D = 2 * R
    fx, fy, lx = 0.0, D + gap, D + gap
    xs, zs = 0.34 * R, 0.36 * R
    rb = math.sqrt(R * R - zs * zs)
    rs = math.sqrt(R * R - xs * xs)
    yc = math.sqrt(max(0.0, rb * rb - xs * xs))
    draw_3view_guides(c, fx, fy, D, R, D, gap)
    # V
    ang_s = math.degrees(math.acos(xs / R))
    c.line((0, fy), (D, fy))
    c.arc((R, fy), R, 0.0, ang_s); c.arc((R, fy), R, 180.0 - ang_s, 180.0)
    c.poly([(R - xs, fy + rs), (R - xs, fy + zs), (R + xs, fy + zs), (R + xs, fy + rs)], closed=False)
    c.line((R, fy - 3), (R, fy + R + 3), layer=L_CENTER)
    # H: base circle + 2 vertical slot walls + 2 concentric floor arcs
    c.circle((R, R), R); c.center_cross((R, R), R)
    c.line((R - xs, R - yc), (R - xs, R + yc)); c.line((R + xs, R - yc), (R + xs, R + yc))
    ang_h = math.degrees(math.atan2(yc, xs))
    c.arc((R, R), rb, ang_h, 180.0 - ang_h); c.arc((R, R), rb, 180.0 + ang_h, 360.0 - ang_h)
    # W: base + 2 lower outer arcs + horizontal floor + upper concentric arch
    c.line((lx, fy), (lx + D, fy))
    ang_w = math.degrees(math.asin(zs / R))
    c.arc((lx + R, fy), R, 0.0, ang_w); c.arc((lx + R, fy), R, 180.0 - ang_w, 180.0)
    c.line((lx + R - rb, fy + zs), (lx + R + rb, fy + zs))
    ang_top = math.degrees(math.asin(zs / rs))
    c.arc((lx + R, fy), rs, ang_top, 180.0 - ang_top)
    c.line((lx + R, fy - 3), (lx + R, fy + R + 3), layer=L_CENTER)

    return save_wb_sheet(doc, out_dir, "作业12", "P27")


# ---------------------------------------------------------------------------
# 作业13: P32, P34, P35
# ---------------------------------------------------------------------------

def build_p32(out_dir: Path) -> list[Path]:
    """P32: 3-1 根据组合体的轴测图绘制三视图 (Q5-Q8, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW13-P32", rows=2, cols=2)

    # Q5: Rounded base + rear rounded ear with hole (40x30x40)
    cell_label(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 46.0, 44.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, tw, ew, eh, r_hole = 11.0, 11.0, 26.0, 31.0, 6.5
    ex0 = (L - ew) / 2.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, hb)
    c.line((ex0, fy + hb), (ex0, fy + eh)); c.line((ex0 + ew, fy + hb), (ex0 + ew, fy + eh))
    c.arc((L / 2, fy + eh), ew / 2, 0, 180)
    c.circle((L / 2, fy + eh), r_hole); c.center_cross((L / 2, fy + eh), r_hole + 2)
    # H (front 2 corners rounded R=6)
    rc = 6.0
    c.poly([(0, W), (L, W), (L, rc)], closed=False); c.line((0, W), (0, rc)); c.line((rc, 0), (L - rc, 0))
    c.arc((rc, rc), rc, 180, 270); c.arc((L - rc, rc), rc, 270, 360)
    c.rect(ex0, W - tw, ew, tw)
    c.line((L / 2 - r_hole, W - tw), (L / 2 - r_hole, W), layer=L_HIDDEN)
    c.line((L / 2 + r_hole, W - tw), (L / 2 + r_hole, W), layer=L_HIDDEN)
    c.line((L / 2, -3), (L / 2, W + 3), layer=L_CENTER)
    # W
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hb), (lx + tw, fy + hb), (lx + tw, fy + H), (lx, fy + H)], closed=True)
    c.line((lx, fy + eh - r_hole), (lx + tw, fy + eh - r_hole), layer=L_HIDDEN)
    c.line((lx, fy + eh + r_hole), (lx + tw, fy + eh + r_hole), layer=L_HIDDEN)
    c.line((lx - 3, fy + eh), (lx + tw + 3, fy + eh), layer=L_CENTER)

    # Q6: Slotted base + central semi-cylindrical arch & doorway (48x32x32)
    cell_label(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 52.0, 36.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hs, hsh, ra, rd, hd = 5.0, 18.0, 18.0, 9.5, 9.0
    xc = L / 2.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (10, fy), (10, fy + hs), (L - 10, fy + hs), (L - 10, fy), (L, fy), (L, fy + hsh), (xc + ra, fy + hsh)], closed=False)
    c.poly([(0, fy), (0, fy + hsh), (xc - ra, fy + hsh)], closed=False)
    c.arc((xc, fy + hsh), ra, 0, 180)
    c.poly([(xc - rd, fy + hsh), (xc - rd, fy + hd), (xc + rd, fy + hd), (xc + rd, fy + hsh)], closed=False)
    c.arc((xc, fy + hsh), rd, 0, 180)
    c.center_cross((xc, fy + hsh), ra)
    c.rect(0, 0, L, W)
    c.line((xc - ra, 0), (xc - ra, W)); c.line((xc + ra, 0), (xc + ra, W))
    for xv in (10.0, L - 10.0, xc - rd, xc + rd):
        c.line((xv, 0), (xv, W), layer=L_HIDDEN)
    c.line((xc, -3), (xc, W + 3), layer=L_CENTER)
    c.rect(lx, fy, W, H); c.line((lx, fy + hsh), (lx + W, fy + hsh))
    for zv in (hs, hd, hsh + rd):
        c.line((lx, fy + zv), (lx + W, fy + zv), layer=L_HIDDEN)

    # Q7: Hollow cylinder + side base ears + top front/back slot
    cell_label(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 30.0, y0 + 16.0)
    L, D, d_in, H, gap = 58.0, 36.0, 22.0, 34.0, 16.0
    fx, fy, lx = 0.0, D + gap, L + gap
    xc, he, sw, sd, ew = L / 2.0, 9.0, 10.0, 7.0, 14.0
    R, r = D / 2.0, d_in / 2.0
    draw_3view_guides(c, fx, fy, L, H, D, gap)
    c.rect(0, fy, L, he)
    c.poly([(xc - R, fy + he), (xc - R, fy + H), (xc - sw / 2, fy + H), (xc - sw / 2, fy + H - sd), (xc + sw / 2, fy + H - sd), (xc + sw / 2, fy + H), (xc + R, fy + H), (xc + R, fy + he)], closed=False)
    c.line((xc - r, fy), (xc - r, fy + H - sd), layer=L_HIDDEN)
    c.line((xc + r, fy), (xc + r, fy + H - sd), layer=L_HIDDEN)
    c.line((xc, fy - 3), (xc, fy + H + 3), layer=L_CENTER)
    # H
    c.circle((xc, R), R); c.circle((xc, R), r); c.center_cross((xc, R), R)
    c.poly([(xc - R, R - ew / 2), (0, R - ew / 2), (0, R + ew / 2), (xc - R, R + ew / 2)], closed=False)
    c.poly([(xc + R, R - ew / 2), (L, R - ew / 2), (L, R + ew / 2), (xc + R, R + ew / 2)], closed=False)
    y_out, y_in = math.sqrt(R * R - (sw / 2) ** 2), math.sqrt(r * r - (sw / 2) ** 2)
    for sx in (-sw / 2, sw / 2):
        c.line((xc + sx, R + y_in), (xc + sx, R + y_out))
        c.line((xc + sx, R - y_out), (xc + sx, R - y_in))
    # W
    c.rect(lx, fy, D, H - sd)
    c.rect(lx + R - ew / 2, fy, ew, he)
    c.poly([(lx + R - y_out, fy + H - sd), (lx + R - y_out, fy + H), (lx + R + y_out, fy + H), (lx + R + y_out, fy + H - sd)], closed=False)
    c.line((lx + R - r, fy), (lx + R - r, fy + H - sd), layer=L_HIDDEN)
    c.line((lx + R + r, fy), (lx + R + r, fy + H - sd), layer=L_HIDDEN)
    c.line((lx + R - y_in, fy + H - sd), (lx + R - y_in, fy + H), layer=L_HIDDEN)
    c.line((lx + R + y_in, fy + H - sd), (lx + R + y_in, fy + H), layer=L_HIDDEN)
    c.line((lx + R, fy - 3), (lx + R, fy + H + 3), layer=L_CENTER)

    # Q8: Slotted trapezoidal front seat + central U-slot + rear arch
    cell_label(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 46.0, 42.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    xc, hs, h1, h2, hu = L / 2.0, 4.5, 9.5, 25.0, 11.5
    ra, ri, ta = 16.0, 9.0, 13.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    # V
    c.poly([(0, fy), (11, fy), (11, fy + hs), (L - 11, fy + hs), (L - 11, fy), (L, fy), (L, fy + h1), (xc + 13, fy + h2), (xc + ri, fy + h2), (xc + ri, fy + hu), (xc - ri, fy + hu), (xc - ri, fy + h2), (xc - 13, fy + h2), (0, fy + h1)], closed=True)
    c.arc((xc, fy + h2), ra, 0, 180); c.arc((xc, fy + h2), ri, 0, 180)
    c.center_cross((xc, fy + h2), ra)
    # H
    c.rect(0, 0, L, W)
    c.line((0, W - ta), (L, W - ta))
    c.line((xc - ra, W - ta), (xc - ra, W)); c.line((xc + ra, W - ta), (xc + ra, W))
    c.line((xc - 13, 0), (xc - 13, W - ta)); c.line((xc + 13, 0), (xc + 13, W - ta))
    c.line((xc - ri, 0), (xc - ri, W - ta)); c.line((xc + ri, 0), (xc + ri, W - ta))
    c.line((xc - ri, W - ta), (xc - ri, W), layer=L_HIDDEN); c.line((xc + ri, W - ta), (xc + ri, W), layer=L_HIDDEN)
    c.line((11, 0), (11, W), layer=L_HIDDEN); c.line((L - 11, 0), (L - 11, W), layer=L_HIDDEN)
    c.line((xc, -3), (xc, W + 3), layer=L_CENTER)
    # W
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + h2), (lx + ta, fy + h2), (lx + ta, fy + H), (lx, fy + H)], closed=True)
    c.line((lx + ta, fy + h1), (lx + W, fy + h1))
    c.line((lx, fy + hs), (lx + W, fy + hs), layer=L_HIDDEN)
    c.line((lx, fy + hu), (lx + W, fy + hu), layer=L_HIDDEN)
    c.line((lx, fy + h2 + ri), (lx + ta, fy + h2 + ri), layer=L_HIDDEN)

    return save_wb_sheet(doc, out_dir, "作业13", "P32")


def build_p34(out_dir: Path) -> list[Path]:
    """P34: 3-3 补绘三视图 (Q1-Q4, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW13-P34", rows=2, cols=2)

    # Q1: V, W -> H (trapezoidal block with top inverted-trapezoid slot)
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    xt, hb = 0.35 * L, 0.45 * H
    xm = xt + (L - xt) * (1.0 - hb / H)
    y1, y2, y3, y4 = 0.20 * W, 0.375 * W, 0.625 * W, 0.80 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (xt, fy + H), (0, fy + H)], closed=True)
    c.line((0, fy + hb), (xm, fy + hb), layer=L_HIDDEN)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + H), (lx + y4, fy + H), (lx + y3, fy + hb), (lx + y2, fy + hb), (lx + y1, fy + H), (lx, fy + H)], closed=True)
    c.rect(0, 0, L, W)
    c.line((xt, 0), (xt, y1)); c.line((xt, y4), (xt, W))
    c.line((0, y1), (xt, y1)); c.line((0, y4), (xt, y4))
    c.line((0, y2), (xm, y2)); c.line((0, y3), (xm, y3)); c.line((xm, y2), (xm, y3))
    c.line((xt, y1), (xm, y2)); c.line((xt, y4), (xm, y3))

    # Q2: V, W -> H (sloped-cut inverted-T rib block)
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, xt = 0.22 * H, 0.78 * L
    xm = xt * (hb / H)
    y1, y2 = 0.34 * W, 0.66 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (xt, fy + H)], closed=True)
    c.line((xm, fy + hb), (L, fy + hb))
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hb), (lx + y2, fy + hb), (lx + y2, fy + H), (lx + y1, fy + H), (lx + y1, fy + hb), (lx, fy + hb)], closed=True)
    c.rect(0, 0, L, W)
    c.line((xm, 0), (xm, y1)); c.line((xm, y2), (xm, W))
    c.line((xm, y1), (L, y1)); c.line((xm, y2), (L, y2)); c.line((xt, y1), (xt, y2))

    # Q3: V, H -> W (chamfered left end + oblique top cut)
    cell_label(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    xc, xt, z0 = 0.28 * L, 0.68 * L, 0.28 * H
    zc = z0 + (H - z0) * (xc / xt)
    y1, y2 = 0.25 * W, 0.75 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (xt, fy + H), (0, fy + z0)], closed=True)
    c.line((xc, fy), (xc, fy + zc))
    c.poly([(0, y1), (xc, 0), (L, 0), (L, W), (xc, W), (0, y2)], closed=True)
    c.line((xt, 0), (xt, W))
    # W
    c.rect(lx, fy, W, H)
    c.line((lx + y1, fy), (lx + y1, fy + z0)); c.line((lx + y2, fy), (lx + y2, fy + z0))
    c.line((lx + y1, fy + z0), (lx + y2, fy + z0))
    c.line((lx + y1, fy + z0), (lx, fy + zc)); c.line((lx + y2, fy + z0), (lx + W, fy + zc))

    # Q4: V, W -> H (base + mid wall + left rib + right ramp)
    cell_label(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, x1, x2, x3 = 0.16 * H, 0.43 * L, 0.65 * L, 0.85 * L
    y1, y2 = 0.33 * W, 0.67 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + hb), (x3, fy + hb), (x2, fy + 0.35 * H), (x2, fy + H), (x1, fy + H), (x1, fy + 0.90 * H), (0.12 * L, fy + 0.30 * H), (0, fy + 0.30 * H)], closed=True)
    c.line((0, fy + hb), (L, fy + hb)); c.line((x1, fy + hb), (x1, fy + H)); c.line((x2, fy + hb), (x2, fy + H))
    c.rect(lx, fy, W, H); c.line((lx, fy + hb), (lx + W, fy + hb))
    c.poly([(lx + y1, fy + hb), (lx + y1, fy + 0.90 * H), (lx + y2, fy + 0.90 * H), (lx + y2, fy + hb)], closed=False)
    c.line((lx, fy + 0.35 * H), (lx + y1, fy + 0.35 * H), layer=L_HIDDEN)
    c.line((lx + y2, fy + 0.35 * H), (lx + W, fy + 0.35 * H), layer=L_HIDDEN)
    # H
    c.rect(0, 0, L, W)
    c.line((x1, 0), (x1, W)); c.line((x2, 0), (x2, W)); c.line((x3, 0), (x3, W))
    c.line((0, y1), (x1, y1)); c.line((0, y2), (x1, y2))
    c.line((0.12 * L, y1), (0.12 * L, y2))

    return save_wb_sheet(doc, out_dir, "作业13", "P34")


def build_p35(out_dir: Path) -> list[Path]:
    """P35: 3-3 补绘三视图 (Q5-Q8, V,H -> W, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW13-P35", rows=2, cols=2)

    # Q5: Rear plate + front inclined boss
    cell_label(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 52.0, 40.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    t1 = 0.35 * W
    z1, z2, z3, z4 = 0.82 * H, 0.68 * H, 0.32 * H, 0.18 * H
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, H)
    c.poly([(10, fy + z1), (42, fy + z2), (42, fy + z4), (10, fy + z3)], closed=True)
    c.rect(0, W - t1, L, t1)
    c.poly([(10, W - t1), (10, 0), (42, 0), (42, W - t1)], closed=False)
    # W
    c.rect(lx, fy, t1, H)
    c.poly([(lx + t1, fy + z1), (lx + W, fy + z2), (lx + W, fy + z4), (lx + t1, fy + z4)], closed=False)
    c.line((lx + t1, fy + z2), (lx + W, fy + z2))
    c.line((lx + t1, fy + z3), (lx + W, fy + z4), layer=L_HIDDEN)

    # Q6: Trapezoid base + tapered rib (V, H -> W)
    cell_label(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb = 0.25 * H
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (0, fy + hb)], closed=True); c.line((0, fy + hb), (L, fy + hb))
    c.poly([(0, 0.20 * W), (L, 0), (L, W), (0, 0.80 * W)], closed=True)
    c.poly([(0, 0.41 * W), (L, 0.275 * W), (L, 0.725 * W), (0, 0.59 * W)], closed=True)
    # W
    c.rect(lx, fy, W, hb)
    c.line((lx + 0.20 * W, fy), (lx + 0.20 * W, fy + hb)); c.line((lx + 0.80 * W, fy), (lx + 0.80 * W, fy + hb))
    c.rect(lx + 0.275 * W, fy + hb, 0.45 * W, H - hb)
    c.line((lx + 0.41 * W, fy + hb), (lx + 0.275 * W, fy + H))
    c.line((lx + 0.59 * W, fy + hb), (lx + 0.725 * W, fy + H))

    # Q7: Sloped block with front/back end slots (V, H -> W)
    cell_label(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    z_l, z_s, xt, sd = 0.35 * H, 0.48 * H, 0.72 * L, 0.18 * L
    y1, y2 = 0.30 * W, 0.70 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (xt, fy + H), (0, fy + z_l)], closed=True)
    c.line((sd, fy), (sd, fy + z_s), layer=L_HIDDEN); c.line((L - sd, fy), (L - sd, fy + H), layer=L_HIDDEN)
    c.poly([(0, 0), (L, 0), (L, y1), (L - sd, y1), (L - sd, y2), (L, y2), (L, W), (0, W), (0, y2), (sd, y2), (sd, y1), (0, y1)], closed=True)
    c.line((xt, 0), (xt, W))
    # W
    c.rect(lx, fy, W, H)
    c.line((lx + y1, fy), (lx + y1, fy + z_s)); c.line((lx + y2, fy), (lx + y2, fy + z_s))
    c.line((lx + y1, fy + z_s), (lx + y1, fy + H), layer=L_HIDDEN); c.line((lx + y2, fy + z_s), (lx + y2, fy + H), layer=L_HIDDEN)
    c.line((lx, fy + z_l), (lx + y1, fy + z_l)); c.line((lx + y2, fy + z_l), (lx + W, fy + z_l))
    c.line((lx + y1, fy + z_s), (lx + y2, fy + z_s))

    # Q8: Three-section block (V, H -> W)
    cell_label(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    x1, x2, h1, h2, ht = 16.0, 34.0, 0.55 * H, 0.75 * H, 0.67 * H
    y1, y2, yn1, yn2 = 0.30 * W, 0.70 * W, 0.42 * W, 0.58 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + h2), (x2, fy + h2), (x2, fy + H), (x1, fy + H), (x1, fy + h1), (0, fy + h1)], closed=True)
    c.line((x1, fy), (x1, fy + h1)); c.line((x2, fy), (x2, fy + h2)); c.line((x2, fy + ht), (L, fy + ht), layer=L_HIDDEN)
    c.rect(x2, 0, L - x2, W)
    c.poly([(x2, y1), (x1, y1), (0, W / 2), (x1, y2), (x2, y2)], closed=False); c.line((x1, y1), (x1, y2))
    c.rect(x1 + 5, yn1, 8, yn2 - yn1, layer=L_HIDDEN)
    # W
    c.rect(lx, fy, W, h2); c.line((lx, fy + ht), (lx + W, fy + ht))
    c.poly([(lx + y1, fy + h2), (lx + y1, fy + H), (lx + y2, fy + H), (lx + y2, fy + h2)], closed=False)
    c.line((lx + yn1, fy), (lx + yn1, fy + H), layer=L_HIDDEN); c.line((lx + yn2, fy), (lx + yn2, fy + H), layer=L_HIDDEN)
    c.line((lx + y1, fy + h1), (lx + y2, fy + h1)); c.line((lx + W / 2, fy), (lx + W / 2, fy + h1))

    return save_wb_sheet(doc, out_dir, "作业13", "P35")


# ---------------------------------------------------------------------------
# 作业14: P36, P37, P38
# ---------------------------------------------------------------------------

def build_p36(out_dir: Path) -> list[Path]:
    """P36: 3-3 补绘三视图 (Q9-Q12, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW14-P36", rows=2, cols=2)

    # Q9: Base + rear wall + 2 side concave quarter-arc ribs (V, W -> H)
    cell_label(msp, cells[0][0], "9.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, tw, tr, x1, x2 = 0.22 * H, 0.25 * W, 0.35 * W, 0.25 * L, 0.75 * L
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, H); c.line((0, fy + hb), (L, fy + hb)); c.line((x1, fy + hb), (x1, fy + H)); c.line((x2, fy + hb), (x2, fy + H))
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hb), (lx + tr, fy + H), (lx, fy + H)], closed=True)
    c.line((lx + tw, fy + hb), (lx + tw, fy + H))
    # H
    c.rect(0, 0, L, W)
    c.line((x1, 0), (x1, W)); c.line((x2, 0), (x2, W))
    c.line((x1, W - tw), (x2, W - tw))
    c.line((0, W - tr), (x1, W - tr)); c.line((x2, W - tr), (L, W - tr))

    # Q10: Base + cut semi-cylindrical arch with through hole (V, W -> H)
    cell_label(msp, cells[0][1], "10.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, W, gap = 54.0, 36.0, 16.0
    R, hb, r_in = W / 2.0, 10.0, 6.5
    H = hb + R
    fx, fy, lx = 0.0, W + gap, L + gap
    xs = 0.36 * L
    yc = math.sqrt(R * R - r_in * r_in)
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (xs, fy + hb + r_in), (0, fy + hb + r_in)], closed=True)
    c.line((0, fy + hb), (L, fy + hb)); c.line((0, fy + hb + r_in), (L, fy + hb + r_in), layer=L_HIDDEN)
    c.rect(lx, fy, W, hb); c.arc((lx + R, fy + hb), R, 0, 180); c.arc((lx + R, fy + hb), r_in, 0, 180)
    c.line((lx + R, fy - 3), (lx + R, fy + H + 3), layer=L_CENTER)
    # H
    c.rect(0, 0, L, W); c.line((-3, R), (L + 3, R), layer=L_CENTER)
    c.line((0, R + yc), (xs, R + yc)); c.line((0, R - yc), (xs, R - yc)); c.line((xs, R - yc), (xs, R + yc))
    arc_h = [(xs + (L - xs) * math.cos(math.radians(a)), R + yc * math.sin(math.radians(a))) for a in [-90 + 180 * i / 24 for i in range(25)]]
    draw_sampled_curve(c, arc_h)
    c.line((0, R + r_in), (L, R + r_in), layer=L_HIDDEN); c.line((0, R - r_in), (L, R - r_in), layer=L_HIDDEN)

    # Q11: H, W -> V (square base + rear half-frustum + front half-cylinder)
    cell_label(msp, cells[1][0], "11.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 36.0, y0 + 16.0)
    L, H, gap = 42.0, 40.0, 16.0
    R, hb, hc = L / 2.0, 9.0, 30.0
    r_top = 0.50 * R
    fx, fy, lx = 0.0, L + gap, L + gap
    draw_3view_guides(c, fx, fy, L, H, L, gap)
    # H
    c.rect(0, 0, L, L); c.arc((R, R), R, 0, 180); c.arc((R, R), r_top, 0, 360)
    c.center_cross((R, R), R)
    # W
    c.rect(lx, fy, L, hb)
    c.poly([(lx, fy + hb), (lx + R, fy + hb), (lx + R, fy + H), (lx + R - r_top, fy + H)], closed=True)
    c.rect(lx + R, fy + hb, r_top, hc - hb)
    # V (completed!)
    c.rect(0, fy, L, hb)
    c.poly([(0, fy + hb), (L, fy + hb), (R + r_top, fy + H), (R - r_top, fy + H)], closed=True)
    c.rect(R - r_top, fy + hb, 2 * r_top, hc - hb)
    c.line((R, fy - 3), (R, fy + H + 3), layer=L_CENTER)

    # Q12: V, H -> W (base + rear arched wall + front concave cylindrical wings)
    cell_label(msp, cells[1][1], "12.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 42.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, tw, ra, ha, hw = 8.5, 0.32 * W, 10.0, 0.88 * H, 0.80 * H
    xc = L / 2.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, H); c.line((0, fy + hb), (L, fy + hb))
    c.line((0, fy + hw), (xc - ra, fy + hb)); c.line((L, fy + hw), (xc + ra, fy + hb))
    c.poly([(xc - ra, fy + hb), (xc - ra, fy + ha - ra)], closed=False)
    c.poly([(xc + ra, fy + hb), (xc + ra, fy + ha - ra)], closed=False)
    c.arc((xc, fy + ha - ra), ra, 0, 180); c.line((xc, fy - 3), (xc, fy + H + 3), layer=L_CENTER)
    c.rect(0, 0, L, W); c.line((0, W - tw), (L, W - tw))
    c.line((xc - ra, 0), (xc - ra, W)); c.line((xc + ra, 0), (xc + ra, W))
    # W: base + rear wall with hidden arch top + front quarter concave elliptic arc
    c.rect(lx, fy, W, hb)
    c.rect(lx, fy + hb, tw, H - hb)
    c.line((lx, fy + ha), (lx + tw, fy + ha), layer=L_HIDDEN)
    c.line((lx + W, fy + hb), (lx + W, fy + hw))
    draw_sampled_curve(c, _ellipse_pts(lx + tw, fy + hw, W - tw, hw - hb, 270.0, 360.0))

    return save_wb_sheet(doc, out_dir, "作业14", "P36")


def build_p37(out_dir: Path) -> list[Path]:
    """P37: 3-4 补绘图中所缺图线 (Q1-Q4, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW14-P37", rows=2, cols=2)

    # Q1: Base + slotted boss
    cell_label(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, bx0, bx1, sx0, sx1, zs = 12.0, 12.0, 42.0, 21.0, 33.0, 26.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, hb)
    c.poly([(bx0, fy + hb), (bx0, fy + H), (sx0, fy + H), (sx0, fy + zs), (sx1, fy + zs), (sx1, fy + H), (bx1, fy + H), (bx1, fy + hb)], closed=False)
    c.rect(0, 0, L, W); c.rect(bx0, 6.0, bx1 - bx0, W - 12.0)
    c.line((sx0, 6.0), (sx0, W - 6.0)); c.line((sx1, 6.0), (sx1, W - 6.0))
    c.rect(lx, fy, W, hb); c.rect(lx + 6.0, fy + hb, W - 12.0, H - hb)
    c.line((lx + 6.0, fy + zs), (lx + W - 6.0, fy + zs), layer=L_HIDDEN)

    # Q2: Chamfered base + stepped right wall
    cell_label(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, xw, xc, hs, ys = 11.0, 36.0, 32.0, 22.0, 14.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, hb); c.rect(xw, fy + hb, L - xw, H - hb)
    c.line((xc, fy), (xc, fy + hb)); c.line((xw, fy + hs), (L, fy + hs))
    c.poly([(0, W), (L, W), (L, 0), (xc, 0), (0, 15.0)], closed=True)
    c.line((xw, 0), (xw, W)); c.line((xw, ys), (L, ys))
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hs), (lx + W - ys, fy + hs), (lx + W - ys, fy + H), (lx, fy + H)], closed=True)
    c.line((lx, fy + hb), (lx + W, fy + hb)); c.line((lx + W - 15.0, fy), (lx + W - 15.0, fy + hb))

    # Q3: Sloped block + front-right step
    cell_label(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, xs, xr, hr = 10.0, 27.0, 35.0, 26.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, hb)
    c.poly([(0, fy + hb), (0, fy + H), (16, fy + H), (xs, fy + hb)], closed=False)
    c.poly([(16, fy + H), (L, fy + H), (L, fy + hb)], closed=False)
    c.poly([(xr, fy + hb), (xr, fy + hr), (L, fy + hr)], closed=False)
    c.rect(0, 0, L, W)
    c.line((16, 0), (16, W)); c.line((xs, 8.5), (xs, 22.0)); c.line((xr, 0), (xr, 12.0)); c.line((0, 22.0), (L, 22.0))
    c.rect(lx, fy, W, H); c.line((lx, fy + hb), (lx + W, fy + hb)); c.line((lx + 12.0, fy + hb), (lx + 12.0, fy + H))
    c.line((lx + W - 12.0, fy + hr), (lx + W, fy + hr))

    # Q4: Base + central slotted wall
    cell_label(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, sx0, sx1, zs = 11.0, 20.0, 34.0, 26.0
    y1, y2 = 0.33 * W, 0.67 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, hb)
    c.poly([(6, fy + hb), (6, fy + H), (sx0, fy + H), (sx0, fy + zs), (sx1, fy + zs), (sx1, fy + H), (L - 6, fy + H), (L - 6, fy + hb)], closed=False)
    c.rect(0, 0, L, W)
    c.line((6, y1), (L - 6, y1)); c.line((6, y2), (L - 6, y2))
    c.line((6, y1), (6, y2)); c.line((L - 6, y1), (L - 6, y2))
    c.line((sx0, y1), (sx0, y2)); c.line((sx1, y1), (sx1, y2))
    c.rect(lx, fy, W, hb); c.rect(lx + y1, fy + hb, y2 - y1, H - hb)
    c.line((lx + y1, fy + zs), (lx + y2, fy + zs), layer=L_HIDDEN)

    return save_wb_sheet(doc, out_dir, "作业14", "P37")


def build_p38(out_dir: Path) -> list[Path]:
    """P38: 3-4 补绘图中所缺图线 (Q5-Q8, 2x2)."""
    doc, msp, cells = new_wb_sheet("HW14-P38", rows=2, cols=2)

    # Q5: Same geometry as P35-7 with complete W
    cell_label(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    z_l, z_s, xt, sd = 0.35 * H, 0.48 * H, 0.72 * L, 0.18 * L
    y1, y2 = 0.30 * W, 0.70 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + H), (xt, fy + H), (0, fy + z_l)], closed=True)
    c.line((sd, fy), (sd, fy + z_s), layer=L_HIDDEN); c.line((L - sd, fy), (L - sd, fy + H), layer=L_HIDDEN)
    c.poly([(0, 0), (L, 0), (L, y1), (L - sd, y1), (L - sd, y2), (L, y2), (L, W), (0, W), (0, y2), (sd, y2), (sd, y1), (0, y1)], closed=True)
    c.line((xt, 0), (xt, W))
    c.rect(lx, fy, W, H)
    c.line((lx + y1, fy), (lx + y1, fy + z_s)); c.line((lx + y2, fy), (lx + y2, fy + z_s))
    c.line((lx + y1, fy + z_s), (lx + y1, fy + H), layer=L_HIDDEN); c.line((lx + y2, fy + z_s), (lx + y2, fy + H), layer=L_HIDDEN)
    c.line((lx, fy + z_l), (lx + y1, fy + z_l)); c.line((lx + y2, fy + z_l), (lx + W, fy + z_l))
    c.line((lx + y1, fy + z_s), (lx + y2, fy + z_s))

    # Q6: Chamfered-top block with front recess
    cell_label(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    x1, x2, hs, hr, yr = 0.25 * L, 0.75 * L, 0.55 * H, 0.70 * H, 0.65 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (L, fy + hs), (x2, fy + H), (x1, fy + H), (0, fy + hs)], closed=True)
    c.rect(x1, fy, x2 - x1, hr)
    c.rect(0, 0, L, W)
    c.line((x1, 0), (x1, W)); c.line((x2, 0), (x2, W))
    c.line((x1, W - yr), (x2, W - yr))
    c.rect(lx, fy, W, H); c.line((lx, fy + hs), (lx + W, fy + hs))
    c.line((lx + yr, fy), (lx + yr, fy + hr), layer=L_HIDDEN)
    c.line((lx + yr, fy + hr), (lx + W, fy + hr), layer=L_HIDDEN)

    # Q7: Base + central rib (complete W without extra hidden line)
    cell_label(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 40.0, 36.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    hb, y1, y2 = 0.18 * H, 0.35 * W, 0.65 * W
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.rect(0, fy, L, hb)
    c.poly([(8, fy + hb), (20, fy + H), (34, fy + H), (46, fy + hb)], closed=False)
    c.rect(0, 0, L, W); c.rect(8, y1, 38, y2 - y1)
    c.line((20, y1), (20, y2)); c.line((34, y1), (34, y2))
    c.rect(lx, fy, W, hb); c.rect(lx + y1, fy + hb, y2 - y1, H - hb)

    # Q8: Trapezoidal base with horizontal hole + upper hollow cylinder
    cell_label(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = DrawCtx(msp, x0 + 34.0, y0 + 16.0)
    L, H, W, gap = 54.0, 42.0, 34.0, 16.0
    fx, fy, lx = 0.0, W + gap, L + gap
    xc, hb, R2, r2, r1 = L / 2.0, 0.60 * H, 13.0, 7.5, 7.0
    draw_3view_guides(c, fx, fy, L, H, W, gap)
    c.poly([(0, fy), (L, fy), (xc + R2, fy + hb), (xc - R2, fy + hb)], closed=True)
    c.rect(xc - R2, fy + hb, 2 * R2, H - hb)
    c.line((xc - r2, fy + hb), (xc - r2, fy + H), layer=L_HIDDEN)
    c.line((xc + r2, fy + hb), (xc + r2, fy + H), layer=L_HIDDEN)
    c.circle((xc, fy + hb / 2.0), r1); c.center_cross((xc, fy + hb / 2.0), r1 + 2)
    c.line((xc, fy - 3), (xc, fy + H + 3), layer=L_CENTER)
    # H
    c.rect(0, 0, L, W)
    c.circle((xc, W / 2), R2); c.circle((xc, W / 2), r2); c.center_cross((xc, W / 2), R2)
    c.line((xc - R2, 0), (xc - R2, W)); c.line((xc + R2, 0), (xc + R2, W))
    c.line((xc - r1, 0), (xc - r1, W), layer=L_HIDDEN); c.line((xc + r1, 0), (xc + r1, W), layer=L_HIDDEN)
    # W
    c.rect(lx, fy, W, hb)
    c.rect(lx + W / 2 - R2, fy + hb, 2 * R2, H - hb)
    c.line((lx + W / 2 - r2, fy + hb), (lx + W / 2 - r2, fy + H), layer=L_HIDDEN)
    c.line((lx + W / 2 + r2, fy + hb), (lx + W / 2 + r2, fy + H), layer=L_HIDDEN)
    c.line((lx, fy + hb / 2 - r1), (lx + W, fy + hb / 2 - r1), layer=L_HIDDEN)
    c.line((lx, fy + hb / 2 + r1), (lx + W, fy + hb / 2 + r1), layer=L_HIDDEN)
    c.line((lx + W / 2, fy - 3), (lx + W / 2, fy + H + 3), layer=L_CENTER)

    return save_wb_sheet(doc, out_dir, "作业14", "P38")


def build_hw12_to_14(out_dir: Path) -> list[Path]:
    outputs: list[Path] = []
    for fn in (build_p26, build_p27, build_p32, build_p34, build_p35, build_p36, build_p37, build_p38):
        outputs.extend(fn(out_dir))
    return outputs


if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "output"
    for p in build_hw12_to_14(root):
        print("Generated:", p)
