"""Generator for 作业4: 习题册 P5、P66-67 平面图形（共 7 幅图，A3 图幅，显示线宽）.

Covers available workbook source pages:
- 习题册 P5 第6题: 摇柄/连杆（Ø30, Ø40/Ø60, 中心距90, R50/R100圆弧连接, 中筋宽5）
- 习题册 P66 第5题: 正六边形（边长40）
- 习题册 P66 第6题: 斜多边形（顶30, 左80/30°, 右60/30°, 竖80, 底60）
- 习题册 P66 第7题: 圆角多孔板（85×110, R17.5, 4×Ø20, 孔距50×75）
- 习题册 P66 第8题: 对称双S形件（R22, R12, R5, 节距24/24/44）
- 习题册 P67 第9题: 棘轮平面图（Ø30/Ø50/Ø60, 外径94, 10齿R53）
- 习题册 P67 第10题: 吊耳连杆（Ø25/Ø50, R85, R35, R20, R30, 长108）
"""

from __future__ import annotations

import math
from pathlib import Path

from cad_lib import (
    L_CENTER,
    L_DIM,
    L_THICK,
    STUDENT_FILE_TAG,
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


def draw_p5_q6_link(ctx: DrawCtx):
    """习题册 P5 第6题: 摇柄连杆."""
    c_left = (0.0, 0.0)
    c_right = (90.0, 0.0)
    r_left = 15.0
    r_in = 20.0
    r_out = 30.0

    # Full circles
    ctx.circle(c_left, r_left)
    ctx.circle(c_right, r_in)
    ctx.circle(c_right, r_out)
    ctx.center_cross(c_left, r_left)
    ctx.center_cross(c_right, r_out)
    ctx.line((-20.0, 0.0), (126.0, 0.0), layer=L_CENTER)

    # Central horizontal rib (width 5: y = ±2.5) between left circle and right outer circle
    x_l = math.sqrt(r_left**2 - 2.5**2)
    x_r = 90.0 - math.sqrt(r_out**2 - 2.5**2)
    ctx.line((x_l, 2.5), (x_r, 2.5))
    ctx.line((x_l, -2.5), (x_r, -2.5))

    # Top external fillet R50 tangent externally to c_left (r=15) and c_right (r=30)
    fillet_arc_between_circles(ctx, c_left, r_left, c_right, r_out, 50.0, external=True, pick_upper=True)

    # Bottom enclosing arc R100 tangent internally to both c_left (r=15) and c_right (r=30)
    # Center of enclosing R100 circle is at distance (100 - 15) = 85 from c_left and (100 - 30) = 70 from c_right
    pts = circle_circle_intersections(c_left, 100.0 - r_left, c_right, 100.0 - r_out)
    if pts:
        center_bot = max(pts, key=lambda p: p[1])  # center above so arc bows downward
        # Tangent points extend away from center_bot through c_left and c_right
        a1 = angle_deg(center_bot, c_left)
        a2 = angle_deg(center_bot, c_right)
        p1 = (center_bot[0] + 100.0 * math.cos(math.radians(a1)), center_bot[1] + 100.0 * math.sin(math.radians(a1)))
        p2 = (center_bot[0] + 100.0 * math.cos(math.radians(a2)), center_bot[1] + 100.0 * math.sin(math.radians(a2)))
        add_arc_by_points(ctx, center_bot, 100.0, p1, p2, short_arc=True)

    # Dimensions
    ctx.dim_linear(c_left, c_right, (45.0, 40.0))
    ctx.dim_linear((45.0, -2.5), (45.0, 2.5), (53.0, 0.0), angle=90)
    ctx.dim_diameter(c_left, r_left, 225.0)
    ctx.dim_diameter(c_right, r_in, -25.0)
    ctx.dim_diameter(c_right, r_out, -45.0)
    ctx.text("P5-6", (45.0, -48.0), height=4.0)


def draw_p66_q5_hexagon(ctx: DrawCtx):
    """习题册 P66 第5题: 边长 40 正六边形."""
    r = 40.0
    pts = [
        (r * math.cos(math.radians(90.0 + 60.0 * k)), r * math.sin(math.radians(90.0 + 60.0 * k)))
        for k in range(6)
    ]
    ctx.poly(pts, closed=True)
    ctx.center_cross((0.0, 0.0), r)
    ctx.dim_linear(pts[1], pts[2], (-48.0, 0.0), angle=90)
    ctx.text("P66-5", (0.0, -52.0), height=4.0)


def draw_p66_q6_polygon(ctx: DrawCtx):
    """习题册 P66 第6题: 带 30° 斜边的多边形."""
    # Bottom edge horizontal length 60, left vertical edge length 80
    p0 = (0.0, 0.0)
    p1 = (60.0, 0.0)
    p5 = (0.0, 80.0)
    # From p5 go 80 at 30 deg right of vertical (60 deg from +x)
    p4 = (p5[0] + 80.0 * math.sin(math.radians(30.0)), p5[1] + 80.0 * math.cos(math.radians(30.0)))
    # Top horizontal edge length 30
    p3 = (p4[0] + 30.0, p4[1])
    # From p3 go 60 at 30 deg right of downward vertical (-60 deg from +x)
    p2 = (p3[0] + 60.0 * math.sin(math.radians(30.0)), p3[1] - 60.0 * math.cos(math.radians(30.0)))

    ctx.poly([p0, p1, p2, p3, p4, p5], closed=True)
    ctx.dim_linear(p0, p1, (30.0, -12.0))
    ctx.dim_linear(p0, p5, (-12.0, 40.0), angle=90)
    ctx.dim_linear(p4, p3, (p4[0] + 15.0, p4[1] + 10.0))
    ctx.dim_aligned(p5, p4, 12.0)
    ctx.dim_aligned(p3, p2, 12.0)
    ctx.text("P66-6", (45.0, -24.0), height=4.0)


def draw_p66_q7_plate(ctx: DrawCtx):
    """习题册 P66 第7题: 圆角多孔板 (85x110, R17.5, 4xØ20, 50x75)."""
    w, h, r = 85.0, 110.0, 17.5
    hx, hy = 50.0 / 2.0, 75.0 / 2.0
    # Rounded rectangle centered at (0, 0)
    corners = [
        (w / 2 - r, h / 2 - r, 0.0, 90.0),
        (-w / 2 + r, h / 2 - r, 90.0, 180.0),
        (-w / 2 + r, -h / 2 + r, 180.0, 270.0),
        (w / 2 - r, -h / 2 + r, 270.0, 360.0),
    ]
    for cx, cy, a0, a1 in corners:
        ctx.arc((cx, cy), r, a0, a1)
    ctx.line((-w / 2 + r, h / 2), (w / 2 - r, h / 2))
    ctx.line((-w / 2 + r, -h / 2), (w / 2 - r, -h / 2))
    ctx.line((-w / 2, -h / 2 + r), (-w / 2, h / 2 - r))
    ctx.line((w / 2, -h / 2 + r), (w / 2, h / 2 - r))

    for sx in (-1, 1):
        for sy in (-1, 1):
            c = (sx * hx, sy * hy)
            ctx.circle(c, 10.0)
            ctx.center_cross(c, 10.0, ext=3.0)

    ctx.dim_linear((-w / 2, h / 2), (w / 2, h / 2), (0.0, h / 2 + 18.0))
    ctx.dim_linear((-hx, hy), (hx, hy), (0.0, h / 2 + 9.0))
    ctx.dim_linear((-w / 2, -h / 2), (-w / 2, h / 2), (-w / 2 - 18.0, 0.0), angle=90)
    ctx.dim_linear((-hx, -hy), (-hx, hy), (-w / 2 - 9.0, 0.0), angle=90)
    ctx.dim_diameter((hx, -hy), 10.0, -45.0, text="4x%%C20")
    ctx.dim_radius((w / 2 - r, -h / 2 + r), r, -30.0)
    ctx.text("P66-7", (0.0, -h / 2 - 15.0), height=4.0)


def draw_p66_q8_serpentine(ctx: DrawCtx):
    """习题册 P66 第8题: 对称双S形件 (R22, R12, R5, 24/24/44)."""
    # Left & right symmetric halves around x=0; centers at x = ±22, y = -24, 0, +24
    # Outer R22 / inner R12 at top & bottom (y=±24), middle inward arcs R12/R22 at y=0
    for sgn in (-1.0, 1.0):
        cx = sgn * 22.0
        # Top loop centered at (cx, 24)
        if sgn < 0:
            ctx.arc((cx, 24.0), 22.0, 0.0, 270.0)
            ctx.arc((cx, 24.0), 12.0, 0.0, 270.0)
            # Bottom loop centered at (cx, -24)
            ctx.arc((cx, -24.0), 22.0, 90.0, 360.0)
            ctx.arc((cx, -24.0), 12.0, 90.0, 360.0)
            # Middle connecting bridge (y=0, center at (-22, 0), r=12 & r=2)
            ctx.arc((cx, 0.0), 12.0, 270.0, 90.0)
            ctx.arc((cx, 0.0), 2.0, 270.0, 90.0)
            # Small endcaps R5 at top-outer (cx-17, 24) and bottom-outer (cx-17, -24) -> actually at 180 deg!
            ctx.arc((cx - 17.0, 24.0), 5.0, 180.0, 360.0)
            ctx.arc((cx - 17.0, -24.0), 5.0, 0.0, 180.0)
        else:
            ctx.arc((cx, 24.0), 22.0, 270.0, 180.0)
            ctx.arc((cx, 24.0), 12.0, 270.0, 180.0)
            ctx.arc((cx, -24.0), 22.0, 180.0, 90.0)
            ctx.arc((cx, -24.0), 12.0, 180.0, 90.0)
            ctx.arc((cx, 0.0), 12.0, 90.0, 270.0)
            ctx.arc((cx, 0.0), 2.0, 90.0, 270.0)
            ctx.arc((cx + 17.0, 24.0), 5.0, 180.0, 360.0)
            ctx.arc((cx + 17.0, -24.0), 5.0, 0.0, 180.0)
        for yy in (-24.0, 0.0, 24.0):
            ctx.center_cross((cx, yy), 10.0, ext=2.0)

    ctx.line((0.0, -50.0), (0.0, 50.0), layer=L_CENTER)
    ctx.dim_linear((-22.0, -24.0), (22.0, -24.0), (0.0, -54.0))
    ctx.dim_linear((-22.0, 0.0), (-22.0, 24.0), (-54.0, 12.0), angle=90)
    ctx.dim_linear((-22.0, -24.0), (-22.0, 0.0), (-54.0, -12.0), angle=90)
    ctx.dim_radius((22.0, 24.0), 22.0, 45.0)
    ctx.dim_radius((22.0, 24.0), 12.0, 65.0)
    ctx.text("P66-8", (0.0, -64.0), height=4.0)


def draw_p67_q9_ratchet(ctx: DrawCtx):
    """习题册 P67 第9题: 10齿棘轮 (Ø30, Ø50, Ø60, 外径94, 齿背R53, 齿宽10)."""
    ctx.circle((0.0, 0.0), 15.0)
    ctx.circle((0.0, 0.0), 25.0)
    ctx.circle((0.0, 0.0), 30.0)
    ctx.center_cross((0.0, 0.0), 47.0, ext=4.0)

    r_root = 30.0
    r_tip = 47.0
    n_teeth = 10
    step = 360.0 / n_teeth
    for k in range(n_teeth):
        a0 = math.radians(k * step)
        a_tip = math.radians(k * step + 18.0)
        a_back = math.radians(k * step + 28.0)
        p_root = (r_root * math.cos(a0), r_root * math.sin(a0))
        p_tip = (r_tip * math.cos(a_tip), r_tip * math.sin(a_tip))
        p_next_tip = (r_tip * math.cos(a_back), r_tip * math.sin(a_back))
        p_next_root = (r_root * math.cos(a_back), r_root * math.sin(a_back))
        ctx.line(p_root, p_tip)
        ctx.arc((0.0, 0.0), r_tip, math.degrees(a_tip), math.degrees(a_back))
        ctx.line(p_next_tip, p_next_root)

    ctx.dim_linear((-47.0, 0.0), (47.0, 0.0), (0.0, 56.0))
    ctx.dim_diameter((0.0, 0.0), 15.0, -135.0)
    ctx.dim_diameter((0.0, 0.0), 25.0, -110.0)
    ctx.dim_diameter((0.0, 0.0), 30.0, -35.0)
    ctx.text("P67-9", (0.0, -58.0), height=4.0)


def draw_p67_q10_lever(ctx: DrawCtx):
    """习题册 P67 第10题: 吊耳连杆 (Ø25/Ø50, R85, R35, R20, R30, 总长108)."""
    # Boss at right-top: center at (80, 42), Ø25 and Ø50
    c_boss = (80.0, 42.0)
    ctx.circle(c_boss, 12.5)
    ctx.circle(c_boss, 25.0)
    ctx.center_cross(c_boss, 25.0)

    # Left flat tail: x=0..42, height=40 (y = -20..+20)
    ctx.line((0.0, -20.0), (0.0, 20.0))
    ctx.line((0.0, 20.0), (35.0, 20.0))
    ctx.line((0.0, -20.0), (30.0, -20.0))

    # Bottom round belly R35 centered at (62, -24)
    c_bot = (62.0, -24.0)
    ctx.center_cross(c_bot, 12.0, ext=2.0)
    ctx.arc(c_bot, 35.0, 210.0, 355.0)

    # Upper fillet R20 transitioning tail (y=20) toward boss
    ctx.arc((35.0, 40.0), 20.0, 270.0, 330.0)
    p_u1 = (35.0 + 20.0 * math.cos(math.radians(330.0)), 40.0 + 20.0 * math.sin(math.radians(330.0)))
    p_u2 = (c_boss[0] + 25.0 * math.cos(math.radians(150.0)), c_boss[1] + 25.0 * math.sin(math.radians(150.0)))
    ctx.line(p_u1, p_u2)

    # Lower fillet R30 transitioning tail (y=-20) into R35 belly
    ctx.arc((30.0, -50.0), 30.0, 30.0, 90.0)

    # Outer right R85 enclosing arc connecting boss and bottom belly
    fillet_arc_between_circles(ctx, c_boss, 25.0, c_bot, 35.0, 85.0, external=False, pick_upper=False)

    ctx.dim_linear((0.0, 20.0), (80.0, 42.0), (40.0, 74.0))
    ctx.dim_linear((0.0, -20.0), (0.0, 20.0), (-12.0, 0.0), angle=90)
    ctx.dim_diameter(c_boss, 25.0, 45.0)
    ctx.dim_diameter(c_boss, 12.5, -25.0)
    ctx.dim_radius(c_bot, 35.0, -60.0)
    ctx.text("P67-10", (45.0, -70.0), height=4.0)


def build_hw4_workbook(out_dir: Path) -> list[Path]:
    """Build 作业4 (2 A3 sheets, 7 figures total, show lineweight=True, with dimensions)."""
    folder = out_dir / "作业4"
    outputs: list[Path] = []

    # Sheet 1: P5-6, P66-5, P66-6, P66-7
    doc1 = new_cad_doc()
    msp1 = doc1.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp1)
    draw_title_block_2026(msp1, ix1, iy0, drawing_no="04-1")

    draw_p5_q6_link(DrawCtx(msp1, 68.0, 212.0, scale=0.85, show_dims=True))
    draw_p66_q5_hexagon(DrawCtx(msp1, 310.0, 215.0, scale=0.9, show_dims=True))
    draw_p66_q6_polygon(DrawCtx(msp1, 55.0, 42.0, scale=0.68, show_dims=True))
    draw_p66_q7_plate(DrawCtx(msp1, 218.0, 108.0, scale=0.82, show_dims=True))

    dxf1 = folder / f"作业4_1_{STUDENT_FILE_TAG}.dxf"
    png1 = folder / f"作业4_1_{STUDENT_FILE_TAG}.png"
    save_and_render(doc1, dxf1, png1, show_lineweight=True)
    outputs.extend([dxf1, png1])

    # Sheet 2: P66-8, P67-9, P67-10
    doc2 = new_cad_doc()
    msp2 = doc2.modelspace()
    _, _, ix1, iy0, _ = draw_a3_frame(msp2)
    draw_title_block_2026(msp2, ix1, iy0, drawing_no="04-2")

    draw_p66_q8_serpentine(DrawCtx(msp2, 105.0, 185.0, scale=0.9, show_dims=True))
    draw_p67_q9_ratchet(DrawCtx(msp2, 290.0, 195.0, scale=0.85, show_dims=True))
    draw_p67_q10_lever(DrawCtx(msp2, 110.0, 92.0, scale=0.75, show_dims=True))

    dxf2 = folder / f"作业4_2_{STUDENT_FILE_TAG}.dxf"
    png2 = folder / f"作业4_2_{STUDENT_FILE_TAG}.png"
    save_and_render(doc2, dxf2, png2, show_lineweight=True)
    outputs.extend([dxf2, png2])

    return outputs
