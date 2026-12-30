"""White-background GB-style CAD sheet generator for 作业5 (习题册 P07, P08, P09).

Generates clean vector DXF drawings and white-background black-line PNG sheets
with exact projection alignment (长对正、高平齐、宽相等), standard GB lineweights,
and zero synthetic Chinese handwriting.
"""

from __future__ import annotations

from pathlib import Path

from ezdxf.enums import TextEntityAlignment

from cad_lib import (
    L_CENTER,
    L_DIM,
    L_HIDDEN,
    L_THICK,
    L_THIN,
    STUDENT_FILE_TAG,
    DrawCtx,
    draw_a3_frame,
    new_cad_doc,
    save_and_render,
)


def _draw_a3_2x2_sheet(msp, page_tag: str):
    """Draw GB A3 frame with center marks and 2x2 problem grid (no fake handwriting)."""
    ix0, iy0, ix1, iy1 = draw_a3_frame(msp)
    cx = (ix0 + ix1) / 2.0
    cy = (iy0 + iy1) / 2.0
    ctx = DrawCtx(msp, 0.0, 0.0)

    # 2x2 grid divider lines
    ctx.line((ix0, cy), (ix1, cy), layer=L_THIN)
    ctx.line((cx, iy0), (cx, iy1), layer=L_THIN)

    # Standard GB centering marks on four inner frame edges
    mark_in = 5.0
    ctx.line((cx, iy1 + 5.0), (cx, iy1 - mark_in), layer=L_THICK)
    ctx.line((cx, iy0 - 5.0), (cx, iy0 + mark_in), layer=L_THICK)
    ctx.line((ix0 - 5.0, cy), (ix0 + mark_in, cy), layer=L_THICK)
    ctx.line((ix1 + 5.0, cy), (ix1 - mark_in, cy), layer=L_THICK)

    # Minimal corner sheet code (ASCII only, no fake Chinese text)
    ctx.text(
        page_tag,
        (ix1 - 8.0, iy0 + 5.0),
        height=4.0,
        layer=L_DIM,
        align=TextEntityAlignment.BOTTOM_RIGHT,
    )
    return ix0, iy0, ix1, iy1, cx, cy


def _draw_cell_index(msp, x0: float, y1: float, label: str):
    ctx = DrawCtx(msp, x0, y1)
    ctx.text(
        label,
        (8.0, -9.0),
        height=5.5,
        layer=L_DIM,
        align=TextEntityAlignment.TOP_LEFT,
    )


def _draw_three_view_guides(
    ctx: DrawCtx,
    fx: float,
    fy: float,
    L: float,
    H: float,
    W: float,
    gap_y: float,
    gap_x: float,
    with_axes: bool = False,
):
    """Draw thin 45-degree miter projection guides (or X/Z/YH/YW axes) for a 3-view layout.

    Front view sits at [fx, fx+L] x [fy, fy+H].
    Top view sits at [fx, fx+L] x [fy-gap_y-W, fy-gap_y].
    Left view sits at [fx+L+gap_x, fx+L+gap_x+W] x [fy, fy+H].
    """
    # Miter origin O so top view front/back (y = fy-gap_y .. fy-gap_y-W) maps to left view (x = fx+L+gap_x .. +W)
    # Wait: top view back edge (closest to front view) is at y_back = fy - gap_y,
    # and in left view the back edge is at x_back = fx + L + gap_x (left side of left view).
    # For a 45-deg line going down-right from (ox, oy): x - ox = oy - y
    # Choosing oy = fy - gap_y/2 and ox = fx + L + gap_x/2 when gap_x == gap_y guarantees exact 45-deg transfer!
    ox = fx + L + gap_x / 2.0
    oy = fy - gap_y / 2.0

    if with_axes:
        # X, Z, YH, YW projection axes + 45-deg miter line
        ctx.line((fx - 12.0, oy), (fx + L + gap_x + W + 12.0, oy), layer=L_THIN)
        ctx.line((ox, fy - gap_y - W - 10.0), (ox, fy + H + 12.0), layer=L_THIN)
        ctx.line((ox, oy), (ox + gap_x / 2.0 + W + 8.0, oy - (gap_y / 2.0 + W + 8.0)), layer=L_THIN)
        ctx.text("X", (fx - 15.0, oy), height=4.2, layer=L_DIM)
        ctx.text("Z", (ox, fy + H + 15.5), height=4.2, layer=L_DIM)
        ctx.text("O", (ox + 3.5, oy + 3.5), height=3.8, layer=L_DIM)
        ctx.text("YW", (fx + L + gap_x + W + 16.5, oy), height=4.0, layer=L_DIM)
        ctx.text("YH", (ox + 4.5, fy - gap_y - W - 11.0), height=4.0, layer=L_DIM)
    else:
        # Subtle projection alignment lines (thin)
        ctx.line((fx, fy), (fx, fy - gap_y), layer=L_THIN)
        ctx.line((fx + L, fy), (fx + L, fy - gap_y), layer=L_THIN)
        ctx.line((fx + L, fy), (fx + L + gap_x, fy), layer=L_THIN)
        ctx.line((fx + L, fy + H), (fx + L + gap_x, fy + H), layer=L_THIN)
        # 45-deg miter line + width transfer lines
        tx_back = fx + L + gap_x
        tx_front = fx + L + gap_x + W
        ty_back = fy - gap_y
        ty_front = fy - gap_y - W
        ctx.line((ox, oy), (tx_front + 4.0, ty_front - 4.0), layer=L_THIN)
        ctx.line((fx + L, ty_back), (tx_back, ty_back), layer=L_THIN)
        ctx.line((tx_back, ty_back), (tx_back, fy), layer=L_THIN)
        ctx.line((fx + L, ty_front), (tx_front, ty_front), layer=L_THIN)
        ctx.line((tx_front, ty_front), (tx_front, fy), layer=L_THIN)


# ---------------------------------------------------------------------------
# P07: 2-1 Projection diagrams (figures + lowercase projection labels only)
# ---------------------------------------------------------------------------

def build_hw5_p07(folder: Path) -> list[Path]:
    doc = new_cad_doc(ltscale=0.6)
    msp = doc.modelspace()
    ix0, iy0, ix1, iy1, cx, cy = _draw_a3_2x2_sheet(msp, "HW5-P07")

    # Top-Left cell intentionally left blank (workbook '例' example is not redrawn)

    # Q1 (Top-Right): Front view of U-slot block (P=U-face, Q=left top edge, AB=right top depth edge)
    _draw_cell_index(msp, cx, iy1, "1.")
    c1 = DrawCtx(msp, cx + 52.0, cy + 42.0)
    c1.poly(
        [
            (0.0, 0.0),
            (88.0, 0.0),
            (88.0, 54.0),
            (60.0, 54.0),
            (60.0, 26.0),
            (28.0, 26.0),
            (28.0, 54.0),
            (0.0, 54.0),
        ],
        closed=True,
    )
    c1.text("p'", (44.0, 13.0), height=5.0)
    c1.text("q'", (14.0, 60.0), height=5.0)
    c1.text("a'(b')", (98.0, 56.0), height=4.8)

    # Q2 (Bottom-Left): Top view of stepped block with left front recess
    _draw_cell_index(msp, ix0, cy, "2.")
    c2 = DrawCtx(msp, ix0 + 50.0, iy0 + 42.0)
    # Outer perimeter: total width 90, depth 54; right riser width 32; left low step has front notch
    c2.poly(
        [
            (0.0, 0.0),
            (90.0, 0.0),
            (90.0, 54.0),
            (0.0, 54.0),
        ],
        closed=True,
    )
    # Vertical step edge between left low platform (x=0..58) and right high riser (x=58..90)
    c2.line((58.0, 0.0), (58.0, 54.0), layer=L_THICK)
    # Small left-front step recess shown on Q2 isometric
    c2.poly([(0.0, 18.0), (24.0, 18.0), (24.0, 34.0), (0.0, 34.0)], closed=False, layer=L_THICK)
    c2.text("p", (40.0, 27.0), height=5.0)
    c2.text("q", (45.0, -7.0), height=5.0)
    c2.text("a", (95.0, 0.0), height=5.0)
    c2.text("b", (95.0, 54.0), height=5.0)

    # Q3 (Bottom-Right): Top view of block with inverted-U top face P and front inclined ramp Q
    _draw_cell_index(msp, cx, cy, "3.")
    c3 = DrawCtx(msp, cx + 52.0, iy0 + 42.0)
    c3.rect(0.0, 0.0, 88.0, 54.0, layer=L_THICK)
    # Front inclined plane Q projection (central front rectangle)
    c3.poly([(28.0, 0.0), (28.0, 34.0), (60.0, 34.0), (60.0, 0.0)], closed=False, layer=L_THICK)
    c3.text("p", (14.0, 42.0), height=5.0)
    c3.text("q", (44.0, 17.0), height=5.0)
    c3.text("a(b)", (97.0, 0.0), height=4.8)

    dxf = folder / f"作业5_P07_CAD_{STUDENT_FILE_TAG}.dxf"
    png = folder / f"作业5_P07_CAD_{STUDENT_FILE_TAG}.png"
    save_and_render(doc, dxf, png, show_lineweight=True, dpi=220, white_bg=True)
    return [dxf, png]


# ---------------------------------------------------------------------------
# P08: 2-2 Complete 3-views (all missing lines filled accurately)
# ---------------------------------------------------------------------------

def build_hw5_p08(folder: Path) -> list[Path]:
    doc = new_cad_doc(ltscale=0.6)
    msp = doc.modelspace()
    ix0, iy0, ix1, iy1, cx, cy = _draw_a3_2x2_sheet(msp, "HW5-P08")

    # Q1 (Top-Left): Base slab + sloped-left / vertical-right upper block
    _draw_cell_index(msp, ix0, iy1, "1.")
    c1 = DrawCtx(msp, ix0 + 36.0, cy + 16.0)
    L, H, W, gap = 64.0, 42.0, 36.0, 18.0
    fx, fy = 0.0, W + gap
    h_step = 20.0
    x1, x2, x3 = 16.0, 36.0, 50.0
    _draw_three_view_guides(c1, fx, fy, L, H, W, gap, gap)
    # Front view
    c1.poly(
        [(0, fy), (L, fy), (L, fy + h_step), (x3, fy + h_step), (x3, fy + H), (x2, fy + H), (x1, fy + h_step), (0, fy + h_step)],
        closed=True,
    )
    # Top view (outer rect + 3 vertical solid lines aligned with x1, x2, x3)
    c1.rect(0.0, 0.0, L, W)
    for xv in (x1, x2, x3):
        c1.line((xv, 0.0), (xv, W), layer=L_THICK)
        c1.line((xv, fy), (xv, W), layer=L_THIN)
    # Left view (outer rect + 1 visible horizontal solid line at h_step)
    lx = L + gap
    c1.rect(lx, fy, W, H)
    c1.line((lx, fy + h_step), (lx + W, fy + h_step), layer=L_THICK)
    c1.line((L, fy + h_step), (lx, fy + h_step), layer=L_THIN)

    # Q2 (Top-Right): Rectangular block with front-to-back rectangular through-hole
    _draw_cell_index(msp, cx, iy1, "2.")
    c2 = DrawCtx(msp, cx + 36.0, cy + 16.0)
    L, H, W, gap = 62.0, 40.0, 36.0, 18.0
    fx, fy = 0.0, W + gap
    hx0, hx1 = 16.0, 46.0
    hy0, hy1 = 11.0, 29.0
    _draw_three_view_guides(c2, fx, fy, L, H, W, gap, gap)
    # Front view
    c2.rect(0.0, fy, L, H)
    c2.rect(hx0, fy + hy0, hx1 - hx0, hy1 - hy0)
    # Top view (2 vertical hidden dashed lines)
    c2.rect(0.0, 0.0, L, W)
    for xv in (hx0, hx1):
        c2.line((xv, 0.0), (xv, W), layer=L_HIDDEN)
        c2.line((xv, fy), (xv, W), layer=L_THIN)
    # Left view (2 horizontal hidden dashed lines)
    lx = L + gap
    c2.rect(lx, fy, W, H)
    for yv in (fy + hy0, fy + hy1):
        c2.line((lx, yv), (lx + W, yv), layer=L_HIDDEN)
        c2.line((L, yv), (lx, yv), layer=L_THIN)

    # Q3 (Bottom-Left): Base slab + central triangular rib sloping down to front edge
    _draw_cell_index(msp, ix0, cy, "3.")
    c3 = DrawCtx(msp, ix0 + 36.0, iy0 + 16.0)
    L, H, W, gap = 62.0, 44.0, 36.0, 18.0
    fx, fy = 0.0, W + gap
    h_base = 16.0
    rx0, rx1 = 22.0, 40.0
    _draw_three_view_guides(c3, fx, fy, L, H, W, gap, gap)
    # Front view (T-shape + continuous horizontal base-top line)
    c3.poly(
        [(0, fy), (L, fy), (L, fy + h_base), (rx1, fy + h_base), (rx1, fy + H), (rx0, fy + H), (rx0, fy + h_base), (0, fy + h_base)],
        closed=True,
    )
    c3.line((rx0, fy + h_base), (rx1, fy + h_base), layer=L_THICK)
    # Top view (outer rect + 2 vertical solid lines for rib sides)
    c3.rect(0.0, 0.0, L, W)
    for xv in (rx0, rx1):
        c3.line((xv, 0.0), (xv, W), layer=L_THICK)
        c3.line((xv, fy), (xv, W), layer=L_THIN)
    # Left view (base rect + right triangle rib + horizontal solid line at h_base)
    lx = L + gap
    c3.poly([(lx, fy), (lx + W, fy), (lx + W, fy + h_base), (lx, fy + H)], closed=True)
    c3.line((lx, fy + h_base), (lx + W, fy + h_base), layer=L_THICK)
    c3.line((L, fy + h_base), (lx, fy + h_base), layer=L_THIN)

    # Q4 (Bottom-Right): Rectangular block with front-left-top rectangular cutout
    _draw_cell_index(msp, cx, cy, "4.")
    c4 = DrawCtx(msp, cx + 36.0, iy0 + 16.0)
    L, H, W, gap = 62.0, 44.0, 34.0, 18.0
    fx, fy = 0.0, W + gap
    cut_x = 38.0
    cut_y = 22.0
    cut_d = 18.0  # depth from front edge (front is y=0 in top view, right side x=lx+W in left view)
    _draw_three_view_guides(c4, fx, fy, L, H, W, gap, gap)
    # Front view (full outer rect + top-left cutout step)
    c4.rect(0.0, fy, L, H)
    c4.poly([(0.0, fy + cut_y), (cut_x, fy + cut_y), (cut_x, fy + H)], closed=False)
    # Top view (full outer rect + front-left cutout step)
    c4.rect(0.0, 0.0, L, W)
    c4.poly([(0.0, cut_d), (cut_x, cut_d), (cut_x, 0.0)], closed=False)
    c4.line((cut_x, fy), (cut_x, W), layer=L_THIN)
    # Left view (full outer rect + front-top cutout step at top-right)
    lx = L + gap
    c4.rect(lx, fy, W, H)
    c4.poly([(lx + W - cut_d, fy + H), (lx + W - cut_d, fy + cut_y), (lx + W, fy + cut_y)], closed=False)
    c4.line((L, fy + cut_y), (lx, fy + cut_y), layer=L_THIN)

    dxf = folder / f"作业5_P08_CAD_{STUDENT_FILE_TAG}.dxf"
    png = folder / f"作业5_P08_CAD_{STUDENT_FILE_TAG}.png"
    save_and_render(doc, dxf, png, show_lineweight=True, dpi=220, white_bg=True)
    return [dxf, png]


# ---------------------------------------------------------------------------
# P09: 2-3 Draw full 3-views from isometrics (Q1-Q2 with projection axes)
# ---------------------------------------------------------------------------

def build_hw5_p09(folder: Path) -> list[Path]:
    doc = new_cad_doc(ltscale=0.6)
    msp = doc.modelspace()
    ix0, iy0, ix1, iy1, cx, cy = _draw_a3_2x2_sheet(msp, "HW5-P09")

    # Q1 (Top-Left): Base slab + rear-right sloped riser (with X/Z/YH/YW axes)
    _draw_cell_index(msp, ix0, iy1, "1.")
    c1 = DrawCtx(msp, ix0 + 36.0, cy + 18.0)
    L, H, W, gap = 60.0, 42.0, 34.0, 20.0
    fx, fy = 0.0, W + gap
    h_base = 16.0
    x_slope0, x_slope1 = 30.0, 44.0
    d_riser = 15.0  # rear thickness (adjacent to y=W in top view, x=lx in left view)
    _draw_three_view_guides(c1, fx, fy, L, H, W, gap, gap, with_axes=True)
    # Front view
    c1.poly(
        [(0, fy), (L, fy), (L, fy + H), (x_slope1, fy + H), (x_slope0, fy + h_base), (0, fy + h_base)],
        closed=True,
    )
    # Top view
    c1.rect(0.0, 0.0, L, W)
    c1.line((x_slope0, W - d_riser), (L, W - d_riser), layer=L_THICK)
    c1.line((x_slope0, W - d_riser), (x_slope0, W), layer=L_THICK)
    c1.line((x_slope1, W - d_riser), (x_slope1, W), layer=L_THICK)
    # Left view (L-shape: tall at rear x=lx..lx+d_riser, low at front)
    lx = L + gap
    c1.poly(
        [(lx, fy), (lx + W, fy), (lx + W, fy + h_base), (lx + d_riser, fy + h_base), (lx + d_riser, fy + H), (lx, fy + H)],
        closed=True,
    )

    # Q2 (Top-Right): Rectangular block with front-left-top step notch (with X/Z/YH/YW axes)
    _draw_cell_index(msp, cx, iy1, "2.")
    c2 = DrawCtx(msp, cx + 36.0, cy + 18.0)
    L, H, W, gap = 60.0, 42.0, 34.0, 20.0
    fx, fy = 0.0, W + gap
    nx, ny, nd = 34.0, 22.0, 17.0
    _draw_three_view_guides(c2, fx, fy, L, H, W, gap, gap, with_axes=True)
    # Front view
    c2.rect(0.0, fy, L, H)
    c2.poly([(0.0, fy + ny), (nx, fy + ny), (nx, fy + H)], closed=False)
    # Top view
    c2.rect(0.0, 0.0, L, W)
    c2.poly([(0.0, nd), (nx, nd), (nx, 0.0)], closed=False)
    # Left view
    lx = L + gap
    c2.rect(lx, fy, W, H)
    c2.poly([(lx + W - nd, fy + H), (lx + W - nd, fy + ny), (lx + W, fy + ny)], closed=False)

    # Q3 (Bottom-Left): Block with central semicircular top trough
    _draw_cell_index(msp, ix0, cy, "3.")
    c3 = DrawCtx(msp, ix0 + 36.0, iy0 + 16.0)
    L, H, W, gap = 64.0, 42.0, 34.0, 18.0
    fx, fy = 0.0, W + gap
    r_arc = 16.0
    xc = L / 2.0
    _draw_three_view_guides(c3, fx, fy, L, H, W, gap, gap)
    # Front view
    c3.poly([(xc - r_arc, fy + H), (0.0, fy + H), (0.0, fy), (L, fy), (L, fy + H), (xc + r_arc, fy + H)], closed=False)
    c3.arc((xc, fy + H), r_arc, 180.0, 360.0, layer=L_THICK)
    c3.line((xc, fy - 4.0), (xc, fy + H + 5.0), layer=L_CENTER)
    c3.line((xc - r_arc - 4.0, fy + H), (xc + r_arc + 4.0, fy + H), layer=L_CENTER)
    # Top view
    c3.rect(0.0, 0.0, L, W)
    c3.line((xc - r_arc, 0.0), (xc - r_arc, W), layer=L_THICK)
    c3.line((xc + r_arc, 0.0), (xc + r_arc, W), layer=L_THICK)
    c3.line((xc, -4.0), (xc, W + 4.0), layer=L_CENTER)
    # Left view (hidden line at trough bottom fy + H - r_arc)
    lx = L + gap
    c3.rect(lx, fy, W, H)
    c3.line((lx, fy + H - r_arc), (lx + W, fy + H - r_arc), layer=L_HIDDEN)
    c3.line((L, fy + H - r_arc), (lx, fy + H - r_arc), layer=L_THIN)

    # Q4 (Bottom-Right): Isosceles trapezoidal prism with central vertical U-slot
    _draw_cell_index(msp, cx, cy, "4.")
    c4 = DrawCtx(msp, cx + 36.0, iy0 + 16.0)
    L, H, W, gap = 64.0, 42.0, 34.0, 18.0
    fx, fy = 0.0, W + gap
    top_in = 12.0  # horizontal inset of trapezoid top corners from base ends
    slot_w = 18.0
    slot_d = 20.0
    xc = L / 2.0
    sx0, sx1 = xc - slot_w / 2.0, xc + slot_w / 2.0
    _draw_three_view_guides(c4, fx, fy, L, H, W, gap, gap)
    # Front view
    c4.poly(
        [
            (0.0, fy),
            (L, fy),
            (L - top_in, fy + H),
            (sx1, fy + H),
            (sx1, fy + H - slot_d),
            (sx0, fy + H - slot_d),
            (sx0, fy + H),
            (top_in, fy + H),
        ],
        closed=True,
    )
    c4.line((xc, fy - 4.0), (xc, fy + H + 5.0), layer=L_CENTER)
    # Top view (4 vertical solid lines aligned with top corners & slot walls)
    c4.rect(0.0, 0.0, L, W)
    for xv in (top_in, sx0, sx1, L - top_in):
        c4.line((xv, 0.0), (xv, W), layer=L_THICK)
        c4.line((xv, fy), (xv, W), layer=L_THIN)
    c4.line((xc, -4.0), (xc, W + 4.0), layer=L_CENTER)
    # Left view (hidden line at slot bottom fy + H - slot_d)
    lx = L + gap
    c4.rect(lx, fy, W, H)
    c4.line((lx, fy + H - slot_d), (lx + W, fy + H - slot_d), layer=L_HIDDEN)
    c4.line((L, fy + H - slot_d), (lx, fy + H - slot_d), layer=L_THIN)

    dxf = folder / f"作业5_P09_CAD_{STUDENT_FILE_TAG}.dxf"
    png = folder / f"作业5_P09_CAD_{STUDENT_FILE_TAG}.png"
    save_and_render(doc, dxf, png, show_lineweight=True, dpi=220, white_bg=True)
    return [dxf, png]


def build_hw5_cad_sheets(out_dir: Path) -> list[Path]:
    folder = out_dir / "作业5"
    outputs: list[Path] = []
    outputs.extend(build_hw5_p07(folder))
    outputs.extend(build_hw5_p08(folder))
    outputs.extend(build_hw5_p09(folder))
    return outputs


if __name__ == "__main__":
    root = Path(__file__).resolve().parent / "output"
    for p in build_hw5_cad_sheets(root):
        print(f"Generated: {p}")
