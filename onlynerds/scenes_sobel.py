"""Only Nerds scenes for the sobel explainer (30 Dec 2026). Drawn with nerd3d's renderer; registered at the end of nerd3d.py.

Every edge picture here is COMPUTED: a simple image is drawn in code (a disc, a square and a triangle) and the textbook Sobel
operator (weights -1 0 1 / -2 0 2 / -1 0 1 for horizontal change, its transpose for vertical change) is run on it with numpy.
It is the classic Sobel result of that drawn image, labelled as an illustration: it is never the quantum hardware's output.
"""
import math
from functools import lru_cache
import numpy as np
import nerd3d as N

SCENES = {}

KX = np.array([[-1, 0, 1], [-2, 0, 2], [-1, 0, 1]], float)   # horizontal change (left to right)
KY = KX.T.copy()                                                # vertical change (top to bottom)
ease, grow = N.ease, N.grow


def _at(p, k, default):
    a = p.get("at") if isinstance(p.get("at"), list) else []
    return float(a[k]) if len(a) > k else default


@lru_cache(maxsize=4)
def drawn_image(n=32):
    """Brightness 0..1 of a simple drawn picture (n x n, row 0 at the top), anti-aliased by 4x supersampling."""
    s = 4
    y, x = (np.mgrid[0:n * s, 0:n * s] + 0.5) / (n * s)
    img = np.full(x.shape, 0.12)
    img[((x - 0.33) ** 2 + (y - 0.34) ** 2) < 0.2 ** 2] = 0.95                  # disc
    img[(x > 0.56) & (x < 0.88) & (y > 0.52) & (y < 0.84)] = 0.62                 # square
    tri = (y > 0.58) & (y < 0.9) & (np.abs(x - 0.3) < (y - 0.58) * 0.62)         # triangle, point up
    img[tri] = 0.8
    return img.reshape(n, s, n, s).mean(axis=(1, 3))


def sobel(img):
    """The classic Sobel operator (edge-replicated border): returns (horizontal change, vertical change, magnitude)."""
    P = np.pad(img, 1, mode="edge")
    h, w = img.shape
    gx = sum(KX[i, j] * P[i:i + h, j:j + w] for i in range(3) for j in range(3))
    gy = sum(KY[i, j] * P[i:i + h, j:j + w] for i in range(3) for j in range(3))
    return gx, gy, np.hypot(gx, gy)


def _mix(a, b, u):
    a, b = N.col(a), N.col(b)
    return tuple(x + (y - x) * u for x, y in zip(a, b))


def _grey(v):
    v = float(np.clip(v, 0, 1))
    return (0.06 + 0.86 * v, 0.08 + 0.86 * v, 0.13 + 0.84 * v)


def _signed(v):
    """Diverging colour for a signed change: cyan negative, dark zero, amber positive."""
    v = float(np.clip(v, -1, 1))
    return _mix((0.08, 0.1, 0.16), "amber" if v > 0 else "cyan", abs(v) ** 0.7)


def _cell(R, o, ex, ey, x0, y0, x1, y1, color, alpha=1.0, edge=None, shade=False):
    o, ex, ey = (np.asarray(v, float) for v in (o, ex, ey))
    R.poly([o + ex * x0 + ey * y0, o + ex * x1 + ey * y0, o + ex * x1 + ey * y1, o + ex * x0 + ey * y1], color, alpha, edge=edge, shade=shade)


def _grid(R, o, side, arr, colour, alpha=1.0, skip=None, edge=None, ex=(1, 0, 0), ey=(0, 1, 0)):
    """Draw an image array as a flat grid of cells centred on o (row 0 at the top). skip(r, c) -> True leaves a cell out."""
    n = arr.shape[0]
    c = side / n
    o = np.asarray(o, float) - np.asarray(ex, float) * side / 2 + np.asarray(ey, float) * side / 2
    for r in range(n):
        for k in range(arr.shape[1]):
            if skip is not None and skip(r, k):
                continue
            _cell(R, o, ex, ey, k * c, -(r + 1) * c, (k + 1) * c, -r * c, colour(arr[r, k]), alpha, edge)


def _grid_rows(R, o, side, arr, colour, alpha=1.0, levels=24, skip=None):
    """A flat image as one rectangle per run of equal (quantised) cells in each row: whole picture covered, no backdrop to sort
    against. skip(value) -> True leaves a run out (e.g. a dark background drawn separately behind)."""
    n, m = arr.shape
    c = side / n
    q = np.round(np.asarray(arr, float) * levels) / levels
    x0, y0 = o[0] - side / 2, o[1] + side / 2
    for r in range(n):
        k = 0
        while k < m:
            j = k
            while j + 1 < m and q[r, j + 1] == q[r, k]:
                j += 1
            if skip is None or not skip(q[r, k]):
                _cell(R, (0, 0, o[2]), (1, 0, 0), (0, 1, 0), x0 + k * c, y0 - (r + 1) * c, x0 + (j + 1) * c, y0 - r * c, colour(q[r, k]), alpha)
            k = j + 1


def _flatcam(R, t, dur, dist=6.2, ty=0.0):
    """Camera straight on (no yaw or pitch), so a flat picture has one depth and layers in front of it always draw on top;
    a slow push-in keeps the frame alive."""
    R.set_camera(yaw=0.0, pitch=0.0, dist=dist * (1 - 0.04 * ease(t / max(dur, 0.1))), target=(0, ty, 0))


def _frame(R, o, w, h, color, alpha=1.0, width=0.02, z=0.02):
    x, y, zz = o
    pts = [(x - w / 2, y - h / 2, zz + z), (x + w / 2, y - h / 2, zz + z), (x + w / 2, y + h / 2, zz + z), (x - w / 2, y + h / 2, zz + z)]
    R.polyline(pts, color, width, alpha, closed=True)


# ------------------------------------------------------------------ 1. the cold open: brightness as height, edges as slopes
def s_sobel_field(R, t, dur, p):
    """The cold open. A drawn picture (disc, square, triangle; 32 x 32 pixels) shown as a 3D height field: brightness = height,
    so an edge is a steep slope. The classic Sobel edge strength (computed in numpy) lights the slopes amber, tile by 2 x 2 tile in
    from the near corner back: a share "start" (default 0.3) is lit in the first frame and the rest by "at"[0]; a cyan box marks the tile being
    worked out. At "at"[1] the note "still far costlier than the classic method" appears. Labelled "illustration: classic Sobel
    edges of a drawn image"."""
    up = R.W < R.H
    n = 32
    img = drawn_image(n)
    _, _, mag = sobel(img)
    mag = mag / mag.max()
    R.set_camera(yaw=0.22 * math.sin(0.23 * t + 0.4), pitch=0.2 + 0.04 * math.sin(0.31 * t), dist=6.0 - 0.35 * ease(t / dur))
    tilt = math.radians(52)
    side, hk = 3.0, 0.75
    ex = np.array([1.0, 0, 0])
    ey = np.array([0, math.cos(tilt), -math.sin(tilt)])       # image "up" leans away from the viewer
    en = np.array([0, math.sin(tilt), math.cos(tilt)])        # height comes toward the viewer
    o = np.array([0, 0.15, 0]) - ex * side / 2 + ey * side / 2
    cell = side / n
    P = np.pad(img, 1, mode="edge")
    hv = (P[:-1, :-1] + P[1:, :-1] + P[:-1, 1:] + P[1:, 1:]) / 4 * hk   # (n+1) x (n+1) vertex heights
    tiles = (n // 2) ** 2
    start = float(p.get("start", 0.3))
    done = tiles * (start + (1 - start) * ease(min(1.0, t / max(0.5, _at(p, 0, 0.46) * dur)) ** 0.8)) if t < _at(p, 0, 0.46) * dur else tiles
    done = min(tiles, done)

    def V(r, c):
        return o + ex * c * cell - ey * r * cell + en * hv[r, c]
    for r in range(n):
        for c in range(n):
            k = tiles - 1 - ((r // 2) * (n // 2) + c // 2)   # worked out from the near corner back
            lit = 1.0 if k < int(done) else 0.0
            base = _grey(img[r, c])
            colr = _mix(base, "amber", min(1.0, 1.25 * mag[r, c]) * lit) if mag[r, c] > 0.08 else base
            R.poly([V(r, c), V(r, c + 1), V(r + 1, c + 1), V(r + 1, c)], colr, 1.0, shade=True)
    if done < tiles:  # the tile being worked out
        k = tiles - 1 - int(done)
        r0, c0 = (k // (n // 2)) * 2, (k % (n // 2)) * 2
        ring = [(r0, c0), (r0, c0 + 1), (r0, c0 + 2), (r0 + 1, c0 + 2), (r0 + 2, c0 + 2), (r0 + 2, c0 + 1), (r0 + 2, c0), (r0 + 1, c0)]
        R.polyline([V(r, c) + en * 0.03 for r, c in ring], "cyan", 0.03, 1.0, closed=True)   # follows the terrain
    for (rr, cc) in ((0, 0), (0, n), (n, 0), (n, n)):   # the whole plane stays in frame (its dark parts too)
        R.bound(V(rr, cc), 0.02)
    top = o + ex * side / 2 + en * 0.1
    bot = o + ex * side / 2 - ey * side
    R.label(top + ey * 0.32, "brightness = height", "white", 0.036)
    R.label(bot + (0, -0.3, 0), "edges = steep slopes", "amber", 0.038)
    g = grow(t, _at(p, 1, 0.6) * dur, 0.6)
    if g > 0:
        R.screen_text("still far costlier than the classic method", 0.5, 0.165 if up else 0.14, 0.034, "white", g, pill=True, weight="SemiBold")
    R.screen_text("illustration: classic Sobel on a drawn image", 0.5, 0.735 if up else 0.86, 0.028, "grey", 0.9, pill=True, weight="SemiBold")
    R.fit_box = (0.06, 0.2, 0.84, 0.705) if up else (0.05, 0.19, 0.95, 0.82)


# ------------------------------------------------------------------ 2. the classic Sobel kernels
def _kernel(R, o, K, cell, alpha, hl=0.0, title=None, tcol="white", numbers=True):
    for i in range(3):
        for j in range(3):
            w = K[i, j]
            c = "amber" if w > 0 else "cyan" if w < 0 else (0.2, 0.24, 0.32)
            x, y = o[0] + (j - 1) * cell, o[1] - (i - 1) * cell
            k = 0.45 + 0.25 * abs(w) / 2 + 0.3 * hl
            _cell(R, (0, 0, o[2]), (1, 0, 0), (0, 1, 0), x - cell * 0.46, y - cell * 0.46, x + cell * 0.46, y + cell * 0.46,
                  _mix((0.08, 0.1, 0.16), c, k), alpha)
            if numbers:
                R.label((x, y, o[2] + 0.05), f"{int(w):d}", "white", 0.03, alpha)
    if title:
        R.label((o[0], o[1] - 1.5 * cell - 0.27, o[2]), title, tcol, 0.029, alpha)


def s_sobel_kernel(R, t, dur, p):
    """The classic Sobel operator on real pixels. Top: an 8 x 8 patch of the drawn picture across the disc's left edge (grey =
    brightness 0 to 1). "at": [0] note "edge: brightness changes fast", [1] the 3 x 3 window appears, [2] the "horizontal change"
    kernel (textbook weights -1 0 1 / -2 0 2 / -1 0 1) appears and the window slides left to right, [3] the "vertical change" kernel
    (its transpose) appears and the window slides top to bottom, [4] the window settles on the edge and its 8 neighbours light up,
    [5] the weights light up and each kernel's weighted sum for that window (computed from the pixels) is shown, [6] the headline
    "classic Sobel: small, simple, cheap"."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.11, 0.29, 0.435, 0.507, 0.65, 0.733, 0.84))]
    _flatcam(R, t, dur)
    img = drawn_image(32)
    r0, c0 = 7, 0                       # 8 x 8 patch across the disc's left edge (dark to bright, left to right)
    patch = img[r0:r0 + 8, c0:c0 + 8]
    side, n = 1.95, 8
    cell = side / n
    po = np.array([0.0, 0.9, 0.0])
    _grid(R, po, side, patch, _grey, 1.0)
    path_h = [(4, cc) for cc in range(1, 7)]
    path_v = [(rr, 4) for rr in range(1, 7)]
    if t < a[3]:
        u = ease((t - a[2]) / max(0.3, a[3] - a[2] - 0.1))
        rc = path_h[min(5, int(u * 5.999))] if t >= a[2] else (4, 1)
    else:
        u = ease((t - a[3]) / max(0.3, min(1.6, a[4] - a[3] - 0.1)))
        rc = path_v[min(5, int(u * 5.999))]
    if t >= a[4]:
        rc = (4, 4)
    wa = grow(t, a[1], 0.5)
    tl = po + np.array([-side / 2, side / 2, 0])
    cx, cy = tl[0] + (rc[1] + 0.5) * cell, tl[1] - (rc[0] + 0.5) * cell
    if wa > 0:
        nb = grow(t, a[4], 0.5)
        if nb > 0:
            for i in (-1, 0, 1):
                for j in (-1, 0, 1):
                    if i or j:
                        _frame(R, (cx + j * cell, cy - i * cell, 0), cell * 0.8, cell * 0.8, "white", nb, 0.013, 0.03)
        _frame(R, (cx, cy, 0), cell * 3, cell * 3, "cyan", wa, 0.03, 0.05)
        R.label((0, po[1] + side / 2 + 0.3, 0), "3 x 3 window", "cyan", 0.032, wa)
    kc, ky = 0.46, -1.25
    hl = grow(t, a[5], 0.5)
    ea = grow(t, a[0], 0.6) * (1 - hl)
    if ea > 0.01:
        R.label((0, po[1] - side / 2 - 0.32, 0), "edge: brightness changes fast", "white", 0.032, ea)
    win = np.pad(img, 1, mode="edge")[r0 + rc[0]:r0 + rc[0] + 3, c0 + rc[1]:c0 + rc[1] + 3]
    for k, (K, name, at, x) in enumerate(((KX, "horizontal change", a[2], -0.97), (KY, "vertical change", a[3], 0.97))):
        g = grow(t, at, 0.6)
        if g > 0:
            _kernel(R, (x, ky, 0.0), K, kc, g, hl, name, "white")
            if hl > 0:
                R.label((x, po[1] - side / 2 - 0.32, 0), f"sum: {float((K * win).sum()):+.1f}", "amber", 0.032, hl)
    g6 = grow(t, a[6], 0.6)
    if g6 > 0:
        R.screen_text("classic Sobel: small, simple, cheap", 0.5, 0.165 if up else 0.14, 0.036, "green", g6, pill=True, weight="SemiBold")
    R.screen_text("pixels of a drawn image (brightness 0 to 1)", 0.5, 0.735 if up else 0.86, 0.028, "grey", 0.9, pill=True, weight="SemiBold")
    R.fit_box = (0.06, 0.2, 0.84, 0.705) if up else (0.05, 0.19, 0.95, 0.82)


# ------------------------------------------------------------------ 3. six shifted copies into one circuit
SHIFTS = [(-1, -1), (0, -1), (1, -1), (-1, 1), (0, 1), (1, 1)]


def s_sobel_circuit(R, t, dur, p):
    """How MonSobel works, schematic. Top: a 4 x 4 patch of the drawn picture and six copies of it, each shifted by one pixel
    (which shifts: illustrative), stacked in depth from "at"[0]; at "at"[1] they flow into ONE quantum circuit (six wires,
    schematic: "encode", then "weighted sums" lit at "at"[2]); at "at"[3] its output is the horizontal change of every pixel of the
    patch at once (job 1), at "at"[4] the vertical change (job 2, a separate run); at "at"[5] all output cells pulse together; at
    "at"[6] "2 separate jobs" is marked; at "at"[7] an ordinary computer combines the two into edge strength. Cell values are the
    classic Sobel values of that patch (computed), as an illustration."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.13, 0.236, 0.348, 0.528, 0.603, 0.664, 0.768, 0.882))]
    flow = grow(t, a[1] - 0.9, 1.1)   # the patch and its copies leave, and are gone as "one quantum circuit" is said
    # once the copies are inside the circuit, the view moves down to the circuit and its outputs
    R.set_camera(yaw=0.1 * math.sin(0.22 * t) - 0.05, pitch=0.07 + 0.02 * math.sin(0.3 * t), dist=6.2 - 0.9 * grow(t, a[1] + 0.6, 1.6), target=(0, -0.85 * grow(t, a[1] + 0.6, 1.6), 0))
    img = drawn_image(32)
    gx, gy, mg = sobel(img)
    r0, c0 = 11, 2                     # 4 x 4 patch on the disc's left edge
    patch = img[r0:r0 + 4, c0:c0 + 4]
    s = float(np.abs(np.stack([gx, gy])[:, r0:r0 + 4, c0:c0 + 4]).max())
    top_y, side, px = 1.5, 1.2, -0.7
    for k, (dr, dc) in reversed(list(enumerate(SHIFTS))):
        g = grow(t, a[0] + 0.12 * k, 0.5)
        if g <= 0:
            continue
        cp = img[r0 + dr:r0 + dr + 4, c0 + dc:c0 + dc + 4]
        o0 = np.array([px + 0.21 * (k + 1), top_y + 0.11 * (k + 1), -0.3 * (k + 1)])
        o1 = np.array([-1.55, 0.1 + 0.16 * (2.5 - k), 0.0])     # into the encoder, one per wire
        o = o0 * (1 - flow) + o1 * flow
        sd = side * (1 - 0.85 * flow)
        fc = g * max(0.0, 1 - 1.5 * flow)
        if fc > 0.01:
            _grid(R, o, sd, cp, _grey, fc)
            _frame(R, o, sd, sd, "violet", fc, 0.014, 0.06)
    if flow < 1:
        fa = max(0.0, 1 - 2.2 * flow)
        _grid(R, (px, top_y, 0.0), side, patch, _grey, fa)
        _frame(R, (px, top_y, 0.0), side, side, "white", fa, 0.02, 0.06)
        g = grow(t, a[0] - 0.45, 0.45) * max(0.0, 1 - 2 * flow)
        R.label((1.25, top_y + 0.95, 0), "six shifted copies", "violet", 0.032, g)
        if flow < 0.3:
            R.label((px, top_y - side / 2 - 0.25, 0.0), "image patch", "white", 0.03, 1 - flow / 0.3)
    cy = 0.1
    ca = grow(t, a[1], 0.6)
    if ca > 0:
        for k, (dr, dc) in enumerate(SHIFTS):   # the six copies, now the circuit's inputs, one per wire
            _grid(R, (-1.6, cy + 0.16 * (2.5 - k), 0.01), 0.14, img[r0 + dr:r0 + dr + 4, c0 + dc:c0 + dc + 4], _grey, ca)
        for w in range(6):
            y = cy + 0.16 * (2.5 - w)
            R.line((-1.7, y, 0), (1.55, y, 0), "grey", 0.012, 0.9 * ca)
        _cell(R, (0, 0, 0.02), (1, 0, 0), (0, 1, 0), -1.35, cy - 0.55, -0.75, cy + 0.55, (0.1, 0.18, 0.32), ca, edge="violet")
        R.label((-1.05, cy, 0.06), "encode", "violet", 0.027, ca)
        ws = grow(t, a[2], 0.6)
        _cell(R, (0, 0, 0.02), (1, 0, 0), (0, 1, 0), -0.45, cy - 0.55, 0.65, cy + 0.55, _mix((0.1, 0.14, 0.24), "amber", 0.45 * ws), ca, edge="amber" if ws > 0.5 else "grey")
        R.label((0.1, cy, 0.06), "weighted sums", "amber" if ws > 0.5 else "grey", 0.027, ca)
        for w in range(6):  # read-outs
            y = cy + 0.16 * (2.5 - w)
            _cell(R, (0, 0, 0.02), (1, 0, 0), (0, 1, 0), 1.0, y - 0.06, 1.2, y + 0.06, (0.6, 0.65, 0.75), ca)
        R.label((0, cy + 0.85, 0), "one quantum circuit (schematic)", "white", 0.032, ca)
        for k, (txt, t0, t1) in enumerate((("job 1: horizontal change", a[3], a[4]), ("job 2: vertical change", a[4], a[7]))):
            al = grow(t, t0, 0.4) * (1 - grow(t, t1, 0.4))
            if al > 0.01:
                R.label((0, cy - 0.82, 0), txt, "amber" if k == 0 else "cyan", 0.032, al)
    oy = -1.6
    merge = grow(t, a[7], 1.5)
    pulse = 1.0 + 0.7 * max(0.0, math.sin(math.pi * min(1.0, max(0.0, (t - a[5]) / 1.2))))
    for k, (G, name, at, x) in enumerate(((gx, "horizontal", a[3], -0.85), (gy, "vertical", a[4], 0.85))):
        g = grow(t, at, 0.5)
        if g <= 0 or merge > 0.98:
            continue
        xx = x * (1 - merge)
        vals = G[r0:r0 + 4, c0:c0 + 4] / s
        _grid(R, (xx, oy, 0), 1.05, vals, lambda v: _signed(v), g * (1 - merge))
        _frame(R, (xx, oy, 0), 1.05 * (1 + 0.08 * (pulse - 1)), 1.05 * (1 + 0.08 * (pulse - 1)), "amber" if k == 0 else "cyan", g * (1 - merge), 0.018 * pulse, 0.06)
        if merge < 0.3:
            R.label((xx, oy - 0.78, 0), name, "amber" if k == 0 else "cyan", 0.032, g * (1 - 3.3 * merge))
    sj = grow(t, a[6], 0.5) * (1 - merge)
    if sj > 0.01 and merge < 0.3:
        R.label((0, oy - 1.18, 0.05), "2 separate jobs", "white", 0.03, sj)
    if merge > 0:
        m = mg[r0:r0 + 4, c0:c0 + 4] / float(mg[r0:r0 + 4, c0:c0 + 4].max())
        _grid(R, (0, oy, 0.02), 1.05, m, lambda v: _mix((0.08, 0.1, 0.16), "white", v ** 0.8), merge)
        _frame(R, (0, oy, 0.02), 1.05, 1.05, "white", merge, 0.016, 0.06)
        if merge > 0.3:
            R.label((0, oy - 0.78, 0), "ordinary computer combines them", "white", 0.032, min(1.0, (merge - 0.3) / 0.4))
    R.screen_text("cell values: classic Sobel of a drawn image", 0.5, 0.735 if up else 0.86, 0.028, "grey", 0.9, pill=True, weight="SemiBold")
    R.fit_box = (0.06, 0.13, 0.84, 0.705) if up else (0.05, 0.12, 0.95, 0.82)


# ------------------------------------------------------------------ 4. tiles
def _chip(R, o, w, alpha, noise=0.0, t=0.0, seed=0):
    x, y, z = o
    _cell(R, (0, 0, z), (1, 0, 0), (0, 1, 0), x - w / 2, y - w / 2, x + w / 2, y + w / 2, (0.12, 0.16, 0.26), alpha, edge="grey")
    _cell(R, (0, 0, z + 0.01), (1, 0, 0), (0, 1, 0), x - w * 0.3, y - w * 0.3, x + w * 0.3, y + w * 0.3, (0.2, 0.3, 0.5), alpha, edge="cyan")
    for k in range(5):
        q = -w * 0.4 + k * w * 0.2
        for (a0, a1) in (((x + q, y + w / 2), (x + q, y + w / 2 + w * 0.12)), ((x + q, y - w / 2), (x + q, y - w / 2 - w * 0.12)),
                         ((x - w / 2, y + q), (x - w / 2 - w * 0.12, y + q)), ((x + w / 2, y + q), (x + w / 2 + w * 0.12, y + q))):
            R.line((*a0, z), (*a1, z), "grey", 0.012, alpha)
    if noise > 0:  # noise: flickering specks on the chip
        rng = np.random.default_rng(seed * 1000 + int(t * 8))
        for _ in range(7):
            dx, dy = rng.uniform(-0.42, 0.42, 2) * w
            R.sphere((x + dx, y + dy, z + 0.05), 0.022 * w / 0.6, "pink", alpha * noise, glow=True)


@lru_cache(maxsize=2)
def _edge_tiles(img_id=None):
    """Three 2 x 2 tiles of the 64 x 64 drawn image that sit on an edge (most contrast) in three different regions."""
    img = drawn_image(64)
    best = []
    for (r0, r1, c0, c1) in ((4, 12, 2, 14), (10, 20, 18, 30), (20, 30, 4, 16)):
        cand = [(float(np.ptp(img[2 * r:2 * r + 2, 2 * c:2 * c + 2])), r, c) for r in range(r0, r1) for c in range(c0, c1)]
        best.append(max(cand)[1:])
    return best


def s_sobel_tiles(R, t, dur, p):
    """Why images are cut into tiles. First three quantum chips with flickering noise ("noisy", "short circuits only"); at "at"[0]
    they move down and a 64 x 64 drawn image appears; at "at"[1] it is cut into 2 x 2 tiles (1,024 tiles; grid drawn); at "at"[2]
    three tiles lift out, each with its own small circuit; at "at"[3] the chips are named (the three IBM Heron processors of the tests;
    no tile is tied to a chip); at "at"[4] one tile is enlarged to show its 2 x 2 pixels."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.29, 0.4, 0.47, 0.72, 0.87))]
    _flatcam(R, t, dur)
    mv = grow(t, a[0], 1.0)
    names = ["Marrakesh", "Kingston", "Pittsburgh"]
    nm = grow(t, a[3], 0.6)
    for k in range(3):
        x0, y0, w0 = (k - 1) * 1.2, 0.2, 0.85
        x1, y1, w1 = (k - 1) * 1.25, -1.5, 0.55
        o = (x0 + (x1 - x0) * mv, y0 + (y1 - y0) * mv, 0.0)
        w = w0 + (w1 - w0) * mv
        _chip(R, o, w, 1.0, noise=1.0 - 0.6 * mv, t=t, seed=k)
        if nm > 0:
            R.label((o[0], o[1] - w / 2 - 0.28, 0), names[k], "white", 0.028, nm)
    na = 1 - mv
    if na > 0.01:
        R.label((0, 1.05, 0), "today's quantum chips", "white", 0.036, na)
        R.label((-0.7, -0.75, 0), "noisy", "pink", 0.034, na)
        R.label((0.65, -0.75, 0), "short circuits only", "white", 0.034, na)
    la = grow(t, a[2], 1.0)
    hy = -0.78
    for txt, c, al in (("each tile runs in its own circuit", "violet", la * (1 - nm)), ("tested on three IBM quantum processors", "cyan", nm)):
        if al > 0.01:
            R.label((0, hy, 0), txt, c, 0.03, al)
    ia = grow(t, a[0] + 0.3, 0.8)
    if ia > 0:
        n = 64
        img = drawn_image(n)
        side = 2.4
        o = np.array([0, 0.95, 0.0])
        _grid_rows(R, o, side, img, _grey, ia)
        cell = side / n
        ga = grow(t, a[1], 0.8)
        if ga > 0:
            for i in range(1, n // 2):
                q = -side / 2 + 2 * i * cell
                R.line((q, o[1] - side / 2, 0.05), (q, o[1] + side / 2, 0.05), "cyan", 0.0035, 0.7 * ga)
                R.line((-side / 2, o[1] + q, 0.05), (side / 2, o[1] + q, 0.05), "cyan", 0.0035, 0.7 * ga)
            R.label((0, o[1] + side / 2 + 0.27, 0), "64 x 64 image: 1,024 tiles of 2 x 2", "cyan", 0.03, ga)
        zoom = grow(t, a[4], 0.7)
        if la > 0:
            picks = _edge_tiles()               # tile (row, col) in the 32 x 32 grid of tiles, each on an edge
            for j, (tr, tc) in enumerate(picks):
                al = la * max(0.0, 1 - 3 * zoom) if j != 1 else la
                if al <= 0.01:
                    continue
                bx = o[0] - side / 2 + (2 * tc + 1) * cell
                by = o[1] + side / 2 - (2 * tr + 1) * cell
                big = 0.4 if j != 1 else 0.4 + 0.75 * zoom
                tx = bx + (-0.55 - bx) * zoom * (j == 1)
                ty = by + (o[1] - by) * zoom * (j == 1)
                tz = 0.6 * la
                sd = 2 * cell + (big - 2 * cell) * la
                blk = img[2 * tr:2 * tr + 2, 2 * tc:2 * tc + 2]
                R.line((bx, by, 0.06), (tx, ty, tz), "white", 0.008, 0.7 * al)
                gw = 0.5 * (1 - zoom * (j == 1))
                _cell(R, (0, 0, tz - 0.01), (1, 0, 0), (0, 1, 0), tx - sd / 2 - 0.05, ty - sd / 2 - 0.05, tx + sd / 2 + 0.05 + gw, ty + sd / 2 + 0.05,
                      (0.04, 0.05, 0.1), 0.95 * al, edge="cyan")
                _grid(R, (tx, ty, tz), sd, blk, _grey, al)
                _frame(R, (tx, ty, tz), sd, sd, "cyan", al, 0.014, 0.01)
                if gw > 0.05:  # its own small circuit, beside the tile
                    for w in range(3):
                        yy = ty + 0.1 - 0.1 * w
                        R.line((tx + sd / 2 + 0.05, yy, tz + 0.01), (tx + sd / 2 + gw, yy, tz + 0.01), "violet", 0.011, al)
                    _cell(R, (0, 0, tz + 0.02), (1, 0, 0), (0, 1, 0), tx + sd / 2 + 0.2, ty - 0.15, tx + sd / 2 + 0.34, ty + 0.15, (0.45, 0.38, 0.8), al)
            if zoom > 0:
                za = max(0.0, (zoom - 0.2) / 0.8)
                if za > 0:
                    R.label((0.65, o[1] + 0.15, 0.7), "one tile =", "white", 0.032, za)
                    R.label((0.65, o[1] - 0.2, 0.7), "2 x 2 pixels", "white", 0.032, za)
    R.fit_box = (0.06, 0.13, 0.84, 0.74) if up else (0.05, 0.12, 0.95, 0.86)


# ------------------------------------------------------------------ 5. the stitched image and the scores
def s_sobel_score(R, t, dur, p):
    """The test result. Top: a 64 x 64 edge picture filled in 2 x 2 tile by tile, from "at"[0] to "at"[1] (the classic Sobel result
    of the drawn image, labelled as an illustration: not the hardware's output). Below: horizontal bars on a similarity-to-classic-
    Sobel axis from 0 to 1 (starts at 0, ticks 0, 0.5, 1): "values" [hardware, ideal simulation] (default [0.82, 0.9]); the hardware
    bar grows at "at"[2], the tick "1 = exact match" lights at "at"[3], the ideal-simulation bar grows at "at"[4]."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.03, 0.2, 0.34, 0.526, 0.88))]
    hw, ideal = (list(p.get("values", [0.82, 0.9])) + [0.82, 0.9])[:2]
    _flatcam(R, t, dur)
    n = 64
    img = drawn_image(n)
    _, _, mag = sobel(img)
    mag = mag / mag.max()
    side = 2.0
    o = np.array([0, 1.2, 0.0])
    tiles = (n // 2) ** 2
    done = tiles * min(1.0, max(0.0, (t - a[0]) / max(0.5, a[1] - a[0])))
    rr, cc = np.mgrid[0:n, 0:n]
    shown = np.where((rr // 2) * (n // 2) + cc // 2 < done, mag, 0.0)
    _cell(R, (0, 0, -0.02), (1, 0, 0), (0, 1, 0), -side / 2, o[1] - side / 2, side / 2, o[1] + side / 2, (0.05, 0.06, 0.1), 1.0, edge="grey")
    _grid_rows(R, o, side, np.clip(shown * 1.2, 0, 1), lambda v: _mix((0.05, 0.06, 0.1), "white", v ** 0.8), 1.0, levels=12, skip=lambda v: v < 0.05)
    if done < tiles:
        k = int(done)
        cell = side / n
        tx = o[0] - side / 2 + (k % (n // 2)) * 2 * cell + cell
        ty = o[1] + side / 2 - (k // (n // 2)) * 2 * cell - cell
        _frame(R, (tx, ty, 0), 2 * cell * 2.5, 2 * cell * 2.5, "cyan", 1.0, 0.012, 0.05)
    R.label((0, o[1] - side / 2 - 0.25, 0), "64 x 64 pixels from 2 x 2 tiles", "white", 0.03)
    R.label((0, o[1] - side / 2 - 0.58, 0), "shown: classic Sobel result (illustration)", "grey", 0.026)
    x0, L = -1.6, 2.7
    yb = -2.15
    sa = grow(t, a[2] - 0.6, 0.6)
    if sa > 0:
        R.line((x0, yb, 0), (x0 + L, yb, 0), "grey", 0.016, sa)
        R.line((x0, -0.85, 0), (x0, yb, 0), "grey", 0.016, sa)
        ex = grow(t, a[3], 0.5)
        for v in (0.0, 0.5, 1.0):
            R.line((x0 + L * v, yb, 0), (x0 + L * v, yb - 0.1, 0), "grey", 0.014, sa)
            if v < 1 or ex < 0.99:
                R.label((x0 + L * v, yb - 0.3, 0), f"{v:g}", "grey", 0.03, sa * (1 - ex) if v == 1 else sa)
        if ex > 0:
            R.line((x0 + L, -0.85, 0.01), (x0 + L, yb, 0.01), "green", 0.014, 0.9 * ex)
            R.label((x0 + L - 0.5, yb - 0.3, 0), "1 = exact match", "green", 0.03, ex)
        R.label((0.0, -0.62, 0), "similarity to classic Sobel", "white", 0.034, sa)
    for k, (v, name, at, c, y) in enumerate(((hw, "hardware", a[2], "amber", -1.2), (ideal, "ideal simulation", a[4], "cyan", -1.8))):
        g = grow(t, at, 1.0)
        if g <= 0:
            continue
        xe = x0 + L * float(v) * g
        hh = 0.17
        _cell(R, (0, 0, 0.03), (1, 0, 0), (0, 1, 0), x0, y - hh, xe, y + hh, N.col(c), 1.0)
        R.label((x0 + 0.1 + 0.075 * len(name) / 2 + 0.15, y, 0.06), name, (0.02, 0.03, 0.06) if False else "white", 0.027, min(1.0, 2 * g))
        R.label((xe + 0.33, y, 0.06), f"{float(v):.2f}", c, 0.034, min(1.0, 3 * g - 2) if g < 1 else 1.0)
    R.fit_box = (0.06, 0.13, 0.84, 0.74) if up else (0.05, 0.12, 0.95, 0.86)


# ------------------------------------------------------------------ 6. the verdict
def s_sobel_verdict(R, t, dur, p):
    """The honest verdict, no numbers. Headline "better than classic Sobel?" and at "at"[0] its answer "No". Top card: classic Sobel
    (its 3 x 3 kernel), at "at"[1] "far cheaper on today's machines" (green). Bottom card, dimmer: the quantum method's tiles and
    circuits; at "at"[2] an arrow "a step toward" a whole image (dashed outline, "at"[3]: "whole images"); at "at"[4] "as
    fault-tolerant hardware matures" (future, grey)."""
    up = R.W < R.H
    a = [dur * _at(p, k, d) for k, d in enumerate((0.142, 0.32, 0.578, 0.72, 0.81))]
    _flatcam(R, t, dur)
    top = 0.165 if up else 0.14
    R.screen_text("better than classic Sobel?", 0.5, top, 0.04, "white", grow(t, 0.1, 0.5), pill=True)
    no = grow(t, a[0], 0.4)
    if no > 0:
        R.screen_text("No", 0.5, top + 0.048, 0.05, "red", no, pill=True)
    cy = 0.72
    _cell(R, (0, 0, -0.05), (1, 0, 0), (0, 1, 0), -1.65, cy - 0.72, 1.65, cy + 0.72, (0.06, 0.14, 0.1), 0.9, edge="green")
    _kernel(R, (-0.9, cy, 0.0), KX, 0.38, 1.0)
    R.label((0.7, cy + 0.42, 0), "classic Sobel", "white", 0.034)
    g = grow(t, a[1], 0.6)
    if g > 0:
        R.label((0.7, cy - 0.05, 0), "far cheaper", "green", 0.038, g)
        R.label((0.7, cy - 0.45, 0), "on today's machines", "green", 0.028, g)
    qy = -1.2
    _cell(R, (0, 0, -0.05), (1, 0, 0), (0, 1, 0), -1.65, qy - 0.95, 1.65, qy + 0.95, (0.08, 0.08, 0.14), 0.85, edge="grey")
    R.label((0, qy + 0.7, 0), "quantum circuits, tile by tile", "grey", 0.03)
    img = drawn_image(32)
    for j, (tr, tc) in enumerate(((4, 3), (6, 4), (9, 3))):
        x, y = -1.25 + 0.12 * j, qy + 0.3 - 0.4 * j
        _grid(R, (x, y, 0), 0.3, img[2 * tr:2 * tr + 2, 2 * tc:2 * tc + 2], _grey, 0.9)
        _frame(R, (x, y, 0), 0.3, 0.3, "cyan", 0.9, 0.01, 0.01)
        for w in range(2):
            R.line((x + 0.17, y + 0.05 - 0.1 * w, 0), (x + 0.5, y + 0.05 - 0.1 * w, 0), "violet", 0.01, 0.8)
    sg = grow(t, a[2], 0.8)
    if sg > 0:
        R.arrow((-0.55, qy - 0.05, 0.02), (-0.55 + 0.6 * sg, qy - 0.05, 0.02), "white", 0.03, sg, 0.16)
        R.label((-0.15, qy + 0.3, 0), "a step toward", "white", 0.028, sg)
    wg = grow(t, a[3], 0.6)
    if wg > 0:
        cx0, s = 0.85, 0.95
        pts = [(cx0 - s / 2, qy - s / 2 - 0.05, 0), (cx0 + s / 2, qy - s / 2 - 0.05, 0), (cx0 + s / 2, qy + s / 2 - 0.05, 0), (cx0 - s / 2, qy + s / 2 - 0.05, 0)]
        for i in range(4):  # dashed outline: not done yet
            p0, p1 = np.array(pts[i]), np.array(pts[(i + 1) % 4])
            for k in range(0, 8, 2):
                R.line(p0 + (p1 - p0) * k / 8, p0 + (p1 - p0) * (k + 1) / 8, "white", 0.014, wg)
        R.label((cx0, qy - 0.05, 0.02), "whole images", "white", 0.028, wg)
    fg = grow(t, a[4], 0.6)
    if fg > 0:
        R.label((0, qy - 0.75, 0), "as fault-tolerant hardware matures", "grey", 0.028, fg)
    for x in (-1.65, 1.65):  # the dark cards stay inside the frame too
        for y in (cy + 0.72, qy - 0.95):
            R.bound((x, y, 0), 0.02)
    R.fit_box = (0.06, 0.25, 0.84, 0.74) if up else (0.05, 0.22, 0.95, 0.86)


SCENES.update({"sobel_field": s_sobel_field, "sobel_kernel": s_sobel_kernel, "sobel_circuit": s_sobel_circuit,
               "sobel_tiles": s_sobel_tiles, "sobel_score": s_sobel_score, "sobel_verdict": s_sobel_verdict})
