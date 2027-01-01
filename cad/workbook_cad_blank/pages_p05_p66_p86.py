"""Pure CAD (ezdxf) blank workbook sheets: P05, P66, P67, P86 (4 pages).

Covers:
- P05: 1-3 标注尺寸 (Q6 upright: Ø60/Ø40 left, Ø30 right, R100 top, R50/90 bottom, rib 5)
- P66: 8-2 绘制平面图形 (Q5–Q8 upright, complete dimensions)
- P67: 8-2 绘制平面图形 (Q9–Q12 upright, including Q11 yoke & Q12 crane hook, complete dimensions)
- P86: 9-7 识读与绘制房屋图样 (2. 二层平面图 1:100 + 详图 ② 1:20 + 详图 ① 1:20)
"""

from __future__ import annotations

import math

from cad_wb_engine import (
    L_CENTER,
    L_HATCH,
    L_TEXT,
    L_THICK,
    L_THIN,
    BlankCtx,
    add_arc_by_points,
    cell_prompt,
    fillet_arc_between_circles,
    new_blank_sheet,
)


# ---------------------------------------------------------------------------
# P05: 1-3 标注尺寸 (Q6 upright, full page)
# ---------------------------------------------------------------------------

def build_blank_p05():
    doc, msp, cells = new_blank_sheet(5, "1-3  标注尺寸", rows=1, cols=1)
    cell_prompt(
        msp,
        cells[0][0],
        "6. 按1:1比例将图绘制在A4图纸上，标注尺寸。要求布图合理，图形正确，连接光滑，图线、字体、尺寸标注符合国家标准要求。",
        height=2.9,
    )
    x0, y0, x1, y1 = cells[0][0]
    # Upright P05: Ø60/Ø40 on LEFT, Ø30 on RIGHT, R100 on TOP, R50 & 90 on BOTTOM!
    c = BlankCtx(msp, (x0 + x1) / 2.0 - 45.0, (y0 + y1) / 2.0 - 4.0, scale=1.15)
    c_left = (0.0, 0.0)
    c_right = (90.0, 0.0)
    r_in, r_out, r_r = 20.0, 30.0, 15.0

    c.circle(c_left, r_in)
    c.circle(c_left, r_out)
    c.circle(c_right, r_r)
    c.center_cross(c_left, r_out, ext=3.5)
    c.center_cross(c_right, r_r, ext=3.5)
    c.line((-36.0, 0.0), (112.0, 0.0), layer=L_CENTER)

    # Central horizontal rib (width 5: y = ±2.5)
    xl = math.sqrt(r_out**2 - 2.5**2)
    xr = 90.0 - math.sqrt(r_r**2 - 2.5**2)
    c.line((xl, 2.5), (xr, 2.5))
    c.line((xl, -2.5), (xr, -2.5))

    # TOP enclosing arc R100 tangent internally to both c_left (r=30) and c_right (r=15)
    fc_top, t1_top, t2_top = fillet_arc_between_circles(
        c_left, r_out, c_right, r_r, 100.0, external1=False, external2=False, pick_hint=(45.0, -60.0)
    )
    add_arc_by_points(c, fc_top, 100.0, t1_top, t2_top, short=True)

    # BOTTOM external fillet R50 tangent externally to c_left (r=30) and c_right (r=15)
    fc_bot, t1_bot, t2_bot = fillet_arc_between_circles(
        c_left, r_out, c_right, r_r, 50.0, external1=True, external2=True, pick_hint=(55.0, -60.0)
    )
    add_arc_by_points(c, fc_bot, 50.0, t1_bot, t2_bot, short=True)

    # Complete dimensions matching upright P05: Ø60, Ø40, Ø30, 90, 5, R50, R100
    c.dim_linear(c_left, c_right, (45.0, -40.0), text="90")
    c.dim_linear((45.0, -2.5), (45.0, 2.5), (36.0, 0.0), angle=90, text="5")
    c.dim_diameter(c_left, r_out, 145.0, text="%%C60")
    c.dim_diameter(c_left, r_in, 210.0, text="%%C40")
    c.dim_diameter(c_right, r_r, 42.0, text="%%C30")
    # Clean radius callouts for R100 (top) & R50 (bottom)
    mid_top = ((t1_top[0] + t2_top[0]) / 2.0 + 4.0, fc_top[1] + math.sqrt(max(0.0, 100.0**2 - (((t1_top[0] + t2_top[0]) / 2.0 + 4.0) - fc_top[0]) ** 2)))
    u_t = ((mid_top[0] - fc_top[0]) / 100.0, (mid_top[1] - fc_top[1]) / 100.0)
    c.arrow((mid_top[0] - u_t[0] * 14.0, mid_top[1] - u_t[1] * 14.0), mid_top)
    c.text("R100", (mid_top[0] - u_t[0] * 18.0 - 3.0, mid_top[1] - u_t[1] * 18.0), height=3.0)

    mid_bot = (62.0, fc_bot[1] + math.sqrt(max(0.0, 50.0**2 - (62.0 - fc_bot[0]) ** 2)))
    u_b = ((mid_bot[0] - fc_bot[0]) / 50.0, (mid_bot[1] - fc_bot[1]) / 50.0)
    c.arrow((mid_bot[0] - u_b[0] * 14.0, mid_bot[1] - u_b[1] * 14.0), mid_bot)
    c.text("R50", (mid_bot[0] - u_b[0] * 18.0 - 2.0, mid_bot[1] - u_b[1] * 18.0), height=3.0)

    return doc


# ---------------------------------------------------------------------------
# P66: 8-2 绘制平面图形 (Q5–Q8 upright, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p66():
    doc, msp, cells = new_blank_sheet(66, "8-2  绘制平面图形", rows=2, cols=2)

    # Q5 (TL): Regular hexagon side 40, flat edges TOP & BOTTOM, dim 40 below
    cell_prompt(msp, cells[0][0], "5.")
    x0, y0, x1, y1 = cells[0][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0, (y0 + y1) / 2.0 + 3.0, scale=0.62)
    r = 40.0
    pts = [(r * math.cos(math.radians(60.0 * k)), r * math.sin(math.radians(60.0 * k))) for k in range(6)]
    c.poly(pts, closed=True)
    c.dim_linear(pts[4], pts[5], (0.0, -r * math.sqrt(3) / 2.0 - 12.0), text="40")

    # Q6 (TR): Slanted 6-sided polygon upright (bottom 80, left 60, right 30, 80@30°, 60@30°)
    cell_prompt(msp, cells[0][1], "6.")
    x0, y0, x1, y1 = cells[0][1]
    c = BlankCtx(msp, x0 + 30.0, y0 + 18.0, scale=0.48)
    # Upright P66 Q6 (90° CCW of photo): bottom horizontal 80, left vertical 60
    p0 = (0.0, 0.0)
    p1 = (80.0, 0.0)
    # Right slant up-right 80 at 30° from horizontal
    p2 = (p1[0] + 80.0 * math.cos(math.radians(30.0)), p1[1] + 80.0 * math.sin(math.radians(30.0)))
    # Vertical right end 30
    p3 = (p2[0], p2[1] + 30.0)
    # Upper slant up-left 60 at 30° above horizontal (150 deg)
    p4 = (p3[0] - 60.0 * math.cos(math.radians(30.0)), p3[1] + 60.0 * math.sin(math.radians(30.0)))
    p5 = (0.0, 60.0)
    c.poly([p0, p1, p2, p3, p4, p5], closed=True)
    c.dim_linear(p0, p1, (40.0, -14.0), text="80")
    c.dim_linear(p0, p5, (-14.0, 30.0), angle=90, text="60")
    c.dim_linear(p2, p3, (p2[0] + 14.0, p2[1] + 15.0), angle=90, text="30")
    c.dim_aligned(p1, p2, -16.0, text="80")
    c.dim_aligned(p4, p3, 14.0, text="60")
    # 30° angular callout indicators (cleanly separated from 80)
    c.line(p1, (p1[0] + 34.0, p1[1]), layer=L_THIN)
    c.arc(p1, 18.0, 0.0, 30.0, layer=L_THIN); c.text("30°", (p1[0] + 24.0, p1[1] + 5.5), height=5.0)
    c.line(p3, (p3[0] - 32.0, p3[1]), layer=L_THIN)
    c.arc(p3, 22.0, 150.0, 180.0, layer=L_THIN); c.text("30°", (p3[0] - 28.0, p3[1] + 6.5), height=5.0)

    # Q7 (BL): Rounded 4-hole plate upright (W=110, H=85, R17.5, 4xØ20, holes 75x50)
    cell_prompt(msp, cells[1][0], "7.")
    x0, y0, x1, y1 = cells[1][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 4.0, (y0 + y1) / 2.0 - 4.0, scale=0.48)
    w, h, r = 110.0, 85.0, 17.5
    hx, hy = 75.0 / 2.0, 50.0 / 2.0
    for cx, cy, a0, a1 in [
        (w / 2 - r, h / 2 - r, 0, 90), (-w / 2 + r, h / 2 - r, 90, 180),
        (-w / 2 + r, -h / 2 + r, 180, 270), (w / 2 - r, -h / 2 + r, 270, 360),
    ]:
        c.arc((cx, cy), r, a0, a1)
    c.line((-w / 2 + r, h / 2), (w / 2 - r, h / 2)); c.line((-w / 2 + r, -h / 2), (w / 2 - r, -h / 2))
    c.line((-w / 2, -h / 2 + r), (-w / 2, h / 2 - r)); c.line((w / 2, -h / 2 + r), (w / 2, h / 2 - r))
    for sx in (-1, 1):
        for sy in (-1, 1):
            c.circle((sx * hx, sy * hy), 10.0); c.center_cross((sx * hx, sy * hy), 10.0, ext=3.0)
    c.dim_linear((-w / 2, h / 2), (w / 2, h / 2), (0, h / 2 + 22), text="110")
    c.dim_linear((-hx, hy), (hx, hy), (0, h / 2 + 11), text="75")
    c.dim_linear((-w / 2, -h / 2), (-w / 2, h / 2), (-w / 2 - 22, 0), angle=90, text="85")
    c.dim_linear((-hx, -hy), (-hx, hy), (-w / 2 - 11, 0), angle=90, text="50")
    c.dim_diameter((hx, hy), 10.0, 35.0, text="4×%%C20")
    c.dim_radius((w / 2 - r, -h / 2 + r), r, -35.0, text="R17.5")

    # Q8 (BR): Symmetric double-S serpentine upright (24+24 horizontal, 44 vertical, R22, R12, R5)
    cell_prompt(msp, cells[1][1], "8.")
    x0, y0, x1, y1 = cells[1][1]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 2.0, (y0 + y1) / 2.0 - 2.0, scale=0.46)
    for sgn in (-1.0, 1.0):
        cy = sgn * 22.0
        if sgn > 0:
            c.arc((-24, cy), 22, 0, 270); c.arc((-24, cy), 12, 0, 270)
            c.arc((24, cy), 22, 270, 180); c.arc((24, cy), 12, 270, 180)
            c.arc((0, cy), 12, 180, 360); c.arc((0, cy), 2, 180, 360)
            c.arc((-24, cy - 17), 5, 90, 270); c.arc((24, cy - 17), 5, -90, 90)
        else:
            c.arc((-24, cy), 22, 90, 360); c.arc((-24, cy), 12, 90, 360)
            c.arc((24, cy), 22, 180, 90); c.arc((24, cy), 12, 180, 90)
            c.arc((0, cy), 12, 0, 180); c.arc((0, cy), 2, 0, 180)
            c.arc((-24, cy + 17), 5, 90, 270); c.arc((24, cy + 17), 5, -90, 90)
        for xx in (-24, 0, 24):
            c.center_cross((xx, cy), 9, ext=2.0)
    c.line((-52, 0), (52, 0), layer=L_CENTER)
    c.dim_linear((-24, 22), (0, 22), (-12, 54), text="24")
    c.dim_linear((0, 22), (24, 22), (12, 54), text="24")
    c.dim_linear((-24, -22), (-24, 22), (-56, 0), angle=90, text="44")
    c.dim_radius((24, 22), 22.0, 42.0, text="R22")
    c.dim_radius((24, 22), 12.0, 82.0, text="R12")
    c.dim_radius((0, -22), 12.0, -60.0, text="R12")
    c.text("R5", (44, 5), height=5.2)

    return doc


# ---------------------------------------------------------------------------
# P67: 8-2 绘制平面图形 (Q9–Q12 upright, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p67():
    doc, msp, cells = new_blank_sheet(67, "8-2  绘制平面图形", rows=2, cols=2)

    # Q9 (TL): 10-tooth ratchet wheel (Ø30, Ø50, Ø60, 94, R53, 10)
    cell_prompt(msp, cells[0][0], "9.")
    x0, y0, x1, y1 = cells[0][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0, (y0 + y1) / 2.0 - 2.0, scale=0.55)
    c.circle((0, 0), 15); c.circle((0, 0), 25); c.circle((0, 0), 30)
    c.center_cross((0, 0), 47, ext=4.0)
    r_root, r_tip, n_t = 30.0, 47.0, 10
    step = 360.0 / n_t
    for k in range(n_t):
        a0 = math.radians(k * step)
        a_tip = math.radians(k * step + 18.0)
        a_back = math.radians(k * step + 28.0)
        p_root = (r_root * math.cos(a0), r_root * math.sin(a0))
        p_tip = (r_tip * math.cos(a_tip), r_tip * math.sin(a_tip))
        p_ntip = (r_tip * math.cos(a_back), r_tip * math.sin(a_back))
        p_nroot = (r_root * math.cos(a_back), r_root * math.sin(a_back))
        c.line(p_root, p_tip)
        c.arc((0, 0), r_tip, math.degrees(a_tip), math.degrees(a_back))
        # Curved R53 tooth back approximated cleanly by slight arc bulge
        mx, my = (p_ntip[0] + p_nroot[0]) / 2.0, (p_ntip[1] + p_nroot[1]) / 2.0
        nx, ny = -(p_nroot[1] - p_ntip[1]) * 0.08, (p_nroot[0] - p_ntip[0]) * 0.08
        c.poly([p_ntip, (mx + nx, my + ny), p_nroot], closed=False)
    c.dim_linear((-47, 0), (47, 0), (0, 56), text="94")
    c.dim_diameter((0, 0), 15, -135, text="%%C30")
    c.dim_diameter((0, 0), 25, -108, text="%%C50")
    c.dim_diameter((0, 0), 30, -35, text="%%C60")
    c.text("R53", (38, 36), height=5.0); c.text("10", (-42, -32), height=5.0)

    # Q10 (TR): Lifting lever / 吊耳连杆 (Ø50, Ø25, 108, 80, 42, 40, 14, 24, 60°, R20, R30, R35, R85)
    cell_prompt(msp, cells[0][1], "10.")
    x0, y0, x1, y1 = cells[0][1]
    c = BlankCtx(msp, x0 + 26.0, y0 + 38.0, scale=0.45)
    c_boss = (108.0, 42.0)
    c_bot = (80.0, -24.0)
    c.circle(c_boss, 12.5); c.circle(c_boss, 25.0)
    c.center_cross(c_boss, 25.0); c.center_cross(c_bot, 14.0, ext=2.0)
    c.line((0.0, -14.0), (0.0, 0.0))
    nx, ny = math.cos(math.radians(150.0)), math.sin(math.radians(150.0))
    p_bt = (c_boss[0] + 25.0 * nx, c_boss[1] + 25.0 * ny)
    rhs = p_bt[0] * nx + p_bt[1] * ny + 20.0
    cx20 = (rhs - 20.0 * ny) / nx
    c_r20 = (cx20, 20.0)
    p_r20_top = (cx20, 0.0)
    p_r20_tan = (cx20 - 20.0 * nx, 20.0 - 20.0 * ny)
    c.line((0.0, 0.0), p_r20_top)
    add_arc_by_points(c, c_r20, 20.0, p_r20_top, p_r20_tan, short=True)
    c.line(p_r20_tan, p_bt)
    cy30 = -44.0
    dx30 = math.sqrt(65.0**2 - (cy30 - c_bot[1]) ** 2)
    c_r30 = (c_bot[0] - dx30, cy30)
    p_r30_l = (c_r30[0], -14.0)
    p_r30_b = (c_r30[0] + 30.0 * (c_bot[0] - c_r30[0]) / 65.0, c_r30[1] + 30.0 * (c_bot[1] - c_r30[1]) / 65.0)
    c.line((0.0, -14.0), p_r30_l)
    add_arc_by_points(c, c_r30, 30.0, p_r30_l, p_r30_b, short=True)
    fc85, t1_85, t2_85 = fillet_arc_between_circles(c_boss, 25.0, c_bot, 35.0, 85.0, False, False, (40.0, 10.0))
    add_arc_by_points(c, fc85, 85.0, t1_85, t2_85, short=True)
    add_arc_by_points(c, c_bot, 35.0, p_r30_b, t2_85, short=True)
    c.dim_linear((0, 0), c_boss, (54, 74), text="108")
    c.dim_linear((0, -14), c_bot, (40, -68), text="80")
    c.dim_linear((0, 0), (40, 0), (20, 10), text="40")
    c.dim_linear((0, -14), (0, 0), (-14, -7), angle=90, text="14")
    c.dim_diameter(c_boss, 25.0, 12.0, text="%%C50")
    c.dim_diameter(c_boss, 12.5, -28.0, text="%%C25")
    c.dim_radius(c_bot, 35.0, -55.0, text="R35")
    c.text("42", (34, 24), height=5.2); c.text("24", (64, -14), height=5.2)
    c.text("R20", (54, 15), height=5.0); c.text("R30", (26, -32), height=5.0)
    c.text("R85", (142, -6), height=5.0); c.text("60°", (86, 10), height=5.0)

    # Q11 (BL): Symmetric yoke/bracket (156, 96, 32, 7, 15, 15, 120, 78, 50, 26, 26, R83, R12, R12)
    cell_prompt(msp, cells[1][0], "11.")
    x0, y0, x1, y1 = cells[1][0]
    c = BlankCtx(msp, (x0 + x1) / 2.0, y0 + 18.0, scale=0.38)
    # Base bottom y=0, width 156 (x in [-78, 78]), top height 120, top width 78 (x in [-39, 39])
    # Outer left/right base flanges y=0..32, concave R83 transition to top width 78
    c.poly([(-78, 0), (-48, 0), (-48, 7), (48, 7), (48, 0), (78, 0), (78, 32)], closed=False)
    c.line((-78, 0), (-78, 32))
    # Top outline with central slot (width 26, depth 26 from y=120 down to y=94)
    c.poly([(-39, 120), (-13, 120), (-13, 94), (13, 94), (13, 120), (39, 120)], closed=False)
    c.line((-39, 82), (-39, 120)); c.line((39, 82), (39, 120))
    # Smooth concave R83 side transition arcs
    for sgn in (-1.0, 1.0):
        c.poly([(sgn * 78, 32), (sgn * 62, 42), (sgn * 48, 58), (sgn * 39, 82)], closed=False)
    # Inner teardrop/rounded-triangle lightening cutout (R12 corners, wall thickness 15)
    c.poly([(-36, 22), (36, 22), (24, 68), (-24, 68)], closed=True)
    c.line((0, -8), (0, 128), layer=L_CENTER)
    c.dim_linear((-78, 0), (78, 0), (0, -24), text="156")
    c.dim_linear((-48, 0), (48, 0), (0, -12), text="96")
    c.dim_linear((-39, 120), (39, 120), (0, 146), text="78")
    c.dim_linear((-25, 120), (25, 120), (0, 136), text="50")
    c.dim_linear((-13, 120), (13, 120), (0, 127), text="26")
    c.dim_linear((78, 0), (78, 120), (96, 60), angle=90, text="120")
    c.dim_linear((-78, 0), (-78, 32), (-94, 16), angle=90, text="32")
    c.text("R83", (64, 72), height=6.0); c.text("R12", (8, 45), height=6.0); c.text("15", (-56, 24), height=5.8)

    # Q12 (BR): Crane hook / 吊钩 (Ø50, Ø27, 64, R7, R32, R65, R62)
    cell_prompt(msp, cells[1][1], "12.")
    x0, y0, x1, y1 = cells[1][1]
    c = BlankCtx(msp, (x0 + x1) / 2.0 + 18.0, (y0 + y1) / 2.0 + 10.0, scale=0.42)
    # Eye center at (0, 0): Ø50 (r=25) & Ø27 (r=13.5); hook body center at (-64, -36)
    c_eye = (0.0, 0.0)
    c_hook = (-64.0, -34.0)
    c.circle(c_eye, 25.0); c.circle(c_eye, 13.5); c.center_cross(c_eye, 25.0, ext=3.0)
    c.center_cross(c_hook, 32.0, ext=3.0)
    # Inner hook opening R32 (CCW 120°->35°) & outer contour R65 (CCW 98°->328°) + smooth R7 tip + neck
    c.arc(c_hook, 32.0, 120.0, 35.0)
    c.arc(c_hook, 65.0, 98.0, 328.0)
    p_in_tip = (c_hook[0] + 32.0 * math.cos(math.radians(120)), c_hook[1] + 32.0 * math.sin(math.radians(120)))
    p_out_tip = (c_hook[0] + 65.0 * math.cos(math.radians(98)), c_hook[1] + 65.0 * math.sin(math.radians(98)))
    p_tip = ((p_in_tip[0] + p_out_tip[0]) / 2.0 + 3.0, (p_in_tip[1] + p_out_tip[1]) / 2.0 + 12.0)
    c.arc(p_tip, 7.0, 15.0, 195.0)
    c.line(p_out_tip, (p_tip[0] + 7.0 * math.cos(math.radians(160)), p_tip[1] + 7.0 * math.sin(math.radians(160))))
    c.line(p_in_tip, (p_tip[0] + 7.0 * math.cos(math.radians(20)), p_tip[1] + 7.0 * math.sin(math.radians(20))))
    # Upper & lower neck transitions from hook to eye
    c.line((c_hook[0] + 32 * math.cos(math.radians(35)), c_hook[1] + 32 * math.sin(math.radians(35))),
           (c_eye[0] + 25 * math.cos(math.radians(145)), c_eye[1] + 25 * math.sin(math.radians(145))))
    c.line((c_hook[0] + 65 * math.cos(math.radians(328)), c_hook[1] + 65 * math.sin(math.radians(328))),
           (c_eye[0] + 25 * math.cos(math.radians(-62)), c_eye[1] + 25 * math.sin(math.radians(-62))))
    c.dim_diameter(c_eye, 25.0, 35.0, text="%%C50")
    c.dim_diameter(c_eye, 13.5, -35.0, text="%%C27")
    c.dim_radius(c_hook, 32.0, -135.0, text="R32")
    c.dim_radius(c_hook, 65.0, 210.0, text="R65")
    c.text("64", (-34, 18), height=5.8); c.text("R7", (p_tip[0] + 12, p_tip[1] + 8), height=5.5); c.text("R62", (-16, -42), height=5.5)

    return doc


# ---------------------------------------------------------------------------
# P86: 9-7 识读与绘制房屋图样 (2. 二层平面图 1:100 + 详图 ② 1:20 + 详图 ① 1:20)
# ---------------------------------------------------------------------------

def _arch_axis_bubble(c: BlankCtx, x: float, y: float, label: str, r: float = 420.0):
    c.circle((x, y), r, layer=L_THIN)
    c.text(label, (x, y), height=r * 1.1)


def _arch_dim(c: BlankCtx, p1, p2, offset: float, vertical: bool = False):
    x1, y1 = p1; x2, y2 = p2
    tk = 120.0
    if not vertical:
        yd = y1 + offset
        c.line((x1, y1), (x1, yd + (160 if offset > 0 else -160)), layer=L_THIN)
        c.line((x2, y2), (x2, yd + (160 if offset > 0 else -160)), layer=L_THIN)
        c.line((x1 - 140, yd), (x2 + 140, yd), layer=L_THIN)
        for xx in (x1, x2):
            c.line((xx - tk, yd - tk), (xx + tk, yd + tk), layer=L_THICK)
        c.text(str(int(round(abs(x2 - x1)))), ((x1 + x2) / 2, yd + 240), height=300)
    else:
        xd = x1 + offset
        c.line((x1, y1), (xd + (160 if offset > 0 else -160), y1), layer=L_THIN)
        c.line((x2, y2), (xd + (160 if offset > 0 else -160), y2), layer=L_THIN)
        c.line((xd, y1 - 140), (xd, y2 + 140), layer=L_THIN)
        for yy in (y1, y2):
            c.line((xd - tk, yy - tk), (xd + tk, yy + tk), layer=L_THICK)
        c.text(str(int(round(abs(y2 - y1)))), (xd - 260, (y1 + y2) / 2), height=300, rotation=90.0)


def build_blank_p86():
    doc, msp, cells = new_blank_sheet(86, "9-7  识读与绘制房屋图样", rows=1, cols=1)
    cell_prompt(msp, cells[0][0], "2.")
    x0, y0, _, _ = cells[0][0]

    # --- 1. 二层平面图 1:100 (left 65%, scale 1:145 to fit nicely inside 252x166 mm A4 frame) ---
    pctx = BlankCtx(msp, x0 + 36.0, y0 + 38.0, scale=0.0068)
    xs = [0.0, 3300.0, 9000.0, 15300.0]
    ys = [0.0, 3000.0, 7800.0, 12300.0]
    for lb, x in zip(["1", "2", "3", "4"], xs):
        pctx.line((x, -2600), (x, ys[-1] + 2400), layer=L_CENTER)
        _arch_axis_bubble(pctx, x, -3050, lb); _arch_axis_bubble(pctx, x, ys[-1] + 2850, lb)
    for lb, y in zip(["A", "B", "C", "D"], ys):
        pctx.line((-2400, y), (xs[-1] + 2200, y), layer=L_CENTER)
        _arch_axis_bubble(pctx, -2850, y, lb); _arch_axis_bubble(pctx, xs[-1] + 2650, y, lb)

    def wall_h(a, b, y, t=180.0):
        pctx.line((a, y - t / 2), (b, y - t / 2)); pctx.line((a, y + t / 2), (b, y + t / 2))

    def wall_v(x, a, b, t=180.0):
        pctx.line((x - t / 2, a), (x - t / 2, b)); pctx.line((x + t / 2, a), (x + t / 2, b))

    wall_h(xs[0], xs[3], ys[3]); wall_h(xs[0], xs[3], ys[1])
    for xv in (xs[0], xs[1], 6600.0, xs[2], 12300.0, xs[3]):
        wall_v(xv, ys[1], ys[3])
    wall_h(xs[1], xs[3], ys[2]); wall_h(xs[1], 6600.0, ys[2] + 1500.0)
    wall_v(4950.0, ys[2] + 1500.0, ys[3])
    # South balcony
    pctx.rect(6600.0, ys[0], 5700.0, ys[1] - ys[0], layer=L_THICK)
    pctx.text("3.600", (10650, 1500), height=340)
    # Staircase (11 treads x 270 = 2970)
    pctx.rect(6690, ys[1] + 1390, 2220, 2970, layer=L_THIN)
    pctx.line((7800, ys[1] + 1390), (7800, ys[1] + 4360), layer=L_THIN)
    for k in range(1, 11):
        yy = ys[1] + 1390 + k * 270
        pctx.line((6690, yy), (8910, yy), layer=L_THIN)
    pctx.text("下", (8350, ys[2] + 550), height=320)
    pctx.text("270×11=2970", (6100, ys[1] + 2900), height=250, rotation=90.0)
    # Windows & room tags
    for txt, pos in [
        ("露台", (1650, 5600)), ("3.450", (1650, 10200)), ("卫生间", (4125, 11400)), ("卫生间", (5775, 11400)),
        ("宿舍", (4950, 5200)), ("宿舍", (10650, 10600)), ("宿舍", (13800, 10600)),
        ("宿舍", (10650, 5200)), ("宿舍", (13800, 5200)), ("3.600", (10400, 8400)),
        ("C4", (4200, ys[3] + 550)), ("C4", (5700, ys[3] + 550)), ("C1", (10650, ys[3] + 550)), ("C2", (13800, ys[3] + 550)),
        ("C1", (4950, ys[1] - 550)), ("C3", (7800, ys[1] - 550)), ("C2", (13800, ys[1] - 550)),
        ("M2", (3600, ys[2] + 450)), ("M3", (4300, ys[2] + 1100)), ("M3", (5550, ys[2] + 1100)), ("M2", (9400, ys[2] + 450)),
    ]:
        pctx.text(txt, pos, height=300)
    # Dimension chains (bottom, top, left, right)
    for a, b in [(0, 3300), (3300, 6600), (6600, 9000), (9000, 12300), (12300, 15300)]:
        _arch_dim(pctx, (a, ys[0]), (b, ys[0]), -1100)
        _arch_dim(pctx, (a, ys[3]), (b, ys[3]), 1100)
    _arch_dim(pctx, (-90, ys[0]), (15390, ys[0]), -1850)
    _arch_dim(pctx, (-90, ys[3]), (15390, ys[3]), 1850)
    for a, b in [(ys[0], ys[1]), (ys[1], ys[2]), (ys[2], ys[3])]:
        _arch_dim(pctx, (xs[0], a), (xs[0], b), -1100, vertical=True)
    _arch_dim(pctx, (xs[0], ys[0]), (xs[0], ys[3] + 90), -1850, vertical=True)
    for a, b in [(ys[1], ys[2]), (ys[2], ys[3])]:
        _arch_dim(pctx, (xs[3], a), (xs[3], b), 1100, vertical=True)
    _arch_dim(pctx, (xs[3], ys[1] - 90), (xs[3], ys[3] + 90), 1850, vertical=True)
    # North arrow & title
    pctx.circle((-3200, -2400), 900, layer=L_THIN)
    pctx.poly([(-3200, -1500), (-3450, -3300), (-3200, -3050), (-2950, -3300)], closed=True)
    pctx.text("二层平面图  1:100", (7650, -4400), height=540)
    pctx.line((4600, -4800), (10700, -4800), layer=L_THICK)

    # --- 2. 详图 ② 1:20 (top-right) ---
    d2 = BlankCtx(msp, x0 + 194.0, y0 + 124.0, scale=0.032)
    p2 = [(0, 0), (180, 0), (180, 300), (480, 300), (480, 400), (120, 400), (120, 700),
          (0, 700), (0, 400), (-300, 400), (-300, 700), (-180, 700), (-180, 500), (0, 500)]
    d2.poly(p2, closed=True); d2.hatch_poly([p2], pattern="ANSI31", scale=14.0)
    d2.line((-380, 0), (-380, 700), layer=L_THIN)
    for txt, pos, rot in [("300", (-470, 150), 90), ("100", (-470, 350), 90), ("300", (-470, 550), 90),
                          ("120", (60, 790), 0), ("180", (90, -110), 0)]:
        d2.text(txt, pos, height=70, rotation=rot)
    d2.circle((100, -340), 140, layer=L_THICK); d2.text("2", (100, -340), height=120); d2.text("1:20", (380, -340), height=95)

    # --- 3. 详图 ① 1:20 (bottom-right) ---
    d1 = BlankCtx(msp, x0 + 194.0, y0 + 48.0, scale=0.032)
    p1 = [(0, -600), (180, -600), (180, 0), (900, 0), (900, 100), (180, 100), (180, 1000), (-100, 1000), (-100, 900), (0, 900)]
    d1.poly(p1, closed=True); d1.hatch_poly([p1], pattern="ANSI31", scale=14.0)
    d1.line((90, -760), (90, 1140), layer=L_CENTER)
    d1.text("3.450", (580, 230), height=80)
    d1.line((-260, -600), (-260, 1000), layer=L_THIN)
    for txt, pos, rot in [("600", (-350, -300), 90), ("100", (-350, 50), 90), ("900", (-350, 500), 90),
                          ("1000", (-490, 500), 90), ("280", (20, 1180), 0), ("90", (165, -760), 0)]:
        d1.text(txt, pos, height=72, rotation=rot)
    d1.circle((100, -980), 145, layer=L_THICK); d1.text("1", (100, -980), height=125); d1.text("1:20", (390, -980), height=95)

    return doc


PAGES_P05_P66_P86 = [
    (5, "1-3 标注尺寸", build_blank_p05),
    (66, "8-2 绘制平面图形 (5-8)", build_blank_p66),
    (67, "8-2 绘制平面图形 (9-12)", build_blank_p67),
    (86, "9-7 识读与绘制房屋图样", build_blank_p86),
]
