"""Quantum Cybersecurity scenes: 3D reconstructions drawn in code. SCENES = {name: fn}, fn(R, t, dur, p); p["cues"] = seconds of the spoken words.

Two parts: a small studio (class St: lit solid shapes, soft shadows, a lit floor, glow and bloom, painted under the engine's labels) and the scenes.
Everything on a scene's floor is placed so that its named parts fill the picture box (shot()), in the wide and in the tall frame separately.
Nothing here is exploit code: machines are boxes, an infection is a red light. Pictures that carry real numbers: trusts (236/80/34/46), patients
(6,912 and 19,494 to scale), runway (one tile per day), inspections (88), what_if (data/spread.json), cost (92 = 19 + 73 blocks).
"""
import base64, json, math, zlib
from functools import lru_cache
from pathlib import Path
import cairocffi as cairo
import cv2
import numpy as np
import engine as E

SCENES = {}
ease = E.ease
CY, RED, AMB, GRN, VIO = (.16, .86, .90), (.98, .20, .26), (1.0, .64, .10), (.20, .85, .48), (.66, .52, 1.0)
WHITE, STEEL, DARK, GREY = (.93, .96, 1.0), (.52, .61, .72), (.17, .24, .33), (.44, .50, .58)
FOG = np.array((.022, .085, .12))
KEY = E.norm(np.array((-.45, .85, .55))); FILL = E.norm(np.array((.8, .25, .5)))


def scene(f):
    SCENES[f.__name__[2:]] = f
    return f


def cu(p, n, dur):
    """The first n cue times; evenly spread if the plan has fewer."""
    c = list(p.get("cues") or [])
    return [c[i] if i < len(c) else dur * (i + 1) / (n + 1) for i in range(n)]


def on(t, c, length=.45):
    """0 -> 1 as the word at second c is spoken (starts just before it)."""
    return ease((t - c + .08) / length)


def va(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def mix(a, b, u):
    a, b = np.asarray(a, float), np.asarray(b, float); u = np.asarray(u, float)
    return a + (b - a) * (u[..., None] if u.ndim else u)


def back(u):
    """Lands with a small bounce."""
    u = min(1., max(0., u))
    return 1 + 2.2 * (u - 1) ** 3 + 1.2 * (u - 1) ** 2


# ================================================================== the studio
# ---------------- meshes: outward-facing polygons, each with a colour slot
class Mesh:
    def __init__(self, faces, slots, emis, parts):
        n = max(len(f) for f in faces)
        self.F = np.array([list(f) + [f[-1]] * (n - len(f)) for f in faces], float)
        self.slot = np.array(slots); self.emis = np.array(emis, float); self.parts = [np.unique(np.round(np.array(x, float), 5), axis=0) for x in parts]
        self.mid = (self.F.reshape(-1, 3).max(0) + self.F.reshape(-1, 3).min(0)) / 2

    @staticmethod
    def join(*ms):
        F, s, e, p = [], [], [], []
        for m in ms:
            F += [list(map(tuple, f)) for f in m.F]; s += list(m.slot); e += list(m.emis); p += m.parts
        return Mesh(F, s, e, p)


def box(c, s, slot=0, emis=0., skip=""):
    x, y, z = c; a, b, d = s[0] / 2, s[1] / 2, s[2] / 2
    V = lambda i, j, k: (x + i * a, y + j * b, z + k * d)
    f = {"f": [V(-1, -1, 1), V(1, -1, 1), V(1, 1, 1), V(-1, 1, 1)], "b": [V(1, -1, -1), V(-1, -1, -1), V(-1, 1, -1), V(1, 1, -1)],
         "r": [V(1, -1, 1), V(1, -1, -1), V(1, 1, -1), V(1, 1, 1)], "l": [V(-1, -1, -1), V(-1, -1, 1), V(-1, 1, 1), V(-1, 1, -1)],
         "t": [V(-1, 1, 1), V(1, 1, 1), V(1, 1, -1), V(-1, 1, -1)], "u": [V(-1, -1, -1), V(1, -1, -1), V(1, -1, 1), V(-1, -1, 1)]}
    k = [n for n in f if n not in skip]
    return Mesh([f[n] for n in k], [slot] * len(k), [emis] * len(k), [sum(f.values(), [])])


def prism(poly, z0, z1, front=0, side=1, emis=0., axis="z"):
    """A flat outline (counter-clockwise, x-y) pushed out from z0 to z1; axis "y" lays it on the floor."""
    q = [(x, y) for x, y in poly]
    f = [[(x, y, z1) for x, y in q], [(x, y, z0) for x, y in q[::-1]]]
    for i in range(len(q)):
        (x0, y0), (x1, y1) = q[i], q[(i + 1) % len(q)]
        f.append([(x0, y0, z1), (x0, y0, z0), (x1, y1, z0), (x1, y1, z1)])
    if axis == "y":
        f = [[(x, z, -y) for x, y, z in g] for g in f]
    return Mesh(f, [front, side] + [side] * len(q), [emis, 0] + [0] * len(q), [sum(f, [])])


def ring(n, r, a0=0.):
    return [(r * math.cos(a0 + 2 * math.pi * i / n), r * math.sin(a0 + 2 * math.pi * i / n)) for i in range(n)]


def shield_line(w=1., h=1.2, n=10):
    r = [(w / 2 * math.cos(a) ** .8, -h * .10 - h * .5 * math.sin(a) ** 1.0) for a in np.linspace(0, math.pi / 2, n)][::-1]
    right = [(0., -h * .60)] + r[1:] + [(w / 2, h * .34), (w * .25, h * .37), (0, h * .46)]
    return right + [(-x, y) for x, y in right[1:-1][::-1]]


MON = Mesh.join(box((0, .97, 0), (1.62, 1.02, .09), 0), box((0, .30, -.03), (.16, .42, .07), 1, 0, "tu"), box((0, .03, 0), (.72, .06, .42), 1, 0, "u"))
CUBE = box((0, .5, 0), (1, 1, 1), 0, 0, "u")
HOSP = Mesh.join(box((-.12, .24, 0), (.62, .48, .56), 0, 0, "u"), box((.27, .42, -.04), (.26, .84, .42), 0, 0, "u"),
                 box((-.12, .33, .283), (.48, .07, .01), 1, 1., "bu"), box((-.12, .17, .283), (.48, .07, .01), 1, 1., "bu"), box((.27, .62, .173), (.15, .07, .01), 1, 1., "bu"),
                 box((.27, .45, .173), (.15, .07, .01), 1, 1., "bu"), box((-.2, .52, 0), (.07, .02, .24), 2, .6, "u"), box((-.2, .52, 0), (.24, .021, .07), 2, .6, "u"))
SHIELD = prism(shield_line(), -.09, .09, 0, 1)
TICK = prism([(-.26, .02), (-.08, -.20), (.30, .20), (.22, .28), (-.08, -.04), (-.18, .09)], .09, .13, 0, 0, .8)
XBAR = Mesh.join(*[prism([(c * x - s * y, s * x + c * y) for x, y in ((-.62, -.085), (.62, -.085), (.62, .085), (-.62, .085))], -.06, .06, 0, 0, .55)
                   for c, s in ((math.cos(.72), math.sin(.72)), (math.cos(-.72), math.sin(-.72)))])
DISC = prism(ring(40, 1.), 0, .12, 0, 1, 0., "y")
PLINTH = prism(ring(28, .62), 0, .09, 0, 1, 0., "y")
PAWN = Mesh.join(prism(ring(10, .26), 0, .10, 0, 0, 0, "y"), Mesh([[(.22 * math.cos(a), .1, .22 * math.sin(a)), (.12 * math.cos(a), .72, .12 * math.sin(a)),
                 (.12 * math.cos(b), .72, .12 * math.sin(b)), (.22 * math.cos(b), .1, .22 * math.sin(b))] for a, b in
                 [(2 * math.pi * i / 10, 2 * math.pi * (i + 1) / 10) for i in range(10)]], [0] * 10, [0] * 10, [[(-.2, .1, -.2), (.2, .1, .2), (.1, .7, .1), (-.1, .7, -.1)]]))
CAR = Mesh.join(box((-.18, .42, 0), (1.0, .60, .56), 0), box((.50, .33, 0), (.36, .42, .54), 0), box((.55, .42, 0), (.28, .17, .55), 3), box((-.18, .40, 0), (1.01, .11, .57), 1, .5, "tu"),
                box((.10, .76, 0), (.22, .08, .34), 2, 1.), box((-.45, .11, 0), (.22, .22, .60), 3), box((.42, .11, 0), (.22, .22, .60), 3))
ENV = box((0, 0, 0), (1.7, 1.1, .10), 0)
PHONE = box((0, 0, 0), (.52, .96, .07), 0)
BOOK = Mesh.join(box((0, 0, .17), (1.6, 2.1, .05), 0), box((0, 0, -.17), (1.6, 2.1, .05), 0), box((.02, 0, 0), (1.50, 2.0, .29), 1), box((-.79, 0, 0), (.05, 2.1, .39), 0))
CARD = box((0, .62, 0), (.86, 1.16, .08), 0)
POST = box((0, .5, 0), (1, 1, 1), 0)


# ---------------- flat artwork put on the shapes (screens, signs), drawn once per size
def _rr(c, x, y, w, h, r):
    c.new_sub_path()
    for cx, cy, a in ((x + w - r, y + r, -90), (x + w - r, y + h - r, 0), (x + r, y + h - r, 90), (x + r, y + r, 180)):
        c.arc(cx, cy, r, math.radians(a), math.radians(a + 90))
    c.close_path()


def _lock(c, x, y, s, colour):
    c.set_source_rgb(*colour); _rr(c, x - s * .5, y - s * .05, s, s * .75, s * .10); c.fill()
    c.set_line_width(s * .13); c.arc(x, y - s * .12, s * .30, math.pi, 0); c.stroke()
    for sx in (-1, 1):
        c.move_to(x + sx * s * .30, y - s * .13); c.line_to(x + sx * s * .30, y); c.stroke()
    c.set_source_rgb(.10, .02, .04); c.arc(x, y + s * .27, s * .10, 0, 7); c.fill(); c.rectangle(x - s * .035, y + s * .27, s * .07, s * .22); c.fill()


def _words(c, text, x, y, h, colour, weight="Black", fitw=None):
    """Centred text, h = letter size."""
    s = E.text_surface(text, 160, tuple(colour), weight, False); k = h / 160
    if fitw:
        k = min(k, fitw / s.get_width())
    c.save(); c.translate(x - s.get_width() * k / 2, y - s.get_height() * k / 2); c.scale(k, k); c.set_source_surface(s, 0, 0); c.paint(); c.restore()


def _shield(c, x, y, s, colour, dashed=False):
    for i, (a, b) in enumerate(shield_line(s, s * 1.2)):
        (c.line_to if i else c.move_to)(x + a, y - b)
    c.close_path(); c.set_source_rgb(*colour)
    if dashed:
        c.set_line_width(s * .09); c.set_dash([s * .16, s * .12]); c.stroke(); c.set_dash([])
    else:
        c.fill()


ART = {"screen": 1.52 / .92, "env": 1.7 / 1.1, "phone": .46 / .84, "book": 1.6 / 2.1, "card": .8 / 1.1, "sign": 4.2, "stamp": 2.9, "disk": 1.5}


def _art(c, name, a):
    kind, _, arg = name.partition(":")
    if kind == "screen":
        base = {"ok": (.03, .20, .25), "files": (.03, .16, .22), "lock": (.30, .02, .05), "bad": (.30, .02, .05), "miss": (.27, .16, .01), "old": (.16, .10, .30), "off": (.04, .06, .08), "note": (.30, .02, .05)}[arg]
        g = cairo.LinearGradient(0, 0, a, 1); g.add_color_stop_rgb(0, *(min(1, x * 1.9 + .03) for x in base)); g.add_color_stop_rgb(1, *(x * .8 for x in base)); c.set_source(g); c.paint()
        if arg == "ok":
            c.set_source_rgb(*CY); c.set_line_width(.045); c.arc(a * .5, .5, .27, 0, 7); c.stroke()
            c.set_line_width(.075); c.move_to(a * .5 - .13, .50); c.line_to(a * .5 - .03, .61); c.line_to(a * .5 + .15, .39); c.stroke()
        elif arg in ("files", "note"):
            col_ = CY if arg == "files" else (1., .45, .48)
            for j in range(2):
                for i in range(4):
                    x, y = a * (.09 + .22 * i), .12 + .42 * j; c.set_source_rgb(*(np.array(col_) * (.75 if arg == "files" else .4)))
                    _rr(c, x, y + .04, a * .16, .24, .02); c.fill(); _rr(c, x, y, a * .07, .1, .02); c.fill()
                    if arg == "note":
                        _lock(c, x + a * .08, y + .13, .15, (1., .80, .80))
                    c.set_source_rgba(*WHITE, .55); c.rectangle(x + a * .02, y + .32, a * .12, .025); c.fill()
        elif arg == "bad":
            _lock(c, a * .5, .46, .46, (1., .42, .45))
        elif arg == "lock":
            _lock(c, a * .5, .27, .30, (1., .55, .57)); _words(c, "FILES LOCKED", a * .5, .62, .17, WHITE)
            c.set_source_rgb(.95, .25, .30); _rr(c, a * .19, .765, a * .62, .15, .04); c.fill(); _words(c, "payment demanded", a * .5, .84, .095, (1, 1, 1), "Bold")
        elif arg == "miss":
            _shield(c, a * .5, .47, .52, AMB, True); _words(c, "!", a * .5, .47, .40, AMB)
        elif arg == "old":
            c.set_source_rgb(*VIO); c.set_line_width(.055); c.arc(a * .5, .5, .27, 0, 7); c.stroke(); c.move_to(a * .5, .5); c.line_to(a * .5, .33); c.move_to(a * .5, .5); c.line_to(a * .5 + .13, .57); c.stroke()
    elif kind == "env":
        c.set_source_rgb(.70, .79, .88); c.paint(); c.set_source_rgb(.56, .66, .77); c.move_to(0, 1); c.line_to(a / 2, .45); c.line_to(a, 1); c.fill()
        c.set_source_rgb(.63, .73, .83); c.move_to(0, 0); c.line_to(a / 2, .60); c.line_to(a, 0); c.fill()
        c.set_source_rgb(.25, .40, .52); c.set_line_width(.025); c.move_to(0, 0); c.line_to(a / 2, .60); c.line_to(a, 0); c.stroke()
    elif kind == "phone":
        c.set_source_rgb(.03, .30, .17); c.paint()
        for y, w, x in ((.12, .62, .10), (.32, .55, .33), (.52, .70, .10)):
            c.set_source_rgb(*(GRN if x < .2 else WHITE)); _rr(c, a * x, y, a * w * .95, .13, .04); c.fill()
        c.set_source_rgb(*WHITE); c.arc(a / 2, .85, .06, 0, 7); c.fill()
    elif kind == "book":
        c.set_source_rgb(.08, .30, .52); c.paint(); c.set_source_rgb(.55, .82, .95); c.set_line_width(.012); _rr(c, .05, .05, a - .1, .9, .03); c.stroke()
        for i, w in enumerate(arg.split("|")):
            _words(c, w, a / 2, .20 + .13 * i, .125, WHITE, fitw=a * .78)
        c.set_source_rgba(.75, .90, 1., .55)
        for y in (.62, .69, .76, .83):
            c.rectangle(a * .16, y, a * (.68 if y < .8 else .4), .022); c.fill()
    elif kind == "card":
        c.set_source_rgb(.68, .75, .82); c.paint(); c.set_source_rgb(.33, .43, .55)
        for y in (.14, .25, .36):
            c.rectangle(a * .14, y, a * (.72 if y < .3 else .5), .035); c.fill()
    elif kind == "cross":
        c.set_source_rgb(*RED); c.set_line_width(.17); c.set_line_cap(cairo.LINE_CAP_ROUND)
        c.move_to(.16, .16); c.line_to(.84, .84); c.move_to(.84, .16); c.line_to(.16, .84); c.stroke()
    elif kind == "tick":
        c.set_source_rgb(*(GRN if not arg else CY)); c.set_line_width(.16); c.set_line_cap(cairo.LINE_CAP_ROUND); c.move_to(.14, .52); c.line_to(.40, .80); c.line_to(.88, .22); c.stroke()
    elif kind == "sign":
        txt, colour = arg.rsplit("|", 1); colour = {"r": RED, "c": CY, "a": AMB, "g": GRN, "k": DARK}[colour]
        c.set_source_rgb(*(x * .85 for x in colour)); _rr(c, .02, .04, a - .04, .92, .12); c.fill(); _words(c, txt, a / 2, .5, .66, (1, 1, 1), fitw=a * .88)
    elif kind == "stamp":
        c.set_source_rgb(.99, .96, .96); _rr(c, .03, .03, a - .06, .94, .10); c.fill()
        c.set_source_rgb(.86, .08, .14); c.set_line_width(.06); _rr(c, .08, .08, a - .16, .84, .08); c.stroke()
        for i, w in enumerate(arg.split("|")):
            _words(c, w, a / 2, .32 + .36 * i, .36, (.86, .08, .14), fitw=a * .80)
    elif kind == "word":
        _words(c, arg.rsplit("|", 1)[0], a / 2, .5, .8, {"w": WHITE, "r": RED, "c": CY, "a": AMB, "d": (.05, .10, .15)}[arg.rsplit("|", 1)[1]], fitw=a * .98)
    elif kind == "lockart":
        _lock(c, .5, .42, .66, (1., .55, .57))


@lru_cache(256)
def art(name, h, aspect=1.):
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, max(2, round(h * aspect)), h); c = cairo.Context(s); c.scale(h, h); _art(c, name, aspect); s.flush()
    return s


@lru_cache(64)
def glow_dot(colour, hard=False):
    n = 128; y, x = np.mgrid[0:n, 0:n]; r = np.hypot(x - 63.5, y - 63.5) / 63.5
    if hard:                                     # a lit ball
        hi = np.clip(1.15 - np.hypot(x - 44, y - 40) / 78, .18, 1)[..., None]; rgb = np.clip(np.array(colour) * hi * 1.15 + np.clip(hi - .78, 0, 1) * 1.6, 0, 1); al = np.clip((1 - r) * 32, 0, 1)
    else:
        rgb = np.ones((n, n, 3)) * colour; al = np.clip(1 - r, 0, 1) ** 2.4
    b = np.dstack([rgb[..., 2] * al, rgb[..., 1] * al, rgb[..., 0] * al, al]); buf = bytearray((b * 255).astype(np.uint8).tobytes())
    return cairo.ImageSurface.create_for_data(buf, cairo.FORMAT_ARGB32, n, n, n * 4)


FN = 1536
SOFT = {}


@lru_cache(8)
def floor_art(colour, cells):
    """The studio floor from above: a pool of light with a fine grid, black outside."""
    y, x = np.mgrid[0:FN, 0:FN].astype(np.float32); r = np.hypot(x - FN / 2, y - FN / 2) / (FN / 2); g = np.clip(1 - r, 0, 1) ** 1.35
    k = FN / cells; line = np.minimum(np.abs((x + k / 2) % k - k / 2), np.abs((y + k / 2) % k - k / 2)); line = np.clip(1.6 - line, 0, 1) * .42
    im = g[..., None] * np.array(colour[::-1], np.float32) * (1 + line[..., None])
    return np.dstack([np.clip(im * 255, 0, 255), np.zeros((FN, FN))]).astype(np.uint8)


# ---------------- one frame
class St:
    def __init__(self, R, floor=(.085, .235, .31), size=16., cells=24, centre=(0, 0), fog=(0., 1e9, 0.), lit=1.):
        self.R, self.floor, self.size, self.cells, self.centre, self.fog, self.lit = R, floor, size, cells, centre, fog, lit
        self.free = False; self.film = True; self.a = 1.                               # opacity given to whatever is added next
        self.faces, self.cmd, self.sh, self.ext, self.pre = [], [], [], [], []
        self.cam, self.M = R.cam_pos.copy(), R.R.copy(); self.lens = (R.f, R.cx + R.fit_dx, R.cy + R.fit_dy); self.k = R.unit / 2160
        R.raster = [self.paint]

    # .... adding things
    def pr(self, P):
        P = np.asarray(P, float); v = (P - self.cam) @ self.M.T; z = np.maximum(v[..., 2], .05); R = self.R
        return np.stack([R.cx + R.fit_dx + R.f * v[..., 0] / z, R.cy + R.fit_dy - R.f * v[..., 1] / z], -1), v[..., 2]

    def tint(self, col, z):
        n, f, m = self.fog
        return mix(col, FOG, np.clip((z - n) / (f - n), 0, 1) * m)

    def add(self, mesh, pos, cols, s=1., yaw=0., a=1., tilt=0., roll=0., sh=True, layer=0, edge=0., keep=True, zkey=None, grad=False):
        pos = np.atleast_2d(np.asarray(pos, float)); K = len(pos); a = np.broadcast_to(np.asarray(a, float) * self.a, (K,))
        s = np.asarray(s, float); s = np.broadcast_to(s[:, None] if s.ndim == 1 and len(s) == K and K != 3 else s, (K, 3))
        yaw = np.broadcast_to(np.asarray(yaw, float), (K,)); ok = (a > .01) & (s.min(1) > .002)
        if not ok.any():
            return
        pos, a, s, yaw = pos[ok], a[ok], s[ok], yaw[ok]; K0, K = K, len(pos)
        cy, sy, z0, o1 = np.cos(yaw), np.sin(yaw), np.zeros(K), np.ones(K)
        M = np.stack([np.stack([cy, z0, sy], 1), np.stack([z0, o1, z0], 1), np.stack([-sy, z0, cy], 1)], 1)
        if tilt or roll:
            cr, sr = math.cos(roll), math.sin(roll); M = M @ E.rot_x(tilt) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]])
        P = np.einsum("kij,kfnj->kfni", M, mesh.F[None] * s[:, None, None, :]) + pos[:, None, None, :]
        Q = P - P[:, :, :1]; n = np.cross(Q[:, :, 1:-1], Q[:, :, 2:]).sum(2); n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-12
        c = P.mean(2); face = ((self.cam - P[:, :, 0]) * n).sum(-1) > 0
        xy, z = self.pr(P); vis = face & (z.min(-1) > .25)
        C = np.stack([np.broadcast_to(np.asarray(x, float)[ok] if np.ndim(x) == 2 and len(x) == K0 else np.asarray(x, float), (K, 3)) for x in cols], 1)[:, mesh.slot]
        lam = .24 + .70 * np.clip(n @ KEY, 0, 1) + .20 * np.clip(n @ FILL, 0, 1)
        C = C * (lam * (1 - mesh.emis) + 1.05 * mesh.emis)[..., None]
        zf = z.mean(-1); C = np.clip(self.tint(C, zf), 0, 1)
        mid = np.einsum("kij,kj->ki", M, mesh.mid * s) + pos; zi = (mid - self.cam) @ self.M[2] if zkey is None else np.full(K, zkey)
        zi = np.broadcast_to(zi[:, None], zf.shape)
        if vis.any():
            v = vis; A = np.broadcast_to(a[:, None], zf.shape)
            self.faces.append((xy[v], np.concatenate([C[v], A[v][:, None]], 1), np.full(v.sum(), layer), -zi[v], -c.dot(self.M[2])[v], np.full(v.sum(), edge), np.full(v.sum(), grad)))
            if keep:
                self.ext.append(xy[v & (A > .3)].reshape(-1, 2))
        if sh and self.floor:
            for part in mesh.parts:
                V = np.einsum("kij,knj->kni", M, part[None] * s[:, None]) + pos[:, None]; V = V - KEY * (V[..., 1:2] / KEY[1]); q, zz = self.pr(V)
                for k in np.flatnonzero(zz.min(1) > .25):
                    self.sh.append((q[k], a[k]))

    def frame_of(self, pos, s=1., yaw=0., tilt=0., roll=0.):
        cr, sr = math.cos(roll), math.sin(roll); M = E.rot_y(yaw) @ E.rot_x(tilt) @ np.array([[cr, -sr, 0], [sr, cr, 0], [0, 0, 1]]); pos = np.asarray(pos, float)
        return lambda P: np.asarray(P, float) * s @ M.T + pos

    def decal(self, name, corners, a=1., owner=None, bias=1., layer=0, strips=1, flat=False):
        """Artwork on the parallelogram (top-left, top-right, bottom-left). owner = point whose depth it shares; flat = seen from both sides;
        strips > 1 = large on screen, so drawn in true perspective instead of as a parallelogram."""
        a = a * self.a
        if a < .01:
            return
        P = np.asarray(corners, float); aspect = np.linalg.norm(P[1] - P[0]) / max(1e-6, np.linalg.norm(P[2] - P[0])); aspect = round(ART.get(name.partition(":")[0], aspect), 2)
        zi = -((np.asarray(owner if owner is not None else P.mean(0), float) - self.cam) @ self.M[2])
        q, z = self.pr([P[0], P[1], P[2], P[1] + P[2] - P[0]]); area = (q[1][0] - q[0][0]) * (q[2][1] - q[0][1]) - (q[1][1] - q[0][1]) * (q[2][0] - q[0][0])
        if z.min() > .25 and (area > 0 or flat):
            self.cmd.append((layer, zi, 1e4 + bias, "warp" if strips > 1 else "art", (name, aspect, q, a)))

    def glow(self, p, r, colour, a=1., layer=0, front=0.):
        """Soft light round a point (r in world units)."""
        q, z = self.pr(p); a = a * ease((float(z) - .3) / (1.6 * r))      # fades as the camera comes close, instead of vanishing
        if a * self.a > .01 and z > .25:
            self.cmd.append((layer, -float(z) + front, 0., "glow", (q, self.R.f * r / float(z), tuple(np.round(colour, 2)), a * self.a)))

    def ball(self, p, r, colour, a=1., layer=0, front=0., keep=True):
        q, z = self.pr(p)
        if a * self.a > .01 and z > .25:
            rr = self.R.f * r / float(z); self.cmd.append((layer, -float(z) + front, 1., "ball", (q, rr, tuple(np.round(self.tint(colour, float(z)), 2)), a * self.a)))
            if keep:
                self.ext.append(np.array([q - rr, q + rr]))

    def pool(self, p, r, colour, a=1.):
        """Coloured light falling on the floor."""
        if a * self.a > .01:
            p = np.asarray(p, float); q, z = self.pr([p, p + (r, 0, 0), p + (0, 0, r)]); a = a * ease((float(z.min()) - .3) / (1.2 * r))
            if z.min() > .25:
                self.pre.append((q, tuple(np.round(colour, 2)), a * self.a))

    def lines(self, A, B, colour, w=.03, a=1., layer=0, front=0., keep=True):
        A, B = np.atleast_2d(np.asarray(A, float)), np.atleast_2d(np.asarray(B, float)); K = len(A); a = np.broadcast_to(np.asarray(a, float) * self.a, (K,))
        p, z = self.pr(A); q, y = self.pr(B); m = (z + y) / 2; C = np.clip(self.tint(np.broadcast_to(np.asarray(colour, float), (K, 3)), m), 0, 1)
        for i in np.flatnonzero((a > .01) & (z > .25) & (y > .25)):
            self.cmd.append((layer, -m[i] + front, 0., "line", (p[i], q[i], C[i], max(.8, self.R.f * w / m[i]), a[i])))
        if keep:
            self.ext.append(np.concatenate([p[(a > .3) & (z > .25)], q[(a > .3) & (y > .25)]]))

    def path(self, P, colour, w=.03, a=1., layer=0, front=0., dash=0, keep=True):
        P = np.asarray(P, float); i = np.arange(len(P) - 1); i = i[(i // dash) % 2 == 0] if dash else i
        self.lines(P[i], P[i + 1], colour, w, a, layer, front, keep)

    # .... painting
    def paint(self, px):
        R, c = self.R, self.R.ctx; W, H = R.W, R.H; im = px.reshape(H, -1, 4)[:, :W]
        if self.floor and self.lit > .01:
            self._floor(im)
        R.surface.mark_dirty(); c.save()
        c.set_operator(cairo.OPERATOR_ADD)
        for q, colour, a in self.pre:
            self._put(c, glow_dot(colour), 3 * q[0] - q[1] - q[2], q[0] + q[1] - q[2], q[0] + q[2] - q[1], a)
        c.set_operator(cairo.OPERATOR_OVER)
        self._draw(c); c.restore(); R.surface.flush()
        if not self.film:                         # a still for the thumbnail: no bloom, no melting edge
            return
        s = cv2.resize(im, (W // 8, H // 8), interpolation=cv2.INTER_AREA); m = s[..., :3].max(-1, keepdims=True).astype(np.float32); s = (s * np.clip((m - 135) / np.maximum(m, 1), 0, 1)).astype(np.uint8); n = max(3, int(R.unit / 8 * .035) | 1)
        g = cv2.addWeighted(cv2.GaussianBlur(s, (n, n), 0), .45, cv2.GaussianBlur(s, (n * 4 + 1, n * 4 + 1), 0), .60, 0)
        cv2.add(im, cv2.resize(g, (W, H), interpolation=cv2.INTER_LINEAR), dst=im)
        im[..., 3] = 255; R.surface.mark_dirty(); self._edges(c); R.surface.flush()

    def _floor(self, im):
        R, (H, W) = self.R, im.shape[:2]; k = 2; L = self.size; x0, z0 = self.centre
        world = np.array([(x0 - L, 0, z0 - L), (x0 + L, 0, z0 - L), (x0 + L, 0, z0 + L), (x0 - L, 0, z0 + L)]); d = world - self.cam
        # floor picture (u, v) -> world -> screen, as one 3 x 3 matrix
        ex, ez, o = np.array((2 * L / FN, 0, 0)), np.array((0, 0, 2 * L / FN)), d[0]; G = np.stack([ex, ez, o], 1); V = self.M @ G
        F, cx, cy = self.lens; Hm = np.stack([F * V[0] + cx * V[2], -F * V[1] + cy * V[2], V[2]]); Hm = np.diag((1 / k, 1 / k, 1.)) @ Hm
        w, h = W // k, H // k; f = self.M[2]; hor = cy + F * (f[1] / max(1e-6, math.hypot(f[0], f[2]))) * 1.0      # horizon row
        y0 = int(np.clip(hor / k + 2, 0, h)); hh = h - y0
        if hh < 4:
            return
        Hm = np.array([[1, 0, 0], [0, 1, -y0], [0, 0, 1.]]) @ Hm
        g = cv2.warpPerspective(floor_art(tuple(self.floor), self.cells), Hm, (w, hh), flags=cv2.INTER_LINEAR)
        m = np.zeros((hh // 2, w // 2), np.uint8)
        for q, a in self.sh:
            hull = cv2.convexHull((q / (2 * k) - (0, y0 / 2)).astype(np.float32)); cv2.fillConvexPoly(m, np.round(hull * 8).clip(-2e5, 2e5).astype(np.int32), int(200 * a) if a < .99 else 200, cv2.LINE_AA, 3)
        n = max(3, int(R.unit * .004) | 1); m = cv2.resize(cv2.GaussianBlur(m, (n, n), 0), (w, hh)); m = 255 - m
        g = cv2.multiply(g, cv2.merge([m, m, m, m]), scale=self.lit / 255.); g = cv2.multiply(g, self._soft(w, h)[y0:], scale=1 / 255.)
        y1 = y0 * k; g = cv2.resize(g, (W, H - y1), interpolation=cv2.INTER_LINEAR); im[y1:] = cv2.add(im[y1:], g)

    def _soft(self, w, h):
        """The floor's light ends well inside the picture box, so the box never shows as a rectangle."""
        k = (w, h)
        if k not in SOFT:
            x0, y0, x1, y1 = self.R.safe; x, y = (np.arange(w) + .5) / w, (np.arange(h) + .5) / h
            mx = va((x - x0) / .16) * va((x1 - x) / .16); my = va((y1 - y) / (.17 if self.R.wide else .10)) * va((y - y0) / (.14 if self.R.wide else .07)); m = (np.outer(my, mx) * 255).astype(np.uint8); SOFT[k] = cv2.merge([m] * 4)
        return SOFT[k]

    @staticmethod
    def _warp(c, s, q, a):
        """A picture on a rectangle seen in perspective (q = its four corners on the screen: tl, tr, bl, br)."""
        w, h = s.get_width(), s.get_height(); lo = np.maximum(np.floor(q.min(0)) - 1, -64); hi = np.ceil(q.max(0)) + 2; W, H = np.minimum(hi - lo, 4096).astype(int)
        if W < 2 or H < 2:
            return
        s.flush(); im = np.frombuffer(s.get_data(), np.uint8).reshape(h, -1, 4)[:, :w]; M = cv2.getPerspectiveTransform(np.float32([(0, 0), (w, 0), (0, h), (w, h)]), np.float32(q - lo)); out = cv2.warpPerspective(im, M, (int(W), int(H)), flags=cv2.INTER_LINEAR)
        c.set_source_surface(cairo.ImageSurface.create_for_data(bytearray(out.tobytes()), cairo.FORMAT_ARGB32, int(W), int(H), int(W) * 4), *lo); c.paint_with_alpha(min(1., a))

    @staticmethod
    def _put(c, s, p0, p1, p2, a):
        w, h = s.get_width(), s.get_height(); c.save(); W = w
        c.transform(cairo.Matrix((p1[0] - p0[0]) / W, (p1[1] - p0[1]) / W, (p2[0] - p0[0]) / h, (p2[1] - p0[1]) / h, p0[0], p0[1]))
        c.set_source_surface(s, 0, 0); c.get_source().set_filter(cairo.FILTER_BILINEAR); c.rectangle(0, 0, W, h)
        if a < .99:
            c.clip(); c.paint_with_alpha(a)
        else:
            c.fill()
        c.restore()

    def _draw(self, c):
        F = self.faces; nf = sum(len(f[0]) for f in F); jobs = []
        if F:
            lay, zi, zf, ed, gr = (np.concatenate([f[i] for f in F]) for i in (2, 3, 4, 5, 6)); rgba = np.concatenate([f[1] for f in F]).tolist(); polys = [p for f in F for p in f[0].tolist()]
        else:
            lay = zi = zf = ed = gr = np.zeros(0)
        lay = np.concatenate([lay, [x[0] for x in self.cmd]]); zi = np.concatenate([zi, [x[1] for x in self.cmd]]); zf = np.concatenate([zf, [x[2] for x in self.cmd]])
        thin = 1.3 * self.k; c.set_line_join(cairo.LINE_JOIN_ROUND); c.set_line_cap(cairo.LINE_CAP_ROUND)
        for i in np.lexsort((zf, np.round(zi, 4), lay)).tolist():
            if i < nf:
                p = polys[i]; r, g, b, a = rgba[i]
                c.move_to(*p[0])
                for q in p[1:]:
                    c.line_to(*q)
                c.close_path()
                if gr[i]:
                    ys = [q[1] for q in p]; G = cairo.LinearGradient(0, min(ys), 0, max(ys) + 1); G.add_color_stop_rgba(0, min(1, r * 1.22), min(1, g * 1.22), min(1, b * 1.22), a); G.add_color_stop_rgba(1, r * .62, g * .62, b * .62, a); c.set_source(G)
                else:
                    c.set_source_rgba(r, g, b, a)
                if ed[i]:
                    c.fill_preserve(); e = ed[i]; c.set_line_width(thin * 1.6); c.set_source_rgba(min(1, r + e), min(1, g + e), min(1, b + e), a * .8); c.stroke()
                else:
                    c.fill()
                continue
            kind, d = self.cmd[i - nf][3:]
            if kind == "line":
                p, q, C, w, a = d; c.set_line_width(w); c.set_source_rgba(*C, a); c.move_to(*p); c.line_to(*q); c.stroke()
            elif kind in ("art", "warp"):
                name, aspect, q, a = d; h = max(np.hypot(*(q[2] - q[0])), np.hypot(*(q[1] - q[0])) / aspect); n = 48
                while n < h * .8 and n < 2048:
                    n *= 2
                self._warp(c, art(name, n, aspect), q, a) if kind == "warp" else self._put(c, art(name, n, aspect), q[0], q[1], q[2], a)
            elif kind == "call":
                d(c)
            else:
                q, r, colour, a = d
                if r > .5:
                    if kind == "glow":
                        c.set_operator(cairo.OPERATOR_ADD)
                    self._put(c, glow_dot(colour, kind == "ball"), q - r, q + (r, -r), q + (-r, r), a); c.set_operator(cairo.OPERATOR_OVER)

    def _edges(self, c):
        """The picture melts into the background before the edge of its box, so nothing ever runs under the badge, the source or the captions."""
        R = self.R; W, H = R.W, R.H; x0, y0, x1, y1 = R.safe[0] * W, R.safe[1] * H, R.safe[2] * W, R.safe[3] * H; m = .035 * R.unit
        for (ax, ay, bx, by), rect in (((0, y0, 0, y0 + m), (0, 0, W, y0 + m)), ((0, y1, 0, y1 - m), (0, y1 - m, W, H)), ((x0, 0, x0 + m, 0), (0, 0, x0 + m, H)), ((x1, 0, x1 - m, 0), (x1 - m, 0, W, H))):
            g = cairo.LinearGradient(ax, ay, bx, by); g.add_color_stop_rgba(0, 0, 0, 0, 1); g.add_color_stop_rgba(1, 0, 0, 0, 0)
            c.save(); c.rectangle(*rect[:2], rect[2] - rect[0] if rect[0] else rect[2], rect[3] - rect[1] if rect[1] else rect[3]); c.clip(); c.set_source_surface(R.bg, 0, 0); c.mask(g); c.restore()

    def done(self):
        """Tell the engine's fit check how far the solid things reach."""
        P = [e for e in self.ext if len(e)] if not self.free else []       # free: a travelling camera; what leaves the box melts away in _edges
        if P:
            P = np.concatenate(P); R = self.R; d = 4.
            for x, y in ((P[:, 0].min(), P[:, 1].min()), (P[:, 0].max(), P[:, 1].max())):
                R.bound(self.cam + self.M.T @ np.array([(x - R.cx - R.fit_dx) / R.f * d, -(y - R.cy - R.fit_dy) / R.f * d, d]), 0.)


# ---------------- camera
def shot(R, pts, yaw=0., pitch=.4, dist=14., target=(0, 0, 0), box=None, m=.012):
    """A camera from which the points pts exactly fill box (shares of the frame; the picture box if left out)."""
    x0, y0, x1, y1 = box or R.safe; x0, y0, x1, y1 = (x0 + m) * R.W, y0 * R.H + m * R.W, (x1 - m) * R.W, y1 * R.H - m * R.W
    keep = {k: getattr(R, k) for k in ("cam_pos", "R", "f", "cam_dist", "view_dir")}; R.set_camera(yaw=yaw, pitch=pitch, dist=dist, target=target); v = (np.asarray(pts, float) - R.cam_pos) @ R.R.T; q = np.stack([v[:, 0], -v[:, 1]], 1) / np.maximum(v[:, 2:], .3)
    lo, hi = q.min(0), q.max(0); f = min((x1 - x0) / (hi[0] - lo[0]), (y1 - y0) / (hi[1] - lo[1])); mid = (lo + hi) / 2
    R.__dict__.update(keep)
    return np.array([yaw, pitch, dist, *target, math.log(f), (x0 + x1) / 2 - R.cx - f * mid[0], (y0 + y1) / 2 - R.cy - f * mid[1]], float)


def use(R, s, zoom=1.):
    """Point the camera. Words already placed for this frame (by a scene part that is fading out) keep their place on the screen."""
    old = [(i, R.project(it[1])[0][0]) for i, it in enumerate(R.items) if it[0] == "label"]
    R.set_camera(yaw=s[0], pitch=s[1], dist=s[2], target=s[3:6]); R.f = math.exp(s[6]) * zoom; R.fit_dx, R.fit_dy = float(s[7]), float(s[8])
    for i, (x, y) in old:
        R.items[i] = ("label", _at_screen(R, x, y)) + R.items[i][2:]


def _at_screen(R, X, Y, d=4.):
    return R.cam_pos + R.R.T @ np.array([(X - R.cx - R.fit_dx) / R.f * d, -(Y - R.cy - R.fit_dy) / R.f * d, d])


def sway(t, dur, amp=.10, yaw=0.):
    """A slow camera swing that never stops."""
    return yaw + amp * math.sin(-1.1 + 2.2 * t / max(dur, 1))


def corners(x0, x1, y0, y1, z0, z1):
    return [(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]


# ---------------- words
def say(R, x, y, text, colour=WHITE, size=.034, a=1.):
    """A label at a fixed place of the frame (shares of width and height)."""
    if a > .02:
        R.label(_at_screen(R, x * R.W, y * R.H), text, tuple(colour), size, a)


def big(R, x, y, text, colour=WHITE, size=.08, a=1., weight="Black"):
    """Large words without a frame; x is a share of the frame's width (screen_text counts from the box's middle)."""
    if a > .02:
        R.screen_text(text, x + .5 - R.cx / R.W, y, size, tuple(colour), a, weight=weight, max_width=1.)


def note(R, text, a=1., x=None, y=None):
    """The honest small print of a picture, in the box's lower left corner."""
    wide = R.W > R.H; size = .024 if wide else .030; w = E.text_surface(text, int(R.unit * size * R.label_k), (.75, .85, .92)).get_width() / R.W
    say(R, x if x is not None else R.safe[0] + w / 2 + .004, y if y is not None else R.safe[3] - (.024 if wide else .013), text, (.75, .85, .92), size, a)


# ---------------- things
def machines(st, pos, state, s=1., yaw=0., a=1., strips=1, sh=True, layer=0, body=STEEL, lit=True, keep=True):
    """Computers. state: list of {art name: opacity} (drawn in order), one per machine."""
    pos = np.atleast_2d(np.asarray(pos, float)); K = len(pos); a = np.broadcast_to(np.asarray(a, float), (K,)); s = np.broadcast_to(np.asarray(s, float), (K,)); yaw = np.broadcast_to(np.asarray(yaw, float), (K,))
    st.add(MON, pos, [body, np.array(STEEL) * .75], s, yaw, a, sh=sh, layer=layer, keep=keep)
    glowc = {"ok": CY, "files": CY, "bad": RED, "lock": RED, "note": RED, "miss": AMB, "old": VIO}
    for i in range(K):
        if a[i] < .02:
            continue
        w = st.frame_of(pos[i], s[i], yaw[i]); mid = w((0, .74, 0)); q = w([(-.76, 1.43, .046), (.76, 1.43, .046), (-.76, .51, .046)])
        for n, (k, o) in enumerate(state[i].items()):
            st.decal("screen:" + k, q, a[i] * o, mid, 1 + n, layer, strips)
            if lit and k in glowc:
                st.pool(w((0, 0, .75)) * (1, 0, 1), 1.5 * s[i], glowc[k], .20 * a[i] * o * (1.6 if k in ("bad", "lock", "note") else 1))


def shield(st, p, s, colour=CY, a=1., yaw=0., front=0., tick=True, layer=0):
    z = float((np.asarray(p, float) - st.cam) @ st.M[2]) - front
    st.add(SHIELD, p, [colour, np.array(colour) * .6], s, yaw, a, sh=False, edge=.25, zkey=z, layer=layer)
    if tick:
        st.add(TICK, p, [WHITE], s, yaw, a, sh=False, zkey=z - .001, layer=layer)
    st.glow(p, s * 1.3, colour, .30 * a, front=front - .01, layer=layer)


def worm(st, p, r, a=1., t=0., tail=None, front=0., layer=0):
    """The infection: a red light with a tail (P: past places)."""
    if tail is not None and len(tail) > 1:
        n = len(tail) - 1
        for i in range(n):
            st.lines(tail[i], tail[i + 1], RED, r * 1.1 * (i + 1) / n, a * .7 * (i + 1) / n, front=front, layer=layer)
    st.glow(p, r * (4.2 + .6 * math.sin(t * 7)), RED, (.75 if r < .5 else .32) * a, front=front, layer=layer); st.ball(p, r, (1., .32, .36), a, front=front + .01, layer=layer)


def dust(st, t, x=9., y=5., z=6., n=34, colour=CY, seed=3):
    """Specks drifting in the light: keeps the room alive."""
    r = np.random.default_rng(seed).random((n, 4))
    for q in r:
        p = np.array(((q[0] * 2 - 1) * x + .25 * math.sin(t * .4 + q[3] * 9), (q[1] * y + t * .05 * (.5 + q[3])) % y, (q[2] * 2 - 1) * z)); st.glow(p, .05 + .05 * q[3], colour, .10 + .22 * q[3])


LAND = np.unpackbits(np.frombuffer(zlib.decompress(base64.b85decode(
    """c-q~Ty>App6u{qjoEs;;c%6zXEY?-pxJrm(d0d5m0)eYghLT8*XK0{_<do_Bcck)02uy)OOP4{1M1#aiNMV(%=P}<qvv;->8l=3F?&jvVGyA^g%>(%8az$T6Dm+KT#}`n<V?#RtChcGU9pziz3qu=#&QILPU;__YOBKM5pV`PLzyG@ePmK@-4BPYoYv6nHNTd@xR%t2If4=FUM)bPOC^h@^)a?VXBGfa?D6=|fYk`?;{^9M5H)<Wx8r}n3x75h%-Nugop8xcyW$s~)j|HA$kiPQ2_jKhp7WfJWnT1`dm#l{)0Ilncf?xY~zoQ*o1A3k@)YeSv!;NjyTBY9Rv<p;L608I2oK^~|rgrqHk7PT*A7;iI4YNBl7y2ov1besxunNQu1D(thZJ~ABS))#zwO_AXNmK>O9koh*Q(?Aq<ET~ZFGp{m<gSp3B5uc*1UZlKb(Y_WqqK8Q*UX3(j>;&yR4^VFb+jm>Pdq(U-1`>iIduy1KaN!$*3z7M%jNA?C&wXr8TEfSd@0b|e0LHkP5N`7+?^=YTdRSRr2ljeV&eR=wLm}D_BcA3MtiOQymj?JNjjw59ZokmBZ1x<YC@y}-$h5tjQ+Zx@&NgWu4~wj>S3^Vpr2?sh=yx?n1bSERS#~_;wj4=Y2+w#IM>d1S=HHtS)!*%%{f$gS(#1~J<)&<^?pX{Ez%^~gCGTE-SFOL9UKuIlG(?BXH>x<2*_(;EfakwVHbqVDIM0DJlKV=iZV)^RxX{p##D&1$dU&-`MEL1uapJ)M@&?jGrb*)Z7l8*LS9HyM>ox<psv!@Av(WJMi)aLqhx=dZ(KlK?C$OrwDz+!<nFbj)tqvlD>UTp?2yQk27kE7Uj11<FKO>Bc68&@MwAr&wbg{1qmm_+10}YA<~n1j?S66xs)O8Kzq1(fZKt4mMDxrVQ!+1U?{!xG#p^kxiM|NMb1sYfInXmd%m2-(h%}^BG%ZpW9HBjpE*(*1QOmZVjrS;v_ICyK%IHa?{Sw;4f2W~R)ZKF0hl{ZEY@~isrQ&%P%V-mO5T099I4*yO_uQDWg31x4&Cm;xWsTW1(Qbhq3}<*LO<76WB|E1G(<O;Yk{PtUteIT4wy^GlDY<lK+qV4AWO6B8OQS=3*1GSCWSM2Pn1%ackoYJ)#a_hTEy{|cH+^R{y8GE0+)8)KAdY^v8EP3TVLvSB7MGf2B4?>#;v;GnY{ut^!bKVy=#DT|kEj}2$QCMGeD4>r&lb2K5<il>2dwL)O#""")), np.uint8)).reshape(120, 240)      # land and sea, 1.5 degrees


# ================================================================== the scenes
@scene
def s_title(R, t, dur, p):
    """Rows of computers lock, one after another, under the title; then the update they were missing appears."""
    nx, nz = 9, 3; X, Z = np.meshgrid((np.arange(nx) - nx // 2) * 2.05, -np.arange(nz) * 2.6); P = np.stack([X.ravel(), 0 * X.ravel(), Z.ravel()], 1); P[:, 0] += np.where(np.round(-P[:, 2] / 2.6) == 1, 1.0, 0)
    use(R, shot(R, corners(-9.2, 9.2, 0, .4, .5, .5) + corners(-9.2, 9.7, 1.4, 1.5, -5.2, -5.2), sway(t, dur, .07), .40, 17, (0, .6, -2), (.06, .37, .94, .775)), 1 + .02 * t / dur)
    st = St(R, (.10, .25, .33), 20, 26, (0, -2), (15, 27, .6))
    c = .54 * dur; d = np.hypot(P[:, 0], (P[:, 2]) * 1.4); at = c + d * .21; at[nx // 2] = .35
    u = va((t - at) / .4); up = E.grow(t, .69 * dur, .7)
    machines(st, P, [{"files": 1 - x, "bad": x} for x in u])
    shield(st, (0, 2.0 + .06 * math.sin(2 * t), .4), .95 * up + .001, CY, up, .5 * math.sin(t), 2.)
    dust(st, t); st.done()
    size = min(.165, .84 * R.W / R.H * .118 / (E.text_surface(p["title"], 236, WHITE, "Black", False).get_width() / 2000)); big(R, .5, .272, p["title"], WHITE, size)
    R.screen_logo("quantum-wordmark.png", .5, .046, .042)


@scene
def s_outro(R, t, dur, p):
    """The channel mark stands over a calm network; its machines come back to cyan."""
    wide = p["format"] == "long"; n = 12 if wide else 9; k_ = np.linspace(-1, 1, n // 2); an = np.concatenate([1.62 + k_ * .85, -1.62 - k_ * .85]) if wide else np.linspace(1.75, 4.53, n); an = an + .03 * math.sin(.8 * t); rx, rz = (8.6, 3.9) if wide else (3.3, 3.6)
    P = np.stack([rx * np.sin(an), 0 * an, rz * np.cos(an)], 1)
    if wide:
        use(R, shot(R, corners(-9.4, 9.4, 0, .1, 2.6, 2.6) + corners(-8, 8, 1.4, 1.5, -3.0, -3.0), 0, .36, 17, (0, .6, 0), (.05, .36, .95, .77)))
    else:
        use(R, shot(R, corners(-4.1, 4.1, 0, .1, .9, .9) + corners(-3, 3, 1.4, 1.5, -3.2, -3.2), 0, .46, 15, (0, .6, 0), (.06, .39, .84, .60)))
    st = St(R, (.10, .27, .34), 13, 20, (0, 0), (13, 24, .55)); u = va((t - .4 - np.arange(n) * .10) / .5)
    machines(st, P, [{"bad": 1 - x, "ok": x} for x in u], .95, np.arctan2(P[:, 0], P[:, 2]) * .35)
    for i in range(n):
        st.lines((0, .05, 0), P[i] * .86 + (0, .05, 0), CY, .035, .55 * u[i])
        q = (t * .45 + i * .37) % 1; st.glow(P[i] * .86 * q + (0, .06, 0), .22, CY, .9 * u[i])
    st.add(DISC, (0, 0, 0), [DARK, CY], (1.5, 1.2, 1.5) if wide else (1.3, 1.2, 1.3)); st.pool((0, 0, 0), 3.6, CY, .55); st.glow((0, 1.4, 0), 3.4, CY, .16 + .04 * math.sin(t))
    dust(st, t); st.done(); a = E.grow(t, -.2, .5)
    if wide:
        R.screen_logo("quantum-mark-512.png", .5, .365 - .006 * math.sin(t), .36, a); R.screen_logo("quantum-wordmark.png", .5, .715, .088, a)
    else:
        R.screen_logo("quantum-mark-512.png", .5, .295 - .003 * math.sin(t), .38, a); R.screen_logo("quantum-wordmark.png", .5, .630, .070, a)


def sea(st, L, a):
    """The globe's dark body with light on its edge."""
    (x, y), z = st.pr((0, 0, 0)); r = st.R.f * L / math.sqrt(z * z - L * L); st.ext.append(np.array([(x - r, y - r), (x + r, y + r)]))

    def go(c):
        g = cairo.RadialGradient(x - r * .25, y - r * .3, 0, x, y, r)
        for q, v in ((0, (.035, .16, .23)), (.7, (.015, .075, .12)), (.93, (.03, .20, .27)), (1, (.14, .62, .70))):
            g.add_color_stop_rgba(q, *v, a)
        c.set_source(g); c.arc(x, y, r, 0, 7); c.fill()
    st.cmd.append((1, 0, 0, "call", go))


@lru_cache(1)
def _globe():
    n = 9000; i = np.arange(n) + .5; y = 1 - 2 * i / n; lon = (i * math.pi * (3 - math.sqrt(5)) * 1.0) % (2 * math.pi); la = np.arcsin(y)
    land = LAND[np.clip(((.5 - la / math.pi) * 120).astype(int), 0, 119), np.clip((lon / (2 * math.pi) * 240).astype(int), 0, 239)] > 0; lo = lon - math.pi
    P = np.stack([np.cos(la) * np.sin(lo), y, np.cos(la) * np.cos(lo)], 1)[land]; rng = np.random.default_rng(5); w = P[np.abs(P[:, 1]) < .85]
    hit = w[rng.choice(len(w), 150, replace=False)]; seed = np.array((-.05, .75, .65)); d = np.linalg.norm(hit - seed, axis=1); hit = hit[np.argsort(d + rng.random(150) * .5)]
    return P, hit


@scene
def s_outbreak(R, t, dur, p):
    """A globe on which red spreads (places invented), the two counts, then one computer whose files lock."""
    c = cu(p, 6, dur); b = E.grow(t, c[4] - .30, .55); g = 1 - E.grow(t, c[4] - .35, .40)
    if g > .01:
        k = .18 * (1 - ease((t - c[2] + 1.1) / 1.2)); use(R, shot(R, corners(-1.5, 1.5, -1.5, 1.5, 0, 0), 0, .10, 7, (0, 0, 0), (.09 + k, .185, .46 + k, .775)), 1 + .02 * t / dur)
        st = St(R, None); st.a = g; P, hit = _globe(); a = -.30 + .045 * t; M = E.rot_x(.35) @ E.rot_y(a); L = 1.5
        st.glow((0, 0, 0), 2.35, (.10, .50, .62), .85); sea(st, L, g)
        for la in range(-60, 61, 30):
            q = np.linspace(0, 2 * math.pi, 73); W = np.stack([math.cos(math.radians(la)) * np.sin(q), 0 * q + math.sin(math.radians(la)), math.cos(math.radians(la)) * np.cos(q)], 1) @ M.T * L * 1.002
            f = np.minimum(W[1:, 2], W[:-1, 2]) > .22; st.lines(W[:-1][f], W[1:][f], CY, .006, .28, 2, keep=False)
        for lo in range(0, 180, 30):
            q = np.linspace(0, 2 * math.pi, 73); r = math.radians(lo); W = np.stack([np.cos(q) * math.sin(r), np.sin(q), np.cos(q) * math.cos(r)], 1) @ M.T * L * 1.002
            f = np.minimum(W[1:, 2], W[:-1, 2]) > .22; st.lines(W[:-1][f], W[1:][f], CY, .006, .28, 2, keep=False)
        Q = P @ M.T; Q = Q[Q[:, 2] > .20]; xy, z = st.pr(Q * L); rad = R.f / z * .0165; sh = .35 + .65 * Q[:, 2]

        def dots(c_, xy=xy, rad=rad, sh=sh):
            for k in range(6):
                m = np.clip((sh * 6).astype(int), 0, 5) == k; c_.set_source_rgba(.36, .84, .88, g * (.25 + .13 * k))
                for (x, y), r in zip(xy[m].tolist(), rad[m].tolist()):
                    c_.new_sub_path(); c_.arc(x, y, r, 0, 6.3)
                c_.fill()
        st.cmd.append((3, 0, 0, "call", dots))
        k = np.arange(len(hit)); born = np.interp(k / len(hit), [0, .03, .45, 1], [.3, c[1], c[2], c[3] + .6]); H = hit @ M.T; u = va((t - born) / .35)
        for i in np.flatnonzero((u > .02) & (H[:, 2] > .16)):
            f = min(1., (H[i, 2] - .16) * 5); q = H[i] * L; st.glow(q * 1.01, .15 + .10 * (1 - u[i]) * 3, RED, .42 * f * u[i], 4); st.ball(q * (1 + .05 * u[i]), .030, (1., .36, .38), f * u[i], 5, keep=False)
            if i % 4 == 1:                    # a hop from a place already hit
                dd = np.linalg.norm(hit[:i] - hit[i], axis=1); j = int(np.argmin(dd + (dd < .35) * 9)); n = np.linspace(0, 1, 15)[:, None] * u[i]; A = H[j] * (1 - n) + H[i] * n; A = A / np.linalg.norm(A, axis=1)[:, None] * L * (1.02 + .22 * np.sin(math.pi * np.linspace(0, 1, 15) * 1.)[:, None])
                if A[:, 2].min() > .1:
                    st.path(A, RED, .012, .75 * f, 6, keep=False)
        st.done()
        big(R, .79, .225, "Friday 12 May 2017", AMB, .052, on(t, c[0]) * g, "Bold")
        for cue, n1, n2, y in ((c[2], "200,000+", "computers", .365), (c[3], "100+", "countries", .570)):
            q = on(t, cue, .35); big(R, .73, y, n1, RED, .135 * (.9 + .1 * q), q * g); big(R, .73, y + .100, n2, WHITE, .056, q * g, "Bold")
        note(R, "illustration: places are not exact", g, .79, .757)
    if b > .01:
        s1 = shot(R, corners(-6.6, 6.6, 0, 1.6, 0, 0), sway(t, dur, .10), .13, 9, (0, .8, 0), (.05, .23, .95, .775)); hero = shot(R, corners(-3.6, 3.6, -.05, 1.62, 0, 0), sway(t, dur, .10), .10, 7.5, (0, .8, 0), (.05, .20, .95, .775))
        if g > .01:
            st0 = R.raster[:]
        use(R, s1 + (hero - s1) * ease((t - c[4]) / 2.2)); st = St(R, (.10, .25, .33), 12, 20, (0, 0), (9.5, 17, .75), b); st.a = b
        if g > .01:
            R.raster = st0 + [st.paint]
        u = lambda i, d: ease((t - c[5] - 1.0 - d) / .35); X = [(-4.3, 0, -1.6, .95, .35), (4.3, 0, -1.6, .95, -.35), (-2.1, 0, -4.2, .9, .1), (2.1, 0, -4.2, .9, -.1), (-6.6, 0, -4.4, .9, .3), (6.6, 0, -4.4, .9, -.3)]
        machines(st, [x[:3] for x in X], [{"files": 1 - u(0, .5 + .28 * i), "bad": u(0, .5 + .28 * i)} for i in range(6)], [x[3] for x in X], [x[4] for x in X], 1., 4, keep=False)
        no = on(t, c[5], .35); u1 = ease((t - c[5] - 1.15) / .35); say(R, .185, .235, "health service, England", CY, .034, b * (1 - on(t, c[5] - .2, .3)))
        machines(st, [(0, 0, .6)], [{"files": 1, "note": no, "lock": u1}], 1.42, 0., 1., 14); st.glow((0, 1.2, -.6), 3.2, mix(CY, RED, no), .20)
        dust(st, t, 6, 4, 4); st.done()


@scene
def s_trusts(R, t, dur, p):
    """236 hospital blocks, one per trust; the counted groups light up. The order is only for counting: it is not a map."""
    wide = p["format"] == "long"; c = cu(p, 4 if wide else 3, dur); n = np.arange(236)
    if wide:
        col_, row = n // 10, n % 10; P = np.stack([(col_ - 11.5) * 1.12 + np.where(col_ >= 8, .9, 0) - .45, 0 * n, (4.5 - row) * 1.28], 1); order = col_ + row * .3; c0, c80, c34, c46 = c
    else:
        col_, row = n % 16, n // 16; P = np.stack([(col_ - 7.5) * 1.05, 0 * n, (7 - row) * 1.32 + np.where(row >= 5, -.9, 0)], 1); order = row * 1.6 + abs(col_ - 7.5) * .2; c0, c80, c34, c46 = c[0], c[1], c[2], 1e9
    lit = on(t, c80, .4) * (n < 80); red = va((t - c34 - (order - order.min()) * .02 + .08) / .35) * (n < 34); rest = on(t, c46, .4) * ((n >= 34) & (n < 80))
    up = va((t + .1 - order / order.max() * (c0 + .1 if wide else .8)) / .5)
    lift = .55 * lit + .35 * red
    base = np.where((n < 80)[:, None], mix(np.tile(STEEL, (236, 1)), AMB, lit), mix(np.tile(STEEL, (236, 1)), np.array(STEEL) * .62, lit.max())); body = mix(base, RED, red)
    win = mix(mix(np.tile(np.array(CY) * .9, (236, 1)), (1., .93, .70), lit), (1., .78, .78), red); win = mix(win, np.array(CY) * .45, (n >= 80) * lit.max())
    if wide:
        pts = corners(-14.0, 14.0, 0, 0, 6.3, 6.3) + corners(-13.6, 13.6, 1.0, 1.1, -5.8, -5.8); use(R, shot(R, pts, sway(t, dur, .06, -.05), .62, 30, (0, 0, 0), (.05, .355, .95, .785), .025))
    else:
        pts = corners(-8.4, 8.4, 0, 0, 10.0, 10.0) + corners(-8.2, 8.2, 1.0, 1.2, -11.2, -11.2); use(R, shot(R, pts, sway(t, dur, .05), .98, 34, (0, 0, 0), (.06, .272, .84, .652), .02))
    st = St(R, (.10, .25, .32), 22 if wide else 20, 30, (0, 0), (30, 48, .35) if wide else (32, 52, .4))
    H = np.stack([np.ones(236), np.maximum(up, .01), np.ones(236)], 1) * 1.12; G = P.copy(); G[:, 1] = lift * up
    st.add(HOSP, G, [body, win, WHITE], H, 0., np.minimum(1, up * 3))
    on_ = np.flatnonzero(lift > .02); q = P[on_].copy(); q[:, 1] = lift[on_] / 2; st.add(CUBE, P[on_], [body[on_] * .55], np.stack([np.full(len(on_), .98), lift[on_], np.full(len(on_), .86)], 1), sh=False)
    if len(on_):
        st.pool(P[:80].mean(0), 6.5, AMB, .32 * lit.max()); st.pool(P[:34].mean(0), 5., RED, .55 * red.max())
    dust(st, t, 12, 5, 8); st.done()
    a0 = on(t, c0)
    if wide:
        xc = lambda i: st.pr(P[i])[0][..., 0].mean() / R.W
        big(R, .775, .222, "236 NHS trusts", WHITE, .068, a0); big(R, .270, .222, "at least 80 affected", AMB, .068, on(t, c80))
        k = on(t, c34); say(R, .150, .302, "34 locked out", RED, .036, k); say(R, .420, .302, "46 disrupted, not infected", AMB, .033, on(t, c46))
        note(R, "one block = one trust; not a map", a0)
    else:
        big(R, .45, .222, "236 NHS trusts", WHITE, .076, a0 * (1 - on(t, c80 - .2, .3))); big(R, .45, .208, "at least 80 of 236", AMB, .070, on(t, c80)); big(R, .45, .249, "34 locked out", RED, .070, on(t, c34))
        note(R, "one block = one trust; not a map", a0)


@scene
def s_patients(R, t, dur, p):
    """Cancelled appointments as two beams of blocks (1,000 each, true to scale from 0); then five emergency departments turn ambulances away."""
    c = cu(p, 3, dur); g = 1 - E.grow(t, c[2] - .30, .35); e = E.grow(t, c[2] - .12, .40)
    if g > .01:
        use(R, shot(R, corners(-10.2, 10.6, 0, 0, 3.6, 3.6) + corners(-9.9, 10.4, 1.9, 1.95, -3.2, -3.2), sway(t, dur, .05, -.06), .42, 80, (0, 0, 0), (.05, .30, .95, .765)))
        st = St(R, (.10, .25, .33), 17, 34, lit=g); st.a = g; x0 = -9.9
        for z, total, colour, cue in ((1.75, 6.912, CY, c[0]), (-1.75, 19.494, AMB, c[1])):
            m = int(math.ceil(total)); L = np.minimum(1, total - np.arange(m)); u = va((t - cue + .08 - np.arange(m) * .035) / .30); X = x0 + np.arange(m) + L / 2
            st.lines((x0, .02, z - 1), (x0 + total, .02, z - 1), colour, .03, .5 * E.grow(t, .8)); st.lines((x0, .02, z + 1), (x0 + total, .02, z + 1), colour, .03, .5 * E.grow(t, .8)); st.lines((x0 + total, .02, z - 1), (x0 + total, .02, z + 1), colour, .03, .5 * E.grow(t, .8))
            st.add(CUBE, np.stack([X, 0 * X, 0 * X + z], 1), [colour], np.stack([L * .93, 1.9 * u + .001, np.full(m, 1.9)], 1), 0., u, edge=.22)
            st.pool((x0 + total / 2, 0, z + .8), 5 if total < 10 else 9, colour, .28 * u.max())
        k = np.arange(26); pu = 1 - va((t - c[0] + .15 + .0 * k) / .30); q = np.stack([x0 + .6 + (k % 13) * 1.55, 0 * k, np.where(k < 13, 1.9, -1.4)], 1); bob = .05 * np.abs(np.sin(2.2 * t + k * 1.7)); q[:, 2] += bob
        st.add(PAWN, q, [mix(WHITE, CY, (k * 7 % 5) / 6.)], 1.9 * np.maximum(pu, .01), 0., pu)
        for i in k:
            st.ball(q[i] + (0, 1.9 * .90 * pu[i], 0), .30 * pu[i], mix(WHITE, CY, (i * 7 % 5) / 6.), pu[i], front=.2)
        dust(st, t, 10, 4, 5); st.done()
        say(R, .565, .655, "6,912 recorded", CY, .044, on(t, c[0]) * g); say(R, .70, .262, "about 19,500 estimated in all", AMB, .044, on(t, c[1]) * g); say(R, .245, .262, "cancelled appointments", WHITE, .036, on(t, c[0]) * g)
        note(R, "1 block = 1,000 appointments, to scale", on(t, c[0]) * g)
    if e > .01:
        use(R, shot(R, corners(-10.9, 10.6, 0, 0, 5.4, 5.4) + corners(-10.4, 10.6, 2.0, 2.1, -5.6, -5.6), sway(t - c[2] + 3, 7, .07), .58, 25, (0, 0, 0), (.05, .275, .95, .775)))
        prev = R.raster[:] if g > .01 else []; st = St(R, (.10, .24, .32), 19, 30, (0, 0), (27, 40, .35), e); st.a = e; R.raster = prev + [st.paint]; T = t - c[2]
        A = np.array([(-9.5 + 4.2 * i, 0, .3) for i in range(5)]); B = np.array([(-7.4 + 4.2 * i, 0, -5.) for i in range(5)])
        st.add(HOSP, A, [(.60, .33, .36), (1., .55, .55), WHITE], 2.8, 0., edge=.12); st.add(HOSP, B, [STEEL, np.array(CY), WHITE], 2.4, 0.)
        for q in A:
            st.decal("sign:EMERGENCY|r", [q + (-1.28, 1.86, .80), q + (.52, 1.86, .80), q + (-1.28, 1.43, .80)], 1., q + HOSP.mid * 2.8, 9)
            for s0 in range(6):                    # barrier
                st.add(CUBE, q + (-1.05 + .36 * s0, .34, 1.35), [RED if s0 % 2 == 0 else WHITE], (.36, .17, .10), 0, 1.)
            st.add(CUBE, [q + (-1.2, 0, 1.35), q + (.93, 0, 1.35)], [STEEL], (.12, .62, .14)); st.pool(q + (0, 0, 1.8), 1.7, RED, .5)
        st.pool((0, 0, -4), 9, CY, .25)
        for i in range(5):
            x = A[i, 0]; gx = x + 2.1; s_ = np.array([(x - .2, 4.1), (x - .2, 3.6), (x - .2, 3.0), (x + .55 * np.sign(gx - x), 2.35), (gx, 2.1), (gx, .6), (gx, -1.6), (gx, -3.2)])
            w = np.linspace(0, 1, len(s_)); F = np.linspace(0, 1, 60); PX = np.stack([np.interp(F, w, s_[:, 0]), np.interp(F, w, s_[:, 1])], 1)
            for _ in range(3):
                PX[1:-1] = (PX[:-2] + PX[1:-1] * 2 + PX[2:]) / 4
            f = float(np.interp(T - .12 * i, [-.5, .75, 1.15, 3.4], [.02, .34, .37, .98])); j = f * 59; a_ = PX[int(j)] + (PX[min(59, int(j) + 1)] - PX[int(j)]) * (j % 1); d = PX[min(59, int(j) + 2)] - PX[max(0, int(j) - 1)]
            st.path(np.stack([PX[:, 0], 0 * F + .03, PX[:, 1]], 1)[int(j):], CY, .05, .7, dash=2, front=-3); st.add(CAR, (a_[0], .0, a_[1]), [WHITE, AMB, (.35, .75, 1.), (.06, .09, .13)], 1.05, math.atan2(-d[1], d[0]), 1., edge=.1)
            st.glow((a_[0], .95, a_[1]), .55, (.35, .7, 1.), .9 * abs(math.sin(5 * t + i)))
        dust(st, t, 10, 4, 5); st.done()
        say(R, .28, .222, "5 emergency departments", RED, .040, on(t, c[2] + .18, .35)); say(R, .735, .222, "patients sent elsewhere", CY, .040, E.grow(t, c[2] + 1.1, .4))


def _gate(st, p, across, w, h, colour, a=1., lit=1.):
    """An arch over the road. across = unit vector over the road."""
    p, across = np.asarray(p, float), np.asarray(across, float); yaw = math.atan2(-across[2], across[0])
    for s in (-1, 1):
        st.add(POST, p + across * s * w / 2, [mix(DARK, colour, .30 + .35 * lit)], (.55, h, .55), yaw, a, edge=.2)
        st.lines(p + across * s * (w / 2 - .30) + (0, .2, 0), p + across * s * (w / 2 - .30) + (0, h - .1, 0), mix(colour, WHITE, .35), .12, a * lit, front=.3)
    st.add(POST, p + (0, h, 0), [mix(DARK, colour, .35 + .45 * lit)], (w + .55, .75, .6), yaw, a, edge=.2)
    st.glow(p + (0, h * .55, 0), h * 1.15, colour, .34 * a * lit); st.pool(p, w * 1.1, colour, .6 * a * lit)


@scene
def s_runway(R, t, dur, p):
    """One tile per day: tile 0 = 14 March, tile 59 = 12 May 2017. The two alerts are only known by month, so each spans its month."""
    wide = p["format"] == "long"; d = np.arange(60)
    if wide:
        c = cu(p, 5, dur); ph = float(np.interp(t, [0, c[0], c[1] - .1, c[1] + 1.2, c[2], c[3], c[4] - .1], [59, 59, 0, 0, 9, 22, 59])); red = max(1 - on(t, c[0], .5), on(t, c[4], .35)); a14 = on(t, c[1] - .1, .4); by = 1.
        pos = lambda q: np.stack([np.asarray(q, float) - 29.5, 0 * np.asarray(q, float), 0 * np.asarray(q, float)], -1); acr = np.array((0., 0., 1.)); w, h = 7.4, 7.2; hb = 4.4
        allp = corners(-31.5, 32.5, 0, 0, 5.6, 5.6) + corners(-30, 30, 8.2, 8.2, -3.9, -3.9)
        A = shot(R, allp, sway(t, dur, .05, -.14), .46, 80, (0, 1.5, 0), (.05, .335, .95, .785))
        x = -29.5 + float(np.interp(t, [c[1], c[2], c[3], c[4]], [0, 5, 18, 40])); B = shot(R, corners(x - 5.5, x + 18., 0, 7.4, -3.8, 3.8), sway(t, dur, .06, -.46), .34, 38, (x + 6, 1.5, 0), (.05, .245, .95, .785))
        k = ease((t - c[0] - .1) / 1.25) * (1 - ease((t - c[3] - 1.7) / 2.6)); use(R, A + (B - A) * k); st = St(R, (.085, .21, .28), 40, 40, (float(-29.5 + ph) * k, 0), (60, 110, .35))
    else:
        c = cu(p, 4, dur); ph = float(np.interp(t, [0, c[0], c[1], c[1] + 1.0, c[2] - .1], [59, 59, 0, 2, 59])); red = max(1 - on(t, c[1] - 1.4, .8), on(t, c[2], .35)); a14 = on(t, c[1], .4); by = 1 - ease((t - c[2] + 2.05) / .7)
        pos = lambda q: np.stack([0 * np.asarray(q, float), 0 * np.asarray(q, float), 29.5 - np.asarray(q, float)], -1); acr = np.array((1., 0., 0.)); w, h = 10.5, 8.6; hb = 0; zz = -29.5
        A = shot(R, corners(-5.6, 5.6, 0, 0, 30.5, 30.5) + corners(-5.2, 5.2, 0, 9.4, -29.5, -29.5), sway(t, dur, .08, -.66), .80, 66, (0, 0, 0), (.06, .29, .84, .672))
        B = shot(R, corners(-6.2, 6.2, 0, 0, 32, 32) + corners(-5.9, 5.9, 9.6, 9.6, 28.6, 28.6), sway(t, dur, .08, -.22), .17, 40, (0, 2, 22), (.09, .262, .81, .660))
        D = shot(R, corners(-6.2, 6.2, 0, 0, zz + 6, zz + 6) + corners(-5.9, 5.9, 9.6, 9.6, zz, zz), sway(t, dur, .08, -.18), .24, 38, (0, 2, zz + 4), (.07, .262, .83, .67))
        k1 = ease((t - c[1] + 1.3) / 1.5); k2 = ease((t - c[2] + 2.4) / 2.6); use(R, A + (B - A) * k1 + (D - B) * k2); st = St(R, (.085, .21, .28), 44, 44, (0, 0), (50, 100, .4))
    st.free = True; mon = np.where(d < 18, 0, np.where(d < 48, 1, 2)); lit = np.clip(ph - d + 1, 0, 1); base = np.array([(.15, .42, .50), (.13, .30, .46), (.22, .28, .42)])[mon]
    col_ = mix(base * .75, np.array([CY, (.20, .62, .98), (.62, .52, .98)])[mon] * np.array(.82), lit); head = np.clip(1 - abs(ph - d), 0, 1); col_ = mix(col_, WHITE, head * .75)
    col_[59] = mix(col_[59], RED, red)
    st.add(CUBE, pos(d), [col_], np.array((.90, .32, w - .7)) if wide else np.array((w - .9, .32, .90)), edge=.18)
    if wide:
        for q, nme in ((8.5, "MARCH"), (32.5, "APRIL"), (53.5, "MAY")):       # month names painted beside the road
            m = pos(q); st.decal(f"word:{nme}|w", [m + (-3.6, .02, 3.8), m + (3.6, .02, 3.8), m + (-3.6, .02, 5.6)], .85 * (1 - on(t, c[2] - .5, .5) + on(t, c[3] + 2.6, .6) if nme == "MARCH" else 1.), flat=True)
    _gate(st, pos(0), acr, w, h, CY, by, .25 + .75 * a14)       # by: gone before the camera flies through it
    hot = red * (.85 + .15 * math.sin(6 * t)); _gate(st, pos(59), acr, w, h, mix(GREY, RED, max(red, .35)), 1., .15 + .85 * hot)
    if a14 * by > .01:
        shield(st, pos(0) + (0, h * .45, 0), (3.0 if wide else 4.0) * (.6 + .4 * back(a14)), CY, a14 * by, .25 * math.sin(t), .8)
    if wide:
        for lo, hi, cue, name in ((-.4, 17.4, c[2], "March: alert"), (18.8, 47.4, c[3], "April: alert")):
            b = on(t, cue, .4)
            if b > .01:                       # a banner over the whole month, not on a day
                y = hb - .5 + .5 * b; P0, P1 = pos(lo), pos(hi)
                for q in (P0, P1):
                    st.lines(q + (0, .2, -3.3), q + (0, y, -3.3), AMB, .14, b)
                st.add(box((0, 0, 0), (1, 1, 1)), (P0 + P1) / 2 + (0, y + .1, -3.3), [AMB], ((hi - lo) * b, 1.0, .16), 0., .92 * b, edge=.2, sh=False)
                mid = P0 * .45 + P1 * .55 if name[0] == "M" else (P0 + P1) / 2; q = st.pr(mid + (0, y + 1.9, -3.3))[0]; say(R, float(np.clip(q[0] / R.W, .17, .83)), q[1] / R.H, name, AMB, .040, b)
        q = st.pr(pos(0) + (0, h + 2.0, 0))[0] / (R.W, R.H); say(R, float(np.clip(q[0], .22, .8)), max(.215, q[1] - .088), "14 March: update released", CY, .040, a14 * ease(q[0] / .06))
        q = st.pr(pos(59) + (0, h + 2.2, 0))[0] / (R.W, R.H); say(R, float(np.clip(q[0], .2, .835)), q[1] - .044, "12 May: attack", RED, .040, ease((1.02 - q[0]) / .06) * red)
        big(R, .58, .228, "59 days", WHITE, .085, max(1 - on(t, c[1] - .7, .3), on(t, c[3] + 3.4, .5)))
        note(R, "1 tile = 1 day; alerts known by month only", on(t, c[2]), .782)
    else:
        big(R, .45, .232, "59 DAYS", WHITE, .165, 1 - on(t, c[1] - .45, .3)); say(R, .45, .222, "14 March: update released", CY, .050, a14 * (1 - on(t, c[2] - 1.5, .3))); say(R, .45, .222, "12 May 2017: attack", RED, .056, on(t, c[2]))
        note(R, "1 tile = 1 day", 1 - on(t, c[2], .3)); u = (t - c[3] + .1) / 1.1; q = np.linspace(max(0, u - .22), max(0, u), 9)
        if u > 0:                             # the attack comes through the gate towards us
            P = lambda q: np.stack([1.6 * np.sin(q * 5), 3.6 + 1.0 * np.sin(q * 7), zz - 8 + 26 * np.minimum(q, 1.1)], -1)
            for off in ((0, 0), (-2.8, .8), (2.8, -.9), (-1.5, 2.4), (1.7, 2.1)):
                T = P(q - .05 * abs(off[0])) + (off[0], off[1], 0); worm(st, T[-1], .55 if off[0] else 1.0, min(1, u * 4), t, T, 5)
    dust(st, t, 28 if wide else 8, 7, 5 if wide else 28, 40); st.done()


def _hops(P, first, skip, t0, step):
    """Order in which a red pulse copies itself over the open machines: each time to the open machine nearest to a locked one."""
    at = {first: t0}; link = []; todo = [i for i in range(len(P)) if i != first and i not in skip]; n = 0
    while todo:
        _, i, j = min(((np.linalg.norm(P[i] - P[j]) + .35 * (at[j] - t0) / step, i, j) for i in todo for j in at), key=lambda x: x[0]); todo.remove(i)
        at[i] = max(at[j] + step, t0 + step * (.55 * n + 1)); link.append((j, i)); n += 1
    return at, link


@scene
def s_way_in(R, t, dur, p):
    """An email is considered and ruled out; an open file-sharing door lets one red pulse in, which copies itself past the patched machines."""
    wide = p["format"] == "long"
    if wide:
        c0, c1, c2, c3, c4 = cu(p, 5, dur); cross = c0 + .36 * (c1 - c0)
        P = np.array([(2.5 + 2.65 * i + (.5 if j == 1 else 0), 0, -3.1 + 3.1 * j) for j in range(3) for i in range(4)]); face = -.45; first = 4; skip = {1, 6, 8, 11}
        use(R, shot(R, corners(-5.4, 12.2, 0, 0, 4.4, 4.4) + corners(-4.6, 11.8, 2.2, 2.3, -4.2, -4.2), sway(t, dur, .06, -.40), .46, 24, (2.5, .5, 0), (.05, .27, .95, .785)))
        wa, wb, door = np.array((0, 0, -4.6)), np.array((0, 0, 4.6)), np.array((0, 0, .3)); along = np.array((0, 0, 1.)); outside = np.array((-1., 0, 0))
    else:
        c0, c1, c2, c4 = cu(p, 4, dur); c3 = c2 + .65 * (c4 - c2); cross = c0
        P = np.array([(-3.3 + 2.2 * i, 0, 1.3 + 2.6 * j) for j in range(3) for i in range(4)]); face = 0.; first = 1; skip = {0, 3, 6, 9}
        use(R, shot(R, corners(-4.5, 4.5, 0, 0, 7.4, 7.4) + corners(-4.3, 4.3, 1, 1.2, -5.4, -5.4), sway(t, dur, .05), .66, 25, (0, .5, 1), (.06, .24, .84, .655)))
        wa, wb, door = np.array((-4.6, 0, -1.2)), np.array((4.6, 0, -1.2)), np.array((-1.1, 0, -1.2)); along = np.array((1., 0, 0)); outside = np.array((0, 0, -1.))
    st = St(R, (.095, .24, .31), 17, 28, (2 if wide else 0, 0), (25, 42, .4)); env = 1 - E.grow(t, c1 - .55, .5); H = 2.2 if wide else 1.9; hw = 1.05 if wide else .95
    # the wall, course after course, with a door
    yaw = math.atan2(-along[2], along[0]); span = np.linalg.norm(wb - wa); du = float((door - wa) @ along); n = 14; bw = span / n; sel = on(t, c1, .4); opn = on(t, c1 + .15 if wide else c1, .6)
    for y in range(4):
        x = (np.arange(n + (y % 2)) + (.5 if y % 2 == 0 else 0)) * bw; x = x[(x > .1) & (x < span - .1) & (np.abs(x - du) > hw + bw * .42)]
        st.add(box((0, 0, 0), (1, 1, 1)), wa + along * x[:, None] + (0, H / 8 + y * H / 4, 0), [(.36, .50, .64)], (bw * .95, H / 4 * .92, .5), yaw, 1., edge=.10)
    dc = mix(CY, RED, on(t, c2)); A, B, T = door - along * hw, door + along * hw, np.array((0, H + .1, 0)); st.lines([A, B, A + T], [A + T, B + T, B + T], dc, .16, .3 + .7 * sel, front=.3)
    ang = opn * 1.75; hs = (A, along) if wide else (B, -along); dirn = hs[1] * math.cos(ang) + outside * math.sin(ang); st.add(box((.5, .5, 0), (1, 1, .12)), hs[0], [mix(STEEL, CY, .35 + .3 * sel)], (hw * 1.9, H * .97, 1), math.atan2(-dirn[2], dirn[0]), 1., edge=.25)
    st.pool(door + outside * .8, 2.6, dc, .7 * sel); st.glow(door + (0, 1, 0), 2.4, dc, (.22 if wide else .10) * sel)
    # machines
    at, link = _hops(P, first, skip, c4 - .15, .42 if wide else .36); u = np.array([ease((t - at.get(i, 1e9)) / .3) for i in range(len(P))])
    machines(st, P, [{"ok": 1.} if i in skip else {"miss": 1 - u[i], "bad": u[i]} for i in range(len(P))], 1.32 if wide else .95, face)
    for i in skip:
        k = on(t, c1 + .1 * i, .5) if wide else on(t, .4 + .04 * i); w = st.frame_of(P[i], 1.32 if wide else .95, face); shield(st, w((-.42, .74, .12)), (.62 if wide else .46) * k + .01, CY, k, face, .6)
    # the worm: outside, through the door, then copies
    k0 = E.grow(t, c2 - .1, .5); far = door + outside * (4.6 if wide else 3.4); path = np.array([far + along * (-2.2) + (0, 1.3, 0), far + (0, 1.0, 0), door + outside * 1.6 + (0, .95, 0), door + (0, .9, 0), P[first] + (0, 1.0, .5)])
    f = float(np.interp(t, [c2 - .1, c2 + .5, c3 - .1, c3 + .6, c4 - .15], [0, .28, .42, .72, 1.])); F = np.linspace(0, 1, 41); W = np.linspace(0, 1, 5); Q = np.stack([np.interp(F, W, path[:, i]) for i in range(3)], 1)
    for _ in range(12):
        Q[1:-1] = (Q[:-2] + 2 * Q[1:-1] + Q[2:]) / 4
    j = min(39, int(f * 40)); hd = Q[j] + (Q[j + 1] - Q[j]) * (f * 40 - j); wob = np.array((0, .10 * math.sin(5 * t), 0)); gone = ease((t - at[first]) / .3)
    if k0 > 0 and gone < 1:
        worm(st, hd + wob, .30, k0 * (1 - gone), t, np.concatenate([Q[max(0, j - 7): j + 1], hd[None]]) + wob, 1.)
    for a, b in link:
        v = (t - at[b] + .42) / .42
        if v > 0:
            A, B = P[a] + (0, 1.0, .1), P[b] + (0, 1.0, .1); q = np.linspace(0, min(1, v), 12)[:, None]; C = A * (1 - q) + B * q; C[:, 1] += .9 * np.sin(math.pi * q[:, 0]); st.path(C, RED, .05, .85, front=1.2)
            if v < 1.5:
                worm(st, C[-1], .17, min(1, (1.5 - v) * 2), t, front=1.5)
    # the email
    if env > .01:
        z = back((t + .25) / .7) if wide else 1.; q = (np.array((-3.0, 1.9, 1.6)) if wide else np.array((.0, 2.0, 4.6))) + (0, .10 * math.sin(1.7 * t), 0); s_ = (2.5 if wide else 2.3) * z * (.8 + .2 * env); yw = -.1 if wide else .12 * math.sin(t)
        st.add(ENV, q, [(.80, .87, .94)], s_, yw, env, edge=.2, layer=3); w = st.frame_of(q, s_, yw); st.decal("env:", [w((-.84, .54, .06)), w((.84, .54, .06)), w((-.84, -.54, .06))], env, q, 1, 3); st.glow(q, 2.6, (.6, .8, 1.), .20 * env, 2)
        x = on(t, cross, .3) * env
        if x > .01:
            st.add(XBAR, w((0, 0, .16)), [(.95, .42, .44)], s_ * 1.05 * (1.5 - .5 * min(1, x)), yw, .62 * x, layer=4, sh=False)      # see-through: ruled unlikely, not impossible
    dust(st, t, 9, 4, 6); st.done(); a = on(t, c1); o = on(t, c2); word = "likely: file sharing" if o < .5 else "likely: file sharing, open to the internet"
    if wide:
        say(R, .22, .222, "email? suspected at first", WHITE, .038, on(t, c0) * env); w = E.text_surface(word, int(R.unit * .038 * R.label_k), tuple(mix(CY, RED, o))).get_width() / R.W; say(R, R.safe[0] + w / 2, .222, word, mix(CY, RED, o), .038, a); say(R, .77, .757, "patched machines are skipped", CY, .036, on(t, c4 + 1.0))
    else:
        say(R, .45, .222, "probably not email", AMB, .048, on(t, c0) * env); n = on(t, c4 + .8); say(R, .45, .205, "likely: file sharing", mix(CY, RED, o), .044, a); say(R, .45, .254, "open to the internet", RED, .042, o * (1 - on(t, c4 + .5, .28))); say(R, .45, .254, "patched machines are skipped", CY, .040, n)
    note(R, "simplified: not a real network", a)


BRICK = box((0, 0, 0), (1, 1, 1))


@scene
def s_unpatched(R, t, dur, p):
    """Windows 7 machines whose update hovers but never lands; beside them a few Windows XP machines for which there was no public fix yet."""
    c = cu(p, 6, dur); A = np.array([(-9.6 + 2.35 * i + .55 * j, 0, 2.7 - 2.75 * j) for j in range(3) for i in range(6)]); B = np.array([(6.7 + 2.35 * i + .55 * j, 0, 1.6 - 2.75 * j) for j in range(2) for i in range(2)])
    use(R, shot(R, corners(-10.8, 11.3, 0, 0, 4.2, 4.2) + corners(-9.2, 11.0, 3.6, 3.7, -3.2, -3.2), sway(t, dur, .07, .20), .40, 27, (0, .8, 0), (.05, .335, .95, .785)))
    st = St(R, (.095, .22, .30), 19, 30, (0, 0), (28, 44, .35)); m = on(t, c[1], .5); xp = on(t, c[5], .4)
    machines(st, A, [{"off": 1, "miss": on(t, c[1] + .05 * i, .4)} for i in range(len(A))], 1.28, .12); machines(st, B, [{"off": 1, "old": m}] * 4, 1.28 + .10 * xp, .12)
    st.add(BRICK, (8.15, .0, .1), [mix(DARK, VIO, .25 + .35 * xp)], (5.2, .10, 5.6), 0., m, sh=False, layer=-1); st.pool((8.1, 0, 3.4), 3.5, VIO, .6 * xp)
    # the update: one large shield first, then one parcel for every Windows 7 machine
    s0 = on(t, c[0], .4) * (1 - ease((t - c[3] + .55) / .5))
    if s0 > .01:
        shield(st, (-3.4, 3.6 + .10 * math.sin(1.6 * t), 1.5), 2.3 * s0, CY, s0, .35 * math.sin(.8 * t), 6)
    late = on(t, c[4], .4)
    for i, q in enumerate(A):
        u = ease((t - c[3] + .15 - .025 * i) / .45)
        if u > .01:
            dip = math.exp(-((t - c[4] - .30) / .28) ** 2) * .42; y = 5.2 - 2.75 * u - dip + .30 * late + .06 * math.sin(2 * t + i); w = q + (0, y, 0); colour = mix(CY, GREY, .55 * late)
            st.add(BRICK, w, [colour], .72, .12 + .25 * math.sin(.7 * t + i), u, edge=.25, sh=False); f = st.frame_of(w, .72, .12 + .25 * math.sin(.7 * t + i))
            st.add(SHIELD, f((0, .02, .52)), [WHITE, WHITE], .40, .12, u, sh=False, zkey=float((w - st.cam) @ st.M[2]) - .01)
            if late > .05:                    # never reaches the machine
                st.lines([w + (0, -.45 - .28 * k, 0) for k in range(3)], [w + (0, -.58 - .28 * k, 0) for k in range(3)], AMB, .05, late * .9)
    dust(st, t, 10, 5, 5); st.done()
    say(R, .265, .208, "Windows 7: supported, update missing" if t >= c[2] - .1 else "first control: patching", AMB if t >= c[2] - .1 else CY, .032, on(t, c[2]) if t >= c[2] - .1 else on(t, c[0]))
    k = on(t, c[3]); say(R, .265, .290, "update ready, not installed" if late > .3 else "update ready", mix(CY, AMB, late), .032, k)
    say(R, .755, .205, "Windows XP: public fix came", VIO, .032, xp); say(R, .755, .290, "after the attack began", VIO, .032, xp)
    note(R, "illustration: shares are not exact", m)


@scene
def s_edge(R, t, dur, p):
    """A walled network. With its gates shut the red pulses stay outside, although half of the machines inside are still unpatched."""
    c = cu(p, 5, dur); n = 44; an = np.arange(n) / n * 2 * math.pi; rx, rz = 7.4, 3.9; W = np.stack([rx * np.sin(an), 0 * an, rz * np.cos(an)], 1)
    use(R, shot(R, corners(-10.4, 10.4, 0, 0, 4.9, 4.9) + corners(-9.0, 9.0, 1.5, 1.5, -4.6, -4.6), sway(t, dur, .09), .60, 26, (0, .4, 0), (.05, .325, .95, .785)))
    st = St(R, (.09, .23, .31), 18, 30, (0, 0), (27, 42, .35)); shut = on(t, c[1], .55); hit = on(t, c[2], .4); e0 = on(t, c[0], .5)
    nx = np.gradient(np.concatenate([W, W, W]), axis=0)[n:2 * n]; yaw = np.arctan2(-nx[:, 2], nx[:, 0]); L = np.linalg.norm(nx, axis=1) * .97; gate = np.isin(np.arange(n), (0, 1, n - 1, 11, 12, 32, 33)); H = 1.2
    pulse = .10 * math.sin(3 * t); wall = mix((.33, .45, .58), CY, .25 * e0 + .25 * hit + pulse * hit)
    st.add(BRICK, W[~gate] + (0, H / 2, 0), [wall], np.stack([L[~gate], 0 * L[~gate] + H, 0 * L[~gate] + .42], 1), yaw[~gate], 1., edge=.12)
    st.add(BRICK, W[gate] + (0, H * .5 * shut - H * .5 * (1 - shut) + .02, 0), [mix(STEEL, GRN, .55 * shut)], np.stack([L[gate], 0 * L[gate] + H * max(shut, .02), 0 * L[gate] + .5], 1), yaw[gate], 1., edge=.25)
    top = W * 1.0 + (0, H + .05, 0); k = np.arange(n); draw = ~gate if shut < .9 else np.ones(n, bool); T1 = top + nx * .48; T0 = top - nx * .48
    st.lines(T0[draw], T1[draw], mix(CY, WHITE, .3), .07, .25 + .55 * e0, front=.05)
    for i in np.flatnonzero(gate):
        st.pool(W[i] * 1.12 * (1, 0, 1), 1.6, mix(RED, CY, shut), .32)
    P = np.array([(x, 0, z) for z, xs in ((-1.75, (-3.9, -1.8, 1.8, 3.9)), (.35, (-4.9, -2.9, 2.9, 4.9)), (2.1, (-3.3, 3.3))) for x in xs]); ok = P[:, 0] < 0; lab = on(t, c[3])
    machines(st, P, [{"ok": 1.} if k else {"miss": 1.} for k in ok], 1.12 + .08 * lab, 0.)
    if lab > .01:
        st.pool((-3.4, 0, .4), 3.6, CY, .30 * lab); st.pool((3.4, 0, .4), 3.6, AMB, .30 * lab)
    r = np.random.default_rng(4).random((20, 3))
    for i in range(20):                       # the pulses: drawn to the gates while they are open, thrown back once shut, never inside
        a = r[i, 0] * 2 * math.pi + .12 * t * (1 if i % 2 else -1); g_ = (0., 1.57, -1.57)[i % 3]; open_ = 1 - shut; a = a + (math.atan2(math.sin(g_ - a), math.cos(g_ - a))) * .72 * open_
        b = abs(math.sin(1.9 * t + 6 * r[i, 1])); rad = 1.16 + (.10 + .16 * r[i, 2]) * b + .03 * open_ + .06 * hit; q = np.array((rx * rad * math.sin(a), .55 + .5 * b, rz * rad * 1.05 * math.cos(a)))
        e = np.linspace(1, 0, 6); T = np.stack([rx * (rad + .16 * e) * np.sin(a - .05 * e), .55 + .5 * b + 0 * e, rz * 1.05 * (rad + .16 * e) * np.cos(a - .05 * e)], 1); fade = 1 - .35 * hit; worm(st, q, .19, fade, t, T)
        if shut > .6 and b < .16:             # a spark where it strikes the wall
            st.glow((rx * 1.05 * math.sin(a), .8, rz * 1.05 * math.cos(a)), .8, CY, (1 - b / .16) * .9, front=.5)
    dust(st, t, 9, 4, 5); st.done()
    say(R, .205, .210, "the edge of the network" if t < c[1] - .1 else "firewalls managed", CY, .036, e0 if t < c[1] - .1 else on(t, c[1])); say(R, .80, .210, "kept out", RED, .036, hit)
    for x, txt, colour, a in ((-3.6, "patched", CY, lab), (3.6, "not patched" if t < c[4] - .1 else "weakness still inside", AMB, lab if t < c[4] - .1 else on(t, c[4], .4))):
        q = st.pr((x, 1.5, -2.0))[0] / (R.W, R.H); say(R, q[0] + (.035 if x > 0 else -.035), .304, txt, colour, .032, a)
    note(R, "simplified: not a real network")


@scene
def s_inspections(R, t, dur, p):
    """88 inspection cards, each ending in a red cross; then a line from "warnings sent" that never reaches "action taken?"."""
    c = cu(p, 4, dur); n = np.arange(88); X, Z = n % 22, n // 22; P = np.stack([(X - 10.5) * 1.02, 0 * n, 1.8 - 1.75 * Z], 1); k = ease((t - c[3] + .35) / .9)
    A = shot(R, corners(-11.3, 11.3, 0, 0, 2.5, 2.5) + corners(-11.2, 11.2, 1.3, 1.35, -3.6, -3.6), sway(t, dur, .06, .06), .46, 28, (0, .4, 0), (.05, .30, .95, .775))
    B = shot(R, corners(-8.6, 8.6, 0, 0, 7.4, 7.4) + corners(-8.6, 8.6, 1.9, 2., 1.6, 1.6), sway(t, dur, .06, .06), .40, 22, (0, .4, 3), (.05, .36, .95, .775)); use(R, A + (B - A) * k)
    st = St(R, (.09, .23, .31), 19, 34, (0, 1.5 * k), (27, 42, .35)); st.free = k > .02
    rise = va((t + .75 - (X + Z * 2) * .028) / .4); lit = va((t - c[1] + .10 - (X * .9 + Z) * .016) / .3); no = va((t - c[2] + .10 - (X * .9 + Z) * .014) / .25); dim = 1 - .72 * k
    st.add(CARD, P, [mix(np.tile((.22, .31, .42), (88, 1)), (.62, .69, .76), lit) * (.30 + .70 * dim)], np.stack([np.ones(88), np.maximum(rise, .01), np.ones(88)], 1), 0., rise * (1 - .55 * k), tilt=-.12)
    for i in np.argsort(P[:, 2]):
        w = st.frame_of(P[i], (1, max(rise[i], .01), 1), 0, -.12); o = w((0, .62, 0)); st.decal("card:", [w((-.40, 1.16, .045)), w((.40, 1.16, .045)), w((-.40, .08, .045))], lit[i] * dim, o)
        if no[i] > .01:
            z = 1.5 - .5 * no[i]; st.decal("cross:", [w((-.34 * z, .66 + .34 * z, .05)), w((.34 * z, .66 + .34 * z, .05)), w((-.34 * z, .66 - .34 * z, .05))], no[i] * dim, o, 2)
    if k > .01:                               # the line that breaks off
        zf = 4.9; L, Q = np.array((-6.6, 0, zf)), np.array((6.6, 0, zf)); q2 = on(t, c[3] + .5, .5)
        st.add(PLINTH, [L, Q], [np.array([CY, GREY]) * .55, np.array([CY, GREY]) * .4], 2.6, 0., k); ew = L + (0, 1.45 + .06 * math.sin(2 * t), 0); st.add(ENV, ew, [(.70, .79, .88)], 1.35, .18, k, edge=.2); f = st.frame_of(ew, 1.35, .18); st.decal("env:", [f((-.84, .54, .06)), f((.84, .54, .06)), f((-.84, -.54, .06))], k, ew)
        qw = Q + (0, 1.45, 0); st.add(BRICK, qw, [(.20, .27, .36)], (1.9, 1.9, .16), -.18, k, edge=.3); f = st.frame_of(qw, 1., -.18); st.decal("word:?|a", [f((-.85, .85, .10)), f((.85, .85, .10)), f((-.85, -.85, .10))], k, qw)
        for i in range(13):                   # stepping lights; those after the break stay dark
            x = -4.7 + 9.4 * i / 12; a = ease((t - c[3] - .05 * i) / .3); alive = i < 5; gone = 5 <= i <= 7
            if not gone:
                st.add(BRICK, (x, .12, zf), [CY if alive else (.22, .29, .38)], (.52, .20, .52), 0., a, edge=.2)
        for i in range(3):
            v = ((t - c[3]) * .55 + i / 3) % 1; x = -4.7 + 3.9 * v; st.glow((x, .55, zf), .55, CY, k * min(1, (1 - v) * 3)); st.ball((x, .45, zf), .15, CY, k * min(1, (1 - v) * 3))
        st.add(XBAR, (0, .72 + .04 * math.sin(2 * t), zf), [RED], 1.0 * max(.01, back(q2)), .06, q2, edge=.2)
        st.pool((0, 0, zf), 1.8, RED, .7 * q2)
    dust(st, t, 10, 4, 6); st.done(); w = 1 - k
    big(R, .285, .235, "88 of 236 inspected", WHITE, .072, on(t, c[1])); big(R, .80, .235, "0 passed", RED, .072, on(t, c[2]))
    if k > .5:
        for q, txt, colour in ((-6.6, "warnings sent", CY), (6.6, "action taken?", AMB)):
            x, y = st.pr((q, 2.55, 4.9))[0] / (R.W, R.H); say(R, x, y - .035, txt, colour, .040, 2 * k - 1)
        x, y = st.pr((0, 1.9, 4.9))[0] / (R.W, R.H); say(R, x, y - .02, "no formal check", RED, .040, q2)
    note(R, "1 card = 1 trust inspected on site", on(t, c[1]) * w)


@scene
def s_response(R, t, dur, p):
    """The national plan gets its stamp; email links between hospitals go dark (red: infected, grey: switched off); phones make ad hoc links."""
    c = cu(p, 5, dur); H = np.array([(-1.3, 0, 1.9), (2.3, 0, 3.4), (6.3, 0, 3.3), (9.6, 0, 1.2), (8.0, 0, -2.4), (4.2, 0, -3.4), (.4, 0, -2.3), (4.2, 0, .3)]); inf = [1, 4, 6]; off = [0, 2, 5]
    use(R, shot(R, corners(-9.2, 11.0, 0, 0, 4.6, 4.6) + corners(-8.6, 10.6, 2.9, 3.0, -3.6, -3.6), sway(t, dur, .07, -.06), .48, 25, (1, .6, 0), (.05, .262, .95, .785)))
    st = St(R, (.09, .23, .31), 19, 30, (1, 0), (26, 42, .35)); d2, d3, d4 = on(t, c[2], .4), on(t, c[3], .4), on(t, c[4], .4)
    # the plan
    b = back((t + .35) / .8); w0 = np.array((-6.4, 2.05 + .05 * math.sin(1.5 * t), 1.6)); yaw = .30 + .08 * math.sin(.7 * t); s_ = 1.62 * b; st.add(BOOK, w0, [(.10, .34, .58), (.86, .88, .90)], s_, yaw, 1., edge=.2)
    f = st.frame_of(w0, s_, yaw); own = f(BOOK.mid); st.decal("book:NATIONAL|PLAN", [f((-.80, 1.05, .20)), f((.80, 1.05, .20)), f((-.80, -1.05, .20))], 1., own, strips=6); st.pool((-6.2, 0, 3.4), 3.2, (.2, .5, .9), .5 * (.5 + .5 * on(t, c[0])))
    u = on(t, c[1], .28)
    if u > .01:
        z = 1 + 1.4 * (1 - u); a, bb = math.cos(.16) * z, math.sin(.16) * z; q = lambda x, y: f((x * a - y * bb, -.32 + x * bb + y * a, .23)); st.decal("stamp:NOT TESTED|LOCALLY", [q(-.92, .32), q(.92, .32), q(-.92, -.32)], u, own, 5)
    # hospitals and their email links
    links = [(0, 6), (0, 7), (0, 1), (1, 7), (1, 2), (2, 7), (2, 3), (3, 4), (4, 7), (4, 5), (5, 6), (5, 7), (6, 7), (3, 7)]; state = np.zeros(8); state[inf] = d2
    grey = np.zeros(8); grey[off] = d3; body = mix(mix(np.tile(STEEL, (8, 1)), RED, state), np.array(GREY) * .75, grey); win = mix(mix(np.tile(CY, (8, 1)), (1., .7, .7), state), (.16, .20, .26), grey * .9)
    st.add(HOSP, H, [body, win, WHITE], 2.25, 0., edge=.10)
    for i in range(8):
        st.pool(H[i] + (0, 0, 1.0), 1.7, mix(mix(CY, RED, state[i]), GREY, grey[i]), .35 * (1 - .75 * grey[i]))
    for n, (i, j) in enumerate(links):
        A, B = H[i] + (0, .25, .2), H[j] + (0, .25, .2); r = max(state[i], state[j]); g = max(grey[i], grey[j]); a = 1 - .80 * max(r, g); colour = mix(mix(CY, RED, r), GREY, g * (1 - r)); m = np.linspace(0, 1, 13)[:, None]; C = A + (B - A) * m; C[:, 1] += .55 * np.sin(math.pi * m[:, 0])
        st.path(C, colour, .06, a, dash=1 if max(r, g) > .5 else 0)
        v = (t * .55 + n * .29) % 1; e = min(1, 6 * v * (1 - v)) * (1 - max(r, g))
        if e > .02:
            q = A + (B - A) * v + (0, .55 * math.sin(math.pi * v) + .15, 0); st.add(ENV, q, [(.80, .88, .96)], .28, 0, e, sh=False, edge=.2); st.glow(q, .5, CY, .5 * e)
    # phones
    ph = [0, 1, 2, 4, 5, 6]; T = [H[i] + (-.55, 2.75 + .07 * math.sin(2 * t + i), .45) for i in ph]
    for n, q in enumerate(T):
        u = ease((t - c[4] + .12 - .05 * n) / .32)
        if u > .01:
            z = 1.25 * (.5 + .5 * back(u)); st.add(PHONE, q, [(.10, .14, .20)], z, .1, u, edge=.35, sh=False); f = st.frame_of(q, z, .1); st.decal("phone:", [f((-.23, .42, .04)), f((.23, .42, .04)), f((-.23, -.42, .04))], u, q); st.glow(q, 1.25, GRN, .45 * u)
    for n, (i, j) in enumerate(((0, 5), (5, 4), (4, 3), (3, 2), (2, 1), (1, 0), (0, 2), (1, 4))):
        v = min(1, max(0, (t - c[4] - .18 - .05 * n) / .4))
        if v > 0:
            m = np.linspace(0, v, 12)[:, None]; C = T[i] + (T[j] - T[i]) * m; C[:, 1] += .7 * np.sin(math.pi * m[:, 0]); st.path(C, GRN, .055, .95, front=.5)
    dust(st, t, 10, 5, 5); st.done()
    say(R, .165, .212, "a national plan", CY, .036, on(t, c[0]) * (1 - on(t, c[1] - .1, .25))); say(R, .165, .212, "not tested locally", RED, .036, on(t, c[1]) * (1 - on(t, c[2] - .2, .25)))
    say(R, .325, .212, "infected", RED, .034, d2); say(R, .580, .212, "switched off as a precaution", (.78, .83, .90), .032, d3); say(R, .862, .212, "own phones", GRN, .034, d4)
    note(R, "illustration: email links", d2)


@scene
def s_kill_switch(R, t, dur, p):
    """Evening: red sweeps over the machines until the switch flips; locked ones stay locked. Dashed red: what might have come. Then some cut their links."""
    c = cu(p, 5, dur); nx, nz = 8, 4; X, Z = np.meshgrid(-11.0 + np.arange(nx) * 1.86, 2.6 - np.arange(nz) * 2.3); P = np.stack([X.ravel(), 0 * X.ravel(), Z.ravel()], 1); P[:, 0] += np.tile(np.arange(nz)[:, None] % 2 * .7, (1, nx)).ravel()
    use(R, shot(R, corners(-12.0, 12.8, 0, 0, 4.0, 4.0) + corners(-11.8, 12.8, 1.9, 2., -4.6, -4.6), sway(t, dur, .06), .44, 30, (0, .5, 0), (.05, .315, .95, .785)))
    st = St(R, (.13, .17, .27), 20, 32, (0, 0), (29, 46, .4)); eve = on(t, c[0], .8)
    for x, y, r, col_, a in ((3, -1.0, 9, (1., .40, .12), .40), (3, -1.2, 18, (.80, .26, .22), .34)):
        st.glow((x, y, -13), r, col_, a * (.55 + .45 * eve), layer=-5)
    flip = on(t, c[1], .30); stop = c[2]; at = np.interp(P[:, 0] + .25 * np.sin(P[:, 2] * 3), [-11, -2.9], [-.6, stop - .15]) + 1e6 * (P[:, 0] + .25 * np.sin(P[:, 2] * 3) > -2.9); u = va((t - at) / .3); w = on(t, c[3], .5); cut = on(t, c[4], .5)
    machines(st, P, [{"files": 1 - x, "bad": x} for x in u], 1.12, 0.)
    # the switch
    S = np.array((11.2, 0, 1.0)); colour = mix(RED, GRN, flip); st.add(BRICK, S + (0, .35, 0), [(.30, .38, .48)], (2.3, .7, 1.7), -.15, edge=.2); st.add(BRICK, S + (0, .74, 0), [colour * .55], (1.7, .12, .55), -.15, edge=.3, sh=False)
    ang = .72 - 1.44 * back(flip); st.add(box((0, 1.0, 0), (.24, 2.0, .24)), S + (0, .72, 0), [(.80, .86, .92)], 1., -.15, roll=ang, edge=.2); tip = S + (0, .72, 0) + E.rot_y(-.15) @ np.array((-math.sin(ang) * 2.1, math.cos(ang) * 2.1, 0)); st.ball(tip, .40, colour, 1, front=.5); st.glow(tip, 1.7, colour, .6); st.pool(S + (0, 0, 1.2), 3.0, colour, .55)
    v = (t - c[1] - .10) / max(.6, c[2] - c[1] + .25)
    if 0 < v < 1:                             # word of the switch reaches the machines
        a = np.linspace(0, 2 * math.pi, 73); C = np.stack([S[0] + 23 * v * np.cos(a), 0 * a + .12, S[2] + 9 * v * np.sin(a)], 1); C = C[(C[:, 0] > -11.6) & (C[:, 0] < 9.6) & (np.abs(C[:, 2]) < 4.4)]
        if len(C) > 2:
            q = np.linalg.norm(np.diff(C, axis=0), axis=1) < 2.2; st.lines(C[:-1][q], C[1:][q], GRN, .14, 1 - v * .5)
    # what might have followed: dashed outlines only
    if w > .01:
        g = w * (.72 + .22 * math.sin(3.2 * t))
        for q in P[u < .5]:
            K = [q + v_ for v_ in ((-1.0, .30, .35), (1.0, .30, .35), (1.0, 1.85, .35), (-1.0, 1.85, .35))]
            for i in range(4):
                e = np.linspace(0, 1, 12)[:, None]; st.path(K[i] + (K[(i + 1) % 4] - K[i]) * e, RED, .055, g, front=.4, dash=1)
    # hospitals that unplugged themselves
    Q = np.array([(6.6, 0, 2.7), (7.4, 0, -.5), (7.0, 0, -3.6)]); st.add(HOSP, Q, [mix(STEEL, CY, .30 * cut), CY, WHITE], 2.0, 0., edge=.1)
    for i, q in enumerate(Q):
        A = np.array((3.5, .10, (2.7, -.6, -3.4)[i])); B = q + (-.9, .10, .3); g = .30 * cut; m1 = A + (B - A) * (.5 - g); m2 = A + (B - A) * (.5 + .5 * g); st.lines([A, m2], [m1, B], mix(CY, GREY, cut * .6), .11, .95)
        if cut > .02:
            for m in (m1, m2):
                st.ball(m, .15, AMB, cut)
            st.pool(q + (0, 0, .8), 2.2, CY, .7 * cut)
    dust(st, t, 11, 5, 5, colour=(1., .6, .4)); st.done()
    say(R, .155, .220, "Friday evening", AMB, .038, eve * (1 - on(t, c[2] - .15, .25))); say(R, .70, .220, "kill switch activated", GRN, .038, flip * (1 - on(t, c[4] - .15, .25)))
    say(R, .24, .220, "no new locking; locked stays locked", WHITE, .032, on(t, c[2]) * (1 - on(t, c[3] - .15, .25))); say(R, .235, .220, "without it: could have been worse", RED, .033, w); say(R, .745, .220, "many cut their own links", CY, .038, cut)
    note(R, "dashed = what might have happened" if w > .3 else "illustration")


@lru_cache(1)
def _spread():
    d = json.loads((Path(__file__).parent / "data" / "spread.json").read_text()); L = np.array(d["links"]); dept = np.array(d["dept"])
    return d, dept, L, np.array(d["patched"]) > 0, {k: np.array(v) for k, v in d["locked_at"].items()}, dept[L[:, 0]] == dept[L[:, 1]]


def _about(x):
    return f"{x:.0f}" if x > 100 else f"about {x:.0f}"


@scene
def s_what_if(R, t, dur, p):
    """data/spread.json as it is: 240 machines, 8 departments, every link, the step at which each machine locked in the drawn run, in three worlds."""
    wide = p["format"] == "long"; D, dept, L, pat, at, same = _spread(); names = ("open", "patched", "zoned"); i = np.arange(240) % 30
    if wide:
        c0, c1, c2, c3, c4, c5 = cu(p, 6, dur); cell = np.array([(0, 0), (1, 0), (2, 0), (0, 1), (2, 1), (0, 2), (1, 2), (2, 2)]) - 1; Q = np.stack([cell[dept, 0] * 7.3 + i % 6 - 2.5, 0 * i, cell[dept, 1] * 6.4 + i // 6 - 2.], 1); wx, wz = 10.9, 9.6
        O = [np.array((x, 0, 0.)) for x in (-23.4, 0, 23.4)]; pit, dist = .98, 130
        F1 = shot(R, corners(-23.4 - wx, -23.4 + wx, 0, .5, -wz, wz), sway(t, dur, .08), .72, 70, (-23.4, 0, 0), (.05, .262, .95, .748)); F3 = shot(R, corners(-34.4, 34.4, 0, .5, -wz, wz), sway(t, dur, .04), pit, dist, (0, 0, 0), (.05, .398, .95, .738)); k = ease((t - c3 + .55) / 1.0)
    else:
        c0, c2, c3, c4, c5 = cu(p, 5, dur); c1 = c0 + .55 * (c2 - c0); gx, gz = 7.4, 6.6; Q = np.stack([(dept % 4) * gx + i % 6 - 13.6, 0 * i, (dept // 4) * gz + i // 6 - 5.3], 1); wx, wz = 14.2, 6.0
        O = [np.array((0, 0, z)) for z in (-18.8, 0, 18.8)]; F1 = shot(R, corners(-wx, wx, 0, .5, -18.8 - wz, -18.8 + wz), sway(t, dur, .06), 1.12, 90, (0, 0, -18.8), (.06, .27, .84, .645)); F3 = shot(R, corners(-wx, wx, 0, .5, -18.8 - wz, 18.8 + wz), sway(t, dur, .03), .60, 160, (0, 0, 0), (.06, .292, .84, .645)); k = ease((t - c3 + .55) / 1.0)
    use(R, F1 + (F3 - F1) * k); st = St(R, (.10, .24, .31), 44 if wide else 34, 44, (O[0][0] * (1 - k), O[0][2] * (1 - k)), (200, 300, 0.)); st.free = True
    T0 = {"open": c2 - .05, "patched": c3 + .55, "zoned": c4 + .55}; seen = {"open": 1., "patched": on(t, c3 - .1, .5), "zoned": on(t, c4 - .1, .5)}; ends = {"open": c3 - .7, "patched": c4 - .5, "zoned": c5 + .1}; count = []
    for n, w in enumerate(names):
        a = seen[w]
        if a < .01:
            continue
        o = O[n]; P = Q + o; A = at[w]; m = A[A >= 0].max(); step = max(.05, (ends[w] - T0[w]) / max(1, m)); when = np.where(A >= 0, T0[w] + A * min(step, .32), 1e9); when[D["first"]] = c1 if w == "open" else T0[w] - .4
        u = va((t - when) / .22); safe = pat & (w != "open"); base = np.where(safe[:, None], np.array(CY) * .85, np.array((.52, .57, .64))); colour = mix(base, RED, u); hop = 1 + .35 * np.exp(-((t - when - .22) / .12) ** 2); count.append(int((t > when).sum()))
        st.add(BRICK, o + (0, -.22, 0), [np.array((.10, .19, .26))], (2 * wx, .36, 2 * wz), 0., a, layer=-3, edge=.25, sh=False)
        use_ = same if w == "zoned" else np.ones(len(L), bool); l = L[use_]; H = np.array((0, .16, 0)); q0, _ = st.pr(P[l[:, 0]] + H); q1, _ = st.pr(P[l[:, 1]] + H); hot = (u[l[:, 0]] > .5) & (u[l[:, 1]] > .5); lw = max(.7, R.f * (.05 if wide else .06) / R.cam_dist)

        wire = ease((t - .9) / 1.2)

        def web(c_, wire=wire, q0=q0.tolist(), q1=q1.tolist(), hot=hot.tolist(), a=a, lw=lw, far=(~same[use_]).tolist()):
            c_.set_line_width(lw)
            for r, g, b, al, want in ((.50, .68, .78, .30, False), (.98, .24, .30, .62, True)):
                c_.set_source_rgba(r, g, b, al * a * wire)
                for x, y, h, f in zip(q0, q1, hot, far):
                    if h == want:
                        c_.move_to(*x); c_.line_to(*y); c_.stroke()
        st.cmd.append((-2, 0, 0, "call", web))
        born = va((t + .1 - .20 * dept - .008 * i) / .5) if w == "open" else np.ones(240); s_ = np.stack([.66 * hop, .50 * hop * np.maximum(born, .01), .66 * hop], 1); st.add(CUBE, P, [colour], s_, 0., a, sh=False, edge=.22 if k < .5 else .12)
        for j in np.flatnonzero((u > .02) & ((t - when) < 1.2))[:60]:
            st.glow(P[j] + (0, .3, 0), 1.5, RED, .55 * max(0, 1 - (t - when[j]) / 1.2) * u[j])
        if w == "open" and t < c2 + .3:        # the first infected machine, before anything spreads
            f = P[D["first"]]; e = on(t, c1, .4); st.glow(f + (0, .3, 0), 2.4 + .3 * math.sin(5 * t), RED, .5 * e); an = np.linspace(0, 2 * math.pi, 40); rr = 1.5 + .15 * math.sin(4 * t); st.path(np.stack([f[0] + rr * np.cos(an), 0 * an + .1, f[2] + rr * np.sin(an)], 1), RED, .14, e, front=30)
        if w != "open":
            for j in np.flatnonzero((A >= 0) & (u > .5)):
                st.glow(P[j] + (0, .3, 0), 1.6, RED, .55 * a)
        if w == "zoned":                      # a wall round every department; no links cross it
            v = ease((t - c4 + .05) / .5); hgt = (1.7 if wide else 1.1) * v; bx = [Q[dept == d_].mean(0) + o for d_ in range(8)]
            for b in bx:
                for dx, dz, sx, sz in ((0, -2.75, 6.7, .22), (0, 2.75, 6.7, .22), (-3.35, 0, .22, 5.5), (3.35, 0, .22, 5.5)):
                    st.add(BRICK, b + (dx, hgt / 2 - 0, dz), [(.25, .72, .80)], (sx, max(.02, hgt), sz), 0., .85 * a * (1 if dz <= 0 or dx else .75), sh=False, edge=.35)
    st.done(); fin = on(t, c5); avg = D["average_locked"]; lab = ("nothing patched", "85% patched", "85% patched + walls" if wide else "patched + walls")
    intro = on(t, c0) * (1 - on(t, c3 - .40, .28)); late = on(t, c3 + .10, .3)
    shown = "one run shown: " + " / ".join(str(x) for x in count) + " locked"
    if wide:
        say(R, .5, .222, "our simulation: invented network, 240 machines", AMB, .038, intro); say(R, .5, .212, "locked, average of 400 runs", AMB, .030, late)
        for n, w in enumerate(names):
            x = st.pr(O[n] + (0, 0, -wz))[0][0] / R.W; v = (late, on(t, c3 + .6), fin)[n]; big(R, x, .288, _about(avg[w]), RED if n == 0 else CY, .076, v); say(R, x, .357, lab[n], (AMB, CY, CY)[n], .028, seen[w] * late)
        say(R, .18, .765, shown, (.75, .85, .92), .026, on(t, c2 + .5)); say(R, .865, .765, "invented network", (.75, .85, .92), .026, k)
    else:
        say(R, .45, .206, "our simulation: invented network", AMB, .044, intro); say(R, .45, .202, "locked, average of 400 runs", AMB, .042, late)
        for n, w in enumerate(names):
            y = st.pr(O[n] + (0, 0, -wz))[0][1] / R.H - .023 - .005 * (n == 2); v = (late, on(t, c3 + .6), fin)[n]; big(R, .665, y, _about(avg[w]), RED if n == 0 else CY, .066, v); say(R, .25, y, lab[n], (AMB, CY, CY)[n], .034, seen[w] * (late if n else on(t, c2)))
        note(R, shown, on(t, c2 + .5))


@scene
def s_cost(R, t, dur, p):
    """The ransom place stays empty; then 92 blocks of a million pounds split into 19 and 73."""
    c = cu(p, 5, dur); g = 1 - E.grow(t, c[1] - .45, .4); e = E.grow(t, c[1] - .15, .35)
    if g > .01:
        use(R, shot(R, corners(-6.2, 6.2, 0, 0, 2.6, 2.6) + corners(-5.6, 5.6, 2.75, 2.8, -.6, -.6), sway(t, dur, .22, -.06), .24, 14, (0, 1, 0), (.05, .28, .95, .785)))
        st = St(R, (.10, .23, .31), 11, 20, (0, 0), (14, 26, .5), g); st.a = g; machines(st, [(-3.0, 0, 0)], [{"lock": 1}], 1.75, .16, 1., 10)
        q = np.array((3.4, 0, .3)); u = on(t, c[0]); st.add(PLINTH, q, [np.array(STEEL) * .7, CY], 2.6, 0., edge=.2); K = [(x, y, z) for x in (-.8, .8) for y in (.35, 1.95) for z in (-.8, .8)]
        for i in range(8):
            for j in range(i + 1, 8):
                if sum(a != b for a, b in zip(K[i], K[j])) == 1:
                    m = np.linspace(0, 1, 14)[:, None]; st.path(q + np.array(K[i]) + (np.array(K[j]) - np.array(K[i])) * m, mix(GREY, WHITE, .5), .045, .45 + .5 * u, dash=1, front=.2)
        st.pool(q + (0, 0, .6), 2.8, CY, .3 + .4 * u); dust(st, t, 6, 4, 4); st.done()
        say(R, .70, .222, "ransom paid: none known", CY, .042, u * g)
    if e > .01:
        prev = R.raster[:] if g > .01 else []; use(R, shot(R, corners(-10.3, 10.3, 0, 0, 1.4, 1.4) + corners(-10.2, 10.2, 6.35, 6.4, -.6, -.6), sway(t, dur, .13, .10), .20, 34, (0, 3, 0), (.05, .345, .95, .775)))
        st = St(R, (.10, .23, .31), 16, 30, (0, 0), (60, 90, 0.), e); st.a = e; R.raster = prev + [st.paint]; n = np.arange(92); a = n < 19; m = np.where(a, n, n - 19)
        P0 = np.stack([(n // 6 - 7.5) * 1.06, (n % 6) * 1.06, 0 * n], 1); P1 = np.stack([np.where(a, -9.55 + (m // 6) * 1.06, -3.2 + (m // 6) * 1.06), (m % 6) * 1.06, 0 * n], 1); s1, s2 = on(t, c[2], .55), on(t, c[3], .4); P = P0 + (P1 - P0) * s1
        fall = (1 - va((t - c[1] + .25 - n * .006) / .42)); P[:, 1] += fall * 5 + .16 * np.sin(math.pi * s1) * (m % 6); colour = np.where(a[:, None], mix(np.tile(np.array((.70, .77, .85)), (92, 1)), AMB, s1), mix(np.tile(np.array((.70, .77, .85)), (92, 1)), CY, s2))
        r = on(t, c[4]); st.add(CUBE, P, [colour], .98, 0., 1 - fall, edge=.25)
        st.pool((-8.0, 0, 1.5), 3.5, AMB, .5 * s1); st.pool((3.2, 0, 1.5), 7.5, CY, .35 * s2); dust(st, t, 10, 7, 4); st.done()
        big(R, .5, .232, "about £92 million", WHITE, .085, on(t, c[1]) * (1 - on(t, c[2] - .2, .25)))
        x1, x2 = st.pr((-7.95, 6, 0))[0][0] / R.W, st.pr((3.2, 6, 0))[0][0] / R.W; big(R, x1, .213, "£19m", AMB, .080, s1); say(R, x1, .300, "lost care", AMB, .036, s1); big(R, x2, .213, "£73m", CY, .080, s2); say(R, x2, .300, "IT work", CY, .036, s2)
        say(R, .845, .222, "rough estimates", WHITE, .036, r); note(R, "1 block = £1 million", on(t, c[1]))


def _icon(st, kind, p, u, t, s=1.):
    """One control as a small model on its plinth; u = how far it has done its job."""
    p = np.asarray(p, float); W = st.frame_of(p, s); wob = .06 * math.sin(1.5 * t + p[0])
    if kind == "list":
        q = W((-.35, .12, 0)); st.add(CARD, q, [(.62, .69, .76)], 1.95 * s, .22, edge=.2); f = st.frame_of(q, 1.95 * s, .22); o = f(CARD.mid); st.decal("book:", [f((-.38, 1.12, .045))] * 3, 0, o)
        for k in range(4):
            y = 1.0 - .26 * k; v = min(1, max(0, u * 5 - k)); st.decal("word:" + "-" * 0 + "|d", [f((0, 0, 0))] * 3, 0, o); st.add(BRICK, f((.10, y, .05)), [(.33, .43, .55)], (np.array((.46, .06, .02)) * 1.95 * s), .22, sh=False, zkey=float((o - st.cam) @ st.M[2]) - .01); st.decal("tick:", [f((-.36, y + .11, .06)), f((-.14, y + .11, .06)), f((-.36, y - .11, .06))], v, o, 3)
        machines(st, [W((1.25, .12, -.1)), W((1.35, .12, 1.15))], [{"ok": 1}, {"ok": 1}], .62 * s, -.2, lit=False)
    elif kind in ("patch", "patch+"):
        if kind[-1] == "+":                   # what cannot be patched stands apart, fenced in
            v = max(0., u * 2 - 1); q = W((-1.15, .12, 1.0)); machines(st, [q], [{"old": 1}], .50 * s, 0., lit=False); K = [q + np.array((x, 0, z)) * s for x, z in ((-.55, -.35), (.55, -.35), (.55, .40), (-.55, .40))]
            for a, b in zip(K, K[1:] + K[:1]):
                for y in (.25, .6):
                    st.lines(a + (0, y * s, 0), a + (b - a) * v + (0, y * s, 0), AMB, .06 * s, v, front=.6 if a[2] > q[2] else -.3)
        machines(st, [W((-.15, .12, 0))], [{"miss": 1 - u, "ok": u}], 1.42 * s, .10, lit=False); shield(st, W((.85, 1.55 + 1.3 * (1 - u) + wob * .5, .75)), 1.05 * s, CY, min(1, u * 3 + .02), .1, .5)
    elif kind == "close":
        for x in (-1.45, 1.45):
            for y in range(4):
                st.add(BRICK, W((x + (.10 if y % 2 else -.02), .38 + .52 * y, 0)), [(.36, .50, .64)], np.array((.86, .48, .5)) * s, 0., edge=.15)
        ang = 1.5 * (1 - u); st.add(box((.5, .5, 0), (1, 1, .12)), W((-1.0, .12, .05)), [mix(STEEL, CY, .3 + .4 * u)], np.array((2.0, 2.1, 1.)) * s, -ang, edge=.3); st.lines(W((-1.05, .1, .2)), W((-1.05, 2.35, .2)), CY, .08 * s); st.lines(W((1.05, .1, .2)), W((1.05, 2.35, .2)), CY, .08 * s); st.lines(W((-1.05, 2.35, .2)), W((1.05, 2.35, .2)), CY, .08 * s)
        v = max(0, u * 3 - 2)
        if v > .02:
            q = W((0, 1.2, .35)); z = .62 * s; st.add(BRICK, q + (0, -.22 * s, 0), [AMB], np.array((.78, .62, .22)) * s, 0., v, edge=.3); a = np.linspace(0, math.pi, 15); st.path(np.stack([q[0] + .26 * s * np.cos(a), q[1] + .10 * s + .34 * s * np.sin(a), q[2] + 0 * a], 1), mix(AMB, WHITE, .3), .10 * s, v)
        for k in range(3):
            w = (t * .5 + k / 3) % 1; q = W(((k - 1) * .8, .8 + .4 * (k % 2), 2.3 - 1.4 * w)); worm(st, q, .11 * s, min(1, 5 * w * (1 - w)) * .9, t)
    elif kind == "divide":
        machines(st, [W((x, .12, z)) for x in (-.85, .85) for z in (-.75, .85)], [{"bad": 1}, {"ok": 1}, {"ok": 1}, {"ok": 1}], .72 * s, 0., lit=False)
        h = max(.02, 1.35 * u)
        for c_, d in (((0, 0, .05), (.12, 1, 3.3)), ((0, 0, .02), (3.4, 1, .12)), ):
            st.add(BRICK, W((c_[0], .12 + h / 2, c_[2])), [mix(CY, WHITE, .15)], np.array((d[0], h, d[2])) * s, 0., .88, edge=.35)
    elif kind == "backup":
        q = W((-.75, .12, 0))
        for k in range(3):
            st.add(BRICK, q + (0, (.30 + .62 * k) * s, 0), [(.42, .52, .64)], np.array((1.45, .54, 1.1)) * s, .15, edge=.3); f = st.frame_of(q + (0, (.30 + .62 * k) * s, 0), s, .15); st.lines(f((-.5, 0, .57)), f((.15, 0, .57)), CY, .07 * s, .5 + .5 * abs(math.sin(2 * t + k)), front=.3); st.ball(f((.48, 0, .58)), .07 * s, GRN, 1, front=.3)
        g = .55 * u; A, B = W((.05, .45, .4)), W((1.9, .45, .4)); st.lines([A, W((1.0 + g, .45, .4))], [W((1.0 - g, .45, .4)), B], [CY, GREY], .12 * s, 1.); st.ball(W((1.0 - g, .45, .4)), .13 * s, AMB); st.ball(W((1.0 + g, .45, .4)), .13 * s, AMB)
        shield(st, W((1.0, 1.55 + wob, .3)), .95 * s * max(.05, u), GRN, u, .1, .3)
    else:
        q = W((-.65, 1.35, 0)); st.add(BOOK, q, [(.10, .34, .58), (.80, .83, .86)], 1.02 * s, .25, edge=.2); f = st.frame_of(q, 1.02 * s, .25); st.decal("book:THE|PLAN", [f((-.80, 1.05, .20)), f((.80, 1.05, .20)), f((-.80, -1.05, .20))], 1, f(BOOK.mid), strips=2)
        q = W((1.15, 1.15 + wob, .5)); st.add(PHONE, q, [(.10, .14, .20)], 1.5 * s, -.15, max(.02, u), edge=.35); f = st.frame_of(q, 1.5 * s, -.15); st.decal("phone:", [f((-.23, .42, .04)), f((.23, .42, .04)), f((-.23, -.42, .04))], u, q); st.glow(q, 1.4 * s, GRN, .4 * u)
        q = W((1.1, 2.45, -.4)); st.add(ENV, q, [(.35, .40, .46)], .62 * s, -.1, sh=False); f = st.frame_of(q, .62 * s, -.1); st.decal("env:", [f((-.84, .54, .06)), f((.84, .54, .06)), f((-.84, -.54, .06))], .45, q); st.add(XBAR, f((0, 0, .15)), [RED], .75 * s * max(.05, u), -.1, u, sh=False, zkey=float((q - st.cam) @ st.M[2]) - .05)


def _ready(R, t, dur, tu, tn):
    """Last line of the Short: the update parcels are there; one lands, the others never do."""
    P = np.array([(-2.95, 0, -2.2), (2.95, 0, -2.2), (0, 0, 1.6)]); a = ease((t - tu + .02) / .35); late = on(t, tn, .4)
    use(R, shot(R, corners(-4.5, 4.5, 0, 0, 3.6, 3.6) + corners(-4.5, 4.5, 5.0, 5.1, -2.2, -2.2), -.07 + .04 * (t - tu), .34, 17, (0, 1.5, 0), (.06, .27, .84, .665))); st = St(R, (.10, .25, .32), 11, 20, (0, 0), (17, 28, .4), a); st.a = a
    put = [ease((t - tu - .55) / .45), 0., 0.]; machines(st, P, [{"miss": 1 - u, "ok": u} for u in put], 1.75, 0., 1., 4)
    for i, q in enumerate(P):
        down = back((t - tu + .1 - .10 * i) / .6); y = 3.45 + 3.0 * (1 - down) - .75 * put[i] + (.08 * math.sin(2.2 * t + i) if i else 0); w = q + (0, y, 0); yw = .30 * math.sin(.9 * t + i); colour = mix(CY, GREY, .55 * late if i else 0)
        st.add(BRICK, w, [colour], 1.12, yw, a, edge=.3, sh=False); f = st.frame_of(w, 1.12, yw); st.add(SHIELD, f((0, .02, .52)), [WHITE, WHITE], .62, yw, a, sh=False, zkey=float((w - st.cam) @ st.M[2]) - .01); st.glow(w, 1.5, CY, .30 * (1 - (.7 * late if i else 0)))
        if i:
            n = np.arange(2); st.lines(w + np.stack([0 * n, -.66 - .16 * n, 0 * n], 1), w + np.stack([0 * n, -.74 - .16 * n, 0 * n], 1), AMB, .07, late)
    dust(st, t, 5, 6, 4); st.done(); say(R, .45, .222, "update ready" if t < tn - .1 else "not installed everywhere", CY if t < tn - .1 else AMB, .050, a if t < tn - .1 else late)


@scene
def s_actions(R, t, dur, p):
    """What to do: one model per control, each doing its job as it is named."""
    wide = p["format"] == "long"
    if wide:
        c = cu(p, 6, dur); X = [(x, 0, z) for z in (-4.2, 4.0) for x in (-7.8, 0, 7.8)]; K = ("list", "patch+", "close", "divide", "backup", "rehearse"); W = ("list every machine", "patch fast, or isolate", "close file sharing", "divide the network", "offline backups, tested", "rehearse the plan"); s = 1.0
        use(R, shot(R, corners(-9.6, 9.6, 0, 0, 5.9, 5.9) + corners(-9.4, 9.4, 2.6, 2.7, -4.6, -4.6), sway(t, dur, .05), .62, 40, (0, .5, 0), (.05, .185, .95, .748)))
    else:
        c = cu(p, 3, dur); X = [(-1.9, 0, z) for z in (-7.4, 0, 7.2)]; K = ("patch", "close", "divide"); W = ("patch fast", "close file sharing", "divide the network"); s = 1.3
        use(R, shot(R, corners(-4.5, 6.9, 0, 0, 9.6, 9.6) + corners(-4.4, 6.7, 3.2, 3.3, -8.0, -8.0), sway(t, dur, .06, -.05), .70, 40, (0, .5, 0), (.06, .19, .84, .672)))
    tu, tn = (1e9, 1e9) if wide else (c[2] + .245 * (dur - c[2]), c[2] + .56 * (dur - c[2])); out = 1 - ease((t - tu + .25) / .35)
    if out < .01:
        return _ready(R, t, dur, tu, tn)
    st = St(R, (.09, .23, .29), 19 if wide else 16, 32, (0, 0), (60, 90, 0.), out); now = sum(t > q - .08 for q in c) - 1
    for i, (q, k, w) in enumerate(zip(X, K, W)):
        a = E.grow(t, c[i] - .12, .3) * out; q = np.array(q, float)
        st.add(PLINTH, q, [mix((.14, .21, .29), (.20, .33, .42), a), mix(DARK, CY, a)], (3.55 * s, 1.3, 3.2 * s), 0., out, edge=.15, layer=0, zkey=1e3); st.pool(q + (0, 0, 1.2), 3.6 * s, CY, (.42 if i == now else .20) * a)
        if a > .01:
            st.a = a; _icon(st, k, q + (0, (1 - back(a)) * -.8, 0), ease((t - c[i] - .15) / .7), t, s * (.75 + .25 * back(a))); st.a = 1.
        if wide:
            x, y = st.pr(q + (0, 0, 2.35))[0] / (R.W, R.H); say(R, x, y + .012, w, WHITE if i != now else CY, .030, a)
        else:
            x, y = st.pr(q + (0, 1.3, 0))[0] / (R.W, R.H); say(R, .640, y, w, WHITE if i != now else CY, .036, a)
    dust(st, t, 10, 5, 6); st.done()


@scene
def s_lesson(R, t, dur, p):
    """Two cliffs: the update and the warnings stand on one side, the machines on the other; the bridge between has only begun."""
    c = cu(p, 4, dur); use(R, shot(R, corners(-12.6, 12.6, -3.0, -3.0, 2.8, 2.8) + corners(-12, 12, 4.0, 4.1, -2.6, -2.6), sway(t, dur, .12), .26, 30, (0, 0, 0), (.05, .275, .95, .785)))
    st = St(R, None, fog=(24, 42, .45)); gap = on(t, c[3], .4); st.glow((0, -3.4, -2), 7.5, (.95, .22, .22), .30 + .30 * gap, layer=-4); st.glow((0, .5, -14), 9.5, (.08, .36, .48), .42, layer=-5)
    for x0, x1, tone in ((-13.5, -3.6, CY), (3.6, 13.5, AMB)):
        for k in range(5):                   # strata, each a little shorter
            r = np.random.default_rng(k + int(x1 * 10) % 97).random(4) * .55; y = -.45 - .85 * k; e = .24 * k; a0, a1 = x0 - (.0 if x0 < 0 else -e * 1 - r[0] * .5), x1 - (e + r[1] * .5 if x1 < 0 else 0); shade = .95 - .15 * k; colour = mix((.30, .40, .50), tone, .16) * shade
            st.add(BRICK, ((a0 + a1) / 2, y, -.1 + r[2] * .2), [colour], (a1 - a0, .84, 5.6 - .15 * k), 0., 1., sh=False, edge=.14, layer=-1 - k, keep=False)
        e_ = x1 if x1 < 0 else x0; st.lines((e_, .0, -2.7), (e_, .0, 2.8), tone, .10, .55 + .45 * gap)
    # doing: machines that never got the update
    M = np.array([(5.4 + 2.35 * i + .5 * (j == 1), 0, 1.3 - 2.3 * j) for j in range(2) for i in range(3)]); hit = on(t, c[0], .5)
    machines(st, M, [{"miss": 1 - v, "bad": v} for v in (ease((t - c[0] + .05 - .10 * i) / .35) for i in range(6))], 1.22, -.12, sh=False, lit=False)
    # knowing: the update, then the warnings
    u1, u2 = on(t, c[1], .4), on(t, c[2], .4)
    if u1 > .01:
        st.add(PLINTH, (-6.0, 0, .4), [np.array(CY) * .45, CY], 2.0, 0., u1, sh=False); shield(st, (-6.0, 1.75 + .08 * math.sin(1.8 * t) + (1 - back(u1)) * 1.2, .4), 2.3 * (.6 + .4 * u1), CY, u1, .30 * math.sin(.8 * t), .5)
    for i, (x, z) in enumerate(((-11.2, .9), (-9.0, -.9))):
        v = ease((t - c[2] + .08 - .18 * i) / .35)
        if v > .01:
            q = np.array((x, 1.75 + (1 - back(v)) * 1.2 + .06 * math.sin(2 * t + i), z)); st.add(ENV, q, [(.70, .79, .88)], 1.22, .16, v, edge=.2, sh=False); f = st.frame_of(q, 1.22, .16); st.decal("env:", [f((-.84, .54, .06)), f((.84, .54, .06)), f((-.84, -.54, .06))], v, q); st.add(prism([(0, .52), (-.50, -.36), (.50, -.36)], -.05, .05, 0, 0, .5), f((.72, .52, .14)), [AMB], .75, .16, v, sh=False, zkey=float((q - st.cam) @ st.M[2]) - .05)
            f2 = f((.72, .52, .14)); st.lines(f2 + (0, .14, .1), f2 + (0, -.05, .1), DARK, .07, v, front=1.2); st.lines(f2 + (0, -.16, .1), f2 + (0, -.17, .1), DARK, .08, v, front=1.2)
    # the bridge has begun; the rest is only an outline
    for i in range(7):
        x = -3.0 + 1.0 * i; v = ease((t - c[3] + .08 - .22 * i) / .35) if i < 3 else 0.
        K = [(x - .43, -.05, -1.1), (x + .43, -.05, -1.1), (x + .43, -.05, 1.1), (x - .43, -.05, 1.1)]
        if i >= 3:
            for a, b in zip(K, K[1:] + K[:1]):
                m = np.linspace(0, 1, 8)[:, None]; st.path(np.array(a) + (np.array(b) - np.array(a)) * m, WHITE, .05, .75 * gap, dash=1)
        elif v > .01:
            st.add(BRICK, (x, -.14 + (1 - back(v)) * 2.2, 0), [GRN], (.88, .26, 2.2), 0., v, edge=.3, sh=False); st.glow((x, .1, 0), 1.0, GRN, .35 * v)
    dust(st, t, 12, 6, 4); st.done()
    say(R, .5, .215, "audit office head: relatively unsophisticated", WHITE, .036, hit * (1 - on(t, c[1] - .2, .3)))
    big(R, .22, .235, "knowing", CY, .080, gap); big(R, .775, .235, "doing", AMB, .080, gap)
    say(R, .255, .225, "update ready", CY, .038, u1 * (1 - on(t, c[3] - .2, .25)) * (1 - on(t, c[2] - .2, .25))); say(R, .255, .225, "update ready, warnings sent", CY, .038, u2 * (1 - on(t, c[3] - .2, .25)))
