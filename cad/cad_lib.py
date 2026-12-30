"""Shared AutoCAD-compatible DXF generator and black-background renderer.

Open-source references (verified via GitHub search):
- mozman/ezdxf (MIT): https://github.com/mozman/ezdxf
- LibreCAD/LibreCAD (GPL-2.0): https://github.com/LibreCAD/LibreCAD
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path
from typing import Iterable, Sequence

import ezdxf
from ezdxf import units
from ezdxf.addons.drawing import Frontend, RenderContext, config
from ezdxf.addons.drawing.matplotlib import MatplotlibBackend
from ezdxf.enums import TextEntityAlignment

# Student metadata (verified from 智慧职教课程信息)
STUDENT_NAME = "冯宇浩"
STUDENT_ID = "2413100114"
CLASS_NAME = "26水生态1、2班"
SCHOOL_NAME = "广东水利电力职业技术学院"
COURSE_NAME = "水利工程CAD制图与识图"
TEACHER_NAME = "刘斌"
ASSIGNMENT_DATE_COMPACT = "20261229"
ASSIGNMENT_DATE_DISPLAY = "2026.12.29"
STUDENT_FILE_TAG = f"{STUDENT_ID}+{STUDENT_NAME}+{ASSIGNMENT_DATE_COMPACT}"
STUDENT_STAMP_TEXT = f"{STUDENT_ID} {STUDENT_NAME} {ASSIGNMENT_DATE_DISPLAY}"

# Layer definitions matching 作业2_2.png (AutoCAD Layer Properties Manager)
LAYER_SPECS = [
    ("0", 7, "Continuous", -3),
    ("1粗实线", 1, "Continuous", 70),
    ("2点划线", 6, "CENTER2", 18),
    ("3剖面线", 5, "Continuous", 18),
    ("4文字尺寸", 3, "Continuous", 18),
    ("5细实线", 7, "Continuous", 18),
    ("6虚线", 4, "ACAD_ISO02W100", 35),
    ("7中粗线", 202, "Continuous", 35),
    ("8-Defpoints", 7, "Continuous", -3),
]

L_THICK = "1粗实线"
L_CENTER = "2点划线"
L_HATCH = "3剖面线"
L_DIM = "4文字尺寸"
L_THIN = "5细实线"
L_HIDDEN = "6虚线"
L_MEDIUM = "7中粗线"
L_DEFPOINTS = "8-Defpoints"


def new_cad_doc(ltscale: float = 1.0) -> ezdxf.document.Drawing:
    """Create a new R2010 DXF document with standard layers, linetypes, and styles."""
    doc = ezdxf.new("R2010", setup=True)
    doc.units = units.MM
    doc.header["$LTSCALE"] = ltscale
    doc.header["$LWDISPLAY"] = 1
    doc.header["$INSUNITS"] = 4  # millimeters

    # Ensure required linetypes exist
    if "CENTER2" not in doc.linetypes:
        doc.linetypes.add(
            "CENTER2",
            pattern=[1.75, 0.75, -0.125, 0.125, -0.125],
            description="Center (.5x) ____ _ ____ _ ____",
        )
    if "ACAD_ISO02W100" not in doc.linetypes:
        doc.linetypes.add(
            "ACAD_ISO02W100",
            pattern=[15.0, 12.0, -3.0],
            description="ISO dash __ __ __ __ __ __",
        )

    for name, color, ltype, lw in LAYER_SPECS:
        if name in doc.layers:
            layer = doc.layers.get(name)
            layer.color = color
            layer.dxf.linetype = ltype
            layer.dxf.lineweight = lw
        else:
            doc.layers.add(
                name,
                color=color,
                linetype=ltype,
                lineweight=lw,
            )

    # CJK-capable text style
    if "GB_TEXT" not in doc.styles:
        doc.styles.add("GB_TEXT", font="NotoSansCJK-Regular.ttc")
    if "Standard" in doc.styles:
        doc.styles.get("Standard").dxf.font = "NotoSansCJK-Regular.ttc"

    # Standard GB dimension style
    dimstyle = doc.dimstyles.new("GB_DIM")
    dimstyle.dxf.dimtxt = 3.5
    dimstyle.dxf.dimasz = 2.5
    dimstyle.dxf.dimexo = 0.8
    dimstyle.dxf.dimexe = 1.5
    dimstyle.dxf.dimgap = 0.8
    dimstyle.dxf.dimtad = 1
    dimstyle.dxf.dimtih = 0
    dimstyle.dxf.dimtoh = 0
    dimstyle.dxf.dimdec = 2
    dimstyle.dxf.dimzin = 8  # suppress trailing zeros
    dimstyle.dxf.dimclrd = 3  # green (4文字尺寸)
    dimstyle.dxf.dimclre = 3
    dimstyle.dxf.dimclrt = 3
    dimstyle.dxf.dimtxsty = "GB_TEXT"

    return doc


# ---------------------------------------------------------------------------
# Basic drawing primitives (with local origin offset support)
# ---------------------------------------------------------------------------

class DrawCtx:
    """Drawing context anchored at an origin (ox, oy) with optional scale."""

    def __init__(self, msp, ox: float = 0.0, oy: float = 0.0, scale: float = 1.0, show_dims: bool = False):
        self.msp = msp
        self.ox = ox
        self.oy = oy
        self.scale = scale
        self.show_dims = show_dims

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
            self.pt(*center),
            self.s(radius),
            start_angle,
            end_angle,
            dxfattribs={"layer": layer},
        )

    def ellipse(
        self,
        center: tuple[float, float],
        major_axis: tuple[float, float],
        ratio: float,
        start_param: float = 0.0,
        end_param: float = math.tau,
        layer: str = L_THICK,
    ):
        return self.msp.add_ellipse(
            center=self.pt(*center),
            major_axis=(self.s(major_axis[0]), self.s(major_axis[1])),
            ratio=ratio,
            start_param=start_param,
            end_param=end_param,
            dxfattribs={"layer": layer},
        )

    def center_cross(self, center: tuple[float, float], rx: float, ry: float | None = None, ext: float = 3.0):
        ry = rx if ry is None else ry
        cx, cy = center
        self.line((cx - rx - ext, cy), (cx + rx + ext, cy), layer=L_CENTER)
        self.line((cx, cy - ry - ext), (cx, cy + ry + ext), layer=L_CENTER)

    def text(
        self,
        content: str,
        pos: tuple[float, float],
        height: float = 3.5,
        layer: str = L_DIM,
        align: TextEntityAlignment = TextEntityAlignment.MIDDLE_CENTER,
        rotation: float = 0.0,
    ):
        t = self.msp.add_text(
            content,
            dxfattribs={
                "layer": layer,
                "style": "GB_TEXT",
                "height": self.s(height),
                "rotation": rotation,
            },
        )
        t.set_placement(self.pt(*pos), align=align)
        return t

    def hatch_poly(
        self,
        paths: Sequence[Sequence[tuple[float, float]]],
        pattern: str = "ANSI31",
        scale: float = 1.0,
        angle: float = 0.0,
        layer: str = L_HATCH,
    ):
        hatch = self.msp.add_hatch(dxfattribs={"layer": layer})
        hatch.set_pattern_fill(pattern, scale=self.s(scale), angle=angle)
        for path in paths:
            hatch.paths.add_polyline_path([self.pt(x, y) for x, y in path], is_closed=True)
        return hatch

    def dim_linear(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        base: tuple[float, float],
        angle: float = 0.0,
        text: str | None = None,
    ):
        if not self.show_dims:
            return None
        ov = {"dimscale": max(self.scale, 0.5), "dimlfac": 1.0 / self.scale}
        dim = self.msp.add_linear_dim(
            base=self.pt(*base),
            p1=self.pt(*p1),
            p2=self.pt(*p2),
            angle=angle,
            text=text if text is not None else "<>",
            dimstyle="GB_DIM",
            override=ov,
            dxfattribs={"layer": L_DIM},
        )
        dim.render()
        return dim

    def dim_aligned(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        distance: float,
        text: str | None = None,
    ):
        if not self.show_dims:
            return None
        ov = {"dimscale": max(self.scale, 0.5), "dimlfac": 1.0 / self.scale}
        dim = self.msp.add_aligned_dim(
            p1=self.pt(*p1),
            p2=self.pt(*p2),
            distance=self.s(distance),
            text=text if text is not None else "<>",
            dimstyle="GB_DIM",
            override=ov,
            dxfattribs={"layer": L_DIM},
        )
        dim.render()
        return dim

    def dim_radius(
        self,
        center: tuple[float, float],
        radius: float,
        angle_deg: float = 45.0,
        text: str | None = None,
    ):
        if not self.show_dims:
            return None
        ov = {"dimscale": max(self.scale, 0.5), "dimlfac": 1.0 / self.scale}
        dim = self.msp.add_radius_dim(
            center=self.pt(*center),
            radius=self.s(radius),
            angle=angle_deg,
            text=text if text is not None else "<>",
            dimstyle="GB_DIM",
            override=ov,
            dxfattribs={"layer": L_DIM},
        )
        dim.render()
        return dim

    def dim_diameter(
        self,
        center: tuple[float, float],
        radius: float,
        angle_deg: float = 45.0,
        text: str | None = None,
    ):
        if not self.show_dims:
            return None
        ov = {"dimscale": max(self.scale, 0.5), "dimlfac": 1.0 / self.scale}
        dim = self.msp.add_diameter_dim(
            center=self.pt(*center),
            radius=self.s(radius),
            angle=angle_deg,
            text=text if text is not None else "<>",
            dimstyle="GB_DIM",
            override=ov,
            dxfattribs={"layer": L_DIM},
        )
        dim.render()
        return dim

    def dim_angle_text(
        self,
        pos: tuple[float, float],
        label: str,
        height: float = 3.2,
    ):
        if not self.show_dims:
            return None
        return self.text(label, pos, height=height, layer=L_DIM)


# ---------------------------------------------------------------------------
# Analytical geometry helpers (tangents, fillets, intersections)
# ---------------------------------------------------------------------------

def circle_circle_intersections(
    c1: tuple[float, float], r1: float, c2: tuple[float, float], r2: float
) -> list[tuple[float, float]]:
    """Return intersection points of two circles."""
    x0, y0 = c1
    x1, y1 = c2
    dx, dy = x1 - x0, y1 - y0
    d = math.hypot(dx, dy)
    if d == 0 or d > r1 + r2 + 1e-6 or d < abs(r1 - r2) - 1e-6:
        return []
    a = (r1 * r1 - r2 * r2 + d * d) / (2.0 * d)
    h_sq = max(0.0, r1 * r1 - a * a)
    h = math.sqrt(h_sq)
    xm = x0 + a * dx / d
    ym = y0 + a * dy / d
    rx = -dy * (h / d)
    ry = dx * (h / d)
    if h < 1e-9:
        return [(xm, ym)]
    return [(xm + rx, ym + ry), (xm - rx, ym - ry)]


def external_tangent_points(
    c1: tuple[float, float], r1: float, c2: tuple[float, float], r2: float, side: int = 1
) -> tuple[tuple[float, float], tuple[float, float]]:
    """External tangent segment between two circles. side=+1 or -1 selects side."""
    x1, y1 = c1
    x2, y2 = c2
    dx, dy = x2 - x1, y2 - y1
    d = math.hypot(dx, dy)
    base = math.atan2(dy, dx)
    ratio = max(-1.0, min(1.0, (r1 - r2) / d))
    alpha = math.acos(ratio)
    ang = base + side * alpha
    p1 = (x1 + r1 * math.cos(ang), y1 + r1 * math.sin(ang))
    p2 = (x2 + r2 * math.cos(ang), y2 + r2 * math.sin(ang))
    return p1, p2


def angle_deg(center: tuple[float, float], pt: tuple[float, float]) -> float:
    return math.degrees(math.atan2(pt[1] - center[1], pt[0] - center[0])) % 360.0


def fillet_arc_between_circles(
    c1: tuple[float, float],
    r1: float,
    c2: tuple[float, float],
    r2: float,
    r_fillet: float,
    external1: bool = True,
    external2: bool = True,
    pick_hint: tuple[float, float] = (0.0, 0.0),
) -> tuple[tuple[float, float], tuple[float, float], tuple[float, float]]:
    """Find fillet circle center and tangent points (t1, t2) tangent to two circles."""
    d1 = r1 + r_fillet if external1 else abs(r_fillet - r1)
    d2 = r2 + r_fillet if external2 else abs(r_fillet - r2)
    cands = circle_circle_intersections(c1, d1, c2, d2)
    if not cands:
        raise ValueError(f"No fillet center for {c1} r={r1}, {c2} r={r2}, R={r_fillet}")
    fc = min(cands, key=lambda p: math.hypot(p[0] - pick_hint[0], p[1] - pick_hint[1]))

    def tpt(c, r, ext):
        dx, dy = fc[0] - c[0], fc[1] - c[1]
        d = math.hypot(dx, dy)
        if ext:
            return (c[0] + r * dx / d, c[1] + r * dy / d)
        return (c[0] - r * dx / d, c[1] - r * dy / d)

    return fc, tpt(c1, r1, external1), tpt(c2, r2, external2)


def add_arc_by_points(
    ctx: DrawCtx,
    center: tuple[float, float],
    radius: float,
    p_start: tuple[float, float],
    p_end: tuple[float, float],
    short: bool = True,
    layer: str = L_THICK,
):
    """Draw CCW arc from p_start to p_end (or swapped if short=True picks shorter span)."""
    a1 = angle_deg(center, p_start)
    a2 = angle_deg(center, p_end)
    span = (a2 - a1) % 360.0
    if short and span > 180.0:
        a1, a2 = a2, a1
    return ctx.arc(center, radius, a1, a2, layer=layer)


# ---------------------------------------------------------------------------
# Frames & Title Blocks
# ---------------------------------------------------------------------------

def draw_a4_frame_origin(msp, layer: str = L_THIN):
    """Draw A4 rectangle 297x210 with bottom-left at (0,0) on specified layer (作业2 Q2)."""
    ctx = DrawCtx(msp, 0.0, 0.0)
    ctx.rect(0.0, 0.0, 297.0, 210.0, layer=layer)


def draw_a3_frame(
    msp,
    ox: float = 0.0,
    oy: float = 0.0,
    margin_left: float = 25.0,
    margin_other: float = 5.0,
):
    """Draw A3 sheet outer border (420x297, thin) and inner border (thick).

    Returns (inner_x0, inner_y0, inner_x1, inner_y1) in model coordinates.
    """
    ctx = DrawCtx(msp, ox, oy)
    ctx.rect(0.0, 0.0, 420.0, 297.0, layer=L_THIN)
    ix0, iy0 = margin_left, margin_other
    ix1, iy1 = 420.0 - margin_other, 297.0 - margin_other
    ctx.rect(ix0, iy0, ix1 - ix0, iy1 - iy0, layer=L_THICK)
    return (ox + ix0, oy + iy0, ox + ix1, oy + iy1)


def draw_title_block_hw2(
    msp,
    ix1: float,
    iy0: float,
    with_text: bool = False,
):
    """Draw 140x32 title block from 作业2_1.png anchored at bottom-right (ix1, iy0).

    Rows: 4 x 8mm = 32mm.
    Cols: 25, 45, 20, 25, 15, 10 (total 140mm).
    Rows 1-2 (bottom 16mm) merge cols 3..6 (width 70mm) for school name.
    """
    x0 = ix1 - 140.0
    y0 = iy0
    ctx = DrawCtx(msp, x0, y0)
    # Outer thick border
    ctx.rect(0.0, 0.0, 140.0, 32.0, layer=L_THICK)
    # Horizontal inner lines (thin/red -> 作业2_1 shows red inner lines, put on 5细实线 or 1粗实线)
    ctx.line((0.0, 8.0), (70.0, 8.0), layer=L_THIN)
    ctx.line((0.0, 16.0), (140.0, 16.0), layer=L_THIN)
    ctx.line((0.0, 24.0), (140.0, 24.0), layer=L_THIN)
    # Vertical inner lines
    ctx.line((25.0, 0.0), (25.0, 32.0), layer=L_THIN)
    ctx.line((70.0, 0.0), (70.0, 32.0), layer=L_THIN)
    ctx.line((90.0, 16.0), (90.0, 32.0), layer=L_THIN)
    ctx.line((115.0, 16.0), (115.0, 32.0), layer=L_THIN)
    ctx.line((130.0, 16.0), (130.0, 32.0), layer=L_THIN)

    if with_text:
        labels = [
            ("考生姓名", (12.5, 28.0)),
            (STUDENT_NAME, (47.5, 28.0)),
            ("题号", (80.0, 28.0)),
            ("成绩", (122.5, 28.0)),
            ("准考证号码", (12.5, 20.0)),
            (STUDENT_ID, (47.5, 20.0)),
            ("出生年月日", (80.0, 20.0)),
            ("身份证号码", (12.5, 12.0)),
            ("性别", (12.5, 4.0)),
            (SCHOOL_NAME, (105.0, 8.0)),
        ]
        for txt, pos in labels:
            ctx.text(txt, pos, height=3.5 if txt != SCHOOL_NAME else 5.0, layer=L_DIM)


def draw_student_stamp(
    msp,
    pos: tuple[float, float],
    height: float = 3.5,
    align: TextEntityAlignment = TextEntityAlignment.BOTTOM_LEFT,
):
    """Draw a single-line '学号 姓名 日期' text stamp for sheets without a 2026 title block."""
    ctx = DrawCtx(msp, 0.0, 0.0)
    return ctx.text(STUDENT_STAMP_TEXT, pos, height=height, layer=L_DIM, align=align)


def draw_title_block_2026(
    msp,
    ix1: float,
    iy0: float,
    drawing_name: str = "",
    drawing_no: str = "01",
    scale_str: str = "1:1",
    designer: str = STUDENT_NAME,
    date_str: str = ASSIGNMENT_DATE_DISPLAY,
):
    """Draw exact SL/T 73.1-2026 图 3.2.3-2 A2/A3 title block (120x58) at (ix1, iy0).

    Row Ys (bottom -> top): 0, 6.5, 13.0, 19.5, 26.0, 32.5, 39.0, 45.5, 58.0 (sum=58).
    Col Xs (left -> right): 0, 15, 20, 40, 50, 65, 90, 100, 120 (sum=120).
    """
    x0 = ix1 - 120.0
    y0 = iy0
    ctx = DrawCtx(msp, x0, y0)
    # Outer thick border: 120 x 58 (0.70mm on 1粗实线)
    ctx.rect(0.0, 0.0, 120.0, 58.0, layer=L_THICK)

    # Exact internal horizontal lines (0.18mm on 5细实线)
    for y in (6.5, 13.0, 26.0, 32.5, 39.0, 45.5):
        ctx.line((0.0, y), (120.0, y), layer=L_THIN)
    # y=19.5 stops at x=50 (right side merges rows 5-6 for 图名)
    ctx.line((0.0, 19.5), (50.0, 19.5), layer=L_THIN)

    # Exact internal vertical lines (0.18mm on 5细实线)
    ctx.line((15.0, 6.5), (15.0, 45.5), layer=L_THIN)
    ctx.line((20.0, 0.0), (20.0, 6.5), layer=L_THIN)
    ctx.line((40.0, 6.5), (40.0, 45.5), layer=L_THIN)
    ctx.line((50.0, 0.0), (50.0, 45.5), layer=L_THIN)
    ctx.line((65.0, 0.0), (65.0, 13.0), layer=L_THIN)
    ctx.line((90.0, 6.5), (90.0, 13.0), layer=L_THIN)
    ctx.line((100.0, 6.5), (100.0, 13.0), layer=L_THIN)

    # Row 1: 单位名称 (H=12.5, y=45.5..58.0)
    ctx.text(SCHOOL_NAME, (60.0, 51.75), height=5.0, layer=L_DIM)

    # Left signature column labels (Rows 2..7)
    left_rows = [
        ("批准", 42.25, ""),
        ("核定", 35.75, ""),
        ("审查", 29.25, ""),
        ("校核", 22.75, TEACHER_NAME),
        ("设计", 16.25, designer),
        ("制图", 9.75, designer),
    ]
    for label, ym, val in left_rows:
        ctx.text(label, (7.5, ym), height=2.8, layer=L_DIM)
        if val:
            ctx.text(val, (27.5, ym), height=2.8, layer=L_DIM)

    # Row 8 left: 设计证号
    ctx.text("设计证号", (10.0, 3.25), height=2.5, layer=L_DIM)
    ctx.text(STUDENT_ID, (35.0, 3.25), height=2.5, layer=L_DIM)

    # Right info block (rows 2-6 kept clean per user request; optional drawing_name)
    if drawing_name:
        ctx.text(drawing_name, (85.0, 19.5), height=4.0, layer=L_DIM)

    # Row 7 right: 比例 / 日期
    ctx.text("比例", (57.5, 9.75), height=2.8, layer=L_DIM)
    ctx.text(scale_str, (77.5, 9.75), height=2.8, layer=L_DIM)
    ctx.text("日期", (95.0, 9.75), height=2.6, layer=L_DIM)
    if date_str:
        ctx.text(date_str, (110.0, 9.75), height=2.2, layer=L_DIM)

    # Row 8 right: 图号
    ctx.text("图号", (57.5, 3.25), height=2.8, layer=L_DIM)
    ctx.text(drawing_no, (92.5, 3.25), height=2.8, layer=L_DIM)


# ---------------------------------------------------------------------------
# Rendering (black CAD background, toggleable lineweights)
# ---------------------------------------------------------------------------

def render_dxf_to_png(
    doc: ezdxf.document.Drawing,
    png_path: str | Path,
    show_lineweight: bool = True,
    dpi: int = 200,
    white_bg: bool = False,
):
    """Render DXF document to a CAD PNG (black background or white-background print style)."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    plt.rcParams["font.sans-serif"] = [
        "PingFang SC",
        "Hiragino Sans GB",
        "Noto Sans CJK SC",
        "Noto Serif CJK SC",
        "SimHei",
        "DejaVu Sans",
    ]
    plt.rcParams["axes.unicode_minus"] = False

    bg_hex = "#FFFFFF" if white_bg else "#000000"
    fig = plt.figure(figsize=(14, 10), dpi=dpi, facecolor=bg_hex)
    ax = fig.add_axes([0.01, 0.01, 0.98, 0.98], facecolor=bg_hex)

    ctx = RenderContext(doc)
    bg_policy = config.BackgroundPolicy.WHITE if white_bg else config.BackgroundPolicy.BLACK
    color_policy = config.ColorPolicy.BLACK if white_bg else config.ColorPolicy.COLOR
    if show_lineweight:
        cfg = config.Configuration(
            background_policy=bg_policy,
            color_policy=color_policy,
            lineweight_policy=config.LineweightPolicy.ABSOLUTE,
            lineweight_scaling=1.6,
            min_lineweight=0.18,
        )
    else:
        cfg = config.Configuration(
            background_policy=bg_policy,
            color_policy=color_policy,
            lineweight_policy=config.LineweightPolicy.ABSOLUTE,
            lineweight_scaling=0.0,
            min_lineweight=0.22,
        )

    out = MatplotlibBackend(ax)
    Frontend(ctx, out, config=cfg).draw_layout(doc.modelspace(), finalize=True)
    ax.set_aspect("equal")
    ax.autoscale_view()
    ax.axis("off")

    png_path = Path(png_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png_path, dpi=dpi, facecolor=bg_hex, bbox_inches="tight", pad_inches=0.15)
    plt.close(fig)


def save_and_render(
    doc: ezdxf.document.Drawing,
    dxf_path: str | Path,
    png_path: str | Path,
    show_lineweight: bool = True,
    dpi: int = 200,
    white_bg: bool = False,
):
    dxf_path = Path(dxf_path)
    dxf_path.parent.mkdir(parents=True, exist_ok=True)
    doc.saveas(dxf_path)
    render_dxf_to_png(doc, png_path, show_lineweight=show_lineweight, dpi=dpi, white_bg=white_bg)
