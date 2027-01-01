"""Pure CAD (ezdxf) Blank Electronic Workbook Engine (A4 Landscape, GB Standards).

Draws clean vector DXF sheets and compiles them directly into a pure-vector PDF
using Songti SC typography, standard GB lineweights, 3D CAD isometric projection
helpers, projection axes, tables, and section-cut symbols.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Sequence

import ezdxf
from ezdxf import units
from ezdxf.addons.drawing import Frontend, RenderContext, config
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.enums import TextEntityAlignment

# Page geometry: Standard A4 Landscape (297 x 210 mm)
PAGE_W = 297.0
PAGE_H = 210.0

# Outer workbook frame (exact 1.52:1 aspect ratio matching printed workbook)
FRAME_X0 = 22.5
FRAME_Y0 = 18.0
FRAME_W = 252.0
FRAME_H = 166.0
FRAME_X1 = FRAME_X0 + FRAME_W  # 274.5
FRAME_Y1 = FRAME_Y0 + FRAME_H  # 184.0

# Standard CAD Layers (GB/T 14689 & SL/T 73.1)
L_THICK = "1粗实线"     # 0.50 mm visible outlines
L_CENTER = "2点划线"    # 0.18 mm centerlines / axes of symmetry
L_HATCH = "3剖面线"     # 0.18 mm section hatching
L_TEXT = "4文字标注"    # 0.18 mm text & dimensions
L_THIN = "5细实线"      # 0.18 mm outer frame, grid dividers, axes, leader lines
L_HIDDEN = "6虚线"      # 0.25 mm hidden lines
L_PHANTOM = "7双点划线" # 0.18 mm phantom outlines (P26/P27 un-cut solid hints)
L_CUT = "8剖切符号"     # 0.70 mm heavy cutting-plane bend marks

# Cross-platform CJK Songti/Serif font candidates (Ubuntu CI Noto Serif CJK first, macOS fallback)
_SERIF_REG_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/noto-cjk/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
]
_SERIF_BOLD_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc",
    "/usr/share/fonts/noto-cjk/NotoSerifCJK-Bold.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
]

_FONT_REGISTERED = False


def _pick_font(candidates: Sequence[str], fallback: str = "NotoSerifCJK-Regular.ttc") -> str:
    for p in candidates:
        if Path(p).is_file():
            return p
    return fallback


def register_fonts():
    global _FONT_REGISTERED
    if _FONT_REGISTERED:
        return
    import matplotlib
    from matplotlib import font_manager
    from ezdxf.fonts import fonts as ezfonts

    for p in (*_SERIF_REG_CANDIDATES, *_SERIF_BOLD_CANDIDATES):
        if Path(p).is_file():
            try:
                font_manager.fontManager.addfont(p)
            except Exception:
                pass
    ezfonts.build_system_font_cache()
    matplotlib.rcParams["font.sans-serif"] = [
        "Noto Serif CJK SC",
        "Noto Sans CJK SC",
        "Songti SC",
        "Hiragino Sans GB",
        "DejaVu Sans",
    ]
    matplotlib.rcParams["axes.unicode_minus"] = False
    matplotlib.rcParams["pdf.fonttype"] = 42
    _FONT_REGISTERED = True


def new_wb_doc(ltscale: float = 0.75) -> ezdxf.document.Drawing:
    """Create an R2010 DXF document configured for blank workbook sheets."""
    doc = ezdxf.new("R2010", setup=True)
    doc.units = units.MM
    doc.header["$LTSCALE"] = ltscale
    doc.header["$LWDISPLAY"] = 1
    doc.header["$INSUNITS"] = 4

    # Ensure standard GB linetypes
    if "CENTER2" not in doc.linetypes:
        doc.linetypes.add(
            "CENTER2",
            pattern=[11.0, 7.5, -1.25, 1.0, -1.25],
            description="Center line ____ _ ____",
        )
    if "DASHED2" not in doc.linetypes:
        doc.linetypes.add(
            "DASHED2",
            pattern=[5.0, 3.2, -1.8],
            description="Dashed hidden line __ __ __",
        )
    if "PHANTOM2" not in doc.linetypes:
        doc.linetypes.add(
            "PHANTOM2",
            pattern=[12.0, 7.0, -1.2, 0.8, -1.0, 0.8, -1.2],
            description="Phantom double-dot-dash ____ _ _ ____",
        )

    layer_defs = [
        (L_THICK, 7, "Continuous", 50),
        (L_CENTER, 7, "CENTER2", 18),
        (L_HATCH, 7, "Continuous", 18),
        (L_TEXT, 7, "Continuous", 18),
        (L_THIN, 7, "Continuous", 18),
        (L_HIDDEN, 7, "DASHED2", 25),
        (L_PHANTOM, 7, "PHANTOM2", 18),
        (L_CUT, 7, "Continuous", 70),
    ]
    for name, color, ltype, lw in layer_defs:
        if name in doc.layers:
            ly = doc.layers.get(name)
            ly.color = color
            ly.dxf.linetype = ltype
            ly.dxf.lineweight = lw
        else:
            doc.layers.add(name, color=color, linetype=ltype, lineweight=lw)

    # Register Noto Serif CJK (Songti-style) styles for ezdxf
    reg_font = Path(_pick_font(_SERIF_REG_CANDIDATES)).name
    bold_font = Path(_pick_font(_SERIF_BOLD_CANDIDATES)).name
    doc.styles.add("WB_SONG", font=reg_font)
    doc.styles.add("WB_BOLD", font=bold_font)
    if "Standard" in doc.styles:
        doc.styles.get("Standard").dxf.font = reg_font

    # Dimension style for dimensioned exercises (P05, P66, P67, P86)
    ds = doc.dimstyles.new("WB_DIM")
    ds.dxf.dimtxt = 3.0
    ds.dxf.dimasz = 2.2
    ds.dxf.dimexo = 0.6
    ds.dxf.dimexe = 1.4
    ds.dxf.dimgap = 0.7
    ds.dxf.dimtad = 1
    ds.dxf.dimtih = 0
    ds.dxf.dimtoh = 0
    ds.dxf.dimdec = 1
    ds.dxf.dimzin = 8
    ds.dxf.dimclrd = 7
    ds.dxf.dimclre = 7
    ds.dxf.dimclrt = 7
    ds.dxf.dimtxsty = "WB_SONG"

    return doc


class BlankCtx:
    """CAD drawing context anchored at local origin (ox, oy) in millimeters."""

    def __init__(self, msp, ox: float = 0.0, oy: float = 0.0, scale: float = 1.0):
        self.msp = msp
        self.ox = ox
        self.oy = oy
        self.scale = scale

    def pt(self, x: float, y: float) -> tuple[float, float]:
        return (self.ox + x * self.scale, self.oy + y * self.scale)

    def s(self, val: float) -> float:
        return val * self.scale

    def line(self, p1: tuple[float, float], p2: tuple[float, float], layer: str = L_THICK):
        return self.msp.add_line(self.pt(*p1), self.pt(*p2), dxfattribs={"layer": layer})

    def poly(self, pts: Sequence[tuple[float, float]], closed: bool = False, layer: str = L_THICK):
        tpts = [self.pt(x, y) for x, y in pts]
        return self.msp.add_lwpolyline(tpts, close=closed, dxfattribs={"layer": layer})

    def rect(self, x: float, y: float, w: float, h: float, layer: str = L_THICK):
        return self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], closed=True, layer=layer)

    def circle(self, center: tuple[float, float], radius: float, layer: str = L_THICK):
        return self.msp.add_circle(self.pt(*center), self.s(radius), dxfattribs={"layer": layer})

    def arc(
        self,
        center: tuple[float, float],
        radius: float,
        start_angle: float,
        end_angle: float,
        layer: str = L_THICK,
    ):
        return self.msp.add_arc(
            self.pt(*center), self.s(radius), start_angle, end_angle, dxfattribs={"layer": layer}
        )

    def ellipse_pts(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        a0: float = 0.0,
        a1: float = 360.0,
        n: int = 40,
        rot_deg: float = 0.0,
        layer: str = L_THICK,
        closed: bool = False,
    ):
        rad_rot = math.radians(rot_deg)
        cr, sr = math.cos(rad_rot), math.sin(rad_rot)
        pts = []
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            lx = rx * math.cos(a)
            ly = ry * math.sin(a)
            pts.append((cx + lx * cr - ly * sr, cy + lx * sr + ly * cr))
        return self.poly(pts, closed=closed, layer=layer)

    def center_cross(self, center: tuple[float, float], rx: float, ry: float | None = None, ext: float = 2.5):
        ry = rx if ry is None else ry
        cx, cy = center
        self.line((cx - rx - ext, cy), (cx + rx + ext, cy), layer=L_CENTER)
        self.line((cx, cy - ry - ext), (cx, cy + ry + ext), layer=L_CENTER)

    def text(
        self,
        content: str,
        pos: tuple[float, float],
        height: float = 3.2,
        layer: str = L_TEXT,
        align: TextEntityAlignment = TextEntityAlignment.MIDDLE_CENTER,
        rotation: float = 0.0,
        bold: bool = False,
    ):
        style = "WB_BOLD" if bold else "WB_SONG"
        t = self.msp.add_text(
            content,
            dxfattribs={
                "layer": layer,
                "style": style,
                "height": self.s(height),
                "rotation": rotation,
            },
        )
        t.set_placement(self.pt(*pos), align=align)
        return t

    def dot(
        self,
        pt: tuple[float, float],
        label: str = "",
        dx: float = 2.4,
        dy: float = 2.2,
        r: float = 0.65,
        filled: bool = False,
        height: float = 3.0,
    ):
        """Draw a projection point marker (open circle like printed workbook, or filled dot)."""
        self.circle(pt, r, layer=L_THIN if not filled else L_THICK)
        if filled:
            self.circle(pt, r * 0.45, layer=L_THICK)
        if label:
            self.text(label, (pt[0] + dx, pt[1] + dy), height=height, layer=L_TEXT)

    def arrow(
        self,
        p_tail: tuple[float, float],
        p_head: tuple[float, float],
        head_len: float = 2.8,
        head_w: float = 0.9,
        layer: str = L_THIN,
    ):
        """Draw a crisp projection viewing arrow (shaft + filled triangular head)."""
        self.line(p_tail, p_head, layer=layer)
        dx = p_head[0] - p_tail[0]
        dy = p_head[1] - p_tail[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return
        ux, uy = dx / L, dy / L
        nx, ny = -uy, ux
        base = (p_head[0] - ux * head_len, p_head[1] - uy * head_len)
        p1 = (base[0] + nx * head_w, base[1] + ny * head_w)
        p2 = (base[0] - nx * head_w, base[1] - ny * head_w)
        hatch = self.msp.add_hatch(dxfattribs={"layer": layer})
        hatch.set_solid_fill()
        hatch.paths.add_polyline_path([self.pt(*p_head), self.pt(*p1), self.pt(*p2)], is_closed=True)

    def hatch_poly(
        self,
        paths: Sequence[Sequence[tuple[float, float]]],
        pattern: str = "ANSI31",
        scale: float = 0.55,
        angle: float = 0.0,
        layer: str = L_HATCH,
    ):
        hatch = self.msp.add_hatch(dxfattribs={"layer": layer})
        hatch.set_pattern_fill(pattern, scale=self.s(scale), angle=angle)
        for path in paths:
            hatch.paths.add_polyline_path([self.pt(x, y) for x, y in path], is_closed=True)
        return hatch

    def axes_3p(
        self,
        ox: float = 0.0,
        oy: float = 0.0,
        lx: float = 38.0,
        lz: float = 30.0,
        ly: float = 30.0,
        show_miter: bool = True,
        show_labels: bool = True,
    ):
        """Standard Chinese engineering drawing X / Z / O / YH / YW projection axes."""
        self.line((ox - lx, oy), (ox + ly, oy), layer=L_THIN)
        self.line((ox, oy - ly), (ox, oy + lz), layer=L_THIN)
        if show_miter:
            self.line((ox, oy), (ox + ly * 0.88, oy - ly * 0.88), layer=L_THIN)
        if show_labels:
            self.text("X", (ox - lx - 2.6, oy), height=3.0)
            self.text("Z", (ox, oy + lz + 2.8), height=3.0)
            self.text("O", (ox + 2.2, oy + 2.3), height=2.8)
            self.text("Y", (ox + ly + 2.5, oy), height=3.0)
            self.text("W", (ox + ly + 4.4, oy - 0.8), height=1.9)
            self.text("Y", (ox - 0.4, oy - ly - 2.8), height=3.0)
            self.text("H", (ox + 1.5, oy - ly - 3.6), height=1.9)

    def axis_xo(self, x0: float, x1: float, y: float = 0.0):
        """Draw horizontal X-O projection axis."""
        self.line((x0, y), (x1, y), layer=L_THIN)
        self.text("X", (x0 - 2.8, y), height=3.0)
        self.text("O", (x1 + 2.8, y), height=3.0)

    def table(
        self,
        x0: float,
        y0: float,
        col_widths: Sequence[float],
        row_heights: Sequence[float],
        cells_text: Sequence[Sequence[str]],
        text_h: float = 2.6,
        diag_top_left: tuple[str, str] | None = None,
    ):
        """Draw a crisp engineering table with (x0, y0) at bottom-left, rows top->bottom."""
        total_w = sum(col_widths)
        total_h = sum(row_heights)
        xs = [x0]
        for w in col_widths:
            xs.append(xs[-1] + w)
        # ys from top down
        ys_top = [y0 + total_h]
        for h in row_heights:
            ys_top.append(ys_top[-1] - h)

        for yv in ys_top:
            self.line((x0, yv), (x0 + total_w, yv), layer=L_THIN)
        for xv in xs:
            self.line((xv, y0), (xv, y0 + total_h), layer=L_THIN)

        if diag_top_left is not None:
            # Diagonal from top-left to bottom-right of cell (0,0)
            self.line((xs[0], ys_top[0]), (xs[1], ys_top[1]), layer=L_THIN)
            bl_txt, tr_txt = diag_top_left
            self.text(
                bl_txt,
                (xs[0] + col_widths[0] * 0.30, ys_top[1] + row_heights[0] * 0.28),
                height=text_h * 0.72,
            )
            self.text(
                tr_txt,
                (xs[0] + col_widths[0] * 0.72, ys_top[1] + row_heights[0] * 0.72),
                height=text_h * 0.72,
            )

        for r, row in enumerate(cells_text):
            ym = (ys_top[r] + ys_top[r + 1]) / 2.0
            for c, val in enumerate(row):
                if val:
                    xm = (xs[c] + xs[c + 1]) / 2.0
                    self.text(val, (xm, ym), height=text_h)

    def cut_symbol(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        look_dir: tuple[float, float],
        label: str = "1",
        bar_len: float = 5.5,
        arm_len: float = 4.0,
    ):
        """Draw Chinese GB/T 4458 / SL 73 section cutting-plane symbol at endpoints p1, p2."""
        dx = p2[0] - p1[0]
        dy = p2[1] - p1[1]
        L = math.hypot(dx, dy)
        if L < 1e-6:
            return
        ux, uy = dx / L, dy / L
        ld_l = math.hypot(look_dir[0], look_dir[1])
        lx, ly = look_dir[0] / ld_l, look_dir[1] / ld_l

        # Start mark at p1 (outward bar + projection direction arm)
        b1 = (p1[0] - ux * bar_len, p1[1] - uy * bar_len)
        a1 = (p1[0] + lx * arm_len, p1[1] + ly * arm_len)
        self.line(b1, p1, layer=L_CUT)
        self.line(p1, a1, layer=L_THICK)
        self.text(label, (a1[0] + lx * 2.2, a1[1] + ly * 2.2), height=3.0)

        # End mark at p2
        b2 = (p2[0] + ux * bar_len, p2[1] + uy * bar_len)
        a2 = (p2[0] + lx * arm_len, p2[1] + ly * arm_len)
        self.line(p2, b2, layer=L_CUT)
        self.line(p2, a2, layer=L_THICK)
        self.text(label, (a2[0] + lx * 2.2, a2[1] + ly * 2.2), height=3.0)

    def underlined_label(self, content: str, pos: tuple[float, float], height: float = 3.2, line_w: float | None = None):
        """Draw an underlined section/view label such as '1-1' or '2-2'."""
        self.text(content, pos, height=height)
        w = line_w if line_w is not None else max(len(content) * height * 0.65, 7.0)
        y_line = pos[1] - height * 0.72
        self.line((pos[0] - w / 2.0, y_line), (pos[0] + w / 2.0, y_line), layer=L_THIN)

    def dim_linear(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        base: tuple[float, float],
        angle: float = 0.0,
        text: str | None = None,
    ):
        ov = {"dimscale": 0.85, "dimlfac": 1.0 / self.scale}
        dim = self.msp.add_linear_dim(
            base=self.pt(*base),
            p1=self.pt(*p1),
            p2=self.pt(*p2),
            angle=angle,
            text=text if text is not None else "<>",
            dimstyle="WB_DIM",
            override=ov,
            dxfattribs={"layer": L_TEXT},
        )
        dim.render()
        return dim

    def dim_aligned(self, p1: tuple[float, float], p2: tuple[float, float], distance: float, text: str | None = None):
        ov = {"dimscale": 0.85, "dimlfac": 1.0 / self.scale}
        dim = self.msp.add_aligned_dim(
            p1=self.pt(*p1),
            p2=self.pt(*p2),
            distance=self.s(distance),
            text=text if text is not None else "<>",
            dimstyle="WB_DIM",
            override=ov,
            dxfattribs={"layer": L_TEXT},
        )
        dim.render()
        return dim

    def dim_diameter(self, center: tuple[float, float], radius: float, angle: float = 45.0, text: str | None = None):
        ov = {"dimscale": 0.85, "dimlfac": 1.0 / self.scale}
        dim = self.msp.add_diameter_dim(
            center=self.pt(*center),
            radius=self.s(radius),
            angle=angle,
            text=text if text is not None else "<>",
            dimstyle="WB_DIM",
            override=ov,
            dxfattribs={"layer": L_TEXT},
        )
        dim.render()
        return dim

    def dim_radius(self, center: tuple[float, float], radius: float, angle: float = 45.0, text: str | None = None):
        ov = {"dimscale": 0.85, "dimlfac": 1.0 / self.scale}
        dim = self.msp.add_radius_dim(
            center=self.pt(*center),
            radius=self.s(radius),
            angle=angle,
            text=text if text is not None else "<>",
            dimstyle="WB_DIM",
            override=ov,
            dxfattribs={"layer": L_TEXT},
        )
        dim.render()
        return dim


def circle_circle_intersections(c1, r1: float, c2, r2: float):
    x1, y1 = c1
    x2, y2 = c2
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    if d < 1e-9 or d > r1 + r2 + 1e-6 or d < abs(r1 - r2) - 1e-6:
        return []
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h = math.sqrt(max(0.0, r1 * r1 - a * a))
    xm, ym = x1 + a * dx / d, y1 + a * dy / d
    rx, ry = -dy * (h / d), dx * (h / d)
    return [(xm + rx, ym + ry), (xm - rx, ym - ry)]


def fillet_arc_between_circles(c1, r1: float, c2, r2: float, r_fillet: float, external1: bool, external2: bool, pick_hint):
    R1 = (r1 + r_fillet) if external1 else abs(r_fillet - r1)
    R2 = (r2 + r_fillet) if external2 else abs(r_fillet - r2)
    pts = circle_circle_intersections(c1, R1, c2, R2)
    if not pts:
        raise ValueError("No tangent circle found")
    fc = min(pts, key=lambda p: math.hypot(p[0] - pick_hint[0], p[1] - pick_hint[1]))
    def _tan(c, r, ext):
        dx, dy = c[0] - fc[0], c[1] - fc[1]
        d = math.hypot(dx, dy) or 1.0
        if ext:
            return (fc[0] + dx * (r_fillet / d), fc[1] + dy * (r_fillet / d))
        return (fc[0] + dx * (r_fillet / d), fc[1] + dy * (r_fillet / d))
    return fc, _tan(c1, r1, external1), _tan(c2, r2, external2)


def add_arc_by_points(ctx: BlankCtx, center, radius: float, p1, p2, short: bool = True, layer: str = L_THICK):
    a1 = math.degrees(math.atan2(p1[1] - center[1], p1[0] - center[0])) % 360.0
    a2 = math.degrees(math.atan2(p2[1] - center[1], p2[0] - center[0])) % 360.0
    span_ccw = (a2 - a1) % 360.0
    if short:
        if span_ccw <= 180.0:
            ctx.arc(center, radius, a1, a2, layer=layer)
        else:
            ctx.arc(center, radius, a2, a1, layer=layer)
    else:
        if span_ccw >= 180.0:
            ctx.arc(center, radius, a1, a2, layer=layer)
        else:
            ctx.arc(center, radius, a2, a1, layer=layer)


class IsoCtx:
    """3D Standard Isometric CAD Projector (X down-left/right configurable, Z up).

    Default engineering-workbook convention (matching P07, P08, P09, P10, P12, P16, P32):
    - X (length, left->right of front face): down-right at -25° or right-up +30°!
    Actually look closely at the workbook isometrics (P07, P08, P09, P32):
    - Front-viewing arrow points UP-LEFT (from bottom-right toward top-left) OR UP-RIGHT!
    Wait: let's support arbitrary 3D basis vectors (ex, ey, ez) so every isometric
    matches the exact viewing angle of the printed workbook!
    """

    def __init__(
        self,
        ctx: BlankCtx,
        ox: float,
        oy: float,
        scale: float = 1.0,
        mode: str = "front_right",
    ):
        """
        mode='front_right': Front face faces down-right (arrow from bottom-right pointing up-left,
            like P07 Q1/Q3, P09 Q1/Q2/Q3/Q4, P10 Q3).
            Wait: check P09 Q1! Front face is on bottom-left facing down-right? Let's define exact axes:
            - 'left_front': X goes right-down (-18 deg), Y goes right-up (+35 deg), Z goes up (0, 1).
              Here the front face (XZ plane at y=0) faces down-left/front, and arrow from bottom-right points up-left.
            - 'right_front': X goes right-up (+25 deg), Y goes left-up (+150 deg), Z goes up (0, 1).
              Here the front face (XZ plane at y=0) faces bottom-right, and arrow from bottom-right points up-left!
            - 'left_arrow': X goes right-down (-22 deg), Y goes right-up (+35 deg), Z goes up (0, 1).
              Arrow from bottom-left points up-right (like P08 Q1-Q4)!
        """
        self.ctx = ctx
        self.ox = ox
        self.oy = oy
        self.s = scale
        c30, s30 = math.cos(math.radians(28)), math.sin(math.radians(28))
        if mode == "front_left":
            # Front viewing arrow from bottom-left -> up-right (P08 Q1-Q4):
            # X (length L, left->right of front view) goes right-down (-22 deg)
            # Y (depth W, front->back) goes right-up (+32 deg)
            self.ex = (math.cos(math.radians(-20)), math.sin(math.radians(-20)))
            self.ey = (math.cos(math.radians(32)) * 0.72, math.sin(math.radians(32)) * 0.72)
            self.ez = (0.0, 1.0)
        elif mode == "front_right":
            # Front viewing arrow from bottom-right -> up-left (P07 例/1, P09 Q1-Q4, P10 Q3, P32):
            # X (length L, left->right of front view) goes right-up (+26 deg) OR right-down (-20 deg)?
            # On P09 Q1: left-to-right of front view goes right-down (-18 deg), depth goes back-left (+148 deg)!
            # Wait: check P09 Q1! Tall riser is on RIGHT-REAR!
            # In P09 Q1 photo: tall riser is on the right-back, front face faces bottom-right, arrow is below pointing UP-LEFT!
            # So X (left->right) goes RIGHT-DOWN? No: left end is to the LEFT-UP, right end is to the RIGHT-DOWN?
            # Look at P09 Q1 photo: low flat base is on the LEFT, tall riser is on the RIGHT!
            # And the front face is horizontal (along X = (1, 0)) while depth goes UP-LEFT (-0.55, +0.45)!!
            # YES!! CAVALIER / CABINET OBLIQUE PROJECTION!!
            # Look at P07, P09, P10 Q3: the front face is FLAT HORIZONTAL (ex = (1, 0), ez = (0, 1)),
            # and depth Y goes UP-LEFT at 135° (ey = (-0.48, 0.44))!
            self.ex = (1.0, 0.0)
            self.ey = (-0.46, 0.42)
            self.ez = (0.0, 1.0)
        elif mode == "iso_std":
            # Standard 30-deg isometric: X goes right-down (-30 deg), Y goes left-down (-150 deg) -> back is up-right
            # Specifically: x increases left->right along (+cos30, -sin30), y increases front->back along (+cos30, +sin30)
            self.ex = (c30, -s30)
            self.ey = (c30 * 0.85, s30 * 0.85)
            self.ez = (0.0, 1.0)
        elif mode == "iso_right_back":
            # X goes right-up (+25 deg), Y (front->back) goes left-up (+150 deg)
            self.ex = (math.cos(math.radians(24)), math.sin(math.radians(24)))
            self.ey = (-math.cos(math.radians(28)) * 0.82, math.sin(math.radians(28)) * 0.82)
            self.ez = (0.0, 1.0)
        else:
            self.ex = (1.0, 0.0)
            self.ey = (-0.46, 0.42)
            self.ez = (0.0, 1.0)

    def p(self, x: float, y: float, z: float) -> tuple[float, float]:
        u = self.ox + self.s * (x * self.ex[0] + y * self.ey[0] + z * self.ez[0])
        v = self.oy + self.s * (x * self.ex[1] + y * self.ey[1] + z * self.ez[1])
        return (u, v)

    def seg(self, p1: tuple[float, float, float], p2: tuple[float, float, float], layer: str = L_THICK):
        return self.ctx.line(self.p(*p1), self.p(*p2), layer=layer)

    def poly3(self, pts: Sequence[tuple[float, float, float]], closed: bool = False, layer: str = L_THICK):
        return self.ctx.poly([self.p(*q) for q in pts], closed=closed, layer=layer)

    def text3(self, content: str, pt: tuple[float, float, float], height: float = 2.8, dx: float = 0.0, dy: float = 0.0):
        u, v = self.p(*pt)
        return self.ctx.text(content, (u + dx, v + dy), height=height)

    def arc_xz(
        self,
        cx: float,
        y: float,
        cz: float,
        r: float,
        a0_deg: float,
        a1_deg: float,
        n: int = 28,
        layer: str = L_THICK,
    ):
        pts = [
            self.p(
                cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)),
                y,
                cz + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)),
            )
            for i in range(n + 1)
        ]
        return self.ctx.poly(pts, closed=False, layer=layer)

    def arc_xy(
        self,
        cx: float,
        cy: float,
        z: float,
        r: float,
        a0_deg: float,
        a1_deg: float,
        n: int = 28,
        layer: str = L_THICK,
    ):
        pts = [
            self.p(
                cx + r * math.cos(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)),
                cy + r * math.sin(math.radians(a0_deg + (a1_deg - a0_deg) * i / n)),
                z,
            )
            for i in range(n + 1)
        ]
        return self.ctx.poly(pts, closed=False, layer=layer)


def new_blank_sheet(
    page_num: int,
    section_title: str,
    rows: int = 2,
    cols: int = 2,
    super_title: str | None = None,
    ltscale: float = 0.75,
    custom_dividers: bool = False,
):
    """Create a standard A4 Landscape blank electronic workbook CAD sheet.

    Returns (doc, msp, cells) where cells[r][c] = (x0, y0, x1, y1), r=0 is top row.
    """
    doc = new_wb_doc(ltscale=ltscale)
    msp = doc.modelspace()
    ctx = BlankCtx(msp, 0.0, 0.0)

    # Outer workbook border (crisp thin solid line)
    ctx.rect(FRAME_X0, FRAME_Y0, FRAME_W, FRAME_H, layer=L_THIN)

    # Header: super-title (only on chapter opener like P07) + section title
    if super_title:
        ctx.text(
            super_title,
            (FRAME_X0 + 2.0, FRAME_Y1 + 9.2),
            height=4.4,
            align=TextEntityAlignment.BOTTOM_LEFT,
            bold=True,
        )
    ctx.text(
        section_title,
        (FRAME_X0 + 2.0, FRAME_Y1 + 2.6),
        height=3.6,
        align=TextEntityAlignment.BOTTOM_LEFT,
    )

    # Blank student info header (matching real workbook)
    ctx.text("班级", (FRAME_X0 + 132.0, FRAME_Y1 + 2.6), height=3.4, align=TextEntityAlignment.BOTTOM_LEFT)
    ctx.text("学号", (FRAME_X0 + 174.0, FRAME_Y1 + 2.6), height=3.4, align=TextEntityAlignment.BOTTOM_LEFT)
    ctx.text("姓名", (FRAME_X0 + 216.0, FRAME_Y1 + 2.6), height=3.4, align=TextEntityAlignment.BOTTOM_LEFT)

    # Footer: centered workbook page number
    ctx.text(
        f"—  {page_num}  —",
        (PAGE_W / 2.0, FRAME_Y0 - 7.0),
        height=3.4,
        align=TextEntityAlignment.MIDDLE_CENTER,
    )

    # Grid dividers & cell bounds
    cw = FRAME_W / cols
    ch = FRAME_H / rows
    if not custom_dividers:
        for c in range(1, cols):
            xv = FRAME_X0 + c * cw
            ctx.line((xv, FRAME_Y0), (xv, FRAME_Y1), layer=L_THIN)
        for r in range(1, rows):
            yv = FRAME_Y1 - r * ch
            ctx.line((FRAME_X0, yv), (FRAME_X1, yv), layer=L_THIN)

    cells: list[list[tuple[float, float, float, float]]] = []
    for r in range(rows):
        row_cells = []
        y_top = FRAME_Y1 - r * ch
        y_bot = y_top - ch
        for c in range(cols):
            x_left = FRAME_X0 + c * cw
            x_right = x_left + cw
            row_cells.append((x_left, y_bot, x_right, y_top))
        cells.append(row_cells)

    return doc, msp, cells


def cell_prompt(
    msp,
    cell: tuple[float, float, float, float],
    text: str,
    dx: float = 3.5,
    dy: float = -4.0,
    height: float = 3.1,
    bold: bool = False,
):
    """Place a question number or verbatim Chinese prompt at top-left of a cell."""
    x0, _, _, y1 = cell
    ctx = BlankCtx(msp, x0, y1)
    ctx.text(
        text,
        (dx, dy),
        height=height,
        align=TextEntityAlignment.TOP_LEFT,
        bold=bold,
    )


def render_doc_to_figure(doc: ezdxf.document.Drawing):
    """Render a workbook DXF document onto an exact A4 Landscape Matplotlib figure."""
    register_fonts()
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig = plt.figure(figsize=(PAGE_W / 25.4, PAGE_H / 25.4), facecolor="#FFFFFF")
    ax = fig.add_axes([0.0, 0.0, 1.0, 1.0], facecolor="#FFFFFF")
    ctx = RenderContext(doc)
    cfg = config.Configuration(
        background_policy=config.BackgroundPolicy.WHITE,
        color_policy=config.ColorPolicy.BLACK,
        lineweight_policy=config.LineweightPolicy.ABSOLUTE,
        lineweight_scaling=1.35,
        min_lineweight=0.18,
    )
    Frontend(ctx, MatplotlibBackend(ax), config=cfg).draw_layout(doc.modelspace(), finalize=True)
    ax.set_xlim(0.0, PAGE_W)
    ax.set_ylim(0.0, PAGE_H)
    ax.set_aspect("equal", adjustable="box")
    ax.axis("off")
    return fig
