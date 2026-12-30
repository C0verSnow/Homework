"""Generator for all 10 paper workbook assignments (作业5 - 作业14, 27 full-res pages).

Renders realistic ruler-guided mechanical pencil drawings (2B thick / HB dashed / 2H thin
construction & 45° projection lines) and natural Handright-inspired Chinese handwriting
(班级: 24水工4班, 学号: 2413100114, 姓名: 冯宇浩 + all text/table answers & projection labels)
directly onto the uncompressed photographed workbook pages in `cad/workbook_pages/`.
"""

from __future__ import annotations

import math
from pathlib import Path

from cad_lib import STUDENT_FILE_TAG
from handdraw_lib import PageCanvas, load_workbook_page

WORKBOOK_DIR = Path(__file__).resolve().parent / "workbook_pages"

# Pages photographed rotated 90 deg CW (must rotate 90 deg CCW to upright)
ROTATE_90_CW_PAGES = {"P08", "P15", "P16"}


def _miter_transfer(
    c: PageCanvas,
    u_x: float,
    v_y: float,
    ox: float,
    oy: float,
    u_from: float,
    v_to: float,
):
    """Draw thin 2H projection line from top view (u_from, v_y) -> 45° miter -> left view (u_target, v_to)."""
    # 45° miter runs down-right from (ox, oy): du_px == dv_px => (u - ox)*fw == (v - oy)*fh
    u_miter = ox + (v_y - oy) * (c.fh / c.fw)
    c.line((u_from, v_y), (u_miter, v_y), style="thin")
    c.line((u_miter, v_y), (u_miter, v_to), style="thin")
    return u_miter


def _draw_45_miter(c: PageCanvas, ox: float, oy: float, span_v: float):
    u_end = ox + span_v * (c.fh / c.fw)
    c.line((ox, oy), (u_end, oy + span_v), style="thin")


# ---------------------------------------------------------------------------
# 作业5: P07, P08, P09
# ---------------------------------------------------------------------------

def _solve_p07(c: PageCanvas):
    """P07: 2-1 根据例题完成题目 (Q1-Q3 填空 + 投影简图)."""
    c.fill_header()
    # Q1 (top-right cell: u in [0.5, 1.0], v in [0.0, 0.5])
    # Sketch projected front view of Q1 (stepped L-block with P face) in blank space
    c.poly([(0.54, 0.14), (0.64, 0.14), (0.64, 0.25), (0.58, 0.25), (0.58, 0.30), (0.54, 0.30)], closed=True)
    c.handwrite("P", (0.555, 0.21), size_px=38, ink="pencil")
    c.handwrite("平行", (0.59, 0.395), size_px=42)
    c.handwrite("反映实形", (0.76, 0.395), size_px=42)
    c.handwrite("垂直", (0.59, 0.435), size_px=42)
    c.handwrite("积聚为直线", (0.76, 0.435), size_px=42)
    c.handwrite("垂直", (0.59, 0.475), size_px=42)
    c.handwrite("积聚为一点", (0.76, 0.475), size_px=42)

    # Q2 (bottom-left cell: u in [0.0, 0.5], v in [0.5, 1.0])
    c.rect(0.05, 0.64, 0.11, 0.13)
    c.line((0.09, 0.64), (0.09, 0.77))
    c.handwrite("P", (0.115, 0.71), size_px=38, ink="pencil")
    c.handwrite("平行", (0.10, 0.875), size_px=42)
    c.handwrite("反映实形", (0.27, 0.875), size_px=42)
    c.handwrite("垂直", (0.10, 0.915), size_px=42)
    c.handwrite("积聚为直线", (0.27, 0.915), size_px=42)
    c.handwrite("平行", (0.10, 0.955), size_px=42)
    c.handwrite("反映实长", (0.27, 0.955), size_px=42)

    # Q3 (bottom-right cell: u in [0.5, 1.0], v in [0.5, 1.0])
    c.rect(0.54, 0.64, 0.12, 0.13)
    c.rect(0.57, 0.68, 0.06, 0.09)
    c.handwrite("P", (0.548, 0.675), size_px=38, ink="pencil")
    c.handwrite("Q", (0.592, 0.73), size_px=38, ink="pencil")
    c.handwrite("平行", (0.59, 0.875), size_px=42)
    c.handwrite("反映实形", (0.76, 0.875), size_px=42)
    c.handwrite("倾斜", (0.59, 0.915), size_px=42)
    c.handwrite("为类似形", (0.76, 0.915), size_px=42)
    c.handwrite("垂直", (0.59, 0.955), size_px=42)
    c.handwrite("积聚为一点", (0.76, 0.955), size_px=42)


def _solve_p08(c: PageCanvas):
    """P08: 2-2 根据立体图补绘三视图中所缺图线 (Q1-Q4, rotated upright)."""
    c.fill_header()
    # Q1 (TL): Top view missing 2 vertical solid lines; Left view missing 1 horizontal dashed line
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.03, 0.28, 0.24, 0.47)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.24, 0.06, 0.44, 0.27)
    c.line((tu0 + (tu1 - tu0) * 0.36, tv0), (tu0 + (tu1 - tu0) * 0.36, tv1), style="thick")
    c.line((tu0 + (tu1 - tu0) * 0.66, tv0), (tu0 + (tu1 - tu0) * 0.66, tv1), style="thick")
    c.line((lu0, lv0 + (lv1 - lv0) * 0.56), (lu1, lv0 + (lv1 - lv0) * 0.56), style="dashed")

    # Q2 (TR): Through-hole -> Top view 2 vertical dashed, Left view 2 horizontal dashed
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.53, 0.28, 0.74, 0.47)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.74, 0.06, 0.95, 0.27)
    c.line((tu0 + (tu1 - tu0) * 0.30, tv0), (tu0 + (tu1 - tu0) * 0.30, tv1), style="dashed")
    c.line((tu0 + (tu1 - tu0) * 0.70, tv0), (tu0 + (tu1 - tu0) * 0.70, tv1), style="dashed")
    c.line((lu0, lv0 + (lv1 - lv0) * 0.32), (lu1, lv0 + (lv1 - lv0) * 0.32), style="dashed")
    c.line((lu0, lv0 + (lv1 - lv0) * 0.68), (lu1, lv0 + (lv1 - lv0) * 0.68), style="dashed")

    # Q3 (BL): Ribbed base -> Front 1 horiz line at base top; Top 2 vert + 1 horiz; Left 1 horiz at base top
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.03, 0.54, 0.24, 0.74)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.03, 0.76, 0.24, 0.96)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.24, 0.54, 0.44, 0.74)
    base_y = fv0 + (fv1 - fv0) * 0.72
    c.line((fu0 + (fu1 - fu0) * 0.36, base_y), (fu0 + (fu1 - fu0) * 0.64, base_y), style="thick")
    c.line((tu0 + (tu1 - tu0) * 0.36, tv0), (tu0 + (tu1 - tu0) * 0.36, tv1), style="thick")
    c.line((tu0 + (tu1 - tu0) * 0.64, tv0), (tu0 + (tu1 - tu0) * 0.64, tv1), style="thick")
    c.line((tu0 + (tu1 - tu0) * 0.36, tv0 + (tv1 - tv0) * 0.32), (tu0 + (tu1 - tu0) * 0.64, tv0 + (tv1 - tv0) * 0.32), style="thick")
    c.line((lu0, lv0 + (lv1 - lv0) * 0.72), (lu1, lv0 + (lv1 - lv0) * 0.72), style="thick")

    # Q4 (BR): Pocket with sloped left wall -> Front & Top view lines
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.53, 0.54, 0.74, 0.74)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.53, 0.76, 0.74, 0.96)
    p_floor = fv0 + (fv1 - fv0) * 0.42
    c.poly([
        (fu0 + (fu1 - fu0) * 0.24, fv0),
        (fu0 + (fu1 - fu0) * 0.42, p_floor),
        (fu0 + (fu1 - fu0) * 0.78, p_floor),
        (fu0 + (fu1 - fu0) * 0.78, fv0),
    ], closed=False, style="thick")
    back_y = tv0 + (tv1 - tv0) * 0.48
    c.line((tu0 + (tu1 - tu0) * 0.24, back_y), (tu0 + (tu1 - tu0) * 0.78, back_y), style="thick")
    c.line((tu0 + (tu1 - tu0) * 0.24, back_y), (tu0 + (tu1 - tu0) * 0.24, tv1), style="thick")
    c.line((tu0 + (tu1 - tu0) * 0.42, back_y), (tu0 + (tu1 - tu0) * 0.42, tv1), style="thick")
    c.line((tu0 + (tu1 - tu0) * 0.78, back_y), (tu0 + (tu1 - tu0) * 0.78, tv1), style="thick")


def _solve_p09(c: PageCanvas):
    """P09: 2-3 根据立体图绘制三视图 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): Sloped riser on base slab
    fx, fy, fw, fh = 0.06, 0.11, 0.14, 0.14
    c.poly([(fx, fy + fh), (fx + fw, fy + fh), (fx + fw, fy), (fx + fw * 0.68, fy), (fx + fw * 0.36, fy + fh * 0.62), (fx, fy + fh * 0.62)], closed=True)
    ty, td = 0.31, 0.11
    c.rect(fx, ty, fw, td)
    c.line((fx + fw * 0.36, ty), (fx + fw * 0.36, ty + td))
    c.line((fx + fw * 0.68, ty), (fx + fw * 0.68, ty + td))
    lx = 0.25
    c.rect(lx, fy, td * 0.85, fh)
    c.line((lx, fy + fh * 0.62), (lx + td * 0.85, fy + fh * 0.62))
    c.line((fx + fw, fy + fh * 0.62), (lx, fy + fh * 0.62), style="thin")

    # Q2 (TR): Front-left-top notched block
    fx, fy, fw, fh = 0.56, 0.11, 0.14, 0.14
    c.rect(fx, fy, fw, fh)
    c.poly([(fx, fy + fh * 0.52), (fx + fw * 0.52, fy + fh * 0.52), (fx + fw * 0.52, fy)], closed=False)
    ty, td = 0.31, 0.11
    c.rect(fx, ty, fw, td)
    c.poly([(fx, ty + td * 0.48), (fx + fw * 0.52, ty + td * 0.48), (fx + fw * 0.52, ty + td)], closed=False)
    lx = 0.75
    c.rect(lx, fy, td * 0.85, fh)
    c.poly([(lx + td * 0.40, fy), (lx + td * 0.40, fy + fh * 0.52), (lx + td * 0.85, fy + fh * 0.52)], closed=False)

    # Q3 (BL): Block with semicircular top trough
    fx, fy, fw, fh = 0.06, 0.58, 0.14, 0.14
    c.poly([(fx, fy), (fx + fw * 0.28, fy)], closed=False)
    c.poly([(fx + fw * 0.72, fy), (fx + fw, fy), (fx + fw, fy + fh), (fx, fy + fh), (fx, fy)], closed=False)
    c.arc((fx + fw * 0.5, fy), fw * 0.22, fw * 0.22 * (c.fw / c.fh), 180, 360)
    c.line((fx + fw * 0.5, fy - 0.02), (fx + fw * 0.5, fy + fh + 0.02), style="center")
    ty, td = 0.78, 0.11
    c.rect(fx, ty, fw, td)
    c.line((fx + fw * 0.28, ty), (fx + fw * 0.28, ty + td))
    c.line((fx + fw * 0.72, ty), (fx + fw * 0.72, ty + td))
    c.line((fx + fw * 0.5, ty - 0.015), (fx + fw * 0.5, ty + td + 0.015), style="center")
    lx = 0.25
    c.rect(lx, fy, td * 0.85, fh)
    c.line((lx, fy + fw * 0.22 * (c.fw / c.fh)), (lx + td * 0.85, fy + fw * 0.22 * (c.fw / c.fh)), style="dashed")

    # Q4 (BR): Trapezoid prism with central U-slot
    fx, fy, fw, fh = 0.56, 0.58, 0.15, 0.14
    c.poly([
        (fx, fy + fh), (fx + fw, fy + fh), (fx + fw * 0.82, fy), (fx + fw * 0.64, fy),
        (fx + fw * 0.64, fy + fh * 0.48), (fx + fw * 0.36, fy + fh * 0.48),
        (fx + fw * 0.36, fy), (fx + fw * 0.18, fy),
    ], closed=True)
    ty, td = 0.78, 0.11
    c.rect(fx, ty, fw, td)
    for frac in (0.18, 0.36, 0.64, 0.82):
        c.line((fx + fw * frac, ty), (fx + fw * frac, ty + td))
    lx = 0.76
    c.rect(lx, fy, td * 0.85, fh)
    c.line((lx, fy + fh * 0.48), (lx + td * 0.85, fy + fh * 0.48), style="dashed")


# ---------------------------------------------------------------------------
# 作业6: P10, P11 (点的投影)
# ---------------------------------------------------------------------------

def _solve_p10(c: PageCanvas):
    """P10: 2-4 绘制点的投影 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): Complete 3rd projection of A(a''), B(b), C(c') via thin projection lines
    ox, oy = 0.28, 0.26
    # A -> a''
    c.line((0.18, 0.16), (0.37, 0.16), style="thin")
    c.line((0.18, 0.35), (0.37, 0.35), style="thin")
    c.line((0.37, 0.35), (0.37, 0.16), style="thin")
    c.point_dot((0.37, 0.16), "a''")
    # B -> b
    c.line((0.23, 0.19), (0.23, 0.39), style="thin")
    c.line((0.40, 0.19), (0.40, 0.39), style="thin")
    c.line((0.40, 0.39), (0.23, 0.39), style="thin")
    c.point_dot((0.23, 0.39), "b")
    # C -> c'
    c.line((0.12, 0.32), (0.12, 0.11), style="thin")
    c.line((0.34, 0.11), (0.12, 0.11), style="thin")
    c.point_dot((0.12, 0.11), "c'")

    # Q2 (TR): Plot A(15,18,22), B(20,12,15), C(10,20,0), D(0,0,18) around axis origin
    ox2, oy2 = 0.80, 0.28
    mm_u, mm_v = 0.0042, 0.0056
    for name, x, y, z in [("a", 15, 18, 22), ("b", 20, 12, 15), ("c", 10, 20, 0), ("d", 0, 0, 18)]:
        p_v = (ox2 - x * mm_u, oy2 - z * mm_v)
        p_h = (ox2 - x * mm_u, oy2 + y * mm_v)
        p_w = (ox2 + y * mm_u, oy2 - z * mm_v)
        c.line(p_v, p_h, style="thin")
        c.line(p_v, p_w, style="thin")
        c.point_dot(p_v, f"{name}'")
        c.point_dot(p_h, name)
        c.point_dot(p_w, f"{name}''")

    # Q3 (BL): Label A, B, C on the 3 given views
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.56, 0.24, 0.74)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.76, 0.24, 0.94)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.25, 0.56, 0.42, 0.74)
    c.point_dot((fu0, fv0), "a'", -0.016, -0.01)
    c.point_dot((fu1, fv0 + (fv1 - fv0) * 0.45), "b'", 0.008, -0.005)
    c.point_dot((fu0 + (fu1 - fu0) * 0.52, fv0 + (fv1 - fv0) * 0.45), "c'", 0.006, -0.012)
    c.point_dot((tu0, tv0 + (tv1 - tv0) * 0.42), "a", -0.016, 0.0)
    c.point_dot((tu1, tv1), "b", 0.008, 0.005)
    c.point_dot((tu0 + (tu1 - tu0) * 0.52, tv0 + (tv1 - tv0) * 0.42), "c", 0.006, -0.01)
    c.point_dot((lu0 + (lu1 - lu0) * 0.42, lv0), "a''", 0.006, -0.012)
    c.point_dot((lu1, lv0 + (lv1 - lv0) * 0.45), "b''", 0.008, -0.005)
    c.point_dot((lu0 + (lu1 - lu0) * 0.42, lv0 + (lv1 - lv0) * 0.45), "c''", 0.006, -0.012)

    # Q4 (BR): Fill distance table (A, B, C, D -> H, V, W in mm)
    rows = [
        ("20", "18", "24"),
        ("15", "25", "10"),
        ("0", "6", "18"),
        ("0", "30", "0"),
    ]
    for r_idx, (vh, vv, vw) in enumerate(rows):
        vy = 0.785 + r_idx * 0.042
        c.handwrite(vh, (0.77, vy), size_px=40)
        c.handwrite(vv, (0.84, vy), size_px=40)
        c.handwrite(vw, (0.91, vy), size_px=40)


def _solve_p11(c: PageCanvas):
    """P11: 2-4 绘制点的投影 (Q5-Q8)."""
    c.fill_header()
    # Q5 (TL): 3rd projections + blanks
    ox, oy = 0.25, 0.24
    c.point_dot((ox + 0.06, oy), "a''")
    c.point_dot((ox - 0.08, oy), "b")
    c.point_dot((ox, oy), "c'(d'')", 0.008, -0.016)
    c.handwrite("H面", (0.12, 0.425), size_px=40)
    c.handwrite("V面", (0.34, 0.425), size_px=40)
    c.handwrite("Y轴", (0.12, 0.468), size_px=40)
    c.handwrite("X轴", (0.34, 0.468), size_px=40)

    # Q6 (TR): A(25,5,10), B(35,15,20), C(29,9,14)
    ox6, oy6 = 0.79, 0.26
    mm_u, mm_v = 0.0040, 0.0054
    for name, x, y, z in [("a", 25, 5, 10), ("b", 35, 15, 20), ("c", 29, 9, 14)]:
        pv = (ox6 - x * mm_u, oy6 - z * mm_v)
        ph = (ox6 - x * mm_u, oy6 + y * mm_v)
        pw = (ox6 + y * mm_u, oy6 - z * mm_v)
        c.line(pv, ph, style="thin")
        c.line(pv, pw, style="thin")
        c.point_dot(pv, f"{name}'")
        c.point_dot(ph, name)
        c.point_dot(pw, f"{name}''")

    # Q7 (BL): A(20,15,10), B(10,7,20), C(10,15,10) + relative positions
    ox7, oy7 = 0.25, 0.72
    for name, x, y, z in [("a", 20, 15, 10), ("b", 10, 7, 20), ("c", 10, 15, 10)]:
        pv = (ox7 - x * mm_u, oy7 - z * mm_v)
        ph = (ox7 - x * mm_u, oy7 + y * mm_v)
        pw = (ox7 + y * mm_u, oy7 - z * mm_v)
        c.line(pv, ph, style="thin")
        c.line(pv, pw, style="thin")
        c.point_dot(pv, f"{name}'")
        c.point_dot(ph, name)
        c.point_dot(pw, f"{name}''")
    c.handwrite("左、前、下", (0.14, 0.895), size_px=38)
    c.handwrite("后、上", (0.34, 0.895), size_px=38)
    c.handwrite("正右", (0.14, 0.940), size_px=38)

    # Q8 (BR): E -> e'', F = (Xe+15, Ye+10, Ze-12)
    ox8, oy8 = 0.78, 0.73
    ex, ey, ez = 14, 12, 20
    fx, fy, fz = ex + 15, ey + 10, ez - 12
    c.line((ox8 - ex * mm_u, oy8 - ez * mm_v), (ox8 + ey * mm_u, oy8 - ez * mm_v), style="thin")
    c.point_dot((ox8 + ey * mm_u, oy8 - ez * mm_v), "e''")
    fpv = (ox8 - fx * mm_u, oy8 - fz * mm_v)
    fph = (ox8 - fx * mm_u, oy8 + fy * mm_v)
    fpw = (ox8 + fy * mm_u, oy8 - fz * mm_v)
    c.line(fpv, fph, style="thin")
    c.line(fpv, fpw, style="thin")
    c.point_dot(fpv, "f'")
    c.point_dot(fph, "f")
    c.point_dot(fpw, "f''")


# ---------------------------------------------------------------------------
# 作业7: P12, P13, P14 (直线的投影)
# ---------------------------------------------------------------------------

def _solve_p12(c: PageCanvas):
    """P12: 2-5 绘制直线的投影 (Q1-Q4)."""
    c.fill_header()
    mm_u, mm_v = 0.0042, 0.0056
    # Q1 (TL): Line AB from A(22,12,6) to B(5,18,20)
    ox1, oy1 = 0.28, 0.26
    ax, ay, az = 22, 12, 6
    bx, by, bz = 5, 18, 20
    av, bv = (ox1 - ax * mm_u, oy1 - az * mm_v), (ox1 - bx * mm_u, oy1 - bz * mm_v)
    ah, bh = (ox1 - ax * mm_u, oy1 + ay * mm_v), (ox1 - bx * mm_u, oy1 + by * mm_v)
    aw, bw = (ox1 + ay * mm_u, oy1 - az * mm_v), (ox1 + by * mm_u, oy1 - bz * mm_v)
    for p1, p2 in ((av, bv), (ah, bh), (aw, bw)):
        c.line(p1, p2, style="thick")
    for p1, p2 in ((av, ah), (bv, bh), (av, aw), (bv, bw)):
        c.line(p1, p2, style="thin")
    c.point_dot(av, "a'")
    c.point_dot(bv, "b'")
    c.point_dot(ah, "a")
    c.point_dot(bh, "b")
    c.point_dot(aw, "a''")
    c.point_dot(bw, "b''")

    # Q2 (TR): Measure true lengths AB (水平线) and CD (正平线)
    c.handwrite("26mm", (0.64, 0.445), size_px=42)
    c.handwrite("24mm", (0.85, 0.445), size_px=42)

    # Q3 (BL): 正平线 AB at Y=16mm from V -> horizontal ab & vertical a''b''
    ox3, oy3 = 0.28, 0.72
    y16_v = oy3 + 16 * mm_v
    y16_u = ox3 + 16 * mm_u
    c.line((0.12, y16_v), (0.22, y16_v), style="thick")
    c.line((0.12, 0.62), (0.12, y16_v), style="thin")
    c.line((0.22, 0.68), (0.22, y16_v), style="thin")
    c.line((y16_u, 0.62), (y16_u, 0.68), style="thick")
    c.line((0.12, 0.62), (y16_u, 0.62), style="thin")
    c.line((0.22, 0.68), (y16_u, 0.68), style="thin")
    c.point_dot((0.12, y16_v), "a")
    c.point_dot((0.22, y16_v), "b")
    c.point_dot((y16_u, 0.62), "a''")
    c.point_dot((y16_u, 0.68), "b''")

    # Q4 (BR): Fill line spatial position table (AB=铅垂线 pre-filled)
    c.handwrite("侧垂线", (0.84, 0.795), size_px=40)
    c.handwrite("正平线", (0.84, 0.852), size_px=40)
    c.handwrite("正垂线", (0.84, 0.908), size_px=40)


def _solve_p13(c: PageCanvas):
    """P13: 2-5 Q5(1)-(6) 补第三面投影并判断直线类型 (2x3 grid)."""
    c.fill_header()
    items = [
        (0, 0, "一般位置直", "slanted_w"),
        (1, 0, "正平", "vert_w"),
        (2, 0, "铅垂", "dot_h"),
        (0, 1, "水平", "slanted_h"),
        (1, 1, "侧平", "slanted_w"),
        (2, 1, "侧垂", "dot_w"),
    ]
    for col, row, answer, mode in items:
        cu = col / 3.0
        cv = row * 0.5
        ox = cu + 0.175
        oy = cv + 0.22
        if mode == "slanted_w":
            c.line((ox + 0.03, oy - 0.10), (ox + 0.09, oy - 0.03), style="thick")
            c.line((ox - 0.08, oy - 0.10), (ox + 0.03, oy - 0.10), style="thin")
            c.line((ox - 0.03, oy - 0.03), (ox + 0.09, oy - 0.03), style="thin")
        elif mode == "vert_w":
            c.line((ox + 0.055, oy - 0.11), (ox + 0.055, oy - 0.03), style="thick")
            c.line((ox - 0.09, oy - 0.11), (ox + 0.055, oy - 0.11), style="thin")
            c.line((ox - 0.03, oy - 0.03), (ox + 0.055, oy - 0.03), style="thin")
        elif mode == "dot_h":
            c.line((ox - 0.07, oy - 0.04), (ox - 0.07, oy + 0.07), style="thin")
            c.point_dot((ox - 0.07, oy + 0.07), "e(f)")
        elif mode == "slanted_h":
            c.line((ox - 0.09, oy + 0.04), (ox - 0.03, oy + 0.11), style="thick")
            c.line((ox - 0.09, oy - 0.07), (ox - 0.09, oy + 0.04), style="thin")
            c.line((ox - 0.03, oy - 0.07), (ox - 0.03, oy + 0.11), style="thin")
        elif mode == "dot_w":
            c.line((ox - 0.03, oy - 0.06), (ox + 0.06, oy - 0.06), style="thin")
            c.point_dot((ox + 0.06, oy - 0.06), "m''(n'')")
        c.handwrite(answer, (cu + 0.13, cv + 0.445), size_px=38)


def _solve_p14(c: PageCanvas):
    """P14: 2-5 Q6(1)-(5) 直线相对位置, Q7(1)-(2) 点在线上, Q8 定比分割 AC:CB=3:2."""
    c.fill_header()
    q6_ans = ["平行", "交叉", "相交", "交叉", "交叉"]
    for i, ans in enumerate(q6_ans):
        c.handwrite(ans, (0.08 + i * 0.19, 0.455), size_px=42)

    # Q7(1)-(2)
    c.handwrite("不在", (0.125, 0.895), size_px=40)
    c.handwrite("在", (0.125, 0.942), size_px=40)
    c.handwrite("不在", (0.455, 0.920), size_px=40)

    # Q8 (bottom-right): divide a'b' in 3:2 using 5-step auxiliary ray + project c' -> c
    ax, ay = 0.72, 0.63
    bx, by = 0.90, 0.71
    # Auxiliary ray from a' downward-right
    rx, ry = 0.85, 0.75
    c.line((ax, ay), (rx, ry), style="thin")
    for k in range(1, 6):
        px = ax + (rx - ax) * k / 5.0
        py = ay + (ry - ay) * k / 5.0
        c.point_dot((px, py), str(k) if k in (3, 5) else "")
    # Connect step 5 -> b', parallel from step 3 -> c'
    c.line((rx, ry), (bx, by), style="thin")
    p3 = (ax + (rx - ax) * 0.6, ay + (ry - ay) * 0.6)
    cp = (ax + (bx - ax) * 0.6, ay + (by - ay) * 0.6)
    c.line(p3, cp, style="thin")
    c.point_dot(cp, "c'")
    # Project vertically down to ab
    ch = (cp[0], 0.85)
    c.line(cp, ch, style="thin")
    c.point_dot(ch, "c")


# ---------------------------------------------------------------------------
# 作业8: P15, P16, P17 (平面的投影)
# ---------------------------------------------------------------------------

def _solve_p15(c: PageCanvas):
    """P15: 2-6 Q1(1)-(6) 平面第三面投影及空间位置 (2x3 grid, rotated upright)."""
    c.fill_header()
    planes = [
        (0, 0, "铅垂面", "tri_v"),
        (1, 0, "侧垂面", "line_w"),
        (2, 0, "侧垂面", "poly_h"),
        (0, 1, "正平面", "hline_h"),
        (1, 1, "水平面", "hline_w"),
        (2, 1, "一般位置平面", "tri_w"),
    ]
    for col, row, label, mode in planes:
        cu = col / 3.0
        cv = row * 0.5
        ox = cu + 0.175
        oy = cv + 0.22
        if mode == "tri_v":
            c.poly([(ox - 0.10, oy - 0.03), (ox - 0.06, oy - 0.12), (ox - 0.02, oy - 0.05)], closed=True)
        elif mode == "line_w":
            c.line((ox + 0.03, oy - 0.11), (ox + 0.09, oy - 0.03), style="thick")
        elif mode == "poly_h":
            c.poly([
                (ox - 0.10, oy + 0.03), (ox - 0.03, oy + 0.03), (ox - 0.03, oy + 0.10),
                (ox - 0.055, oy + 0.10), (ox - 0.055, oy + 0.06), (ox - 0.075, oy + 0.06),
                (ox - 0.075, oy + 0.10), (ox - 0.10, oy + 0.10),
            ], closed=True)
        elif mode == "hline_h":
            c.line((ox - 0.11, oy + 0.065), (ox - 0.03, oy + 0.065), style="thick")
        elif mode == "hline_w":
            c.line((ox + 0.03, oy - 0.07), (ox + 0.10, oy - 0.07), style="thick")
        elif mode == "tri_w":
            c.poly([(ox + 0.03, oy - 0.04), (ox + 0.07, oy - 0.12), (ox + 0.10, oy - 0.06)], closed=True)
        c.handwrite(label, (cu + 0.12, cv + 0.445), size_px=38)


def _solve_p16(c: PageCanvas):
    """P16: 2-6 Q2-Q5 (rotated upright)."""
    c.fill_header()
    # Q2 (TL): Draw mn in H on triangle abc
    c.line((0.12, 0.22), (0.12, 0.34), style="thin")
    c.line((0.26, 0.17), (0.26, 0.39), style="thin")
    c.line((0.12, 0.34), (0.26, 0.39), style="thick")
    c.point_dot((0.12, 0.34), "m")
    c.point_dot((0.26, 0.39), "n")

    # Q3 (TR): Locate k in H and k'' in W via auxiliary line on ABC
    c.line((0.66, 0.16), (0.66, 0.35), style="thin")
    c.line((0.66, 0.16), (0.83, 0.16), style="thin")
    c.point_dot((0.66, 0.35), "k")
    c.point_dot((0.83, 0.16), "k''")

    # Q4 (BL): Table Q/R/S
    c.handwrite("侧平面", (0.37, 0.810), size_px=38)
    c.handwrite("侧垂面", (0.37, 0.865), size_px=38)
    c.handwrite("正平面", (0.37, 0.920), size_px=38)

    # Q5 (BR): Table B (侧平面) & C (正平面)
    c.handwrite("侧平面", (0.56, 0.855), size_px=32)
    c.handwrite("积聚成直线", (0.64, 0.855), size_px=28)
    c.handwrite("反映实形", (0.76, 0.855), size_px=28)
    c.handwrite("积聚成直线", (0.86, 0.855), size_px=28)
    c.handwrite("正平面", (0.56, 0.915), size_px=32)
    c.handwrite("反映实形", (0.64, 0.915), size_px=28)
    c.handwrite("积聚成直线", (0.76, 0.915), size_px=28)
    c.handwrite("积聚成直线", (0.86, 0.915), size_px=28)


def _solve_p17(c: PageCanvas):
    """P17: 2-6 Q6 (水平线EF+正平线MN), Q7 (AB on EFG), Q8 (ABC on DEFG), Q9 (ABCD)."""
    c.fill_header()
    # Q6 (TL)
    c.line((0.14, 0.19), (0.32, 0.19), style="thick")  # e'f' // OX
    c.line((0.14, 0.19), (0.14, 0.36), style="thin")
    c.line((0.32, 0.19), (0.32, 0.41), style="thin")
    c.line((0.14, 0.36), (0.32, 0.41), style="thick")  # ef
    c.line((0.16, 0.39), (0.34, 0.39), style="thick")  # mn // OX
    c.line((0.16, 0.39), (0.16, 0.15), style="thin")
    c.line((0.34, 0.39), (0.34, 0.22), style="thin")
    c.line((0.16, 0.15), (0.34, 0.22), style="thick")  # m'n'
    c.point_dot((0.14, 0.19), "e'")
    c.point_dot((0.32, 0.19), "f'")
    c.point_dot((0.16, 0.39), "m")
    c.point_dot((0.34, 0.39), "n")

    # Q7 (TR): ab in H
    c.line((0.66, 0.18), (0.66, 0.37), style="thin")
    c.line((0.80, 0.21), (0.80, 0.41), style="thin")
    c.line((0.66, 0.37), (0.80, 0.41), style="thick")
    c.point_dot((0.66, 0.37), "a")
    c.point_dot((0.80, 0.41), "b")

    # Q8 (BL): triangle abc in H
    c.poly([(0.16, 0.80), (0.28, 0.86), (0.33, 0.78)], closed=True)
    c.point_dot((0.16, 0.80), "a")
    c.point_dot((0.28, 0.86), "b")
    c.point_dot((0.33, 0.78), "c")

    # Q9 (BR): complete c' in V using diagonal intersection k
    c.line((0.68, 0.62), (0.84, 0.69), style="thin")
    c.line((0.84, 0.84), (0.84, 0.69), style="thin")
    c.poly([(0.75, 0.58), (0.84, 0.69), (0.68, 0.69)], closed=False)
    c.point_dot((0.84, 0.69), "c'")


# ---------------------------------------------------------------------------
# 作业9: P18, P19, P20, P21 (基本体三视图)
# ---------------------------------------------------------------------------

def _solve_p18(c: PageCanvas):
    """P18: 2-7 补绘平面体的三视图 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): Horizontal pentagonal prism L=28mm (given W) -> draw V & H
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.08, 0.46, 0.28)
    vw = 0.13
    c.rect(0.11, lv0, vw, lv1 - lv0)
    c.line((0.11, lv0 + (lv1 - lv0) * 0.38), (0.11 + vw, lv0 + (lv1 - lv0) * 0.38))
    c.rect(0.11, 0.32, vw, 0.11)
    c.line((0.11, 0.355), (0.11 + vw, 0.355))
    c.line((0.11, 0.395), (0.11 + vw, 0.395), style="dashed")

    # Q2 (TR): C-shaped right prism D=20mm (given V) -> draw H & W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.08, 0.74, 0.28)
    c.rect(fu0, 0.32, fu1 - fu0, 0.10)
    c.line((fu0 + (fu1 - fu0) * 0.42, 0.32), (fu0 + (fu1 - fu0) * 0.42, 0.42), style="dashed")
    c.rect(0.80, fv0, 0.09, fv1 - fv0)
    c.line((0.80, fv0 + (fv1 - fv0) * 0.32), (0.89, fv0 + (fv1 - fv0) * 0.32), style="dashed")
    c.line((0.80, fv0 + (fv1 - fv0) * 0.68), (0.89, fv0 + (fv1 - fv0) * 0.68), style="dashed")

    # Q3 (BL): Frustum + triangular prism H=20mm (given H) -> draw V & W
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.74, 0.27, 0.94)
    tw = tu1 - tu0
    c.poly([(tu0, 0.69), (tu0 + tw * 0.65, 0.69), (tu0 + tw * 0.52, 0.57), (tu0 + tw * 0.14, 0.57)], closed=True)
    c.rect(tu0 + tw * 0.65, 0.57, tw * 0.35, 0.12)
    c.poly([(0.32, 0.69), (0.43, 0.69), (0.41, 0.57), (0.34, 0.57)], closed=True)
    c.line((0.32, 0.57), (0.43, 0.57), style="dashed")

    # Q4 (BR): Square pyramid H=20mm + triangular prism H=15mm (given H) -> draw V & W
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.74, 0.77, 0.94)
    tw = tu1 - tu0
    c.poly([(tu0, 0.69), (tu0 + tw * 0.45, 0.69), (tu0 + tw * 0.22, 0.60)], closed=True)
    c.poly([(tu0 + tw * 0.45, 0.69), (tu1, 0.69), (tu0 + tw * 0.72, 0.56)], closed=True)
    c.line((tu0 + tw * 0.72, 0.56), (tu0 + tw * 0.72, 0.69))
    c.poly([(0.81, 0.69), (0.92, 0.69), (0.865, 0.56)], closed=True)
    c.rect(0.81, 0.60, 0.11, 0.09)


def _solve_p19(c: PageCanvas):
    """P19: 2-8 补绘平面体的第三面投影 (2x3 grid, Q1-Q6)."""
    c.fill_header()
    # Q1 (0,0): W = rectangle with vertical step line
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.03, 0.07, 0.19, 0.26)
    c.rect(0.22, fv0, 0.08, fv1 - fv0)
    c.line((0.26, fv0), (0.26, fv1))
    # Q2 (1,0): W = right trapezoid
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.36, 0.07, 0.52, 0.26)
    c.poly([(0.55, fv1), (0.63, fv1), (0.60, fv0), (0.55, fv0)], closed=True)
    # Q3 (2,0): W = isosceles triangle
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.69, 0.07, 0.84, 0.26)
    c.poly([(0.86, fv1), (0.95, fv1), (0.905, fv0)], closed=True)
    # Q4 (0,1): H = rectangle with step lines
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.03, 0.55, 0.19, 0.73)
    c.rect(fu0, 0.78, fu1 - fu0, 0.11)
    c.line((fu0 + (fu1 - fu0) * 0.45, 0.78), (fu0 + (fu1 - fu0) * 0.45, 0.89))
    c.line((fu0 + (fu1 - fu0) * 0.65, 0.78), (fu0 + (fu1 - fu0) * 0.65, 0.89), style="dashed")
    # Q5 (1,1): H = rectangle with hidden neck lines
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.36, 0.55, 0.52, 0.73)
    c.rect(fu0, 0.78, fu1 - fu0, 0.11)
    c.line((fu0 + (fu1 - fu0) * 0.25, 0.78), (fu0 + (fu1 - fu0) * 0.25, 0.89), style="dashed")
    c.line((fu0 + (fu1 - fu0) * 0.75, 0.78), (fu0 + (fu1 - fu0) * 0.75, 0.89), style="dashed")
    # Q6 (2,1): W = hexagonal pyramid triangle with 2 symmetric internal visible edges
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.69, 0.55, 0.84, 0.73)
    c.poly([(0.86, fv1), (0.95, fv1), (0.905, fv0)], closed=True)
    c.line((0.905, fv0), (0.885, fv1))
    c.line((0.905, fv0), (0.925, fv1))


def _solve_p20(c: PageCanvas):
    """P20: 2-9 补绘曲面体的三视图 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): Cone H=20mm -> V & W triangles
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.06, 0.28, 0.25, 0.46)
    cx = (tu0 + tu1) / 2
    c.poly([(tu0, 0.23), (tu1, 0.23), (cx, 0.10)], closed=True)
    c.line((cx, 0.08), (cx, 0.25), style="center")
    c.poly([(0.30, 0.23), (0.30 + (tu1 - tu0), 0.23), (0.30 + (tu1 - tu0) / 2, 0.10)], closed=True)
    c.line((0.30 + (tu1 - tu0) / 2, 0.08), (0.30 + (tu1 - tu0) / 2, 0.25), style="center")

    # Q2 (TR): Horizontal hollow cylinder L=20mm (given W) -> draw V & H
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.76, 0.08, 0.94, 0.26)
    lh = lv1 - lv0
    c.rect(0.57, lv0, 0.12, lh)
    c.line((0.57, lv0 + lh * 0.25), (0.69, lv0 + lh * 0.25), style="dashed")
    c.line((0.57, lv0 + lh * 0.75), (0.69, lv0 + lh * 0.75), style="dashed")
    c.line((0.55, (lv0 + lv1) / 2), (0.71, (lv0 + lv1) / 2), style="center")
    c.rect(0.57, 0.31, 0.12, 0.12)
    c.line((0.57, 0.34), (0.69, 0.34), style="dashed")
    c.line((0.57, 0.40), (0.69, 0.40), style="dashed")

    # Q3 (BL): Cone frustum axis // Y, L=20mm (given V) -> draw H & W trapezoids
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.06, 0.56, 0.25, 0.74)
    fw = fu1 - fu0
    c.poly([(fu0, 0.79), (fu1, 0.79), (fu1 - fw * 0.2, 0.91), (fu0 + fw * 0.2, 0.91)], closed=True)
    c.poly([(0.31, fv0), (0.31, fv1), (0.41, fv1 - (fv1 - fv0) * 0.2), (0.41, fv0 + (fv1 - fv0) * 0.2)], closed=True)

    # Q4 (BR): Hemisphere + cylinder -> draw W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.56, 0.56, 0.74, 0.74)
    fh = fv1 - fv0
    cy = (fv0 + fv1) / 2
    c.arc((0.83, cy), fh * 0.5 * (c.fh / c.fw), fh * 0.5, 90, 270)
    c.line((0.83, fv0), (0.83, fv1))
    c.rect(0.83, cy - fh * 0.28, 0.08, fh * 0.56)
    c.line((0.77, cy), (0.93, cy), style="center")


def _solve_p21(c: PageCanvas):
    """P21: 2-10 补绘曲面体的第三面投影 (2x3 grid, Q1-Q6)."""
    c.fill_header()
    # Q1 (0,0): H = horizontal frustum trapezoid
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.03, 0.08, 0.19, 0.26)
    c.poly([(fu0, 0.34), (fu1, 0.31), (fu1, 0.43), (fu0, 0.40)], closed=True)
    c.line((fu0 - 0.01, 0.37), (fu1 + 0.01, 0.37), style="center")
    # Q2 (1,0): H = full circle
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.36, 0.08, 0.52, 0.26)
    r = (fu1 - fu0) / 2
    c.circle(((fu0 + fu1) / 2, 0.37), r)
    # Q3 (2,0): W = right triangle
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.69, 0.08, 0.83, 0.26)
    c.poly([(0.86, fv1), (0.94, fv1), (0.86, fv0)], closed=True)
    # Q4 (0,1): W = frustum on short cylinder
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.03, 0.56, 0.18, 0.74)
    w, h = fu1 - fu0, fv1 - fv0
    c.poly([(0.21, fv1), (0.21 + w, fv1), (0.21 + w, fv1 - h * 0.28), (0.21 + w * 0.72, fv0), (0.21 + w * 0.28, fv0), (0.21, fv1 - h * 0.28)], closed=True)
    c.line((0.21, fv1 - h * 0.28), (0.21 + w, fv1 - h * 0.28))
    # Q5 (1,1): W = hemisphere on frustum
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.36, 0.56, 0.51, 0.74)
    w, h = fu1 - fu0, fv1 - fv0
    c.poly([(0.54, fv1), (0.54 + w, fv1), (0.54 + w * 0.78, fv0 + h * 0.42), (0.54 + w * 0.22, fv0 + h * 0.42)], closed=True)
    c.arc((0.54 + w * 0.5, fv0 + h * 0.42), w * 0.28, h * 0.42, 0, 180)
    # Q6 (2,1): W = dome-topped cylinder on wider cylindrical base
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.69, 0.56, 0.83, 0.74)
    w, h = fu1 - fu0, fv1 - fv0
    c.rect(0.86, fv1 - h * 0.30, w, h * 0.30)
    c.poly([(0.86 + w * 0.22, fv1 - h * 0.30), (0.86 + w * 0.22, fv0 + h * 0.32)], closed=False)
    c.poly([(0.86 + w * 0.78, fv1 - h * 0.30), (0.86 + w * 0.78, fv0 + h * 0.32)], closed=False)
    c.arc((0.86 + w * 0.5, fv0 + h * 0.32), w * 0.28, h * 0.32, 0, 180)


# ---------------------------------------------------------------------------
# 作业10: P22, P23 (立体表面上点的投影)
# ---------------------------------------------------------------------------

def _solve_p22(c: PageCanvas):
    """P22: 2-11 平面体第三面投影 + 表面取点 (Q1-Q4)."""
    c.fill_header()
    cells = [
        (0.04, 0.06, 0.26, 0.26, 0.30, "rect_trap", [("a'", 0.10, 0.15), ("b'", 0.17, 0.08), ("a''", 0.33, 0.15), ("b''", 0.36, 0.08), ("c", 0.19, 0.42), ("c''", 0.39, 0.19)]),
        (0.54, 0.06, 0.74, 0.26, 0.79, "hex_w", [("a", 0.56, 0.38), ("b", 0.61, 0.42), ("(c)", 0.69, 0.33), ("d'", 0.65, 0.09), ("a''", 0.83, 0.16), ("b''", 0.86, 0.19), ("c''", 0.80, 0.14), ("d''", 0.84, 0.09)]),
        (0.04, 0.55, 0.25, 0.74, 0.30, "pyr_w", [("a", 0.15, 0.86), ("b", 0.23, 0.82), ("c'", 0.11, 0.66), ("d'", 0.15, 0.63), ("a''", 0.36, 0.66), ("b''", 0.34, 0.69), ("c''", 0.35, 0.66), ("d''", 0.32, 0.63)]),
        (0.54, 0.55, 0.74, 0.74, 0.79, "frust_w", [("a", 0.64, 0.87), ("b", 0.69, 0.79), ("c'", 0.60, 0.66), ("a''", 0.87, 0.65), ("b''", 0.82, 0.64), ("c''", 0.85, 0.66)]),
    ]
    for u0, v0, u1, v1, lx, shape, pts in cells:
        fu0, fv0, fu1, fv1 = c.ink_bbox(u0, v0, u1, v1)
        h = fv1 - fv0
        if shape == "rect_trap":
            c.rect(lx, fv0, 0.11, h)
        elif shape == "hex_w":
            c.rect(lx, fv0, 0.10, h)
            c.line((lx + 0.05, fv0), (lx + 0.05, fv1))
        elif shape == "pyr_w":
            c.poly([(lx, fv1), (lx + 0.11, fv1), (lx + 0.055, fv0)], closed=True)
            c.line((lx + 0.055, fv0), (lx + 0.035, fv1))
            c.line((lx + 0.055, fv0), (lx + 0.08, fv1))
        elif shape == "frust_w":
            c.poly([(lx, fv1), (lx + 0.11, fv1), (lx + 0.085, fv0), (lx + 0.025, fv0)], closed=True)
            c.line((lx + 0.055, fv0), (lx + 0.055, fv1))
        for lbl, pu, pv in pts:
            c.point_dot((pu, pv), lbl)


def _solve_p23(c: PageCanvas):
    """P23: 2-12 曲面体第三面投影 + 表面取点 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): Vertical cylinder -> W rectangle + points
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.07, 0.25, 0.26)
    c.rect(0.30, fv0, 0.11, fv1 - fv0)
    c.line((0.355, fv0 - 0.015), (0.355, fv1 + 0.015), style="center")
    for lbl, pu, pv in [("a", 0.11, 0.41), ("b", 0.15, 0.43), ("c", 0.23, 0.37), ("d'", 0.17, fv1), ("a''", 0.39, 0.14), ("b''", 0.41, 0.18), ("(c'')", 0.355, 0.21), ("d''", 0.37, fv1)]:
        c.point_dot((pu, pv), lbl)

    # Q2 (TR): Quarter frustum -> V trapezoid + points
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.76, 0.07, 0.94, 0.26)
    c.poly([(0.56, lv1), (0.71, lv1), (0.71, lv0), (0.56, lv0 + (lv1 - lv0) * 0.42)], closed=True)
    for lbl, pu, pv in [("a'", 0.62, lv1), ("b'", 0.65, lv0 + (lv1 - lv0) * 0.36), ("c'", 0.71, lv0 + (lv1 - lv0) * 0.55), ("c", 0.71, 0.36), ("a''", lu1, lv1), ("b''", lu0 + (lu1 - lu0) * 0.48, lv0 + (lv1 - lv0) * 0.36)]:
        c.point_dot((pu, pv), lbl)

    # Q3 (BL): Horizontal cone -> H triangle + points
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.56, 0.26, 0.74)
    c.poly([(fu0, 0.84), (fu1, 0.78), (fu1, 0.90)], closed=True)
    c.line((fu0 - 0.015, 0.84), (fu1 + 0.015, 0.84), style="center")
    for lbl, pu, pv in [("a", 0.15, 0.84), ("b", 0.18, 0.87), ("c'", 0.20, 0.63), ("c", 0.20, 0.86), ("a''", 0.36, fv1), ("b''", 0.38, 0.62)]:
        c.point_dot((pu, pv), lbl)

    # Q4 (BR): Hemisphere -> W semicircle + points
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.56, 0.75, 0.74)
    r = (fu1 - fu0) / 2
    c.line((0.79, fv1), (0.79 + 2 * r, fv1))
    c.arc((0.79 + r, fv1), r, fv1 - fv0, 0, 180)
    c.line((0.79 + r, fv0 - 0.015), (0.79 + r, fv1 + 0.015), style="center")
    for lbl, pu, pv in [("a", 0.58, 0.84), ("b'", 0.61, 0.64), ("c'", 0.69, 0.67), ("a''", 0.79 + r, 0.64), ("b''", 0.79 + r * 1.45, 0.64), ("c''", 0.79 + r * 0.55, 0.67)]:
        c.point_dot((pu, pv), lbl)


# ---------------------------------------------------------------------------
# 作业11: P24, P25 (平面体表面交线)
# ---------------------------------------------------------------------------

def _solve_p24(c: PageCanvas):
    """P24: 2-13 平面体表面交线 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): Truncated rotated square pyramid -> cut quad in H + W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.07, 0.24, 0.26)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.29, 0.24, 0.46)
    cx, cy = (tu0 + tu1) / 2, (tv0 + tv1) / 2
    c.poly([(cx - 0.035, cy), (cx, cy - 0.03), (cx + 0.045, cy), (cx, cy + 0.03)], closed=True)
    c.poly([(0.30, fv1), (0.42, fv1), (0.38, fv0 + 0.04), (0.34, fv0 + 0.04)], closed=True)
    c.line((0.36, fv0 + 0.04), (0.36, fv1))

    # Q2 (TR): Triangular prism with oblique + vertical step cut -> H & W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.07, 0.74, 0.26)
    c.poly([(0.80, fv1), (0.91, fv1), (0.91, fv0 + 0.05), (0.85, fv0), (0.80, fv0 + 0.08)], closed=True)
    c.line((0.85, fv0), (0.85, fv1))

    # Q3 (BL): Sloped block with trapezoidal top V-trough -> H
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.56, 0.25, 0.74)
    fw = fu1 - fu0
    c.rect(fu0, 0.78, fw, 0.13)
    for frac in (0.18, 0.36, 0.64, 0.82):
        y = 0.78 + 0.13 * frac
        x_start = fu0 + fw * (0.28 if frac in (0.36, 0.64) else 0.14)
        c.line((x_start, y), (fu1, y))
    c.line((fu0 + fw * 0.14, 0.78 + 0.13 * 0.18), (fu0 + fw * 0.28, 0.78 + 0.13 * 0.36))
    c.line((fu0 + fw * 0.14, 0.78 + 0.13 * 0.82), (fu0 + fw * 0.28, 0.78 + 0.13 * 0.64))
    c.line((fu0 + fw * 0.28, 0.78 + 0.13 * 0.36), (fu0 + fw * 0.28, 0.78 + 0.13 * 0.64))

    # Q4 (BR): Obliquely cut I-beam -> H
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.56, 0.75, 0.74)
    fw = fu1 - fu0
    c.rect(fu0, 0.78, fw, 0.13)
    c.line((fu0 + fw * 0.32, 0.78), (fu0 + fw * 0.32, 0.91))
    c.line((fu0 + fw * 0.12, 0.82), (fu0 + fw * 0.32, 0.82))
    c.line((fu0 + fw * 0.12, 0.87), (fu0 + fw * 0.32, 0.87))
    c.line((fu0 + fw * 0.32, 0.82), (fu1, 0.82), style="dashed")
    c.line((fu0 + fw * 0.32, 0.87), (fu1, 0.87), style="dashed")


def _solve_p25(c: PageCanvas):
    """P25: 2-13 平面体表面交线 (Q5-Q8)."""
    c.fill_header()
    # Q5 (TL): Triangular prism with U-notch -> W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.07, 0.24, 0.26)
    h = fv1 - fv0
    c.poly([(0.30, fv1), (0.41, fv1), (0.41, fv0 + h * 0.42), (0.35, fv0 + h * 0.42), (0.35, fv0), (0.30, fv0)], closed=True)
    # Q6 (TR): Triangular pyramid with cutout -> H + W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.07, 0.74, 0.26)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.29, 0.74, 0.46)
    c.poly([(tu0 + 0.04, tv0 + 0.06), (tu0 + 0.10, tv0 + 0.04), (tu0 + 0.12, tv0 + 0.10), (tu0 + 0.06, tv0 + 0.12)], closed=True)
    c.poly([(0.80, fv1), (0.91, fv1), (0.855, fv0)], closed=True)
    c.line((0.83, fv0 + 0.07), (0.88, fv0 + 0.07))
    # Q7 (BL): Frustum with U-notch -> H + W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.56, 0.25, 0.74)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.77, 0.25, 0.94)
    c.line((tu0 + 0.06, tv0 + 0.02), (tu0 + 0.06, tv1 - 0.02))
    c.line((tu1 - 0.06, tv0 + 0.02), (tu1 - 0.06, tv1 - 0.02))
    c.poly([(0.30, fv1), (0.42, fv1), (0.39, fv0), (0.33, fv0)], closed=True)
    c.line((0.315, fv0 + 0.07), (0.405, fv0 + 0.07), style="dashed")
    # Q8 (BR): Pyramid with triangular through-hole -> H + W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.56, 0.74, 0.74)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.77, 0.74, 0.94)
    cx, cy = (tu0 + tu1) / 2, (tv0 + tv1) / 2
    c.poly([(cx - 0.03, cy + 0.03), (cx + 0.03, cy + 0.03), (cx + 0.02, cy - 0.02), (cx - 0.02, cy - 0.02)], closed=True)
    c.poly([(0.80, fv1), (0.91, fv1), (0.855, fv0)], closed=True)
    c.poly([(0.83, fv1 - 0.05), (0.88, fv1 - 0.05), (0.855, fv0 + 0.07)], closed=True)


# ---------------------------------------------------------------------------
# 作业12: P26, P27 (曲面体表面交线)
# ---------------------------------------------------------------------------

def _solve_p26(c: PageCanvas):
    """P26: 2-14 圆柱截交线 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): Stepped horizontal cylinder -> H stepped rect + 2 chords in W
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.07, 0.44, 0.26)
    c.line((lu0 + 0.02, lv0 + (lv1 - lv0) * 0.26), (lu1 - 0.02, lv0 + (lv1 - lv0) * 0.26))
    c.line((lu0 + 0.02, lv0 + (lv1 - lv0) * 0.74), (lu1 - 0.02, lv0 + (lv1 - lv0) * 0.74))
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.29, 0.25, 0.46)
    c.rect(tu0, tv0, tu1 - tu0, tv1 - tv0)
    c.line((tu0 + (tu1 - tu0) * 0.40, tv0 + 0.02), (tu0 + (tu1 - tu0) * 0.40, tv1 - 0.02))
    c.line((tu0, tv0 + 0.02), (tu0 + (tu1 - tu0) * 0.40, tv0 + 0.02))
    c.line((tu0, tv1 - 0.02), (tu0 + (tu1 - tu0) * 0.40, tv1 - 0.02))

    # Q2 (TR): Obliquely truncated vertical cylinder -> W elliptical curve
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.78, 0.07, 0.94, 0.26)
    cx = (lu0 + lu1) / 2
    rx = (lu1 - lu0) / 2
    pts = [(cx + rx * math.cos(math.radians(a)), lv0 + 0.02 + (lv1 - lv0 - 0.05) * (0.5 + 0.5 * math.sin(math.radians(a)))) for a in range(-90, 91, 10)]
    c.line((lu0, lv1), (lu1, lv1))
    c.line((lu0, lv1), (lu0, lv0 + 0.05))
    c.line((lu1, lv1), (lu1, lv0 + 0.05))
    c.arc((cx, lv0 + (lv1 - lv0) * 0.42), rx, (lv1 - lv0) * 0.36, 0, 180)
    c.arc((cx, lv0 + (lv1 - lv0) * 0.42), rx, (lv1 - lv0) * 0.36, 180, 360)

    # Q3 (BL): Cylinder with vertical step + inclined cut -> H chord + W ellipse+step
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.77, 0.24, 0.94)
    c.line((tu0 + (tu1 - tu0) * 0.74, tv0 + 0.02), (tu0 + (tu1 - tu0) * 0.74, tv1 - 0.02))
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.56, 0.44, 0.74)
    cx, rx = (lu0 + lu1) / 2, (lu1 - lu0) / 2
    c.line((lu0, lv1), (lu1, lv1))
    c.line((lu0, lv1), (lu0, lv0 + 0.06))
    c.line((lu1, lv1), (lu1, lv0 + 0.06))
    c.poly([(cx - rx * 0.65, lv0 + 0.06), (cx - rx * 0.65, lv0), (cx + rx * 0.65, lv0), (cx + rx * 0.65, lv0 + 0.06)], closed=False)
    c.arc((cx, lv0 + 0.06), rx, (lv1 - lv0) * 0.28, 180, 360)

    # Q4 (BR): Cylinder with right-triangular through-hole -> W hidden/solid ellipse
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.78, 0.56, 0.94, 0.74)
    cx, rx = (lu0 + lu1) / 2, (lu1 - lu0) / 2
    c.rect(lu0, lv0, lu1 - lu0, lv1 - lv0)
    c.line((lu0, lv0 + (lv1 - lv0) * 0.68), (lu1, lv0 + (lv1 - lv0) * 0.68), style="dashed")
    c.arc((cx, lv0 + (lv1 - lv0) * 0.68), rx * 0.85, (lv1 - lv0) * 0.40, 0, 180, style="dashed")


def _solve_p27(c: PageCanvas):
    """P27: 2-14 圆锥与球截交线 (Q5-Q8)."""
    c.fill_header()
    # Q5 (TL): Obliquely truncated horizontal cone -> H & W ellipses
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.29, 0.25, 0.46)
    c.arc(((tu0 + tu1) * 0.48, (tv0 + tv1) / 2), (tu1 - tu0) * 0.26, (tv1 - tv0) * 0.36, 0, 360)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.07, 0.44, 0.26)
    c.arc(((lu0 + lu1) / 2, (lv0 + lv1) / 2), (lu1 - lu0) * 0.34, (lv1 - lv0) * 0.38, 0, 360)

    # Q6 (TR): Cone with parabola + hyperbola + arc -> H & W
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.29, 0.74, 0.46)
    cx, cy = (tu0 + tu1) / 2, (tv0 + tv1) / 2
    c.curve([(cx - 0.04, cy - 0.05), (cx + 0.02, cy), (cx - 0.04, cy + 0.05)])
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.78, 0.07, 0.94, 0.26)
    lx = (lu0 + lu1) / 2
    c.poly([(lu0, lv1), (lu1, lv1), (lx + 0.02, lv0 + 0.04), (lx - 0.02, lv0 + 0.04)], closed=True)
    c.curve([(lx - 0.04, lv1 - 0.03), (lx, lv0 + 0.08), (lx + 0.04, lv1 - 0.03)])

    # Q7 (BL): Obliquely truncated sphere -> H & W ellipses
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.77, 0.24, 0.94)
    c.arc(((tu0 + tu1) * 0.44, (tv0 + tv1) / 2), (tu1 - tu0) * 0.24, (tv1 - tv0) * 0.36, 0, 360)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.56, 0.44, 0.74)
    c.arc(((lu0 + lu1) / 2, (lv0 + lv1) * 0.44), (lu1 - lu0) * 0.36, (lv1 - lv0) * 0.24, 0, 360)

    # Q8 (BR): Hemisphere with rectangular U-notch -> H chords+arcs & W notch+arcs
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.77, 0.74, 0.94)
    cx, cy = (tu0 + tu1) / 2, (tv0 + tv1) / 2
    rx, ry = (tu1 - tu0) * 0.36, (tv1 - tv0) * 0.36
    c.line((cx - 0.028, cy - ry * 0.9), (cx - 0.028, cy + ry * 0.9))
    c.line((cx + 0.028, cy - ry * 0.9), (cx + 0.028, cy + ry * 0.9))
    c.arc((cx, cy), rx * 0.75, ry * 0.75, 45, 135)
    c.arc((cx, cy), rx * 0.75, ry * 0.75, 225, 315)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.78, 0.56, 0.94, 0.74)
    lx = (lu0 + lu1) / 2
    c.arc((lx, lv1), (lu1 - lu0) * 0.42, (lv1 - lv0) * 0.78, 0, 180)
    c.line((lu0 + 0.02, lv0 + (lv1 - lv0) * 0.42), (lu1 - 0.02, lv0 + (lv1 - lv0) * 0.42))


# ---------------------------------------------------------------------------
# 作业13: P32 (第8题), P34, P35
# ---------------------------------------------------------------------------

def _solve_p32(c: PageCanvas):
    """P32: 3-1 第8题 根据轴测图绘制三视图 (BR cell)."""
    c.fill_header()
    # Draw crisp complete 3 views (V, H, W) of Q8 in bottom-right cell's blank left area
    # Front view (u: 0.54..0.68, v: 0.56..0.72)
    fx, fy, fw, fh = 0.54, 0.56, 0.13, 0.15
    # Base with bottom notch + upper arch with concentric U-opening
    c.poly([
        (fx, fy + fh), (fx + fw * 0.25, fy + fh), (fx + fw * 0.25, fy + fh * 0.84),
        (fx + fw * 0.75, fy + fh * 0.84), (fx + fw * 0.75, fy + fh), (fx + fw, fy + fh),
        (fx + fw, fy + fh * 0.42), (fx + fw * 0.82, fy + fh * 0.42),
    ], closed=False)
    c.poly([(fx, fy + fh), (fx, fy + fh * 0.42), (fx + fw * 0.18, fy + fh * 0.42)], closed=False)
    c.arc((fx + fw * 0.5, fy + fh * 0.42), fw * 0.32, fh * 0.42, 0, 180)
    c.arc((fx + fw * 0.5, fy + fh * 0.42), fw * 0.18, fh * 0.24, 0, 180)
    c.line((fx + fw * 0.32, fy + fh * 0.42), (fx + fw * 0.32, fy + fh * 0.84))
    c.line((fx + fw * 0.68, fy + fh * 0.42), (fx + fw * 0.68, fy + fh * 0.84))
    c.line((fx + fw * 0.5, fy - 0.015), (fx + fw * 0.5, fy + fh + 0.015), style="center")

    # Top view below Front view (u: 0.54..0.67, v: 0.77..0.90)
    ty, td = 0.77, 0.12
    c.rect(fx, ty, fw, td)
    c.line((fx, ty + td * 0.32), (fx + fw, ty + td * 0.32))
    c.line((fx + fw * 0.32, ty + td * 0.32), (fx + fw * 0.32, ty + td))
    c.line((fx + fw * 0.68, ty + td * 0.32), (fx + fw * 0.68, ty + td))
    c.line((fx + fw * 0.25, ty), (fx + fw * 0.25, ty + td), style="dashed")
    c.line((fx + fw * 0.75, ty), (fx + fw * 0.75, ty + td), style="dashed")

    # Left view to right of Front view (u: 0.71..0.81, v: 0.56..0.71)
    lx, lw = 0.71, 0.095
    c.poly([
        (lx, fy + fh), (lx + lw, fy + fh), (lx + lw, fy + fh * 0.42),
        (lx + lw * 0.32, fy + fh * 0.42), (lx + lw * 0.32, fy), (lx, fy),
    ], closed=True)
    c.line((lx, fy + fh * 0.84), (lx + lw, fy + fh * 0.84), style="dashed")
    c.line((lx, fy + fh * 0.18), (lx + lw * 0.32, fy + fh * 0.18), style="dashed")
    _draw_45_miter(c, lx - 0.02, ty - 0.02, 0.15)


def _solve_p34(c: PageCanvas):
    """P34: 3-3 补绘三视图 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): Draw H below V (mirror of P24 Q3)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.07, 0.25, 0.26)
    fw = fu1 - fu0
    c.rect(fu0, 0.31, fw, 0.13)
    for frac in (0.20, 0.36, 0.64, 0.80):
        y = 0.31 + 0.13 * frac
        x_end = fu1 - fw * (0.26 if frac in (0.36, 0.64) else 0.12)
        c.line((fu0, y), (x_end, y))
    c.line((fu1 - fw * 0.12, 0.31 + 0.13 * 0.20), (fu1 - fw * 0.26, 0.31 + 0.13 * 0.36))
    c.line((fu1 - fw * 0.12, 0.31 + 0.13 * 0.80), (fu1 - fw * 0.26, 0.31 + 0.13 * 0.64))
    c.line((fu1 - fw * 0.26, 0.31 + 0.13 * 0.36), (fu1 - fw * 0.26, 0.31 + 0.13 * 0.64))

    # Q2 (TR): Draw H below V (inverted-T bracket with sloped rib)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.07, 0.75, 0.26)
    fw = fu1 - fu0
    c.rect(fu0, 0.31, fw, 0.12)
    c.line((fu0, 0.35), (fu1, 0.35))
    c.line((fu0, 0.39), (fu1, 0.39))
    c.line((fu0 + fw * 0.78, 0.35), (fu0 + fw * 0.78, 0.39))

    # Q3 (BL): Draw W right of V (beveled block with chamfered left corners)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.56, 0.25, 0.74)
    h = fv1 - fv0
    c.rect(0.30, fv0, 0.11, h)
    c.line((0.30, fv0 + h * 0.38), (0.41, fv0 + h * 0.38))
    c.line((0.325, fv0 + h * 0.38), (0.325, fv1))
    c.line((0.385, fv0 + h * 0.38), (0.385, fv1))

    # Q4 (BR): Draw H below V (ribbed bracket)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.56, 0.75, 0.74)
    fw = fu1 - fu0
    c.rect(fu0, 0.78, fw, 0.12)
    c.line((fu0 + fw * 0.48, 0.78), (fu0 + fw * 0.48, 0.90))
    c.line((fu0 + fw * 0.62, 0.78), (fu0 + fw * 0.62, 0.90))
    c.rect(fu0 + fw * 0.10, 0.82, fw * 0.38, 0.04)
    c.rect(fu0 + fw * 0.62, 0.82, fw * 0.28, 0.04)


def _solve_p35(c: PageCanvas):
    """P35: 3-3 补绘三视图 (Q5-Q8, all draw W to right of V)."""
    c.fill_header()
    # Q5 (TL)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.07, 0.25, 0.26)
    h = fv1 - fv0
    c.rect(0.30, fv0, 0.035, h)
    c.poly([(0.335, fv0 + h * 0.22), (0.41, fv0 + h * 0.35), (0.41, fv0 + h * 0.78), (0.335, fv0 + h * 0.65)], closed=True)
    # Q6 (TR)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.07, 0.75, 0.26)
    h = fv1 - fv0
    c.rect(0.80, fv1 - h * 0.28, 0.11, h * 0.28)
    c.poly([(0.825, fv1 - h * 0.28), (0.885, fv1 - h * 0.28), (0.875, fv0), (0.835, fv0)], closed=True)
    # Q7 (BL)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.56, 0.25, 0.74)
    h = fv1 - fv0
    c.rect(0.30, fv0, 0.11, h)
    c.line((0.30, fv0 + h * 0.42), (0.41, fv0 + h * 0.42))
    c.line((0.33, fv0), (0.33, fv1), style="dashed")
    c.line((0.38, fv0), (0.38, fv1), style="dashed")
    # Q8 (BR)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.56, 0.75, 0.74)
    h = fv1 - fv0
    c.rect(0.80, fv0 + h * 0.35, 0.11, h * 0.65)
    c.rect(0.825, fv0, 0.06, h * 0.35)
    c.line((0.80, fv0 + h * 0.68), (0.91, fv0 + h * 0.68))
    c.line((0.83, fv0 + h * 0.35), (0.83, fv0 + h * 0.50), style="dashed")
    c.line((0.88, fv0 + h * 0.35), (0.88, fv0 + h * 0.50), style="dashed")


# ---------------------------------------------------------------------------
# 作业14: P36, P37, P38
# ---------------------------------------------------------------------------

def _solve_p36(c: PageCanvas):
    """P36: 3-3 补绘三视图 (Q9-Q12)."""
    c.fill_header()
    # Q9 (TL): Draw H below V
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.07, 0.25, 0.26)
    fw = fu1 - fu0
    c.rect(fu0, 0.31, fw, 0.13)
    c.line((fu0 + fw * 0.30, 0.31), (fu0 + fw * 0.30, 0.44))
    c.line((fu0 + fw * 0.70, 0.31), (fu0 + fw * 0.70, 0.44))
    c.line((fu0, 0.36), (fu1, 0.36))

    # Q10 (TR): Draw H below V (half-cylinder with tunnel + sloped cut)
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.07, 0.75, 0.26)
    fw = fu1 - fu0
    c.rect(fu0, 0.31, fw, 0.13)
    c.line((fu0 + fw * 0.28, 0.31), (fu0 + fw * 0.28, 0.44))
    c.line((fu0, 0.345), (fu1, 0.345), style="dashed")
    c.line((fu0, 0.405), (fu1, 0.405), style="dashed")
    c.arc((fu0 + fw * 0.58, 0.375), fw * 0.22, 0.06, -90, 90)

    # Q11 (BL): Given H & W -> Draw V (top-left of BL cell!)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.77, 0.25, 0.94)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.56, 0.44, 0.74)
    fw, h = tu1 - tu0, lv1 - lv0
    c.rect(tu0, lv1 - h * 0.24, fw, h * 0.24)
    c.poly([(tu0 + fw * 0.12, lv1 - h * 0.24), (tu1 - fw * 0.12, lv1 - h * 0.24), (tu1 - fw * 0.22, lv0), (tu0 + fw * 0.22, lv0)], closed=True)
    c.rect(tu0 + fw * 0.34, lv0 + h * 0.25, fw * 0.32, h * 0.51)

    # Q12 (BR): Given V & H -> Draw W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.56, 0.75, 0.74)
    h = fv1 - fv0
    c.poly([(0.80, fv1), (0.91, fv1), (0.91, fv1 - h * 0.22), (0.84, fv1 - h * 0.22), (0.84, fv0), (0.80, fv0)], closed=True)
    c.line((0.84, fv0), (0.91, fv1 - h * 0.22))
    c.line((0.80, fv0 + h * 0.38), (0.84, fv0 + h * 0.38), style="dashed")


def _solve_p37(c: PageCanvas):
    """P37: 3-4 补绘图中所缺图线 (Q1-Q4)."""
    c.fill_header()
    # Q1 (TL): W horizontal dashed line + H 2 vertical solid lines
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.29, 0.25, 0.46)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.07, 0.44, 0.26)
    c.line((lu0 + (lu1 - lu0) * 0.28, lv0 + (lv1 - lv0) * 0.36), (lu1 - (lu1 - lu0) * 0.28, lv0 + (lv1 - lv0) * 0.36), style="dashed")
    c.line((tu0 + (tu1 - tu0) * 0.35, tv0 + (tv1 - tv0) * 0.28), (tu0 + (tu1 - tu0) * 0.35, tv1 - (tv1 - tv0) * 0.28))
    c.line((tu0 + (tu1 - tu0) * 0.65, tv0 + (tv1 - tv0) * 0.28), (tu0 + (tu1 - tu0) * 0.65, tv1 - (tv1 - tv0) * 0.28))

    # Q2 (TR): Missing lines in V, H, W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.55, 0.07, 0.75, 0.26)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.29, 0.75, 0.46)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.78, 0.07, 0.94, 0.26)
    c.line((fu0 + (fu1 - fu0) * 0.28, fv0 + (fv1 - fv0) * 0.65), (fu0 + (fu1 - fu0) * 0.28, fv1))
    c.line((fu0 + (fu1 - fu0) * 0.62, fv0 + (fv1 - fv0) * 0.40), (fu1, fv0 + (fv1 - fv0) * 0.40))
    c.line((tu0 + (tu1 - tu0) * 0.62, tv0 + (tv1 - tv0) * 0.45), (tu1, tv0 + (tv1 - tv0) * 0.45))
    c.line((lu0 + (lu1 - lu0) * 0.55, lv0 + (lv1 - lv0) * 0.65), (lu0 + (lu1 - lu0) * 0.55, lv1))

    # Q3 (BL): Reconcile sloped face & stepped cutouts across V, H, W
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.56, 0.25, 0.74)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.05, 0.77, 0.25, 0.94)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.56, 0.44, 0.74)
    c.line((fu0 + (fu1 - fu0) * 0.38, fv0), (fu0 + (fu1 - fu0) * 0.38, fv0 + (fv1 - fv0) * 0.62))
    c.line((tu0 + (tu1 - tu0) * 0.38, tv0), (tu0 + (tu1 - tu0) * 0.38, tv1))
    c.line((lu0, lv0 + (lv1 - lv0) * 0.45), (lu1, lv0 + (lv1 - lv0) * 0.45))

    # Q4 (BR): H missing vertical wall footprint (2 horiz + 2 vert lines)
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.77, 0.75, 0.94)
    c.line((tu0, tv0 + (tv1 - tv0) * 0.30), (tu1, tv0 + (tv1 - tv0) * 0.30))
    c.line((tu0, tv0 + (tv1 - tv0) * 0.70), (tu1, tv0 + (tv1 - tv0) * 0.70))
    c.line((tu0 + (tu1 - tu0) * 0.34, tv0 + (tv1 - tv0) * 0.30), (tu0 + (tu1 - tu0) * 0.34, tv0 + (tv1 - tv0) * 0.70))
    c.line((tu0 + (tu1 - tu0) * 0.66, tv0 + (tv1 - tv0) * 0.30), (tu0 + (tu1 - tu0) * 0.66, tv0 + (tv1 - tv0) * 0.70))


def _solve_p38(c: PageCanvas):
    """P38: 3-4 补绘图中所缺图线 (Q5-Q8)."""
    c.fill_header()
    # Q5 (TL): V missing left cutout dashed line; W missing interior solid+dashed lines
    fu0, fv0, fu1, fv1 = c.ink_bbox(0.05, 0.07, 0.25, 0.26)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.07, 0.44, 0.26)
    c.line((fu0 + (fu1 - fu0) * 0.25, fv0 + (fv1 - fv0) * 0.35), (fu0 + (fu1 - fu0) * 0.25, fv1), style="dashed")
    c.line((lu0, lv0 + (lv1 - lv0) * 0.42), (lu1, lv0 + (lv1 - lv0) * 0.42))
    c.line((lu0 + (lu1 - lu0) * 0.30, lv0), (lu0 + (lu1 - lu0) * 0.30, lv1), style="dashed")
    c.line((lu0 + (lu1 - lu0) * 0.70, lv0), (lu0 + (lu1 - lu0) * 0.70, lv1), style="dashed")

    # Q6 (TR): W doorway + beveled shoulder lines; H shoulder lines
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.29, 0.75, 0.46)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.78, 0.07, 0.94, 0.26)
    c.line((lu0, lv0 + (lv1 - lv0) * 0.55), (lu1, lv0 + (lv1 - lv0) * 0.55), style="dashed")
    c.line((lu0 + (lu1 - lu0) * 0.38, lv0 + (lv1 - lv0) * 0.25), (lu1, lv0 + (lv1 - lv0) * 0.55))
    c.line((tu0 + (tu1 - tu0) * 0.26, tv0), (tu0 + (tu1 - tu0) * 0.26, tv1))
    c.line((tu0 + (tu1 - tu0) * 0.74, tv0), (tu0 + (tu1 - tu0) * 0.74, tv1))

    # Q7 (BL): W completely empty inside outer rect -> base + centered rib + right rib lines
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.28, 0.56, 0.44, 0.74)
    c.line((lu0, lv0 + (lv1 - lv0) * 0.78), (lu1, lv0 + (lv1 - lv0) * 0.78))
    c.line((lu0 + (lu1 - lu0) * 0.38, lv0), (lu0 + (lu1 - lu0) * 0.38, lv0 + (lv1 - lv0) * 0.78))
    c.line((lu0 + (lu1 - lu0) * 0.62, lv0), (lu0 + (lu1 - lu0) * 0.62, lv0 + (lv1 - lv0) * 0.78))
    c.line((lu0, lv0 + (lv1 - lv0) * 0.52), (lu1, lv0 + (lv1 - lv0) * 0.52), style="dashed")

    # Q8 (BR): W 2 vertical dashed bore lines in upper cylinder; H 2 solid trapezoid lines + 2 dashed hole lines
    tu0, tv0, tu1, tv1 = c.ink_bbox(0.55, 0.77, 0.75, 0.94)
    lu0, lv0, lu1, lv1 = c.ink_bbox(0.78, 0.56, 0.94, 0.74)
    c.line((lu0 + (lu1 - lu0) * 0.36, lv0), (lu0 + (lu1 - lu0) * 0.36, lv0 + (lv1 - lv0) * 0.46), style="dashed")
    c.line((lu0 + (lu1 - lu0) * 0.64, lv0), (lu0 + (lu1 - lu0) * 0.64, lv0 + (lv1 - lv0) * 0.46), style="dashed")
    c.line((tu0 + (tu1 - tu0) * 0.22, tv0), (tu0 + (tu1 - tu0) * 0.22, tv1))
    c.line((tu0 + (tu1 - tu0) * 0.78, tv0), (tu0 + (tu1 - tu0) * 0.78, tv1))
    c.line((tu0 + (tu1 - tu0) * 0.36, tv0), (tu0 + (tu1 - tu0) * 0.36, tv1), style="dashed")
    c.line((tu0 + (tu1 - tu0) * 0.64, tv0), (tu0 + (tu1 - tu0) * 0.64, tv1), style="dashed")


# ---------------------------------------------------------------------------
# Assignment registry & runner
# ---------------------------------------------------------------------------

WORKBOOK_ASSIGNMENTS: list[tuple[str, list[tuple[str, object]]]] = [
    ("作业5", [("P07", _solve_p07), ("P08", _solve_p08), ("P09", _solve_p09)]),
    ("作业6", [("P10", _solve_p10), ("P11", _solve_p11)]),
    ("作业7", [("P12", _solve_p12), ("P13", _solve_p13), ("P14", _solve_p14)]),
    ("作业8", [("P15", _solve_p15), ("P16", _solve_p16), ("P17", _solve_p17)]),
    ("作业9", [("P18", _solve_p18), ("P19", _solve_p19), ("P20", _solve_p20), ("P21", _solve_p21)]),
    ("作业10", [("P22", _solve_p22), ("P23", _solve_p23)]),
    ("作业11", [("P24", _solve_p24), ("P25", _solve_p25)]),
    ("作业12", [("P26", _solve_p26), ("P27", _solve_p27)]),
    ("作业13", [("P32", _solve_p32), ("P34", _solve_p34), ("P35", _solve_p35)]),
    ("作业14", [("P36", _solve_p36), ("P37", _solve_p37), ("P38", _solve_p38)]),
]


def build_all_workbooks(out_dir: Path) -> list[Path]:
    """Generate all 10 paper workbook assignments (27 full-res hand-drawn JPGs)."""
    outputs: list[Path] = []
    for hw_name, pages in WORKBOOK_ASSIGNMENTS:
        folder = out_dir / hw_name
        folder.mkdir(parents=True, exist_ok=True)
        for idx, (page_id, solver_fn) in enumerate(pages, 1):
            src = WORKBOOK_DIR / f"{page_id}.jpg"
            if not src.is_file():
                raise FileNotFoundError(f"Missing workbook source photo: {src}")
            rot = 90 if page_id in ROTATE_90_CW_PAGES else 0
            img = load_workbook_page(src, rotate_cw=rot)
            canvas = PageCanvas(img, seed=abs(hash(f"{hw_name}_{page_id}")) % (2**31))
            solver_fn(canvas)
            result = canvas.render()
            out_path = folder / f"{hw_name}_{page_id}_{STUDENT_FILE_TAG}.jpg"
            result.save(out_path, format="JPEG", quality=92, subsampling=1)
            outputs.append(out_path)
    return outputs
