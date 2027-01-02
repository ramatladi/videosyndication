"""Only Nerds scenes (2 Jan 2027): ice. Registered at the end of nerd3d.py.

Ultraviolet light on a methanol + ammonia ice (lab study, SPACEMOUSE, Orbitrap mass spectrometry). Every picture here is an illustration:
molecules are drawn with their real atoms and bonds (ball and stick; C grey, H white, O red, N blue), apparatus and space scenes are
simplified and not to scale, and no scene draws a number the narration does not say. Every "at" list holds shares of the scene's whole
duration (PAD before the line included), measured from the narration audio.
"""
import math
import numpy as np
import nerd3d as N

SCENES = {}
ease, grow = N.ease, N.grow
ZOOM = 1.2
BOX = (0.05, 0.215, 0.95, 0.815)   # clear of the pill at the top (0.16) and the note at the bottom (0.85)
ICE = (0.72, 0.9, 1.0)
DUST = (0.42, 0.33, 0.27)
UV = (0.72, 0.45, 1.0)
RES = (0.78, 0.52, 0.22)           # the brownish organic residue
ELEM = {"C": ((0.6, 0.63, 0.68), 0.17), "H": ((0.95, 0.96, 0.98), 0.1), "O": ((0.9, 0.16, 0.16), 0.16), "N": ((0.32, 0.5, 1.0), 0.16)}


def _at(p, i, d):
    a = p.get("at") or []
    return float(a[i]) if i < len(a) else d


def _T(p, dur, defaults):
    return [dur * _at(p, i, d) for i, d in enumerate(defaults)]


def _c(x):
    return N.col(x) if isinstance(x, str) else tuple(x)


def _mix(a, b, u):
    a, b = _c(a), _c(b)
    u = max(0.0, min(1.0, u))
    return tuple(a[i] + (b[i] - a[i]) * u for i in range(3))


def _tag(R, anchor, pos, text, color="white", a=1.0, size=0.03):
    """Label beside a thing with a thin leader line from the thing to the label."""
    if a <= 0.01:
        return
    anchor, pos = np.asarray(anchor, float), np.asarray(pos, float)
    lab = R.__dict__.get("label")
    if lab is not None and getattr(lab, "__func__", None) is not N.Renderer.label:
        return                               # labels switched off (thumbnail): no leader lines either
    if not getattr(R, "plain", False):
        R.line(anchor, anchor + (pos - anchor) * 0.92, color, 0.007, 0.75 * a)
        R.sphere(anchor, 0.03, color, a)
    R.label(pos, text, color, size, a)


def _pill(R, text, a, color="white", size=0.032, y=0.16):
    R.screen_text(text, 0.5, y, size, color, a, pill=True, weight="SemiBold")


def _note(R, text, a=1.0):
    R.screen_text(text, 0.5, 0.85, 0.026, "grey", a, pill=True, weight="SemiBold")


def _flat(R, t, target=(0.0, 0.0, 0.0), dist=6.4, yaw=0.0):
    """Camera for the diagrams: straight on, a slow small sway."""
    R.set_camera(yaw=yaw + 0.04 * math.sin(0.2 * t), pitch=0.03, dist=dist, target=target, zoom=ZOOM)
    R.fit_box = BOX


def _fib(n, r=1.0):
    k = np.arange(n) + 0.5
    y = 1 - 2 * k / n
    rr = np.sqrt(1 - y * y)
    th = k * 2.39996
    return np.stack([rr * np.cos(th), y, rr * np.sin(th)], 1) * r


def _rot(yaw, pitch=0.0):
    return N.rot_y(yaw) @ N.rot_x(pitch)


def _photon(R, a, b, u, color=UV, alpha=1.0, amp=0.07, n=26, L=0.9):
    """An ultraviolet photon: a short wavy packet travelling from a to b (u = 0..1 of the trip)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    if u <= 0 or u >= 1 or alpha <= 0.01:
        return
    d = b - a
    D = np.linalg.norm(d)
    e = d / D
    side = N.norm(np.cross(e, (0.0, 0.0, 1.0)) if abs(e[2]) < 0.9 else np.cross(e, (0.0, 1.0, 0.0)))
    head = u * D
    s = np.linspace(max(0.0, head - L), head, n)
    pts = [a + e * q + side * amp * math.sin(14 * q) for q in s]
    R.polyline(pts, color, 0.02, alpha)
    R.sphere(pts[-1], 0.04, color, alpha, glow=True)


# ------------------------------------------------------------------ molecules (real atoms and bonds)
def _molecule(R, atoms, bonds, o=(0, 0, 0), k=1.0, M=None, alpha=1.0, hi=None, bond_w=0.05):
    """Ball-and-stick: atoms [(element, xyz)], bonds [(i, j, order)]; M rotation; hi {atom index: (colour, amount)}. Returns world xyz."""
    O = np.asarray(o, float)
    M = np.eye(3) if M is None else M
    P = [O + k * (M @ np.asarray(q, float)) for _, q in atoms]
    hi = hi or {}
    for i, j, order in bonds:
        a, b = P[i], P[j]
        ca, cb = ELEM[atoms[i][0]][0], ELEM[atoms[j][0]][0]
        if order == 1:
            offs = [np.zeros(3)]
        else:
            side = N.norm(np.cross(b - a, R.view_dir)) * 0.06 * k
            offs = [side, -side]
        for s in offs:
            m = (a + b) / 2
            R.line(a + s, m + s, ca, bond_w * k, alpha)
            R.line(m + s, b + s, cb, bond_w * k, alpha)
    for n_, ((e, _), q) in enumerate(zip(atoms, P)):
        c, r = ELEM[e]
        h = hi.get(n_)
        R.sphere(q, r * 1.4 * k, _mix(c, h[0], h[1]) if h else c, alpha, glow=bool(h and h[1] > 0.5))
    return P


def _tetra_h(c, away, n, L=0.55):
    """Directions for n hydrogens on an atom at c, pointing away from its other bonds (unit vector 'away')."""
    away = N.norm(np.asarray(away, float))
    p1 = N.norm(np.cross(away, (0.3, 1.0, 0.2)))
    p2 = np.cross(away, p1)
    out = []
    for m in range(n):
        if n == 1:
            d = away
        else:
            th = 2 * math.pi * m / n
            d = N.norm(away * 0.34 + 0.94 * (math.cos(th) * p1 + math.sin(th) * p2))
        out.append(np.asarray(c, float) + L * d)
    return out


def _build(heavy, hcount, bonds):
    """heavy: [(el, xyz)], hcount: hydrogens per heavy atom, bonds between heavy atoms. Adds the hydrogens."""
    atoms = list(heavy)
    B = list(bonds)
    for i, (el, q) in enumerate(heavy):
        nb = [np.asarray(heavy[j if i == a else a][1], float) for a, j, _ in bonds if i in (a, j)]
        q = np.asarray(q, float)
        away = -sum((N.norm(x - q) for x in nb), np.zeros(3)) if nb else np.array([0.0, 1.0, 0.0])
        if np.linalg.norm(away) < 1e-3:
            away = np.array([0.0, 0.0, 1.0])
        for h in _tetra_h(q, away, hcount[i]):
            atoms.append(("H", tuple(h)))
            B.append((i, len(atoms) - 1, 1))
    return atoms, B


def _center(atoms):
    c = np.mean([q for _, q in atoms], 0)
    return [(e, tuple(np.asarray(q) - c)) for e, q in atoms]


# methanol CH3OH, ammonia NH3
METHANOL = _build([("C", (0, 0, 0)), ("O", (0.85, 0.3, 0))], [3, 1], [(0, 1, 1)])
AMMONIA = ([("N", (0, 0.12, 0))] + [("H", (0.55 * math.cos(a), -0.12, 0.55 * math.sin(a))) for a in (0.3, 2.4, 4.5)],
           [(0, 1, 1), (0, 2, 1), (0, 3, 1)])
# alanine H2N-CH(CH3)-COOH: 0 N, 1 C-alpha, 2 C(acid), 3 =O, 4 O(H), 5 C side (methyl)
ALA = _build([("N", (-0.85, 0.3, 0.1)), ("C", (0, 0, 0)), ("C", (0.85, 0.35, 0)), ("O", (0.95, 1.1, 0.1)), ("O", (1.6, -0.1, -0.1)),
              ("C", (-0.05, -0.85, 0.3))], [2, 1, 0, 0, 1, 3], [(0, 1, 1), (1, 2, 1), (2, 3, 2), (2, 4, 1), (1, 5, 1)])
# sarcosine CH3-NH-CH2-COOH: 0 C methyl, 1 N, 2 C (CH2), 3 C acid, 4 =O, 5 OH
SAR = _build([("C", (-1.65, -0.2, 0)), ("N", (-0.85, 0.2, 0)), ("C", (0, -0.1, 0)), ("C", (0.85, 0.3, 0)), ("O", (0.95, 1.05, 0.1)),
              ("O", (1.6, -0.15, -0.1))], [3, 1, 2, 0, 0, 1], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 2), (3, 5, 1)])
# beta-alanine H2N-CH2-CH2-COOH and lactamide CH3-CH(OH)-C(=O)NH2 (both C3H7NO2)
BALA = _build([("N", (-1.7, 0.2, 0)), ("C", (-0.85, -0.15, 0)), ("C", (0, 0.2, 0)), ("C", (0.85, -0.15, 0)), ("O", (0.95, -0.9, 0.1)),
               ("O", (1.6, 0.3, -0.1))], [2, 2, 2, 0, 0, 1], [(0, 1, 1), (1, 2, 1), (2, 3, 1), (3, 4, 2), (3, 5, 1)])
LACT = _build([("C", (-0.85, -0.3, 0)), ("C", (0, 0.05, 0)), ("O", (0.05, 0.85, 0.15)), ("C", (0.85, -0.3, 0)), ("O", (0.95, -1.05, 0.1)),
               ("N", (1.65, 0.1, -0.1))], [3, 1, 1, 0, 0, 2], [(0, 1, 1), (1, 2, 1), (1, 3, 1), (3, 4, 2), (3, 5, 1)])
# ethanol CH3-CH2-OH and dimethyl ether CH3-O-CH3 (both C2H6O)
ETH = _build([("C", (-0.75, -0.15, 0)), ("C", (0.05, 0.2, 0)), ("O", (0.85, -0.15, 0))], [3, 2, 1], [(0, 1, 1), (1, 2, 1)])
DME = _build([("C", (-0.8, -0.2, 0)), ("O", (0, 0.2, 0)), ("C", (0.8, -0.2, 0))], [3, 0, 3], [(0, 1, 1), (1, 2, 1)])


def _hmt():
    """Hexamethylenetetramine C6H12N4: 4 N at the corners of a tetrahedron, 6 CH2 bridges (the adamantane-like cage)."""
    a, b = 0.62, 1.2
    Ns = [(a, a, a), (a, -a, -a), (-a, a, -a), (-a, -a, a)]
    Cs = [(b, 0, 0), (-b, 0, 0), (0, b, 0), (0, -b, 0), (0, 0, b), (0, 0, -b)]
    atoms = [("N", q) for q in Ns] + [("C", q) for q in Cs]
    bonds = []
    for ci, c in enumerate(Cs):
        ax = int(np.argmax(np.abs(c)))
        sg = np.sign(c[ax])
        nb = [ni for ni, n in enumerate(Ns) if np.sign(n[ax]) == sg]
        for ni in nb:
            bonds.append((ni, 4 + ci, 1))
        cc = np.asarray(c, float)
        out = N.norm(cc)
        perp = N.norm(np.asarray(Ns[nb[0]], float) - np.asarray(Ns[nb[1]], float))
        perp = N.norm(np.cross(out, perp))
        for s in (1, -1):
            atoms.append(("H", tuple(cc + 0.55 * N.norm(out * 0.6 + s * perp))))
            bonds.append((4 + ci, len(atoms) - 1, 1))
    return atoms, bonds


HMT = _hmt()


# ------------------------------------------------------------------ the icy dust grain
GRAIN_PTS = _fib(150, 1.0)
LUMP = 1 + 0.08 * np.sin(3 * GRAIN_PTS[:, 0] + 1) * np.cos(2 * GRAIN_PTS[:, 1]) + 0.05 * np.sin(5 * GRAIN_PTS[:, 2])


def _grain(R, t, o=(0, 0, 0), r=1.0, ice=1.0, spin=0.12, alpha=1.0, glow=0.0):
    O = np.asarray(o, float)
    M = N.rot_y(spin * t)
    R.sphere(O, 0.86 * r, DUST, alpha)
    for q, l in zip(GRAIN_PTS, LUMP):
        R.sphere(O + M @ (q * r * 0.9 * l), 0.2 * r, DUST, alpha)
    if ice > 0.01:
        for i, (q, l) in enumerate(zip(GRAIN_PTS, LUMP)):
            R.sphere(O + M @ (q * r * (1.02 + 0.06 * l)), 0.15 * r, _mix(ICE, UV, glow * (i % 3 == 0)), 0.5 * ice * alpha)
    return M


SMALL = [(["C", "O"], [(0, 0, 0), (0.45, 0, 0)]), (["N", "C", "O"], [(0, 0, 0), (0.42, 0.1, 0), (0.82, -0.05, 0)]),
         (["C", "N"], [(0, 0, 0), (0.44, 0, 0)]), (["C", "C", "O"], [(0, 0, 0), (0.42, 0.12, 0), (0.8, 0, 0)])]


def _products(R, t, o, r, M, n, a, t0, every=0.6):
    """Small molecules appearing one after another on the grain (illustration). Returns where the first one sits."""
    O = np.asarray(o, float)
    first = O + M @ (GRAIN_PTS[11] * r * 1.2) + r * 0.2 * N.norm(M @ GRAIN_PTS[11])
    for i in range(n):
        g = grow(t, t0 + every * i, 0.5) * a
        if g <= 0.01:
            continue
        q = GRAIN_PTS[(i * 37 + 11) % len(GRAIN_PTS)]
        base = O + M @ (q * r * 1.2)
        els, pos = SMALL[i % len(SMALL)]
        out = N.norm(M @ q)
        side = N.norm(np.cross(out, (0.0, 1.0, 0.0)) + 1e-6)
        prev = None
        for e, pp in zip(els, pos):
            w = base + r * (side * pp[0] + out * pp[1])
            R.sphere(w, ELEM[e][1] * 0.9 * r * g, ELEM[e][0], g, glow=True)
            if prev is not None:
                R.line(prev, w, "white", 0.025 * r, 0.8 * g)
            prev = w
    return first


def s_ice_grain(R, t, dur, p):
    """An icy dust grain (illustration, not to scale): a lumpy dust core with a frosty coat of frozen gases, turning slowly.
    "mode": "hero" (ultraviolet photons arrive and small molecules appear on the grain; pills 'a lab test' and 'one big catch'),
    "space" (the grain between the stars: 'dust grain', 'coat of frozen gases', 'extremely cold', then ultraviolet light from stars
    brings energy), "finale" (the camera pulls back from the grain to a field of stars and glowing dusty clouds with more grains).
    "at" hero: [ultraviolet, lab experiment, striking, catch]; space: [grains, frozen gases, cold, ultraviolet, energy];
    finale: [not empty, icy grains, ultraviolet, lab, open question]; "labels": false hides the words."""
    mode = p.get("mode", "hero")
    lab = p.get("labels", True)
    src = np.array([-2.5, 1.7, 0.6])
    if mode == "hero":
        T = _T(p, dur, (0.45, 0.55, 0.78, 0.9))
        R.set_camera(yaw=0.3 + 0.08 * math.sin(0.12 * t), pitch=0.2, dist=5.6, target=(0.0, 0.0, 0), zoom=ZOOM)
        R.fit_box = BOX
        uv = grow(t, T[0], 0.8)
        M = _grain(R, t, r=1.15, glow=uv)
        for j in range(4):
            u = ((t - T[0]) * 0.45 + j / 4) % 1.0 if t > T[0] else 0
            tgt = M @ GRAIN_PTS[(j * 41 + 7) % 150] * 1.2
            _photon(R, src + (0, 0.3 * j, 0), tgt, u, UV, uv)
        first = _products(R, t, (0, 0, 0), 1.15, M, 9, uv, T[0] + 0.6, 0.7)
        if lab:
            _tag(R, M @ GRAIN_PTS[20] * 1.3, (2.0, 1.25, 0), "icy dust grain", "cyan", grow(t, 0.3, 0.6), 0.03)
            _tag(R, src + (0.35, -0.25, 0), (-2.5, 0.2, 0), "ultraviolet light", "violet", uv, 0.03)
            _tag(R, first, (2.2, 0.15, 0), "new molecules form", "amber", grow(t, T[0] + 1.2, 0.6), 0.03)
            _pill(R, "a lab experiment tested this", grow(t, T[1], 0.5) * (1 - grow(t, T[3] - 0.4, 0.4)))
            _pill(R, "striking result, with one big catch", grow(t, T[3], 0.5), "amber")
            _note(R, "illustration, not to scale")
    elif mode == "space":
        T = _T(p, dur, (0.2, 0.35, 0.5, 0.72, 0.9))
        R.set_camera(yaw=0.2 + 0.1 * math.sin(0.1 * t), pitch=0.18, dist=6.6, target=(0.3, 0.0, 0), zoom=ZOOM)
        R.fit_box = BOX
        ice = grow(t, T[1], 0.8)
        uv = grow(t, T[3], 0.8)
        for k, q in enumerate(((-2.6, 1.1, -1.5), (2.9, 1.4, -2.0), (-2.2, -1.3, -1.0), (3.2, -1.2, -1.6))):
            R.sphere(q, 0.1 + 0.03 * (k % 2), "white", 0.9, glow=True)
        M = _grain(R, t, (0.3, 0, 0), 1.0, ice=max(0.15, ice), glow=grow(t, T[4], 0.6))
        for j in range(3):
            u = ((t - T[3]) * 0.45 + j / 3) % 1.0 if t > T[3] else 0
            _photon(R, src + (0, 0.35 * j, 0), (0.3, 0, 0) + M @ GRAIN_PTS[(j * 53 + 5) % 150] * 1.1, u, UV, uv)
        _tag(R, (0.3, -0.5, 0.7), (2.6, -1.35, 0), "tiny dust grain", "amber", grow(t, T[0], 0.5), 0.03)
        _tag(R, (0.3, 0, 0) + M @ GRAIN_PTS[30] * 1.1, (2.7, 1.2, 0), "coat of frozen gases", "cyan", ice, 0.03)
        _tag(R, src + (0.15, -0.15, 0), (-2.8, -1.0, 0), "ultraviolet light from stars", "violet", uv, 0.028)
        _pill(R, "extremely cold: too cold for most chemistry", grow(t, T[2], 0.5) * (1 - grow(t, T[3] - 0.45, 0.4)), "cyan")
        _pill(R, "the light brings energy the cold can't", grow(t, T[4], 0.5), "violet")
        _note(R, "illustration, not to scale")
    else:
        T = _T(p, dur, (0.1, 0.25, 0.4, 0.55, 0.85))
        pull = ease(t / max(1.0, T[1] + 2.5))
        R.set_camera(yaw=0.15 + 0.1 * math.sin(0.08 * t), pitch=0.12, dist=4.2 + 4.0 * pull, target=(0.6 * pull, 0.2 * pull, 0), zoom=ZOOM)
        R.fit_box = BOX
        rng = np.random.default_rng(5)
        for k in range(12):   # glowing dusty clouds, far back
            q = (rng.uniform(-5, 6), rng.uniform(-2.3, 2.5), rng.uniform(-9, -6))
            R.sphere(q, rng.uniform(0.5, 1.1), ("violet", "blue", "pink", "cyan")[k % 4], 0.18 * pull, glow=True)
        for k in range(40):
            q = (rng.uniform(-6, 7), rng.uniform(-2.8, 3), rng.uniform(-8, -3))
            R.sphere(q, 0.035, "white", 0.9 * pull, glow=True)
        uv = grow(t, T[2], 0.8)
        M = _grain(R, t, (0, 0, 0), 1.0, glow=uv)
        for q in ((2.6, 1.1, -1.5), (-2.3, -0.9, -2.2), (3.2, -1.0, -3.0)):
            _grain(R, t + 3, q, 0.35, spin=0.2, alpha=grow(t, T[1], 0.8))
        for j in range(3):
            u = ((t - T[2]) * 0.4 + j / 3) % 1.0 if t > T[2] else 0
            _photon(R, src + (0, 0.35 * j, 0), M @ GRAIN_PTS[(j * 53 + 5) % 150] * 1.1, u, UV, uv)
        _products(R, t, (0, 0, 0), 1.0, M, 6, uv, T[2] + 0.5, 0.8)
        if lab:
            _tag(R, (2.6, 1.1, -1.5), (3.6, 2.0, -1.5), "icy grains", "cyan", grow(t, T[1], 0.6), 0.03)
            _pill(R, "in a lab: formulas that match life's building blocks", grow(t, T[3], 0.5) * (1 - grow(t, T[4] - 0.45, 0.4)))
            _pill(R, "did it help seed Earth? an open question", grow(t, T[4], 0.5), "amber")
            _note(R, "illustration, not to scale")


# ------------------------------------------------------------------ amino acids
def s_ice_amino(R, t, dur, p):
    """What an amino acid is (illustration): a protein drawn as a chain of beads, 'chains of amino acids', '20 standard ones'
    (20 bead colours); then the chain fades and one amino acid (alanine, real atoms and bonds) turns slowly: its backbone
    carbon, the amine group (N, blue glow), the acid group (O, red glow) and the side part (amber) light on their words.
    "at": [chains, twenty, backbone carbon, amine, acid, side part]."""
    T = _T(p, dur, (0.12, 0.3, 0.5, 0.6, 0.72, 0.85))
    R.set_camera(yaw=0.1 * math.sin(0.15 * t), pitch=0.12, dist=6.0, target=(0, 0, 0), zoom=ZOOM)
    R.fit_box = BOX
    ch = grow(t, 0.2, 0.8) * (1 - grow(t, T[2] - 0.8, 0.8))
    if ch > 0.01:
        n = 30
        cols = [N.SEQ[i % 8] for i in range(20)]
        for i in range(n):
            x = -3.0 + 6.0 * i / (n - 1)
            q = (x, 0.55 * math.sin(1.3 * x + 0.6 * t), 0.35 * math.cos(1.1 * x))
            c = _mix(cols[(i * 7) % 20], "white", 0.15 * (i % 3)) if t > T[1] else "grey"
            R.sphere(q, 0.2, c, ch)
            if i:
                R.line(prev, q, "grey", 0.03, ch)
            prev = q
        R.label((0, 1.35, 0), "protein: a chain of amino acids", "white", 0.032, ch)
        _pill(R, "life builds proteins mainly from 20 standard amino acids", grow(t, T[1], 0.5) * ch)
    m = grow(t, T[2] - 0.6, 0.8)
    if m > 0.01:
        hi = {1: ("amber", 0.0)}
        a1, a2, a3 = grow(t, T[3], 0.5), grow(t, T[4], 0.5), grow(t, T[5], 0.5)
        hi = {0: ("blue", a1), 2: ("red", a2 * 0.3), 3: ("red", a2), 4: ("red", a2), 5: ("amber", a3)}
        M = N.rot_y(0.35 * math.sin(0.25 * t)) @ N.rot_x(0.15)
        P = _molecule(R, ALA[0], ALA[1], (0, -0.1, 0), 1.25 * m, M, m, hi)
        _tag(R, P[1], (0.2, 1.75, 0), "backbone carbon", "white", grow(t, T[2], 0.5), 0.028)
        _tag(R, P[0], (-2.6, 0.9, 0), "amine group (nitrogen)", "blue", a1, 0.03)
        _tag(R, P[3], (2.7, 0.35, 0), "acid group (oxygen)", "red", a2, 0.03)
        _tag(R, P[5], (-2.2, -1.45, 0), "side part: makes each one different", "amber", a3, 0.028)
        R.label((2.5, -1.2, 0), "example: alanine", "grey", 0.026, m)
    _note(R, "illustration")


# ------------------------------------------------------------------ meteorite
ROCK = _fib(170, 1.0)
ROCKL = 1 + 0.16 * np.sin(2.3 * ROCK[:, 0] + 0.5) * np.cos(1.7 * ROCK[:, 1]) + 0.1 * np.sin(4.1 * ROCK[:, 2] + ROCK[:, 0])


def s_ice_rock(R, t, dur, p):
    """A meteorite (illustration, not to scale): a dark lumpy rock, cut open so small organic molecules inside show (glowing
    ball-and-stick bits); 'Murchison meteorite: fell in Australia, 1969', 'dozens of amino acids', then 'where did this
    variety come from?'. "at": [meteorites, organic molecules, Murchison, amino acids, question]."""
    T = _T(p, dur, (0.12, 0.25, 0.42, 0.55, 0.85))
    R.set_camera(yaw=0.4 + 0.15 * math.sin(0.1 * t), pitch=0.25, dist=6.0, target=(0.2, 0, 0), zoom=ZOOM)
    R.fit_box = BOX
    M = N.rot_y(0.1 * t)
    O = np.array([0.2, 0.0, 0])
    for q, l in zip(ROCK, ROCKL):
        w = M @ (q * 1.35 * l)
        if w[2] > 0.55 * grow(t, T[1] - 0.5, 0.8) * 1.35 + (1 - grow(t, T[1] - 0.5, 0.8)) * 5:
            continue                         # the front is cut away: an opened rock
        R.sphere(O + w, 0.26, (0.3, 0.27, 0.25), 1.0)
    R.sphere(O, 1.1, (0.24, 0.21, 0.2), 1.0)
    g = grow(t, T[1], 0.8)
    rng = np.random.default_rng(2)
    for i in range(14):
        q = O + M @ (rng.normal(size=3) * 0.45) + np.array([0, 0, 0.9])
        els, pos = SMALL[i % len(SMALL)]
        gg = grow(t, T[1] + 0.2 * i, 0.5) * g
        prev = None
        for e, pp in zip(els, pos):
            w = q + np.array(pp) * 0.7
            R.sphere(w, ELEM[e][1] * 0.75, ELEM[e][0], gg, glow=True)
            if prev is not None:
                R.line(prev, w, "white", 0.02, gg)
            prev = w
    _tag(R, O + (0.9, 0.9, 0.3), (2.0, 1.35, 0), "meteorite: a rock from space", "amber", grow(t, T[0], 0.5), 0.028)
    _tag(R, O + (-0.2, 0.0, 1.1), (-1.9, -1.0, 0), "many organic molecules inside", "cyan", g, 0.028)
    _pill(R, "Murchison meteorite: fell in Australia, 1969", grow(t, T[2], 0.5) * (1 - grow(t, T[4] - 0.45, 0.4)))
    R.label((1.9, -1.15, 0), "dozens of amino acids", "green", 0.032, grow(t, T[3], 0.5))
    _pill(R, "where did all that variety come from?", grow(t, T[4], 0.5), "amber")
    _note(R, "illustration, not to scale")


# ------------------------------------------------------------------ Miller's spark flask
def _circle(c, r, n=40, a0=0.0, a1=2 * math.pi):
    return [(c[0] + r * math.cos(a), c[1] + r * math.sin(a), 0.0) for a in np.linspace(a0, a1, n)]


def s_ice_miller(R, t, dur, p):
    """The 1950s spark experiment (illustration): a small flask of boiling water sends vapor up a glass tube into a big flask of
    methane, ammonia and hydrogen; electric sparks flash between two electrodes; a cooled tube carries drops down into a trap
    where 'amino acids' collect. Then 'simple gases + energy can make amino acids', then 'but where did the real ones come
    from?'. "at": [1950s, sparks, gases, amino acids, showed, didn't show, space]."""
    T = _T(p, dur, (0.12, 0.2, 0.3, 0.42, 0.55, 0.72, 0.88))
    _flat(R, t, (0.0, 0.0, 0), 6.6)
    g = grow(t, 0.2, 0.8)
    big, small = (0.6, 0.55), (-2.0, -0.95)
    R.polyline(_circle(big, 1.05), "white", 0.02, 0.8 * g, closed=True)
    R.polyline(_circle(small, 0.5), "white", 0.02, 0.8 * g, closed=True)
    R.poly([(small[0] - 0.42, small[1] - 0.25, -0.01), (small[0] + 0.42, small[1] - 0.25, -0.01), (small[0] + 0.3, small[1] - 0.42, -0.01),
            (small[0] - 0.3, small[1] - 0.42, -0.01)], "cyan", 0.6 * g, shade=False)
    tube_up = [(small[0], small[1] + 0.5, 0), (small[0], 0.55, 0), (big[0] - 1.05, 0.55, 0)]
    R.polyline(tube_up, "white", 0.02, 0.8 * g)
    tube_dn = [(big[0] + 0.75, big[1] - 0.75, 0), (2.3, -0.6, 0), (2.3, -1.2, 0), (1.1, -1.35, 0), (-1.5, -1.35, 0), (small[0] + 0.4, small[1] - 0.2, 0)]
    R.polyline(tube_dn, "white", 0.02, 0.8 * g)
    R.poly([(2.15, -0.5, 0), (2.45, -0.5, 0), (2.45, -1.05, 0), (2.15, -1.05, 0)], "blue", 0.35 * g, shade=False)
    for k in range(5):   # bubbles in the boiling water, vapor rising
        u = (t * 0.5 + k / 5) % 1.0
        R.sphere((small[0] - 0.2 + 0.1 * k, small[1] - 0.35 + 0.3 * u, 0.01), 0.04, "white", 0.7 * g * (1 - u))
        R.sphere(_along(tube_up, u), 0.035, "cyan", 0.6 * g)
    ga = grow(t, T[2], 0.6)
    rng = np.random.default_rng(3)
    for k in range(16):
        a = rng.uniform(0, 6.28)
        rr = rng.uniform(0.2, 0.85)
        q = (big[0] + rr * math.cos(a + 0.2 * t), big[1] + rr * math.sin(a + 0.2 * t), 0.02)
        R.sphere(q, 0.05, ("amber", "blue", "white")[k % 3], 0.8 * ga)
    e1, e2 = (big[0] - 0.55, big[1] + 0.05, 0.03), (big[0] + 0.15, big[1] - 0.05, 0.03)
    R.line((big[0] - 1.15, big[1] + 0.3, 0.03), e1, "grey", 0.03, g)
    R.line((big[0] + 1.15, big[1] - 0.3, 0.03), e2, "grey", 0.03, g)
    sp = grow(t, T[1], 0.3)
    if sp > 0 and (int(t * 7) % 3 != 0):
        pts = [np.array(e1) + (np.array(e2) - np.array(e1)) * s + np.array([0, 0.12 * math.sin(37 * s + 9 * t), 0]) for s in np.linspace(0, 1, 9)]
        R.polyline(pts, "white", 0.025, sp)
        R.sphere(pts[4], 0.09, "violet", sp, glow=True)
    aa = grow(t, T[3], 0.8)
    for k in range(int(6 * aa)):
        R.sphere((-0.8 + 0.18 * k, -1.35, 0.03), 0.07, "green", 1.0, glow=True)
    R.label((-3.0, -0.35, 0), "boiling water", "cyan", 0.028, g)
    _tag(R, (big[0] + 0.4, big[1] + 0.6, 0), (2.5, 1.75, 0), "methane, ammonia, hydrogen, water vapor", "amber", ga, 0.026)
    _tag(R, (big[0] - 0.2, big[1], 0.03), (-1.9, 1.5, 0), "electric sparks", "violet", sp, 0.028)
    _tag(R, (-0.4, -1.3, 0), (-0.55, -0.85, 0), "amino acids collect", "green", aa, 0.028)
    _pill(R, "Stanley Miller, 1950s", grow(t, T[0], 0.5) * (1 - grow(t, T[4] - 0.35, 0.3)))
    _pill(R, "simple gases + energy can make amino acids", grow(t, T[4], 0.5) * (1 - grow(t, T[5] - 0.35, 0.3)), "green")
    _pill(R, "but where did the real ones come from?", grow(t, T[5], 0.5) * (1 - grow(t, T[6] - 0.35, 0.3)), "amber")
    _pill(R, "next: look at space itself", grow(t, T[6], 0.5), "violet")
    _note(R, "illustration of the 1950s spark experiment")


def _along(pts, u):
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    s = max(0.0, min(1.0, u)) * L[-1]
    i = min(len(seg) - 1, int(np.searchsorted(L, s, side="right") - 1))
    return pts[i] + (pts[i + 1] - pts[i]) * ((s - L[i]) / max(1e-9, seg[i]))


# ------------------------------------------------------------------ radicals
def _frag(R, atoms, bonds, keep, o, M, alpha, k=1.0):
    A = [atoms[i] for i in keep]
    idx = {j: n for n, j in enumerate(keep)}
    B = [(idx[i], idx[j], b) for i, j, b in bonds if i in idx and j in idx]
    return _molecule(R, A, B, o, k, M, alpha)


def s_ice_radical(R, t, dur, p):
    """How ultraviolet light makes radicals (illustration): a methanol molecule in the ice; a UV photon hits it and one hydrogen
    atom flies off; what's left (CH2OH) shows an open bond (a glowing stub, 'radical: a highly reactive fragment'); an ammonia
    molecule beside it loses a hydrogen too (NH2). In the cold ice they jiggle in place ('mostly stuck'); then they meet and
    join into one bigger molecule (aminomethanol, drawn with its real bonds). "at": [break apart, hydrogen off, open bond,
    radicals, stuck, meet and join, bigger molecules]."""
    T = _T(p, dur, (0.1, 0.22, 0.32, 0.45, 0.58, 0.7, 0.85))
    _flat(R, t, (0, 0, 0), 6.4, yaw=0.1)
    # background ice: faint frozen molecules in a loose grid
    for i in range(-5, 6):
        for j in range(-2, 3):
            q = (0.6 * i + 0.15 * (j % 2), 0.6 * j - 0.1, -1.2)
            R.sphere(q, 0.1, ICE, 0.25)
    R.label((-2.8, -1.55, 0), "cold ice", "cyan", 0.026, 0.9)
    Mm = N.rot_y(0.3) @ N.rot_x(0.2)
    meet = grow(t, T[5], 2.0)
    jig = 0.03 * math.sin(9 * t) * (t > T[4])
    om = np.array([-1.5 + 0.95 * meet, 0.15 + jig, 0])
    oa = np.array([1.5 - 0.95 * meet, 0.0 - jig, 0])
    hit = grow(t, T[0] + 0.9, 0.2)
    _photon(R, (-3.6, 2.0, 0), om + (0, 0.3, 0), (t - T[0]) / 0.9, UV, 1.0)
    _photon(R, (3.6, 2.0, 0), oa + (0, 0.3, 0), (t - T[0] - 0.4) / 0.9, UV, 1.0)
    atoms, bonds = METHANOL
    Mm = N.rot_y(0.3 + math.pi) @ N.rot_x(0.2)       # carbon end toward the ammonia, O-H end away
    hx = max((2, 3, 4), key=lambda i: (Mm @ np.asarray(atoms[i][1]))[0])   # the hydrogen that leaves: the one facing NH3
    keep = [i for i in range(len(atoms)) if i != hx]
    fly = grow(t, T[1], 1.2)
    joined = t > T[5] + 2.0
    if not joined:
        Pm = _frag(R, atoms, bonds, keep, om, Mm, 1.0) if hit > 0.5 else _molecule(R, atoms, bonds, om, 1.0, Mm)
        if hit > 0.5:
            h0 = om + Mm @ np.asarray(atoms[hx][1])
            R.sphere(h0 + np.array([-1.6, 1.0, 0.4]) * fly, ELEM["H"][1] * 1.4, "white", 1 - fly)
            stub = grow(t, T[2], 0.5)
            R.line(Pm[0], Pm[0] + (h0 - Pm[0]) * 0.55, "amber", 0.05, stub)
            R.sphere(Pm[0] + (h0 - Pm[0]) * 0.6, 0.11, "amber", max(stub, grow(t, T[1] + 0.6, 0.4)), glow=True)   # unpaired electron on C
            _tag(R, Pm[0] + (h0 - Pm[0]) * 0.6, (-2.3, 1.55, 0), "a bond left open", "amber", stub * (1 - grow(t, T[3], 0.4)), 0.028)
        aa, ab = AMMONIA
        Ma = N.rot_y(-0.4 + 0.2 * min(t, T[0])) @ N.rot_x(0.5)
        if hit > 0.5 and t > T[0] + 1.3:
            Pa = _frag(R, aa, ab, [0, 1, 2], oa, Ma, 1.0)
            h1 = oa + Ma @ np.asarray(aa[3][1])
            R.sphere(h1 + np.array([1.6, 1.0, 0.4]) * grow(t, T[0] + 1.3, 1.2), ELEM["H"][1] * 1.4, "white", 1 - fly)
            R.sphere(Pa[0] + N.norm(h1 - Pa[0]) * 0.28 + np.array([0, 0, 0.3]), 0.11, "amber", grow(t, T[2], 0.5), glow=True)
        else:
            _molecule(R, aa, ab, oa, 1.0, Ma)
        rad = grow(t, T[3], 0.5)
        R.label((om[0], -0.95, 0), "CH\u2082OH radical", "amber", 0.028, rad)
        R.label((oa[0], -0.95, 0), "NH\u2082 radical", "amber", 0.028, rad)
    else:
        # aminomethanol HOCH2NH2 from the two radicals
        big = _build([("O", (-0.95, 0.2, 0)), ("C", (0, -0.05, 0)), ("N", (0.9, 0.25, 0))], [1, 2, 2], [(0, 1, 1), (1, 2, 1)])
        g = grow(t, T[5] + 2.0, 0.4)
        _molecule(R, big[0], big[1], (0, 0.05, 0), 1.3, N.rot_y(0.2 * (t - T[5])), 1.0, {1: ("amber", 1 - g)})
        R.label((0, -1.1, 0), "a bigger molecule (example: aminomethanol)", "green", 0.028, grow(t, T[6], 0.5))
    _pill(R, "ultraviolet light breaks molecules apart", grow(t, T[0], 0.5) * (1 - grow(t, T[3] - 0.35, 0.3)), "violet")
    _pill(R, "radicals: highly reactive fragments", grow(t, T[3], 0.5) * (1 - grow(t, T[4] - 0.2, 0.3)), "amber")
    _pill(R, "in cold ice they're mostly stuck in place", grow(t, T[4], 0.5) * (1 - grow(t, T[5] - 0.2, 0.3)), "cyan")
    _pill(R, "when neighbors meet, they join up", grow(t, T[5], 0.5), "green")
    _note(R, "illustration, not to scale")


# ------------------------------------------------------------------ planet-forming disk
def s_ice_disk(R, t, dur, p):
    """A planet-forming disk (illustration, not to scale): a young star with a flat, spinning disk of gas and dust; the inner part
    glows orange ('hot near the star'), the outer part is cyan ('cold enough for ice'); out there dust grains clump into larger
    and larger bodies. "at": [disk, flat spinning, young star, hot, farther out, clump]."""
    T = _T(p, dur, (0.12, 0.25, 0.42, 0.55, 0.68, 0.85))
    R.set_camera(yaw=0.2 + 0.05 * math.sin(0.1 * t), pitch=0.42, dist=7.0, target=(0, 0, 0), zoom=ZOOM)
    R.fit_box = BOX
    d = grow(t, 0.2, 1.2)
    R.sphere((0, 0, 0), 0.32, "amber", 1.0, glow=True)
    rng = np.random.default_rng(8)
    rr = np.sqrt(rng.uniform(0.35, 1.0, 520)) * 3.2
    th0 = rng.uniform(0, 6.28, 520)
    hot = grow(t, T[3], 0.6)
    cold = grow(t, T[4], 0.6)
    for r, a in zip(rr, th0):
        a2 = a + t * 0.9 / (r ** 1.5)
        inner = r < 1.5
        c = _mix("grey", (1.0, 0.55, 0.2), hot) if inner else _mix("grey", ICE, cold)
        R.sphere((r * math.cos(a2), 0.02 * math.sin(7 * a), r * math.sin(a2)), 0.03, c, 0.75 * d)
    if cold > 0:
        R.polyline([(1.5 * math.cos(a), 0, 1.5 * math.sin(a)) for a in np.linspace(0, 6.28, 60)], "cyan", 0.012, 0.6 * cold, closed=True)
    cl = grow(t, T[5], 2.5)
    for k in range(7):
        r = 2.0 + 0.17 * k
        a = 0.9 * k + t * 0.9 / r ** 1.5
        R.sphere((r * math.cos(a), 0.05, r * math.sin(a)), 0.05 + 0.13 * cl * (1 + (k % 3) * 0.4), (0.62, 0.78, 0.9), d)
    _tag(R, (0, 0.3, 0), (0.0, 1.45, 0), "young star", "amber", grow(t, T[2], 0.5), 0.03)
    _tag(R, (-3.0, 0.0, 0.5), (-3.0, 1.35, 0.5), "flat, spinning disk of gas and dust", "white", grow(t, T[1], 0.5), 0.026)
    _tag(R, (0.9, 0, 0.6), (-1.3, -1.0, 1.4), "hot near the star", "orange", hot, 0.028)
    _tag(R, (2.6, 0, 0.9), (3.0, -0.85, 0.9), "farther out: cold enough for ice", "cyan", cold, 0.026)
    _pill(R, "a planetary disk: where planets are born", grow(t, T[0], 0.5) * (1 - grow(t, T[5] - 0.45, 0.4)))
    _pill(R, "grains clump into larger and larger bodies", grow(t, T[5], 0.5), "cyan")
    _note(R, "illustration, not to scale")


# ------------------------------------------------------------------ comets, asteroids, Earth
def s_ice_deliver(R, t, dur, p):
    """The early Solar System (illustration, not to scale): the young Sun, small bodies on their orbits (comets with tails,
    lumpy asteroids, many small planetesimals) and the young Earth; one body falls inward and hits Earth with a flash,
    'impacts may have delivered compounds such as amino acids'. Every step is marked 'may'. "at": [comets and asteroids,
    planetesimals, impacts, delivered]."""
    T = _T(p, dur, (0.18, 0.45, 0.78, 0.86))
    R.set_camera(yaw=0.3 + 0.05 * math.sin(0.1 * t), pitch=0.55, dist=7.2, target=(0, 0, 0), zoom=ZOOM)
    R.fit_box = BOX
    R.sphere((0, 0, 0), 0.34, "amber", 1.0, glow=True)
    ea = 2.2 + 0.045 * t          # Earth stays on the near, left side of its orbit, clear of the Sun
    re = 1.55
    E = np.array([re * math.cos(ea), 0, re * math.sin(ea)])
    R.polyline([(re * math.cos(a), 0, re * math.sin(a)) for a in np.linspace(0, 6.28, 60)], "grey", 0.01, 0.4, closed=True)
    R.sphere(E, 0.2, (0.2, 0.5, 1.0), 1.0)
    R.sphere(E + (0.05, 0.08, 0.12), 0.09, "green", 0.9)
    ca = grow(t, T[0], 0.6)
    for k in range(3):   # comets on long orbits, tails away from the Sun
        a = 1.9 + 2.1 * k + 0.08 * t
        r = 2.8 + 0.3 * k
        q = np.array([r * math.cos(a), 0.05 * k, r * math.sin(a) * 0.8])
        R.sphere(q, 0.08, ICE, ca, glow=True)
        R.line(q, q + N.norm(q) * 0.7, ICE, 0.03, 0.5 * ca)
    for k in range(6):
        a = 0.6 + 1.05 * k + 0.12 * t
        r = 2.2 + 0.12 * (k % 3)
        R.sphere((r * math.cos(a), 0, r * math.sin(a)), 0.07 + 0.02 * (k % 2), (0.6, 0.5, 0.42), ca)
    pl = grow(t, T[1], 0.8)
    rng = np.random.default_rng(12)
    for k in range(40):
        a = rng.uniform(0, 6.28) + 0.15 * t
        r = rng.uniform(1.7, 3.2)
        R.sphere((r * math.cos(a), rng.uniform(-0.05, 0.05), r * math.sin(a)), 0.035, (0.75, 0.7, 0.62), 0.8 * pl)
    u = (t - T[2] + 2.2) / 2.2
    if 0 < u < 1:
        S = np.array([2.9 * math.cos(ea + 0.9), 0.0, 2.9 * math.sin(ea + 0.9)])
        Eu = np.array([re * math.cos(2.2 + 0.045 * T[2]), 0, re * math.sin(2.2 + 0.045 * T[2])])
        q = S + (Eu - S) * ease(u)
        R.sphere(q, 0.09, (0.6, 0.5, 0.42), 1.0)
        R.line(q, q + N.norm(S - Eu) * 0.5, "white", 0.02, 0.5)
    fl = grow(t, T[2], 0.3) * (1 - grow(t, T[2] + 0.6, 1.2))
    if fl > 0:
        R.sphere(E + N.norm(E) * 0.22, 0.09, "white", fl, glow=True)
    _tag(R, (2.8, 0.05, 0.0), (3.2, 1.3, 0), "comets and asteroids", "cyan", ca, 0.028)
    _tag(R, (-2.4, 0, -1.2), (-3.0, 1.3, -1.2), "planetesimals: building blocks of planets", "white", pl, 0.026)
    _tag(R, E + (0, 0.2, 0), E + np.array([-0.7, 0.75, 0.2]), "young Earth", "blue", 1.0, 0.028)
    _pill(R, "these may have been seeded with molecules from space", grow(t, T[1], 0.5) * (1 - grow(t, T[3] - 0.2, 0.3)))
    _pill(R, "impacts may have delivered compounds such as amino acids", grow(t, T[3], 0.5), "amber", 0.03)
    _note(R, "illustration, not to scale")


# ------------------------------------------------------------------ the chain of ideas
def s_ice_chain(R, t, dur, p):
    """The proposed chain, link by link (a diagram, not a measured path): ice in space, ultraviolet light, radicals, new
    molecules, comets and asteroids, Earth, lit one after another on their words; every link is dashed ('a possibility');
    then a bracket marks the early links 'tested here: what UV light makes from a simple ice'. "at": [ice, UV, radicals,
    molecules, comets, Earth, possibility, tested]."""
    T = _T(p, dur, (0.12, 0.18, 0.24, 0.29, 0.35, 0.44, 0.55, 0.75))
    _flat(R, t, (0, 0.0, 0), 6.6)
    names = ["ice in space", "UV light", "radicals", "new molecules", "comets, asteroids", "Earth"]
    cols = ["cyan", "violet", "amber", "green", ICE, "blue"]
    pos = [(-2.9 + 1.16 * i, 0.35 * (1 if i % 2 == 0 else -1) * 0.0 + 0.1, 0) for i in range(6)]
    for i in range(6):
        g = grow(t, T[i], 0.5)
        R.sphere(pos[i], 0.26, _mix("grey", cols[i], g), 0.35 + 0.65 * g, glow=g > 0.5)
        R.label((pos[i][0], pos[i][1] + (0.62 if i % 2 == 0 else -0.62), 0), names[i], _mix("grey", cols[i], g), 0.026, 0.5 + 0.5 * g)
        if i:
            a, b = np.array(pos[i - 1]), np.array(pos[i])
            for s in np.linspace(0.3, 0.7, 4):
                R.line(a + (b - a) * (s - 0.04), a + (b - a) * (s + 0.04), "white", 0.02, 0.35 + 0.6 * g)
    ts = grow(t, T[7], 0.6)
    if ts > 0:
        x0, x1, y = pos[0][0] - 0.35, pos[3][0] + 0.35, -1.05
        R.polyline([(x0, y + 0.2, 0), (x0, y, 0), (x1, y, 0), (x1, y + 0.2, 0)], "green", 0.02, ts)
        R.label(((x0 + x1) / 2, y - 0.35, 0), "tested here: what UV light makes from a simple ice", "green", 0.026, ts)
    _pill(R, "each link is a possibility, not a proven path", grow(t, T[6], 0.5), "amber")
    _note(R, "a chain of ideas, not a measured path")


# ------------------------------------------------------------------ the vacuum chamber
def _cyl(R, c, r, h, color, alpha, n=28, axis="y"):
    c = np.asarray(c, float)
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        if axis == "y":
            q = [c + (r * math.cos(a0), -h / 2, r * math.sin(a0)), c + (r * math.cos(a1), -h / 2, r * math.sin(a1)),
                 c + (r * math.cos(a1), h / 2, r * math.sin(a1)), c + (r * math.cos(a0), h / 2, r * math.sin(a0))]
        else:
            q = [c + (-h / 2, r * math.cos(a0), r * math.sin(a0)), c + (-h / 2, r * math.cos(a1), r * math.sin(a1)),
                 c + (h / 2, r * math.cos(a1), r * math.sin(a1)), c + (h / 2, r * math.cos(a0), r * math.sin(a0))]
        R.poly(q, color, alpha)


def _chamber(R, t, alpha=1.0, window=0.0):
    steel = (0.55, 0.6, 0.68)
    _cyl(R, (0, 0, 0), 1.25, 2.1, steel, 0.28 * alpha)
    for y in (-1.05, 1.05):
        R.polyline([(1.25 * math.cos(a), y, 1.25 * math.sin(a)) for a in np.linspace(0, 6.28, 40)], "white", 0.02, 0.8 * alpha, closed=True)
    _cyl(R, (1.7, 0.45, 0), 0.25, 0.9, steel, 0.5 * alpha, 14, "x")          # port to the UV lamp
    R.sphere((2.2, 0.45, 0), 0.2, UV, alpha, glow=True)
    _cyl(R, (0, -1.5, 0), 0.3, 0.9, steel, 0.5 * alpha, 14)                   # pump port
    R.poly([(-0.55, -0.05, -0.4), (0.55, -0.05, -0.4), (0.55, -0.05, 0.4), (-0.55, -0.05, 0.4)], "cyan", alpha)   # cold plate
    R.line((0, -0.05, 0), (0, 1.05, 0), "grey", 0.05, alpha)


def s_ice_chamber(R, t, dur, p):
    """The lab system, SPACEMOUSE (simplified drawing, not the real apparatus): a steel vacuum chamber turning slowly, a cold
    plate inside where the ice forms, a port for the ultraviolet lamp and one for the pump; three conditions light on their
    words: 'almost no air', 'deep cold', 'ultraviolet light'. "at": [SPACEMOUSE, copy space, no air, cold, ultraviolet]."""
    T = _T(p, dur, (0.15, 0.4, 0.7, 0.8, 0.88))
    R.set_camera(yaw=0.5 + 0.12 * math.sin(0.12 * t), pitch=0.3, dist=6.6, target=(0.3, -0.1, 0), zoom=ZOOM)
    R.fit_box = BOX
    _chamber(R, t, grow(t, 0.2, 0.8))
    a1, a2, a3 = grow(t, T[2], 0.5), grow(t, T[3], 0.5), grow(t, T[4], 0.5)
    _tag(R, (0.55, -0.05, 0.4), (-2.6, -1.3, 0), "cold plate: the ice forms here", "cyan", grow(t, T[0] + 1.0, 0.5), 0.026)
    _tag(R, (2.2, 0.45, 0), (2.9, 1.5, 0), "ultraviolet lamp", "violet", a3, 0.028)
    _tag(R, (0, -1.9, 0), (1.7, -1.75, 0), "pump: almost no air", "white", a1, 0.028)
    _tag(R, (-0.3, -0.05, 0.3), (-2.7, 0.3, 0), "deep cold", "cyan", a2, 0.03)
    _pill(R, "SPACEMOUSE: a lab copy of the ices' conditions in space", grow(t, T[0], 0.5), "white", 0.03)
    _note(R, "simplified drawing, not the real apparatus")


def s_ice_pump(R, t, dur, p):
    """Ultra-high vacuum (illustration): a cut-away chamber full of gas molecules; the pump draws them out until almost none are
    left ('ultra-high vacuum'); then a stray molecule from the air drifts in and lands on the ice, marked 'could be mistaken for
    something the light made'. "at": [ultra-high vacuum, pumped, stray molecule, mistaken]."""
    T = _T(p, dur, (0.12, 0.3, 0.6, 0.82))
    _flat(R, t, (0, -0.1, 0), 6.4)
    W_, H_ = 2.3, 1.45
    R.polyline([(-W_, -H_, 0), (W_, -H_, 0), (W_, H_, 0), (-W_, H_, 0)], "white", 0.025, 0.9, closed=True)
    R.poly([(-0.9, -H_ + 0.25, 0), (0.9, -H_ + 0.25, 0), (0.9, -H_ + 0.4, 0), (-0.9, -H_ + 0.4, 0)], "cyan", 1.0, shade=False)
    R.label((0, -H_ - 0.32, 0), "ice on the cold plate", "cyan", 0.026)
    R.polyline([(W_, 0.35, 0), (W_ + 0.8, 0.35, 0)], "white", 0.025)
    R.polyline([(W_, -0.35, 0), (W_ + 0.8, -0.35, 0)], "white", 0.025)
    R.label((W_ + 0.5, 0.7, 0), "pump", "white", 0.028)
    rng = np.random.default_rng(1)
    n = 60
    X = rng.uniform(-W_ + 0.15, W_ - 0.15, n)
    Y = rng.uniform(-H_ + 0.55, H_ - 0.15, n)
    V = rng.normal(size=(n, 2))
    pumped = grow(t, T[1], 0.55 * (T[2] - T[1]))
    for i in range(n):
        leave = (i / n) < pumped * 0.97          # one after another, the molecules leave through the pump
        tl = T[1] + (i / n) / 0.97 * 0.55 * (T[2] - T[1])
        x = ((X[i] + 0.6 * V[i, 0] * t + W_) % (2 * W_)) - W_
        y = ((Y[i] + 0.6 * V[i, 1] * t + H_) % (2 * H_ - 0.5)) - H_ + 0.5
        if leave:
            u = min(1.0, (t - tl) / 1.0)
            x, y = x + (W_ + 0.9 - x) * u, y + (0 - y) * u
            if u >= 1:
                continue
        R.sphere((x, y, 0.02), 0.06, "grey", 0.9)
    s = grow(t, T[2], 2.2)
    if t > T[2]:
        q = np.array([W_ + 0.7 - (W_ + 0.7) * s, 0.9 - (0.9 + H_ - 0.5) * s, 0.03])
        R.sphere(q, 0.09, "red", 1.0, glow=True)
        _tag(R, q, (-1.2, 0.95, 0), "a stray molecule from the air", "red", grow(t, T[2], 0.5), 0.028)
    _pill(R, "ultra-high vacuum: almost no stray gas left", grow(t, T[0], 0.5) * (1 - grow(t, T[3] - 0.35, 0.3)))
    _pill(R, "it could be mistaken for something the light made", grow(t, T[3], 0.5), "red", 0.03)
    _note(R, "illustration")


# ------------------------------------------------------------------ methanol + ammonia
def s_ice_mix(R, t, dur, p):
    """The two molecules of the ice, ball and stick with real atoms and bonds, turning slowly side by side: methanol CH3OH (the
    simplest alcohol) and ammonia NH3; one of each is drawn because the mixing ratio is not given. Then the four elements light up
    in a legend: carbon, hydrogen, oxygen, nitrogen. "at": [methanol, ammonia, four elements]."""
    T = _T(p, dur, (0.15, 0.5, 0.75))
    _flat(R, t, (0, 0.0, 0), 6.2)
    g1, g2, g3 = grow(t, 0.2, 0.8), grow(t, T[1], 0.6), grow(t, T[2], 0.6)
    M = N.rot_y(0.45 * t) @ N.rot_x(0.25)
    _molecule(R, _center(METHANOL[0]), METHANOL[1], (-1.6, 0.35, 0), 1.35 * max(0.05, g1), M, g1)
    _molecule(R, AMMONIA[0], AMMONIA[1], (1.6, 0.35, 0), 1.4 * max(0.05, g2), N.rot_y(-0.45 * t) @ N.rot_x(0.35), g2)
    R.label((-1.6, -0.75, 0), "methanol  CH\u2083OH", "white", 0.032, g1)
    R.label((-1.6, -1.12, 0), "the simplest alcohol", "grey", 0.024, g1)
    R.label((1.6, -0.75, 0), "ammonia  NH\u2083", "white", 0.032, g2)
    R.label((1.6, -1.12, 0), "1 nitrogen, 3 hydrogens", "grey", 0.024, g2)
    for k, (e, name) in enumerate((("C", "carbon"), ("H", "hydrogen"), ("O", "oxygen"), ("N", "nitrogen"))):
        x = -2.55 + 1.7 * k
        gk = grow(t, T[2] + 0.35 * k, 0.5)
        R.sphere((x, -1.65, 0), 0.13, ELEM[e][0], gk, glow=True)
        R.label((x + 0.62, -1.65, 0), name, ELEM[e][0], 0.026, gk)
    _pill(R, "together: the four elements of every amino acid", g3, "amber", 0.03)
    _note(R, "one of each drawn: no mixing ratio shown")


# ------------------------------------------------------------------ form, irradiate, warm
def s_ice_steps(R, t, dur, p):
    """The three steps in order on one cold plate (illustration): 1 form the ice (gas molecules settle as a frosty layer),
    2 irradiate (UV photons rain onto it), 3 warm it (a thermometer rises, the volatile ice leaves as gas), leaving a thin
    brownish solid organic residue ('residue'). "at": [form, irradiate, warm, gas, residue]."""
    T = _T(p, dur, (0.22, 0.42, 0.6, 0.7, 0.85))
    _flat(R, t, (0, 0.0, 0), 6.4)
    plate_y = -0.9
    R.poly([(-2.2, plate_y, 0), (2.2, plate_y, 0), (2.2, plate_y - 0.2, 0), (-2.2, plate_y - 0.2, 0)], "grey", 1.0, shade=False)
    R.label((0, plate_y - 0.5, 0), "cold surface", "grey", 0.026)
    f = grow(t, T[0], 2.0)
    warm = grow(t, T[2], 2.5)
    ice_h = 0.5 * f * (1 - warm * 0.92)
    rng = np.random.default_rng(6)
    if t < T[0] + 2.0:
        for k in range(18):
            u = ((t - T[0]) * 0.8 + k / 18) % 1.0
            R.sphere((rng.uniform(-2, 2), 1.5 - (1.5 - plate_y - 0.2) * u, 0.02), 0.05, ICE, 0.8 * (t > T[0] - 1.0))
    if ice_h > 0.01:
        R.poly([(-2.0, plate_y, 0.01), (2.0, plate_y, 0.01), (2.0, plate_y + ice_h, 0.01), (-2.0, plate_y + ice_h, 0.01)], ICE, 0.75, shade=False)
    uv = grow(t, T[1], 0.5) * (1 - grow(t, T[2], 0.5))
    for j in range(5):
        u = ((t - T[1]) * 0.9 + j / 5) % 1.0
        _photon(R, (-1.6 + 0.8 * j, 1.8, 0.02), (-1.6 + 0.8 * j + 0.3, plate_y + 0.5, 0.02), u, UV, uv, L=0.7)
    res = grow(t, T[1] + 1.0, 2.0)
    if res > 0:
        R.poly([(-1.9, plate_y, 0.02), (1.9, plate_y, 0.02), (1.9, plate_y + 0.05 + 0.03 * res, 0.02), (-1.9, plate_y + 0.05 + 0.03 * res, 0.02)],
               RES, res * (0.35 + 0.65 * grow(t, T[4], 0.5)), shade=False)
    if warm > 0:
        for k in range(14):
            u = ((t - T[3]) * 0.6 + k / 14) % 1.0
            R.sphere((rng.uniform(-2, 2), plate_y + 0.3 + 2.0 * u, 0.02), 0.05, ICE, 0.7 * (1 - u) * grow(t, T[3], 0.5) * (1 - warm * 0.6))
        R.line((2.6, -0.8, 0), (2.6, 0.9, 0), "grey", 0.08, 1.0)
        R.line((2.6, -0.8, 0.01), (2.6, -0.8 + 1.7 * warm, 0.01), "red", 0.05, 1.0)
        R.sphere((2.6, -0.85, 0.01), 0.12, "red", 1.0)
    steps = [("1  form the ice", "cyan", T[0]), ("2  irradiate with UV", "violet", T[1]), ("3  warm it up", "red", T[2])]
    for k, (txt, c, tt) in enumerate(steps):
        on = grow(t, tt, 0.4)
        R.label((-2.45 + 2.45 * k, 1.75, 0), txt, _mix("grey", c, on), 0.026, 0.35 + 0.65 * on)
    _tag(R, (1.2, plate_y + 0.06, 0.02), (1.3, -0.15, 0), "solid organic residue", "orange", grow(t, T[4], 0.5), 0.028)
    _tag(R, (-1.0, plate_y + 1.0, 0.0), (-2.0, 0.9, 0), "the volatile ice turns back into gas", "cyan", grow(t, T[3], 0.5) * (1 - grow(t, T[4], 0.5)), 0.024)
    _note(R, "illustration, not to scale")


# ------------------------------------------------------------------ mass spectrometry
def s_ice_massspec(R, t, dur, p):
    """What a mass spectrometer does (illustration, not data): molecules from the residue get a + charge, fly to a detector and
    make peaks on a mass axis; then a close-up of two peaks near 28: carbon monoxide (about 27.995) and nitrogen (about 28.006),
    about one hundredth apart, told apart only at high resolution; then 'a precise mass usually means one formula: which atoms,
    how many'. "at": [Orbitrap, charge, mass, high resolution, CO and N2, hundredth, one formula]."""
    T = _T(p, dur, (0.1, 0.2, 0.27, 0.35, 0.45, 0.62, 0.8))
    _flat(R, t, (0, 0.0, 0), 6.6)
    zoom = grow(t, T[4] - 0.3, 0.8)
    top = 1 - zoom
    if top > 0.01:
        for k in range(6):
            u = (t * 0.5 + k / 6) % 1.0
            x = -2.8 + 3.6 * u
            R.sphere((x, 0.6 + 0.2 * math.sin(k), 0), 0.11, ("amber", "cyan", "green")[k % 3], top)
            if u > 0.15:
                R.label((x + 0.15, 0.9 + 0.2 * math.sin(k), 0), "+", "white", 0.03, top * grow(t, T[1], 0.4))
        R.polyline([(1.1, 0.1, 0), (1.1, 1.1, 0)], "white", 0.04, top)
        R.label((2.1, 0.6, 0), "measure the mass", "white", 0.026, top * grow(t, T[2], 0.5))
        R.label((-1.6, 0.0, 0), "give a charge", "amber", 0.026, top * grow(t, T[1], 0.5))
        ox, oy = -2.6, -1.5
        R.arrow((ox, oy, 0), (2.9, oy, 0), "grey", 0.014, top, 0.1)
        R.label((0.2, oy - 0.3, 0), "mass", "white", 0.026, top)
        g = grow(t, T[2], 1.5)
        for k, (x, h) in enumerate(((-2.1, 0.6), (-1.5, 1.1), (-0.8, 0.4), (-0.2, 0.9), (0.6, 0.5), (1.3, 0.75), (2.2, 0.3))):
            R.line((x, oy, 0), (x, oy + h * g, 0), "cyan", 0.035, top)
    if zoom > 0.01:
        ox, oy, Wd = -2.6, -1.35, 5.2
        R.arrow((ox, oy, 0), (ox + Wd + 0.2, oy, 0), "grey", 0.014, zoom, 0.1)
        X = lambda m: ox + (m - 27.97) / (28.03 - 27.97) * Wd
        R.label((X(28.0), oy - 0.32, 0), "mass, close up near 28 units", "white", 0.026, zoom)
        xs = np.linspace(27.97, 28.03, 160)
        sharp = grow(t, T[5] - 0.5, 1.0)
        wdt = 0.012 - 0.0095 * sharp
        for m0, c, name, ty in ((27.995, "amber", "carbon monoxide  27.995", 1.75), (28.006, "cyan", "nitrogen  28.006", 1.2)):
            y = oy + 2.3 * np.exp(-((xs - m0) / wdt) ** 2)
            R.polyline([(X(a), b, 0) for a, b in zip(xs, y)], c, 0.025, zoom)
            R.label((X(m0) + (-1.0 if c == "amber" else 1.1), oy + ty, 0), name, c, 0.028, zoom)
        R.label((X(28.0005), oy - 0.72, 0), "about one hundredth apart", "white", 0.026, grow(t, T[5], 0.5))
    _pill(R, "high-resolution Orbitrap mass spectrometry", grow(t, T[0], 0.5) * (1 - grow(t, T[3] - 0.35, 0.3)))
    _pill(R, "high resolution matters", grow(t, T[3], 0.5) * (1 - grow(t, T[6] - 0.35, 0.3)), "amber")
    _pill(R, "a precise mass usually means one formula", grow(t, T[6], 0.5), "green")
    _note(R, "illustration, not data from the study")


def s_ice_orbitrap(R, t, dur, p):
    """An Orbitrap (simplified, not to scale), in 3D: a central spindle electrode inside an outer barrel (faint); charged molecules
    circle around the spindle while swinging back and forth along it. Two ions with the same charge: the lighter (cyan) swings
    faster than the heavier (amber); small traces under them show the swings. "at": [circle, swing, lighter, heavier, many at once]."""
    T = _T(p, dur, (0.12, 0.3, 0.5, 0.62, 0.8))
    R.set_camera(yaw=0.55 + 0.1 * math.sin(0.1 * t), pitch=0.28, dist=6.4, target=(0, 0.2, 0), zoom=ZOOM)
    R.fit_box = BOX
    # spindle along x: radius bulges in the middle
    xs = np.linspace(-2.2, 2.2, 23)
    for x in np.linspace(-2.2, 2.2, 45):
        R.sphere((x, 0, 0), 0.16 + 0.14 * (1 - (x / 2.2) ** 2), (0.72, 0.74, 0.8), 1.0)
    for x in xs[::2]:
        r = 1.2 - 0.25 * (x / 2.2) ** 2
        R.polyline([(x, r * math.cos(a), r * math.sin(a)) for a in np.linspace(0, 6.28, 30)], "grey", 0.008, 0.3, closed=True)
    ions = [(0.62, "cyan", 1.6, T[2]), (0.8, "amber", 1.0, T[3])]
    sw = grow(t, T[1], 1.0)
    for k, (rad, c, om, tt) in enumerate(ions):
        a = grow(t, T[0] - 0.5 + 0.3 * k, 0.6)
        pts = []
        for s in np.linspace(max(0, t - 1.8), t, 36):
            x = 1.8 * math.sin(om * s * 1.2 + k) * min(1.0, max(0.0, (s - T[1] + 1.0) / 1.0))
            th = 5.0 * s + 2 * k
            pts.append((x, rad * math.cos(th), rad * math.sin(th)))
        R.polyline(pts, c, 0.018, 0.6 * a)
        R.sphere(pts[-1], 0.1, c, a, glow=True)
        lab = "lighter: swings faster" if k == 0 else "heavier: swings slower"
        R.label((-1.2, -1.55 - 0.42 * k, 0), lab, c, 0.028, grow(t, tt, 0.5))
        R.sphere((-2.75, -1.55 - 0.42 * k, 0), 0.1, c, grow(t, tt, 0.5), glow=True)   # colour key: the same ball as in the trap
    _tag(R, (2.2, 0.2, 0), (2.6, -1.35, 0), "central electrode", "white", grow(t, T[0], 0.5), 0.026)
    _pill(R, "they circle the electrode and swing along it", grow(t, T[0], 0.5) * (1 - grow(t, T[4] - 0.35, 0.3)))
    _pill(R, "measure the swings of many at once: their masses", grow(t, T[4], 0.5), "green", 0.03)
    _note(R, "simplified, not to scale")


def s_ice_isotope(R, t, dur, p):
    """Isotope labelling (illustration, not data from the study): a generic peak for one product made from ordinary ice; then the
    ice is made with heavier atoms (carbon 13 for 12, nitrogen 15 for 14) and the same product's peak sits further right, one
    step for each labelled atom (three steps here, as an example): 'the shift counts those atoms'. "at": [labeled, heavier forms,
    carbon, nitrogen, heavier product, shift, confirmed]."""
    T = _T(p, dur, (0.1, 0.22, 0.35, 0.45, 0.6, 0.72, 0.88))
    _flat(R, t, (0, 0.0, 0), 6.6)
    ox, oy, Wd = -2.8, -1.0, 5.6
    R.arrow((ox, oy, 0), (ox + Wd + 0.2, oy, 0), "grey", 0.014, 1.0, 0.1)
    R.label((0.0, oy - 0.3, 0), "mass", "white", 0.026)
    xs = np.linspace(0, 1, 120)
    x0, step = 0.22, 0.12
    y = oy + 1.7 * np.exp(-((xs - x0) / 0.012) ** 2)
    R.polyline([(ox + a * Wd, b, 0) for a, b in zip(xs, y)], "white", 0.024, 1.0)
    R.label((ox + x0 * Wd, oy + 2.0, 0), "made from ordinary ice", "white", 0.026)
    sh = grow(t, T[4], 1.5)
    if t > T[4]:
        x1 = x0 + 3 * step * sh
        y = oy + 1.7 * np.exp(-((xs - x1) / 0.012) ** 2)
        R.polyline([(ox + a * Wd, b, 0.01) for a, b in zip(xs, y)], "green", 0.028, 1.0)
        R.label((ox + x1 * Wd + 0.35, oy + 2.0, 0), "made from labeled ice", "green", 0.026, sh)
        sc = grow(t, T[5], 0.6)
        for k in range(3):
            a = ox + (x0 + step * k) * Wd
            b = ox + (x0 + step * (k + 1)) * Wd
            R.arrow((a, oy + 0.35, 0.02), (b, oy + 0.35, 0.02), "amber", 0.02, grow(t, T[5] + 0.4 * k, 0.4), 0.12)
            R.label(((a + b) / 2, oy + 0.62, 0), "+1", "amber", 0.026, grow(t, T[5] + 0.4 * k, 0.4))
        R.label((ox + (x0 + 1.5 * step) * Wd, oy - 0.65, 0), "shift = how many labeled atoms (3 in this example)", "amber", 0.024, sc)
    c = grow(t, T[2], 0.5)
    n = grow(t, T[3], 0.5)
    R.label((1.95, 0.5, 0), "carbon 12  \u2192  carbon 13", "cyan", 0.028, c)
    R.label((1.95, 0.05, 0), "nitrogen 14  \u2192  nitrogen 15", "blue", 0.028, n)
    _pill(R, "ice made with heavier forms of the atoms", grow(t, T[0], 0.5) * (1 - grow(t, T[6] - 0.35, 0.3)))
    _pill(R, "this confirmed which atoms were carbon and which nitrogen", grow(t, T[6], 0.5), "green", 0.03)
    _note(R, "illustration, not data from the study")


# ------------------------------------------------------------------ what came out
def s_ice_hmt(R, t, dur, p):
    """Hexamethylenetetramine, C6H12N4, ball and stick in 3D with its real bonds, turning slowly: four nitrogen atoms (blue) and
    six carbon atoms (grey) linked into a cage (each carbon bonded to two nitrogens, like adamantane), two hydrogens on each
    carbon (twelve, on the outside). The cage bonds glow, then the hydrogens light. "at": [name, cage, six carbons, four
    nitrogens, twelve hydrogens]."""
    T = _T(p, dur, (0.25, 0.45, 0.58, 0.7, 0.85))
    R.set_camera(yaw=0.0, pitch=0.2, dist=6.0, target=(0, 0, 0), zoom=ZOOM)
    R.fit_box = BOX
    atoms, bonds = HMT
    g = grow(t, 0.3, 1.0)
    cC, cN, cH = grow(t, T[2], 0.5), grow(t, T[3], 0.5), grow(t, T[4], 0.5)
    hi = {}
    for i, (e, _) in enumerate(atoms):
        hi[i] = {"C": ("amber", cC), "N": ("cyan", cN), "H": ("white", 0.0)}[e]
    P = _molecule(R, atoms, bonds, (0, 0.1, 0), 1.0 * max(0.05, g), N.rot_y(0.3 * t) @ N.rot_x(0.4), g, hi, 0.06)
    for i, (e, _) in enumerate(atoms):
        if e == "H":
            R.sphere(P[i], 0.16, "white", 0.5 * cH, glow=True)
    R.label((-2.7, 0.5, 0), "6 carbon atoms", "amber", 0.03, cC)
    R.label((-2.7, -0.3, 0), "4 nitrogen atoms", "cyan", 0.03, cN)
    hs = [P[i] for i, (e, _) in enumerate(atoms) if e == "H"]
    _tag(R, max(hs, key=lambda q: q[0]), (2.7, 0.9, 0), "12 hydrogens outside", "white", grow(t, T[4], 0.3), 0.03)
    _pill(R, "hexamethylenetetramine: a cage-shaped molecule", grow(t, T[0], 0.5), "white", 0.03)
    R.label((0, -2.15, 0), "C\u2086H\u2081\u2082N\u2084", "white", 0.034, grow(t, T[1], 0.5))
    _note(R, "ball-and-stick model")


def s_ice_arrows(R, t, dur, p):
    """Direction only (the article gives no amounts): two columns, 'starting ice' and 'residue'; an arrow for nitrogen pointing
    up and one for oxygen pointing down, both the same arbitrary length, no bars, no numbers; then 'nitrogen concentrated in the
    solid' and the amine group (N with two H) every amino acid carries. "at": [richer in nitrogen, poorer in oxygen, not leftover,
    concentrated, amine group]."""
    T = _T(p, dur, (0.12, 0.25, 0.45, 0.62, 0.82))
    _flat(R, t, (0, 0.0, 0), 6.4)
    R.label((-1.9, 1.5, 0), "starting ice", "cyan", 0.032)
    R.label((1.9, 1.5, 0), "residue", "orange", 0.032)
    R.arrow((-0.9, 0.9, 0), (0.9, 0.9, 0), "grey", 0.02, 0.8, 0.15)
    R.poly([(-2.7, -1.2, -0.05), (-1.1, -1.2, -0.05), (-1.1, 1.1, -0.05), (-2.7, 1.1, -0.05)], ICE, 0.18, shade=False)
    R.poly([(1.1, -1.2, -0.05), (2.7, -1.2, -0.05), (2.7, 1.1, -0.05), (1.1, 1.1, -0.05)], RES, 0.22, shade=False)
    gN, gO = grow(t, T[0], 0.8), grow(t, T[1], 0.8)
    R.arrow((1.5, -0.55, 0), (1.5, -0.55 + 1.2 * gN + 0.01, 0), "blue", 0.08, gN, 0.3)
    R.label((1.5, -0.85, 0), "nitrogen", "blue", 0.028, gN)
    R.arrow((2.3, 0.6, 0), (2.3, 0.6 - 1.2 * gO - 0.01, 0), "red", 0.08, gO, 0.3)
    R.label((2.3, 0.85, 0), "oxygen", "red", 0.028, gO)
    R.label((-1.9, 0.0, 0), "the reference", "cyan", 0.026, 0.9)
    _pill(R, "richer in nitrogen, poorer in oxygen than the starting ice", max(gN, gO) * (1 - grow(t, T[2] - 0.35, 0.3)), "white", 0.03)
    _pill(R, "not just leftover starting ice", grow(t, T[2], 0.5) * (1 - grow(t, T[3] - 0.35, 0.3)), "amber")
    _pill(R, "nitrogen concentrated in the solid", grow(t, T[3], 0.5), "blue")
    am = grow(t, T[4], 0.6)
    if am > 0.01:
        atoms = [("N", (0, 0, 0)), ("H", (-0.45, -0.35, 0.1)), ("H", (0.45, -0.35, 0.1)), ("C", (0, 0.6, 0))]
        _molecule(R, atoms, [(0, 1, 1), (0, 2, 1), (0, 3, 1)], (0.0, -0.55, 0.3), 0.9, N.rot_y(0.4 * math.sin(t)), am)
        R.label((0.0, -1.5, 0), "amine group: in every amino acid", "blue", 0.026, am)
    _note(R, "direction only: the article gives no amounts")


def s_ice_tiles(R, t, dur, p):
    """A 5 x 4 grid of 20 unnamed tiles for the 20 protein amino acids; 15 light up one after another, each 'formula match' (no
    names: the article does not list which fifteen, so the lit ones are placed as a picture, not as data); '15 of 20: three in
    four'; then a small methanol and ammonia with 'each starting molecule: at most one carbon atom'. "at": [formulas matched,
    fifteen, twenty, three out of four, at most one carbon]."""
    T = _T(p, dur, (0.08, 0.2, 0.32, 0.5, 0.75))
    _flat(R, t, (0, 0.0, 0), 6.4)
    order = [0, 6, 12, 18, 3, 9, 15, 1, 7, 13, 19, 4, 10, 16, 2]      # which tiles light: a picture, not a list
    lit = {}
    span = max(0.5, T[2] - T[1] + 0.8)
    for k, i in enumerate(order):
        lit[i] = grow(t, T[1] - 0.3 + span * k / 15, 0.3)
    slide = grow(t, T[3] + 0.6, 0.8)                 # the grid makes room first, during "three out of every four"
    shift = grow(t, T[4] - 0.3, 0.6)
    gx = -1.9 * slide
    for i in range(20):
        r, c = divmod(i, 5)
        x, y = gx - 1.6 + 0.8 * c, 1.05 - 0.72 * r
        g = lit.get(i, 0.0)
        col = _mix((0.25, 0.28, 0.35), "green", g)
        R.poly([(x - 0.33, y - 0.29, 0), (x + 0.33, y - 0.29, 0), (x + 0.33, y + 0.29, 0), (x - 0.33, y + 0.29, 0)], col, 0.95, edge="white", shade=False)
    n = sum(1 for v in lit.values() if v > 0.5)
    R.label((gx, -1.85, 0), f"{n} of 20 protein amino acids: formula match", "green", 0.028, grow(t, T[1], 0.5))
    _pill(R, "a formula match for three out of every four", grow(t, T[3], 0.5) * (1 - grow(t, T[4] - 0.35, 0.3)), "green")
    if shift > 0.01:
        M = N.rot_y(0.5 * t)
        _molecule(R, _center(METHANOL[0]), METHANOL[1], (1.75, 1.0, 0), 0.8, M, shift)
        _molecule(R, AMMONIA[0], AMMONIA[1], (1.75, -0.1, 0), 0.85, M, shift)
        R.label((1.75, -1.0, 0), "at most 1 carbon each", "amber", 0.024, shift)
        _pill(R, "each starting molecule held at most one carbon atom", grow(t, T[4], 0.5), "amber", 0.03)
    _note(R, "tiles unnamed: the article does not list which fifteen")


def s_ice_formulas(R, t, dur, p):
    """Three formula cards, one after another: 'arginine', 'asparagine' and 'C7 amino acid? (seven carbon atoms)', each stamped
    'formula match, structure not determined'; no side chains are drawn. "at": [arginine, asparagine, seven carbons]."""
    T = _T(p, dur, (0.3, 0.42, 0.75))
    _flat(R, t, (0, 0.0, 0), 6.4)
    cards = [("arginine", "cyan"), ("asparagine", "amber"), ("C7 amino acid?", "violet")]
    for k, (name, c) in enumerate(cards):
        g = 0.3 + 0.7 * grow(t, T[k], 0.6)
        x = -2.15 + 2.15 * k
        y = 0.1 + 0.15 * (1 - g)
        R.poly([(x - 0.95, y - 0.9, 0), (x + 0.95, y - 0.9, 0), (x + 0.95, y + 0.9, 0), (x - 0.95, y + 0.9, 0)], _mix((0.1, 0.12, 0.18), c, 0.25), 0.95 * g,
               edge=c, shade=False)
        R.label((x, y + 0.45, 0.02), name, c, 0.03, g)
        if k == 2:
            R.label((x, y + 0.05, 0.02), "7 carbon atoms", "white", 0.024, g)
        R.label((x, y - 0.35, 0.02), "formula match", "green", 0.024, g)
        R.label((x, y - 0.65, 0.02), "structure not determined", "grey", 0.022, g)
    _pill(R, "among the formulas", grow(t, T[0] - 0.5, 0.5))
    _note(R, "formula matches only: structures not determined")


# ------------------------------------------------------------------ Bennu
BEN = _fib(260, 1.0)
BENL = 1 + 0.12 * np.abs(BEN[:, 1]) * -1 + 0.08 * np.sin(5 * BEN[:, 0] + 2 * BEN[:, 2])   # spinning-top-ish: wider at the equator


def s_ice_bennu(R, t, dur, p):
    """Asteroid Bennu (illustration, not to scale): a rubble pile of boulders of many sizes turning slowly; a small spacecraft
    touches the surface, then its sample capsule travels off toward a small Earth ('sample returned to Earth, 2023'; 'handled to
    keep out contamination from Earth'); then 'organic molecules reported in the samples'. "at": [Bennu, leftover, OSIRIS-REx,
    brought back, care, reported]."""
    T = _T(p, dur, (0.1, 0.2, 0.38, 0.52, 0.66, 0.85))
    R.set_camera(yaw=0.3 + 0.05 * math.sin(0.1 * t), pitch=0.2, dist=6.6, target=(0.5, 0, 0), zoom=ZOOM)
    R.fit_box = BOX
    M = N.rot_y(0.15 * t)
    rng = np.random.default_rng(21)
    sizes = rng.uniform(0.1, 0.32, len(BEN))
    shade = rng.uniform(0.0, 0.25, len(BEN))
    O = np.array([-0.8, 0, 0])
    R.sphere(O, 1.05, (0.22, 0.2, 0.19), 1.0)
    for q, l, s, sh in zip(BEN, BENL, sizes, shade):
        R.sphere(O + M @ (q * 1.2 * l), s, (0.3 + sh, 0.28 + sh, 0.26 + sh), 1.0)
    sc = grow(t, T[2], 0.6)
    tp = O + np.array([0.0, 1.5, 0.3]) - np.array([0, 0.25, 0]) * math.sin(math.pi * min(1, max(0, (t - T[2]) / 2.0)))
    if sc > 0.01:
        R.poly([tp + (-0.25, 0.05, 0), tp + (0.25, 0.05, 0), tp + (0.25, 0.3, 0), tp + (-0.25, 0.3, 0)], "white", sc)
        R.line(tp + (-0.25, 0.18, 0), tp + (-0.85, 0.18, 0), "blue", 0.08, sc)
        R.line(tp + (0.25, 0.18, 0), tp + (0.85, 0.18, 0), "blue", 0.08, sc)
        R.line(tp, tp + (0, -0.35, 0), "grey", 0.02, sc)
    E = np.array([2.9, 0.4, -0.3])
    R.sphere(E, 0.32, "blue", grow(t, T[3] - 0.5, 0.6), glow=True)
    u = ease((t - T[3]) / 2.5)
    if t > T[3]:
        cp = tp + (E - tp) * u
        R.sphere(cp, 0.08, "amber", 1.0, glow=True)
        R.polyline([tp + (E - tp) * s for s in np.linspace(0, u, 12)], "amber", 0.012, 0.5)
    _tag(R, O + (-0.9, -0.9, 0.3), (-2.6, -1.55, 0), "asteroid Bennu: a rubble pile", "amber", grow(t, T[0], 0.5), 0.028)
    _tag(R, tp + (0.3, 0.3, 0), (1.0, 1.7, 0), "OSIRIS-REx spacecraft", "white", sc, 0.028)
    _tag(R, E + (0, 0.32, 0), (2.9, 1.3, -0.3), "sample back on Earth, 2023", "blue", grow(t, T[3], 0.5), 0.026)
    _pill(R, "left over from the early Solar System", grow(t, T[1], 0.5) * (1 - grow(t, T[4] - 0.35, 0.3)))
    _pill(R, "handled with care to keep out contamination from Earth", grow(t, T[4], 0.5) * (1 - grow(t, T[5] - 0.35, 0.3)), "cyan", 0.03)
    _pill(R, "organic molecules reported in the samples", grow(t, T[5], 0.5), "green")
    _note(R, "illustration, not to scale")


# ------------------------------------------------------------------ isomers
def s_ice_isomers(R, t, dur, p):
    """Structural isomers, an example (not from the study): ethanol and dimethyl ether, both C2H6O, ball and stick with their real
    bonds, side by side; the same formula label under both, then a balance shows the same mass; the joins that differ (C-C-O and
    C-O-C) glow with 'a mass spectrometer can't see how atoms are joined'. "at": [cannot tell, same atoms, different shape,
    weighs, joined]."""
    T = _T(p, dur, (0.12, 0.35, 0.5, 0.72, 0.85))
    _flat(R, t, (0, 0.1, 0), 6.4)
    g1 = grow(t, 0.2, 0.8)
    j = grow(t, T[4], 0.5)
    M1 = N.rot_y(0.35 * math.sin(0.3 * t)) @ N.rot_x(0.2)
    P1 = _molecule(R, ETH[0], ETH[1], (-1.7, 0.6, 0), 1.2 * max(0.05, g1), M1, g1, {0: ("amber", 0), 1: ("amber", j), 2: ("amber", j)})
    P2 = _molecule(R, DME[0], DME[1], (1.7, 0.6, 0), 1.2 * max(0.05, g1), M1, g1, {1: ("amber", j)})
    R.label((-1.7, -0.45, 0), "C\u2082H\u2086O", "white", 0.034, grow(t, T[1], 0.6))
    R.label((1.7, -0.45, 0), "C\u2082H\u2086O", "white", 0.034, grow(t, T[1], 0.6))
    R.label((-1.7, -0.85, 0), "ethanol", "grey", 0.026, grow(t, T[2], 0.5))
    R.label((1.7, -0.85, 0), "dimethyl ether", "grey", 0.026, grow(t, T[2], 0.5))
    w = grow(t, T[3], 0.6)
    if w > 0.01:
        R.line((-1.7, -1.45, 0), (1.7, -1.45, 0), "white", 0.03, w)
        R.poly([(0, -1.45, 0), (0.22, -1.85, 0), (-0.22, -1.85, 0)], "white", w, shade=False)
        R.label((0, -2.1, 0), "same mass", "white", 0.026, w)
    _pill(R, "same atoms, different arrangement: isomers", grow(t, T[1], 0.5) * (1 - grow(t, T[4] - 0.35, 0.3)))
    _pill(R, "a mass spectrometer can't see how the atoms are joined", grow(t, T[4], 0.5), "amber", 0.03)
    if t < T[1]:
        _pill(R, "this analysis cannot tell isomers apart", grow(t, T[0], 0.5) * (1 - grow(t, T[1] - 0.35, 0.3)), "amber")
    _note(R, "example")


def s_ice_alasar(R, t, dur, p):
    """Alanine and sarcosine (an example of isomers, not a result of this study), ball and stick with real bonds: alanine
    H2N-CH(CH3)-COOH and sarcosine CH3-NH-CH2-COOH, both C3H7NO2; alanine marked 'protein amino acid', sarcosine 'not one of the
    twenty'; then 'possible amino acids, not confirmed ones', then the caution: a rich mix holds many formulas, so some
    matches could be chance. "at": [alanine, formula, sarcosine, not one of the twenty, possible, caution]."""
    T = _T(p, dur, (0.05, 0.12, 0.35, 0.45, 0.58, 0.72))
    _flat(R, t, (0, 0.15, 0), 6.4)
    g1, g2 = grow(t, T[0], 0.6), grow(t, T[2], 0.6)
    M = N.rot_y(0.3 * math.sin(0.25 * t)) @ N.rot_x(0.15)
    _molecule(R, _center(ALA[0]), ALA[1], (-2.0, 1.05, 0), 0.9 * max(0.05, g1), M, g1)
    M2 = N.rot_y(0.25 * math.sin(0.25 * t)) @ N.rot_x(-0.55)      # tipped so every hydrogen shows
    _molecule(R, _center(SAR[0]), SAR[1], (2.0, 1.05, 0), 0.8 * max(0.05, g2), M2, g2)
    R.label((-2.0, -0.3, 0), "alanine", "green", 0.032, g1)
    R.label((2.0, -0.3, 0), "sarcosine", "amber", 0.032, g2)
    R.label((-2.0, -0.8, 0), "C\u2083H\u2087NO\u2082", "white", 0.03, grow(t, T[1], 0.5))
    R.label((2.0, -0.8, 0), "C\u2083H\u2087NO\u2082", "white", 0.03, g2)
    R.label((-2.0, -1.3, 0), "a protein amino acid", "green", 0.024, g1)
    R.label((2.0, -1.3, 0), "not one of the twenty", "amber", 0.024, grow(t, T[3], 0.5))
    _pill(R, "same formula: the results show possible amino acids, not confirmed ones", grow(t, T[4], 0.5) * (1 - grow(t, T[5] - 0.35, 0.3)), "white", 0.028)
    _pill(R, "caution: some matches could be chance", grow(t, T[5], 0.5), "amber", 0.028)
    _note(R, "example of isomers, not a result of this study")


# ------------------------------------------------------------------ how sure
def s_ice_check(R, t, dur, p):
    """How sure: a two-row checklist. 'Nitrogen-rich residues with these formulas' - 'measured in the lab' (green tick); 'the same
    chemistry in space, products reached Earth' - 'still a possibility' (amber question mark); then three limits appear:
    'one kind of ice, one lab system', 'real space ices: mostly water ice', 'no lab can copy millions of years'.
    "at": [measured, possibility, one kind of ice, water ice, millions of years]."""
    T = _T(p, dur, (0.15, 0.33, 0.52, 0.66, 0.82))
    _flat(R, t, (0, 0.0, 0), 6.4)
    rows = [("lab ice makes nitrogen-rich residues with these formulas", "measured", "green", T[0]),
            ("same chemistry in space, products reached Earth", "a possibility", "amber", T[1])]
    for k, (txt, verdict, c, tt) in enumerate(rows):
        g = 0.3 + 0.7 * grow(t, tt, 0.6)
        y = 1.35 - 0.8 * k
        R.label((-0.9, y, 0), txt, "white", 0.026, g)
        x = 2.7
        if c == "green":
            R.polyline([(x - 0.18, y, 0), (x - 0.05, y - 0.15, 0), (x + 0.2, y + 0.18, 0)], "green", 0.05, g)
        else:
            R.label((x, y, 0), "?", "amber", 0.045, g)
        R.label((x, y - 0.33, 0), verdict, c, 0.024, g)
    lims = ["one kind of ice, in one lab system", "real space ices are mostly water ice", "no lab can copy millions of years of drifting"]
    for k, txt in enumerate(lims):
        g = grow(t, T[2 + k], 0.6)
        y = -0.35 - 0.52 * k
        R.sphere((-2.9, y, 0), 0.07, "red", g, glow=True)
        R.label((-0.3, y, 0), txt, "red", 0.026, g)
    _pill(R, "how sure can we be?", grow(t, 0.2, 0.5))
    _note(R, "what was measured, and what was not")


def s_ice_split(R, t, dur, p):
    """What would settle it (illustration): one peak in a spectrum ('one formula: C3H7NO2') branches into four panels, each a
    different real molecule with that same formula (alanine, sarcosine, beta-alanine, lactamide; ball and stick with real bonds),
    none highlighted as the answer; 'a method that tells isomers apart'; 'amino acid or look-alike?'; then 'ice photochemistry:
    chemistry driven by light in ice' as 'one possible source'. "at": [settle, tell apart, amino acids or look-alikes,
    photochemistry, one possible source]."""
    T = _T(p, dur, (0.05, 0.18, 0.35, 0.62, 0.82))
    _flat(R, t, (0, -0.05, 0), 6.6)
    px, py = 0.0, -1.55
    xs = np.linspace(-0.55, 0.55, 60)
    y = py + 1.0 * np.exp(-(xs / 0.07) ** 2)
    R.polyline([(px + a, b, 0) for a, b in zip(xs, y)], "white", 0.025, 1.0)
    R.line((px - 0.7, py, 0), (px + 0.7, py, 0), "grey", 0.014, 1.0)
    R.label((px - 1.75, py + 0.2, 0), "one formula: C\u2083H\u2087NO\u2082", "white", 0.026)
    mols = [ALA, SAR, BALA, LACT]
    hw, hh = 0.78, 0.62
    for k, (atoms, bonds) in enumerate(mols):
        x, yy = -2.55 + 1.7 * k, 0.75
        g = grow(t, T[1] + 0.3 * k, 0.6)
        R.line((px, py + 1.0, 0), (x, yy - hh, 0), "grey", 0.012, 0.8 * g)        # to the panel's bottom edge
        R.polyline([(x - hw, yy - hh, -0.02), (x + hw, yy - hh, -0.02), (x + hw, yy + hh, -0.02), (x - hw, yy + hh, -0.02)], "grey", 0.01, 0.9 * g,
                   closed=True)
        M = N.rot_y(0.25 * math.sin(0.3 * t + k)) @ N.rot_x(0.25)
        _molecule(R, _center(atoms), bonds, (x, yy + 0.02, 0.3), 0.29, M, g)
    R.label((0.0, 1.62, 0), "four possible structures, one formula: which is it?", "grey", 0.026, grow(t, T[1], 0.5))
    _pill(R, "what would settle more of it? a method that tells isomers apart", grow(t, T[0], 0.5) * (1 - grow(t, T[3] - 0.35, 0.3)), "white", 0.028)
    R.label((px + 1.85, py + 0.2, 0), "amino acid or look-alike?", "amber", 0.026, grow(t, T[2], 0.5))
    _pill(R, "ice photochemistry: chemistry driven by light in ice, one possible source", grow(t, T[3], 0.5), "violet", 0.028)
    _note(R, "illustration: four real molecules with one formula")


def s_ice_overlap(R, t, dur, p):
    """Counts only: 17 balls, one per formula consistent with amino acids, drop one after another into two level trays: 11 (cyan)
    'also reported in Bennu samples' and 6 (amber) 'the other six'; counters sit above each tray; no names on the balls. Then
    'nearly two in three', then 'matching formulas don't prove where Bennu's molecules came from'. "at": [first ball, all down,
    nearly two in three, don't prove]."""
    T = _T(p, dur, (0.03, 0.22, 0.25, 0.45))
    _flat(R, t, (0, -0.1, 0), 6.4)
    trays = [(-1.7, 11, "cyan", "also reported in Bennu samples"), (1.8, 6, "amber", "the other six")]
    order = [0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 0, 1, 0, 1]      # 11 zeros, 6 ones
    span = max(1.0, T[1] - T[0])
    cnt, landed = [0, 0], [0, 0]
    for q, i in enumerate(order):
        t0 = T[0] + span * q / len(order)
        if t < t0:
            break
        j = cnt[i]; cnt[i] += 1
        cx = trays[i][0]
        x = cx + (j % 4 - 1.5) * 0.36
        yb = -1.2 + 0.36 * (j // 4)
        u = min(1.0, (t - t0) / 0.5)
        landed[i] += u >= 1
        R.sphere((x, yb + (1.2 - yb) * (1 - u * u), 0), 0.16, trays[i][2], 1.0)
    for i, (cx, n, c, name) in enumerate(trays):
        R.line((cx - 0.85, -1.42, 0), (cx + 0.85, -1.42, 0), "grey", 0.03, 1.0)
        R.label((cx, -1.78, 0), name, c, 0.027)
        R.label((cx - 1.25, -0.85, 0), str(landed[i]), c, 0.05)
    R.label((0.0, 1.75, 0), "1 ball = 1 formula (of 17)", "white", 0.026, grow(t, 0.3, 0.5))
    _pill(R, "11 of 17: nearly two in every three", grow(t, T[2], 0.5) * (1 - grow(t, T[3] - 0.35, 0.3)), "cyan")
    _pill(R, "matching formulas don't prove where Bennu's molecules came from", grow(t, T[3], 0.5), "amber", 0.028)
    _note(R, "counts only: no names on the balls")


SCENES.update({
    "ice_grain": s_ice_grain, "ice_amino": s_ice_amino, "ice_rock": s_ice_rock, "ice_miller": s_ice_miller, "ice_radical": s_ice_radical,
    "ice_disk": s_ice_disk, "ice_deliver": s_ice_deliver, "ice_chain": s_ice_chain, "ice_chamber": s_ice_chamber, "ice_pump": s_ice_pump,
    "ice_mix": s_ice_mix, "ice_steps": s_ice_steps, "ice_massspec": s_ice_massspec, "ice_orbitrap": s_ice_orbitrap,
    "ice_isotope": s_ice_isotope, "ice_hmt": s_ice_hmt, "ice_arrows": s_ice_arrows, "ice_tiles": s_ice_tiles,
    "ice_formulas": s_ice_formulas, "ice_bennu": s_ice_bennu, "ice_isomers": s_ice_isomers, "ice_alasar": s_ice_alasar,
    "ice_check": s_ice_check, "ice_split": s_ice_split, "ice_overlap": s_ice_overlap,
})
