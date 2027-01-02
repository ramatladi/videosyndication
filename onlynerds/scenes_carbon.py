"""Only Nerds scenes (2 Jan 2027): carbon. Registered at the end of nerd3d.py.

Carbon lattices: how the way atoms connect (topology) and the shape a sheet is bent into (geometry) shape behaviour (a review).
Every picture is an illustration and says so on screen:
- the honeycomb is real graphene geometry: every atom has three neighbours at one bond length, two sublattices (cyan and amber), zigzag rows;
- rolling bends the sheet at one curvature everywhere, so bond lengths along the sheet are kept; the tube closes when the two edges meet and the
  seam bonds appear (the repeating boundary around the tube); the scroll is an Archimedean spiral whose turns never join;
- the other sheets are schematics ("illustration, not real structures"), the Dirac cones a simple model with no numbers on the axis;
- no electron, current, band gap or metal/semiconductor outcome is drawn for the tube, ribbon or scroll (the source gives none).
"""
import math
from functools import lru_cache
import numpy as np
import nerd3d as N

SCENES = {}
ease, grow = N.ease, N.grow
A_COL, B_COL = (0.22, 0.74, 0.97), (0.98, 0.75, 0.14)       # the two sublattices
BOND = (0.62, 0.68, 0.78)
ORB_UP, ORB_DN = (0.66, 0.45, 1.0), (0.38, 0.86, 0.80)        # the two lobes of a p-z orbital
EDGE = (1.0, 0.36, 0.42)
SEAM = (0.30, 1.0, 0.55)

B = 0.25                       # bond length (world units)
A = B * math.sqrt(3)           # lattice constant


def _at(p, k, default):
    a = p.get("at") if isinstance(p.get("at"), list) else []
    return float(a[k]) if len(a) > k else default


def _note(R, text, y, size=0.034, colour="white", alpha=1.0, weight="SemiBold", pill=True):
    if alpha > 0.01:
        R.screen_text(text, 0.5, y, size, colour, alpha, pill=pill, weight=weight)


def _tag(R, anchor, at, text, colour, size=0.03, alpha=1.0, dot=0.03):
    """A label beside a thing, joined to it by a thin leader line."""
    if alpha <= 0.01 or "label" in vars(R):       # the thumbnail turns labels off: then no leader line either
        return
    R.line(anchor, at, colour, 0.008, 0.85 * alpha)
    R.sphere(anchor, dot, colour, alpha)
    R.label(at, text, colour, size, alpha)


def _swap(t, t0, length=0.4):
    """0 before t0, 1 after: for notes that give way to the next one."""
    return grow(t, t0, length)


# ------------------------------------------------------------------ the honeycomb (zigzag rows along u)
@lru_cache(maxsize=None)
def honeycomb(nu, nv):
    """Atoms of a graphene sheet nu cells around (u) and nv zigzag rows high (v): u in [0, nu*A), v upward.
    Returns (uv, sub, bonds, seam): bonds inside the flat sheet, seam bonds that join u = 0 to u = nu*A when it is rolled."""
    pts, sub = [], []
    W = nu * A
    for j in range(nv):
        for i in range(nu):
            u = ((2 * i + j) % (2 * nu)) * A / 2        # integer wrap: no atom lands a float-epsilon short of W
            pts.append((u, 1.5 * B * j)); sub.append(0)
            pts.append((u, 1.5 * B * j + B)); sub.append(1)
    uv = np.array(pts)
    bonds, seam = [], []
    for i in range(len(uv)):
        for k in range(i + 1, len(uv)):
            dv = uv[k, 1] - uv[i, 1]
            if abs(dv) > 1.01 * B:
                continue
            du = uv[k, 0] - uv[i, 0]
            if math.hypot(du, dv) < 1.05 * B:
                bonds.append((i, k))
            elif math.hypot(W - abs(du), dv) < 1.05 * B:
                seam.append((i, k))
    return uv, np.array(sub), tuple(bonds), tuple(seam)


def roll(uv, W, kappa, delta=0.0, toward=1.0, centre_u=None):
    """Bend a flat sheet (u across, v up) around a vertical axis at curvature kappa: arc length along u is kept.
    delta > 0 makes an Archimedean scroll (turns delta apart, they never join), else a cylinder. Returns xyz and outward normals."""
    u, v = uv[:, 0], uv[:, 1]
    kappa = max(kappa, 1e-5)
    R0 = 1.0 / kappa
    if delta > 0:
        c = delta / (2 * math.pi)
        s = u - (0.0 if centre_u is None else centre_u)
        th = (R0 - np.sqrt(np.maximum(R0 * R0 - 2 * c * s, 1e-9))) / c
        r = R0 - c * th
    else:
        th = kappa * (u - (W / 2 if centre_u is None else centre_u))
        r = np.full_like(u, R0)
    x = r * np.sin(th)
    z = toward * (R0 - r * np.cos(th))
    P = np.stack([x, v, z], 1)
    n = np.stack([np.sin(th), np.zeros_like(th), -toward * np.cos(th)], 1)
    return P, n


def _draw_sheet(R, P, sub, bonds, alpha=1.0, r_atom=0.075, bond_w=0.035, colours=(A_COL, B_COL), keep=None, bond_col=BOND):
    for i, k in bonds:
        if keep is not None and not (keep[i] and keep[k]):
            continue
        a = alpha if keep is None else alpha * min(keep[i], keep[k])
        if a > 0.01:
            R.line(P[i], P[k], bond_col, bond_w, 0.85 * a)
    for q, s, i in zip(P, sub, range(len(P))):
        a = alpha if keep is None else alpha * keep[i]
        if a > 0.01:
            R.sphere(q, r_atom, colours[int(s)], a)


def _lobe(R, c, n, L, w, colour, alpha):
    """One lobe of a p-z orbital: a flat ellipse along n, turned to face the camera."""
    side = np.cross(n, R.view_dir)
    ln = np.linalg.norm(side)
    side = side / ln if ln > 1e-6 else np.array([1.0, 0, 0])
    pts = [c + n * (L * math.cos(a)) + side * (w * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    R.poly(pts, colour, alpha, shade=False)


def _orbital(R, q, n, alpha, L=0.15, w=0.065):
    if alpha > 0.01:
        _lobe(R, q + n * (L + 0.02), n, L, w, ORB_UP, 0.75 * alpha)
        _lobe(R, q - n * (L + 0.02), n, L, w, ORB_DN, 0.75 * alpha)


def _rot_y(P, a):
    return P @ N.rot_y(a).T


# ------------------------------------------------------------------ scene 1: the sheet rolls into a tube (cold open)
NU, NV = 12, 10
RY = -0.95                     # height of the boundary ring
W_SHEET = NU * A


def s_carbon_roll(R, t, dur, p):
    """Cold open: a real graphene honeycomb (three neighbours per atom, two sublattices in cyan and amber) stands upright and rolls, at one
    curvature everywhere, into a nanotube; its two edges meet in front and the seam bonds snap in (green) at "at"[0], when a ring around
    the tube's circumference lights up, tagged "repeating boundary: goes round and meets itself". Notes: from the start "a carbon sheet, one
    atom thick"; at "at"[0] "rolling limits which electron states can occur"; at "at"[1] "a review: a framework"; at "at"[2] one atom's three
    bonds light up, tagged "how atoms connect"; at "at"[3] an arc around the rim is tagged "the shape it is bent into"; at "at"[4] the note
    "connections + shape  \u2192  how it behaves". Footer "illustration". No electrons or states are drawn."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.3, 0.5, 0.62, 0.78, 0.9))]
    uv, sub, bonds, seam = honeycomb(NU, NV)
    uv = uv - np.array([0, uv[:, 1].max() / 2])
    t0, t1 = 0.2, max(a[0] + 0.9, 2.8)
    r = ease((t - t0) / (t1 - t0))
    kap = r * 2 * math.pi / W_SHEET
    P, nrm = roll(uv, W_SHEET, kap, toward=1.0)
    P[:, 2] -= 1.0 / max(kap, 1e-5) * (1 - math.cos(min(math.pi, kap * W_SHEET / 2))) / 2   # keep the tube's axis near the centre
    spin = 0.13 * max(0.0, t - t1) - 0.25 * r
    P = _rot_y(P, spin)
    R.set_camera(yaw=0.0, pitch=0.30 + 0.06 * r, dist=10.5 - 3.0 * r - 0.2 * ease(t / max(dur, 0.1)), target=(0, 0, 0))
    _draw_sheet(R, P, sub, bonds)
    sa = grow(t, t1 - 0.35, 0.35)
    for i, k in seam:
        R.line(P[i], P[k], SEAM, 0.045, sa)
    # the ring around the circumference: the repeating boundary
    ra = grow(t, a[0], 0.6)
    Rt = W_SHEET / (2 * math.pi)
    ring = [np.array([Rt * 1.12 * math.sin(x), RY, Rt * 1.12 * math.cos(x)]) for x in np.linspace(0, 2 * math.pi, 48)]
    bot = uv[:, 1].min()
    if ra > 0.01:
        R.polyline(ring, SEAM, 0.04, ra, closed=True)
        _tag(R, ring[0], np.array([0.0, bot - 0.5, Rt * 1.2]), "repeating boundary", "green", 0.03, ra)
    # one atom and its three neighbours
    ca = grow(t, a[2], 0.5)
    if ca > 0.01:
        i0 = int(np.argmin(np.abs(uv[:, 0] - W_SHEET * 0.5) + np.abs(uv[:, 1] - 0.5) + 2 * sub))
        for i, k in bonds:
            if i0 in (i, k):
                R.line(P[i], P[k], "white", 0.085, ca)
        R.sphere(P[i0], 0.15, "white", ca, glow=True)
        _tag(R, P[i0], np.array([-1.05, 0.2, 1.2]), "how atoms connect", "white", 0.028, ca)
    # the shape: an arc around the top rim
    sh = grow(t, a[3], 0.6)
    if sh > 0.01:
        top = uv[:, 1].max() + 0.22
        arc = [np.array([Rt * 1.08 * math.sin(x), top, Rt * 1.08 * math.cos(x)]) for x in np.linspace(-1.9, 1.9, 24)]
        R.polyline(arc, "violet", 0.045, sh)
        R.arrow(arc[-2], arc[-1] + (arc[-1] - arc[-2]) * 1.5, "violet", 0.045, sh, head=0.16)
        _tag(R, arc[6], np.array([0.0, top + 0.6, 0.3]), "the shape it is bent into", "violet", 0.03, sh)
    _note(R, "a carbon sheet, one atom thick", 0.15, 0.04, "white", 1 - _swap(t, a[0] - 0.2), "Bold")
    _note(R, "rolled up, it limits which", 0.145, 0.034, "green", _swap(t, a[0]) * (1 - _swap(t, a[1] - 0.2)))
    _note(R, "electron states can occur", 0.19, 0.034, "green", _swap(t, a[0]) * (1 - _swap(t, a[1] - 0.2)))
    fa = _swap(t, a[1])
    _note(R, "a review: a framework", 0.145, 0.036, "white", fa, "Bold")
    _note(R, "connections + shape  \u2192  how it behaves", 0.195, 0.03, "amber", grow(t, a[4], 0.5))
    _note(R, "illustration", 0.745, 0.026, "grey", 0.9)
    R.fit_box = (0.06, 0.225, 0.84, 0.71)


# ------------------------------------------------------------------ scene 2: graphene and the Dirac cones (a simple model)
def _patch(n=4):
    """A round honeycomb patch in the plane (x, y), centred on an A atom."""
    uv, sub, bonds, _ = honeycomb(14, 12)
    c = uv[(uv[:, 0] > A * 5.9) & (uv[:, 0] < A * 6.6) & (uv[:, 1] > 1.5 * B * 5.5) & (sub == 0)][0]
    d = uv - (c + np.array([A / 2, B / 2]))             # centred on a hexagon
    keep = np.hypot(d[:, 0], d[:, 1]) < n * B * 1.02
    idx = -np.ones(len(uv), int); idx[keep] = np.arange(keep.sum())
    for _ in range(3):                      # drop rim atoms left with a single bond (ragged rim)
        deg = np.zeros(len(uv), int)
        for i, k in bonds:
            if keep[i] and keep[k]:
                deg[i] += 1; deg[k] += 1
        keep &= deg >= 2
    idx = -np.ones(len(uv), int); idx[keep] = np.arange(keep.sum())
    bb = [(idx[i], idx[k]) for i, k in bonds if keep[i] and keep[k]]
    return d[keep], sub[keep], bb, deg[keep]


def _cone_pair(R, c, alpha, rmax=0.62, h=0.62, nseg=22):
    """Two bands as cones touching at their tips (linear near the point: a simple model)."""
    rs = np.linspace(0, rmax, 5)
    th = np.linspace(0, 2 * math.pi, nseg + 1)
    for sgn, colour in ((1, (0.93, 0.93, 0.97)), (-1, (0.95, 0.45, 0.58))):     # not the sublattice colours
        for i in range(len(rs) - 1):
            for j in range(nseg):
                quad = [c + np.array([r_ * math.cos(a_), sgn * r_ / rmax * h, r_ * math.sin(a_) * 0.55])
                        for r_, a_ in ((rs[i], th[j]), (rs[i + 1], th[j]), (rs[i + 1], th[j + 1]), (rs[i], th[j + 1]))]
                R.poly(quad, colour, 0.72 * alpha, edge="white")


def s_carbon_dirac(R, t, dur, p):
    """Graphene, the reference: an upright honeycomb patch (grey at first) fills the top half; at "at"[0] the atoms take their two sublattice
    colours, tagged "honeycomb"; at "at"[1] one atom and its three bonds light up, tagged "3 neighbors"; at "at"[2] the note "a simple model";
    at "at"[3] a p-z orbital (two lobes sticking out of the sheet) grows on every atom, one tagged "one p-z orbital per atom"; at "at"[4]
    two pairs of energy cones (upper band white, lower band rose) on a flat momentum plane (grid lines, tagged "momentum space", so K and K\u2032 do not read as places in the lattice) rise below, touching at their tips, tagged "two bands meet"; at "at"[5]
    the left point is labelled "K", at "at"[6] the right "K\u2032". An energy arrow with no numbers. Footer "simple model, illustration"."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.13, 0.27, 0.42, 0.52, 0.66, 0.82, 0.9))]
    R.set_camera(yaw=0.18 * math.sin(0.15 * t), pitch=0.16, dist=8.4 - 0.5 * ease(t / max(dur, 0.1)), target=(0, 0.1, 0))
    d, sub, bb, deg = _patch(2.7)
    d = d * 1.85
    tilt = N.rot_x(-0.55)
    P = np.stack([d[:, 0], d[:, 1], np.zeros(len(d))], 1) @ tilt.T + np.array([0, 1.45, 0])
    nrm = np.array([0, 0, 1.0]) @ tilt.T
    ka = grow(t, a[0], 0.6)
    cols = []
    for s in sub:
        cc = A_COL if s == 0 else B_COL
        cols.append(tuple(g + (c_ - g) * ka for g, c_ in zip((0.7, 0.7, 0.75), cc)))
    for i, k in bb:
        R.line(P[i], P[k], BOND, 0.05, 0.85)
    for q, c_ in zip(P, cols):
        R.sphere(q, 0.115, c_, 1.0)
    if ka > 0.01:
        _tag(R, P[int(np.argmax(P[:, 0] - P[:, 1]))], np.array([1.35, 2.75, 0.4]), "honeycomb", "cyan", 0.03, ka)
    na = grow(t, a[1], 0.5)
    if na > 0.01:
        i0 = 0 if np.hypot(*d[0]) < 1e-6 else int(np.argmin(np.hypot(d[:, 0], d[:, 1])))
        for i, k in bb:
            if i0 in (i, k):
                R.line(P[i], P[k], "white", 0.08, na)
        R.sphere(P[i0], 0.16, "white", na)
        _tag(R, P[i0] + np.array([0, -0.05, 0]), np.array([-1.5, 0.35, 0.5]), "3 neighbors", "white", 0.03, na)
    oa = grow(t, a[3], 0.8)
    if oa > 0.01:
        for q in P:
            _orbital(R, q, nrm, 0.85 * oa, L=0.17, w=0.07)
        j = int(np.argmax(-P[:, 0] + P[:, 1]))
        _tag(R, P[j] + nrm * 0.36, np.array([-0.8, 2.95, 0.4]), "one p-z orbital per atom", "violet", 0.028, oa)
    ca = grow(t, a[4], 0.8)
    if ca > 0.01:
        cy = -1.05 - 0.4 * (1 - ca)
        pw, pd = 1.75, 0.6                       # the momentum plane through the touching points
        for zz in np.linspace(-pd, pd, 5):
            R.line(np.array([-pw, cy, zz]), np.array([pw, cy, zz]), (0.55, 0.65, 0.95), 0.008, 0.55 * ca)
        for xx in np.linspace(-pw, pw, 9):
            R.line(np.array([xx, cy, -pd]), np.array([xx, cy, pd]), (0.55, 0.65, 0.95), 0.008, 0.55 * ca)
        R.label(np.array([0.0, cy + 0.1, -pd]), "momentum space", (0.6, 0.7, 1.0), 0.02, ca)   # on the grid, between the cones
        for x, lab, k in ((-0.95, "K", 5), (0.95, "K\u2032", 6)):
            c = np.array([x, cy, 0])
            _cone_pair(R, c, ca)
            R.sphere(c, 0.06, "white", ca)
            la = grow(t, a[k], 0.5)
            _tag(R, c + np.array([0, -0.02, 0.35]), c + np.array([0, -0.98, 0.35]), lab, "white", 0.042, la, dot=0.045)
        R.arrow(np.array([-1.95, cy - 0.7, 0]), np.array([-1.95, cy + 0.8, 0]), "white", 0.02, ca, head=0.14)
        R.label(np.array([-1.95, cy + 1.0, 0]), "energy", "white", 0.026, ca)
        R.label(np.array([0.0, cy + 0.95, 0]), "two bands meet", "amber", 0.03, ca)
    _note(R, "graphene: the reference", 0.145, 0.04, "white", 1.0, "Bold")
    _note(R, "a simple model", 0.2, 0.032, "violet", grow(t, a[2], 0.5))
    _note(R, "simple model, illustration", 0.745, 0.026, "grey", 0.9)
    R.fit_box = (0.06, 0.235, 0.84, 0.725)


# ------------------------------------------------------------------ scene 3: other carbon sheets (schematics)
def _clip(P, bonds, half):
    keep = (np.abs(P[:, 0]) < half) & (np.abs(P[:, 1]) < half)
    idx = -np.ones(len(P), int); idx[keep] = np.arange(keep.sum())
    return P[keep], [(idx[i], idx[k]) for i, k in bonds if keep[i] and keep[k]], keep


@lru_cache(maxsize=None)
def _linkers(half=0.9):
    """Hexagons on a triangular lattice joined by straight two-atom chains (acetylenic linkers), triangular pores between (schematic)."""
    L, rh = 0.62, 0.11
    hexes, pts, kinds, bonds = [], [], [], []
    rng = range(-3, 4)
    centres = {}
    for i in rng:
        for j in rng:
            c = np.array([i * L + j * L / 2, j * L * math.sqrt(3) / 2])
            if np.max(np.abs(c)) > half + 0.3:
                continue
            base = len(pts)
            centres[(i, j)] = base
            for k in range(6):
                ang = k * math.pi / 3
                pts.append(c + rh * np.array([math.cos(ang), math.sin(ang)])); kinds.append(0)
            for k in range(6):
                bonds.append((base + k, base + (k + 1) % 6))
    for (i, j), base in centres.items():
        for k, (di, dj) in enumerate(((1, 0), (0, 1), (-1, 1))):
            o = centres.get((i + di, j + dj))
            if o is None:
                continue
            v0, v1 = pts[base + k], pts[o + (k + 3) % 6]
            prev = base + k
            for f in (1 / 3, 2 / 3):
                pts.append(v0 + (v1 - v0) * f); kinds.append(1)
                bonds.append((prev, len(pts) - 1)); prev = len(pts) - 1
            bonds.append((prev, o + (k + 3) % 6))
    P = np.array(pts)
    P2, b2, keep = _clip(P, bonds, half)
    pore = np.array([[L / 2, L * math.sqrt(3) / 6]]) + np.array([[0, 0]])
    return P2, tuple(b2), np.array(kinds)[keep], pore[0]


@lru_cache(maxsize=None)
def _rings48(half=0.9):
    """Squares and octagons (every atom three-bonded): unusual rings, schematic."""
    s = 0.44
    d = s / (2 + math.sqrt(2))
    pts, bonds, at = [], [], {}
    for i in range(-3, 4):
        for j in range(-3, 4):
            c = np.array([i * s, j * s])
            for k, off in enumerate(((d, 0), (0, d), (-d, 0), (0, -d))):
                at[(i, j, k)] = len(pts); pts.append(c + np.array(off))
            for k in range(4):
                bonds.append((at[(i, j, k)], at[(i, j, (k + 1) % 4)]))
    for i in range(-3, 4):
        for j in range(-3, 4):
            if (i + 1, j, 2) in at:
                bonds.append((at[(i, j, 0)], at[(i + 1, j, 2)]))
            if (i, j + 1, 3) in at:
                bonds.append((at[(i, j, 1)], at[(i, j + 1, 3)]))
    P2, b2, _ = _clip(np.array(pts), bonds, half)
    return P2, tuple(b2), s, d


@lru_cache(maxsize=None)
def _cage(n=28):
    """Points on a small sphere (a cage, drawn schematically) and the short bonds between near points."""
    k = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * k / n)
    th = math.pi * (1 + 5 ** 0.5) * k
    P = np.stack([np.cos(th) * np.sin(phi), np.cos(phi), np.sin(th) * np.sin(phi)], 1)
    D = np.linalg.norm(P[:, None] - P[None], axis=2)
    cut = np.sort(D, 1)[:, 3].mean() * 1.02
    bonds = tuple((i, j) for i in range(n) for j in range(i + 1, n) if D[i, j] < cut)
    return P, bonds


def _seg_cross(p1, p2, p3, p4):
    d = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    d1, d2, d3, d4 = d(p3, p4, p1), d(p3, p4, p2), d(p1, p2, p3), d(p1, p2, p4)
    return (d1 * d2 < 0) and (d3 * d4 < 0)


def _crossings(P, bonds):
    n = 0
    for x in range(len(bonds)):
        i, j = bonds[x]
        for y in range(x + 1, len(bonds)):
            k, l = bonds[y]
            if len({i, j, k, l}) == 4 and _seg_cross(P[i], P[j], P[k], P[l]):
                n += 1
    return n


@lru_cache(maxsize=None)
def _disorder(half=0.9):
    """A continuous random network (schematic, not a real structure): a honeycomb given several Stone-Wales bond rotations (each turns
    one bond by 90 degrees and re-bonds its four neighbours, making two 5-rings and two 7-rings), relaxed with springs and jittered a little.
    Every atom keeps three bonds (only the clip edge cuts bonds) and no two bonds cross (checked)."""
    rng = np.random.default_rng(5)
    uv, sub, bonds0, _ = honeycomb(11, 11)
    P = (uv - uv.mean(0)) * (0.19 / B)
    b0 = 0.19
    nb = {i: set() for i in range(len(P))}
    for i, k in bonds0:
        nb[i].add(k); nb[k].add(i)
    used = set()
    order = rng.permutation(len(bonds0))
    done = 0
    for x in order:
        i, j = bonds0[x]
        if done >= 9:
            break
        if np.max(np.abs(P[i])) > half * 0.8 or len(nb[i]) != 3 or len(nb[j]) != 3 or j not in nb[i]:
            continue
        zone = {i, j} | nb[i] | nb[j]
        if zone & used:
            continue
        a = list(nb[i] - {j}); b = list(nb[j] - {i})
        m = (P[i] + P[j]) / 2
        rot = np.array([[0, -1], [1, 0]])
        pi, pj = m + (P[i] - m) @ rot.T, m + (P[j] - m) @ rot.T
        best = None
        four = a + b
        for keep_i in ((0, 1), (0, 2), (0, 3), (1, 2), (1, 3), (2, 3)):
            ni = [four[q] for q in keep_i]; nj = [four[q] for q in range(4) if q not in keep_i]
            if set(ni) == set(a) or set(ni) == set(b):
                continue                                  # that would be no rotation at all
            cost = sum(np.linalg.norm(P[q] - pi) for q in ni) + sum(np.linalg.norm(P[q] - pj) for q in nj)
            if best is None or cost < best[0]:
                best = (cost, ni, nj)
        _, ni, nj = best
        for q in a:
            nb[i].discard(q); nb[q].discard(i)
        for q in b:
            nb[j].discard(q); nb[q].discard(j)
        for q in ni:
            nb[i].add(q); nb[q].add(i)
        for q in nj:
            nb[j].add(q); nb[q].add(j)
        P[i], P[j] = pi, pj
        used |= zone
        done += 1
    bonds = sorted({(min(i, k), max(i, k)) for i in nb for k in nb[i]})
    Bi = np.array(bonds)
    edge = np.array([len(nb[i]) < 3 for i in range(len(P))])
    for _ in range(400):                                  # springs to one bond length, soft push between atoms not bonded
        F = np.zeros_like(P)
        d = P[Bi[:, 1]] - P[Bi[:, 0]]
        L = np.linalg.norm(d, axis=1)[:, None]
        f = (L - b0) * d / L * 0.25
        np.add.at(F, Bi[:, 0], f); np.add.at(F, Bi[:, 1], -f)
        D = P[:, None] - P[None]
        R2 = np.linalg.norm(D, axis=2) + np.eye(len(P))
        push = np.clip(1.55 * b0 - R2, 0, None)
        for i, k in bonds:
            push[i, k] = push[k, i] = 0
        F += (D / R2[..., None] * push[..., None]).sum(1) * 0.08
        F[edge] *= 0.3
        P = P + F
    P = P + rng.normal(0, 0.008, P.shape)
    P2, b2, keep = _clip(P, bonds, half)
    for _ in range(3):                                    # no loose ends at the clip edge
        deg = np.zeros(len(P2), int)
        for i, k in b2:
            deg[i] += 1; deg[k] += 1
        ok = deg >= 2
        idx = -np.ones(len(P2), int); idx[ok] = np.arange(ok.sum())
        P2, b2 = P2[ok], [(idx[i], idx[k]) for i, k in b2 if ok[i] and ok[k]]
    assert _crossings(P2, b2) == 0, "bonds of the disordered network cross"
    return P2, tuple(b2)


PANELS = [(-1.08, 1.05), (1.08, 1.05), (-1.08, -1.2), (1.08, -1.2)]
HALF = 0.88


def _flat(P2, c, z=0.0):
    return np.stack([P2[:, 0] + c[0], P2[:, 1] + c[1], np.full(len(P2), z)], 1)


def s_carbon_variants(R, t, dur, p):
    """Other carbon sheets, four schematic panels ("illustration, not real structures") in a 2 x 2 grid. From the start each panel holds a faint
    honeycomb (the pattern being broken); on its word a panel turns into: at "at"[0] hexagons joined by straight linkers, "acetylenic linkers";
    at "at"[1] the linker atoms light up green, tagged "short straight carbon chains"; at "at"[2] one pore is shaded and tagged "pore"; at
    "at"[3] squares and octagons, "unusual rings"; at "at"[4] small cages joined in a grid, "fullerene units"; at "at"[5] a shaken,
    re-bonded network, "disordered network". Note "other sheets break the pattern"."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.25, 0.38, 0.52, 0.66, 0.78, 0.88))]
    R.set_camera(yaw=0.12 * math.sin(0.17 * t), pitch=0.08, dist=8.3 - 0.4 * ease(t / max(dur, 0.1)), target=(0, -0.05, 0))
    d, sub, bb, _ = _patch(6)
    hp = d * (0.19 / B)
    Hp, Hb, _ = _clip(hp, bb, HALF)
    starts = (a[0], a[3], a[4], a[5])
    for n, c in enumerate(PANELS):
        g = grow(t, starts[n], 0.7)
        frame = [np.array([c[0] + x * (HALF + 0.08), c[1] + y * (HALF + 0.08), -0.02]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        R.polyline(frame, (0.35, 0.45, 0.6), 0.012, 0.8, closed=True)
        if g < 0.99:
            Q = _flat(Hp, c)
            for i, k in Hb:
                R.line(Q[i], Q[k], BOND, 0.022, 0.35 * (1 - g))
            for q in Q:
                R.sphere(q, 0.045, (0.55, 0.6, 0.7), 0.35 * (1 - g))
    # 1: linkers and pores
    g = grow(t, a[0], 0.7)
    if g > 0.01:
        P2, b2, kinds, pore = _linkers(HALF)
        Q = _flat(P2, PANELS[0])
        la = grow(t, a[1], 0.5)
        for i, k in b2:
            R.line(Q[i], Q[k], BOND, 0.022, 0.9 * g)
        for q, kd in zip(Q, kinds):
            cc = A_COL if kd == 0 else tuple(x + (y - x) * la for x, y in zip(A_COL, SEAM))
            R.sphere(q, 0.045 if kd == 0 else 0.045 + 0.012 * la, cc, g)
        pa = grow(t, a[2], 0.5)
        if pa > 0.01:
            pc = np.array([PANELS[0][0] + pore[0], PANELS[0][1] + pore[1], 0.01])
            tri = [pc + 0.16 * np.array([math.cos(x), math.sin(x), 0]) for x in (math.pi / 2, math.pi / 2 + 2.094, math.pi / 2 + 4.189)]
            R.poly(tri, (0.9, 0.9, 1.0), 0.35 * pa, shade=False)
            _tag(R, pc, np.array([0.15, 2.3, 0.2]), "pore", "white", 0.028, pa)
        if la > 0.01:
            pairs = [(i, k) for i, k in b2 if kinds[i] == 1 and kinds[k] == 1]
            ctr = np.array([PANELS[0][0] - 0.1, PANELS[0][1] + 0.3, 0])
            i, k = min(pairs, key=lambda e: np.linalg.norm((Q[e[0]] + Q[e[1]]) / 2 - ctr))
            R.line(Q[i], Q[k], "white", 0.045, la)                   # one whole linker: two atoms in a straight chain
            for q in (Q[i], Q[k]):
                R.sphere(q + np.array([0, 0, 0.02]), 0.07, "white", la, glow=True)
            _tag(R, (Q[i] + Q[k]) / 2 + np.array([0, 0, 0.05]), np.array([-0.45, 2.72, 0.2]), "short straight carbon chains", "green", 0.026, la)
        R.label(np.array([PANELS[0][0], PANELS[0][1] - HALF - 0.28, 0]), "acetylenic linkers", "cyan", 0.028, g)
    # 2: unusual rings
    g = grow(t, a[3], 0.7)
    if g > 0.01:
        P2, b2, s, dd = _rings48(HALF)
        Q = _flat(P2, PANELS[1])
        for i, k in b2:
            R.line(Q[i], Q[k], BOND, 0.022, 0.9 * g)
        for q in Q:
            R.sphere(q, 0.045, "violet", g)
        c = np.array([PANELS[1][0], PANELS[1][1], 0.01])
        R.poly([c + np.array([dd * math.cos(x), dd * math.sin(x), 0]) for x in (0, math.pi / 2, math.pi, 1.5 * math.pi)], "amber", 0.6 * g, shade=False)
        R.label(np.array([PANELS[1][0], PANELS[1][1] - HALF - 0.28, 0]), "unusual rings", "violet", 0.028, g)
    # 3: fullerene units
    g = grow(t, a[4], 0.7)
    if g > 0.01:
        P, cb = _cage()
        rr, sp = 0.2, 0.58
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                c = np.array([PANELS[2][0] + i * sp, PANELS[2][1] + j * sp, 0])
                Q = _rot_y(P, 0.3 * t + i) * rr + c
                for x, y in cb:
                    R.line(Q[x], Q[y], BOND, 0.012, 0.8 * g)
                for q in Q:
                    R.sphere(q, 0.022, "amber", g)
                if i < 1:
                    R.line(c + np.array([rr, 0.03, 0]), c + np.array([sp - rr, 0.03, 0]), "white", 0.016, 0.8 * g)
                if j < 1:
                    R.line(c + np.array([0.03, rr, 0]), c + np.array([0.03, sp - rr, 0]), "white", 0.016, 0.8 * g)
        R.label(np.array([PANELS[2][0], PANELS[2][1] - HALF - 0.28, 0]), "fullerene units", "amber", 0.028, g)
    # 4: disordered
    g = grow(t, a[5], 0.7)
    if g > 0.01:
        P2, b2 = _disorder(HALF)
        Q = _flat(P2, PANELS[3])
        for i, k in b2:
            R.line(Q[i], Q[k], BOND, 0.022, 0.9 * g)
        for q in Q:
            R.sphere(q, 0.045, "green", g)
        R.label(np.array([PANELS[3][0], PANELS[3][1] - HALF - 0.28, 0]), "disordered network", "green", 0.028, g)
    _note(R, "other carbon sheets", 0.145, 0.04, "white", 1.0, "Bold")
    _note(R, "break the honeycomb pattern", 0.195, 0.032, "white", 1.0)
    _note(R, "illustration, not real structures", 0.745, 0.026, "grey", 0.9)
    R.fit_box = (0.06, 0.225, 0.84, 0.725)


# ------------------------------------------------------------------ scene 4: reported in experiments (the four kinds, lit as named)
PANEL_COL = ("cyan", "violet", "amber", "green")
PANEL_CAP = ("linkers", "unusual rings", "fullerene units", "disordered")
NAMES = [("graphdiyne films", None, 0), ("metallic biphenylene network", None, 1), ("graphenylene", None, 1),
         ("amorphous carbon monolayer", None, 3), ("covalently bonded fullerene", "monolayer network", 2)]


def _variant(R, n, c, k, alpha, t):
    """One of the four schematic sheets of scene 3, drawn small: 0 linkers, 1 unusual rings, 2 fullerene units, 3 disordered network."""
    if alpha <= 0.01:
        return
    c = np.array([c[0], c[1], 0.0])
    if n == 2:
        P, cb = _cage()
        rr, sp = 0.2 * k, 0.58 * k
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                cc = c + np.array([i * sp, j * sp, 0])
                Q = _rot_y(P, 0.3 * t + i) * rr + cc
                for x, y in cb:
                    R.line(Q[x], Q[y], BOND, 0.012 * k, 0.8 * alpha)
                for q in Q[::2]:
                    R.sphere(q, 0.03 * k, "amber", alpha)
                if i < 1:
                    R.line(cc + np.array([rr, 0, 0]), cc + np.array([sp - rr, 0, 0]), "white", 0.02 * k, 0.8 * alpha)
                if j < 1:
                    R.line(cc + np.array([0, rr, 0]), cc + np.array([0, sp - rr, 0]), "white", 0.02 * k, 0.8 * alpha)
        return
    if n == 0:
        P2, b2, kinds, _ = _linkers(HALF)
        cols = [A_COL if kd == 0 else SEAM for kd in kinds]
    elif n == 1:
        P2, b2, _, _ = _rings48(HALF)
        cols = ["violet"] * len(P2)
    else:
        P2, b2 = _disorder(HALF)
        cols = ["green"] * len(P2)
    Q = np.stack([P2[:, 0] * k, P2[:, 1] * k, np.zeros(len(P2))], 1) + c
    for i, j in b2:
        R.line(Q[i], Q[j], BOND, 0.03 * k, 0.9 * alpha)
    for q, cc in zip(Q, cols):
        R.sphere(q, 0.06 * k, cc, alpha)


def s_carbon_reported(R, t, dur, p):
    """What experiments have reported: the four schematic kinds of sheet from the scene before stay on screen, small, in a 2 x 2 grid
    ("illustration, not real structures"), and below them a list of the five names in the order said (not ranked, no evidence bars, no
    property drawn). Each name is written in its kind's colour; on its word ("at"[0..4]) it appears and the panel of its kind lights up in its colour: graphdiyne films ->
    linkers; metallic biphenylene network and graphenylene -> unusual rings; amorphous carbon monolayer -> disordered; covalently bonded
    fullerene monolayer network (two lines) -> fullerene units. At "at"[5] "the evidence varies", at "at"[6] "and how precisely each
    structure is known"; then no panel is singled out. Header "reported in experiments"."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.08, 0.2, 0.36, 0.45, 0.58, 0.78, 0.86))]
    R.set_camera(yaw=0.06 * math.sin(0.2 * t), pitch=0.05, dist=8.0, target=(0, 0, 0))
    cur = None
    for n in range(5):
        if t >= a[n]:
            cur = n
    if t >= a[5]:
        cur = None
    k, px, py0, py1 = 0.7, 0.82, 2.58, 1.2
    centres = [(-px, py0), (px, py0), (px, py1), (-px, py1)]      # linkers, rings, cages, disordered
    lit_kind = NAMES[cur][2] if cur is not None else None
    for kind, c in enumerate(centres):
        on = (lit_kind == kind)
        g = grow(t, a[cur], 0.4) if on else 0.0
        al = 0.45 + 0.55 * g if lit_kind is not None else 0.9
        _variant(R, kind, c, k, al, t)
        h = HALF * k + 0.05
        frame = [np.array([c[0] + x * h, c[1] + y * h, -0.02]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        R.polyline(frame, N.col(PANEL_COL[kind]) if on else (0.35, 0.45, 0.6), 0.012 + 0.02 * g, 0.8 + 0.2 * g, closed=True)
    hw, hh = 2.1, 0.2
    ys = [0.16, -0.34, -0.84, -1.34, -2.1]
    for n, (name, second, kind) in enumerate(NAMES):
        y = ys[n]
        g = grow(t, a[n], 0.5)
        tall = hh * (2.6 if second else 1.0)
        on = (cur == n)
        bar = [np.array([x * hw, y + yy * tall, -0.05]) for x, yy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        R.poly(bar, (0.13, 0.2, 0.34), (0.3 + 0.5 * g), edge=PANEL_COL[kind] if on else "grey")
        if g > 0.01:
            if second:
                R.label(np.array([0.0, y + 0.24, 0.02]), name, PANEL_COL[kind], 0.028, g)
                R.label(np.array([0.0, y - 0.24, 0.02]), second, PANEL_COL[kind], 0.028, g)
            else:
                R.label(np.array([0.0, y, 0.02]), name, PANEL_COL[kind], 0.028, g)
    _note(R, "reported in experiments", 0.145, 0.04, "white", 1.0, "Bold")
    _note(R, "the evidence varies", 0.655, 0.034, "amber", grow(t, a[5], 0.5))
    _note(R, "and how precisely each structure is known", 0.7, 0.028, "amber", grow(t, a[6], 0.5))
    _note(R, "illustration: types of structure, not real structures", 0.745, 0.024, "grey", 0.9)
    R.fit_box = (0.06, 0.185, 0.81, 0.63)


# ------------------------------------------------------------------ scene 5: topology and geometry
@lru_cache(maxsize=None)
def _strip(nu=9, nv=5, pore=True):
    uv, sub, bonds, _ = honeycomb(nu, nv)
    uv = uv - (uv.max(0) + uv.min(0)) / 2
    # unwrap the zigzag rows so the patch is a parallelogram-free rectangle
    keep = np.ones(len(uv), bool)
    pc = None
    if pore:
        rc = _rings_of(uv, tuple(bonds))
        pc = rc[int(np.argmin(np.hypot(rc[:, 0] - 0.9, rc[:, 1] + 0.1)))]
        ring = np.abs(np.hypot(uv[:, 0] - pc[0], uv[:, 1] - pc[1]) - B) < 0.02
        keep[ring] = False
    idx = -np.ones(len(uv), int); idx[keep] = np.arange(keep.sum())
    bb = tuple((idx[i], idx[k]) for i, k in bonds if keep[i] and keep[k])
    return uv[keep], sub[keep], bb, pc


def _rings_of(uv, bb):
    """Centres of the hexagons of a patch (points with six atoms at one bond length)."""
    out = []
    cand = uv[:, None, :] + np.array([[0, B], [A / 2, B / 2], [-A / 2, B / 2]])[None] * 1.0
    for c in cand.reshape(-1, 2):
        if np.sum(np.abs(np.hypot(uv[:, 0] - c[0], uv[:, 1] - c[1]) - B) < 0.02) == 6:
            out.append(c)
    return np.unique(np.round(np.array(out), 4), axis=0)


def s_carbon_terms(R, t, dur, p):
    """Two words, two upright honeycomb patches. Top "TOPOLOGY": at "at"[0] the heading; at "at"[1] every bond lights up ("which atoms
    connect"); at "at"[2] two rings are shaded and the bond they share glows ("rings share bonds"); at "at"[3] six missing atoms (empty outlines, the
    bonds around kept) are a "pore"; at "at"[4] the atoms take two colours ("2 sublattices"). Bottom "GEOMETRY": at "at"[5] the heading; at "at"[6] a bond gets a
    double arrow ("bond length"), at "at"[7] an arc ("angle"), at "at"[8] the patch stretches sideways with arrows ("strain"), at "at"[9] it
    bends ("curvature"). At "at"[10] the note "structural topology \u2260 topology of electronic bands: separate ideas". Footer "illustration"."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.1, 0.17, 0.25, 0.34, 0.4, 0.5, 0.56, 0.6, 0.64, 0.68, 0.76))]
    R.set_camera(yaw=0.1 * math.sin(0.15 * t), pitch=0.1, dist=8.6, target=(0, -0.05, 0))
    uv, sub, bb, pc = _strip(8, 4, True)
    # ---- topology
    C1 = np.array([0, 1.6, 0])
    T = np.stack([uv[:, 0], uv[:, 1], np.zeros(len(uv))], 1) + C1
    ta = grow(t, a[0], 0.5)
    ca = grow(t, a[1], 0.5) * (1 - 0.6 * grow(t, a[2], 0.5))
    sl = grow(t, a[4], 0.6)
    for i, k in bb:
        R.line(T[i], T[k], tuple(x + (1 - x) * ca for x in BOND), 0.035 + 0.015 * ca, 0.9)
    for q, s in zip(T, sub):
        cc = A_COL if s == 0 else B_COL
        R.sphere(q, 0.075, tuple(g + (c_ - g) * sl for g, c_ in zip((0.72, 0.72, 0.78), cc)), 1.0)
    ra = grow(t, a[2], 0.5)
    if ra > 0.01:
        rc = _rings_of(uv, bb)
        rc = rc[np.argsort(np.hypot(rc[:, 0] + 1.0, rc[:, 1] - 0.2))[:1]]
        c0 = rc[0]
        c1 = c0 + np.array([A, 0])
        for c in (c0, c1):
            hexa = [np.array([c[0] + B * math.sin(x), c[1] + B * math.cos(x), -0.01]) + C1 for x in np.arange(6) * math.pi / 3]
            R.poly(hexa, (0.6, 0.9, 1.0), 0.35 * ra, shade=False)
        m = (c0 + c1) / 2
        e0, e1 = np.array([m[0], m[1] + B / 2, 0.02]) + C1, np.array([m[0], m[1] - B / 2, 0.02]) + C1
        R.line(e0, e1, "white", 0.075, ra)
        _tag(R, (e0 + e1) / 2, C1 + np.array([-1.45, 0.9, 0.3]), "rings share bonds", "white", 0.027, ra)
    if ca > 0.01 or grow(t, a[1], 0.5) > 0.01:
        R.label(C1 + np.array([1.4, 0.9, 0.3]), "which atoms connect", "white", 0.027, grow(t, a[1], 0.5))
    pa = grow(t, a[3], 0.5)
    if pa > 0.01:
        pp = np.array([pc[0], pc[1], -0.01]) + C1
        for x in np.arange(6) * math.pi / 3:                     # the missing atoms, drawn as empty outlines; the bonds around stay
            g0 = pp + np.array([B * math.sin(x), B * math.cos(x), 0.01])
            R.polyline([g0 + 0.075 * np.array([math.cos(y), math.sin(y), 0]) for y in np.linspace(0, 2 * math.pi, 12, endpoint=False)], "white", 0.01, 0.75 * pa, closed=True)
        _tag(R, pp + np.array([0.1, -0.1, 0.02]), C1 + np.array([1.45, -0.9, 0.3]), "pore", "white", 0.027, pa)
    if sl > 0.01:
        lab = C1 + np.array([-1.45, -0.9, 0.3])
        low = np.argsort(T[:, 1] + 0.3 * (T[:, 0] - C1[0]))
        ia = next(q for q in low if sub[q] == 0); ib = next(q for q in low if sub[q] == 1)
        for q, cc in ((ia, A_COL), (ib, B_COL)):
            R.line(T[q], lab + np.array([0, 0.08, -0.3]), cc, 0.01, 0.85 * sl)
            R.sphere(T[q], 0.1, cc, sl)
        R.label(lab, "2 sublattices", "amber", 0.027, sl)
    R.label(C1 + np.array([0, 1.62, 0]), "TOPOLOGY", "cyan", 0.034, ta)
    # ---- geometry
    C2 = np.array([0, -1.45, 0])
    ga = grow(t, a[5], 0.5)
    st = 1 + 0.1 * grow(t, a[8], 0.8)
    bend = grow(t, a[9], 1.0)
    uv2, sub2, bb2, _ = _strip(8, 4, False)
    Q, _ = roll(np.stack([uv2[:, 0] * st, uv2[:, 1]], 1), 0.0, 0.32 * bend + 1e-5, toward=1.0, centre_u=0.0)
    Q = _rot_y(Q, -0.45 * bend) + C2
    for i, k in bb2:
        R.line(Q[i], Q[k], BOND, 0.035, 0.9 * (0.4 + 0.6 * ga))
    for q in Q:
        R.sphere(q, 0.075, (0.72, 0.72, 0.78), 0.4 + 0.6 * ga)
    i0 = int(np.argmin(np.hypot(uv2[:, 0] + 0.35, uv2[:, 1] - 0.1) + 2 * (sub2 != 1)))
    nb = [k if i == i0 else i for i, k in bb2 if i0 in (i, k)]
    lo = [k for k in nb if uv2[k, 1] < uv2[i0, 1] - 0.1]       # the vertical bond below the atom
    up = [k for k in nb if k not in lo]                          # the two bonds above: the angle between them
    la = grow(t, a[6], 0.5)
    if la > 0.01 and lo:
        j = lo[0]
        off = np.array([-0.12, 0, 0.03])
        R.arrow(Q[i0] + off, Q[j] + off, "amber", 0.02, la, head=0.07)
        R.arrow(Q[j] + off, Q[i0] + off, "amber", 0.02, la, head=0.07)
        _tag(R, (Q[i0] + Q[j]) / 2 + off, C2 + np.array([-1.45, 0.9, 0.3]), "bond length", "amber", 0.027, la)
    aa = grow(t, a[7], 0.5)
    if aa > 0.01 and len(up) >= 2:
        v1, v2 = Q[up[0]] - Q[i0], Q[up[1]] - Q[i0]
        arc = [Q[i0] + (v1 * (1 - f) + v2 * f) / np.linalg.norm(v1 * (1 - f) + v2 * f) * 0.13 + np.array([0, 0, 0.03]) for f in np.linspace(0, 1, 10)]
        R.polyline(arc, "violet", 0.025, aa)
        _tag(R, arc[5], C2 + np.array([-1.45, -0.9, 0.3]), "angle", "violet", 0.027, aa)
    sa = grow(t, a[8], 0.5)
    if sa > 0.01:
        xm = Q[:, 0].max() + 0.12
        for sgn in (-1, 1):
            R.arrow(C2 + np.array([sgn * (xm - C2[0] - 0.02) , 0, 0.05]), C2 + np.array([sgn * (xm - C2[0] + 0.32), 0, 0.05]), "red", 0.03, sa, head=0.11)
        R.label(C2 + np.array([1.45, 0.9, 0.3]), "strain", "red", 0.027, sa)
    if bend > 0.01:
        R.label(C2 + np.array([1.05, -1.12, 0.3]), "curvature", "green", 0.027, grow(t, a[9], 0.5))
    R.label(C2 + np.array([0, 1.62, 0]), "GEOMETRY", "amber", 0.034, ga)
    na = grow(t, a[10], 0.6)
    _note(R, "two words, used carefully", 0.145, 0.036, "white", 1.0, "Bold")
    _note(R, "structural topology \u2260", 0.652, 0.031, "cyan", na, "Bold")
    _note(R, "topology of electronic bands: separate ideas", 0.697, 0.028, "cyan", na)
    _note(R, "illustration", 0.745, 0.024, "grey", 0.9)
    R.fit_box = (0.06, 0.19, 0.84, 0.63)


# ------------------------------------------------------------------ scene 6: tube, ribbon, scroll
RIB = (3, 7)                   # zigzag rows kept for the ribbon
SCROLL_PITCH, SCROLL_SPIN = 0.6, -2.28   # three-quarter view of the scroll (turns it less than 4.0 rad would, same end)


def s_carbon_shapes(R, t, dur, p):
    """Shape: the upright honeycomb (as in the opening) rolls into a nanotube from "at"[0]; at "at"[1] the seam closes and a ring around it
    lights up, "repeating boundary"; at "at"[2] the note "limits which electron states can occur"; at "at"[3] a p-z orbital stands out from
    every atom (pointing outward, splayed by the curve), tagged "curvature: orbitals line up differently"; at "at"[4] "and local bonding
    changes"; from "at"[5] the tube opens flat and two cuts leave a ribbon (the rest fades), its edge atoms lit red, "edges"; at "at"[6]
    "a ribbon"; from "at"[7] the ribbon rolls into an open scroll (turns never join), seen in three-quarter view, its two free edges (their atoms lit) tagged "outer edge" and "inner edge". Footer
    "illustration, not to scale". No electronic outcome (metal, gap, current) is drawn."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.1, 0.2, 0.28, 0.4, 0.5, 0.62, 0.7, 0.8))]
    uv, sub, bonds, seam = honeycomb(NU, NV)
    uv = uv - np.array([0, uv[:, 1].max() / 2])
    j = np.round((uv[:, 1] - uv[:, 1].min() - sub * B) / (1.5 * B)).astype(int)
    rib = (j >= RIB[0]) & (j < RIB[1])
    roll_in = ease((t - a[0] + 0.5) / max(0.8, a[1] - a[0] + 0.5))
    roll_out = ease((t - a[5]) / 1.3)
    cut = grow(t, a[5] + 1.0, 0.9)
    scr = ease((t - a[7]) / 2.9)
    r = roll_in * (1 - roll_out)
    if scr <= 0:
        kap = r * 2 * math.pi / W_SHEET
        P, nrm = roll(uv, W_SHEET, kap, toward=1.0)
        P[:, 2] -= 1.0 / max(kap, 1e-5) * (1 - math.cos(min(math.pi, kap * W_SHEET / 2))) / 2
    else:
        R0 = 1.0 / max(scr / 1.08, 1e-5)                        # about 1.1 turns, 0.6 apart (not to scale)
        P, nrm = roll(uv, W_SHEET, 1.0 / R0, delta=0.6, toward=1.0, centre_u=0.0)
        P[:, 0] -= P[:, 0][rib].mean() * (1 - scr)
        P[:, 2] -= (P[:, 2][rib].max() + P[:, 2][rib].min()) / 2
    yc = uv[rib, 1].mean() * cut
    P[:, 1] -= yc
    spin = 0.12 * max(0.0, t - a[1]) * (1 - roll_out) - 0.25 * r + SCROLL_SPIN * scr
    P = _rot_y(P, spin)
    nrm = _rot_y(nrm, spin)
    keep = np.where(rib, 1.0, 1.0 - cut)
    R.set_camera(yaw=0.0, pitch=0.30 + 0.06 * r + SCROLL_PITCH * scr, dist=10.5 - 2.4 * r - 4.6 * scr, target=(0, 0, 0))
    edge_a = grow(t, a[5] + 1.4, 0.6) * (1 - 0.75 * scr)
    cols = (A_COL, B_COL)
    _draw_sheet(R, P, sub, bonds, keep=keep, colours=cols)
    if edge_a > 0.01:
        ed = rib & ((j == RIB[0]) & (sub == 0) | (j == RIB[1] - 1) & (sub == 1))
        for q in P[ed]:
            R.sphere(q, 0.095, EDGE, edge_a)
        top = P[ed][int(np.argmax(P[ed][:, 0] + P[ed][:, 1]))]
        _tag(R, top, top + np.array([-0.4, 0.7, 0.3]), "edges", "red", 0.032, edge_a * (1 - grow(t, a[7] + 0.8, 0.5)))
    sa = grow(t, a[1] - 0.3, 0.3) * (1 - grow(t, a[5], 0.3))
    if sa > 0.01:
        for i, k in seam:
            R.line(P[i], P[k], SEAM, 0.045, sa)
        Rt = W_SHEET / (2 * math.pi)
        ring = [np.array([Rt * 1.12 * math.sin(x), RY, Rt * 1.12 * math.cos(x)]) for x in np.linspace(0, 2 * math.pi, 48)]
        ring_a = grow(t, a[1], 0.5) * (1 - grow(t, a[5], 0.3))
        R.polyline(ring, SEAM, 0.04, ring_a, closed=True)
        _tag(R, ring[0], np.array([0.0, uv[:, 1].min() - 0.5, Rt * 1.2]), "repeating boundary", "green", 0.03, ring_a * (1 - grow(t, a[3], 0.4)))
    oa = grow(t, a[3], 0.7) * (1 - grow(t, a[5], 0.4))
    if oa > 0.01:
        front = (P[:, 2] > -0.2) & (np.abs(P[:, 1] - 0.35) < 0.3)
        for q, n in zip(P[front], nrm[front]):
            _orbital(R, q, -n, oa, L=0.2, w=0.075)
        _tag(R, P[front][int(np.argmax(P[front][:, 0]))] + np.array([0.25, 0, 0]), np.array([0.0, uv[:, 1].max() + 0.55, 0.8]), "orbitals line up differently", "violet", 0.028, oa)
    ba = grow(t, a[4], 0.5) * (1 - grow(t, a[5], 0.4))
    if ba > 0.01:
        R.label(np.array([0.0, uv[:, 1].min() - 0.5, 0.8]), "local bonding changes", "violet", 0.028, ba)
    fa = grow(t, a[7] + 1.6, 0.6)
    if fa > 0.01:
        for sel, text, off in ((uv[:, 0] < A * 0.6, "outer edge", np.array([0.3, 0.85, 0.3])),
                               (uv[:, 0] > W_SHEET - A * 0.6, "inner edge", np.array([-0.85, 0.95, 0.3]))):
            m = rib & sel
            q = P[m][int(np.argmax(P[m][:, 1]))]
            for e in P[m]:                                        # the free edge: its atoms lit, no line across the turns
                R.sphere(e, 0.1, "white", 0.9 * fa)
            _tag(R, q, q + off, text, "white", 0.028, fa)
    # notes
    n1 = grow(t, a[1], 0.4) * (1 - grow(t, a[3] - 0.2, 0.3))
    _note(R, "shape changes behavior too", 0.145, 0.04, "white", 1 - grow(t, a[1] - 0.2, 0.3), "Bold")
    _note(R, "tube: a repeating boundary around it", 0.145, 0.032, "green", n1)
    _note(R, "limits which electron states can occur", 0.19, 0.03, "green", grow(t, a[2], 0.4) * (1 - grow(t, a[3] - 0.2, 0.3)))
    _note(R, "curvature: orbitals and local bonding", 0.145, 0.032, "violet", grow(t, a[3], 0.4) * (1 - grow(t, a[5] - 0.2, 0.3)))
    _note(R, "cut: edges, as in a ribbon", 0.145, 0.034, "red", grow(t, a[5], 0.4) * (1 - grow(t, a[7] - 0.2, 0.3)))
    _note(R, "scroll: no closed boundary", 0.145, 0.034, "white", grow(t, a[7], 0.4), "Bold")
    _note(R, "the turns never join", 0.19, 0.03, "white", grow(t, a[7] + 1.0, 0.4))
    _note(R, "illustration, not to scale", 0.745, 0.026, "grey", 0.9)
    R.fit_box = (0.06, 0.225, 0.84, 0.725)


# ------------------------------------------------------------------ scene 7: stable in a calculation is not proof
CHECK = ["plausible formation pathway", "experimental fingerprints", "theory", "synthesis", "spectroscopy", "atomically resolved measurements"]


def s_carbon_caution(R, t, dur, p):
    """A warning: a computed carbon structure swings gently on a screen (top), tagged "stable in a calculation"; at "at"[1] a large "?" and
    "not, on its own, proof it can be made". Below, an open checklist whose boxes all stay EMPTY (nothing shown as confirmed): at "at"[2]
    "plausible formation pathway", at "at"[3] "experimental fingerprints"; a bracket joins both boxes to one line of support, "supported by: theory \u00b7 synthesis \u00b7
    spectroscopy" (a word on each of "at"[4..6]) and "atomically resolved measurements" at "at"[7]. The structure swings at most 30 degrees. At "at"[8] the note "a review: a framework, not new measurements". "at"[0]: the screen lights."""
    a = [dur * _at(p, k, d) for k, d in enumerate((0.08, 0.2, 0.37, 0.47, 0.56, 0.6, 0.64, 0.68, 0.86))]
    R.set_camera(yaw=0.0, pitch=0.04, dist=8.2, target=(0, 0, 0))
    sc = grow(t, a[0], 0.6)
    C = np.array([-0.35, 1.55, 0])
    sw, sh = 1.2, 0.95
    scr = [C + np.array([x * sw, y * sh, -0.35]) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    R.poly(scr, (0.08, 0.14, 0.26), 0.9, edge="cyan")
    R.line(C + np.array([0, -sh, -0.35]), C + np.array([0, -sh - 0.25, -0.35]), (0.4, 0.5, 0.65), 0.05, 0.9)
    R.line(C + np.array([-0.35, -sh - 0.25, -0.35]), C + np.array([0.35, -sh - 0.25, -0.35]), (0.4, 0.5, 0.65), 0.05, 0.9)
    if sc > 0.01:
        P2, b2, kinds, _ = _linkers(0.55)
        Q3 = np.stack([P2[:, 0] * 1.35, P2[:, 1] * 1.35, np.zeros(len(P2))], 1) @ N.rot_x(-0.5).T
        Q3 = _rot_y(Q3, 0.52 * math.sin(0.35 * t)) + C       # swings at most 30 degrees: it stays face-on
        for i, k in b2:
            R.line(Q3[i], Q3[k], BOND, 0.022, 0.9 * sc)
        for q, kd in zip(Q3, kinds):
            R.sphere(q, 0.05, "cyan" if kd == 0 else "green", sc)
        R.label(C + np.array([0, sh + 0.28, 0]), "stable in a calculation", "cyan", 0.03, sc)
    qa = grow(t, a[1], 0.5)
    if qa > 0.01:
        R.label(C + np.array([sw + 0.62, 0.1, 0.2]), "?", "amber", 0.12, qa)
    if qa > 0.01:
        R.label(C + np.array([0.35, -sh - 0.62, 0]), "not, on its own, proof it can be made", "amber", 0.03, qa)
    y0, dy = -0.45, 0.42

    def left(x, y, text, colour, size, alpha):            # a label whose left end stays put while its words grow
        (_,), (z,) = R.project(np.array([x, y, 0]))
        px = N._font(int(R.unit * size * R.label_k), "SemiBold").getlength(text) + R.unit * size * 0.9
        R.label(np.array([x + px * z / R.f / 2, y, 0]), text, colour, size, alpha)

    for n, text in enumerate(CHECK[:2]):                  # the two things asked for: boxes left EMPTY
        g = grow(t, a[n + 2], 0.5)
        if g <= 0.01:
            continue
        bx = np.array([-1.55, y0 - n * dy, 0])
        s = 0.12
        R.polyline([bx + np.array([u * s, v * s, 0]) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "white", 0.02, g, closed=True)
        left(-1.31, bx[1], text, "white", 0.03, g)
    ga = grow(t, a[4], 0.5)
    if ga > 0.01:                                         # one bracket: the support backs both
        xb = -1.88
        yt, yb = y0 + 0.14, y0 - dy - 0.14
        R.polyline([np.array([xb + 0.12, yt, 0]), np.array([xb, yt, 0]), np.array([xb, yb - 0.32, 0]), np.array([xb + 0.12, yb - 0.32, 0])], "grey", 0.015, ga)
        words = [w for k, w in zip((4, 5, 6), CHECK[2:5]) if t >= a[k]]
        left(xb + 0.2, yb - 0.32, "supported by:", "grey", 0.027, ga)
        left(xb + 0.2, yb - 0.74, " \u00b7 ".join(words), (0.75, 0.82, 0.92), 0.029, ga)
        if t >= a[7]:
            left(xb + 0.2, yb - 1.12, CHECK[5], (0.75, 0.82, 0.92), 0.029, grow(t, a[7], 0.5))
    _note(R, "one warning", 0.145, 0.04, "white", 1.0, "Bold")
    _note(R, "boxes left open: nothing confirmed here", 0.70, 0.024, "grey", grow(t, a[2], 0.5) * (1 - grow(t, a[8] - 0.2, 0.3)))
    _note(R, "a review: a framework, not new measurements", 0.70, 0.027, "white", grow(t, a[8], 0.5), "Bold")
    R.fit_box = (0.06, 0.18, 0.84, 0.67)


SCENES.update({"carbon_roll": s_carbon_roll, "carbon_dirac": s_carbon_dirac, "carbon_variants": s_carbon_variants,
               "carbon_reported": s_carbon_reported, "carbon_terms": s_carbon_terms, "carbon_shapes": s_carbon_shapes,
               "carbon_caution": s_carbon_caution})
