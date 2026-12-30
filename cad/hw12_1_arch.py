"""Generator for 第12-1次作业: 房建图（平面图 + 立面图 + 大样图，A3图框放大100倍，标注尺寸，不显示线宽）.

Requirement:
  10. 课本P212页、习题册P86页房建图，包括立面图、大样图（A3图框放大100倍，尺寸需标注），
      上传截图，不显示线宽。

Outputs (2 A3 sheets scaled 100x = 42000 x 29700 mm):
- Sheet 1: 建筑图练习A3-模型1.pdf (首层平面图 1:100 + 南立面图 1:100 + 西立面图 1:100 + 说明)
- Sheet 2: 习题册 P86 (二层平面图 1:100 + 详图 ① 1:20 + 详图 ② 1:20)
"""

from __future__ import annotations

import math
from pathlib import Path

from ezdxf.enums import TextEntityAlignment

from cad_lib import (
    ASSIGNMENT_DATE_DISPLAY,
    L_CENTER,
    L_DIM,
    L_HATCH,
    L_MEDIUM,
    L_THICK,
    L_THIN,
    SCHOOL_NAME,
    STUDENT_FILE_TAG,
    STUDENT_ID,
    STUDENT_NAME,
    TEACHER_NAME,
    DrawCtx,
    new_cad_doc,
    save_and_render,
)


def _draw_a3_100x(msp, drawing_no: str):
    """Draw A3 frame and 2026 title block scaled 100x (42000 x 29700 mm)."""
    s = 100.0
    ctx = DrawCtx(msp, 0.0, 0.0, scale=s)
    # Outer sheet & inner border
    ctx.rect(0.0, 0.0, 420.0, 297.0, layer=L_THIN)
    ctx.rect(25.0, 10.0, 385.0, 277.0, layer=L_THICK)

    # 120x58 title block scaled 100x at (410, 10)
    tctx = DrawCtx(msp, 290.0 * s, 10.0 * s, scale=s)
    tctx.rect(0.0, 0.0, 120.0, 58.0, layer=L_THICK)
    for y in (6.5, 13.0, 26.0, 32.5, 39.0, 45.5):
        tctx.line((0.0, y), (120.0, y), layer=L_THIN)
    tctx.line((0.0, 19.5), (50.0, 19.5), layer=L_THIN)
    tctx.line((15.0, 6.5), (15.0, 45.5), layer=L_THIN)
    tctx.line((20.0, 0.0), (20.0, 6.5), layer=L_THIN)
    tctx.line((40.0, 6.5), (40.0, 45.5), layer=L_THIN)
    tctx.line((50.0, 0.0), (50.0, 45.5), layer=L_THIN)
    tctx.line((65.0, 0.0), (65.0, 13.0), layer=L_THIN)
    tctx.line((90.0, 6.5), (90.0, 13.0), layer=L_THIN)
    tctx.line((100.0, 6.5), (100.0, 13.0), layer=L_THIN)

    tctx.text(SCHOOL_NAME, (60.0, 51.75), height=5.0, layer=L_DIM)
    for label, ym, val in [
        ("批准", 42.25, ""),
        ("核定", 35.75, ""),
        ("审查", 29.25, ""),
        ("校核", 22.75, TEACHER_NAME),
        ("设计", 16.25, STUDENT_NAME),
        ("制图", 9.75, STUDENT_NAME),
    ]:
        tctx.text(label, (7.5, ym), height=2.8, layer=L_DIM)
        if val:
            tctx.text(val, (27.5, ym), height=2.8, layer=L_DIM)
    tctx.text("设计证号", (10.0, 3.25), height=2.5, layer=L_DIM)
    tctx.text(STUDENT_ID, (35.0, 3.25), height=2.5, layer=L_DIM)
    tctx.text("比例", (57.5, 9.75), height=2.8, layer=L_DIM)
    tctx.text("1:100", (77.5, 9.75), height=2.8, layer=L_DIM)
    tctx.text("日期", (95.0, 9.75), height=2.6, layer=L_DIM)
    tctx.text(ASSIGNMENT_DATE_DISPLAY, (110.0, 9.75), height=2.2, layer=L_DIM)
    tctx.text("图号", (57.5, 3.25), height=2.8, layer=L_DIM)
    tctx.text(drawing_no, (92.5, 3.25), height=2.8, layer=L_DIM)


def _axis_bubble(ctx: DrawCtx, x: float, y: float, label: str, r: float = 400.0):
    ctx.circle((x, y), r, layer=L_DIM)
    ctx.text(label, (x, y), height=r * 1.15, layer=L_DIM)


def _arch_dim(ctx: DrawCtx, p1: tuple[float, float], p2: tuple[float, float], offset: float, vertical: bool = False):
    """Architectural dimension with 45° tick marks (no arrowheads, clean at 1:100)."""
    x1, y1 = p1
    x2, y2 = p2
    tick = 110.0
    if not vertical:
        yd = y1 + offset
        ctx.line((x1, y1), (x1, yd + (150.0 if offset > 0 else -150.0)), layer=L_DIM)
        ctx.line((x2, y2), (x2, yd + (150.0 if offset > 0 else -150.0)), layer=L_DIM)
        ctx.line((x1 - 150.0, yd), (x2 + 150.0, yd), layer=L_DIM)
        for xx in (x1, x2):
            ctx.line((xx - tick, yd - tick), (xx + tick, yd + tick), layer=L_THICK)
        val = int(round(abs(x2 - x1)))
        ctx.text(str(val), ((x1 + x2) / 2, yd + 230.0), height=280.0, layer=L_DIM)
    else:
        xd = x1 + offset
        ctx.line((x1, y1), (xd + (150.0 if offset > 0 else -150.0), y1), layer=L_DIM)
        ctx.line((x2, y2), (xd + (150.0 if offset > 0 else -150.0), y2), layer=L_DIM)
        ctx.line((xd, y1 - 150.0), (xd, y2 + 150.0), layer=L_DIM)
        for yy in (y1, y2):
            ctx.line((xd - tick, yy - tick), (xd + tick, yy + tick), layer=L_THICK)
        val = int(round(abs(y2 - y1)))
        ctx.text(str(val), (xd - 250.0, (y1 + y2) / 2), height=280.0, layer=L_DIM, rotation=90.0)


def _elev_mark(ctx: DrawCtx, x: float, y: float, label: str, right: bool = True):
    """Standard architectural elevation triangle + horizontal bar."""
    s = 260.0
    ctx.poly([(x, y), (x - s, y + s), (x + s, y + s)], closed=True, layer=L_DIM)
    dx = 1500.0 if right else -1500.0
    ctx.line((x, y + s), (x + dx, y + s), layer=L_DIM)
    ctx.text(label, (x + dx * 0.55, y + s + 180.0), height=260.0, layer=L_DIM)


def _wall_h(ctx: DrawCtx, x1: float, x2: float, y: float, t: float = 240.0):
    ctx.line((x1, y - t / 2), (x2, y - t / 2), layer=L_THICK)
    ctx.line((x1, y + t / 2), (x2, y + t / 2), layer=L_THICK)


def _wall_v(ctx: DrawCtx, x: float, y1: float, y2: float, t: float = 240.0):
    ctx.line((x - t / 2, y1), (x - t / 2, y2), layer=L_THICK)
    ctx.line((x + t / 2, y1), (x + t / 2, y2), layer=L_THICK)


def _window_h(ctx: DrawCtx, x1: float, x2: float, y: float, t: float = 240.0):
    ctx.rect(x1, y - t / 2, x2 - x1, t, layer=L_THIN)
    ctx.line((x1, y - 40.0), (x2, y - 40.0), layer=L_THIN)
    ctx.line((x1, y + 40.0), (x2, y + 40.0), layer=L_THIN)


def _window_v(ctx: DrawCtx, x: float, y1: float, y2: float, t: float = 240.0):
    ctx.rect(x - t / 2, y1, t, y2 - y1, layer=L_THIN)
    ctx.line((x - 40.0, y1), (x - 40.0, y2), layer=L_THIN)
    ctx.line((x + 40.0, y1), (x + 40.0, y2), layer=L_THIN)


def _draw_sheet1_residential(msp):
    """Sheet 1: 首层平面图 + 南立面图 + 西立面图 (1:100, 建筑图练习A3-模型1.pdf)."""
    # --- 1. 首层平面图 (bottom-left) ---
    pctx = DrawCtx(msp, 6500.0, 5200.0, scale=1.0)
    xs = [0.0, 4200.0, 8400.0, 12900.0]   # Axes 1, 2, 3, 4 (spans 4200, 4200, 4500)
    ys = [0.0, 1500.0, 4200.0, 7800.0, 9300.0]  # Axes A, B, C, D, E (spans 1500, 2700, 3600, 1500)

    # Grid lines & bubbles
    for i, x in enumerate(xs, 1):
        pctx.line((x, -1800.0), (x, ys[-1] + 1800.0), layer=L_CENTER)
        _axis_bubble(pctx, x, -2200.0, str(i))
        _axis_bubble(pctx, x, ys[-1] + 2200.0, str(i))
    for label, y in zip(["A", "B", "C", "D", "E"], ys):
        pctx.line((-1800.0, y), (xs[-1] + 1200.0, y), layer=L_CENTER)
        _axis_bubble(pctx, -2200.0, y, label)

    # Main exterior walls (240mm thick)
    _wall_h(pctx, xs[0], xs[1], ys[1])      # B: 1-2
    _wall_h(pctx, xs[1], xs[3], ys[0])      # A: 2-4
    _wall_h(pctx, xs[0], xs[3], ys[4])      # E: 1-4
    _wall_v(pctx, xs[0], ys[1], ys[4])      # 1: B-E
    _wall_v(pctx, xs[3], ys[0], ys[4])      # 4: A-E
    # Interior partition walls
    _wall_v(pctx, xs[1], ys[0], ys[4])      # 2: A-E
    _wall_v(pctx, xs[2], ys[0], ys[4])      # 3: A-E
    _wall_h(pctx, xs[0], xs[1], ys[2])      # C: 1-2
    _wall_h(pctx, xs[0], xs[1], ys[3])      # D: 1-2
    _wall_h(pctx, xs[2], xs[3], ys[2])      # C: 3-4
    _wall_v(pctx, xs[2] + 1800.0, ys[2], ys[4])  # kitchen/bath divider

    # Balcony R600 rounded corner at bottom-left (Axis 1-2, A-B)
    pctx.line((xs[0], ys[0] + 600.0), (xs[0], ys[1]), layer=L_MEDIUM)
    pctx.line((xs[0] + 600.0, ys[0]), (xs[1], ys[0]), layer=L_MEDIUM)
    pctx.arc((xs[0] + 600.0, ys[0] + 600.0), 600.0, 180.0, 270.0, layer=L_MEDIUM)

    # Windows C1(2400), C2(1800), C3(1200), C4(900)
    _window_h(pctx, 1200.0, 3000.0, ys[4])      # C2 north
    _window_h(pctx, 5100.0, 7500.0, ys[4])      # C1 north
    _window_h(pctx, 9600.0, 11400.0, ys[4])     # C2 north
    _window_h(pctx, 9600.0, 11400.0, ys[0])     # C2 south
    _window_v(pctx, xs[0], 5100.0, 6900.0)      # C2 west
    _window_v(pctx, xs[3], 5100.0, 6900.0)      # C2 east

    # Entrance steps at Axis 2-3, Axis A (M1 = 1600, two 300mm steps)
    pctx.rect(5500.0, ys[0] - 600.0, 1600.0, 600.0, layer=L_THIN)
    pctx.line((5500.0, ys[0] - 300.0), (7100.0, ys[0] - 300.0), layer=L_THIN)

    # Room labels
    rooms = [
        ("阳台", (2100.0, 750.0)),
        ("客房1", (2100.0, 2850.0)),
        ("客房2", (2100.0, 6000.0)),
        ("客厅\n±0.000", (6300.0, 4800.0)),
        ("卫生间", (9300.0, 6600.0)),
        ("厨房", (11550.0, 6600.0)),
        ("主卧", (10650.0, 2100.0)),
    ]
    for name, pos in rooms:
        for idx, line_txt in enumerate(name.split("\n")):
            pctx.text(line_txt, (pos[0], pos[1] - idx * 450.0), height=320.0, layer=L_DIM)

    # Dimensions
    for i in range(len(xs) - 1):
        _arch_dim(pctx, (xs[i], ys[0]), (xs[i + 1], ys[0]), -900.0)
    _arch_dim(pctx, (xs[0], ys[0]), (xs[-1], ys[0]), -1500.0)
    for i in range(len(ys) - 1):
        _arch_dim(pctx, (xs[0], ys[i]), (xs[0], ys[i + 1]), -900.0, vertical=True)
    _arch_dim(pctx, (xs[0], ys[0]), (xs[0], ys[-1]), -1500.0, vertical=True)

    pctx.text("首层平面图  1:100", (6450.0, -3200.0), height=480.0, layer=L_DIM)
    pctx.line((4000.0, -3550.0), (8900.0, -3550.0), layer=L_THICK)

    # --- 2. 南立面图 (top-left) ---
    sctx = DrawCtx(msp, 6500.0, 19200.0, scale=1.0)
    # Ground line (-0.300)
    sctx.line((-1500.0, -300.0), (xs[-1] + 1500.0, -300.0), layer=L_THICK)
    # Main building body (x: -120..13020, z: -300..3600)
    sctx.rect(-120.0, -300.0, 13140.0, 3900.0, layer=L_MEDIUM)
    # Overhanging roof slab (300mm eave, 100mm thick, z: 3600..3700)
    sctx.rect(-420.0, 3600.0, 13740.0, 100.0, layer=L_THICK)
    # Balcony railing & steps
    sctx.rect(-120.0, 0.0, 4200.0, 1100.0, layer=L_THIN)
    sctx.rect(5500.0, -300.0, 1600.0, 300.0, layer=L_THIN)
    sctx.rect(5500.0, 0.0, 1600.0, 2700.0, layer=L_THIN)   # M1 entrance door
    sctx.rect(9600.0, 900.0, 1800.0, 1800.0, layer=L_THIN)  # C2 south window
    sctx.line((10500.0, 900.0), (10500.0, 2700.0), layer=L_THIN)
    # Axes 1 & 4
    sctx.line((0.0, -1200.0), (0.0, 4200.0), layer=L_CENTER)
    sctx.line((xs[-1], -1200.0), (xs[-1], 4200.0), layer=L_CENTER)
    _axis_bubble(sctx, 0.0, -1600.0, "1")
    _axis_bubble(sctx, xs[-1], -1600.0, "4")
    # Elevation marks
    _elev_mark(sctx, -1200.0, -300.0, "-0.300", right=False)
    _elev_mark(sctx, xs[-1] + 800.0, 0.0, "±0.000", right=True)
    _elev_mark(sctx, xs[-1] + 800.0, 900.0, "0.900", right=True)
    _elev_mark(sctx, xs[-1] + 800.0, 2700.0, "2.700", right=True)
    _elev_mark(sctx, xs[-1] + 800.0, 3600.0, "3.600", right=True)
    sctx.text("南立面图  1:100", (6450.0, -2400.0), height=480.0, layer=L_DIM)
    sctx.line((4200.0, -2750.0), (8700.0, -2750.0), layer=L_THICK)

    # --- 3. 西立面图 (top-right) ---
    wctx = DrawCtx(msp, 25800.0, 19200.0, scale=1.0)
    w_len = ys[-1] + 240.0  # 9540
    wctx.line((-1200.0, -300.0), (w_len + 1200.0, -300.0), layer=L_THICK)
    wctx.rect(0.0, -300.0, w_len, 3900.0, layer=L_MEDIUM)
    wctx.rect(-300.0, 3600.0, w_len + 600.0, 100.0, layer=L_THICK)
    wctx.rect(2500.0, 900.0, 1800.0, 1800.0, layer=L_THIN)
    wctx.line((3400.0, 900.0), (3400.0, 2700.0), layer=L_THIN)
    wctx.line((120.0, -1200.0), (120.0, 4200.0), layer=L_CENTER)
    wctx.line((w_len - 120.0, -1200.0), (w_len - 120.0, 4200.0), layer=L_CENTER)
    _axis_bubble(wctx, 120.0, -1600.0, "E")
    _axis_bubble(wctx, w_len - 120.0, -1600.0, "A")
    _arch_dim(wctx, (0.0, 3700.0), (1500.0, 3700.0), 800.0)
    wctx.text("西立面图  1:100", (w_len / 2, -2400.0), height=480.0, layer=L_DIM)
    wctx.line((w_len / 2 - 2200.0, -2750.0), (w_len / 2 + 2200.0, -2750.0), layer=L_THICK)

    # Notes (说明)
    nctx = DrawCtx(msp, 25800.0, 11800.0, scale=1.0)
    notes = [
        "说明：",
        "1. 屋面板厚 100mm；",
        "2. 屋面板飘出外墙 300mm；",
        "3. 墙厚均为 240mm。",
    ]
    for idx, line_txt in enumerate(notes):
        nctx.text(line_txt, (0.0, -idx * 650.0), height=340.0, layer=L_DIM, align=TextEntityAlignment.MIDDLE_LEFT)


def _draw_sheet2_p86_plan_and_details(msp):
    """Sheet 2: 习题册 P86 — 二层平面图 1:100 + 详图 ① 1:20 + 详图 ② 1:20."""
    # --- 1. 二层平面图 1:100 (left) ---
    pctx = DrawCtx(msp, 6600.0, 7200.0, scale=1.0)
    # Axes 1..4: 3300 + 3300 + 2400? Wait: read exact P86 photo!
    # Bottom axis dims: 1->2 = 3300, 2->3 = 3300+2400=5700? Look at P86:
    # 1->2: 3300, 2->(mid): 3300, (mid)->3: 2400, 3->(mid): 3300, ->4: 3000 -> total 15300 + 180 = 15480!
    xs = [0.0, 3300.0, 9000.0, 15300.0]   # 1, 2, 3, 4 (3300 + 5700 + 6300 = 15300; outer walls ±90 => 15480)
    ys = [0.0, 3000.0, 7800.0, 12300.0]   # A, B, C, D (3000 + 4800 + 4500 = 12300; outer ±90 => 12390/9480)

    for label, x in zip(["1", "2", "3", "4"], xs):
        pctx.line((x, -2600.0), (x, ys[-1] + 2400.0), layer=L_CENTER)
        _axis_bubble(pctx, x, -3000.0, label)
        _axis_bubble(pctx, x, ys[-1] + 2800.0, label)
    for label, y in zip(["A", "B", "C", "D"], ys):
        pctx.line((-2400.0, y), (xs[-1] + 2200.0, y), layer=L_CENTER)
        _axis_bubble(pctx, -2800.0, y, label)
        _axis_bubble(pctx, xs[-1] + 2600.0, y, label)

    # Outer & inner walls (180mm walls: ±90mm from axis)
    _wall_h(pctx, xs[0], xs[3], ys[3], t=180.0)   # D: 1-4
    _wall_h(pctx, xs[0], xs[3], ys[1], t=180.0)   # B: 1-4
    _wall_v(pctx, xs[0], ys[1], ys[3], t=180.0)   # 1: B-D (露台 left edge)
    _wall_v(pctx, xs[1], ys[1], ys[3], t=180.0)   # 2: B-D
    _wall_v(pctx, xs[2], ys[1], ys[3], t=180.0)   # 3: B-D
    _wall_v(pctx, xs[3], ys[1], ys[3], t=180.0)   # 4: B-D
    # Additional partitions from P86
    _wall_v(pctx, 6600.0, ys[1], ys[3], t=180.0)   # stair left wall
    _wall_v(pctx, 12300.0, ys[1], ys[3], t=180.0)  # right room divider
    _wall_h(pctx, xs[1], xs[3], ys[2], t=180.0)    # C: corridor/room split
    _wall_h(pctx, xs[1], 6600.0, ys[2] + 1500.0, t=180.0)  # toilet divider
    _wall_v(pctx, 4950.0, ys[2] + 1500.0, ys[3], t=180.0)  # 2 toilets

    # South balcony (Axis A-B, x=6600..12300)
    pctx.rect(6600.0, ys[0], 5700.0, ys[1] - ys[0], layer=L_MEDIUM)
    pctx.text("3.600", (9450.0, 1500.0), height=320.0, layer=L_DIM)

    # Staircase (x=6600..9000, y=ys[1]..ys[2]) with 11 treads x 270mm = 2970mm
    pctx.rect(6690.0, ys[1] + 1390.0, 2220.0, 2970.0, layer=L_THIN)
    pctx.line((7800.0, ys[1] + 1390.0), (7800.0, ys[1] + 1390.0 + 2970.0), layer=L_THIN)
    for step_i in range(1, 11):
        yy = ys[1] + 1390.0 + step_i * 270.0
        pctx.line((6690.0, yy), (8910.0, yy), layer=L_THIN)
    pctx.text("下", (8350.0, ys[2] + 550.0), height=300.0, layer=L_DIM)

    # Windows on D and B
    _window_h(pctx, 3750.0, 4650.0, ys[3], t=180.0)    # C4
    _window_h(pctx, 5250.0, 6150.0, ys[3], t=180.0)    # C4
    _window_h(pctx, 9450.0, 11850.0, ys[3], t=180.0)   # C1
    _window_h(pctx, 12900.0, 14700.0, ys[3], t=180.0)  # C2
    _window_h(pctx, 3750.0, 6150.0, ys[1], t=180.0)    # C1 south
    _window_h(pctx, 12900.0, 14700.0, ys[1], t=180.0)  # C2 south
    _window_v(pctx, xs[3], 4400.0, 6200.0, t=180.0)    # C2 east
    _window_v(pctx, xs[3], 8500.0, 10300.0, t=180.0)   # C2 east

    # Room labels
    for txt, pos in [
        ("露台", (1650.0, 5600.0)),
        ("3.450", (1650.0, 10200.0)),
        ("卫生间", (4125.0, 11400.0)),
        ("卫生间", (5775.0, 11400.0)),
        ("宿舍", (4950.0, 5200.0)),
        ("宿舍", (10650.0, 10600.0)),
        ("宿舍", (13800.0, 10600.0)),
        ("宿舍", (10650.0, 5200.0)),
        ("宿舍", (13800.0, 5200.0)),
        ("3.600", (10400.0, 8400.0)),
    ]:
        pctx.text(txt, pos, height=300.0, layer=L_DIM)

    # Bottom & top dimension chains
    _arch_dim(pctx, (0.0, ys[0]), (3300.0, ys[0]), -1100.0)
    _arch_dim(pctx, (3300.0, ys[0]), (6600.0, ys[0]), -1100.0)
    _arch_dim(pctx, (6600.0, ys[0]), (9000.0, ys[0]), -1100.0)
    _arch_dim(pctx, (9000.0, ys[0]), (12300.0, ys[0]), -1100.0)
    _arch_dim(pctx, (12300.0, ys[0]), (15300.0, ys[0]), -1100.0)
    _arch_dim(pctx, (-90.0, ys[0]), (15390.0, ys[0]), -1850.0)

    _arch_dim(pctx, (xs[0], ys[0]), (xs[0], ys[1]), -1100.0, vertical=True)
    _arch_dim(pctx, (xs[0], ys[1]), (xs[0], ys[2]), -1100.0, vertical=True)
    _arch_dim(pctx, (xs[0], ys[2]), (xs[0], ys[3]), -1100.0, vertical=True)
    _arch_dim(pctx, (xs[0], ys[0]), (xs[0], ys[3] + 90.0), -1850.0, vertical=True)

    # North arrow (bottom-left)
    pctx.circle((-3200.0, -2400.0), 900.0, layer=L_THIN)
    pctx.poly([(-3200.0, -1500.0), (-3450.0, -3300.0), (-3200.0, -3050.0), (-2950.0, -3300.0)], closed=True, layer=L_THICK)

    pctx.text("二层平面图  1:100", (7650.0, -4200.0), height=520.0, layer=L_DIM)
    pctx.line((4800.0, -4550.0), (10500.0, -4550.0), layer=L_THICK)

    # --- 2. 详图 ② 1:20 (top-right, scaled 5x relative to 1:100 so it's readable at 1:20 on 100x sheet!) ---
    # On a 100x sheet, 1:20 detail = 5x drawing scale!
    d2 = DrawCtx(msp, 29800.0, 22400.0, scale=4.8)
    # Concrete canopy/eave L-beam + upturned curb (120 wide, 300 tall + 100 slab + 300 drop, 180+180 wall)
    d2_poly = [
        (0.0, 0.0),
        (180.0, 0.0),
        (180.0, 300.0),
        (480.0, 300.0),
        (480.0, 400.0),
        (120.0, 400.0),
        (120.0, 700.0),
        (0.0, 700.0),
        (0.0, 400.0),
        (-300.0, 400.0),
        (-300.0, 700.0),
        (-180.0, 700.0),
        (-180.0, 500.0),
        (0.0, 500.0),
    ]
    d2.poly(d2_poly, closed=True, layer=L_THICK)
    d2.hatch_poly([d2_poly], pattern="ANSI31", scale=12.0, layer=L_HATCH)
    # Dimensions in true mm labels
    d2.line((-380.0, 0.0), (-380.0, 700.0), layer=L_DIM)
    d2.text("300", (-450.0, 150.0), height=55.0, layer=L_DIM, rotation=90.0)
    d2.text("100", (-450.0, 350.0), height=55.0, layer=L_DIM, rotation=90.0)
    d2.text("300", (-450.0, 550.0), height=55.0, layer=L_DIM, rotation=90.0)
    d2.text("120", (60.0, 780.0), height=55.0, layer=L_DIM)
    d2.text("180", (90.0, -90.0), height=55.0, layer=L_DIM)
    d2.circle((100.0, -360.0), 130.0, layer=L_THICK)
    d2.text("2", (100.0, -360.0), height=110.0, layer=L_DIM)
    d2.text("1:20", (360.0, -360.0), height=80.0, layer=L_DIM)

    # --- 3. 详图 ① 1:20 (middle-right: 女儿墙 + 露台板 3.450, 1000 parapet, 100 slab, 600 drop, 280 coping) ---
    d1 = DrawCtx(msp, 29800.0, 12800.0, scale=4.2)
    # Parapet wall (x: 0..180, y: -600..1000) + coping overhang (-100..180, y: 900..1000) + terrace slab (180..900, y: 0..100)
    wall_poly = [
        (0.0, -600.0),
        (180.0, -600.0),
        (180.0, 0.0),
        (900.0, 0.0),
        (900.0, 100.0),
        (180.0, 100.0),
        (180.0, 1000.0),
        (-100.0, 1000.0),
        (-100.0, 900.0),
        (0.0, 900.0),
    ]
    d1.poly(wall_poly, closed=True, layer=L_THICK)
    d1.hatch_poly([wall_poly], pattern="ANSI31", scale=14.0, layer=L_HATCH)
    d1.line((90.0, -750.0), (90.0, 1150.0), layer=L_CENTER)
    # Elevation 3.450 on terrace slab
    d1.text("3.450", (580.0, 220.0), height=65.0, layer=L_DIM)
    # Dimensions
    d1.line((-260.0, -600.0), (-260.0, 1000.0), layer=L_DIM)
    d1.text("600", (-330.0, -300.0), height=60.0, layer=L_DIM, rotation=90.0)
    d1.text("100", (-330.0, 50.0), height=60.0, layer=L_DIM, rotation=90.0)
    d1.text("900", (-330.0, 500.0), height=60.0, layer=L_DIM, rotation=90.0)
    d1.text("1000", (-450.0, 500.0), height=60.0, layer=L_DIM, rotation=90.0)
    d1.text("280", (40.0, 1120.0), height=60.0, layer=L_DIM)
    d1.text("90", (135.0, -720.0), height=55.0, layer=L_DIM)
    d1.circle((100.0, -960.0), 140.0, layer=L_THICK)
    d1.text("1", (100.0, -960.0), height=115.0, layer=L_DIM)
    d1.text("1:20", (380.0, -960.0), height=85.0, layer=L_DIM)


def build_hw12_1(out_dir: Path) -> list[Path]:
    """Build 第12-1次作业: 2 A3 sheets scaled 100x, show_lineweight=False."""
    folder = out_dir / "第12-1次作业"
    outputs: list[Path] = []

    # Sheet 1: 首层平面图 + 南立面图 + 西立面图
    doc1 = new_cad_doc(ltscale=100.0)
    msp1 = doc1.modelspace()
    _draw_a3_100x(msp1, drawing_no="12-1")
    _draw_sheet1_residential(msp1)
    dxf1 = folder / f"第12-1次作业_1_{STUDENT_FILE_TAG}.dxf"
    png1 = folder / f"第12-1次作业_1_{STUDENT_FILE_TAG}.png"
    save_and_render(doc1, dxf1, png1, show_lineweight=False)
    outputs.extend([dxf1, png1])

    # Sheet 2: 习题册 P86 二层平面图 + 详图 ① ②
    doc2 = new_cad_doc(ltscale=100.0)
    msp2 = doc2.modelspace()
    _draw_a3_100x(msp2, drawing_no="12-2")
    _draw_sheet2_p86_plan_and_details(msp2)
    dxf2 = folder / f"第12-1次作业_2_{STUDENT_FILE_TAG}.dxf"
    png2 = folder / f"第12-1次作业_2_{STUDENT_FILE_TAG}.png"
    save_and_render(doc2, dxf2, png2, show_lineweight=False)
    outputs.extend([dxf2, png2])

    return outputs
