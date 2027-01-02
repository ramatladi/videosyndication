#!/usr/bin/env python3
"""Code-rendered 3D (and other-dimension) scenes for Only Nerds (youtube.com/@OnlyNerdsHQ) explainer videos.

Sello, 12 Dec 2026: 3D and other-dimension explainers; the channel identity is Only Nerds only (no news-site
branding, links or mentions anywhere in the videos).
Every picture is drawn here from geometry (no AI images, no stock): a small painter's-algorithm 3D engine on
cairo (antialiased vector drawing), so a 4K frame costs the same as a small one apart from fill area.

A scene is a function scene(R, t, dur, p) that sets the camera and adds items; R.frame() draws them depth-sorted.
Scene types and their parameters are listed in SCENES; the video maker validates an AI scene plan against it.
"""
import math, colorsys
from functools import lru_cache
from pathlib import Path
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BRAND_DIR = HERE / "brand"
FONT_FILES = [HERE / "assets" / "Inter.ttf", Path("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf")]

PALETTE = {
    "red": (0.882, 0.051, 0.059), "cyan": (0.22, 0.74, 0.97), "amber": (0.98, 0.75, 0.14), "green": (0.13, 0.77, 0.37),
    "violet": (0.65, 0.55, 0.98), "pink": (0.96, 0.45, 0.71), "white": (0.93, 0.95, 0.98), "grey": (0.55, 0.6, 0.7),
    "blue": (0.36, 0.55, 1.0), "orange": (0.98, 0.45, 0.09), "teal": (0.08, 0.72, 0.65),
}
SEQ = ["cyan", "amber", "violet", "green", "pink", "blue", "orange", "teal"]


def col(name, default="cyan"):
    if isinstance(name, (tuple, list)):
        return tuple(name)
    return PALETTE.get(str(name or default), PALETTE[default])


def ease(u):
    u = min(1.0, max(0.0, u))
    return u * u * (3 - 2 * u)


def norm(v):
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else v


# ------------------------------------------------------------------ text
@lru_cache(maxsize=8)
def _font(size, weight):
    for f in FONT_FILES:
        try:
            ft = ImageFont.truetype(str(f), size)
            try:
                ft.set_variation_by_name(weight)
            except Exception:
                pass
            return ft
        except Exception:
            continue
    return ImageFont.load_default()


def pil_to_surface(im):
    """RGBA PIL image -> cairo ARGB32 surface (premultiplied, BGRA in memory)."""
    a = np.asarray(im.convert("RGBA"), dtype=np.uint16)
    alpha = a[..., 3:4]
    prem = (a[..., :3] * alpha // 255).astype(np.uint8)
    bgra = np.dstack([prem[..., 2], prem[..., 1], prem[..., 0], a[..., 3].astype(np.uint8)])
    h, w = bgra.shape[:2]
    stride = cairo.ImageSurface.format_stride_for_width(cairo.FORMAT_ARGB32, w)
    buf = bytearray(stride * h)
    arr = np.frombuffer(buf, dtype=np.uint8).reshape(h, stride)
    arr[:, : w * 4] = bgra.reshape(h, w * 4)
    return cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, w, h, stride)


@lru_cache(maxsize=512)
def text_surface(text, size, color=(1, 1, 1), weight="SemiBold", pill=True, max_width=0):
    ft = _font(int(size), weight)
    lines = [text]
    if max_width:
        words, lines, cur = text.split(), [], ""
        for w in words:
            trial = (cur + " " + w).strip()
            if cur and ft.getlength(trial) > max_width:
                lines.append(cur)
                cur = w
            else:
                cur = trial
        lines.append(cur)
    lh = int(size * 1.22)
    tw = int(max(ft.getlength(l) for l in lines))
    padx, pady = (int(size * 0.55), int(size * 0.32)) if pill else (2, 2)
    im = Image.new("RGBA", (tw + 2 * padx, lh * len(lines) + 2 * pady), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    if pill:
        d.rounded_rectangle([0, 0, im.width - 1, im.height - 1], radius=int(size * 0.45), fill=(6, 10, 20, 190),
                            outline=tuple(int(c * 255) for c in color) + (150,), width=max(1, int(size * 0.06)))
    for i, l in enumerate(lines):
        x = (im.width - ft.getlength(l)) / 2
        d.text((x, pady + i * lh), l, font=ft, fill=tuple(int(c * 255) for c in color) + (255,))
    return pil_to_surface(im)


@lru_cache(maxsize=8)
def logo_surface(name, height):
    im = Image.open(BRAND_DIR / name).convert("RGBA")
    im = im.resize((max(1, int(im.width * height / im.height)), int(height)), Image.LANCZOS)
    return pil_to_surface(im)


# ------------------------------------------------------------------ renderer
class Renderer:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
        self.ctx = cairo.Context(self.surface)
        self.unit = min(W, H)  # scenes are laid out for a square that fits the frame's short side
        # Safe areas (12 Dec 2026, Sello: must fit and never overlap on mobile and desktop). Shorts: YouTube's
        # buttons cover the right ~15% and the title/channel block the bottom ~22% on phones, the top bar ~10%.
        # Videos: keep clear of the player edges and the control bar.
        self.wide = W >= H
        self.safe = (0.05, 0.10, 0.95, 0.88) if self.wide else (0.06, 0.12, 0.84, 0.76)
        # labels read on a phone held upright too (a 16:9 video is then only ~220 pt tall): larger in videos
        self.label_k = 1.3 if self.wide else 1.0
        self.fit_box = None  # a scene may narrow the box its 3D content must stay in (to keep clear of its text)
        self.fit_s, self.fit_dx, self.fit_dy = 1.0, 0.0, 0.0
        self.cx = W * (0.5 if self.wide else (self.safe[0] + self.safe[2]) / 2)
        self.cy = H * (0.5 if self.wide else 0.44)
        self.bg = self._background()
        self.items = []
        self.overlays = []
        self.raster = []  # functions(BGRA array) painted straight onto the background: planets and particle light (sims.py)
        self._lab_shift = {}
        self.qc = set()  # layout problems seen while drawing (checked before upload)
        self.set_camera()

    def _background(self):
        s = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.W, self.H)
        c = cairo.Context(s)
        g = cairo.LinearGradient(0, 0, 0, self.H)
        g.add_color_stop_rgb(0, 0.02, 0.03, 0.06)
        g.add_color_stop_rgb(1, 0.035, 0.05, 0.10)
        c.set_source(g)
        c.paint()
        r = cairo.RadialGradient(self.cx, self.cy, 0, self.cx, self.cy, max(self.W, self.H) * 0.7)
        r.add_color_stop_rgba(0, 0.10, 0.16, 0.32, 0.55)
        r.add_color_stop_rgba(1, 0, 0, 0, 0)
        c.set_source(r)
        c.paint()
        rng = np.random.default_rng(7)
        for _ in range(int(self.W * self.H / 9000)):
            x, y = rng.random() * self.W, rng.random() * self.H
            c.set_source_rgba(0.7, 0.8, 1, rng.random() * 0.18)
            c.arc(x, y, self.unit * 0.0012 * (0.5 + rng.random()), 0, 2 * math.pi)
            c.fill()
        return s

    # camera: orbit around target; world Y is up
    def set_camera(self, yaw=0.6, pitch=0.35, dist=6.0, fov=45, target=(0, 0, 0), zoom=1.0):
        t = np.array(target, float)
        pos = t + dist * np.array([math.cos(pitch) * math.sin(yaw), math.sin(pitch), math.cos(pitch) * math.cos(yaw)])
        fwd = norm(t - pos)
        right = norm(np.cross(fwd, [0, 1, 0]))
        up = np.cross(right, fwd)
        self.cam_pos, self.R = pos, np.stack([right, up, fwd])
        self.f = self.fit_s * zoom * (1.0 if self.W >= self.H else 1.22) * (self.unit * 0.5) / math.tan(math.radians(fov) / 2)
        self.cam_dist = dist
        self.light = norm(np.array([-0.45, 0.8, 0.55]))
        self.view_dir = -fwd

    def project(self, P):
        P = np.atleast_2d(np.asarray(P, float))
        v = (P - self.cam_pos) @ self.R.T
        z = np.maximum(v[:, 2], 0.05)
        return np.stack([self.cx + self.fit_dx + self.f * v[:, 0] / z, self.cy + self.fit_dy - self.f * v[:, 1] / z], 1), z

    def fog(self, z):
        return float(np.clip(1.25 - 0.32 * (z - self.cam_dist), 0.25, 1.0))

    # ---------------- items (world-space)
    def sphere(self, p, r, color, alpha=1.0, glow=False):
        self.items.append(("sphere", np.asarray(p, float), r, col(color), alpha, glow))

    def bound(self, p, r):
        """Something painted by self.raster that auto_fit must keep inside the safe area."""
        self.items.append(("bound", np.asarray(p, float), r))

    def line(self, a, b, color, width=0.03, alpha=1.0):
        self.items.append(("line", np.asarray(a, float), np.asarray(b, float), col(color), width, alpha))

    def polyline(self, pts, color, width=0.03, alpha=1.0, closed=False):
        pts = np.asarray(pts, float)
        n = len(pts) if closed else len(pts) - 1
        for i in range(n):
            self.line(pts[i], pts[(i + 1) % len(pts)], color, width, alpha)

    def poly(self, pts, color, alpha=1.0, edge=None, two_sided=True, shade=True):
        self.items.append(("poly", np.asarray(pts, float), col(color), alpha, edge, two_sided, shade))

    def arrow(self, a, b, color, width=0.04, alpha=1.0, head=0.22):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = b - a
        L = np.linalg.norm(d)
        if L < 1e-6:
            return
        u = d / L
        tip_base = b - u * min(head, L * 0.5)
        self.line(a, tip_base, color, width, alpha)
        side = norm(np.cross(u, self.view_dir))
        hw = min(head, L * 0.5) * 0.55
        self.poly([b, tip_base + side * hw, tip_base - side * hw], color, alpha, shade=False)

    def label(self, p, text, color="white", size=0.034, alpha=1.0, offset=(0, 0)):
        if text:
            self.items.append(("label", np.asarray(p, float), str(text)[:60], col(color), size, alpha, offset))

    def screen_text(self, text, x, y, size=0.05, color="white", alpha=1.0, pill=False, weight="Bold", max_width=0.86):
        """Frame-anchored text (x, y as shares of width/height); used for titles and key numbers, never captions."""
        if text:
            self.overlays.append(("text", str(text), x, y, size, col(color), alpha, pill, weight, max_width))

    def screen_logo(self, name, x, y, height, alpha=1.0):
        self.overlays.append(("logo", name, x, y, height, alpha))

    # ---------------- fitting
    def measure(self):
        """Pixel bounding box of the 3D items queued for this frame (labels included, faint backdrops ignored);
        clears the queue without drawing."""
        xs, ys = [], []
        for it in self.items:
            kind = it[0]
            if kind in ("sphere", "bound"):
                (xy,), (z,) = self.project(it[1]); rr = self.f * it[2] / z
                xs += [xy[0] - rr, xy[0] + rr]; ys += [xy[1] - rr, xy[1] + rr]
            elif kind == "line":
                xy, _ = self.project(np.stack([it[1], it[2]])); xs += list(xy[:, 0]); ys += list(xy[:, 1])
            elif kind == "poly":
                if it[3] < 0.3 or max(it[2]) < 0.25:  # faint or very dark backdrop planes may run off-frame
                    continue
                xy, _ = self.project(it[1]); xs += list(xy[:, 0]); ys += list(xy[:, 1])
            elif kind == "label":
                (xy,), _ = self.project(it[1]); w = len(it[2]) * self.unit * it[4] * self.label_k * 0.32; h = self.unit * it[4] * self.label_k * 0.8
                xs += [xy[0] - w, xy[0] + w]; ys += [xy[1] - h, xy[1] + h]
        box = self.fit_box
        self.items, self.overlays, self.fit_box, self.raster = [], [], None, []
        return (min(xs), min(ys), max(xs), max(ys), box) if xs else None

    def auto_fit(self, fn, dur, p, samples=14):
        """Scale (never enlarge) and nudge a whole scene once so every frame of it stays inside the safe area."""
        self.fit_s, self.fit_dx, self.fit_dy = 1.0, 0.0, 0.0
        self.items, self.overlays, self.fit_box = [], [], None  # nothing left over from the previous scene
        boxes = []
        for i in range(samples):
            fn(self, dur * (i + 0.5) / samples, dur, p)
            b = self.measure()
            if b:
                boxes.append(b)
        if not boxes:
            return
        x0, y0 = min(b[0] for b in boxes), min(b[1] for b in boxes)
        x1, y1 = max(b[2] for b in boxes), max(b[3] for b in boxes)
        fb = next((b[4] for b in boxes if b[4]), None) or self.safe
        sx0, sy0, sx1, sy1 = fb[0] * self.W, fb[1] * self.H, fb[2] * self.W, fb[3] * self.H
        k = min(1.0, (sx1 - sx0) / max(1.0, x1 - x0), (sy1 - sy0) / max(1.0, y1 - y0))
        cx, cy = self.cx, self.cy
        nx0, nx1 = cx + (x0 - cx) * k, cx + (x1 - cx) * k
        ny0, ny1 = cy + (y0 - cy) * k, cy + (y1 - cy) * k
        dx = (sx0 - nx0) if nx0 < sx0 else (sx1 - nx1) if nx1 > sx1 else 0.0
        dy = (sy0 - ny0) if ny0 < sy0 else (sy1 - ny1) if ny1 > sy1 else 0.0
        self.fit_s, self.fit_dx, self.fit_dy = k, dx, dy

    # ---------------- draw
    def frame(self, fade=1.0):
        c = self.ctx
        c.set_source_surface(self.bg, 0, 0)
        c.paint()
        if self.raster:
            self.surface.flush()
            px = np.frombuffer(self.surface.get_data(), np.uint8).reshape(self.H, -1)
            for fn in self.raster:
                fn(px)
            self.surface.mark_dirty()
        drawn = []
        for it in self.items:
            kind = it[0]
            if kind == "sphere":
                (xy,), (z,) = self.project(it[1])
                drawn.append((z, it, xy, None))
            elif kind == "line":
                xy, z = self.project(np.stack([it[1], it[2]]))
                drawn.append((float(z.mean()), it, xy, z))
            elif kind == "poly":
                xy, z = self.project(it[1])
                drawn.append((float(z.mean()), it, xy, z))
            elif kind == "label":
                (xy,), (z,) = self.project(it[1])
                drawn.append((-1e9, it, xy, z))  # labels on top
        drawn.sort(key=lambda d: -d[0])
        placed = []
        for z, it, xy, zz in drawn:
            kind = it[0]
            if kind == "sphere":
                _, p, r, color, alpha, glow = it
                rr = self.f * r / z
                if rr < 0.4:
                    continue
                a = alpha * self.fog(z)
                if glow:
                    g = cairo.RadialGradient(xy[0], xy[1], rr * 0.5, xy[0], xy[1], rr * 3)
                    g.add_color_stop_rgba(0, *color, 0.35 * a)
                    g.add_color_stop_rgba(1, *color, 0)
                    c.set_source(g)
                    c.arc(xy[0], xy[1], rr * 3, 0, 2 * math.pi)
                    c.fill()
                g = cairo.RadialGradient(xy[0] - rr * 0.35, xy[1] - rr * 0.4, rr * 0.05, xy[0], xy[1], rr)
                hi = tuple(min(1, x * 0.45 + 0.6) for x in color)
                lo = tuple(x * 0.28 for x in color)
                g.add_color_stop_rgba(0, *hi, a)
                g.add_color_stop_rgba(0.55, *color, a)
                g.add_color_stop_rgba(1, *lo, a)
                c.set_source(g)
                c.arc(xy[0], xy[1], rr, 0, 2 * math.pi)
                c.fill()
            elif kind == "line":
                _, a3, b3, color, width, alpha = it
                w = max(0.6, self.f * width / float(zz.mean()))
                a = alpha * self.fog(float(zz.mean()))
                c.set_line_cap(cairo.LINE_CAP_ROUND)
                c.set_line_width(w)
                c.set_source_rgba(*color, a)
                c.move_to(*xy[0])
                c.line_to(*xy[1])
                c.stroke()
            elif kind == "poly":
                _, P, color, alpha, edge, two_sided, shade = it
                k = 1.0
                if shade and len(P) >= 3:
                    n = norm(np.cross(P[1] - P[0], P[2] - P[0]))
                    d = float(np.dot(n, self.light))
                    k = 0.32 + 0.68 * (abs(d) if two_sided else max(0.0, d))
                a = alpha * self.fog(float(zz.mean()))
                c.move_to(*xy[0])
                for q in xy[1:]:
                    c.line_to(*q)
                c.close_path()
                c.set_source_rgba(*(x * k for x in color), a)
                if edge:
                    c.fill_preserve()
                    c.set_line_width(max(0.5, self.unit * 0.0009))
                    c.set_source_rgba(*col(edge), a * 0.55)
                    c.stroke()
                else:
                    c.fill()
            elif kind == "label":
                _, p, text, color, size, alpha, offset = it
                s = text_surface(text, int(self.unit * size * self.label_k), color)
                x = xy[0] - s.get_width() / 2 + offset[0] * self.unit
                y = xy[1] - s.get_height() / 2 + offset[1] * self.unit
                x0, y0, x1, y1 = self.safe
                w, h = s.get_width(), s.get_height()
                x = min(max(x, self.W * x0), self.W * x1 - w)
                base = y
                # never let two labels overlap: try the label's last shift first (no jitter), then step away
                key = text
                tries = [self._lab_shift.get(key, 0)] + [k * sgn for k in range(0, 7) for sgn in (1, -1)]
                for k in tries:
                    y = min(max(base + k * h * 1.1, self.H * y0), self.H * y1 - h)
                    if not any(x < px1 and px < x + w and y < py1 and py < y + h for px, py, px1, py1 in placed):
                        self._lab_shift[key] = k
                        break
                else:
                    self.qc.add(f"label '{text}' overlaps another label")
                placed.append((x - 2, y - 2, x + w + 2, y + h + 2))
                c.set_source_surface(s, x, y)
                c.paint_with_alpha(alpha)
        for ov in self.overlays:
            if ov[0] == "text":
                _, text, x, y, size, color, alpha, pill, weight, mw = ov
                s = text_surface(text, int(self.unit * size), color, weight, pill,
                                 int(self.W * min(mw, self.safe[2] - self.safe[0])))
                c.set_source_surface(s, self.cx + self.W * (x - 0.5) - s.get_width() / 2, self.H * y - s.get_height() / 2)
                c.paint_with_alpha(alpha)
            else:
                _, name, x, y, height, alpha = ov
                s = logo_surface(name, int(self.unit * height))
                c.set_source_surface(s, self.cx + self.W * (x - 0.5) - s.get_width() / 2, self.H * y - s.get_height() / 2)
                c.paint_with_alpha(alpha)
        if fade < 1.0:
            c.set_source_surface(self.bg, 0, 0)
            c.paint_with_alpha(1.0 - max(0.0, fade))
        self.items, self.overlays, self.raster = [], [], []
        self.surface.flush()
        return self.surface.get_data()


# ------------------------------------------------------------------ geometry helpers
def rot_y(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])


def rot_x(a):
    c, s = math.cos(a), math.sin(a)
    return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])


def orbit_cam(R, t, dur, dist=6.0, pitch=0.38, speed=0.12, yaw0=0.5, target=(0, 0, 0), push=0.12):
    u = t / max(dur, 0.01)
    # swing gently instead of spinning round, so flat subjects (networks, lattices, boards) never turn edge-on
    swing = 0.42
    R.set_camera(yaw=yaw0 + swing * math.sin(speed * t / swing), pitch=pitch + 0.05 * math.sin(t * 0.3),
                 dist=dist * (1 - push * ease(u)), target=target)


def grow(t, start=0.0, length=1.2):
    return ease((t - start) / length)


# ------------------------------------------------------------------ scenes
def s_title(R, t, dur, p):
    """Opening card: rotating wireframe icosahedron inside a particle ring, the wordmark and the title.
    The plan's "opening" swaps the icosahedron for pictures from the video itself (sims.s_opening)."""
    if p.get("opening"):
        return sims.s_opening(R, t, dur, p)
    R.set_camera(yaw=0.4 + 0.25 * t, pitch=0.3, dist=6.5)
    phi = (1 + 5 ** 0.5) / 2
    V = np.array([(-1, phi, 0), (1, phi, 0), (-1, -phi, 0), (1, -phi, 0), (0, -1, phi), (0, 1, phi), (0, -1, -phi), (0, 1, -phi),
                  (phi, 0, -1), (phi, 0, 1), (-phi, 0, -1), (-phi, 0, 1)], float) * 0.62
    V = V @ rot_x(0.3 * t).T
    k = grow(t, 0, 1.5)
    for i in range(12):
        for j in range(i + 1, 12):
            if abs(np.linalg.norm(V[i] - V[j]) - 2 * 0.62) < 0.05:
                R.line(V[i] * k, V[j] * k, "cyan", 0.018, 0.85)
    for v in V:
        R.sphere(v * k, 0.07, "red", glow=True)
    n = 90
    for i in range(n):
        a = 2 * math.pi * i / n + 0.15 * t
        rr = 2.1 + 0.08 * math.sin(5 * a + t)
        R.sphere((rr * math.cos(a), 0.12 * math.sin(3 * a + t), rr * math.sin(a)), 0.028, SEQ[i % 4], 0.9 * k)
    wide = R.W >= R.H
    R.screen_logo("onlynerds/onlynerds-wordmark-white.png", 0.5, 0.11 if wide else 0.1, 0.07 if wide else 0.065, grow(t, 0.2, 0.8))
    R.fit_box = (0.05, 0.17, 0.95, 0.65) if wide else (0.06, 0.14, 0.84, 0.53)
    R.screen_text(p.get("field", "").upper(), 0.5, 0.71 if wide else 0.585, 0.03, "red", grow(t, 0.6), pill=False, weight="Bold")
    R.screen_text(p.get("title", ""), 0.5, 0.80 if wide else 0.665, 0.052 if wide else 0.058, "white", grow(t, 0.8), weight="Bold",
                  max_width=0.8 if wide else 0.78)


def s_outro(R, t, dur, p):
    R.set_camera(yaw=0.2 * t, pitch=0.25, dist=6)
    for i in range(60):
        a = 2 * math.pi * i / 60 + 0.3 * t
        y = 1.4 * math.sin(2 * a + t * 0.5) * 0.3
        R.sphere((1.6 * math.cos(a), y, 1.6 * math.sin(a)), 0.035, SEQ[i % 3], 0.8)
    wide = R.W >= R.H
    y = R.cy / R.H  # the mark sits in the middle of the particle ring
    R.screen_logo("onlynerds/onlynerds-mark-512.png", 0.5, y, 0.24, grow(t, 0, 0.8))
    R.screen_logo("onlynerds/onlynerds-wordmark-white.png", 0.5, y + (0.25 if wide else 0.17), 0.07, grow(t, 0.3, 0.8))
    R.screen_text("@OnlyNerdsHQ", 0.5, y + (0.33 if wide else 0.215), 0.032, "grey", grow(t, 0.6), weight="SemiBold")
    h = 0.18 if wide else 0.11  # keep the ring clear of the wordmark below it
    R.fit_box = (0.05 if wide else 0.06, y - h, 0.95 if wide else 0.84, y + h)


def s_lattice(R, t, dur, p):
    """Crystal lattice ('hex' graphene-like, 'square', 'cubic'); atoms vibrate ('circular' with direction ±1, 'linear',
    'wave' or 'none'). Two sublattices are coloured differently."""
    orbit_cam(R, t, dur, dist=p.get("dist", 6.5), pitch=0.75 if p.get("kind", "hex") != "cubic" else 0.45, speed=0.08)
    kind, motion, direction = p.get("kind", "hex"), p.get("motion", "circular"), 1 if p.get("direction", 1) >= 0 else -1
    amp = 0.11 * grow(t, 0.6, 1.5)
    atoms, subl = [], []
    if kind == "hex":
        a = 0.55
        a1, a2 = np.array([a * 1.5, 0, a * math.sqrt(3) / 2]), np.array([a * 1.5, 0, -a * math.sqrt(3) / 2])
        d = np.array([a, 0, 0])
        for i in range(-4, 5):
            for j in range(-4, 5):
                base = i * a1 + j * a2
                for s, off in ((0, np.zeros(3)), (1, d)):
                    q = base + off
                    if np.hypot(q[0], q[2]) < 2.5:
                        atoms.append(q); subl.append(s)
    elif kind == "cubic":
        for i in range(-2, 3):
            for j in range(-2, 3):
                for k in range(-2, 3):
                    atoms.append(np.array([i, j, k], float) * 0.6); subl.append((i + j + k) % 2)
    else:
        for i in range(-4, 5):
            for j in range(-4, 5):
                atoms.append(np.array([i, 0, j], float) * 0.5); subl.append((i + j) % 2)
    atoms = np.array(atoms)
    w = 2 * math.pi * 0.7
    disp = np.zeros_like(atoms)
    for n, (q, s) in enumerate(zip(atoms, subl)):
        sign = 1 if s == 0 else -1
        if motion == "circular":
            ph = w * t * direction
            disp[n] = sign * amp * np.array([math.cos(ph), 0, math.sin(ph)])
        elif motion == "linear":
            disp[n] = sign * amp * np.array([math.cos(w * t), 0, 0])
        elif motion == "wave":
            disp[n] = np.array([0, amp * 1.6 * math.sin(w * t - 2.2 * q[0]), 0])
    pos = atoms + disp
    bond = 0.56 if kind == "hex" else 0.61 if kind == "cubic" else 0.51
    for i in range(len(atoms)):
        for j in range(i + 1, len(atoms)):
            if np.linalg.norm(atoms[i] - atoms[j]) < bond:
                R.line(pos[i], pos[j], "grey", 0.03, 0.8)
    ca, cb = col(p.get("color_a", "cyan")), col(p.get("color_b", "amber"))
    for q, s in zip(pos, subl):
        R.sphere(q, 0.11 if kind != "cubic" else 0.09, ca if s == 0 else cb)
    if motion == "circular" and p.get("show_paths", True):
        for q, s in list(zip(atoms, subl))[: len(atoms)]:
            if np.hypot(q[0], q[2]) < 0.9:
                ring = [q + np.array([amp * math.cos(x), 0.0, amp * math.sin(x)]) for x in np.linspace(0, 2 * math.pi, 18)]
                R.polyline(ring, "white", 0.008, 0.45, closed=True)
    if p.get("label"):
        R.label((0, 0.9, 0), p["label"], p.get("label_color", "white"))
    if p.get("label_a"):
        R.label(atoms[0] + np.array([0, 0.35, 0]), p["label_a"], ca, 0.028)


def s_cone(R, t, dur, p):
    """Energy-band cones (Dirac cones). A gap opens to `gap` (0..1) over the scene; labels for upper/lower bands."""
    orbit_cam(R, t, dur, dist=7.8, pitch=0.28, speed=0.1)
    gap = float(p.get("gap", 0.4)) * grow(t, dur * 0.35, dur * 0.4)
    N, rmax = 26, 1.6
    rs = np.linspace(0, rmax, 9)
    th = np.linspace(0, 2 * math.pi, N + 1)
    for sgn, color in ((1, p.get("color_up", "cyan")), (-1, p.get("color_down", "amber"))):
        for i in range(len(rs) - 1):
            for j in range(N):
                quad = []
                for r_, a_ in ((rs[i], th[j]), (rs[i + 1], th[j]), (rs[i + 1], th[j + 1]), (rs[i], th[j + 1])):
                    z = sgn * (math.sqrt(r_ * r_ + gap * gap) * 0.85)
                    quad.append((r_ * math.cos(a_), z, r_ * math.sin(a_)))
                R.poly(quad, color, 0.78, edge="white")
    R.line((0, -1.8, 0), (0, 1.9, 0), "white", 0.012, 0.6)
    R.label((0, 1.95, 0), p.get("axis", "Energy"), "white", 0.028)
    if gap > 0.03 and p.get("gap_label"):
        R.arrow((1.9, -gap * 0.85, 0), (1.9, gap * 0.85, 0), "red", 0.025, 1.0, 0.12)
        R.label((1.9, 0.0, 0), p["gap_label"], "red", 0.03, offset=(0.14, 0))


SURF = {
    "gaussian": lambda x, y, k: 1.2 * np.exp(-(x * x + y * y) * 1.1) * k,
    "peaks": lambda x, y, k: k * (0.9 * np.exp(-((x - 0.7) ** 2 + (y - 0.4) ** 2) * 2) - 0.7 * np.exp(-((x + 0.8) ** 2 + (y + 0.5) ** 2) * 2) + 0.4 * np.exp(-((x + 0.2) ** 2 + (y - 1.1) ** 2) * 3)),
    "saddle": lambda x, y, k: 0.35 * (x * x - y * y) * k,
    "ripple": lambda x, y, k: 0.25 * np.sin(4 * np.hypot(x, y) - k * 6) / (1 + np.hypot(x, y)),
    "wave": lambda x, y, k: 0.3 * np.sin(2.5 * x - k * 5) * np.cos(1.2 * y),
    "well": lambda x, y, k: -1.1 * k / np.sqrt(x * x + y * y + 0.25) + 0.6 * k,
    "bowl": lambda x, y, k: 0.3 * (x * x + y * y) * k - 0.6 * k,
    "landscape": lambda x, y, k: k * (0.35 * np.sin(1.7 * x) * np.cos(1.3 * y) + 0.2 * np.sin(3.1 * x + 1.7 * y) + 0.15 * np.cos(2.3 * y - x)),
}


def s_surface(R, t, dur, p):
    """A 3D surface z = f(x, y): 'gaussian', 'peaks', 'saddle', 'ripple', 'wave', 'well', 'bowl', 'landscape'.
    Optional ball rolling to the lowest point ('ball': true), axis labels; "round": true cuts it to a round dish.""" 
    orbit_cam(R, t, dur, dist=6.0, pitch=0.5, speed=0.1)
    shape = p.get("shape", "peaks") if p.get("shape") in SURF else "peaks"
    animated = shape in ("ripple", "wave")
    k = (t * 0.25) if animated else grow(t, 0.2, 2.0)
    n = 26
    xs = np.linspace(-1.8, 1.8, n)
    X, Y = np.meshgrid(xs, xs)
    if p.get("round"):  # pull the square's outer points onto a circle: a round dish with a smooth rim
        rr = np.maximum(np.abs(X), np.abs(Y))
        rn = np.hypot(X, Y) + 1e-9
        X, Y = X * rr / rn, Y * rr / rn
    Z = SURF[shape](X, Y, k)
    lo, hi = float(Z.min()), float(Z.max()) + 1e-6
    for i in range(n - 1):
        for j in range(n - 1):
            zc = (Z[i, j] - lo) / (hi - lo) if hi - lo > 1e-3 else 0.5
            hue = 0.62 - 0.55 * zc
            c3 = colorsys.hsv_to_rgb(hue, 0.75, 0.95)
            quad = [(X[i, j], Z[i, j], Y[i, j]), (X[i, j + 1], Z[i, j + 1], Y[i, j + 1]), (X[i + 1, j + 1], Z[i + 1, j + 1], Y[i + 1, j + 1]), (X[i + 1, j], Z[i + 1, j], Y[i + 1, j])]
            R.poly(quad, c3, 0.92, edge=(0.05, 0.08, 0.15))
    if p.get("ball"):
        i, j = np.unravel_index(np.argmin(Z), Z.shape)
        start = np.array([1.5, 1.5])
        target = np.array([X[i, j], Y[i, j]])
        q = start + (target - start) * grow(t, dur * 0.3, dur * 0.5)
        zq = float(SURF[shape](np.array(q[0]), np.array(q[1]), k))
        R.sphere((q[0], zq + 0.1, q[1]), 0.1, "red", glow=True)
    for lab, pos in ((p.get("x_label"), (2.1, lo, 0)), (p.get("y_label"), (0, lo, 2.1)), (p.get("z_label"), (-1.9, hi + 0.2, -1.9))):
        if lab:
            R.label(pos, lab, "white", 0.026)


def s_curve(R, t, dur, p):
    """A growing curve on 3D axes: 'exp', 'logistic', 'decay', 'sine' ("cycles": 1-8, default 2), 'linear', 'step'. Markers: [{"x":0..1,"label":".."}].
    'dip' = a slow decline to a low point at x = 0.72, then a fast recovery by x = 0.84 (e.g. field strength around a reversal).
    'valley' = the critical benefit-to-cost ratio 8 + 2t + 4/t for t = 0.15..12 (steep fall, lowest at x = 0.107, slow climb).
    "x_label"/"x_start" name the right/left end of the axis.
    "level": 0..1 caps the main curve (e.g. 0.66 for 66% on a 0-100% axis; add "y_label").
    Compare two curves: "kind2" ('slow', 'flat', 'early', 'logistic', 'linear', 'exp', 'decay', 'loser' = rises with the first then dies away: a competition one side wins), "label1", "label2", "color2"."""
    R.set_camera(yaw=0.35 + 0.12 * math.sin(t * 0.4), pitch=0.22, dist=6.2, target=(0, 0.3, 0))
    kind = p.get("kind", "logistic")
    xs = np.linspace(0, 1, 240)
    cyc = max(1.0, min(8.0, float(p.get("cycles", 2))))  # sine: full waves across the axis (default 2)
    f = {"exp": lambda x: (np.exp(3.2 * x) - 1) / (math.exp(3.2) - 1), "logistic": lambda x: 1 / (1 + np.exp(-10 * (x - 0.45))),
         "decay": lambda x: np.exp(-4 * x), "sine": lambda x: 0.5 + 0.45 * np.sin(2 * cyc * math.pi * x), "linear": lambda x: x,
         "step": lambda x: (x > 0.5).astype(float) * 0.85 + 0.05,
         "dip": lambda x: np.where(x < 0.72, 0.85 - 0.75 * x / 0.72, np.minimum(0.85, 0.1 + 0.75 * (x - 0.72) / 0.12)),
         "valley": lambda x: (8 + 2 * (0.15 + 11.85 * x) + 4 / (0.15 + 11.85 * x)) / 35}.get(kind, lambda x: x)
    ys = f(xs) * float(p.get("level", 1.0))  # "level": where the main curve levels off, as a share of the axis
    Wd, Ht = 3.6, 2.2
    ox, oy = -Wd / 2, -0.9
    R.arrow((ox, oy, 0), (ox + Wd + 0.3, oy, 0), "grey", 0.018, 0.9, 0.12)
    R.arrow((ox, oy, 0), (ox, oy + Ht + 0.3, 0), "grey", 0.018, 0.9, 0.12)
    for gx in np.linspace(0, 1, 6)[1:]:
        R.line((ox + gx * Wd, oy, 0), (ox + gx * Wd, oy + Ht, 0), "grey", 0.005, 0.25)
    m = int(len(xs) * grow(t, 0.4, dur * 0.6))
    color = p.get("color", "cyan")
    pts = [(ox + x * Wd, oy + y * Ht, 0) for x, y in zip(xs[:m], ys[:m])]
    for i in range(len(pts) - 1):
        a, b = np.array(pts[i]), np.array(pts[i + 1])
        R.poly([a, b, b + (0, 0, -0.35), a + (0, 0, -0.35)], color, 0.35, shade=False)
        R.line(a, b, color, 0.035)
    if p.get("kind2"):  # a second curve to compare against (e.g. "trained start" vs "random start")
        f2 = {"exp": lambda x: (np.exp(3.2 * x) - 1) / (math.exp(3.2) - 1), "logistic": lambda x: 1 / (1 + np.exp(-10 * (x - 0.45))),
              "slow": lambda x: 0.55 * x + 0.25, "flat": lambda x: 0.45 + 0 * x, "early": lambda x: 0.35 + 0.3 * x, "linear": lambda x: x,
              "decay": lambda x: np.exp(-4 * x),
              "loser": lambda x: 0.6 / (1 + np.exp(-12 * (x - 0.3))) * np.exp(-5 * np.clip(x - 0.42, 0, None))}.get(p["kind2"], lambda x: x)
        ys2 = f2(xs)
        pts2 = [(ox + x * Wd, oy + y * Ht, 0.02) for x, y in zip(xs[:m], ys2[:m])]
        c2 = p.get("color2", "amber")
        for i in range(len(pts2) - 1):
            R.line(pts2[i], pts2[i + 1], c2, 0.035)
        if pts2:
            R.sphere(pts2[-1], 0.07, c2, glow=True)
            if p.get("label2"):
                R.label(np.array(pts2[-1]) + (0.1, -0.3, 0), p["label2"], c2, 0.026)
        if pts and p.get("label1"):
            R.label(np.array(pts[-1]) + (0.1, 0.3, 0), p["label1"], color, 0.026)
    if pts:
        R.sphere(pts[-1], 0.08, "red", glow=True)
        if m >= len(xs):  # once drawn, a pulse keeps travelling along the curve so the frame never freezes
            q = pts[int((t * 0.35 % 1.0) * (len(pts) - 1))]
            R.sphere(q, 0.055, "white", 0.9, glow=True)
    if p.get("x_label"):
        R.label((ox + Wd, oy - 0.3, 0), p["x_label"], "white", 0.026)
    if p.get("x_start"):  # what the left end of the axis means
        R.label((ox + 0.25, oy - 0.3, 0), p["x_start"], "white", 0.026)
    if p.get("y_label"):
        R.label((ox, oy + Ht + 0.45, 0), p["y_label"], "white", 0.026)
    for mk in p.get("markers", [])[:3]:
        x = float(mk.get("x", 0.5))
        if xs[max(m - 1, 0)] >= x:
            y = float(f(np.array([x]))[0]) * float(p.get("level", 1.0))
            P = np.array((ox + x * Wd, oy + y * Ht, 0))
            R.line((P[0], oy, 0), P, "amber", 0.012, 0.8)
            R.sphere(P, 0.07, "amber")
            R.label(P + (0, 0.35, 0), mk.get("label", ""), "amber", 0.027)


def s_bars(R, t, dur, p):
    """3D bar chart of up to 6 values: {"values":[...], "labels":[...], "unit":".."}; "hide_values": true for a
    ranking where only the order matters (bars should then be in rising order left to right); "label": what height means."""
    vals = [float(v) for v in p.get("values", [1, 2, 3])][:6] or [1]
    labels = list(p.get("labels", []))[:6]
    n = len(vals)
    vmax = max(abs(v) for v in vals) or 1
    R.set_camera(yaw=0.4 + 0.15 * math.sin(0.2 * t), pitch=0.38, dist=6.4, target=(0, 0.6, 0))  # all bars stay in view
    gap = 3.4 / n
    for i, v in enumerate(vals):
        h = 2.2 * abs(v) / vmax * grow(t, 0.3 + 0.25 * i, 1.2)
        x = -1.7 + gap * (i + 0.5)
        s = gap * 0.32
        c = SEQ[i % len(SEQ)]
        y0, y1 = 0.0, max(h, 0.01)
        corners = [(x - s, -s), (x + s, -s), (x + s, s), (x - s, s)]
        for k in range(4):
            (ax, az), (bx, bz) = corners[k], corners[(k + 1) % 4]
            R.poly([(ax, y0, az), (bx, y0, bz), (bx, y1, bz), (ax, y1, az)], c, 0.95)
        R.poly([(cx_, y1, cz) for cx_, cz in corners], c, 0.95)
        if (h > 0.05 or (v == 0 and t > 0.6 + 0.25 * i)) and not p.get("hide_values"):
            unit = p.get("unit", "")
            txt = f"{vals[i]:g}{(' ' + unit) if unit else ''}"
            R.label((x, y1 + 0.3, 0), txt, c, 0.03)
        if i < len(labels):
            R.label((x, -0.35, s * 2), labels[i], "white", 0.024)
    R.poly([(-1.9, 0, -0.6), (1.9, 0, -0.6), (1.9, 0, 0.6), (-1.9, 0, 0.6)], (0.15, 0.2, 0.3), 0.6, shade=False)
    if p.get("label"):  # what bar height means
        R.label((0, 3.0, 0), p["label"], "white", 0.028)


def s_stat(R, t, dur, p):
    """One key number, big, with orbiting rings: {"value":"23 meV", "label":"gap opened"}."""
    R.set_camera(yaw=0.3 * t, pitch=0.35, dist=6)
    for k, (r, c) in enumerate(((1.7, "cyan"), (2.0, "red"), (2.3, "violet"))):
        tilt = rot_x(0.5 + 0.4 * k) @ rot_y(0.3 * t * (1 if k % 2 else -1))
        m = int(64 * grow(t, 0.1 * k, 1.0))
        ring = [tilt @ np.array([r * math.cos(a), 0, r * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 64)[:m]]
        if len(ring) > 1:
            R.polyline(ring, c, 0.02, 0.8)
            R.sphere(ring[-1], 0.06, c, glow=True)
    wide = R.W >= R.H
    # the number and its label sit on their own dark panels so the rings never run through the text
    R.screen_text(p.get("value", ""), 0.5, 0.47 if wide else 0.44, 0.13, "white", grow(t, 0.3, 0.6), pill=True, weight="Bold")
    R.screen_text(p.get("label", ""), 0.5, 0.64 if wide else 0.535, 0.04, "amber", grow(t, 0.6, 0.6), pill=True, weight="SemiBold",
                  max_width=0.7)


def s_versus(R, t, dur, p):
    """Two things side by side, e.g. clockwise vs anticlockwise: {"left":"..","right":"..","mode":"spin"|"size"|"grow",
    "left_value":1, "right_value":2}. Optional "middle" (word between them, default "vs"), "spread" (default 1.35) and "scale" (sphere size, default 1).
    "right_count": 2..7 (mode "size") draws that many smaller spheres on the right instead of one (one big vs several small)."""
    R.set_camera(yaw=0.14 * math.sin(0.35 * t), pitch=0.3 + 0.05 * math.sin(0.27 * t), dist=4.8)  # never a still frame
    mode = p.get("mode", "spin")
    sp = float(p.get("spread", 1.35))  # half the distance between the two (smaller fits a tall frame better)
    for side, (x, c, lab) in enumerate(((-sp, p.get("left_color", "cyan"), p.get("left")), (sp, p.get("right_color", "amber"), p.get("right")))):
        sgn = 1 if side == 0 else -1
        if mode == "spin":
            a = 2.4 * t * sgn
            for k in range(8):
                b = a + 2 * math.pi * k / 8
                R.sphere((x + 0.7 * math.cos(b), 0.0, 0.7 * math.sin(b)), 0.08, c, 1.0 - 0.08 * k)
            ring = [(x + 0.7 * math.cos(b), 0, 0.7 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 40)]
            R.polyline(ring, c, 0.01, 0.4, closed=True)
            tip = a + 0.6 * sgn
            R.arrow((x + 0.95 * math.cos(a), 0, 0.95 * math.sin(a)), (x + 0.95 * math.cos(tip), 0, 0.95 * math.sin(tip)), c, 0.02, 0.9, 0.15)
            R.sphere((x, 0, 0), 0.14, "white")
        else:
            v = float(p.get("left_value" if side == 0 else "right_value", 1))
            mx = max(float(p.get("left_value", 1)), float(p.get("right_value", 1)), 1e-6)
            r = float(p.get("scale", 1.0)) * (0.25 + 0.6 * (v / mx) * grow(t, 0.3, 1.2)) * (1 + 0.03 * math.sin(2.2 * t + side))
            cnt = max(1, min(7, int(p.get("right_count", 1)))) if side == 1 else 1
            if cnt > 1:  # several smaller ones around the right-hand spot, each pulsing on its own
                for kk in range(cnt):
                    b = 2 * math.pi * kk / cnt + 0.15 * t
                    rk = 0.6 * r * (1 + 0.25 * math.sin(2.6 * t + 1.7 * kk) ** 2)
                    R.sphere((x + 0.8 * math.cos(b), 0.8 * math.sin(b), 0.2 * math.sin(b + 1)), rk, c, glow=True)
                R.label((x, -1.15, 0), lab, c, 0.032)
                continue
            R.sphere((x, 0, 0), r, c, glow=True)
            for k in range(3 + int(3 * v / mx)):  # small orbiting particles keep the comparison alive on screen
                b = 0.9 * t * sgn + 2 * math.pi * k / (3 + int(3 * v / mx))
                R.sphere((x + (r + 0.18) * math.cos(b), 0.12 * math.sin(b * 2), (r + 0.18) * math.sin(b)), 0.035, c, 0.85)
        R.label((x, -1.15, 0), lab, c, 0.032)
    R.label((0, 0, 0), p.get("middle", "vs"), "white", 0.03)


def s_molecule(R, t, dur, p):
    """Ball-and-stick molecule: preset 'water','co2','methane','benzene','caffeine','glucose','random'."""
    orbit_cam(R, t, dur, dist=5.6, pitch=0.3, speed=0.35)
    preset = p.get("preset", "random")
    elem = {"C": ("grey", 0.17), "H": ("white", 0.1), "O": ("red", 0.16), "N": ("blue", 0.16), "S": ("amber", 0.19), "P": ("orange", 0.19)}
    if preset == "water":
        A = [("O", (0, 0, 0)), ("H", (0.75, 0.55, 0)), ("H", (-0.75, 0.55, 0))]
    elif preset == "co2":
        A = [("C", (0, 0, 0)), ("O", (1.1, 0, 0)), ("O", (-1.1, 0, 0))]
    elif preset == "methane":
        A = [("C", (0, 0, 0))] + [("H", tuple(np.array(v) * 0.6)) for v in ((1, 1, 1), (1, -1, -1), (-1, 1, -1), (-1, -1, 1))]
    elif preset == "benzene":
        A = []
        for k in range(6):
            a = math.pi / 3 * k
            A.append(("C", (0.9 * math.cos(a), 0, 0.9 * math.sin(a))))
            A.append(("H", (1.55 * math.cos(a), 0, 1.55 * math.sin(a))))
    else:
        rng = np.random.default_rng(abs(hash(preset)) % 2 ** 32 if preset != "random" else int(p.get("seed", 3)))
        A, pts = [], [np.zeros(3)]
        A.append(("C", (0, 0, 0)))
        for k in range(14):
            base = pts[rng.integers(len(pts))]
            d = norm(rng.normal(size=3)) * 0.85
            q = base + d
            if all(np.linalg.norm(q - o) > 0.7 for o in pts):
                pts.append(q)
                A.append((rng.choice(["C", "C", "N", "O", "C", "S"]), tuple(q)))
        A = [(e, tuple(np.array(q) - np.mean(pts, 0))) for e, q in A]
    k = grow(t, 0, 1.2)
    P = [np.array(q) * k for _, q in A]
    for i in range(len(A)):
        for j in range(i + 1, len(A)):
            d = np.linalg.norm(np.array(A[i][1]) - np.array(A[j][1]))
            if d < 1.15:
                mid = (P[i] + P[j]) / 2
                R.line(P[i], mid, elem[A[i][0]][0], 0.06)
                R.line(mid, P[j], elem[A[j][0]][0], 0.06)
    for (e, _), q in zip(A, P):
        R.sphere(q, elem[e][1] * 1.4, elem[e][0])
    if p.get("label"):
        R.label((0, 1.7, 0), p["label"], "white", 0.032)


def s_orbits(R, t, dur, p):
    """Central body with orbiting bodies (planets, electrons, satellites): {"count":3, "center_label":"..", "labels":[..]}."""
    orbit_cam(R, t, dur, dist=6.8, pitch=0.42, speed=0.06)
    n = max(1, min(6, int(p.get("count", 3))))
    R.sphere((0, 0, 0), 0.38, p.get("center_color", "amber"), glow=True)
    labels = p.get("labels", [])
    for i in range(n):
        r = 0.9 + 0.45 * i
        tilt = rot_x(0.12 * i)
        ring = [tilt @ np.array([r * math.cos(a), 0, r * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 64)]
        R.polyline(ring, "grey", 0.008, 0.5, closed=True)
        a = t * (1.4 / (1 + i)) + i * 1.7
        q = tilt @ np.array([r * math.cos(a), 0, r * math.sin(a)])
        R.sphere(q, 0.1 + 0.03 * (i % 3), SEQ[i % len(SEQ)])
        if i < len(labels):
            R.label(q + (0, 0.3, 0), labels[i], SEQ[i % len(SEQ)], 0.024)
    if p.get("center_label"):
        R.label((0, 0.75, 0), p["center_label"], "amber", 0.028)


def s_helix(R, t, dur, p):
    """DNA double helix with base pairs; optional highlighted region ("highlight": true, "label": "..")."""
    R.set_camera(yaw=0.4 * t, pitch=0.15, dist=6.2)
    n = 26
    m = int(n * grow(t, 0, 1.6))
    pairs = ["cyan", "amber", "green", "pink"]
    for i in range(m):
        y = -2.1 + 4.2 * i / (n - 1)
        a = i * 0.55
        p1 = np.array([0.8 * math.cos(a), y, 0.8 * math.sin(a)])
        p2 = np.array([0.8 * math.cos(a + math.pi), y, 0.8 * math.sin(a + math.pi)])
        hl = p.get("highlight") and 10 <= i <= 14
        R.line(p1, (p1 + p2) / 2, pairs[i % 4] if not hl else "red", 0.05)
        R.line((p1 + p2) / 2, p2, pairs[(i + 2) % 4] if not hl else "red", 0.05)
        R.sphere(p1, 0.1, "violet")
        R.sphere(p2, 0.1, "blue")
        if i:
            a0 = (i - 1) * 0.55
            y0 = -2.1 + 4.2 * (i - 1) / (n - 1)
            R.line((0.8 * math.cos(a0), y0, 0.8 * math.sin(a0)), p1, "violet", 0.04)
            R.line((0.8 * math.cos(a0 + math.pi), y0, 0.8 * math.sin(a0 + math.pi)), p2, "blue", 0.04)
    if p.get("label"):
        R.label((1.4, 0.3, 0), p["label"], "red" if p.get("highlight") else "white", 0.03)


def s_network(R, t, dur, p):
    """3D network of nodes and links with signals travelling along links (neurons, internet, social or ML models).
    {"layers": [3,5,5,2]} draws a layered neural network instead of a random cloud; "labels": per layer.
    "mode": "bursts" (random cloud only): in the first half every node flashes at once, in the second half small nearby groups
    flash each at its own time; "label_a"/"label_b" are shown in the first/second half."""
    layers = p.get("layers")
    orbit_cam(R, t, dur, dist=6.4, pitch=0.25, speed=0.12, yaw0=0.15 if layers else 0.5)
    rng = np.random.default_rng(int(p.get("seed", 5)))
    nodes, edges = [], []
    if layers:
        layers = [max(1, min(8, int(x))) for x in layers][:6]
        L = len(layers)
        idx = []
        for li, cnt in enumerate(layers):
            row = []
            for k in range(cnt):
                row.append(len(nodes))
                nodes.append(np.array([-1.9 + 3.8 * li / max(L - 1, 1), (k - (cnt - 1) / 2) * 0.55, 0.0]))
            idx.append(row)
        for a, b in zip(idx, idx[1:]):
            edges += [(i, j) for i in a for j in b]
    else:
        for _ in range(int(p.get("count", 28))):
            nodes.append(norm(rng.normal(size=3)) * (1.0 + 0.9 * rng.random()))
        for i in range(len(nodes)):
            d = sorted(range(len(nodes)), key=lambda j: np.linalg.norm(nodes[i] - nodes[j]))
            edges += [(i, j) for j in d[1:3] if i < j]
    k = grow(t, 0, 1.2)
    for i, j in edges:
        R.line(nodes[i] * k, nodes[j] * k, "grey", 0.01, 0.45)
    for e, (i, j) in enumerate(edges):
        ph = (t * 0.7 + e * 0.37) % 1.0
        if (e * 7) % 3 == 0:
            q = nodes[i] + (nodes[j] - nodes[i]) * ph
            R.sphere(q * k, 0.04, "amber", glow=True)
    if p.get("mode") == "bursts" and not layers:  # first half: the whole network flashes as one; second half: small groups, each at its own time
        half = dur * 0.5
        cents = [nodes[c] for c in range(0, len(nodes), max(1, len(nodes) // 5))][:5]
        grp = [int(np.argmin([np.linalg.norm(q - c) for c in cents])) for q in nodes]
        for n_, q in enumerate(nodes):
            if t < half:
                on = 1.0  # the whole network lit together, pulsing as one
            else:
                on = math.sin(2 * math.pi * (t / 1.4 + grp[n_] / len(cents))) ** 12
            R.sphere(q * k, 0.1 + 0.07 * on * (0.75 + 0.25 * math.sin(4 * t)), "amber" if on > 0.4 else "blue", glow=on > 0.4)
        lab = p.get("label_a") if t < half else p.get("label_b")
        if lab:
            R.label((0, 2.1, 0), lab, "white", 0.03)
        return
    for n_, q in enumerate(nodes):
        R.sphere(q * k, 0.1, SEQ[(n_ * 3) % 4])
    if layers and p.get("labels"):
        for li, lab in enumerate(p["labels"][: len(layers)]):  # directly under its own layer
            R.label((-1.9 + 3.8 * li / max(len(layers) - 1, 1), -(layers[li] - 1) / 2 * 0.55 - 0.45, 0), lab, "white", 0.024)
    if p.get("label"):
        R.label((0, 2.1, 0), p["label"], "white", 0.03)


def s_particles(R, t, dur, p):
    """Many particles: 'gas' (random motion in a box), 'flow' (stream past an obstacle), 'swarm' (gathering),
    'split' (one population splitting into two groups; "share" 0.02..0.5 = the share that goes right, in amber,
    default 0.5; "label_a"/"label_b" name the left/right group)."""
    orbit_cam(R, t, dur, dist=6.5, pitch=0.35, speed=0.08)
    mode = p.get("mode", "gas")
    rng = np.random.default_rng(11)
    N = 140
    share = min(0.5, max(0.02, float(p.get("share", 0.5))))
    base = rng.uniform(-1.6, 1.6, (N, 3))
    vel = rng.normal(size=(N, 3))
    for k in range(N):
        if mode == "gas":
            q = base[k] + 0.6 * np.sin(vel[k] * t * 0.8 + k)
        elif mode == "flow":
            x = (base[k, 0] + 0.7 * t) % 3.4 - 1.7
            r = math.hypot(x, base[k, 1])
            push = 0.35 / max(r, 0.3)
            q = np.array([x, base[k, 1] * (1 + push * 0.8), base[k, 2] * 0.6])
        elif mode == "split":
            u = grow(t, dur * 0.25, dur * 0.5)
            side = (1 if k % 2 else -1) if share >= 0.5 else (1 if k < round(N * share) else -1)
            q = base[k] * (0.6 - 0.25 * u) + np.array([side * 1.2 * u, 0, 0])
        else:
            u = grow(t, 0.3, dur * 0.6)
            q = base[k] * (1 - 0.75 * u) + 0.1 * np.sin(vel[k] * t)
        c = (SEQ[k % 2] if share >= 0.5 else ("amber" if k < round(N * share) else "cyan")) if mode == "split" else SEQ[k % 4]
        R.sphere(q, 0.045, c)
    if mode in ("gas", "swarm"):
        b = 1.9
        cube = [(-b, -b, -b), (b, -b, -b), (b, b, -b), (-b, b, -b), (-b, -b, b), (b, -b, b), (b, b, b), (-b, b, b)]
        for i, j in ((0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)):
            R.line(cube[i], cube[j], "grey", 0.008, 0.35)
    if mode == "flow":
        R.sphere((0, 0, 0), 0.35, "red")
    for key, pos in (("label_a", (-1.3, 1.6, 0)), ("label_b", (1.3, 1.6, 0)), ("label", (0, 2.1, 0))):
        if p.get(key):
            R.label(pos, p[key], "white", 0.028)


def s_globe(R, t, dur, p):
    """Earth-like globe with latitude/longitude grid, glowing points ("points": count) and an optional atmosphere band.
    "sites": [{"lat":35.8,"lon":139.6,"label":"Wako"},..] marks real places (the camera keeps them facing the viewer,
    "points" then defaults to 0); "link": true joins the sites with a glowing line (a cable or a baseline)."""
    sites = [x for x in (p.get("sites") or []) if isinstance(x, dict)][:4]
    r = 1.5
    if sites:
        la = sum(math.radians(float(x.get("lat", 0))) for x in sites) / len(sites)
        lo = sum(math.radians(float(x.get("lon", 0))) for x in sites) / len(sites)
        R.set_camera(yaw=math.pi / 2 - lo + 0.18 * math.sin(0.25 * t), pitch=max(-1.2, min(1.2, la)) * 0.8, dist=5.4)
    else:
        R.set_camera(yaw=0.25 * t, pitch=0.3, dist=5.4)
    for lat in np.linspace(-60, 60, 5):
        a = math.radians(lat)
        ring = [(r * math.cos(a) * math.cos(b), r * math.sin(a), r * math.cos(a) * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 48)]
        R.polyline(ring, "blue", 0.01, 0.55, closed=True)
    for lon in range(0, 180, 30):
        b = math.radians(lon)
        ring = [(r * math.cos(a) * math.cos(b), r * math.sin(a), r * math.cos(a) * math.sin(b)) for a in np.linspace(0, 2 * math.pi, 48)]
        R.polyline(ring, "blue", 0.01, 0.55, closed=True)
    R.sphere((0, 0, 0), r * 0.985, (0.05, 0.16, 0.32), 0.92)
    rng = np.random.default_rng(int(p.get("seed", 2)))
    for k in range(int(p.get("points", 0 if sites else 14))):
        v = norm(rng.normal(size=3)) * r * 1.01
        R.sphere(v, 0.05 + 0.03 * math.sin(t * 2 + k) ** 2, p.get("point_color", "amber"), glow=True)
    sv = []
    for k, x in enumerate(sites):
        a, b = math.radians(float(x.get("lat", 0))), math.radians(float(x.get("lon", 0)))
        v = np.array([math.cos(a) * math.cos(b), math.sin(a), math.cos(a) * math.sin(b)]) * r * 1.01
        sv.append(v)
        R.sphere(v, 0.07, p.get("point_color", "amber"), glow=True)
        if x.get("label"):
            R.label(v * 1.18 + np.array([0, 0.25 if k % 2 == 0 else -0.25, 0]), str(x["label"]), "amber", 0.028)
    if p.get("link") and len(sv) >= 2:
        for a_, b_ in zip(sv, sv[1:]):
            arc = [norm(a_ + (b_ - a_) * u) * r * 1.03 for u in np.linspace(0, grow(t, 0.5, 1.5), 24)]
            if len(arc) > 1:
                R.polyline(arc, "cyan", 0.02, 0.95)
    if p.get("atmosphere"):
        ring = [(1.85 * math.cos(b), 0.25 * math.sin(3 * b + t), 1.85 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 72)]
        R.polyline(ring, "cyan", 0.02, 0.6, closed=True)
    if p.get("label"):
        R.label((0, 2.0, 0), p["label"], "white", 0.03)


def s_shells(R, t, dur, p):
    """Layered sphere cut-away (atom, cell, planet, star): {"layers":["core","mantle","crust"]}. Optional "radii": each
    layer's outer radius as a share of the whole (e.g. Earth [0.19, 0.55, 0.97, 1.0]: true proportions, crust drawn just visible).
    "dipole": "axial dipole" adds a bar-magnet field: an arrow along the spin axis and field-line loops, with that label."""
    orbit_cam(R, t, dur, dist=6.0, pitch=0.4, speed=0.1)
    layers = list(p.get("layers", ["core", "middle", "outer"]))[:5] or ["core"]
    n = len(layers)
    open_ = grow(t, 0.4, 1.6)
    for i in range(n - 1, -1, -1):
        radii = p.get("radii") if isinstance(p.get("radii"), list) and len(p.get("radii")) == n else None
        r = 1.7 * max(0.05, min(1.0, float(radii[i]))) if radii else 0.45 + 1.25 * (i + 1) / n
        c = SEQ[i % len(SEQ)]
        # draw a shell as latitude bands, leaving a wedge open toward the camera
        for la in np.linspace(-80, 80, 9):
            a1, a2 = math.radians(la), math.radians(la + 20)
            for lo in np.linspace(0, 340, 18):
                b1, b2 = math.radians(lo), math.radians(lo + 20)
                if open_ > 0 and (lo < 90 * open_) and i < n:
                    continue
                q = [(r * math.cos(a) * math.cos(b), r * math.sin(a), r * math.cos(a) * math.sin(b)) for a, b in ((a1, b1), (a1, b2), (a2, b2), (a2, b1))]
                R.poly(q, c, 0.9 if i == 0 else 0.55)
        R.label((r * 0.7 * math.cos(math.radians(45)), 0.15 - 0.3 * i, r * 0.7 * math.sin(math.radians(45))), layers[i], c, 0.026)
    if p.get("dipole"):  # a bar-magnet field: arrow along the spin axis and field-line loops around it
        g = grow(t, 1.2, 1.5)
        R.arrow((0, -2.05, 0), (0, -2.05 + 4.1 * g, 0), "white", 0.035, 0.95, 0.22)
        for L in (2.3, 3.0):
            for ph in (0.0, math.pi / 2, math.pi, 1.5 * math.pi):
                pts = []
                for th in np.linspace(0.35, math.pi - 0.35, 40):
                    rr = L * math.sin(th) ** 2
                    pts.append((rr * math.sin(th) * math.cos(ph + 0.2 * t), rr * math.cos(th), rr * math.sin(th) * math.sin(ph + 0.2 * t)))
                R.polyline(pts[: max(2, int(len(pts) * g))], "cyan", 0.012, 0.6)
        R.label((0, 2.35, 0), p["dipole"] if isinstance(p["dipole"], str) else "axial dipole", "white", 0.03)


def _arm(R, base, tgt, seg=(1.1, 1.45)):
    """Two-link arm from base (x,0,z) reaching tgt; returns the joints."""
    rel = tgt - base
    yaw = math.atan2(rel[2], rel[0])
    d = math.hypot(rel[0], rel[2])
    h = tgt[1] - 0.4
    L1, L2 = seg
    D = min(math.hypot(d, h), L1 + L2 - 1e-3)
    a2 = math.acos(max(-1, min(1, (D * D - L1 * L1 - L2 * L2) / (2 * L1 * L2))))
    a1 = math.atan2(h, d) + math.atan2(L2 * math.sin(a2), L1 + L2 * math.cos(a2))
    dirv = np.array([math.cos(yaw), 0, math.sin(yaw)])
    j0 = base + np.array([0, 0.4, 0])
    j1 = j0 + L1 * (dirv * math.cos(a1) + np.array([0, math.sin(a1), 0]))
    j2 = j1 + L2 * (dirv * math.cos(a1 - a2) + np.array([0, math.sin(a1 - a2), 0]))
    R.line(base, j0, "grey", 0.18)
    R.line(j0, j1, "amber", 0.14)
    R.line(j1, j2, "amber", 0.11)
    for j in (j0, j1, j2):
        R.sphere(j, 0.12, "white")
    return j2


def s_robot(R, t, dur, p):
    """Robot arm(s) reaching for targets; "targets": count, "label": text, "arms": 1 or 2 (2 = a two-armed robot
    passing an object between its hands, for bimanual tasks)."""
    two = int(p.get("arms", 1)) >= 2
    if two:  # face the robot so both arms are always in view
        R.set_camera(yaw=0.35 * math.sin(0.25 * t), pitch=0.38, dist=6.2, target=(0, 0.8, 0.4))
    else:
        orbit_cam(R, t, dur, dist=6.4, pitch=0.35, speed=0.1, target=(0, 0.7, 0))
    R.poly([(-2.2, 0, -2.2), (2.2, 0, -2.2), (2.2, 0, 2.2), (-2.2, 0, 2.2)], (0.1, 0.14, 0.22), 0.5, shade=False)
    if two:
        R.poly([(-1.45, 0, -0.4), (1.45, 0, -0.4), (1.45, 0, 0.4), (-1.45, 0, 0.4)], "grey", 0.9)
        # an object moves in an arc in front; both hands hold it from either side
        a = 0.6 * math.sin(t * 0.8)
        obj = np.array([0.55 * math.sin(a), 1.0 + 0.25 * math.sin(t * 1.1), 1.0 + 0.2 * math.cos(a)])
        R.sphere(obj, 0.2, "green", glow=True)
        for sx in (-1, 1):
            _arm(R, np.array([1.1 * sx, 0, 0]), obj + np.array([0.22 * sx, 0, 0]), seg=(1.1, 1.1))
    else:
        n = int(p.get("targets", 3))
        targets = [np.array([1.3 * math.cos(2 * math.pi * k / n), 0.2, 1.3 * math.sin(2 * math.pi * k / n)]) for k in range(n)]
        phase = (t / 2.2) % n
        k = int(phase)
        u = ease(phase - k)
        tgt = targets[k] * u + targets[(k - 1) % n] * (1 - u)
        R.poly([(-0.5, 0, -0.5), (0.5, 0, -0.5), (0.5, 0, 0.5), (-0.5, 0, 0.5)], "grey", 0.9)
        j2 = _arm(R, np.array([0.0, 0, 0]), tgt)
        for q in targets:
            R.sphere(q, 0.12, "green" if np.linalg.norm(q - j2) < 0.15 else "cyan", glow=True)
    if p.get("label"):
        R.label((0, 2.4, 0), p["label"], "white", 0.03)

def s_chip(R, t, dur, p):
    """Microchip / computer: grid of blocks with signal pulses along traces; "label", "blocks": labels for 4 blocks."""
    orbit_cam(R, t, dur, dist=7.0, pitch=0.85, speed=0.07)
    R.poly([(-2, 0, -2), (2, 0, -2), (2, 0, 2), (-2, 0, 2)], (0.05, 0.25, 0.18), 0.95, shade=False)
    blocks = list(p.get("blocks", []))
    pos = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for i, (x, z) in enumerate(pos):
        s, hgt = 0.55, 0.25 + 0.1 * (i % 2)
        c = SEQ[i]
        cs = [(x - s, z - s), (x + s, z - s), (x + s, z + s), (x - s, z + s)]
        for k in range(4):
            (ax, az), (bx, bz) = cs[k], cs[(k + 1) % 4]
            R.poly([(ax, 0, az), (bx, 0, bz), (bx, hgt, bz), (ax, hgt, az)], (0.12, 0.13, 0.16), 1)
        R.poly([(a, hgt, b) for a, b in cs], c, 0.9)
        if i < len(blocks):
            R.label((x, hgt + 0.35, z), blocks[i], c, 0.024)
    traces = [((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1)), ((-1, -1), (1, 1))]
    for e, ((ax, az), (bx, bz)) in enumerate(traces):
        R.line((ax, 0.02, az), (bx, 0.02, bz), "amber", 0.025, 0.7)
        ph = (t * 0.6 + e * 0.23) % 1
        R.sphere((ax + (bx - ax) * ph, 0.08, az + (bz - az) * ph), 0.06, "white", glow=True)
    if p.get("label"):
        R.label((0, 1.3, 0), p["label"], "white", 0.03)


def _tesseract(t):
    V = np.array([[x, y, z, w] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1) for w in (-1, 1)], float)
    E = [(i, j) for i in range(16) for j in range(i + 1, 16) if np.sum(np.abs(V[i] - V[j])) == 2]
    a, b = 0.5 * t, 0.3 * t
    Rxw = np.eye(4); Rxw[0, 0] = Rxw[3, 3] = math.cos(a); Rxw[0, 3] = -math.sin(a); Rxw[3, 0] = math.sin(a)
    Ryz = np.eye(4); Ryz[1, 1] = Ryz[2, 2] = math.cos(b); Ryz[1, 2] = -math.sin(b); Ryz[2, 1] = math.sin(b)
    V = V @ (Rxw @ Ryz).T
    k = 2.6 / (2.6 - V[:, 3])
    return V[:, :3] * k[:, None] * 0.75, E, V[:, 3]


def s_dimensions(R, t, dur, p):
    """Point -> line -> square -> cube -> tesseract (4D, rotating in its fourth dimension). "stop": 1..4 sets the
    highest dimension reached; "start": 0..3 the dimension it opens on (e.g. start 2, stop 3: flat square -> cube);
    "labels" true shows 0D..4D tags."""
    R.set_camera(yaw=0.5 + 0.15 * t, pitch=0.3, dist=7)
    stop = int(p.get("stop", 4))
    start = max(0, min(stop, int(p.get("start", 0))))
    seg = max(dur / (stop - start + 1), 0.5)
    step = start + min(stop - start, int(t / seg))
    u = ease((t % seg) / 0.9) if step > start else 1.0
    if step >= 4 or stop == 4 and step == 4:
        V, E, w = _tesseract(t)
        for i, j in E:
            c = "violet" if abs(w[i] - w[j]) > 0.5 else "cyan"
            R.line(V[i], V[j], c, 0.025)
        for q in V:
            R.sphere(q, 0.07, "red")
        lab = "4D"
    else:
        s = 0.9
        signs = [(x, y, z) for x in ((-1, 1) if step >= 1 else (0,)) for y in ((-1, 1) if step >= 2 else (0,)) for z in ((-1, 1) if step >= 3 else (0,))]
        grow_axis = [1.0, 1.0, 1.0]
        if step:
            grow_axis[step - 1] = u  # the newest dimension stretches out of the previous shape
        pts = [np.array([sx * s * grow_axis[0], sy * s * grow_axis[1], sz * s * grow_axis[2]]) for sx, sy, sz in signs]
        for i in range(len(signs)):
            for j in range(i + 1, len(signs)):
                if sum(a != b for a, b in zip(signs[i], signs[j])) == 1:
                    R.line(pts[i], pts[j], "cyan", 0.03)
        for q in pts:
            R.sphere(q, 0.1, "red", glow=True)
        lab = f"{step}D"
    if p.get("labels", True):
        R.screen_text(lab, 0.5, 0.81 if R.W >= R.H else 0.71, 0.07, "amber", 1.0, weight="Bold")
    R.fit_box = (0.05, 0.10, 0.95, 0.74) if R.W >= R.H else (0.06, 0.12, 0.84, 0.65)


def s_wave(R, t, dur, p):
    """Waves: 'interference' (two sources), 'standing', 'packet' — drawn as a 3D height field of dots."""
    orbit_cam(R, t, dur, dist=7.4, pitch=0.6, speed=0.07)
    mode = p.get("mode", "interference")
    n = 34
    xs = np.linspace(-2, 2, n)
    X, Y = np.meshgrid(xs, xs)
    if mode == "standing":
        Z = 0.4 * np.sin(2.4 * X) * np.cos(2.0 * t)
    elif mode == "packet":
        Z = 0.5 * np.exp(-((X - (t * 0.5 % 4 - 2)) ** 2) * 2) * np.cos(7 * X - 5 * t)
    else:
        d1, d2 = np.hypot(X + 0.8, Y), np.hypot(X - 0.8, Y)
        Z = 0.18 * (np.sin(6 * d1 - 4 * t) + np.sin(6 * d2 - 4 * t))
    for i in range(0, n):
        for j in range(0, n):
            z = Z[i, j]
            hue = 0.58 - 0.4 * (z + 0.4) / 0.8
            R.sphere((X[i, j], z, Y[i, j]), 0.035, colorsys.hsv_to_rgb(min(max(hue, 0), 1), 0.8, 1.0))
    if mode == "interference":
        for sx in (-0.8, 0.8):
            R.sphere((sx, 0.5, 0), 0.1, "red", glow=True)
    if p.get("label"):
        R.label((0, 1.4, 0), p["label"], "white", 0.03)


def s_cells(R, t, dur, p):
    """Biological cells: membranes with nuclei, dividing or being targeted by small particles ("mode":"divide"|"target")."""
    orbit_cam(R, t, dur, dist=6.0, pitch=0.3, speed=0.09)
    mode = p.get("mode", "divide")
    u = grow(t, dur * 0.25, dur * 0.5)
    centers = [(-0.7 * u, 0, 0), (0.7 * u, 0, 0)] if mode == "divide" else [(0, 0, 0)]
    for c in centers:
        c = np.array(c)
        for k in range(160):
            th = math.acos(1 - 2 * (k + 0.5) / 160)
            ph = math.pi * (1 + 5 ** 0.5) * k
            r = 1.05 + 0.04 * math.sin(3 * ph + 2 * t)
            R.sphere(c + r * np.array([math.sin(th) * math.cos(ph), math.cos(th), math.sin(th) * math.sin(ph)]), 0.05, "pink", 0.55)
        R.sphere(c, 0.42, "violet", glow=True)
    if mode == "target":
        for k in range(10):
            a = 2 * math.pi * k / 10
            r = 2.4 - 1.3 * grow(t, 0.3 + 0.1 * k, dur * 0.6)
            R.sphere((r * math.cos(a), 0.4 * math.sin(a * 2), r * math.sin(a)), 0.08, "amber", glow=True)
    if p.get("label"):
        R.label((0, 1.6, 0), p["label"], "white", 0.03)



def s_signals(R, t, dur, p):
    """Two signals (brain regions, clocks, oscillators) drawn as glowing traces that drift into step ("lock": true,
    phase difference shrinks over the scene) or out of step ("lock": false). {"top": "frontal", "bottom":
    "parietal", "lock": true, "label": "in step"}. For synchrony, phase locking, coupling, resonance.
    "rates": [1.3, 1.0] draws the two traces ticking at different rates instead (the faster one shows more waves)."""
    R.set_camera(yaw=0.12 * math.sin(0.3 * t), pitch=0.18, dist=5.6, target=(0, 0, 0))
    lock = bool(p.get("lock", True))
    u = ease(min(1.0, t / max(dur * 0.7, 0.1)))
    lag = (1.6 * (1 - u)) if lock else (1.6 * u)
    xs = np.linspace(-2.0, 2.0, 140)
    rates = p.get("rates") if isinstance(p.get("rates"), list) and len(p.get("rates")) == 2 else None
    if rates:  # two different tick rates: no phase drift needed, the faster trace shows more waves
        lag = 0.0
    for row, (name, c, extra) in enumerate(((p.get("top", "signal A"), "cyan", 0.0), (p.get("bottom", "signal B"), "amber", lag))):
        y0 = 0.75 - 1.5 * row
        rf = max(0.5, min(2.0, float(rates[row]))) if rates else 1.0
        pts = [(x, y0 + 0.42 * math.sin(4.2 * rf * x - 2.4 * rf * t + extra), 0) for x in xs]
        for a, b in zip(pts, pts[1:]):
            R.line(a, b, c, 0.03)
        R.sphere(pts[-1], 0.07, c, glow=True)
        R.label((-2.0, y0 + 0.75, 0), name, c, 0.028)
    # dashed guides at the peaks of the top trace show whether the bottom one is in step
    for k in range(4):
        x = -1.5 + k
        R.line((x, -1.25, 0), (x, 1.25, 0), "grey", 0.008, 0.35)
    if rates:
        R.label((0, -1.75, 0), p.get("label") or "different rates", "white", 0.03)
        return
    in_step = lag < 0.35
    tag = p.get("label") or ("in step" if lock else "out of step")
    R.label((0, -1.75, 0), tag if (in_step == lock) else ("drifting into step" if lock else "drifting apart"),
            "green" if in_step else "white", 0.03)

def s_race(R, t, dur, p):
    """A race of burning fuses, one per possible outcome, all lit at once; the first to burn out lights its lamp and is the
    result: {"labels":["A 50%",..], "speeds":[0.5,0.3,0.2], "runs":[[0.6,1.3,0.9],..]} (fuse lengths for each run, shown
    one after another), "label": ".."."""
    R.set_camera(yaw=0.16 * math.sin(0.35 * t), pitch=0.2, dist=6.2, target=(0, 0, 0))
    speeds = [float(v) for v in p.get("speeds", [0.5, 0.3, 0.2])][:4]
    runs = p.get("runs") or [[0.6, 1.3, 0.9]]
    seg = dur / len(runs)
    k = min(len(runs) - 1, int(t / seg))
    lens, tt = [float(v) for v in runs[k]], t - k * seg
    n = min(len(speeds), len(lens))
    times = [lens[i] / speeds[i] for i in range(n)]
    win = min(range(n), key=lambda i: times[i])
    burn = min(1.0, max(0.0, (tt - 0.12 * seg) / (0.5 * seg)))  # share of the race run so far
    tau, done = burn * times[win], burn >= 1.0
    scale = 3.1 / max(max(r) for r in runs)
    x0, lit = -1.75, tt > 0.12 * seg
    for i in range(n):
        y, c = ((n - 1) / 2 - i) * 1.15 - 0.1, SEQ[i]
        xe, xb = x0 + lens[i] * scale, x0 + min(lens[i], speeds[i] * tau) * scale
        R.line((x0, y, 0), (xe, y, 0), "grey", 0.02, 0.45)  # the burnt path
        if xe - xb > 0.01:
            R.line((xb, y, 0), (xe, y, 0), c, 0.085)
        on = done and i == win
        pulse = 1 + 0.07 * math.sin(6 * t)
        R.sphere((xe + 0.2, y, 0), 0.19 * (pulse if on else 1), "amber" if on else (0.25, 0.29, 0.36), glow=on)
        if on:
            for q in range(10):
                a = 2 * math.pi * q / 10 + 0.5 * t
                R.line((xe + 0.2 + 0.28 * math.cos(a), y + 0.28 * math.sin(a), 0),
                       (xe + 0.2 + 0.38 * math.cos(a), y + 0.38 * math.sin(a), 0), "amber", 0.025)
        if lit and not done:
            R.sphere((xb, y, 0), 0.075, "orange", glow=True)
            for q in range(7):
                u = (t * 2.3 + q * 0.37) % 1.0
                a = 2.4 * q + 5 * t
                R.sphere((xb - 0.28 * u, y + 0.16 * u * math.sin(a), 0.16 * u * math.cos(a)), 0.022, "amber", 1 - u)
        lab = (p.get("labels") or [])[i:i + 1]
        if lab:
            R.label((x0 + 0.35, y + 0.4, 0), lab[0], c, 0.03)
        if on:
            R.label((xe + 0.2, y + 0.4, 0) if xe > x0 + 1.4 else (xe + 0.95, y, 0), "wins", "amber", 0.03)
    if p.get("label"):
        R.label((0, 2.0, 0), p["label"], "white", 0.03)


def s_tally(R, t, dur, p):
    """Repeated trials dropping one ball each into its outcome's stack until the shares show: {"values":[50,30,20],
    "labels":["A","B","C"]} (whole numbers, 120 balls at most in all).
    Optional "unit" (what one ball stands for), "start" and "span" (shares of the scene: first ball, time to drop them all), "dot": false (no idle dot at the end)."""
    R.set_camera(yaw=0.2 + 0.12 * math.sin(0.3 * t), pitch=0.2, dist=6.4, target=(0, 0.9, 0))
    vals = [int(v) for v in p.get("values", [50, 30, 20])][:4]
    order = np.random.default_rng(4).permutation([i for i, v in enumerate(vals) for _ in range(v)])
    span, fall, first = dur * float(p.get("span", 0.72)), 0.55, dur * float(p["start"]) if p.get("start") is not None else 0.3
    n, cnt, landed = len(vals), [0] * len(vals), [0] * len(vals)
    gap, d, per = 3.9 / n, 0.215, 5
    for q, i in enumerate(order):
        t0 = first + span * q / len(order)
        if t < t0:
            break
        j = cnt[i]; cnt[i] += 1
        x = (i - (n - 1) / 2) * gap + (j % per - (per - 1) / 2) * d
        y = (j // per) * d + 0.1
        u = min(1.0, (t - t0) / fall)
        landed[i] += u >= 1
        R.sphere((x, y + (2.65 - y) * (1 - u * u), 0), 0.1, SEQ[i])
    for i in range(n):
        x = (i - (n - 1) / 2) * gap
        R.line((x - 0.6, -0.02, 0), (x + 0.6, -0.02, 0), "grey", 0.03)
        R.label((x, -0.35, 0), (p.get("labels") or [""] * n)[i], SEQ[i], 0.03)
        R.label((x, 3.1, 0), str(landed[i]), SEQ[i], 0.04)
    if p.get("unit"):
        if R.W >= R.H:
            for k, q in enumerate(str(p["unit"]).replace(" = ", " =|").split("|")):
                R.screen_text(q, 0.82, 0.42 + 0.075 * k, 0.060, "white", grow(t, first - 1.2, 0.6))
        else:
            R.screen_text(p["unit"], 0.5, 0.73, 0.046, "white", grow(t, first - 1.2, 0.6)); R.fit_box = (0.06, 0.12, 0.84, 0.70)
    if sum(landed) == len(order) and p.get("dot", True):  # keep the finished tally alive
        a = 0.8 * t
        R.sphere((1.9 * math.cos(a), -0.02, 0.5 + 0.4 * math.sin(a)), 0.035, "white", 0.8, glow=True)


def s_star(R, t, dur, p):
    """A star network: one hub linked to every leaf, each a helper (cyan) or a free rider (amber). "mode":
    'pay' (every helper sends a benefit to each neighbour, free riders send nothing), 'updates' (first 'death first': a leaf
    dies and the hub's copy fills it; then from "switch" (0..1) 'birth first': a leaf's offspring replaces the hub),
    'mix' (leaves copy a helper hub, then the well paid hub reproduces most). "leaves": 6..10."""
    R.set_camera(yaw=0.12 * math.sin(0.3 * t), pitch=1.0 + 0.04 * math.sin(0.4 * t), dist=6.2)
    n, mode = max(4, min(10, int(p.get("leaves", 8)))), p.get("mode", "pay")
    at = [np.array([1.75 * math.cos(2 * math.pi * i / n + 0.2), 0, 1.75 * math.sin(2 * math.pi * i / n + 0.2)]) for i in range(n)]
    col2 = {1: "cyan", 0: "amber"}
    hub = 1 if mode != "updates" else 0
    leaf = [1 if i % 3 == 1 else 0 for i in range(n)] if mode != "updates" else [1 if i % 2 else 0 for i in range(n)]
    sw = float(p.get("switch", 0.5)) * dur
    ev, tag = [], None  # events: (start, kind, leaf)
    if mode == "updates":
        step = max(1.7, (sw - 0.6) / 4)
        ev = [(0.6 + step * k, "db", (1 + 2 * k) % n) for k in range(int((sw - 0.6) / step + 0.01))]
        step2 = max(1.9, (dur - sw - 0.4) / 4)
        ev += [(sw + 0.2 + step2 * k, "bd", (2 * k + 5 if k % 2 == 0 else 2 * k) % n) for k in range(int((dur - sw - 0.4) / step2 + 0.01))]
        tag = "death first" if t < sw else "birth first"
    elif mode == "mix":
        todo = [i for i in range(n) if not leaf[i]][:-2]  # two free riders are left for the second half
        step = max(1.0, (sw - 0.6) / max(1, len(todo)))
        ev = [(0.6 + step * k, "db", i) for k, i in enumerate(todo) if 0.6 + step * (k + 1) <= sw + 0.1]
        ev += [(sw + 0.3 + 0.75 * k, "out", (3 * k) % n) for k in range(max(0, int((dur - sw - 1.0) / 0.75)))]
        tag = "leaves copy the hub" if t < sw else "the hub reproduces more often"
    if mode == "updates" and t >= sw:
        leaf = [i % 4 == 1 and 1 or 0 for i in range(n)]
        leaf[5 % n] = 1
    dead, travel = {}, []
    for t0, kind, i in ev:
        if mode == "updates" and (t0 < sw) != (t < sw):
            continue
        u = (t - t0) / {"db": 1.5, "bd": 1.6, "out": 0.7}[kind]
        if u < 0:
            break
        if kind == "db":
            if u >= 1:
                leaf[i] = hub
            else:
                dead[i] = max(0.0, 1 - u / 0.35)
                if u > 0.4:
                    travel.append((at[i] * ease((u - 0.4) / 0.6), hub))
        elif kind == "bd":
            if u >= 1:
                hub = leaf[i]
            else:
                travel.append((at[i] * (1 - ease(u)), leaf[i]))
        elif u < 1:
            travel.append((at[i] * ease(u), hub))
        else:
            leaf[i] = hub
    for q in at:
        R.line((0, 0, 0), q, "grey", 0.025, 0.7)
    for i, q in enumerate(at):
        k = dead.get(i, 1.0)
        if i in dead:  # an empty place
            ring = [q + np.array([0.2 * math.cos(a), 0, 0.2 * math.sin(a)]) for a in np.linspace(0, 2 * math.pi, 20)]
            R.polyline(ring, "white", 0.018, 0.8, closed=True)
        if k > 0.02:
            R.sphere(q, 0.2 * k, col2[leaf[i]], k)
    grown = 0.34 + (0.05 * sum(leaf) / n if mode == "mix" else 0) + 0.01 * math.sin(2.5 * t)
    R.sphere((0, 0, 0), grown, col2[hub], glow=mode == "mix" and t >= sw)
    for q, c in travel:
        R.sphere(q + np.array([0, 0.3, 0]), 0.13, col2[c], glow=True)
    if mode == "pay":
        u = ease((t * 0.45) % 1.0)
        for i, q in enumerate(at):
            off = norm(np.cross(q, [0, 1, 0])) * 0.09
            if hub and t > 0.8:
                R.sphere(q * (0.2 + 0.68 * u) + off, 0.055, "green", glow=True)
            if leaf[i] and t > 0.8:
                R.sphere(q * (0.88 - 0.68 * u) - off, 0.055, "green", glow=True)
        tag = p.get("label")
    if tag:
        R.label((0, 0, -2.55), tag, "white", 0.032)
    R.label((-0.95, 0, 2.6), "helper", "cyan", 0.03)
    R.label((0.95, 0, 2.6), "free rider", "amber", 0.03)


# ---- Lorenz-63 (sigma 10, rho 28, beta 8/3), integrated for real (RK4, dt 0.01)
def _lz(v):
    x, y, z = v[..., 0], v[..., 1], v[..., 2]
    return np.stack([10 * (y - x), x * (28 - z) - y, x * y - 8 / 3 * z], -1)


def _lz_step(v, h=0.01):
    a = _lz(v); b = _lz(v + h / 2 * a); c = _lz(v + h / 2 * b); d = _lz(v + h * c)
    return v + h / 6 * (a + 2 * b + 2 * c + d)


@lru_cache(maxsize=2)
def _lorenz(controlled, steps=3600):
    """(path, nudge steps). Controlled: whenever a look ahead shows X getting close to the other side, the best of a
    set of small pushes (at most 0.9 in size, on a path some 40 across) is added to the state."""
    v = np.array([1.0, 1.0, 20.0])
    for _ in range(1530):
        v = _lz_step(v)
    while v[0] < 6:
        v = _lz_step(v)
    for _ in range(640):  # start early in a long stay on the right-hand wing
        v = _lz_step(v)
    rng, path, hits = np.random.default_rng(1), [], []
    for k in range(steps):
        if controlled and k % 10 == 0:
            push = np.vstack([np.zeros(3), rng.normal(size=(300, 3))])
            push[1:] *= (rng.random(300) ** 0.7 * 0.9 / np.linalg.norm(push[1:], axis=1))[:, None]
            w, low = v + push, np.full(301, 1e9)
            for _ in range(160):
                w = _lz_step(w); low = np.minimum(low, w[:, 0])
            if low[0] < 1.6:
                i = int(np.argmax(low))
                v = v + push[i]; hits.append(k)
        v = _lz_step(v); path.append(v)
    return np.array(path), tuple(hits)


def _lz_draw(R, t, controlled, off=0.0, scale=0.078, rate=85, tail=420, ghost=True, skip=40):
    P, hits = _lorenz(controlled)
    Q = np.stack([P[:, 0] * scale + off, (P[:, 2] - 25) * scale, P[:, 1] * scale * 0.8], 1)
    if ghost:  # the whole two-winged shape, faint
        G, _ = _lorenz(False)
        g = np.stack([G[:, 0] * scale + off, (G[:, 2] - 25) * scale, G[:, 1] * scale * 0.8], 1)[:2600:5]
        for a, b in zip(g, g[1:]):
            R.line(a, b, "grey", 0.007, 0.22)
    m = min(len(Q) - 1, int(skip + t * rate))
    lo = max(0, m - tail)
    for i in range(lo, m - 2, 3):
        R.line(Q[i], Q[min(i + 3, m)], "cyan" if P[i, 0] > 0 else "amber", 0.026, 0.25 + 0.75 * (i - lo) / max(1, m - lo))
    R.sphere(Q[m], 0.085, "white", glow=True)
    for h in hits:
        if 0 <= m - h < 60:  # a nudge: a short red flash where it was applied
            u = (m - h) / 60
            R.sphere(Q[h], 0.12 + 0.1 * u, "red", 1 - 0.8 * u, glow=True)


def s_lorenz(R, t, dur, p):
    """The Lorenz-63 'butterfly', integrated from its real equations: "mode": 'free' (the path jumps between its two wings at
    irregular times), 'controlled' (small red-flash nudges keep it on the right-hand wing), 'compare' (both side by side)."""
    R.set_camera(yaw=0.22 * math.sin(0.25 * t), pitch=0.12, dist=6.2)
    mode = p.get("mode", "free")
    if mode == "compare":
        _lz_draw(R, t, False, -1.55, 0.06, skip=320); _lz_draw(R, t, True, 1.35, 0.06, skip=320)
        R.label((-1.55, 2.0, 0), "left alone", "amber", 0.032)
        R.label((1.35, 2.0, 0), "small nudges", "cyan", 0.032)
        return
    _lz_draw(R, t, mode == "controlled")
    R.label((1.0, 2.15, 0), p.get("right", "target wing"), "cyan", 0.032)
    R.label((-1.0, 2.15, 0), p.get("left", "other wing"), "amber", 0.032)
    if mode == "controlled":
        R.label((0, -2.1, 0), "red flash = small nudge", "white", 0.03)


def s_trace(R, t, dur, p):
    """A quantity over time against a threshold it should stay above. "kind": 'lorenz' (the real Lorenz-63 X value, which
    keeps crossing) or 'wind' (polar vortex wind: left alone it falls to about -12 m/s, steered it stays above 30)."""
    R.set_camera(yaw=0.14 * math.sin(0.3 * t), pitch=0.14, dist=6.2, target=(0, 0.1, 0))
    W, x0 = (5.2, -2.6) if R.W >= R.H else (4.0, -2.0)
    u = min(1.0, 0.03 + t / (dur * 0.78))
    xs = np.linspace(0, 1, 420)
    if p.get("kind", "lorenz") == "lorenz":
        P, _ = _lorenz(False)
        y = P[np.linspace(0, 2300, 420).astype(int), 0] * 0.075
        rows, th = [(y, None)], 0.0
        R.label((x0 + 0.5, 1.75, 0), "target side", "cyan", 0.03)
        R.label((x0 + 0.5, -1.7, 0), "flipped", "amber", 0.03)
    else:
        wig = 2.2 * np.sin(23 * xs) + 1.6 * np.sin(51 * xs + 1) + 1.1 * np.sin(87 * xs)
        drop = 1 / (1 + np.exp(-26 * (xs - 0.5)))
        back = np.clip((xs - 0.72) / 0.28, 0, 1)
        free = 41 + wig * (1 - 0.6 * drop) - 52.5 * drop + 9 * back ** 2
        held = 41 + wig - 5 * np.exp(-((xs - 0.56) / 0.1) ** 2)
        f = lambda v: (np.asarray(v) - 16) * 0.05
        rows, th = [(f(free), "amber"), (f(held), "cyan")], float(f(21.4))
        for v in (0, 30):
            R.label((x0 - 0.05, float(f(v)), 0), f"{v} m/s", "grey", 0.026)
    n = max(2, int(u * 420))
    R.line((x0, th, 0), (x0 + W, th, 0), "white", 0.014, 0.75)
    if p.get("threshold"):
        R.label((x0 + W + (0.6 if R.W >= R.H else 0.1), th - 0.28, 0), p["threshold"], "white", 0.026)
    for y, c in rows:
        for i in range(0, n - 1, 2):
            j = min(i + 2, n - 1)
            R.line((x0 + xs[i] * W, y[i], 0), (x0 + xs[j] * W, y[j], 0), c or ("cyan" if y[i] > th else "amber"), 0.03)
        R.sphere((x0 + xs[n - 1] * W, y[n - 1], 0), 0.075 + 0.012 * math.sin(5 * t), c or "white", glow=True)
    if len(rows) == 2:
        R.label((0.3, 2.0, 0), "steered: above 30", "cyan", 0.03)
        if u > 0.62:
            R.label((1.0, -1.85, 0), "left alone: about -12 m/s", "amber", 0.03)


def s_loop(R, t, dur, p):
    """A cycle of 3-5 steps repeated over and over: {"steps":["forecast","check","plan","nudge"], "label":"repeat"}; a pulse
    travels round and the step it reaches lights up."""
    R.set_camera(yaw=0.1 * math.sin(0.3 * t), pitch=0.95, dist=6.2)
    steps = list(p.get("steps", ["one", "two", "three"]))[:5]
    n, r, pos = len(steps), 1.5, (t * 0.45) % len(steps)
    at = lambda a: np.array([r * 1.25 * math.sin(2 * math.pi * a / n), 0, -r * math.cos(2 * math.pi * a / n)])
    for i in range(n):
        arc = [at(i + u) for u in np.linspace(0.2, 0.74, 14)]
        R.polyline(arc, "grey", 0.03, 0.8)
        R.arrow(arc[-1], at(i + 0.82), "grey", 0.03, 0.9, 0.2)
        on = max(0.0, 1 - 3.2 * min(abs(pos - i), n - abs(pos - i)))
        R.sphere(at(i), 0.26 + 0.07 * on, SEQ[i], glow=on > 0.2)
        R.label(at(i) + np.array([0, 0, 0.55]), f"{i + 1}. {steps[i]}", SEQ[i], 0.032)
    R.sphere(at(pos) + np.array([0, 0.12, 0]), 0.09, "white", glow=True)
    if p.get("label"):
        R.label((0, 0, 0), p["label"], "white", 0.032)


def s_vortex(R, t, dur, p):
    """The polar vortex: high winds circling the North Pole of a globe. "mode": 'weaken' (a strong, tidy ring slows, slips off
    the pole and stretches), 'strong', 'held' (stays strong; a strip of 30 days with the one day a nudge is used lit red)."""
    R.set_camera(yaw=0.08 * math.sin(0.3 * t), pitch=1.02, dist=6.0, target=(0, 0.3, 0.3))
    mode, r = p.get("mode", "weaken"), 1.45
    w = grow(t, dur * 0.42, dur * 0.3) if mode == "weaken" else 0.0
    R.sphere((0, 0, 0), r * 0.985, (0.05, 0.16, 0.32), 0.95)
    spin = 0.05 * t
    def on(lat, lon, rr):
        a, b = math.radians(lat), lon
        return np.array([rr * math.cos(a) * math.cos(b), rr * math.sin(a), rr * math.cos(a) * math.sin(b)])
    for lat in (0, 20, 40, 60, 80):
        R.polyline([on(lat, b, r) for b in np.linspace(0, 2 * math.pi, 60)], "blue", 0.01, 0.6)
    for k in range(12):
        b = 2 * math.pi * k / 12 - spin
        R.polyline([on(la, b, r) for la in np.linspace(-10, 88, 14)], "blue", 0.01, 0.5)
    # distance the wind has travelled: the integral of a speed that falls as the vortex weakens
    if mode == "weaken":
        ts = np.linspace(0, t, 60)
        speed = 1.5 * (1 - 0.82 * np.array([grow(q, dur * 0.42, dur * 0.3) for q in ts]))
        run = float(np.sum((speed[1:] + speed[:-1]) / 2) * (t / 59))
    else:
        run = 1.5 * t
    c0, c1 = np.array(PALETTE["cyan"]), np.array(PALETTE["amber"])
    c = tuple(c0 * (1 - w) + c1 * w)
    shift = np.array([0.42 * w, 0, 0.12 * w])
    for band, (rad, hgt) in enumerate(((0.86, 1.36), (1.02, 1.24), (1.18, 1.08))):
        m = 16
        for k in range(m):
            for q in range(7):  # each streak is a short comet tail; west-to-east = anticlockwise seen from above
                a = -(run * (1.15 - 0.12 * band)) + 2 * math.pi * k / m + 0.2 * band + 0.045 * q * (1 - 0.6 * w)
                ex, ez = rad * (1 + 0.28 * w), rad * (1 - 0.3 * w)
                pos = np.array([ex * math.cos(a), hgt + 0.16, ez * math.sin(a)]) + shift
                R.sphere(pos, 0.036 * (1 - q / 9), c, 0.95 - 0.12 * q)
    R.sphere((0, r, 0), 0.05, "white")
    R.label((0, r, 0.3), "North Pole", "white", 0.024)
    if mode == "held":
        day = int(min(29, t / (dur * 0.85) * 30))
        for k in range(30):
            q = np.array([-1.75 + 3.5 * (k % 15) / 14, 0.0, 2.15 + 0.3 * (k // 15)])
            hit = k == 17 and day >= 17
            R.sphere(q, 0.1 if hit else 0.07, "red" if hit else "cyan" if k <= day else (0.25, 0.29, 0.36), glow=hit)
        R.label((0, 0, 3.05), p.get("label", "nudged about 1 day in 30"), "white", 0.03)
    else:
        R.label((0, 0, 2.5), p.get("label") or ("weak vortex" if w > 0.5 else "strong vortex"), c, 0.034)


def _nb_acc(X, m, soft=1e-4):
    d = X[None, :, :] - X[:, None, :]
    r3 = (np.sum(d * d, -1) + soft) ** 1.5
    np.fill_diagonal(r3, np.inf)
    return np.sum(m[None, :, None] * d / r3[:, :, None], 1)


@lru_cache(maxsize=6)
def _threebody(kind, steps=6000, dt=0.002, soft=1e-4):
    """Equal masses, G = 1, integrated with RK4 from real starting values. 'eight': the Moore / Chenciner-Montgomery
    figure-eight (period about 6.326); 'eight_kick': the same with two bodies moved 0.03 apart; 'chaos' and 'chaos2':
    an arbitrary start (an uneven triangle turning slowly) and the same start with one body moved by 0.001."""
    m = np.ones(3)
    if kind.startswith("eight"):
        x1 = np.array([0.97000436, -0.24308753]); v3 = np.array([-0.93240737, -0.86473146])
        X = np.array([x1, -x1, [0.0, 0.0]]); V = np.array([-v3 / 2, -v3 / 2, v3])
        if kind == "eight_kick":
            X = X + np.array([[0.03, 0.0], [-0.03, 0.0], [0.0, 0.0]])
        elif kind.startswith("eight_k"):  # the family: eight_k1..k4 = two bodies moved apart (or together) a little
            d = {"1": 0.015, "2": 0.03, "3": -0.015, "4": -0.03}[kind[-1]]
            X = X + np.array([[d, 0.0], [-d, 0.0], [0.0, 0.0]])
    else:
        X = np.array([[1.0, 0.3], [-0.8, 0.6], [0.1, -0.9]]); X = X - X.mean(0)
        V = 0.4 * np.stack([-X[:, 1], X[:, 0]], 1)  # a slow spin, zero total momentum
        if kind == "chaos2":
            X = X + np.array([[0.001, 0.0], [0, 0], [0, 0]])
        steps, dt, soft = 16000, 0.001, 1e-3
    out = []
    for _ in range(steps):
        a1 = _nb_acc(X, m, soft)
        a2 = _nb_acc(X + dt / 2 * V, m, soft); v2 = V + dt / 2 * a1
        a3 = _nb_acc(X + dt / 2 * v2, m, soft); v3_ = V + dt / 2 * a2
        a4 = _nb_acc(X + dt * v3_, m, soft); v4 = V + dt * a3
        X = X + dt / 6 * (V + 2 * v2 + 2 * v3_ + v4)
        V = V + dt / 6 * (a1 + 2 * a2 + 2 * a3 + a4)
        out.append(X.copy())
    return np.array(out)


def _tb_draw(R, t, kind, off=0.0, scale=1.25, rate=380, tail=900, ghost=None, alpha=1.0, colors=("cyan", "amber", "violet"), small=False):
    P = _threebody(kind)
    m = min(len(P) - 1, int(t * rate))
    to3 = lambda q: np.stack([q[..., 0] * scale + off, np.zeros(q.shape[:-1]), -q[..., 1] * scale], -1)
    if ghost is not None:
        G = to3(_threebody(ghost)[:3200:8, 0])
        for a, b in zip(G, G[1:]):
            R.line(a, b, "grey", 0.008, 0.35)
    lo = max(0, m - tail)
    for j in range(3):
        Q = to3(P[lo:m + 1:6, j])
        for i in range(len(Q) - 1):
            R.line(Q[i], Q[i + 1], colors[j], 0.02 if small else 0.026, alpha * (0.15 + 0.85 * i / max(1, len(Q) - 1)))
        R.sphere(to3(P[m, j]), 0.1 if small else 0.13, colors[j], alpha, glow=True)
    return to3(P[m])


def s_threebody(R, t, dur, p):
    """Three equal masses moving under their own gravity, integrated from real starting values (top-down in a flat
    plane). "mode": 'eight' (the famous figure-eight: all three chase each other along one closed curve, a
    choreography), 'nudge' (the figure-eight beside a copy started slightly off: a stable orbit, the nudged
    bodies stay close to the same curve), 'chaos' (an unstable start beside the same start moved by 0.001: the two runs
    soon look nothing alike), 'family' (the figure-eight with four slightly different nearby starts: their paths wind
    close around it), 'masses' (three bodies, no motion: the third grows from mass m to 1.9 m; size = cube root of mass).
    Optional "label"."""
    R.set_camera(yaw=0.25 * math.sin(0.18 * t), pitch=1.0 + 0.08 * math.sin(0.2 * t), dist=6.4)
    mode = p.get("mode", "eight")
    wide = R.W >= R.H
    if mode == "eight":
        _tb_draw(R, t, "eight", 0, 1.9, ghost="eight", rate=min(330, 5900 / max(1.0, dur)))
        R.label((0, 0, 1.6), p.get("label", "three bodies, one path"), "white", 0.032)
    elif mode == "nudge":
        dx = 1.7 if wide else 0.0
        if wide:
            _tb_draw(R, t, "eight", -dx, 1.35, ghost="eight", small=True)
            _tb_draw(R, t, "eight_kick", dx, 1.35, ghost="eight", small=True)
            R.label((-dx, 0, 1.2), "exact start", "cyan", 0.03)
            R.label((dx, 0, 1.2), "start nudged", "amber", 0.03)
        else:
            _tb_draw(R, t, "eight", 0, 1.5, ghost="eight", alpha=0.35, colors=("grey", "grey", "grey"), small=True)
            _tb_draw(R, t, "eight_kick", 0, 1.5, small=True)
            R.label((0, 0, 1.45), "nudged start stays close", "amber", 0.03)
        if p.get("label"):
            R.label((0, 0, -1.35), p["label"], "white", 0.03)
    elif mode == "family":
        G = None
        for j, k in enumerate(("eight_k1", "eight_k2", "eight_k3", "eight_k4")):
            P = _threebody(k)[:, 0]
            m = min(len(P) - 1, int(t * min(330, 5900 / max(1.0, dur))))
            Q = np.stack([P[:m + 1:6, 0] * 1.9, np.zeros(len(P[:m + 1:6])), -P[:m + 1:6, 1] * 1.9], -1)
            for a, b in zip(Q, Q[1:]):
                R.line(a, b, ("pink", "green", "orange", "teal")[j], 0.012, 0.55)
        _tb_draw(R, t, "eight", 0, 1.9, ghost="eight", rate=min(330, 5900 / max(1.0, dur)))
        R.label((0, 0, 1.6), p.get("label", "nearby starts: paths wind close by"), "white", 0.03)
    elif mode == "masses":
        u = grow(t, dur * 0.3, dur * 0.35)
        mass3 = 1.0 + 0.9 * u
        R.set_camera(yaw=0.12 * math.sin(0.2 * t), pitch=0.22, dist=6.0)
        pos = [(-2.0, 0, 0), (0, 0, 0), (2.0, 0, 0)]
        for j, (q, mm) in enumerate(zip(pos, (1.0, 1.0, mass3))):
            r = 0.5 * mm ** (1 / 3)  # same density: radius grows with the cube root of mass
            R.sphere(q, r, ("cyan", "amber", "violet")[j], glow=True)
            R.label((q[0], -1.05, 0), "mass m" if j < 2 or u < 0.05 else f"mass {mass3:.1f} m", ("cyan", "amber", "violet")[j], 0.03)
        R.label((0, 1.3, 0), p.get("label", "two equal, one nearly twice as heavy"), "white", 0.03)
    else:  # chaos
        dx = 1.75 if wide else 0.0
        dz = 0.0 if wide else 1.15
        rate = 15500 / max(1.0, dur)
        _tb_draw(R, t, "chaos", -dx, 0.85, rate=rate, tail=2200, small=True)
        if wide:
            _tb_draw(R, t, "chaos2", dx, 0.85, rate=rate, tail=2200, small=True)
            R.label((-dx, 0, -1.6), "start A", "white", 0.03)
            R.label((dx, 0, -1.6), "A moved 0.001", "white", 0.03)
        else:
            _tb_draw(R, t, "chaos2", 0, 0.85, rate=rate, tail=2200, alpha=0.6, colors=("pink", "green", "orange"), small=True)
            R.label((0, 0, -1.6), "two starts 0.001 apart", "white", 0.03)
        if p.get("label"):
            R.label((0, 0, 1.75), p["label"], "white", 0.03)


def _rs_pose(pose, move, r, u=1.0):
    """Pose (x, z, heading) after share u of one Reeds-Shepp piece [kind 'S'|'L'|'R', direction +1|-1, size]."""
    x, z, th = pose
    kind, d, size = move[0], float(move[1]), float(move[2])
    if kind == "S":
        L = d * size * u
        return (x + L * math.cos(th), z + L * math.sin(th), th)
    a = d * math.radians(size) * u * (-1 if kind == "L" else 1)  # +z points toward the viewer: a left turn lowers the heading
    s = -1 if kind == "L" else 1
    cx, cz = x - s * r * math.sin(th), z + s * r * math.cos(th)
    th2 = th + a
    return (cx + s * r * math.sin(th2), cz - s * r * math.cos(th2), th2)


def s_carpath(R, t, dur, p):
    """A car-like robot (seen from above) driving through clutter one complete Reeds-Shepp piece at a time: a straight or an arc at its
    tightest turn, forward or in reverse. {"moves":[["S",1,1.1],["R",1,90],["S",-1,0.5],..] (kind S/L/R, direction 1 forward / -1 reverse,
    length or angle in degrees), "radius": 0.55, "pieces": true (names each piece as it is chosen), "label": ".."}. Each piece is first shown
    faint (the choice), then driven; obstacles are placed clear of the path. An illustration, not a planner run."""
    R.set_camera(yaw=0.12 * math.sin(0.25 * t), pitch=0.95, dist=6.6, target=(0, 0, 0))
    r = float(p.get("radius", 0.55))
    moves = p.get("moves") or [["S", 1, 1.1], ["L", 1, 90], ["S", 1, 0.7], ["R", 1, 90], ["S", 1, 0.6], ["R", -1, 70], ["S", 1, 0.9]]
    pose = tuple(p.get("start", (-1.9, 1.0, 0.0)))
    poses, paths = [pose], []
    for mv in moves:
        pts = [_rs_pose(poses[-1], mv, r, u) for u in np.linspace(0, 1, 24)]
        paths.append(pts)
        poses.append(pts[-1])
    expert = p.get("expert")  # optional recorded path, drawn as a wide green band, that the driven path follows or leaves
    epts = []
    if expert:
        e = [pose]
        for mv in expert:
            seg = [_rs_pose(e[-1], mv, r, u) for u in np.linspace(0, 1, 24)]
            epts += seg
            e.append(seg[-1])
    allp = np.array([(q[0], q[1]) for pts in paths for q in pts] + [(q[0], q[1]) for q in epts])
    R.poly([(-2.3, 0, -2.0), (2.3, 0, -2.0), (2.3, 0, 2.0), (-2.3, 0, 2.0)], (0.1, 0.14, 0.22), 0.6, shade=False)
    rng = np.random.default_rng(int(p.get("seed", 4)))
    obs = []
    for _ in range(400):  # obstacles: kept clear of the path and of each other
        c = rng.uniform((-2.0, -1.7), (2.0, 1.7))
        rad = rng.uniform(0.12, 0.22)
        if np.min(np.hypot(*(allp - c).T)) > rad + 0.24 and all(math.hypot(*(c - o[:2])) > rad + o[2] + 0.12 for o in obs):
            obs.append((c[0], c[1], rad))
        if len(obs) >= int(p.get("obstacles", 13)):
            break
    for ox, oz, rad in obs:
        ring = [(ox + rad * math.cos(a), 0, oz + rad * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14)]
        top = [(q[0], 0.3, q[2]) for q in ring]
        for a, b, c2, d2 in zip(ring, ring[1:], top[1:], top):
            R.poly([a, b, c2, d2], (0.45, 0.2, 0.22), 0.95)
        R.poly(top, "red", 0.9)
    if epts:
        for a, b in zip(epts, epts[1:]):
            R.line((a[0], 0.015, a[1]), (b[0], 0.015, b[1]), "green", 0.09, 0.35)
        m = epts[len(epts) // 2]
        R.label((m[0], 0.02, m[1] - 0.45), p.get("expert_label", "expert's recorded path"), "green", 0.026)
    gx, gz, _ = epts[-1] if epts else poses[-1]
    R.sphere((gx, 0.05, gz), 0.16, "green", glow=True)
    R.label((gx, 0.05, gz - 0.42), "goal", "green", 0.026)
    n = len(moves)
    t0, t1 = dur * 0.08, dur * 0.9
    slot = (t1 - t0) / n
    k = max(0, min(n - 1, int((t - t0) // slot))) if t >= t0 else -1
    for i in range(n):
        mv, pts = moves[i], paths[i]
        c = "cyan" if mv[0] == "S" else "amber"
        if i < k or (t >= t1):
            done = len(pts)
        elif i == k:
            done = int(len(pts) * grow(t, t0 + slot * (i + 0.3), slot * 0.65))
            R.polyline([(q[0], 0.03, q[1]) for q in pts], c, 0.02, 0.35)  # the chosen piece, before it is driven
        else:
            done = 0
        if done > 1:
            R.polyline([(q[0], 0.03, q[1]) for q in pts[:done]], c, 0.035 if mv[1] > 0 else 0.022, 0.95 if mv[1] > 0 else 0.6)
    if t < t0:
        car = poses[0]
    elif t >= t1:
        car = poses[-1]
    else:
        u = grow(t, t0 + slot * (k + 0.3), slot * 0.65)
        car = _rs_pose(poses[k], moves[k], r, u)
    x, z, th = car
    fwd, side = np.array([math.cos(th), 0, math.sin(th)]), np.array([-math.sin(th), 0, math.cos(th)])
    C = np.array([x, 0.0, z])
    cs = [C + fwd * a + side * b for a, b in ((0.22, 0.12), (0.22, -0.12), (-0.22, -0.12), (-0.22, 0.12))]
    up = np.array([0, 0.14, 0])
    for a, b in zip(cs, cs[1:] + cs[:1]):
        R.poly([a, b, b + up, a + up], (0.2, 0.25, 0.32), 1)
    R.poly([q + up for q in cs], "white", 0.95)
    R.arrow(C + up + fwd * 0.05, C + up + fwd * 0.38, "cyan", 0.02, 1, 0.12)
    if p.get("pieces") and 0 <= k < n and t < t1:
        mv = moves[k]
        name = "straight" if mv[0] == "S" else ("left arc" if mv[0] == "L" else "right arc")
        size = f"length {float(mv[2]):g}" if mv[0] == "S" else f"{float(mv[2]):g} degrees"
        R.screen_text(f"piece {k + 1}: {name}, {size}, {'forward' if mv[1] > 0 else 'reverse'}", 0.5, 0.82, 0.032, "amber", pill=True)
    if p.get("end_label") and t >= t1 - slot * 0.3:
        R.label((poses[-1][0], 0.05, poses[-1][1] + 0.45), p["end_label"], "amber", 0.026)
    if p.get("label"):
        R.label((0, 0.05, -2.3), p["label"], "white", 0.03)


SCENES = {"threebody": s_threebody, "signals": s_signals, "lorenz": s_lorenz, "trace": s_trace, "vortex": s_vortex, "loop": s_loop, "race": s_race, "tally": s_tally, "star": s_star,
    "title": s_title, "outro": s_outro, "lattice": s_lattice, "cone": s_cone, "surface": s_surface, "curve": s_curve,
    "bars": s_bars, "stat": s_stat, "versus": s_versus, "molecule": s_molecule, "orbits": s_orbits, "helix": s_helix,
    "network": s_network, "particles": s_particles, "globe": s_globe, "shells": s_shells, "robot": s_robot,
    "chip": s_chip, "dimensions": s_dimensions, "wave": s_wave, "cells": s_cells, "carpath": s_carpath,
}

import sims  # noqa: E402  simulated worlds: real runs drawn as particles and planets (26 Dec 2026)
SCENES.update(sims.SCENES)

SCENE_GUIDE = {name: (fn.__doc__ or "").strip().replace("\n", " ") for name, fn in SCENES.items() if name not in ("title", "outro")}


# ------------------------------------------------------------------ earthquake counts (29 Dec 2026): a synthetic catalogue sampled in code
@lru_cache(maxsize=16)
def _eq_cat(n=400000, m0=1.0, b=1.0, mc=None, sig=0.25, mx=None, seed=11):
    """Magnitudes of a synthetic catalogue, really sampled: Gutenberg-Richter with slope b above m0; "mx" tapers the top (tapered
    Pareto in seismic moment, corner magnitude mx: the minimum of a Pareto and a shifted exponential); "mc" removes small events
    with a detection chance that rises smoothly through mc (normal CDF, width sig)."""
    rng = np.random.default_rng(seed)
    if mx is None:
        m = m0 + rng.exponential(1 / (b * math.log(10)), n)
    else:
        M = lambda q: 10 ** (1.5 * np.asarray(q) + 9.1)
        Mt, Mk, beta = M(m0), M(mx), 2 * b / 3
        X = np.minimum(Mt * rng.random(n) ** (-1 / beta), Mt + rng.exponential(Mk, n))
        m = (np.log10(X) - 9.1) / 1.5
    if mc is not None:
        from math import erf
        keep = rng.random(n) < 0.5 * (1 + np.vectorize(erf)((m - mc) / (sig * math.sqrt(2))))
        m = m[keep]
    return m


def _eq_cum(m, edges):
    s = np.sort(m)
    return len(s) - np.searchsorted(s, edges, side="left")


def _eq_axes(R, t, ox, oy, Wd, Ht, m_lo, m_hi, decades, xlab=True):
    R.arrow((ox, oy, 0), (ox + Wd + 0.25, oy, 0), "grey", 0.018, 0.9, 0.12)
    if Ht > 0:
        R.arrow((ox, oy, 0), (ox, oy + Ht + 0.25, 0), "grey", 0.018, 0.9, 0.12)
    for k in range(int(m_lo), int(m_hi) + 1):
        x = ox + (k - m_lo) / (m_hi - m_lo) * Wd
        if ox <= x <= ox + Wd + 1e-6:
            R.line((x, oy, 0), (x, oy - 0.07, 0), "grey", 0.012, 0.9)
            if xlab:
                R.label((x, oy - 0.27, 0), str(k), "grey", 0.022)
    for d in range(decades + 1 if decades else 0):
        y = oy + d / decades * Ht
        R.line((ox, y, -0.01), (ox + Wd, y, -0.01), "grey", 0.004, 0.22)


def s_eq_gr(R, t, dur, p):
    """Gutenberg-Richter counts from a synthetic catalogue SAMPLED IN CODE (400,000 magnitudes, b = 1): dots = number of quakes at or above each
    magnitude, on a log scale. "mode": 'line' (complete: dots fall on a straight line; "at":[dots, line+slope label]), 'incomplete' (small quakes
    detected less often below Mc = 2.5: the low end flattens; "at":[dots, Mc marker, 'missing' label]), 'taper' (corner magnitude Mx = 5.5: the top
    bends down; "at":[dots, bend, Mx marker]), 'mean' (one catalogue above Mc as a strip of dots: small ones near Mc go missing and the average
    moves up; "at":[strip, missing, average moves, 'b too low']), 'fit' (incomplete and tapered: a model curve for both ends; "at":[dots, top, low end]).
    Optional "label" (top), "note" (grey footnote, default 'simulated catalogue, sampled in code: b = 1')."""
    wide = R.W >= R.H
    mode = p.get("mode", "line")
    R.set_camera(yaw=0.16 * math.sin(0.25 * t), pitch=0.12, dist=6.4, target=(0, 0.25, 0))
    at = [a * dur for a in p.get("at", [0.05, 0.4, 0.6, 0.8])] + [dur * 2] * 4
    Wd, Ht = (4.6, 2.5) if wide else (3.2, 2.6)
    ox, oy = -Wd / 2, -1.0
    note = p.get("note", "simulated catalogue, sampled in code: b = 1" if mode != "mean" else
                  "simulated catalogue, sampled in code: b = 1; dots spread up and down only to show each quake")
    if mode == "mean":
        mc0, m_hi = 2.0, 5.0
        X = lambda m: ox + (np.asarray(m) - mc0) / (m_hi - mc0) * Wd
        _eq_axes(R, t, ox, oy, Wd, 0, mc0, m_hi, 0)
        full = _eq_cat(4000, m0=mc0, seed=5)[:700]
        rng = np.random.default_rng(3)
        yy = oy + 0.25 + rng.random(len(full)) * 1.5
        det = rng.random(len(full)) < 0.5 * (1 + np.vectorize(math.erf)((full - 2.45) / (0.18 * math.sqrt(2))))
        a0 = grow(t, at[0], 1.0)
        gone = grow(t, at[1], 1.6)
        show = full < m_hi
        for m, y, d, s in zip(full, yy, det, show):
            if not s:
                continue
            a = a0 * (1 if d else 1 - 0.85 * gone)
            R.sphere((float(X(m)), float(y), 0), 0.035, "cyan" if d else ("cyan" if gone < 0.05 else "grey"), a)
        mu0, mu1 = float(full.mean()), float(full[det].mean())
        mv = grow(t, at[2], 1.4)
        mu = mu0 + (mu1 - mu0) * mv
        if a0 > 0:
            R.line((float(X(mc0)), oy + 1.95, 0), (float(X(mc0)), oy, 0), "white", 0.016, 0.8 * a0)
            R.label((float(X(mc0)), oy + 2.15, 0), "Mc", "white", 0.028, a0)
            R.line((float(X(mu)), oy, 0.02), (float(X(mu)), oy + 1.95, 0.02), "amber", 0.03, a0)
            R.label((float(X(mu)) + 0.75, oy + 2.15, 0), "average", "amber", 0.028, a0)
        if gone > 0:
            R.label((ox + 0.3, oy + 2.75, 0), "small ones missing", "grey", 0.028, gone)
        if mv > 0.3:
            R.arrow((float(X(mu0)), oy + 2.45, 0), (float(X(mu1)) + 0.05, oy + 2.45, 0), "amber", 0.025, mv, 0.12)
        if t > at[3]:
            R.label((1.0, oy + 2.75, 0), "b comes out too low", "amber", 0.03, grow(t, at[3], 0.6))
        R.label((ox + Wd + 0.75, oy, 0), "magnitude", "white", 0.024)
    else:
        m_lo, m_hi, dec = 1.0, 7.5, 6
        cat = {"line": dict(), "incomplete": dict(mc=2.5), "taper": dict(mx=5.5), "fit": dict(mc=2.5, mx=5.5)}.get(mode, {})
        edges = np.arange(m_lo, m_hi, 0.1)
        X = lambda m: ox + (np.asarray(m) - m_lo) / (m_hi - m_lo) * Wd
        Y = lambda n: oy + np.log10(np.maximum(n, 1e-9)) / dec * Ht
        _eq_axes(R, t, ox, oy, Wd, Ht, m_lo, m_hi, dec)
        for d, txt in ((0, "1"), (2, "100"), (4, "10,000")):
            R.label((ox - 0.42, oy + d / dec * Ht, 0), txt, "grey", 0.022)
        R.label((ox + Wd + 0.75, oy, 0), "magnitude", "white", 0.024)
        R.label((ox + 0.9, oy + Ht + 0.45, 0), "quakes at or above (log scale)", "white", 0.024)
        N0 = 400000
        ideal = lambda m: N0 * 10 ** (-(np.asarray(m) - m_lo))
        ref = mode != "line"
        if ref:  # the complete, untapered catalogue as a faint reference line
            q = np.linspace(m_lo, m_lo + dec, 40)
            R.polyline([(float(X(a)), float(Y(ideal(a))), -0.02) for a in q], "grey", 0.016, 0.45 * grow(t, at[0], 1))
        if mode == "fit" and t < at[2]:  # complete tapered data while b-tapered is described, then the incomplete list
            cat = dict(mx=5.5)
        cnt = _eq_cum(_eq_cat(N0, **cat), edges)
        k = int(len(edges) * grow(t, at[0], max(1.0, 0.25 * dur)))
        for i in range(k):
            if cnt[i] >= 3:  # the last few events are too sparse to plot as a count
                low = mode in ("incomplete", "fit") and edges[i] < 2.5
                top = mode in ("taper", "fit") and edges[i] > 5.0
                c = "amber" if (low and t > (at[2] if mode == "fit" else at[1])) or (top and t > at[1] and mode == "taper") else "cyan"
                R.sphere((float(X(edges[i])), float(Y(cnt[i])), 0), 0.05, c)
        if mode == "line" and t > at[1]:
            g = grow(t, at[1], 1.4)
            q = np.linspace(m_lo, m_lo + dec * g, 40)
            R.polyline([(float(X(a)), float(Y(ideal(a))), 0.03) for a in q], "white", 0.02, 0.85)
            R.label((float(X(4.6)) + 0.4, float(Y(ideal(4.6))) + 0.35, 0), "slope = b-value", "white", 0.03, g)
        if mode == "incomplete":
            if t > at[1]:
                g = grow(t, at[1], 0.6); x = float(X(2.5))
                R.line((x, oy, 0.02), (x, oy + Ht, 0.02), "amber", 0.018, 0.9 * g)
                R.label((x + 0.15, oy + Ht + 0.12, 0), "Mc: completeness", "amber", 0.03, g)
            if t > at[2]:
                g = grow(t, at[2], 0.6); yl = float(Y(4e4))
                R.line((float(X(edges[4])), float(Y(cnt[4])), -0.01), (float(X(4.8)), yl, -0.01), "amber", 0.01, 0.8 * g)
                R.label((float(X(6.15)), yl, 0), "small quakes missing", "amber", 0.028, g)
        if mode == "taper":
            if t > at[1]:
                R.label((float(X(6.6)), float(Y(80)), 0), "bends down", "amber", 0.03, grow(t, at[1], 0.6))
            if t > at[2]:
                g = grow(t, at[2], 0.6); x = float(X(5.5))
                R.line((x, oy, 0.02), (x, oy + Ht * 0.75, 0.02), "amber", 0.018, 0.9 * g)
                R.label((x - 0.2, oy + Ht * 0.75 + 0.2, 0), "Mx: corner magnitude", "amber", 0.03, g)
        if mode == "fit":
            q = np.linspace(m_lo, 7.4, 120)
            fine = np.linspace(m_lo, 9, 4000)
            M = lambda a: 10 ** (1.5 * np.asarray(a) + 9.1)
            surv = (M(m_lo) / M(fine)) ** (2 / 3) * np.exp((M(m_lo) - M(fine)) / M(5.5))
            pdf = -np.gradient(surv, fine)
            det = 0.5 * (1 + np.vectorize(math.erf)((fine - 2.5) / (0.25 * math.sqrt(2))))
            for j, (gate, use_det) in enumerate(((at[1], False), (at[2], True))):
                if t > gate:
                    w = pdf * (det if use_det else 1)
                    cum = N0 * np.cumsum((w * np.gradient(fine))[::-1])[::-1]
                    exp_ = np.interp(q, fine, cum)
                    ok = exp_ >= 1
                    g = grow(t, gate, 1.2)
                    pts = [(float(X(a)), float(Y(v)), 0.03 + 0.02 * j) for a, v in zip(q[ok], exp_[ok])]
                    pts = pts[: max(2, int(len(pts) * g))]
                    R.polyline(pts, "white" if use_det else "violet", 0.022, 0.9)
            if t > at[1]:
                g = grow(t, at[1], 0.6); w = pdf; cum = N0 * np.cumsum((w * np.gradient(fine))[::-1])[::-1]
                yb = float(Y(np.interp(5.6, fine, cum)))
                R.line((float(X(5.65)), yb + 0.05, 0.05), (float(X(6.2)), yb + 0.55, 0.05), "violet", 0.01, 0.8 * g)
                R.label((float(X(6.5)), yb + 0.7, 0), "fits b and Mx", "violet", 0.028, g)
            if t > at[2]:
                g = grow(t, at[2], 0.6); yl = float(Y(cnt[0])) - 0.95
                R.line((float(X(edges[4])), float(Y(cnt[4])), -0.01), (float(X(2.2)), yl + 0.1, -0.01), "white", 0.012, 0.9 * g)
                R.label((float(X(2.45)), yl, 0), "models detection", "white", 0.028, g)
    if p.get("label"):
        R.screen_text(p["label"], 0.5, 0.16, 0.034, "white", grow(t, 0.1, 0.6), pill=True, weight="SemiBold")
    if note:
        R.screen_text(note, 0.5, 0.855, 0.022, "grey", 1)
    R.fit_box = (0.05, 0.22 if p.get("label") else 0.12, 0.95, 0.81)


def s_eq_seq(R, t, dur, p):
    """Quakes in time order, magnitude as height, from a catalogue sampled in code. "mode": 'aftershock' (an illustration: after a big quake the
    smallest quake the list can catch rises, then falls back; quakes under it are drawn hollow and grey, "at":[big quake, hidden ones, recovery]),
    'diffs' (14 quakes in a row; each rise from one quake to the next is lit green and used, each drop stays grey; "at":[quakes, rises, drops])."""
    wide = R.W >= R.H
    mode = p.get("mode", "diffs")
    R.set_camera(yaw=0.15 * math.sin(0.25 * t), pitch=0.14, dist=6.4, target=(0, 0.2, 0))
    at = [a * dur for a in p.get("at", [0.1, 0.4, 0.7])] + [dur * 2] * 3
    Wd = 5.0 if wide else 3.4
    ox, oy = -Wd / 2, -1.1
    if mode == "aftershock":
        rng = np.random.default_rng(21)
        T0 = 0.18
        n_bg, n_af = 40, 150
        tb = rng.random(n_bg)
        ta = T0 + 0.004 + (0.82) * (rng.random(n_af) ** 2.2)
        ts = np.concatenate([tb, ta])
        ms = np.concatenate([1.0 + rng.exponential(1 / math.log(10), n_bg), 1.0 + rng.exponential(1 / math.log(10), n_af)])
        thr = lambda x: np.where(x < T0, 1.5, 1.5 + 2.0 * np.exp(-np.maximum(x - T0, 0) / 0.18))
        H = lambda m: oy + (np.asarray(m) - 1.0) / 5.6 * 2.6
        X = lambda x: ox + np.asarray(x) * Wd
        R.arrow((ox, oy, 0), (ox + Wd + 0.25, oy, 0), "grey", 0.018, 0.9, 0.12)
        R.label((ox + Wd, oy - 0.3, 0), "time: hours to days", "white", 0.024)
        R.label((ox - 0.1, oy + 2.95, 0), "magnitude", "white", 0.024)
        R.arrow((ox, oy, 0), (ox, oy + 2.75, 0), "grey", 0.018, 0.9, 0.12)
        sweep = T0 + (1 - T0) * grow(t, at[0] + 0.5, max(1.0, at[2] - at[0]))
        if t < at[0]:
            sweep = T0 * grow(t, 0, max(0.3, at[0]))
        hid = t > at[1]
        for x, m in zip(ts, ms):
            if x > sweep:
                continue
            miss = m < float(thr(x)) and x > T0
            c = "grey" if (miss and hid) else "cyan"
            R.line((float(X(x)), oy, 0), (float(X(x)), float(H(m)), 0), c, 0.01, 0.35 if (miss and hid) else 0.6)
            R.sphere((float(X(x)), float(H(m)), 0), 0.04, c, 0.35 if (miss and hid) else 1)
        if t > at[0]:
            g = grow(t, at[0], 0.4)
            R.line((float(X(T0)), oy, 0), (float(X(T0)), float(H(6.5)), 0), "red", 0.02, g)
            R.sphere((float(X(T0)), float(H(6.5)), 0), 0.13, "red", g, glow=True)
            R.label((float(X(T0)) + 1.4, float(H(6.5)), 0), "a large earthquake", "red", 0.028, g)
        if hid:
            g = grow(t, at[1], 0.8)
            q = np.linspace(0, sweep, 60)
            R.polyline([(float(X(a)), float(H(thr(a))), 0.02) for a in q], "amber", 0.02, 0.9 * g)
            R.label((float(X(0.62)), float(H(4.0)) + 0.1, 0), "smallest quake it can catch", "amber", 0.026, g)
            R.label((float(X(0.32)), oy - 0.35, 0), "grey: hidden, missing from the list", "grey", 0.024, g)
        R.screen_text("illustration", 0.5, 0.855, 0.022, "grey", 1)
    else:
        n = 14
        m = _eq_cat(2000, m0=1.0, seed=8)[:n]
        X = lambda i: ox + (i + 0.5) / n * Wd
        H = lambda v: oy + (v - 0.6) / 2.6 * 2.6
        R.arrow((ox, oy, 0), (ox + Wd + 0.25, oy, 0), "grey", 0.018, 0.9, 0.12)
        R.label((ox + Wd, oy - 0.3, 0), "one quake after another", "white", 0.024)
        k = int(n * grow(t, at[0], max(1.0, at[1] - at[0])))
        for i in range(k):
            R.line((X(i), oy, 0), (X(i), H(m[i]), 0), "grey", 0.012, 0.6)
            R.sphere((X(i), H(m[i]), 0), 0.07, "cyan")
        for i in range(n - 1):
            if i + 1 >= k:
                break
            up = m[i + 1] > m[i]
            if up and t > at[1]:
                g = grow(t, at[1] + 0.12 * i, 0.5)
                if g > 0:
                    R.arrow((X(i) + 0.06, H(m[i]), 0.03), (X(i + 1) - 0.06, H(m[i]) + (H(m[i + 1]) - H(m[i])) * g, 0.03), "green", 0.026, g, 0.12)
            if not up and t > at[2]:
                g = grow(t, at[2], 0.6)
                R.line((X(i) + 0.06, H(m[i]), 0.03), (X(i + 1) - 0.06, H(m[i + 1]), 0.03), "grey", 0.012, 0.5 * g)
        if t > at[1]:
            R.label((0, oy + 2.9, 0), "rises from one quake to the next: used", "green", 0.03, grow(t, at[1], 0.6))
        if t > at[2]:
            R.label((0, oy + 2.45, 0), "drops: left out", "grey", 0.026, grow(t, at[2], 0.6))
        R.screen_text("magnitudes sampled in code, b = 1", 0.5, 0.855, 0.022, "grey", 1)
    R.fit_box = (0.05, 0.12, 0.95, 0.82)


def s_eq_quakes(R, t, dur, p):
    """A field of quakes from a catalogue sampled in code (b = 1, magnitude 2 and up): each quake a sphere where it struck, size by magnitude,
    popping in over the scene; many small ones, few large. "at":[start, 'many small' label, 'b-value' label]. "mode": 'ask' fades the smallest ones
    and asks about both ends ("labels": [small end, large end]). Optional "label" (top)."""
    wide = R.W >= R.H
    R.set_camera(yaw=0.5 + 0.2 * math.sin(0.12 * t), pitch=0.55, dist=6.6, target=(0, -0.2, 0))
    at = [a * dur for a in p.get("at", [0.02, 0.35, 0.6])] + [dur * 2] * 3
    m = _eq_cat(2000, m0=2.0, seed=4)[:500]
    rng = np.random.default_rng(9)
    xz = np.stack([rng.uniform(-2.6, 2.6, len(m)), rng.uniform(-1.7, 1.7, len(m))], 1)
    born = at[0] + rng.random(len(m)) * max(1.0, 0.45 * dur)
    for gx in np.linspace(-2.8, 2.8, 9):
        R.line((gx, -0.9, -1.9), (gx, -0.9, 1.9), "grey", 0.006, 0.28)
    for gz in np.linspace(-1.9, 1.9, 6):
        R.line((-2.8, -0.9, gz), (2.8, -0.9, gz), "grey", 0.006, 0.28)
    ask = p.get("mode") == "ask"
    big = int(np.argmax(m))
    for i in np.argsort(-m):
        a = grow(t, born[i], 0.5)
        if a <= 0:
            continue
        r = 0.03 * 10 ** (0.36 * (m[i] - 2.0))
        c = "amber" if m[i] >= 3.5 else "cyan"
        fade = 1.0
        if ask and t > at[1] and m[i] < 2.3:
            fade = 1 - 0.8 * grow(t, at[1], 1.0)
        R.sphere((xz[i, 0], -0.9 + r, xz[i, 1]), r * (0.6 + 0.4 * a), c, a * fade, glow=m[i] >= 3.5)
    L = p.get("labels") or (["small end: missing?", "large end: fewer?"] if ask else ["many small quakes", "few large ones"])
    if t > at[1]:
        R.label((-1.9, -0.6, 1.6), L[0], "cyan", 0.03, grow(t, at[1], 0.6))
    if t > at[1] + 0.8 and grow(t, born[big], 0.5) > 0:
        r = 0.03 * 10 ** (0.36 * (m[big] - 2.0))
        R.label((xz[big, 0], -0.9 + 2 * r + 0.45, xz[big, 1]), L[1], "amber", 0.03, grow(t, at[1] + 0.8, 0.6))
    if t > at[2] and p.get("label"):
        R.screen_text(p["label"], 0.5, 0.16, 0.04, "white", grow(t, at[2], 0.6), pill=True, weight="SemiBold")
    R.screen_text("simulated catalogue, sampled in code: b = 1", 0.5, 0.855, 0.022, "grey", 1)
    R.fit_box = (0.05, 0.22, 0.95, 0.80)


def s_eq_verdict(R, t, dur, p):
    """Two panels side by side, complete lists and incomplete lists, each listing which way the methods went wrong, in words only (no sizes).
    {"left":"complete lists","right":"incomplete lists","rows":[[side 0|1, "methods", "what happened", "up"|"down"|"ok"],...], "at":[shares]}."""
    R.set_camera(yaw=0.1 * math.sin(0.2 * t), pitch=0.1, dist=5.8)
    rows = p.get("rows", [])
    at = p.get("at") or [0.1 + 0.25 * i for i in range(len(rows))]
    heads = [p.get("left", "complete lists"), p.get("right", "incomplete lists")]
    for s, (x, c) in enumerate(((-1.65, "cyan"), (1.65, "amber"))):
        R.poly([(x - 1.58, -1.4, -0.05), (x + 1.58, -1.4, -0.05), (x + 1.58, 1.35, -0.05), (x - 1.58, 1.35, -0.05)], (0.08, 0.12, 0.2), 0.55, shade=False)
        R.label((x, 1.1, 0), heads[s], c, 0.036, grow(t, 0.1, 0.6))
    used = [0, 0]
    for i, r in enumerate(rows):
        s, who, what, sign = int(r[0]), r[1], r[2], (r[3] if len(r) > 3 else "ok")
        x = -1.65 if s == 0 else 1.65
        y = 0.35 - used[s] * 1.1; used[s] += 1
        a = grow(t, at[i] * dur, 0.6)
        if a <= 0:
            continue
        c = {"up": "orange", "down": "pink", "ok": "green"}.get(sign, "white")
        ax = x - 1.12
        if sign == "up":
            R.arrow((ax, y - 0.3, 0), (ax, y + 0.25, 0), c, 0.05, a, 0.18)
        elif sign == "down":
            R.arrow((ax, y + 0.25, 0), (ax, y - 0.3, 0), c, 0.05, a, 0.18)
        else:
            R.polyline([(ax - 0.17, y, 0), (ax - 0.04, y - 0.16, 0), (ax + 0.2, y + 0.2, 0)], c, 0.05, a)
        R.label((x + 0.3, y + 0.17, 0), who, "white", 0.027, a)
        R.label((x + 0.3, y - 0.21, 0), what, c, 0.027, a)
    if p.get("note"):
        R.screen_text(p["note"], 0.5, 0.855, 0.022, "grey", 1)


SCENES.update({"eq_gr": s_eq_gr, "eq_seq": s_eq_seq, "eq_quakes": s_eq_quakes, "eq_verdict": s_eq_verdict})
SCENE_GUIDE.update({k: (SCENES[k].__doc__ or "").strip().replace("\n", " ") for k in ("eq_gr", "eq_seq", "eq_quakes", "eq_verdict")})


# ------------------------------------------------------------------ two magnetic halves in one particle (29 Dec 2026)
# Illustrations, not data: the particle's core is drawn as an upright ellipsoid cut lengthwise into two halves with a narrow
# gap; each half's magnetic moment is an arrow in front of it. The hysteresis loop is a labelled schematic with no numbers.
def _mag_at(p, k, default):
    a = p.get("at") if isinstance(p.get("at"), list) else []
    return float(a[k]) if len(a) > k else default


def _mag_bump(th, ph, bumps):
    """Surface factor of the core: 1, or gentle bumps and curves (an illustration of a realistic, uneven shape)."""
    if not bumps:
        return 1.0
    return 1.0 + bumps * (0.06 * math.sin(3 * th + 0.7) * math.cos(2 * ph + 0.4) + 0.045 * math.cos(5 * th) * math.sin(3 * ph + 1.1)
                          + 0.03 * math.sin(7 * th + 2 * ph))


def _mag_core(R, o=(0, 0, 0), a=1.5, b=0.78, gap=0.14, colors=("cyan", "amber"), alpha=0.95, bumps=0.0, nth=14, nph=8, grow_=1.0):
    """The core: an upright ellipsoid (semi-axes b, a, b) cut lengthwise into two halves, `gap` apart."""
    o = np.asarray(o, float)
    a, b = a * grow_, b * grow_

    def pt(th, ph, side):
        k = _mag_bump(th, ph, bumps)
        return o + np.array([b * k * math.sin(th) * math.cos(ph) + side * gap / 2, a * k * math.cos(th), b * k * math.sin(th) * math.sin(ph)])
    ths = np.linspace(0, math.pi, nth + 1)
    for side, c in ((-1, colors[0]), (1, colors[1])):
        phs = np.linspace(-math.pi / 2, math.pi / 2, nph + 1) + (math.pi if side < 0 else 0.0)
        for i in range(nth):
            for j in range(nph):
                R.poly([pt(ths[i], phs[j], side), pt(ths[i], phs[j + 1], side), pt(ths[i + 1], phs[j + 1], side), pt(ths[i + 1], phs[j], side)][::(1 if i else -1)], c, alpha)
        R.poly([pt(th, math.pi / 2, side) for th in ths] + [pt(th, -math.pi / 2, side) for th in ths[::-1]], c, alpha * 0.9)


def _mag_shell(R, o=(0, 0, 0), a=1.85, b=1.2, alpha=0.5):
    """The silica shell: a clear ellipsoid drawn as faint rings around the core."""
    o = np.asarray(o, float)
    for th in np.linspace(0.35, math.pi - 0.35, 6):
        R.polyline([o + (b * math.sin(th) * math.cos(f), a * math.cos(th), b * math.sin(th) * math.sin(f)) for f in np.linspace(0, 2 * math.pi, 41)],
                   "teal", 0.012, alpha)
    for f in np.linspace(0, math.pi, 5)[:-1]:
        R.polyline([o + (b * math.sin(th) * math.cos(f), a * math.cos(th), b * math.sin(th) * math.sin(f)) for th in np.linspace(0, 2 * math.pi, 49)],
                   "teal", 0.012, alpha)


def _mag_arrow(R, o, x, ang, L=1.15, front=0.95, color="white", alpha=1.0, w=0.06, head=0.3):
    """A half's magnetic moment: an arrow in front of it, turned `ang` radians from straight up (pi = down)."""
    o = np.asarray(o, float)
    d = np.array([math.sin(ang), math.cos(ang), 0.0])
    c = o + np.array([x, 0, front])
    R.arrow(c - d * L, c + d * L, color, w, alpha, head)


def _mag_flip(t, t0, span=1.2):
    return math.pi * ease((t - t0) / span)


def s_mag_particle(R, t, dur, p):
    """Illustration of one iron oxide particle in a silica shell whose core is two magnetic halves (cyan, amber) split by a
    narrow gap; arrows = each half's magnetic moment. "mode": 'intro' (the shell and core; the halves part and their moments
    show at "at"[0], one half flips at "at"[1]), 'states' (parallel: both up, higher total moment; at "at"[0] one half turns
    over: antiparallel, reduced total moment, drawn as a shorter arrow beside it, no numbers), 'both' (the same particle in both
    states side by side; "notes": two lines shown at "at"[0] and "at"[1]). Always labelled "illustration"."""
    mode = p.get("mode", "intro")
    up = R.W < R.H
    R.screen_text("illustration", 0.5, 0.735 if up else 0.86, 0.03, "grey", 0.9, pill=True, weight="SemiBold")
    if mode == "intro":
        R.set_camera(yaw=0.32 * math.sin(0.22 * t), pitch=0.22 + 0.05 * math.sin(0.3 * t), dist=6.3 - 0.4 * ease(t / dur))
        s0, f0 = dur * _mag_at(p, 0, 0.35), dur * _mag_at(p, 1, 0.7)
        g = grow(t, s0, 1.0)
        _mag_shell(R, a=1.95, b=1.15 + 0.1 * g, alpha=0.55)
        _mag_core(R, gap=0.03 + 0.14 * g, bumps=0.7)
        R.label((0, 2.3, 0), "silica shell", "teal", 0.036)
        R.label((0, -2.3, 0), "iron oxide core", "white", 0.036, 1 - 0.0 * g)
        if g > 0:
            _mag_arrow(R, (0, 0, 0), -0.42, 0.0, alpha=g)
            _mag_arrow(R, (0, 0, 0), 0.42, _mag_flip(t, f0, 0.8), alpha=g)
            R.label((-1.75, 0.2, 0), "half 1", "cyan", 0.034, g)
            R.label((1.75, 0.2, 0), "half 2", "amber", 0.034, g)
        R.fit_box = (0.06, 0.12, 0.84, 0.69) if up else None
    elif mode == "states":
        R.set_camera(yaw=0.18 * math.sin(0.25 * t), pitch=0.16, dist=6.4)
        f0 = dur * _mag_at(p, 0, 0.5)
        ang = _mag_flip(t, f0, 1.4)
        u = ang / math.pi
        o = (-0.45, 0, 0)
        _mag_core(R, o, gap=0.16, bumps=0.4)
        _mag_arrow(R, o, -0.42, 0.0)
        _mag_arrow(R, o, 0.42, ang)
        L = 1.0 - 0.82 * u  # the sum of the two moments: long when they agree, short (not drawn as zero) when they oppose
        R.arrow((1.2, -L, 0.5), (1.2, L, 0.5), "green", 0.075, 1.0, 0.3 if L > 0.35 else 0.16)
        R.label((1.2, -1.4, 0.5), "total", "green", 0.036)
        R.label((1.2, -1.75, 0.5), "moment", "green", 0.036)
        # one word at a time: the old one fades out, then the new one fades in at the same place
        for word, al in (("higher", 1 - 2 * u), ("reduced", 2 * u - 1)):
            if al > 0.01:
                R.label((1.2, -2.15, 0.5), word, "green", 0.036, al)
        for word, al in (("parallel", 1 - 2 * u), ("antiparallel", 2 * u - 1)):
            if al > 0.01:
                R.label((-0.45, 2.15, 0), word, "white", 0.044, al)
        R.fit_box = (0.06, 0.12, 0.84, 0.69) if up else None
    else:  # both: one particle, two states, side by side
        R.set_camera(yaw=0.15 * math.sin(0.25 * t), pitch=0.15, dist=6.6)
        sh = grow(t, dur * _mag_at(p, 0, 0.12), 1.0)
        for k, (x, ang, lab) in enumerate(((-1.05, 0.0, "parallel"), (1.05, math.pi, "antiparallel"))):
            a = 1.0 if k == 0 else sh
            if a <= 0:
                continue
            _mag_core(R, (x, 0, 0), a=1.2, b=0.56, gap=0.12, bumps=0.6, alpha=0.95 * a)
            _mag_arrow(R, (x, 0, 0), -0.3, 0.0, L=0.9, front=0.75, alpha=a, w=0.05, head=0.24)
            _mag_arrow(R, (x, 0, 0), 0.3, ang, L=0.9, front=0.75, alpha=a, w=0.05, head=0.24)
            R.label((x, 1.5, 0), f"state {k + 1}", "grey", 0.034, a)
            R.label((x, -1.65, 0), lab, "white", 0.036, a)
        if sh > 0:  # the same particle switching from one state to the other
            R.arrow((-0.4, 0, 0.6), (0.4, 0, 0.6), "white", 0.035, sh, 0.18)
        R.label((0, 2.0, 0), p.get("label", "one particle, two states seen"), "white", 0.034)
        notes = list(p.get("notes", []))[:2]
        for i, n in enumerate(notes):
            R.screen_text(n, 0.5, (0.615 + 0.06 * i) if up else (0.72 + 0.06 * i), 0.032, "amber", grow(t, dur * _mag_at(p, 1 + i, 0.5 + 0.2 * i), 0.6),
                          pill=True, weight="SemiBold")
        R.fit_box = (0.1, 0.14, 0.8, 0.575) if up else None


def _mag_dipole_line(cx, L, s, front, n=48, lo=0.22):
    """One field line of an upright dipole at x = cx: r = L sin^2(theta), on the side s (+1 right, -1 left), from north to south."""
    return [(cx + s * L * math.sin(th) ** 3, L * math.sin(th) ** 2 * math.cos(th) * 1.6, front) for th in np.linspace(lo, math.pi - lo, n)]


def s_mag_gap(R, t, dur, p):
    """Close-up illustration of the two halves: the narrow gap lights up at "at"[0] (label "narrow gap", drawn wider than true,
    "not to scale"), each half's moment arrow appears at "at"[1], and at "at"[2] each half's dipole field reaches across the
    gap to the other (field lines with moving dots, label "dipole-dipole coupling")."""
    up = R.W < R.H
    R.set_camera(yaw=0.16 * math.sin(0.25 * t), pitch=0.12, dist=5.6)
    t0, t1, t2 = (dur * _mag_at(p, k, d) for k, d in enumerate((0.2, 0.45, 0.7)))
    gap = 0.26
    _mag_core(R, gap=gap, a=1.55, b=0.8, alpha=0.9)
    gg = grow(t, t0, 0.8)
    if gg > 0:
        R.poly([(-gap / 2 + 0.02, -1.5, 0.05), (gap / 2 - 0.02, -1.5, 0.05), (gap / 2 - 0.02, 1.5, 0.05), (-gap / 2 + 0.02, 1.5, 0.05)], "white", 0.55 * gg, shade=False)
        R.line((0.0, -1.62, 0.86), (0.0, -2.05, 0.86), "white", 0.016, gg)
        R.label((0, -2.3, 0.86), "narrow gap", "white", 0.038, gg)
    ga = grow(t, t1, 0.8)
    if ga > 0:
        for x in (-0.45, 0.45):
            _mag_arrow(R, (0, 0, 0), x, 0.0, L=1.1 * (0.4 + 0.6 * ga), front=0.98, alpha=ga)
        R.label((0, 2.05, 0.9), "magnetic moments", "white", 0.036, ga)
    gc = grow(t, t2, 1.6)
    if gc > 0:
        for cx, s, c in ((-0.45, 1, "cyan"), (0.45, -1, "amber")):
            for L in (1.5, 2.1):
                pts = _mag_dipole_line(cx, L, s, 1.08)
                R.polyline(pts[: max(2, int(len(pts) * gc))], c, 0.03, 0.9)
                if gc >= 1:
                    q = pts[int((0.45 * t * len(pts) / 1.0 + 7 * L) % len(pts))]
                    R.sphere(q, 0.05, c, 1.0, glow=True)
        R.label((0, 2.5, 0.9), "dipole-dipole coupling", "violet", 0.038, gc)
    R.screen_text("illustration, not to scale", 0.5, 0.735 if up else 0.86, 0.03, "grey", 0.9, pill=True, weight="SemiBold")
    R.fit_box = (0.06, 0.12, 0.84, 0.69) if up else None


def s_mag_clump(R, t, dur, p):
    """Illustration of why stray fields matter for possible medical uses: small particles (each with a moment arrow) line up
    with an applied field at "at"[0]; the field is removed at "at"[1] ("wanted: weak stray fields", arrows shrink); at "at"[2]
    lasting pulls draw them together into a clump. "label" names the use."""
    up = R.W < R.H
    R.set_camera(yaw=0.14 * math.sin(0.25 * t), pitch=0.14, dist=6.4)
    t0, t1, t2 = (dur * _mag_at(p, k, d) for k, d in enumerate((0.2, 0.5, 0.72)))
    on = grow(t, t0, 0.9) * (1 - grow(t, t1, 0.9))
    off = grow(t, t1, 0.9)
    cl = grow(t, t2, 2.6)
    rng = np.random.default_rng(5)
    P = np.array([[-0.5, 1.6], [0.7, 1.25], [-0.1, 0.45], [1.05, -0.05], [-0.75, -0.45], [0.35, -1.05], [-0.25, -1.75], [0.95, -1.75]])
    C = np.array([[-0.28, 0.25], [0.12, 0.38], [-0.05, 0.0], [0.32, -0.02], [-0.33, -0.18], [0.1, -0.33], [-0.18, -0.55], [0.28, -0.52]]) * 1.35 + [0.0, 0.1]
    ph = rng.uniform(0, 2 * math.pi, len(P))
    for k in range(len(P)):
        xy = P[k] * (1 - cl) + C[k] * cl * 1.0 + 0.05 * np.array([math.sin(0.9 * t + ph[k]), math.cos(0.7 * t + ph[k])]) * (1 - cl)
        c = (0.35 + xy[0], xy[1], 0.0)
        R.sphere(c, 0.19, "grey" if k % 2 else "white", 0.95)
        rand = 1.9 * math.sin(0.5 * t + ph[k]) + ph[k]
        # field on: all line up; field off: small, scattered moments; lasting pulls (amber): moments stay and pull together
        ang = rand * (1 - on) if t < t1 else (2.6 * ph[k] + 0.4 * math.sin(0.5 * t + ph[k])) * off * (1 - cl) + 0.35 * math.sin(ph[k]) * cl
        L = 0.34 * (1 - 0.6 * off * (1 - cl))
        d = np.array([math.sin(ang), math.cos(ang), 0])
        R.arrow(np.array(c) - d * L + (0, 0, 0.25), np.array(c) + d * L + (0, 0, 0.25), "amber" if cl > 0.5 else "cyan", 0.03, 1.0, 0.14)
    a_on = grow(t, t0, 0.9) * (1 - grow(t, t1, 0.5))
    if a_on > 0.01:
        R.arrow((-1.55, -1.55, 0), (-1.55, 1.9, 0), "violet", 0.09, a_on, 0.38)
        R.label((-1.55, -1.9, 0), "applied field", "violet", 0.036, a_on)
    R.label((0.3, 2.45, 0), p.get("label", "possible medical uses"), "white", 0.038)
    for text, c, al in (("field removed: want weak stray fields", "cyan", min(grow(t, t1 + 0.5, 0.6), 1 - 2 * cl)), ("lasting pulls: particles clump", "amber", 2 * cl - 1)):
        if al > 0.01:
            R.label((0.3, -2.45, 0), text, c, 0.033, al)
    R.screen_text("illustration", 0.5, 0.735 if up else 0.86, 0.03, "grey", 0.9, pill=True, weight="SemiBold")
    R.fit_box = (0.06, 0.12, 0.84, 0.69) if up else None


def _mag_card(R, o, w, h, tilt, alpha, sil=0.0, bumps=0.0):
    """A flat image (electron micrograph) with the particle's shadow: two half-ellipses and the gap, the core seen tilted by `tilt`."""
    o = np.asarray(o, float)
    R.poly([o + (-w, -h, 0), o + (w, -h, 0), o + (w, h, 0), o + (-w, h, 0)], (0.12, 0.15, 0.22), 0.95 * alpha, edge="grey", shade=False)
    a, b = 0.78 * h * math.sqrt(math.cos(tilt) ** 2 + 0.27 * math.sin(tilt) ** 2), 0.42 * w
    for side in (-1, 1):
        pts = []
        for th in np.linspace(0, math.pi, 25):
            k = _mag_bump(th, side * 0.9, bumps)
            pts.append(o + (side * (0.04 * w + b * k * math.sin(th)), a * k * math.cos(th), 0.06))
        R.poly(pts, (0.75, 0.8, 0.88), 0.9 * alpha, shade=False)


def s_mag_tomo(R, t, dur, p):
    """Illustration of how the shape was rebuilt. First one flat 2D image ("earlier model: 2D images"; at "at"[0] the note
    "missed: surface, curves, gap" appears); at "at"[1] a row of five images taken at different tilt angles fills in
    (electron tomography); at "at"[2] they are rebuilt into one uneven 3D model of a single particle below them."""
    up = R.W < R.H
    R.set_camera(yaw=0.12 * math.sin(0.25 * t), pitch=0.1, dist=6.6, target=(0, 0.2, 0))
    t0, t1, t2 = (dur * _mag_at(p, k, d) for k, d in enumerate((0.25, 0.5, 0.75)))
    mv = grow(t, t1, 1.0)
    # the single 2D image: big in the middle, then it moves up into the row of tilt images
    o = np.array([0, 0.2, 0]) * (1 - mv) + np.array([0, 1.75, 0]) * mv
    s = 1.0 - 0.62 * mv
    R.label(o + (0, 1.6 * s + 0.35, 0), "earlier model: 2D images", "grey", 0.036, 1 - mv)
    R.label(o + (0, -1.6 * s - 0.4, 0), "missed: surface, curves, gap", "amber", 0.034, grow(t, t0, 0.7) * (1 - mv))
    angs = (-1.0, -0.5, 0.0, 0.5, 1.0)
    for i, ang in enumerate(angs):
        if i == 2:
            _mag_card(R, o, 0.95 * s, 1.35 * s, 0.0, 1.0, bumps=0.6)
            continue
        a = grow(t, t1 + 0.35 * abs(i - 2), 0.6)
        if a > 0:
            x = (i - 2) * 0.8
            _mag_card(R, (x, 1.75, -0.15 * abs(i - 2)), 0.36, 0.52, ang, a, bumps=0.6)
    if mv > 0:
        R.label((0, 0.88, 0), "images at different tilt angles", "white", 0.034, mv)
    g = grow(t, t2, 1.4)
    if g > 0:
        for i in range(5):
            R.line(((i - 2) * 0.8 * (1 - 0.6 * g), 0.62, 0), (0, 0.0 * g + 0.4 * (1 - g), 0.3), "grey", 0.012, 0.5 * g)
        R.set_camera(yaw=0.12 * math.sin(0.25 * t), pitch=0.1, dist=6.6, target=(0, 0.2, 0))
        spin = 0.45 * math.sin(0.45 * (t - t2))
        M = rot_y(spin)
        o3 = np.array([0, -1.15, 0])

        class _Rot:  # draw the core turned about its long axis, so its uneven 3D shape shows
            def poly(_, pts, c, al=1.0, **kw):
                R.poly([o3 + M @ (np.asarray(q) - o3) for q in pts], c, al)
        _mag_core(_Rot(), o3, a=1.05 * g, b=0.6 * g, gap=0.1, bumps=2.6, alpha=0.95, nth=20, nph=10)
        R.label((0, -2.55, 0), "3D model of one particle", "cyan", 0.036, g)
    R.screen_text("illustration", 0.5, 0.735 if up else 0.86, 0.03, "grey", 0.9, pill=True, weight="SemiBold")
    R.fit_box = (0.06, 0.12, 0.84, 0.69) if up else None


def _mag_branch(H, w, sgn=1, h0=0.17, lvl=0.13, k=22.0):
    """Schematic descending branch (sgn 1) of a two-half loop: parallel, then one half flips (antiparallel, reduced moment,
    for a field range w), then the other; sgn -1 gives the rising branch by symmetry."""
    H = sgn * H
    m = 1.0 - (1.0 - lvl) * 0.5 * (1 + math.tanh(k * (-h0 - H))) - (1.0 + lvl) * 0.5 * (1 + math.tanh(k * (-h0 - w - H)))
    return sgn * m


def s_mag_loop(R, t, dur, p):
    """Schematic hysteresis loop of the two halves (total moment against applied field, no numbers): a dot traces it from the
    start to "at"[0], with the states marked (parallel up, antiparallel, parallel down). At "at"[1] the antiparallel field range
    is marked "much narrower" for the realistic shape; at "at"[2] the earlier model's loop (grey, wider antiparallel range) is
    added. Labelled "simulation results; schematic, not to scale". "w": [realistic, earlier] plateau widths (shares of the axis, qualitative)."""
    up = R.W < R.H
    R.set_camera(yaw=0.1 * math.sin(0.25 * t), pitch=0.05, dist=6.4, target=(0, 0.1, 0))
    t0, t1, t2 = (dur * _mag_at(p, k, d) for k, d in enumerate((0.35, 0.6, 0.75)))
    w1, w2 = (list(p.get("w", [0.3, 0.95])) + [0.3, 0.95])[:2]
    X, Y = 1.15, 1.25
    R.arrow((-1.95, 0, 0), (2.0, 0, 0), "grey", 0.018, 0.9, 0.14)
    R.arrow((0, -1.75, 0), (0, 1.85, 0), "grey", 0.018, 0.9, 0.14)
    R.label((1.45, -0.32, 0), "applied field", "grey", 0.032)
    R.label((0, 2.12, 0), "total moment", "grey", 0.032)
    Hs = np.linspace(1.6, -1.6, 90)
    loop = [(X * h, Y * _mag_branch(h, w1), 0.02) for h in Hs] + [(X * h, Y * _mag_branch(h, w1, -1), 0.02) for h in Hs[::-1]]
    u = ease((t - 0.3) / max(0.5, t0 - 0.3))
    n = max(2, int(len(loop) * u))
    R.polyline(loop[:n], "cyan", 0.03, 1.0)
    R.sphere(loop[min(n, len(loop)) - 1] if u < 1 else loop[int(t * 18) % len(loop)], 0.075, "white", 1.0, glow=True)
    if t2 > 0:
        go = grow(t, t2, 1.2)
        if go > 0:
            old = [(X * h, Y * _mag_branch(h, w2), -0.02) for h in Hs] + [(X * h, Y * _mag_branch(h, w2, -1), -0.02) for h in Hs[::-1]]
            m = max(2, int(len(old) * go))
            for i in range(0, m - 1, 2):  # dashed
                R.line(old[i], old[i + 1], "white", 0.042, 0.95)
    # states along the loop: small arrow pairs
    def pair(x, y, a2, alpha):
        for dx, c, a in ((-0.13, "cyan", 0.0), (0.13, "amber", a2)):
            d = np.array([math.sin(a), math.cos(a), 0]) * 0.22
            R.arrow(np.array([x + dx, y, 0.05]) - d, np.array([x + dx, y, 0.05]) + d, c, 0.03, alpha, 0.11)
    sa = grow(t, 0.6, 0.6)
    pair(1.45, 1.72, 0.0, sa)
    R.label((1.45, 2.12, 0), "parallel", "white", 0.03, sa)
    pa = ease((u - 0.25) / 0.15)
    if pa > 0:
        pair(-X * (0.17 + w1 / 2), 0.75, math.pi, pa)
        R.label((-1.35, 1.15, 0), "antiparallel", "white", 0.03, pa)
        R.line((-1.15, 1.0, 0.05), (-0.5, 0.26, 0.05), "white", 0.012, 0.8 * pa)
    da = ease((u - 0.4) / 0.15)
    if da > 0:
        for dx, c in ((-0.13, "cyan"), (0.13, "amber")):
            R.arrow((-1.65 + dx, -1.5, 0.05), (-1.65 + dx, -1.94, 0.05), c, 0.03, da, 0.11)
    gb = grow(t, t1, 0.8)
    if gb > 0:
        a0, a1 = -X * 0.17, -X * (0.17 + w1)
        R.line((a1, -0.32, 0.05), (a0, -0.32, 0.05), "cyan", 0.03, gb)
        for q in (a0, a1):
            R.line((q, -0.2, 0.05), (q, -0.44, 0.05), "cyan", 0.02, gb)
        R.line((-0.24, -0.46, 0.05), (0.36, -0.74, 0.05), "cyan", 0.012, 0.8 * gb)  # leader to the label, in the empty space right of the loop
        R.label((1.06, -0.8, 0.05), "realistic shape", "cyan", 0.03, gb)
    go = grow(t, t2, 1.2)
    if go > 0:
        a0, a1 = -X * 0.17, -X * (0.17 + w2)
        R.line((a1, -1.0, 0.05), (a0, -1.0, 0.05), "grey", 0.03, go)
        for q in (a0, a1):
            R.line((q, -0.88, 0.05), (q, -1.12, 0.05), "grey", 0.02, go)
        R.line((-0.75, -1.06, 0.05), (-0.75, -1.45, 0.05), "white", 0.012, 0.8 * go)
        R.label((-0.75, -1.62, 0.05), "earlier model", "white", 0.03, go)
    top = 0.16 if up else 0.12
    R.screen_text("simulated hysteresis loop", 0.5, top, 0.04, "white", 1 - gb, pill=True)
    if gb > 0:
        R.screen_text("antiparallel range: much narrower", 0.5, top, 0.04, "white", gb, pill=True)
    R.screen_text("simulation results; schematic, not to scale", 0.5, 0.735 if up else 0.86, 0.03, "grey", 0.9, pill=True, weight="SemiBold")
    R.fit_box = (0.06, 0.21, 0.84, 0.69) if up else (0.05, 0.19, 0.95, 0.80)


SCENES.update({"mag_particle": s_mag_particle, "mag_gap": s_mag_gap, "mag_clump": s_mag_clump, "mag_tomo": s_mag_tomo, "mag_loop": s_mag_loop})
SCENE_GUIDE.update({k: (SCENES[k].__doc__ or "").strip().replace("\n", " ") for k in ("mag_particle", "mag_gap", "mag_clump", "mag_tomo", "mag_loop")})


def s_eq_tally(R, t, dur, p):
    """Two or three piles of balls dropped one by one in a shuffled order until the counts show (earthquake videos): {"values":[10,1],
    "labels":["magnitude 4 and up","magnitude 5 and up"], "unit":"one ball = one quake", "start":0.3, "span":0.55} (shares of the scene).
    Each counter sits right above its own pile and each name right under it."""
    R.set_camera(yaw=0.12 * math.sin(0.25 * t), pitch=0.22, dist=6.4, target=(0, 0.6, 0))
    vals = [int(v) for v in p.get("values", [10, 1])][:3]
    labels = list(p.get("labels", []))
    n = len(vals); xs = [(i - (n - 1) / 2) * 3.4 for i in range(n)]
    order = np.random.default_rng(6).permutation([i for i, v in enumerate(vals) for _ in range(v)])
    first, span, fall, r, per = float(p.get("start", 0.3)) * dur, float(p.get("span", 0.55)) * dur, 0.6, 0.19, 4
    cnt, landed = [0] * n, [0] * n
    for q, i in enumerate(order):
        t0 = first + span * q / max(1, len(order) - 1)
        if t < t0:
            break
        j = cnt[i]; cnt[i] += 1
        x = xs[i] + (j % per - (per - 1) / 2) * 2.05 * r
        y = (j // per) * 2.0 * r + r
        u = min(1.0, (t - t0) / fall)
        landed[i] += u >= 1
        R.sphere((x, y + (3.0 - y) * (1 - u * u), 0), r, SEQ[i])
    top = (max(vals) + per - 1) // per * 2.0 * r
    for i in range(n):
        R.line((xs[i] - 0.95, 0, 0), (xs[i] + 0.95, 0, 0), "grey", 0.03)
        if i < len(labels):
            R.label((xs[i], -0.4, 0), labels[i], SEQ[i], 0.03)
        hi = ((vals[i] + per - 1) // per) * 2.0 * r
        R.label((xs[i], hi + 0.45, 0), str(landed[i]), SEQ[i], 0.045)
    if p.get("unit"):
        R.screen_text(p["unit"], 0.5, 0.17, 0.04, "white", grow(t, first - 1.0, 0.6), pill=True, weight="SemiBold")
    R.bound((0, top + 1.1, 0), 0.05)
    R.fit_box = (0.05, 0.24, 0.95, 0.86)


def s_eq_list(R, t, dur, p):
    """A lineup, not a timeline: one wide card per item, stacked top to bottom, each lit as it is named and then held.
    {"items":[["Aki-Utsu"],["b-tapered-incomplete"],["new method","enough events, steady detection"]], "tags":["","new",""], "at":[shares]}:
    first string = name (left), the rest = a note (right); a tag sits at the right end of its card."""
    R.set_camera(yaw=0.0, pitch=0.06, dist=5.6)
    items = p.get("items", []); n = len(items)
    at = p.get("at") or [0.1 + 0.8 * i / max(1, n) for i in range(n)]
    tags = list(p.get("tags") or [""] * n)
    h = min(0.62, 3.0 / max(1, n)); W = 6.2
    cols = ["amber", "violet", "green", "pink", "orange", "cyan"]
    for i, it in enumerate(items):
        y = (n - 1) / 2 * h - i * h; c = cols[i % 6]
        a = grow(t, at[i] * dur, 0.6)
        R.poly([(-W / 2, y - 0.42 * h, -0.05), (W / 2, y - 0.42 * h, -0.05), (W / 2, y + 0.42 * h, -0.05), (-W / 2, y + 0.42 * h, -0.05)],
               (0.07, 0.11, 0.19), 0.6, edge=c if a > 0.5 else None, shade=False)
        R.sphere((-W / 2 + 0.3, y, 0), 0.11 * (0.6 + 0.4 * a), c, 0.35 + 0.65 * a, glow=a > 0.5)
        if a <= 0:
            continue
        notes = ", ".join(it[1:])
        R.label((-W / 2 + 0.75 + 0.055 * len(it[0]), y, 0), it[0], c, 0.03, a)
        if notes:
            R.label((1.3, y, 0), notes, "white", 0.026, a)
        if i < len(tags) and tags[i]:
            R.label((W / 2 - 0.45, y, 0), tags[i], "white", 0.026, a)
    if p.get("label"):
        R.screen_text(p["label"], 0.5, 0.17, 0.036, "white", grow(t, 0.1, 0.6), pill=True, weight="SemiBold")
    if p.get("note"):
        R.screen_text(p["note"], 0.5, 0.85, 0.024, "grey", 1)
    R.fit_box = (0.06, 0.24, 0.94, 0.82)


SCENES.update({"eq_tally": s_eq_tally, "eq_list": s_eq_list})
SCENE_GUIDE.update({k: (SCENES[k].__doc__ or "").strip().replace("\n", " ") for k in ("eq_tally", "eq_list")})


def s_eq_grid(R, t, dur, p):
    """The test design as a grid of simulated catalogues, each SAMPLED IN CODE with the same true b = 1 (40,000 quakes each): columns change
    the corner magnitude (4.5, 5.5, 6.5), rows change completeness (complete, Mc 2, Mc 3). Each cell plots quakes at or above each magnitude
    on a log scale. "at":[grid, corner-magnitude header, completeness header, 'compare' label] (shares of the scene)."""
    R.set_camera(yaw=0.1 * math.sin(0.2 * t), pitch=0.08, dist=6.4, target=(-0.45, 0, 0))
    at = [a * dur for a in p.get("at", [0.1, 0.4, 0.6, 0.8])] + [dur * 2] * 4
    mxs, mcs = [4.5, 5.5, 6.5], [None, 2.0, 3.0]
    cw, ch, gx, gy = 1.45, 0.82, 1.7, 1.05
    edges = np.arange(1.0, 7.0, 0.15)
    for r, mc in enumerate(mcs):
        for c, mx in enumerate(mxs):
            k = r * 3 + c
            a = grow(t, at[0] + 0.12 * k, 0.6)
            if a <= 0:
                continue
            x0, y0 = -gx * 1.5 + c * gx + 0.25, gy * (1 - r) - ch / 2
            R.poly([(x0 - 0.05, y0 - 0.05, -0.04), (x0 + cw + 0.05, y0 - 0.05, -0.04), (x0 + cw + 0.05, y0 + ch + 0.05, -0.04), (x0 - 0.05, y0 + ch + 0.05, -0.04)],
                   (0.07, 0.11, 0.19), 0.6 * a, shade=False)
            R.line((x0, y0, 0), (x0 + cw, y0, 0), "grey", 0.008, 0.8 * a)
            R.line((x0, y0, 0), (x0, y0 + ch, 0), "grey", 0.008, 0.8 * a)
            cnt = _eq_cum(_eq_cat(40000, mc=mc, mx=mx, seed=31 + k), edges)
            for e, n in zip(edges, cnt):
                if n >= 10:  # sparse tail left out, as in eq_gr
                    R.sphere((x0 + (e - 1.0) / 6.0 * cw, y0 + math.log10(n) / 4.7 * ch, 0), 0.024, "amber" if mc is not None and e < mc else "cyan", a)
    if t > at[1]:
        g = grow(t, at[1], 0.6)
        R.label((0.25, gy + ch / 2 + 0.85, 0), "corner magnitude varied across", "violet", 0.028, g)
        R.label((0.25, gy + ch / 2 + 0.5, 0), "lower Mx  \u2192  higher Mx", "violet", 0.022, g)
    if t > at[2]:
        g = grow(t, at[2], 0.6)
        for r, txt in enumerate(["complete", "missing small", "missing more"]):
            R.label((-gx * 1.5 - 0.62, gy * (1 - r), 0), txt, "amber" if r else "cyan", 0.026, g)
    if t > at[3]:
        R.screen_text("compare each estimate with the true b", 0.5, 0.85, 0.032, "white", grow(t, at[3], 0.6), pill=True, weight="SemiBold")
    R.screen_text("our own illustration: catalogues sampled in code, b = 1", 0.5, 0.165, 0.026, "grey", 1)
    R.fit_box = (0.05, 0.2, 0.95, 0.8)


SCENES.update({"eq_grid": s_eq_grid})
SCENE_GUIDE.update({"eq_grid": (s_eq_grid.__doc__ or "").strip().replace("\n", " ")})

import scenes_dish, scenes_sobel  # noqa: E402  radio-dish mirrors and quantum Sobel edges (30 Dec 2026)
import scenes_ear, scenes_slam  # noqa: E402  ear reflex and robot mapping (31 Dec 2026)
for _m in (scenes_dish, scenes_sobel, scenes_ear, scenes_slam):
    SCENES.update(_m.SCENES)
    SCENE_GUIDE.update({k: (f.__doc__ or "").strip().replace("\n", " ") for k, f in _m.SCENES.items()})
import scenes_jet, scenes_amoc  # noqa: E402  turbofan jet engine and AMOC resilience (1 Jan 2027)
for _m in (scenes_jet, scenes_amoc):
    SCENES.update(_m.SCENES)
    SCENE_GUIDE.update({k: (f.__doc__ or "").strip().replace("\n", " ") for k, f in _m.SCENES.items()})
import scenes_ice, scenes_carbon  # noqa: E402  UV space-ice chemistry and carbon lattices (2 Jan 2027)
for _m in (scenes_ice, scenes_carbon):
    SCENES.update(_m.SCENES)
    SCENE_GUIDE.update({k: (f.__doc__ or "").strip().replace("\n", " ") for k, f in _m.SCENES.items()})
