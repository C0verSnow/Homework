"""Generator for 第10-1次作业: 课本 P207-209 补充完成三视图（共 6 幅图）.

Requirement:
  7. 课本P207-209补充完成三视图，共6幅图，图形全部放在A3图幅中，
     需保留辅助线、标注尺寸，上传截图。显示线宽。

Figures (verified from CAD教材P197-209实操训练习题20261130.pdf & 课本207-209页三维图.doc):
- 图 6-9(a)  (P207): Ø44x50 oblique-cut cylinder -> add Left View
- 图 6-9(b)  (P207): Ø54x59 cylinder with Ø26 through-hole & symmetric top cutouts -> add Left View
- 图 6-10(a) (P208): Ø60/Ø40 hollow stepped cylinder -> add Front View
- 图 6-10(b) (P208): Ø72 5-pointed star prism with oblique cut -> add Front View
- 图 6-11(a) (P209): 78x32x68 symmetric trapezoidal stepped block -> add Top View
- 图 6-11(b) (P209): 73x48x33 ramp block with trapezoidal V-slot -> add Top View
"""

from __future__ import annotations

import math
from pathlib import Path

from cad_lib import (
    L_CENTER,
    L_DIM,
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


def _draw_miter_and_guides(
    ctx: DrawCtx,
    miter_origin: tuple[float, float],
    miter_len: float,
    h_guides: list[tuple[float, float, float]],
    v_guides: list[tuple[float, float, float]],
    y_transfers: list[tuple[float, float, float, float]],
):
    """Draw 45° miter line and thin projection construction lines (5细实线)."""
    mx, my = miter_origin
    ctx.line((mx, my), (mx + miter_len, my - miter_len), layer=L_THIN)
    for x1, x2, y in h_guides:
        ctx.line((x1, y), (x2, y), layer=L_THIN)
    for x, y1, y2 in v_guides:
        ctx.line((x, y1), (x, y2), layer=L_THIN)
    for y_top, x_top_end, y_left_end, _ in y_transfers:
        # Horizontal from top view to 45° miter, then vertical up to left view
        dx = my - y_top  # positive downward from miter_origin
        xm = mx + dx
        ctx.line((x_top_end, y_top), (xm, y_top), layer=L_THIN)
        ctx.line((xm, y_top), (xm, y_left_end), layer=L_THIN)


def draw_6_9a(ctx: DrawCtx):
    """图 6-9(a): Ø44x50 切斜圆柱（补画左视图，保留45°辅助线并标注尺寸）."""
    r = 22.0
    h = 50.0
    x_step = 15.0  # right of centerline
    z_left = 17.0
    z_mid = 37.0
    # Layout: Front at x in [-22, 22], z in [0, 50]; Top centered at (0, -38); Left centered at (62, 0..50)
    ty = -38.0
    lx = 62.0

    # Front view (given)
    ctx.poly([(-r, 0.0), (r, 0.0), (r, h), (x_step, h), (x_step, z_mid), (-r, z_left)], closed=True)
    ctx.line((0.0, -4.0), (0.0, h + 4.0), layer=L_CENTER)

    # Top view (given)
    ctx.circle((0.0, ty), r)
    ctx.center_cross((0.0, ty), r, ext=3.0)
    y_chord = math.sqrt(r**2 - x_step**2)
    ctx.line((x_step, ty - y_chord), (x_step, ty + y_chord))

    # Left view (completed!)
    # Outer vertical cylinder walls x in [lx-r, lx+r], z in [0, h]
    # Note: top edge at z=50 only spans the chord width [-y_chord, +y_chord]!
    # Sloped elliptical cut runs from z=17 (at front/back y=0) up to z=37 (at y=±y_chord),
    # and the vertical step runs from z=37 to z=50 at y=±y_chord.
    ctx.line((lx - r, 0.0), (lx + r, 0.0))
    ctx.line((lx - r, 0.0), (lx - r, z_left + (z_mid - z_left) * (r / (r + x_step))))
    ctx.line((lx + r, 0.0), (lx + r, z_left + (z_mid - z_left) * (r / (r + x_step))))
    # Top cap at z=50 between ±y_chord and vertical step edges down to z_mid
    ctx.poly([
        (lx - y_chord, z_mid),
        (lx - y_chord, h),
        (lx + y_chord, h),
        (lx + y_chord, z_mid),
    ], closed=False)
    # Elliptical intersection curve projected into left view: x_cyl(t) = r*cos(t), y_cyl(t) = r*sin(t)
    # Slope plane: z(x) = z_left + (z_mid - z_left) * (x + r) / (x_step + r) for x in [-r, x_step]
    n_pts = 48
    t_min = math.acos(x_step / r)
    t_max = math.pi
    pts_pos = []
    pts_neg = []
    for i in range(n_pts + 1):
        t = t_min + (t_max - t_min) * i / n_pts
        xc = r * math.cos(t)
        yc = r * math.sin(t)
        zc = z_left + (z_mid - z_left) * (xc + r) / (x_step + r)
        pts_pos.append((lx + yc, zc))
        pts_neg.append((lx - yc, zc))
    ctx.poly(pts_pos, closed=False)
    ctx.poly(pts_neg, closed=False)
    # Horizontal ridge at z_mid between ±y_chord
    ctx.line((lx - y_chord, z_mid), (lx + y_chord, z_mid))
    ctx.line((lx, -4.0), (lx, h + 4.0), layer=L_CENTER)

    # Projection construction lines & 45° miter line
    # Miter origin at (lx - r - 16, ty + r + 16) -> simpler: line y - (0) = -(x - lx) + ty => passes through (lx, ty)
    miter_o = (lx - 38.0, ty + 38.0)
    _draw_miter_and_guides(
        ctx,
        miter_origin=miter_o,
        miter_len=66.0,
        h_guides=[
            (r, lx + r, 0.0),
            (x_step, lx + y_chord, z_mid),
            (r, lx + y_chord, h),
            (-r, lx + r, z_left),
        ],
        v_guides=[
            (-r, ty, 0.0),
            (r, ty, 0.0),
            (x_step, ty + y_chord, z_mid),
        ],
        y_transfers=[
            (ty + r, 0.0, z_left + 12.0, 0.0),
            (ty + y_chord, x_step, h, 0.0),
            (ty - y_chord, x_step, h, 0.0),
            (ty - r, 0.0, z_left + 12.0, 0.0),
        ],
    )

    # Dimensions
    ctx.dim_diameter((0.0, ty), r, -45.0)
    ctx.dim_linear((-r, 0.0), (-r, z_left), (-r - 10.0, z_left / 2), angle=90)
    ctx.dim_linear((-r, 0.0), (-r, z_mid), (-r - 18.0, z_mid / 2), angle=90)
    ctx.dim_linear((r, 0.0), (r, h), (r + 10.0, h / 2), angle=90)
    ctx.dim_linear((0.0, h), (x_step, h), (x_step / 2, h + 8.0))
    ctx.text("6-9(a)", (30.0, ty - r - 12.0), height=4.0)


def draw_6_9b(ctx: DrawCtx):
    """图 6-9(b): Ø54x59 穿Ø26通孔+顶部双切槽圆柱（补画左视图）."""
    r = 27.0
    h = 59.0
    r_hole = 13.0
    z_hole = 21.0
    cut_depth = 10.0  # z from 49 to 59
    cut_w = 37.0      # x from -18.5 to +18.5
    rib_t = 25.0      # front-to-back central rib width (y in [-12.5, +12.5])
    ty = -42.0
    lx = 72.0

    # Front view (given)
    ctx.poly([(-r, 0.0), (r, 0.0), (r, h), (-r, h)], closed=True)
    ctx.circle((0.0, z_hole), r_hole)
    ctx.center_cross((0.0, z_hole), r_hole, ext=3.0)
    ctx.line((0.0, -4.0), (0.0, h + 4.0), layer=L_CENTER)
    # Top symmetric cutouts shown in front view as horizontal line at h - cut_depth between ±cut_w/2
    ctx.poly([(-cut_w / 2, h), (-cut_w / 2, h - cut_depth), (cut_w / 2, h - cut_depth), (cut_w / 2, h)], closed=False)

    # Top view (given)
    ctx.circle((0.0, ty), r)
    ctx.center_cross((0.0, ty), r, ext=3.0)
    # Front and back cutouts: x in [-cut_w/2, cut_w/2], |y| >= rib_t/2
    y_edge = math.sqrt(r**2 - (cut_w / 2) ** 2)
    for sy in (-1.0, 1.0):
        ctx.poly([
            (-cut_w / 2, ty + sy * y_edge),
            (-cut_w / 2, ty + sy * (rib_t / 2)),
            (cut_w / 2, ty + sy * (rib_t / 2)),
            (cut_w / 2, ty + sy * y_edge),
        ], closed=False)
    # Through-hole hidden lines in top view
    for sx in (-1.0, 1.0):
        yh = math.sqrt(r**2 - r_hole**2)
        ctx.line((sx * r_hole, ty - yh), (sx * r_hole, ty + yh), layer=L_HIDDEN)

    # Left view (completed!)
    # Outer cylinder width 2*r, height h, stepped down by cut_depth outside central rib ±rib_t/2
    ctx.poly([
        (lx - r, 0.0),
        (lx + r, 0.0),
        (lx + r, h - cut_depth),
        (lx + rib_t / 2, h - cut_depth),
        (lx + rib_t / 2, h),
        (lx - rib_t / 2, h),
        (lx - rib_t / 2, h - cut_depth),
        (lx - r, h - cut_depth),
    ], closed=True)
    # Through-hole Ø26 horizontal hidden lines at z = z_hole ± r_hole
    ctx.line((lx - r, z_hole + r_hole), (lx + r, z_hole + r_hole), layer=L_HIDDEN)
    ctx.line((lx - r, z_hole - r_hole), (lx + r, z_hole - r_hole), layer=L_HIDDEN)
    ctx.line((lx - r - 3.0, z_hole), (lx + r + 3.0, z_hole), layer=L_CENTER)
    ctx.line((lx, -4.0), (lx, h + 4.0), layer=L_CENTER)

    # 45° miter & projection guides
    miter_o = (lx - 42.0, ty + 42.0)
    _draw_miter_and_guides(
        ctx,
        miter_origin=miter_o,
        miter_len=74.0,
        h_guides=[
            (r, lx + r, 0.0),
            (r, lx + r, h - cut_depth),
            (r, lx + rib_t / 2, h),
            (r_hole, lx + r, z_hole + r_hole),
            (r_hole, lx + r, z_hole - r_hole),
        ],
        v_guides=[(-r, ty, 0.0), (r, ty, 0.0)],
        y_transfers=[
            (ty + r, 0.0, h - cut_depth, 0.0),
            (ty + rib_t / 2, cut_w / 2, h, 0.0),
            (ty - rib_t / 2, cut_w / 2, h, 0.0),
            (ty - r, 0.0, h - cut_depth, 0.0),
        ],
    )

    # Dimensions
    ctx.dim_diameter((0.0, ty), r, -45.0)
    ctx.dim_diameter((0.0, z_hole), r_hole, -45.0)
    ctx.dim_linear((0.0, 0.0), (0.0, z_hole), (-r - 10.0, z_hole / 2), angle=90)
    ctx.dim_linear((-r, 0.0), (-r, h), (-r - 18.0, h / 2), angle=90)
    ctx.dim_linear((-cut_w / 2, h), (cut_w / 2, h), (0.0, h + 8.0))
    ctx.dim_linear((r, h - cut_depth), (r, h), (r + 10.0, h - cut_depth / 2), angle=90)
    ctx.dim_linear((lx - rib_t / 2, h), (lx + rib_t / 2, h), (lx, h + 8.0))
    ctx.text("6-9(b)", (35.0, ty - r - 12.0), height=4.0)


def draw_6_10a(ctx: DrawCtx):
    """图 6-10(a): Ø60/Ø40 空心阶梯圆柱（补画主视图）."""
    r_out = 30.0
    r_in = 20.0
    h1 = 48.0
    h2 = 63.0
    chord_w = 30.0  # y in [-15, +15]
    ty = -44.0
    lx = 76.0

    x_out_c = math.sqrt(r_out**2 - (chord_w / 2) ** 2)  # ~25.98
    x_in_c = math.sqrt(r_in**2 - (chord_w / 2) ** 2)    # ~13.23

    # Top view (given)
    ctx.circle((0.0, ty), r_out)
    ctx.circle((0.0, ty), r_in)
    ctx.center_cross((0.0, ty), r_out, ext=3.0)
    # Raised arc boss on right side bounded by y = ±15
    ctx.line((x_in_c, ty + chord_w / 2), (x_out_c, ty + chord_w / 2))
    ctx.line((x_in_c, ty - chord_w / 2), (x_out_c, ty - chord_w / 2))

    # Left view (given)
    ctx.rect(lx - r_out, 0.0, 2 * r_out, h1)
    ctx.poly([
        (lx - chord_w / 2, h1),
        (lx - chord_w / 2, h2),
        (lx + chord_w / 2, h2),
        (lx + chord_w / 2, h1),
    ], closed=False)
    # Inner through-hole hidden lines
    ctx.line((lx - r_in, 0.0), (lx - r_in, h1), layer=L_HIDDEN)
    ctx.line((lx + r_in, 0.0), (lx + r_in, h1), layer=L_HIDDEN)
    ctx.line((lx, -4.0), (lx, h2 + 4.0), layer=L_CENTER)

    # Front view (completed!)
    ctx.rect(-r_out, 0.0, 2 * r_out, h1)
    # Raised boss on right side: x from x_in_c to r_out, height h1..h2
    ctx.poly([
        (x_in_c, h1),
        (x_in_c, h2),
        (r_out, h2),
        (r_out, h1),
    ], closed=False)
    # Vertical visible edge at x_out_c from h1 to h2
    ctx.line((x_out_c, h1), (x_out_c, h2))
    # Inner through-hole hidden lines
    ctx.line((-r_in, 0.0), (-r_in, h1), layer=L_HIDDEN)
    ctx.line((r_in, 0.0), (r_in, h2), layer=L_HIDDEN)
    ctx.line((0.0, -4.0), (0.0, h2 + 4.0), layer=L_CENTER)

    # 45° miter & guides
    miter_o = (lx - 44.0, ty + 44.0)
    _draw_miter_and_guides(
        ctx,
        miter_origin=miter_o,
        miter_len=78.0,
        h_guides=[
            (-r_out, lx + r_out, 0.0),
            (-r_out, lx + r_out, h1),
            (x_in_c, lx + chord_w / 2, h2),
        ],
        v_guides=[
            (-r_out, ty, 0.0),
            (-r_in, ty, 0.0),
            (x_in_c, ty + chord_w / 2, h2),
            (r_in, ty, 0.0),
            (x_out_c, ty + chord_w / 2, h2),
            (r_out, ty, 0.0),
        ],
        y_transfers=[
            (ty + r_out, 0.0, h1, 0.0),
            (ty + chord_w / 2, x_out_c, h2, 0.0),
            (ty - chord_w / 2, x_out_c, h2, 0.0),
            (ty - r_out, 0.0, h1, 0.0),
        ],
    )

    ctx.dim_diameter((0.0, ty), r_out, -45.0)
    ctx.dim_diameter((0.0, ty), r_in, -135.0)
    ctx.dim_linear((-r_out, 0.0), (-r_out, h1), (-r_out - 10.0, h1 / 2), angle=90)
    ctx.dim_linear((lx + r_out, 0.0), (lx + r_out, h2), (lx + r_out + 10.0, h2 / 2), angle=90)
    ctx.dim_linear((lx - chord_w / 2, h2), (lx + chord_w / 2, h2), (lx, h2 + 8.0))
    ctx.text("6-10(a)", (38.0, ty - r_out - 12.0), height=4.0)


def draw_6_10b(ctx: DrawCtx):
    """图 6-10(b): Ø72 五角星斜切棱柱（补画主视图）."""
    r_out = 36.0
    # Regular 5-pointed star vertices (outer and inner)
    r_in = r_out * math.sin(math.radians(18.0)) / math.sin(math.radians(54.0))
    h_max = 60.0
    ty = -48.0
    lx = 86.0

    # 10 alternating vertices around circle (top outer vertex at +90 deg = back of object)
    verts = []
    for k in range(10):
        ang = math.radians(90.0 + k * 36.0)
        rad = r_out if k % 2 == 0 else r_in
        verts.append((rad * math.cos(ang), rad * math.sin(ang)))

    y_min = min(v[1] for v in verts)
    y_max = max(v[1] for v in verts)

    def z_of_y(y_val: float) -> float:
        # Oblique plane slopes linearly from z=0 at front (y_min) to z=h_max at back (y_max)
        return h_max * (y_val - y_min) / (y_max - y_min)

    # Top view (given)
    ctx.poly([(vx, ty + vy) for vx, vy in verts], closed=True)
    ctx.circle((0.0, ty), r_out, layer=L_CENTER)
    ctx.center_cross((0.0, ty), r_out, ext=3.0)

    # Left view (given): horizontal coordinate is y (back=left lx-y_max? Standard 1st angle: back is left, front is right!)
    # So left-view u = lx - y_val (y_max -> left, y_min -> right)
    u_min = lx - y_max
    u_max = lx - y_min
    ctx.poly([(u_min, 0.0), (u_max, 0.0), (u_min, h_max)], closed=True)
    # Vertical prism edges in left view
    for vx, vy in verts:
        u = lx - vy
        z = z_of_y(vy)
        if z > 1.0:
            ctx.line((u, 0.0), (u, z))

    # Front view (completed!): each vertex projects to (vx, z_of_y(vy))
    front_top = [(vx, z_of_y(vy)) for vx, vy in verts]
    x_left = min(vx for vx, _ in verts)
    x_right = max(vx for vx, _ in verts)
    ctx.line((x_left, 0.0), (x_right, 0.0))
    # Top oblique star contour in front view
    ctx.poly(front_top, closed=True)
    # Vertical edges down to base z=0 (front vertices visible, back vertices hidden if behind)
    for vx, vy in verts:
        z = z_of_y(vy)
        if z > 0.5:
            layer = L_THICK if vy <= 0.0 or abs(vx) > r_in * 0.9 else L_HIDDEN
            ctx.line((vx, 0.0), (vx, z), layer=layer)
    ctx.line((0.0, -4.0), (0.0, h_max + 4.0), layer=L_CENTER)

    # Miter & projection guides
    miter_o = (lx - 48.0, ty + 48.0)
    _draw_miter_and_guides(
        ctx,
        miter_origin=miter_o,
        miter_len=86.0,
        h_guides=[
            (x_left, u_max, 0.0),
            (0.0, u_min, h_max),
        ],
        v_guides=[
            (x_left, ty, 0.0),
            (x_right, ty, 0.0),
            (0.0, ty + y_max, h_max),
        ],
        y_transfers=[
            (ty + y_max, 0.0, h_max, 0.0),
            (ty + y_min, 0.0, 4.0, 0.0),
        ],
    )

    ctx.dim_diameter((0.0, ty), r_out, -45.0)
    ctx.dim_linear((u_min, 0.0), (u_min, h_max), (u_min - 10.0, h_max / 2), angle=90)
    ctx.text("6-10(b)", (42.0, ty - r_out - 12.0), height=4.0)


def draw_6_11a(ctx: DrawCtx):
    """图 6-11(a): 78x32x68 对称梯形台阶块（补画俯视图）."""
    w_bot = 78.0
    w_top = 36.0
    d = 32.0
    h1 = 19.0
    h2 = 52.0  # 19 + 33
    h3 = 68.0  # 52 + 16
    step_d = 16.0
    ty = -46.0
    lx = 68.0

    # Front view (given)
    ctx.poly([
        (-w_bot / 2, 0.0),
        (w_bot / 2, 0.0),
        (w_bot / 2, h1),
        (w_top / 2, h2),
        (w_top / 2, h3),
        (-w_top / 2, h3),
        (-w_top / 2, h2),
        (-w_bot / 2, h1),
    ], closed=True)
    # Horizontal step crease at z=h2 across top width
    ctx.line((-w_top / 2, h2), (w_top / 2, h2))
    ctx.line((0.0, -4.0), (0.0, h3 + 4.0), layer=L_CENTER)

    # Left view (given): back at lx - d/2, front at lx + d/2
    ctx.poly([
        (lx - d / 2, 0.0),
        (lx + d / 2, 0.0),
        (lx + d / 2, h2),
        (lx + d / 2 - step_d, h2),
        (lx + d / 2 - step_d, h3),
        (lx - d / 2, h3),
    ], closed=True)
    ctx.line((lx - d / 2, h1), (lx + d / 2, h1))

    # Top view (completed!): width w_bot (x in [-39, 39]), depth d (y in [ty-16, ty+16])
    ctx.rect(-w_bot / 2, ty - d / 2, w_bot, d)
    # Sloped transitions at x = ±w_top/2 across full depth
    ctx.line((-w_top / 2, ty - d / 2), (-w_top / 2, ty + d / 2))
    ctx.line((w_top / 2, ty - d / 2), (w_top / 2, ty + d / 2))
    # Upper-front step edge at y = ty - d/2 + step_d = ty (centerline) between ±w_top/2
    ctx.line((-w_top / 2, ty), (w_top / 2, ty))
    ctx.line((0.0, ty - d / 2 - 4.0), (0.0, ty + d / 2 + 4.0), layer=L_CENTER)

    # Miter & projection guides
    miter_o = (lx - 46.0, ty + 46.0)
    _draw_miter_and_guides(
        ctx,
        miter_origin=miter_o,
        miter_len=74.0,
        h_guides=[
            (w_bot / 2, lx + d / 2, 0.0),
            (w_bot / 2, lx + d / 2, h1),
            (w_top / 2, lx + d / 2, h2),
            (w_top / 2, lx - d / 2 + step_d, h3),
        ],
        v_guides=[
            (-w_bot / 2, ty - d / 2, 0.0),
            (-w_top / 2, ty - d / 2, h2),
            (w_top / 2, ty - d / 2, h2),
            (w_bot / 2, ty - d / 2, 0.0),
        ],
        y_transfers=[
            (ty + d / 2, w_bot / 2, h3, 0.0),
            (ty, w_top / 2, h3, 0.0),
            (ty - d / 2, w_bot / 2, h2, 0.0),
        ],
    )

    ctx.dim_linear((-w_bot / 2, 0.0), (w_bot / 2, 0.0), (0.0, -9.0))
    ctx.dim_linear((-w_top / 2, h3), (w_top / 2, h3), (0.0, h3 + 8.0))
    ctx.dim_linear((-w_bot / 2, 0.0), (-w_bot / 2, h1), (-w_bot / 2 - 10.0, h1 / 2), angle=90)
    ctx.dim_linear((-w_bot / 2, h1), (-w_bot / 2, h2), (-w_bot / 2 - 10.0, (h1 + h2) / 2), angle=90)
    ctx.dim_linear((-w_bot / 2, 0.0), (-w_bot / 2, h3), (-w_bot / 2 - 19.0, h3 / 2), angle=90)
    ctx.dim_linear((lx - d / 2, 0.0), (lx + d / 2, 0.0), (lx, -9.0))
    ctx.dim_linear((lx - d / 2, h3), (lx, h3), (lx - d / 4, h3 + 8.0))
    ctx.text("6-11(a)", (25.0, ty - d / 2 - 12.0), height=4.0)


def draw_6_11b(ctx: DrawCtx):
    """图 6-11(b): 73x48x33 斜坡V槽楔块（补画俯视图）."""
    L = 73.0
    W = 48.0
    H = 33.0
    L_left = 20.0
    H_left = 13.0
    L_right = 16.0
    slot_top = 25.0
    slot_bot = 13.0
    slot_depth = 11.0
    ty = -42.0
    lx = 104.0

    # Front view (given)
    ctx.poly([
        (0.0, 0.0),
        (L, 0.0),
        (L, H),
        (L - L_right, H),
        (L_left, H_left),
        (0.0, H_left),
    ], closed=True)
    # Slot bottom horizontal line at z = H - slot_depth = 22 from ramp intersection to right face
    # Ramp runs from (20, 13) to (57, 33): x(z) = 20 + (57-20)*(z-13)/(33-13)
    x_slot = L_left + (L - L_right - L_left) * (H - slot_depth - H_left) / (H - H_left)
    ctx.line((x_slot, H - slot_depth), (L, H - slot_depth), layer=L_HIDDEN)

    # Left view (given): width W centered at lx
    ctx.poly([
        (lx - W / 2, 0.0),
        (lx + W / 2, 0.0),
        (lx + W / 2, H),
        (lx + slot_top / 2, H),
        (lx + slot_bot / 2, H - slot_depth),
        (lx - slot_bot / 2, H - slot_depth),
        (lx - slot_top / 2, H),
        (lx - W / 2, H),
    ], closed=True)
    ctx.line((lx - W / 2, H_left), (lx + W / 2, H_left))
    ctx.line((lx, -4.0), (lx, H + 4.0), layer=L_CENTER)

    # Top view (completed!): rect 0..L, ty-W/2..ty+W/2
    ctx.rect(0.0, ty - W / 2, L, W)
    # Left shelf ridge at x = L_left
    ctx.line((L_left, ty - W / 2), (L_left, ty + W / 2))
    # Right flat ridge at x = L - L_right (outside the V-slot!)
    ctx.line((L - L_right, ty - W / 2), (L - L_right, ty - slot_top / 2))
    ctx.line((L - L_right, ty + slot_top / 2), (L - L_right, ty + W / 2))
    # V-slot edges: outer top edges at y = ±slot_top/2 from x=L-L_right to L,
    # inner bottom edges at y = ±slot_bot/2 from x=x_slot to L,
    # and angled ramp-slot intersection lines from (L-L_right, ±slot_top/2) to (x_slot, ±slot_bot/2)
    for sy in (-1.0, 1.0):
        ctx.line((L - L_right, ty + sy * slot_top / 2), (L, ty + sy * slot_top / 2))
        ctx.line((x_slot, ty + sy * slot_bot / 2), (L, ty + sy * slot_bot / 2))
        ctx.line((L - L_right, ty + sy * slot_top / 2), (x_slot, ty + sy * slot_bot / 2))
    ctx.line((x_slot, ty - slot_bot / 2), (x_slot, ty + slot_bot / 2))
    ctx.line((-4.0, ty), (L + 4.0, ty), layer=L_CENTER)

    # Miter & projection guides
    miter_o = (lx - 42.0, ty + 42.0)
    _draw_miter_and_guides(
        ctx,
        miter_origin=miter_o,
        miter_len=74.0,
        h_guides=[
            (L, lx + W / 2, 0.0),
            (L_left, lx + W / 2, H_left),
            (x_slot, lx + slot_bot / 2, H - slot_depth),
            (L, lx + W / 2, H),
        ],
        v_guides=[
            (0.0, ty - W / 2, 0.0),
            (L_left, ty - W / 2, H_left),
            (x_slot, ty - slot_bot / 2, H - slot_depth),
            (L - L_right, ty - W / 2, H),
            (L, ty - W / 2, 0.0),
        ],
        y_transfers=[
            (ty + W / 2, L, H, 0.0),
            (ty + slot_top / 2, L, H, 0.0),
            (ty - slot_top / 2, L, H, 0.0),
            (ty - W / 2, L, H, 0.0),
        ],
    )

    ctx.dim_linear((0.0, 0.0), (L, 0.0), (L / 2, -9.0))
    ctx.dim_linear((0.0, H_left), (L_left, H_left), (L_left / 2, H_left + 8.0))
    ctx.dim_linear((L - L_right, H), (L, H), (L - L_right / 2, H + 8.0))
    ctx.dim_linear((0.0, 0.0), (0.0, H_left), (-10.0, H_left / 2), angle=90)
    ctx.dim_linear((L, 0.0), (L, H), (L + 10.0, H / 2), angle=90)
    ctx.dim_linear((lx - W / 2, 0.0), (lx + W / 2, 0.0), (lx, -9.0))
    ctx.dim_linear((lx - slot_top / 2, H), (lx + slot_top / 2, H), (lx, H + 8.0))
    ctx.dim_linear((lx + W / 2, H - slot_depth), (lx + W / 2, H), (lx + W / 2 + 10.0, H - slot_depth / 2), angle=90)
    ctx.text("6-11(b)", (50.0, ty - W / 2 - 12.0), height=4.0)


def build_hw10_1(out_dir: Path) -> list[Path]:
    """Build 第10-1次作业: 3 A3 sheets (2 figures per sheet for crisp readability), show_lineweight=True."""
    folder = out_dir / "第10-1次作业"
    outputs: list[Path] = []

    sheets = [
        ("1", "10-1", draw_6_9a, (85.0, 172.0, 0.85), draw_6_9b, (240.0, 168.0, 0.78)),
        ("2", "10-2", draw_6_10a, (82.0, 170.0, 0.76), draw_6_10b, (238.0, 172.0, 0.68)),
        ("3", "10-3", draw_6_11a, (90.0, 165.0, 0.78), draw_6_11b, (218.0, 178.0, 0.78)),
    ]

    for idx_str, dno, fn1, pos1, fn2, pos2 in sheets:
        doc = new_cad_doc()
        msp = doc.modelspace()
        _, _, ix1, iy0, _ = draw_a3_frame(msp)
        draw_title_block_2026(msp, ix1, iy0, drawing_no=dno)

        fn1(DrawCtx(msp, pos1[0], pos1[1], scale=pos1[2], show_dims=True))
        fn2(DrawCtx(msp, pos2[0], pos2[1], scale=pos2[2], show_dims=True))

        dxf = folder / f"第10-1次作业_{idx_str}_{STUDENT_FILE_TAG}.dxf"
        png = folder / f"第10-1次作业_{idx_str}_{STUDENT_FILE_TAG}.png"
        save_and_render(doc, dxf, png, show_lineweight=True)
        outputs.extend([dxf, png])

    return outputs
