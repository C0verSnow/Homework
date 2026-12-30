"""Shared white-background GB-style CAD sheet helpers for workbook assignments (作业5 - 作业14).

Provides clean A3 frames (with GB center marks, zero fake Chinese handwriting),
flexible grid layouts (2x2, 3x2, 2x1, 1x2), projection axes (X/Z/O/YH/YW + 45-deg miter),
projection point dots, and standard 3-view construction guides.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence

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


def new_wb_sheet(
    page_tag: str,
    rows: int = 2,
    cols: int = 2,
    ltscale: float = 0.6,
):
    """Create an A3 white-background workbook CAD sheet with rows x cols cells.

    Returns (doc, msp, cells) where cells[r][c] = (x0, y0, x1, y1), r=0 is top row.
    """
    doc = new_cad_doc(ltscale=ltscale)
    msp = doc.modelspace()
    ix0, iy0, ix1, iy1 = draw_a3_frame(msp)
    cx = (ix0 + ix1) / 2.0
    cy = (iy0 + iy1) / 2.0
    ctx = DrawCtx(msp, 0.0, 0.0)

    # GB centering marks on 4 edges
    mark_in = 5.0
    ctx.line((cx, iy1 + 5.0), (cx, iy1 - mark_in), layer=L_THICK)
    ctx.line((cx, iy0 - 5.0), (cx, iy0 + mark_in), layer=L_THICK)
    ctx.line((ix0 - 5.0, cy), (ix0 + mark_in, cy), layer=L_THICK)
    ctx.line((ix1 + 5.0, cy), (ix1 - mark_in, cy), layer=L_THICK)

    # Grid dividers
    cw = (ix1 - ix0) / cols
    ch = (iy1 - iy0) / rows
    for c in range(1, cols):
        xv = ix0 + c * cw
        ctx.line((xv, iy0), (xv, iy1), layer=L_THIN)
    for r in range(1, rows):
        yv = iy1 - r * ch
        ctx.line((ix0, yv), (ix1, yv), layer=L_THIN)

    # Minimal ASCII page code at bottom-right corner
    ctx.text(
        page_tag,
        (ix1 - 6.0, iy0 + 4.0),
        height=3.6,
        layer=L_DIM,
        align=TextEntityAlignment.BOTTOM_RIGHT,
    )

    cells: list[list[tuple[float, float, float, float]]] = []
    for r in range(rows):
        row_cells = []
        y_top = iy1 - r * ch
        y_bot = y_top - ch
        for c in range(cols):
            x_left = ix0 + c * cw
            x_right = x_left + cw
            row_cells.append((x_left, y_bot, x_right, y_top))
        cells.append(row_cells)

    return doc, msp, cells


def cell_label(msp, cell: tuple[float, float, float, float], label: str):
    """Place a clean numeric question index (e.g. '1.') at top-left of a cell."""
    x0, _, _, y1 = cell
    ctx = DrawCtx(msp, x0, y1)
    ctx.text(
        label,
        (7.0, -8.0),
        height=5.0,
        layer=L_DIM,
        align=TextEntityAlignment.TOP_LEFT,
    )


def draw_axes_3p(
    ctx: DrawCtx,
    ox: float,
    oy: float,
    lx: float = 55.0,
    lz: float = 48.0,
    ly: float = 45.0,
    show_miter: bool = True,
    show_labels: bool = True,
):
    """Draw X, Z, YH, YW projection axes centered at (ox, oy) with optional 45-deg miter."""
    ctx.line((ox - lx, oy), (ox + ly, oy), layer=L_THIN)
    ctx.line((ox, oy - ly), (ox, oy + lz), layer=L_THIN)
    if show_miter:
        ctx.line((ox, oy), (ox + ly * 0.92, oy - ly * 0.92), layer=L_THIN)
    if show_labels:
        ctx.text("X", (ox - lx - 3.5, oy), height=3.8, layer=L_DIM)
        ctx.text("Z", (ox, oy + lz + 3.8), height=3.8, layer=L_DIM)
        ctx.text("O", (ox + 3.0, oy + 3.0), height=3.4, layer=L_DIM)
        ctx.text("YW", (ox + ly + 4.5, oy), height=3.6, layer=L_DIM)
        ctx.text("YH", (ox + 4.2, oy - ly - 1.5), height=3.6, layer=L_DIM)


def plot_point_3p(
    ctx: DrawCtx,
    ox: float,
    oy: float,
    x: float,
    y: float,
    z: float,
    name: str,
    scale: float = 1.0,
    dot_r: float = 0.85,
    guides: bool = True,
):
    """Plot 3 projections of a 3D point (x, y, z) relative to axes origin (ox, oy)."""
    pv = (ox - x * scale, oy + z * scale)
    ph = (ox - x * scale, oy - y * scale)
    pw = (ox + y * scale, oy + z * scale)
    pm = (ox + y * scale, oy - y * scale)
    if guides:
        ctx.line(pv, ph, layer=L_THIN)
        ctx.line(pv, pw, layer=L_THIN)
        ctx.line(ph, pm, layer=L_THIN)
        ctx.line(pm, pw, layer=L_THIN)
    for pt, lbl, dx, dy in (
        (pv, f"{name}'", -3.2, 2.8),
        (ph, name, -3.2, -3.4),
        (pw, f"{name}''", 3.6, 2.8),
    ):
        draw_dot(ctx, pt, lbl, dx=dx, dy=dy, r=dot_r)
    return pv, ph, pw


def draw_dot(
    ctx: DrawCtx,
    pt: tuple[float, float],
    label: str = "",
    dx: float = 3.0,
    dy: float = 2.6,
    r: float = 0.85,
    height: float = 3.6,
):
    """Draw a clean small circle dot with optional lowercase projection label."""
    ctx.circle(pt, r, layer=L_THICK)
    ctx.circle(pt, r * 0.45, layer=L_THICK)
    if label:
        ctx.text(label, (pt[0] + dx, pt[1] + dy), height=height, layer=L_DIM)


def draw_3view_guides(
    ctx: DrawCtx,
    fx: float,
    fy: float,
    L: float,
    H: float,
    W: float,
    gap: float = 16.0,
    with_axes: bool = False,
):
    """Draw 45-deg miter & alignment guides for Front [fx..fx+L, fy..fy+H], Top [fx..fx+L, fy-gap-W..fy-gap], Left [fx+L+gap..+W, fy..fy+H]."""
    ox = fx + L + gap / 2.0
    oy = fy - gap / 2.0
    if with_axes:
        draw_axes_3p(ctx, ox, oy, lx=L + gap / 2.0 + 10.0, lz=H + gap / 2.0 + 10.0, ly=W + gap / 2.0 + 10.0)
    else:
        ctx.line((fx, fy), (fx, fy - gap), layer=L_THIN)
        ctx.line((fx + L, fy), (fx + L, fy - gap), layer=L_THIN)
        ctx.line((fx + L, fy), (fx + L + gap, fy), layer=L_THIN)
        ctx.line((fx + L, fy + H), (fx + L + gap, fy + H), layer=L_THIN)
        tx0, tx1 = fx + L + gap, fx + L + gap + W
        ty0, ty1 = fy - gap, fy - gap - W
        ctx.line((ox, oy), (tx1 + 3.0, ty1 - 3.0), layer=L_THIN)
        ctx.line((fx + L, ty0), (tx0, ty0), layer=L_THIN)
        ctx.line((tx0, ty0), (tx0, fy), layer=L_THIN)
        ctx.line((fx + L, ty1), (tx1, ty1), layer=L_THIN)
        ctx.line((tx1, ty1), (tx1, fy), layer=L_THIN)


def draw_sampled_curve(
    ctx: DrawCtx,
    pts: Sequence[tuple[float, float]],
    layer: str = L_THICK,
    closed: bool = False,
):
    if len(pts) >= 2:
        ctx.poly(pts, closed=closed, layer=layer)


def save_wb_sheet(doc, out_dir: Path, hw_name: str, page_code: str) -> list[Path]:
    folder = out_dir / hw_name
    dxf = folder / f"{hw_name}_{page_code}_CAD_{STUDENT_FILE_TAG}.dxf"
    png = folder / f"{hw_name}_{page_code}_CAD_{STUDENT_FILE_TAG}.png"
    save_and_render(doc, dxf, png, show_lineweight=True, dpi=200, white_bg=True)
    return [dxf, png]
