"""Realistic ruler-guided pencil drawing & Chinese handwriting engine for paper workbooks.

Open-source design references (verified via GitHub search):
- Gsllchb/Handright (BSD-3-Clause): https://github.com/Gsllchb/Handright
  (per-character baseline, rotation, scale, and spacing perturbation for natural Chinese handwriting)
- rough-stuff/rough (MIT): https://github.com/rough-stuff/rough
  (multi-pass stroke synthesis with subtle midpoint bow and endpoint overshoot)
"""

from __future__ import annotations

import math
import random
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont, ImageOps

# Student identity for workbook headers (verified from repository & user confirmation)
WB_CLASS = "24水工4班"
WB_STUDENT_ID = "2413100114"
WB_STUDENT_NAME = "冯宇浩"

# Font search order: natural Kai / handwriting fonts first, then CJK fallbacks
_FONT_CANDIDATES = [
    "/usr/share/fonts/truetype/arphic/ukai.ttc",
    "/usr/share/fonts/truetype/arphic-ukai/ukai.ttc",
    "/usr/share/fonts/opentype/lxgw-wenkai/LXGWWenKai-Regular.ttf",
    "/usr/share/fonts/truetype/lxgw-wenkai/LXGWWenKai-Regular.ttf",
    "/System/Library/Fonts/Supplemental/Songti.ttc",
    "/Library/Fonts/Kaiti.ttc",
    "/System/Library/Fonts/STHeiti Light.ttc",
    "/usr/share/fonts/opentype/noto/NotoSerifCJK-Regular.ttc",
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
]

_FONT_CACHE: dict[tuple[str, int], ImageFont.FreeTypeFont] = {}


def _find_font_path() -> str | None:
    for p in _FONT_CANDIDATES:
        if Path(p).is_file():
            return p
    return None


def _get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    path = _find_font_path()
    if path is None:
        return ImageFont.load_default()
    key = (path, size)
    if key not in _FONT_CACHE:
        _FONT_CACHE[key] = ImageFont.truetype(path, size=size)
    return _FONT_CACHE[key]


def load_workbook_page(path: str | Path, rotate_cw: int = 0) -> Image.Image:
    """Load full-resolution workbook photo, apply EXIF orientation, and rotate upright."""
    img = Image.open(path)
    img = ImageOps.exif_transpose(img).convert("RGB")
    if rotate_cw == 90:
        img = img.transpose(Image.Transpose.ROTATE_90)  # 90 CCW undoes 90 CW photo
    elif rotate_cw == 180:
        img = img.transpose(Image.Transpose.ROTATE_180)
    elif rotate_cw == 270:
        img = img.transpose(Image.Transpose.ROTATE_270)
    return img


def detect_page_frame(img: Image.Image) -> tuple[int, int, int, int]:
    """Detect the printed rectangular outer border (x0, y0, x1, y1) of a workbook page.

    Requires bright white paper on both sides of each candidate dark border line so
    dark desk/table margins around the sheet are never mistaken for the printed frame.
    """
    w, h = img.size
    small_w = 800
    small_h = int(h * small_w / w)
    gray = np.asarray(img.resize((small_w, small_h), Image.Resampling.BILINEAR).convert("L"), dtype=np.float32)

    paper_med = float(np.percentile(gray[int(small_h * 0.25) : int(small_h * 0.75), int(small_w * 0.2) : int(small_w * 0.8)], 75))
    dark = gray < (paper_med * 0.74)
    bright = gray > (paper_med * 0.76)

    def _find_h_border(r_start: int, r_end: int, fallback: int) -> int:
        best_r, best_score = fallback, 0.0
        for r in range(max(12, r_start), min(small_h - 12, r_end)):
            line_dark = float(dark[r - 1 : r + 2, int(small_w * 0.22) : int(small_w * 0.78)].any(axis=0).mean())
            if line_dark < 0.40:
                continue
            above_bright = float(bright[r - 12 : r - 4, int(small_w * 0.22) : int(small_w * 0.78)].mean())
            below_bright = float(bright[r + 4 : r + 12, int(small_w * 0.22) : int(small_w * 0.78)].mean())
            if above_bright > 0.55 and below_bright > 0.55:
                score = line_dark * (above_bright + below_bright)
                if score > best_score:
                    best_score = score
                    best_r = r
        return best_r

    def _find_v_border(c_start: int, c_end: int, y0_s: int, y1_s: int, fallback: int) -> int:
        best_c, best_score = fallback, 0.0
        for c in range(max(12, c_start), min(small_w - 12, c_end)):
            line_dark = float(dark[y0_s + 10 : y1_s - 10, c - 1 : c + 2].any(axis=1).mean())
            if line_dark < 0.40:
                continue
            left_bright = float(bright[y0_s + 10 : y1_s - 10, c - 12 : c - 4].mean())
            right_bright = float(bright[y0_s + 10 : y1_s - 10, c + 4 : c + 12].mean())
            if left_bright > 0.55 and right_bright > 0.55:
                score = line_dark * (left_bright + right_bright)
                if score > best_score:
                    best_score = score
                    best_c = c
        return best_c

    y0_s = _find_h_border(int(small_h * 0.14), int(small_h * 0.30), int(small_h * 0.20))
    y1_s = _find_h_border(int(small_h * 0.78), int(small_h * 0.94), int(small_h * 0.87))
    x0_s = _find_v_border(int(small_w * 0.08), int(small_w * 0.22), y0_s, y1_s, int(small_w * 0.13))
    x1_s = _find_v_border(int(small_w * 0.78), int(small_w * 0.94), y0_s, y1_s, int(small_w * 0.89))

    sx = w / small_w
    sy = h / small_h
    return (int(x0_s * sx), int(y0_s * sy), int(x1_s * sx), int(y1_s * sy))


class PageCanvas:
    """Realistic pencil & pen drawing canvas composited onto a photographed workbook page.

    Coordinates:
    - Normalized frame coordinates (u, v) in [0, 1] x [0, 1] map to the detected
      printed rectangular border (x0, y0) .. (x1, y1).
    - Negative v (e.g. v = -0.032) addresses the header strip right above the top border
      where '班级 / 学号 / 姓名' are printed!
    """

    def __init__(self, img: Image.Image, seed: int = 42):
        self.base = img
        self.w, self.h = img.size
        self.frame = detect_page_frame(img)
        self.fx0, self.fy0, self.fx1, self.fy1 = self.frame
        self.fw = max(1, self.fx1 - self.fx0)
        self.fh = max(1, self.fy1 - self.fy0)
        self.rng = random.Random(seed)

        # White canvas for multiply compositing (255 = transparent on paper)
        self.layer = Image.new("RGB", (self.w, self.h), (255, 255, 255))
        self.draw = ImageDraw.Draw(self.layer)

        # Scale stroke widths relative to 4096px reference width
        self.px_scale = self.w / 4096.0

    def pt(self, u: float, v: float) -> tuple[float, float]:
        """Convert normalized frame coords (u, v) to image pixels."""
        return (self.fx0 + u * self.fw, self.fy0 + v * self.fh)

    def ink_bbox(
        self,
        u0: float,
        v0: float,
        u1: float,
        v1: float,
        fallback: tuple[float, float, float, float] | None = None,
    ) -> tuple[float, float, float, float]:
        """Find tight normalized (u_min, v_min, u_max, v_max) of printed dark ink inside a search box.

        Allows ruler-guided pencil strokes to snap accurately to printed views on the photo
        (长对正、高平齐、宽相等) despite slight camera framing differences.
        """
        x0, y0 = int(self.fx0 + u0 * self.fw), int(self.fy0 + v0 * self.fh)
        x1, y1 = int(self.fx0 + u1 * self.fw), int(self.fy0 + v1 * self.fh)
        x0, x1 = max(0, min(self.w - 1, x0)), max(1, min(self.w, x1))
        y0, y1 = max(0, min(self.h - 1, y0)), max(1, min(self.h, y1))
        fb = fallback or (u0 + (u1 - u0) * 0.15, v0 + (v1 - v0) * 0.15, u1 - (u1 - u0) * 0.15, v1 - (v1 - v0) * 0.15)
        if x1 - x0 < 12 or y1 - y0 < 12:
            return fb
        crop = np.asarray(self.base.crop((x0, y0, x1, y1)).convert("L"), dtype=np.float32)
        paper = float(np.percentile(crop, 75))
        dark = crop < (paper * 0.68)
        # Require at least a small cluster of dark pixels to avoid dust specks
        ys, xs = np.where(dark)
        if len(xs) < 25:
            return fb
        px0 = x0 + float(np.percentile(xs, 1.5))
        px1 = x0 + float(np.percentile(xs, 98.5))
        py0 = y0 + float(np.percentile(ys, 1.5))
        py1 = y0 + float(np.percentile(ys, 98.5))
        return (
            (px0 - self.fx0) / self.fw,
            (py0 - self.fy0) / self.fh,
            (px1 - self.fx0) / self.fw,
            (py1 - self.fy0) / self.fh,
        )

    def _jitter(self, amp: float) -> float:
        return self.rng.uniform(-amp, amp) * self.px_scale

    def _stroke_color(self, style: str) -> tuple[int, int, int]:
        if style == "thick":
            # 2B mechanical pencil dark graphite
            base = self.rng.randint(44, 56)
            return (base, base + 1, base + 3)
        if style == "medium":
            base = self.rng.randint(58, 70)
            return (base, base + 1, base + 3)
        if style == "dashed":
            base = self.rng.randint(60, 74)
            return (base, base + 2, base + 4)
        if style == "thin":
            # 2H light construction / projection line
            base = self.rng.randint(108, 126)
            return (base, base + 2, base + 5)
        if style == "center":
            base = self.rng.randint(96, 114)
            return (base, base + 2, base + 4)
        # pen ink (dark blue-black gel pen)
        return (self.rng.randint(28, 38), self.rng.randint(34, 44), self.rng.randint(48, 62))

    def _draw_ruler_segment_px(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        width_px: float,
        color: tuple[int, int, int],
        wobble_px: float = 0.75,
        overshoot_px: float = 1.6,
        passes: int = 1,
    ):
        x1, y1 = p1
        x2, y2 = p2
        dx, dy = x2 - x1, y2 - y1
        dist = math.hypot(dx, dy)
        if dist < 1.0:
            return
        ux, uy = dx / dist, dy / dist
        nx, ny = -uy, ux

        for p_idx in range(passes):
            ov1 = self.rng.uniform(0.0, overshoot_px) * self.px_scale
            ov2 = self.rng.uniform(0.0, overshoot_px) * self.px_scale
            sx, sy = x1 - ux * ov1, y1 - uy * ov1
            ex, ey = x2 + ux * ov2, y2 + uy * ov2

            # Smooth ruler-guided midpoint bow + micro-jitter
            mid_bow = self.rng.uniform(-wobble_px, wobble_px) * self.px_scale
            pass_off = (p_idx - (passes - 1) / 2.0) * 0.9 * self.px_scale
            n_steps = max(4, int(dist / (22.0 * self.px_scale)))
            pts = []
            for i in range(n_steps + 1):
                t = i / n_steps
                bx = sx + (ex - sx) * t
                by = sy + (ey - sy) * t
                # Parabolic slight bow + tiny hand tremor
                bow = 4.0 * t * (1.0 - t) * mid_bow
                tremor = self.rng.uniform(-0.32, 0.32) * wobble_px * self.px_scale
                offset = bow + tremor + pass_off
                pts.append((bx + nx * offset, by + ny * offset))

            w_int = max(1, int(round(width_px * self.px_scale)))
            # Slightly vary color per pass for authentic graphite layering
            c_shift = self.rng.randint(-6, 8)
            col = tuple(max(20, min(230, c + c_shift)) for c in color)
            self.draw.line(pts, fill=col, width=w_int, joint="curve")

    def line(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        style: str = "thick",
    ):
        """Draw a ruler-guided pencil line between normalized frame points p1 and p2."""
        q1 = self.pt(*p1)
        q2 = self.pt(*p2)
        col = self._stroke_color(style)

        if style == "thick":
            self._draw_ruler_segment_px(q1, q2, width_px=4.4, color=col, wobble_px=0.85, overshoot_px=1.8, passes=2)
        elif style == "medium":
            self._draw_ruler_segment_px(q1, q2, width_px=3.2, color=col, wobble_px=0.75, overshoot_px=1.4, passes=1)
        elif style == "thin":
            self._draw_ruler_segment_px(q1, q2, width_px=2.0, color=col, wobble_px=0.65, overshoot_px=2.8, passes=1)
        elif style == "dashed":
            self._draw_dashed_px(q1, q2, dash_px=20.0, gap_px=10.0, width_px=3.2, color=col)
        elif style == "center":
            self._draw_centerline_px(q1, q2, width_px=2.1, color=col)

    def _draw_dashed_px(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        dash_px: float,
        gap_px: float,
        width_px: float,
        color: tuple[int, int, int],
    ):
        x1, y1 = p1
        x2, y2 = p2
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < 2.0:
            return
        ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
        d_len = dash_px * self.px_scale
        g_len = gap_px * self.px_scale
        pos = 0.0
        while pos < dist:
            seg_end = min(dist, pos + d_len * self.rng.uniform(0.9, 1.1))
            a = (x1 + ux * pos, y1 + uy * pos)
            b = (x1 + ux * seg_end, y1 + uy * seg_end)
            self._draw_ruler_segment_px(a, b, width_px=width_px, color=color, wobble_px=0.45, overshoot_px=0.5, passes=1)
            pos = seg_end + g_len * self.rng.uniform(0.88, 1.12)

    def _draw_centerline_px(
        self,
        p1: tuple[float, float],
        p2: tuple[float, float],
        width_px: float,
        color: tuple[int, int, int],
    ):
        x1, y1 = p1
        x2, y2 = p2
        dist = math.hypot(x2 - x1, y2 - y1)
        if dist < 2.0:
            return
        ux, uy = (x2 - x1) / dist, (y2 - y1) / dist
        long_d = 38.0 * self.px_scale
        short_d = 6.0 * self.px_scale
        gap = 8.0 * self.px_scale
        pos = 0.0
        is_long = True
        while pos < dist:
            step = long_d if is_long else short_d
            seg_end = min(dist, pos + step)
            a = (x1 + ux * pos, y1 + uy * pos)
            b = (x1 + ux * seg_end, y1 + uy * seg_end)
            self._draw_ruler_segment_px(a, b, width_px=width_px, color=color, wobble_px=0.4, overshoot_px=0.4, passes=1)
            pos = seg_end + gap
            is_long = not is_long

    def poly(self, pts: Sequence[tuple[float, float]], closed: bool = False, style: str = "thick"):
        for i in range(len(pts) - 1):
            self.line(pts[i], pts[i + 1], style=style)
        if closed and len(pts) >= 3:
            self.line(pts[-1], pts[0], style=style)

    def rect(self, u: float, v: float, du: float, dv: float, style: str = "thick"):
        self.poly([(u, v), (u + du, v), (u + du, v + dv), (u, v + dv)], closed=True, style=style)

    def curve(self, pts: Sequence[tuple[float, float]], style: str = "thick"):
        """Draw a smooth hand-drawn / French-curve polyline through normalized points."""
        if len(pts) < 2:
            return
        px_pts = [self.pt(u, v) for u, v in pts]
        col = self._stroke_color(style)
        w = 4.2 if style == "thick" else (3.0 if style == "dashed" else 2.2)
        if style == "dashed":
            for i in range(len(px_pts) - 1):
                if i % 2 == 0:
                    self._draw_ruler_segment_px(px_pts[i], px_pts[i + 1], width_px=w, color=col, wobble_px=0.5, overshoot_px=0.4)
            return
        jittered = [(x + self._jitter(0.7), y + self._jitter(0.7)) for x, y in px_pts]
        self.draw.line(jittered, fill=col, width=max(1, int(round(w * self.px_scale))), joint="curve")
        if style == "thick":
            jittered2 = [(x + self._jitter(0.9), y + self._jitter(0.9)) for x, y in px_pts]
            self.draw.line(jittered2, fill=col, width=max(1, int(round((w - 0.8) * self.px_scale))), joint="curve")

    def circle(self, center: tuple[float, float], radius_u: float, style: str = "thick"):
        """Draw a compass-drawn circle (radius given in normalized frame width u)."""
        cx, cy = self.pt(*center)
        r_px = radius_u * self.fw
        self.arc_px((cx, cy), r_px, r_px, 0.0, 368.0, style=style)
        # Tiny compass needle dot at center
        dot_r = max(1, int(round(2.0 * self.px_scale)))
        self.draw.ellipse((cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r), fill=(115, 118, 122))

    def arc(
        self,
        center: tuple[float, float],
        rx_u: float,
        ry_v: float,
        start_deg: float,
        end_deg: float,
        style: str = "thick",
    ):
        """Draw an elliptical/circular arc in normalized frame coordinates."""
        cx, cy = self.pt(*center)
        self.arc_px((cx, cy), rx_u * self.fw, ry_v * self.fh, start_deg, end_deg, style=style)

    def arc_px(
        self,
        center_px: tuple[float, float],
        rx_px: float,
        ry_px: float,
        start_deg: float,
        end_deg: float,
        style: str = "thick",
    ):
        cx, cy = center_px
        n = max(16, int(abs(end_deg - start_deg) / 5.0))
        col = self._stroke_color(style)
        w = 4.2 if style == "thick" else (3.0 if style == "dashed" else 2.2)
        pts = []
        r_drift = self.rng.uniform(-0.6, 0.6) * self.px_scale
        for i in range(n + 1):
            ang = math.radians(start_deg + (end_deg - start_deg) * i / n)
            dr = r_drift * math.sin(2.0 * ang) + self._jitter(0.35)
            # Note screen Y increases downward; math angles: 0=right, 90=up -> negate sin
            pts.append((cx + (rx_px + dr) * math.cos(ang), cy - (ry_px + dr) * math.sin(ang)))
        if style == "dashed":
            for i in range(0, len(pts) - 1, 2):
                self.draw.line(pts[i : i + 2], fill=col, width=max(1, int(round(w * self.px_scale))))
        else:
            self.draw.line(pts, fill=col, width=max(1, int(round(w * self.px_scale))), joint="curve")
            if style == "thick":
                pts2 = [(x + self._jitter(0.7), y + self._jitter(0.7)) for x, y in pts]
                self.draw.line(pts2, fill=col, width=max(1, int(round((w - 0.8) * self.px_scale))), joint="curve")

    def point_dot(self, p: tuple[float, float], label: str = "", dx_u: float = 0.008, dy_v: float = -0.012):
        """Draw a pencil-marked projection point (small filled dot + optional pencil label)."""
        x, y = self.pt(*p)
        r = max(2, int(round(5.0 * self.px_scale)))
        col = self._stroke_color("thick")
        self.draw.ellipse((x - r, y - r, x + r, y + r), fill=col)
        if label:
            self.handwrite(label, (p[0] + dx_u, p[1] + dy_v), size_px=38, ink="pencil")

    def handwrite(
        self,
        text: str,
        pos: tuple[float, float],
        size_px: int = 56,
        ink: str = "pen",
        letter_spacing: float = 0.04,
    ):
        """Render realistic perturbed handwriting (Handright-inspired) at normalized frame pos."""
        if not text:
            return
        x_cur, y_base = self.pt(*pos)
        scaled_size = max(14, int(round(size_px * self.px_scale)))
        col = self._stroke_color("pen" if ink == "pen" else "thick")
        slope = self.rng.uniform(-0.012, 0.012)  # slight natural handwriting slant

        for idx, ch in enumerate(text):
            if ch == " ":
                x_cur += scaled_size * 0.42
                continue
            ch_size = max(12, int(round(scaled_size * self.rng.uniform(0.94, 1.06))))
            font = _get_font(ch_size)
            bbox = font.getbbox(ch)
            cw = max(4, bbox[2] - bbox[0])
            ch_h = max(4, bbox[3] - bbox[1])

            pad = int(ch_size * 0.35)
            patch = Image.new("RGBA", (cw + 2 * pad, ch_h + 2 * pad), (255, 255, 255, 0))
            pdraw = ImageDraw.Draw(patch)
            c_jit = self.rng.randint(-5, 6)
            ch_col = tuple(max(18, min(200, c + c_jit)) for c in col) + (255,)
            pdraw.text((pad - bbox[0], pad - bbox[1]), ch, font=font, fill=ch_col)

            rot = self.rng.uniform(-3.6, 3.6)
            patch = patch.rotate(rot, resample=Image.Resampling.BICUBIC, expand=True)

            y_jit = self.rng.uniform(-0.055, 0.055) * scaled_size + idx * slope * scaled_size
            paste_x = int(round(x_cur - pad))
            paste_y = int(round(y_base - ch_h * 0.82 - pad + y_jit))

            # Composite onto white multiply layer
            rgb_patch = Image.new("RGB", patch.size, (255, 255, 255))
            rgb_patch.paste(patch, mask=patch.split()[3])
            # Multiply only the bounding region onto self.layer
            x0 = max(0, paste_x)
            y0 = max(0, paste_y)
            x1 = min(self.w, paste_x + patch.width)
            y1 = min(self.h, paste_y + patch.height)
            if x1 > x0 and y1 > y0:
                crop_bg = self.layer.crop((x0, y0, x1, y1))
                crop_fg = rgb_patch.crop((x0 - paste_x, y0 - paste_y, x1 - paste_x, y1 - paste_y))
                self.layer.paste(ImageChops.multiply(crop_bg, crop_fg), (x0, y0))

            kern = scaled_size * (letter_spacing + self.rng.uniform(-0.03, 0.05))
            x_cur += cw + kern

    def fill_header(
        self,
        class_pos: tuple[float, float] = (0.562, -0.013),
        id_pos: tuple[float, float] = (0.686, -0.013),
        name_pos: tuple[float, float] = (0.858, -0.013),
        size_px: int = 50,
    ):
        """Handwrite 班级 / 学号 / 姓名 into the printed header blanks above the page border."""
        self.handwrite(WB_CLASS, class_pos, size_px=size_px, ink="pen")
        self.handwrite(WB_STUDENT_ID, id_pos, size_px=int(size_px * 0.84), ink="pen", letter_spacing=0.01)
        self.handwrite(WB_STUDENT_NAME, name_pos, size_px=size_px, ink="pen")

    def render(self) -> Image.Image:
        """Composite graphite/pen layer onto the original paper photo with realistic texture."""
        # Subtle paper-tooth softening (0.5px blur) so strokes blend organically into camera focus
        soft = self.layer.filter(ImageFilter.GaussianBlur(radius=0.55 * self.px_scale))
        # Subtle graphite grain only where strokes exist (pixels < 245)
        arr = np.asarray(soft, dtype=np.int16)
        mask = arr.mean(axis=2) < 245
        if mask.any():
            rng_np = np.random.default_rng(self.rng.randint(0, 2**31 - 1))
            noise = rng_np.integers(-10, 14, size=arr.shape, dtype=np.int16)
            arr[mask] = np.clip(arr[mask] + noise[mask], 20, 255)
        textured = Image.fromarray(arr.astype(np.uint8), mode="RGB")
        return ImageChops.multiply(self.base, textured)
