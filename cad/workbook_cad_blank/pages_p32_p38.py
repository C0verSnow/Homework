"""Pure CAD (ezdxf) blank workbook sheets: P32, P34–P38 (6 pages).

Covers:
- P32: 3-1 根据组合体的轴测图绘制三视图（尺寸从图中直接量取） (Q5–Q8: 4 pure-CAD 3D isometrics only)
- P34: 3-3 补绘三视图 (Q1–Q4)
- P35: 3-3 补绘三视图 (Q5–Q8)
- P36: 3-3 补绘三视图 (Q9–Q12)
- P37: 3-4 补绘图中所缺图线 (Q1–Q4)
- P38: 3-4 补绘图中所缺图线 (Q5–Q8)
"""

from __future__ import annotations

import math

from cad_wb_engine import (
    L_CENTER,
    L_HIDDEN,
    L_THICK,
    L_THIN,
    BlankCtx,
    IsoCtx,
    cell_prompt,
    new_blank_sheet,
)


def _iso_arrow(c: BlankCtx, iso: IsoCtx, p_tail3, p_head3):
    c.arrow(iso.p(*p_tail3), iso.p(*p_head3))


# ---------------------------------------------------------------------------
# P32: 3-1 根据组合体的轴测图绘制三视图 (Q5-Q8, 4 3D isometrics in bottom-right)
# ---------------------------------------------------------------------------

def build_blank_p32():
    doc, msp, cells = new_blank_sheet(
        32, "3-1  根据组合体的轴测图绘制三视图（尺寸从图中直接量取）", rows=2, cols=2
    )

    # Q5 (TL): Rounded-front base + rear vertical rounded ear with circular hole
    cell_prompt(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 84.0, 22.0, scale=0.62, mode="iso_std")
    L, W, hb, tw, ew, eh, rh = 38.0, 28.0, 9.0, 9.0, 22.0, 24.0, 5.5
    ex0 = (L - ew) / 2.0
    ex1 = ex0 + ew
    r_c = 5.0
    # Base bottom visible edges (front x=0..L at y=0, right y=0..W at x=L)
    iso.seg((r_c, 0, 0), (L - r_c, 0, 0))
    iso.arc_xy(L - r_c, r_c, 0, r_c, -90, 0, n=16)
    iso.seg((L, r_c, 0), (L, W, 0))
    iso.arc_xy(r_c, r_c, 0, r_c, 195, 270, n=16)
    iso.seg((0, r_c, 0), (0, r_c, hb))
    iso.seg((0, r_c, 0), (r_c + r_c * math.cos(math.radians(195)), r_c + r_c * math.sin(math.radians(195)), 0))
    # Base top perimeter
    iso.seg((r_c, 0, hb), (L - r_c, 0, hb))
    iso.arc_xy(L - r_c, r_c, hb, r_c, -90, 0, n=16)
    iso.seg((L, r_c, hb), (L, W, hb))
    iso.arc_xy(r_c, r_c, hb, r_c, 180, 270, n=16)
    iso.seg((0, r_c, hb), (0, W, hb))
    iso.seg((0, W, hb), (ex0, W, hb))
    iso.seg((ex1, W, hb), (L, W, hb))
    iso.seg((L, W, 0), (L, W, hb))
    # Vertical tangent line at right rounded corner
    iso.seg((L, r_c, 0), (L, r_c, hb))
    # Rear ear front face (y = W - tw)
    yf = W - tw
    iso.seg((ex0, yf, hb), (ex0, yf, eh))
    iso.seg((ex1, yf, hb), (ex1, yf, eh))
    iso.arc_xz(L / 2.0, yf, eh, ew / 2.0, 0, 180, n=28)
    iso.seg((ex0, yf, hb), (ex1, yf, hb))
    # Rear ear back top arc (visible upper-right portion) & thickness edges
    iso.arc_xz(L / 2.0, W, eh, ew / 2.0, -15, 135, n=24)
    iso.seg((ex1, yf, hb), (ex1, W, hb))
    iso.seg((ex1, W, hb), (ex1, W, eh))
    # Tangent connecting line on top-left of arch (~135 deg)
    a_t = math.radians(135.0)
    iso.seg((L / 2 + (ew / 2) * math.cos(a_t), yf, eh + (ew / 2) * math.sin(a_t)),
            (L / 2 + (ew / 2) * math.cos(a_t), W, eh + (ew / 2) * math.sin(a_t)))
    # Center circular hole on ear
    iso.arc_xz(L / 2.0, yf, eh, rh, 0, 360, n=32)
    iso.arc_xz(L / 2.0, W, eh, rh, 145, 315, n=18)
    # Centerlines on ear
    iso.seg((L / 2.0, yf, eh - rh - 4), (L / 2.0, yf, eh + ew / 2 + 4), layer=L_CENTER)
    iso.seg((L / 2.0 - rh - 4, yf, eh), (L / 2.0 + rh + 4, yf, eh), layer=L_CENTER)

    # Q6 (TR): Slotted base + central semi-cylindrical arch & doorway
    cell_prompt(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 80.0, 20.0, scale=0.60, mode="iso_std")
    L, W, hs, hsh, ra, rd, hd = 42.0, 28.0, 4.5, 14.0, 14.0, 7.5, 7.0
    xc = L / 2.0
    # Front face (y=0)
    iso.poly3([
        (0, 0, 0), (8, 0, 0), (8, 0, hs), (L - 8, 0, hs), (L - 8, 0, 0), (L, 0, 0),
        (L, 0, hsh), (xc + ra, 0, hsh),
    ], closed=False)
    iso.poly3([(0, 0, 0), (0, 0, hsh), (xc - ra, 0, hsh)], closed=False)
    iso.arc_xz(xc, 0, hsh, ra, 0, 180, n=28)
    # Doorway cutout on front face
    iso.poly3([(xc - rd, 0, hsh), (xc - rd, 0, hd), (xc + rd, 0, hd), (xc + rd, 0, hsh)], closed=False)
    iso.arc_xz(xc, 0, hsh, rd, 0, 180, n=24)
    # Depth lines going to y=W
    iso.seg((0, 0, hsh), (0, W, hsh)); iso.seg((0, W, hsh), (xc - ra, W, hsh))
    iso.seg((L, 0, 0), (L, W, 0)); iso.seg((L, 0, hsh), (L, W, hsh)); iso.seg((L, W, 0), (L, W, hsh))
    iso.seg((xc + ra, 0, hsh), (xc + ra, W, hsh)); iso.seg((xc + ra, W, hsh), (L, W, hsh))
    iso.arc_xz(xc, W, hsh, ra, 0, 135, n=24)
    a_t = math.radians(135.0)
    iso.seg((xc + ra * math.cos(a_t), 0, hsh + ra * math.sin(a_t)),
            (xc + ra * math.cos(a_t), W, hsh + ra * math.sin(a_t)))
    # Interior doorway floor & back wall visible
    iso.seg((xc - rd, 0, hd), (xc - rd, W * 0.55, hd))
    iso.seg((8, 0, 0), (8, 5, 0))
    # Centerlines
    iso.seg((xc, 0, hd - 3), (xc, 0, hsh + ra + 3), layer=L_CENTER)
    iso.seg((xc - ra - 3, 0, hsh), (xc + ra + 3, 0, hsh), layer=L_CENTER)

    # Q7 (BL): Hollow vertical cylinder + 2 side base ears + top cross slot
    cell_prompt(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 92.0, 28.0, scale=0.62, mode="iso_std")
    R, r, H, he, sw, sd, el, ew = 15.0, 9.0, 26.0, 7.5, 8.0, 6.0, 10.0, 12.0
    # Top outer ring broken by front/back slot (slot along Y: x in [-sw/2, sw/2])
    a_o = math.degrees(math.acos((sw / 2.0) / R))
    a_i = math.degrees(math.acos((sw / 2.0) / r))
    # Right outer top arc (-a_o .. +a_o) & left outer top arc (180-a_o .. 180+a_o)
    iso.arc_xy(0, 0, H, R, -a_o, a_o, n=20)
    iso.arc_xy(0, 0, H, R, 180 - a_o, 180 + a_o, n=20)
    iso.arc_xy(0, 0, H, r, -a_i, a_i, n=18)
    iso.arc_xy(0, 0, H, r, 180 - a_i, 180 + a_i, n=18)
    # Slot wall lines on top face & vertical slot drops
    y_o = math.sqrt(R * R - (sw / 2) ** 2)
    y_i = math.sqrt(r * r - (sw / 2) ** 2)
    for sx in (-sw / 2, sw / 2):
        iso.seg((sx, y_i, H), (sx, y_o, H))
        iso.seg((sx, -y_o, H), (sx, -y_i, H))
        iso.seg((sx, -y_o, H), (sx, -y_o, H - sd))
        iso.seg((sx, y_i, H), (sx, y_i, H - sd))
    # Slot floor visible edges at z = H - sd
    iso.arc_xy(0, 0, H - sd, R, -180 + a_o, -a_o, n=12)
    iso.arc_xy(0, 0, H - sd, r, a_i, 180 - a_i, n=12)
    # Outer cylinder vertical silhouettes + bottom arc
    iso.seg((-R, 0, he), (-R, 0, H))
    iso.seg((R, 0, he), (R, 0, H))
    iso.arc_xy(0, 0, 0, R, -160, -20, n=24)
    # Left & right base ears
    # Left ear: x in [-R-el, -R], y in [-ew/2, ew/2], z in [0, he]
    iso.poly3([(-R - el, -ew / 2, 0), (-R, -ew / 2, 0), (-R, -ew / 2, he), (-R - el, -ew / 2, he)], closed=True)
    iso.poly3([(-R - el, -ew / 2, he), (-R - el, ew / 2, he), (-R, ew / 2, he)], closed=False)
    # Right ear: x in [R, R+el], y in [-ew/2, ew/2], z in [0, he]
    iso.poly3([(R, -ew / 2, 0), (R + el, -ew / 2, 0), (R + el, -ew / 2, he), (R, -ew / 2, he)], closed=True)
    iso.poly3([(R + el, -ew / 2, 0), (R + el, ew / 2, 0), (R + el, ew / 2, he), (R + el, -ew / 2, he)], closed=True)
    iso.seg((R, ew / 2, he), (R + el, ew / 2, he))
    iso.seg((0, 0, H - 4), (0, 0, H + 5), layer=L_CENTER)

    # Q8 (BR): Slotted trapezoidal front seat + central U-slot + rear arch
    cell_prompt(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0, y0)
    iso = IsoCtx(c, 82.0, 20.0, scale=0.60, mode="iso_std")
    L, W, hs, h1, h2, hu, ra, ri, ta = 38.0, 28.0, 4.0, 8.0, 20.0, 9.5, 13.0, 7.2, 10.5
    xc = L / 2.0
    # Front face (y=0)
    iso.poly3([
        (0, 0, 0), (9, 0, 0), (9, 0, hs), (L - 9, 0, hs), (L - 9, 0, 0), (L, 0, 0),
        (L, 0, h1), (xc + 11, 0, h2), (xc + ri, 0, h2), (xc + ri, 0, hu),
        (xc - ri, 0, hu), (xc - ri, 0, h2), (xc - 11, 0, h2), (0, 0, h1),
    ], closed=True)
    # Depth lines of front seat to y = W - ta
    ym = W - ta
    iso.seg((L, 0, 0), (L, W, 0)); iso.seg((L, 0, h1), (L, ym, h1))
    iso.seg((xc + 11, 0, h2), (xc + 11, ym, h2)); iso.seg((xc + ri, 0, h2), (xc + ri, ym, h2))
    iso.seg((xc - 11, 0, h2), (xc - 11, ym, h2)); iso.seg((xc - ri, 0, h2), (xc - ri, ym, h2))
    iso.seg((0, 0, h1), (0, ym, h1))
    iso.seg((xc - ri, 0, hu), (xc - ri, ym, hu))
    # Rear arch block (y = ym .. W)
    iso.seg((L, ym, h1), (L, ym, h2)); iso.seg((L, ym, h2), (L, W, h2)); iso.seg((L, W, 0), (L, W, h2))
    iso.seg((L, ym, h1), (L, W, h1))
    iso.arc_xz(xc, ym, h2, ra, 0, 180, n=28)
    iso.arc_xz(xc, ym, h2, ri, 0, 180, n=22)
    iso.arc_xz(xc, W, h2, ra, 0, 135, n=24)
    a_t = math.radians(135.0)
    iso.seg((xc + ra * math.cos(a_t), ym, h2 + ra * math.sin(a_t)),
            (xc + ra * math.cos(a_t), W, h2 + ra * math.sin(a_t)))
    iso.seg((xc + ra, ym, h2), (xc + ra, W, h2))

    return doc


# ---------------------------------------------------------------------------
# P34: 3-3 补绘三视图 (Q1-Q4, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p34():
    doc, msp, cells = new_blank_sheet(34, "3-3  补绘三视图", rows=2, cols=2)
    L, H, W, gap = 37.0, 27.0, 24.5, 11.0

    # Q1: V + W given; H BLANK
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 14.0)
    fy, lx = W + 6.0, L + gap
    xt, hb = 0.35 * L, 0.45 * H
    xm = xt + (L - xt) * (1.0 - hb / H)
    y1, y2, y3, y4 = 0.20 * W, 0.375 * W, 0.625 * W, 0.80 * W
    c.poly([(0, fy), (L, fy), (xt, fy + H), (0, fy + H)], closed=True)
    c.line((0, fy + hb), (xm, fy + hb), layer=L_HIDDEN)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + H), (lx + y4, fy + H), (lx + y3, fy + hb), (lx + y2, fy + hb), (lx + y1, fy + H), (lx, fy + H)], closed=True)

    # Q2: V + W given; H BLANK
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 14.0)
    hb, xt = 0.22 * H, 0.78 * L
    xm = xt * (hb / H)
    y1, y2 = 0.34 * W, 0.66 * W
    c.poly([(0, fy), (L, fy), (L, fy + H), (xt, fy + H)], closed=True)
    c.line((xm, fy + hb), (L, fy + hb))
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hb), (lx + y2, fy + hb), (lx + y2, fy + H), (lx + y1, fy + H), (lx + y1, fy + hb), (lx, fy + hb)], closed=True)

    # Q3: V + H given; W BLANK
    cell_prompt(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    fy3 = W + 10.0
    xc, xt, z0 = 0.28 * L, 0.68 * L, 0.28 * H
    zc = z0 + (H - z0) * (xc / xt)
    y1, y2 = 0.25 * W, 0.75 * W
    c.poly([(0, fy3), (L, fy3), (L, fy3 + H), (xt, fy3 + H), (0, fy3 + z0)], closed=True)
    c.line((xc, fy3), (xc, fy3 + zc))
    c.poly([(0, y1), (xc, 0), (L, 0), (L, W), (xc, W), (0, y2)], closed=True)
    c.line((xt, 0), (xt, W))

    # Q4: V + W given; H BLANK
    cell_prompt(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 14.0)
    hb, x1, x2, x3 = 0.16 * H, 0.43 * L, 0.65 * L, 0.85 * L
    y1, y2 = 0.33 * W, 0.67 * W
    c.poly([(0, fy), (L, fy), (L, fy + hb), (x3, fy + hb), (x2, fy + 0.35 * H), (x2, fy + H), (x1, fy + H), (x1, fy + 0.90 * H), (0.12 * L, fy + 0.30 * H), (0, fy + 0.30 * H)], closed=True)
    c.line((0, fy + hb), (L, fy + hb)); c.line((x1, fy + hb), (x1, fy + H)); c.line((x2, fy + hb), (x2, fy + H))
    c.rect(lx, fy, W, H); c.line((lx, fy + hb), (lx + W, fy + hb))
    c.poly([(lx + y1, fy + hb), (lx + y1, fy + 0.90 * H), (lx + y2, fy + 0.90 * H), (lx + y2, fy + hb)], closed=False)
    c.line((lx, fy + 0.35 * H), (lx + y1, fy + 0.35 * H), layer=L_HIDDEN)
    c.line((lx + y2, fy + 0.35 * H), (lx + W, fy + 0.35 * H), layer=L_HIDDEN)

    return doc


# ---------------------------------------------------------------------------
# P35: 3-3 补绘三视图 (Q5-Q8, all V+H given, W BLANK, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p35():
    doc, msp, cells = new_blank_sheet(35, "3-3  补绘三视图", rows=2, cols=2)
    L, H, W, gap = 37.0, 27.0, 24.0, 10.0
    fy = W + gap

    # Q5: V + H given; W BLANK
    cell_prompt(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    t1 = 0.35 * W
    z1, z2, z3, z4 = 0.82 * H, 0.68 * H, 0.32 * H, 0.18 * H
    c.rect(0, fy, L, H)
    c.poly([(7, fy + z1), (30, fy + z2), (30, fy + z4), (7, fy + z3)], closed=True)
    c.rect(0, W - t1, L, t1)
    c.poly([(7, W - t1), (7, 0), (30, 0), (30, W - t1)], closed=False)

    # Q6: V + H given; W BLANK
    cell_prompt(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    hb = 0.25 * H
    c.poly([(0, fy), (L, fy), (L, fy + H), (0, fy + hb)], closed=True); c.line((0, fy + hb), (L, fy + hb))
    c.poly([(0, 0.20 * W), (L, 0), (L, W), (0, 0.80 * W)], closed=True)
    c.poly([(0, 0.41 * W), (L, 0.275 * W), (L, 0.725 * W), (0, 0.59 * W)], closed=True)

    # Q7: V + H given; W BLANK
    cell_prompt(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    z_l, z_s, xt, sd = 0.35 * H, 0.48 * H, 0.72 * L, 0.18 * L
    y1, y2 = 0.30 * W, 0.70 * W
    c.poly([(0, fy), (L, fy), (L, fy + H), (xt, fy + H), (0, fy + z_l)], closed=True)
    c.line((sd, fy), (sd, fy + z_s), layer=L_HIDDEN); c.line((L - sd, fy), (L - sd, fy + H), layer=L_HIDDEN)
    c.poly([(0, 0), (L, 0), (L, y1), (L - sd, y1), (L - sd, y2), (L, y2), (L, W), (0, W), (0, y2), (sd, y2), (sd, y1), (0, y1)], closed=True)
    c.line((xt, 0), (xt, W))

    # Q8: V + H given; W BLANK
    cell_prompt(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    x1, x2, h1, h2, ht = 11.0, 23.0, 0.55 * H, 0.75 * H, 0.67 * H
    y1, y2, yn1, yn2 = 0.30 * W, 0.70 * W, 0.42 * W, 0.58 * W
    c.poly([(0, fy), (L, fy), (L, fy + h2), (x2, fy + h2), (x2, fy + H), (x1, fy + H), (x1, fy + h1), (0, fy + h1)], closed=True)
    c.line((x1, fy), (x1, fy + h1)); c.line((x2, fy), (x2, fy + h2)); c.line((x2, fy + ht), (L, fy + ht), layer=L_HIDDEN)
    c.rect(x2, 0, L - x2, W)
    c.poly([(x2, y1), (x1, y1), (0, W / 2), (x1, y2), (x2, y2)], closed=False); c.line((x1, y1), (x1, y2))
    c.rect(x1 + 3.5, yn1, 5.5, yn2 - yn1, layer=L_HIDDEN)

    return doc


# ---------------------------------------------------------------------------
# P36: 3-3 补绘三视图 (Q9-Q12, 2x2)
# ---------------------------------------------------------------------------

def build_blank_p36():
    doc, msp, cells = new_blank_sheet(36, "3-3  补绘三视图", rows=2, cols=2)
    L, H, W, gap = 37.0, 27.0, 24.5, 11.0

    # Q9: V + W given; H BLANK
    cell_prompt(msp, cells[0][0], "9.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 14.0)
    fy, lx = W + 6.0, L + gap
    hb, tw, tr, x1, x2 = 0.22 * H, 0.25 * W, 0.35 * W, 0.25 * L, 0.75 * L
    c.rect(0, fy, L, H); c.line((0, fy + hb), (L, fy + hb)); c.line((x1, fy + hb), (x1, fy + H)); c.line((x2, fy + hb), (x2, fy + H))
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hb), (lx + tr, fy + H), (lx, fy + H)], closed=True)
    c.line((lx + tw, fy + hb), (lx + tw, fy + H))

    # Q10: V + W given; H BLANK (no hidden line in V; cross centerlines in W)
    cell_prompt(msp, cells[0][1], "10.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 14.0)
    R, hb, r_in = W / 2.0, 7.0, 4.5
    H10 = hb + R
    xs = 0.36 * L
    c.poly([(0, fy), (L, fy), (L, fy + H10), (xs, fy + hb + r_in), (0, fy + hb + r_in)], closed=True)
    c.line((0, fy + hb), (L, fy + hb))
    c.rect(lx, fy, W, hb); c.arc((lx + R, fy + hb), R, 0, 180); c.arc((lx + R, fy + hb), r_in, 0, 180)
    c.line((lx + R, fy - 2.5), (lx + R, fy + H10 + 2.5), layer=L_CENTER)
    c.line((lx - 2.5, fy + hb), (lx + W + 2.5, fy + hb), layer=L_CENTER)

    # Q11: H + W given; V BLANK!
    cell_prompt(msp, cells[1][0], "11.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 24.0, y0 + 10.0)
    L11, H11 = 29.0, 27.0
    R, hb, hc = L11 / 2.0, 6.2, 20.5
    r_top = 0.50 * R
    fy11, lx11 = L11 + 10.0, L11 + 12.0
    c.rect(0, 0, L11, L11); c.arc((R, R), R, 0, 180); c.circle((R, R), r_top); c.center_cross((R, R), R, ext=2.0)
    c.rect(lx11, fy11, L11, hb)
    c.poly([(lx11, fy11 + hb), (lx11 + R, fy11 + hb), (lx11 + R, fy11 + H11), (lx11 + R - r_top, fy11 + H11)], closed=True)
    c.rect(lx11 + R, fy11 + hb, r_top, hc - hb)

    # Q12: V + H given; W BLANK
    cell_prompt(msp, cells[1][1], "12.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    fy12 = W + 10.0
    hb, tw, ra, ha, hw = 5.8, 0.32 * W, 7.0, 0.88 * H, 0.80 * H
    xc = L / 2.0
    c.rect(0, fy12, L, H); c.line((0, fy12 + hb), (L, fy12 + hb))
    c.line((0, fy12 + hw), (xc - ra, fy12 + hb)); c.line((L, fy12 + hw), (xc + ra, fy12 + hb))
    c.poly([(xc - ra, fy12 + hb), (xc - ra, fy12 + ha - ra)], closed=False)
    c.poly([(xc + ra, fy12 + hb), (xc + ra, fy12 + ha - ra)], closed=False)
    c.arc((xc, fy12 + ha - ra), ra, 0, 180); c.line((xc, fy12 - 2.5), (xc, fy12 + H + 2.5), layer=L_CENTER)
    c.rect(0, 0, L, W); c.line((0, W - tw), (L, W - tw))
    c.line((xc - ra, 0), (xc - ra, W)); c.line((xc + ra, 0), (xc + ra, W))

    return doc


# ---------------------------------------------------------------------------
# P37: 3-4 补绘图中所缺图线 (Q1-Q4, 2x2 — missing lines stripped per audit!)
# ---------------------------------------------------------------------------

def build_blank_p37():
    doc, msp, cells = new_blank_sheet(37, "3-4  补绘图中所缺图线", rows=2, cols=2)
    L, H, W, gap = 37.0, 27.0, 23.5, 10.0
    fy, lx = W + gap, L + gap

    # Q1: V complete (unified outline); H missing 2 slot walls; W missing hidden slot floor & seam
    cell_prompt(msp, cells[0][0], "1.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    hb, bx0, bx1, sx0, sx1, zs = 8.2, 8.2, 28.8, 14.4, 22.6, 17.8
    # V: unified outline
    c.poly([(0, fy), (L, fy), (L, fy + hb), (bx1, fy + hb), (bx1, fy + H), (sx1, fy + H), (sx1, fy + zs),
            (sx0, fy + zs), (sx0, fy + H), (bx0, fy + H), (bx0, fy + hb), (0, fy + hb)], closed=True)
    # H: outer rect + boss rect ONLY (2 slot wall lines stripped!)
    c.rect(0, 0, L, W); c.rect(bx0, 4.2, bx1 - bx0, W - 8.4)
    # W: unified inverted-T ONLY (hidden slot floor stripped!)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hb), (lx + W - 4.2, fy + hb),
            (lx + W - 4.2, fy + H), (lx + 4.2, fy + H), (lx + 4.2, fy + hb), (lx, fy + hb)], closed=True)

    # Q2: V missing base chamfer vert & right step horiz; H missing right step horiz; W missing base chamfer vert
    cell_prompt(msp, cells[0][1], "2.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    hb, xw, xc, hs, ys = 7.5, 24.5, 22.0, 15.0, 9.6
    # V: unified L-outline ONLY (chamfer vertical & step horizontal stripped!)
    c.poly([(0, fy), (L, fy), (L, fy + H), (xw, fy + H), (xw, fy + hb), (0, fy + hb)], closed=True)
    # H: chamfered polygon + wall vertical (step horizontal stripped!)
    c.poly([(0, W), (L, W), (L, 0), (xc, 0), (0, 10.3)], closed=True)
    c.line((xw, 0), (xw, W))
    # W: stepped profile + base horiz (chamfer vertical stripped!)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hs), (lx + W - ys, fy + hs), (lx + W - ys, fy + H), (lx, fy + H)], closed=True)
    c.line((lx, fy + hb), (lx + W, fy + hb))

    # Q3: V missing front-right step; H missing top-of-slope vert; W only outer + base horiz
    cell_prompt(msp, cells[1][0], "3.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    hb, xs, xr, hr = 7.0, 18.5, 24.0, 17.8
    # V: outer profile + slope (front-right step stripped!)
    c.poly([(0, fy), (L, fy), (L, fy + H), (0, fy + H)], closed=True)
    c.line((0, fy + hb), (xs, fy + hb))
    c.line((11.0, fy + H), (xs, fy + hb))
    # H: outer rect + rear L-cutout + front-right step (slope vertical stripped!)
    c.rect(0, 0, L, W)
    c.line((0, 15.0), (L, 15.0)); c.line((xr, 0), (xr, 8.2)); c.line((xr, 8.2), (L, 8.2))
    # W: outer rect + base horizontal ONLY (all internal lines above hb stripped!)
    c.rect(lx, fy, W, H); c.line((lx, fy + hb), (lx + W, fy + hb))

    # Q4: V complete; W complete (inverted-T + sloped hidden); H EMPTY OUTER RECT ONLY!
    cell_prompt(msp, cells[1][1], "4.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    hb, sx0, sx1, zs = 7.5, 13.5, 23.5, 17.5
    y1, y2 = 0.33 * W, 0.67 * W
    c.rect(0, fy, L, hb)
    c.poly([(0, fy + hb), (0, fy + H), (sx0, fy + H), (sx0, fy + zs), (sx1, fy + zs), (sx1, fy + H), (L, fy + H), (L, fy + hb)], closed=False)
    # H: EMPTY outer rect ONLY (all 6 internal lines stripped!)
    c.rect(0, 0, L, W)
    # W: unified inverted-T + sloped hidden line across stem
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hb), (lx + y2, fy + hb),
            (lx + y2, fy + H), (lx + y1, fy + H), (lx + y1, fy + hb), (lx, fy + hb)], closed=True)
    c.line((lx + y1, fy + zs), (lx + y2, fy + zs + 2.2), layer=L_HIDDEN)

    return doc


# ---------------------------------------------------------------------------
# P38: 3-4 补绘图中所缺图线 (Q5-Q8, 2x2 — missing lines stripped per audit!)
# ---------------------------------------------------------------------------

def build_blank_p38():
    doc, msp, cells = new_blank_sheet(38, "3-4  补绘图中所缺图线", rows=2, cols=2)
    L, H, W, gap = 37.0, 27.0, 24.0, 10.0
    fy, lx = W + gap, L + gap

    # Q5: V complete; H complete; W EMPTY OUTER RECT ONLY!
    cell_prompt(msp, cells[0][0], "5.")
    x0, y0, _, _ = cells[0][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    z_l, z_s, xt, sd = 0.35 * H, 0.48 * H, 0.72 * L, 0.18 * L
    y1, y2 = 0.30 * W, 0.70 * W
    c.poly([(0, fy), (L, fy), (L, fy + H), (xt, fy + H), (0, fy + z_l)], closed=True)
    c.line((sd, fy), (sd, fy + z_s), layer=L_HIDDEN); c.line((L - sd, fy), (L - sd, fy + H), layer=L_HIDDEN)
    c.poly([(0, 0), (L, 0), (L, y1), (L - sd, y1), (L - sd, y2), (L, y2), (L, W), (0, W), (0, y2), (sd, y2), (sd, y1), (0, y1)], closed=True)
    c.line((xt, 0), (xt, W))
    c.rect(lx, fy, W, H)  # EMPTY outer rect ONLY!

    # Q6: V complete; H U-cut outer polygon ONLY (missing 2 vert lines); W empty sloped trapezoid ONLY!
    cell_prompt(msp, cells[0][1], "6.")
    x0, y0, _, _ = cells[0][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    x1, x2, hs, hr, yr = 0.25 * L, 0.75 * L, 0.55 * H, 0.70 * H, 0.65 * W
    c.poly([(0, fy), (L, fy), (L, fy + hs), (x2, fy + H), (x1, fy + H), (0, fy + hs)], closed=True)
    c.line((0, fy + hs), (x1, fy + hs)); c.line((x2, fy + hs), (L, fy + hs))
    c.rect(x1, fy, x2 - x1, hr)
    # H: U-cut outer contour ONLY (vertical lines at x1, x2 stripped!)
    c.poly([(0, 0), (x1, 0), (x1, W - yr), (x2, W - yr), (x2, 0), (L, 0), (L, W), (0, W)], closed=True)
    # W: empty sloped-top trapezoid ONLY (all internal lines stripped!)
    c.poly([(lx, fy), (lx + W, fy), (lx + W, fy + hs), (lx + W * 0.45, fy + H), (lx, fy + H)], closed=True)

    # Q7: V complete; H complete; W EMPTY OUTER BOUNDING RECT ONLY!
    cell_prompt(msp, cells[1][0], "7.")
    x0, y0, _, _ = cells[1][0]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    hb, y1, y2 = 0.18 * H, 0.35 * W, 0.65 * W
    c.poly([(0, fy), (L, fy), (L, fy + hb), (31.5, fy + hb), (23.0, fy + H), (13.5, fy + H), (5.5, fy + hb), (0, fy + hb)], closed=True)
    c.rect(0, 0, L, W); c.rect(5.5, y1, 26.0, y2 - y1)
    c.line((13.5, y1), (13.5, y2)); c.line((23.0, y1), (23.0, y2))
    c.rect(lx, fy, W, H)  # EMPTY outer rect ONLY!

    # Q8: V complete; H outer rect + 2 concentric circles ONLY (4 vert lines stripped); W missing 2 upper vertical hidden lines
    cell_prompt(msp, cells[1][1], "8.")
    x0, y0, _, _ = cells[1][1]
    c = BlankCtx(msp, x0 + 22.0, y0 + 10.0)
    xc, hb, R2, r2, r1 = L / 2.0, 0.60 * H, 8.8, 5.0, 4.8
    # V: trapezoid base + upper cylinder + front hole + hidden upper bore
    c.poly([(0, fy), (L, fy), (xc + R2, fy + hb), (xc - R2, fy + hb)], closed=True)
    c.rect(xc - R2, fy + hb, 2 * R2, H - hb)
    c.circle((xc, fy + hb * 0.48), r1)
    c.line((xc - r2, fy + hb), (xc - r2, fy + H), layer=L_HIDDEN)
    c.line((xc + r2, fy + hb), (xc + r2, fy + H), layer=L_HIDDEN)
    c.line((xc, fy - 2.5), (xc, fy + H + 2.5), layer=L_CENTER)
    c.line((xc - r1 - 2.5, fy + hb * 0.48), (xc + r1 + 2.5, fy + hb * 0.48), layer=L_CENTER)
    # H: outer rect + 2 concentric circles + cross centerlines ONLY!
    c.rect(0, 0, L, W)
    c.circle((xc, W / 2), R2); c.circle((xc, W / 2), r2)
    c.center_cross((xc, W / 2), L / 2, W / 2, ext=2.0)
    # W: lower rect + upper rect + lower horizontal hidden hole lines ONLY (upper hidden lines stripped!)
    c.rect(lx, fy, W, hb)
    c.rect(lx + W / 2 - R2, fy + hb, 2 * R2, H - hb)
    c.line((lx, fy + hb * 0.48 - r1), (lx + W, fy + hb * 0.48 - r1), layer=L_HIDDEN)
    c.line((lx, fy + hb * 0.48 + r1), (lx + W, fy + hb * 0.48 + r1), layer=L_HIDDEN)
    c.line((lx + W / 2, fy - 2.5), (lx + W / 2, fy + H + 2.5), layer=L_CENTER)

    return doc


PAGES_P32_P38 = [
    (32, "3-1 根据组合体的轴测图绘制三视图 (5-8)", build_blank_p32),
    (34, "3-3 补绘三视图 (1-4)", build_blank_p34),
    (35, "3-3 补绘三视图 (5-8)", build_blank_p35),
    (36, "3-3 补绘三视图 (9-12)", build_blank_p36),
    (37, "3-4 补绘图中所缺图线 (1-4)", build_blank_p37),
    (38, "3-4 补绘图中所缺图线 (5-8)", build_blank_p38),
]
