#!/usr/bin/env python3
"""3D drawing engine for Quantum Cybersecurity (youtube.com/@QuantumCybersecurityHQ).

A frozen copy of the engine part of onlynerds/nerd3d.py (renderer, camera, labels, auto-fit), so that this channel and Only Nerds can never
change each other's pictures. Everything is drawn from geometry: no AI images, no stock. Scenes are in scenes.py.
"""
import math, colorsys
from functools import lru_cache
from pathlib import Path
import numpy as np
import cairocffi as cairo
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
BRAND_DIR = HERE / "brand"

PALETTE = {
    "red": (0.98, 0.27, 0.32), "cyan": (0.16, 0.86, 0.90), "amber": (0.98, 0.75, 0.14), "green": (0.13, 0.77, 0.37),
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
@lru_cache(maxsize=64)
def _font(size, weight):
    return ImageFont.truetype(str(HERE / "assets" / f"Inter-{weight if weight in ('SemiBold', 'Bold', 'Black') else 'SemiBold'}.otf"), int(size))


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
        g.add_color_stop_rgb(0, 0.012, 0.035, 0.058)
        g.add_color_stop_rgb(1, 0.02, 0.065, 0.095)
        c.set_source(g)
        c.paint()
        r = cairo.RadialGradient(self.cx, self.cy, 0, self.cx, self.cy, max(self.W, self.H) * 0.7)
        r.add_color_stop_rgba(0, 0.05, 0.24, 0.33, 0.60)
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


