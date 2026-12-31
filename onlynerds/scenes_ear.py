"""Only Nerds scenes (31 Dec 2026): ear. Registered at the end of nerd3d.py.

The middle-ear muscle (stapedius) reflex. One schematic 3D middle ear is the backbone of the anatomy scenes: the ear canal, the eardrum,
the three small bones (hammer/malleus, anvil/incus, stirrup/stapes, whose footplate sits in the cochlea's oval window), the stapedius
muscle pulling on the stapes, the inner ear (vestibule, semicircular canals, cochlea) and, for the reflex loop, a schematic brainstem.
Textbook anatomy, NOT to scale, motion exaggerated; every scene says so. The source gives no numbers (no times, levels, pitches or data),
so every curve here is a schematic shape with unlabelled axes and is marked "schematic". Every "at" list holds shares of the scene's whole
duration (PAD before the line included), measured from the narration audio.
"""
import math
import numpy as np
import nerd3d as N

SCENES = {}
ease, grow = N.ease, N.grow
ZOOM = 1.2
BOX = (0.05, 0.215, 0.95, 0.865)   # clear of the pill at the top (0.16) and the note at the bottom (0.9)
BONE = (0.93, 0.86, 0.70)
MUSC = (0.86, 0.30, 0.32)
DRUM = (0.95, 0.70, 0.62)
INNER = (0.55, 0.62, 0.95)


def _at(p, i, d):
    a = p.get("at") or []
    return float(a[i]) if i < len(a) else d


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
    if not getattr(R, "plain", False):
        R.line(anchor, anchor + (pos - anchor) * 0.8, color, 0.007, 0.75 * a)
        R.sphere(anchor, 0.03, color, a)
    R.label(pos, text, color, size, a)


def _pill(R, text, y, a, color="white", size=0.034, x=0.5):
    R.screen_text(text, x, y, size, color, a, pill=True, weight="SemiBold")


def _note(R, text, y=0.9, a=1.0):
    R.screen_text(text, 0.5, y, 0.026, "grey", a, pill=True, weight="SemiBold")


def _flat(R, t, target=(0.0, 0.0, 0.0), dist=6.4):
    """Camera for the schematic diagrams: straight on, a slow small sway."""
    R.set_camera(yaw=0.04 * math.sin(0.2 * t), pitch=0.03, dist=dist, target=target, zoom=ZOOM)
    R.fit_box = BOX


def _path_pt(pts, u):
    """Point at share u (0..1) of the length along a polyline."""
    pts = np.asarray(pts, float)
    seg = np.linalg.norm(np.diff(pts, axis=0), axis=1)
    L = np.concatenate([[0], np.cumsum(seg)])
    s = max(0.0, min(1.0, u)) * L[-1]
    i = min(len(seg) - 1, int(np.searchsorted(L, s, side="right") - 1))
    return pts[i] + (pts[i + 1] - pts[i]) * ((s - L[i]) / max(1e-9, seg[i]))


def _path_part(pts, u0, u1, n=24):
    return [_path_pt(pts, u0 + (u1 - u0) * k / (n - 1)) for k in range(n)]


def _smooth(pts, n=40):
    """Catmull-Rom through a few control points (a smooth nerve path)."""
    P = [np.asarray(q, float) for q in pts]
    P = [P[0]] + P + [P[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for s in np.linspace(0, 1, max(2, n // (len(P) - 3)), endpoint=False):
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * s + (2 * p0 - 5 * p1 + 4 * p2 - p3) * s * s + (-p0 + 3 * p1 - 3 * p2 + p3) * s ** 3))
    out.append(P[-2])
    return np.array(out)


# ------------------------------------------------------------------ the schematic middle ear
UMBO = np.array([-1.22, -0.1, 0.0])
MAL = [UMBO, np.array([-1.36, 0.42, 0.0]), np.array([-1.2, 0.78, 0.0])]
MALH = np.array([-1.12, 0.88, 0.0])
INCB = np.array([-0.82, 0.88, 0.0])
INC = [np.array([-0.84, 0.8, 0.0]), np.array([-0.66, 0.26, 0.0]), np.array([-0.5, 0.15, 0.0])]
STH = np.array([-0.46, 0.12, 0.0])
FP = np.array([-0.05, 0.06, 0.0])
VEST = np.array([0.24, 0.06, 0.0])
CC = np.array([0.86, -0.5, 0.18])             # cochlea centre (modiolus)
M0 = np.array([-0.8, -0.8, -0.5])              # muscle base (in the bony wall)
M1 = np.array([-0.57, -0.3, -0.22])            # muscle end where the tendon starts
BS = np.array([2.55, 1.0, -0.3])               # brainstem bottom


def _cochlea_pts():
    a = N.norm(np.array([0.25, -0.1, 1.0]))
    start = np.array([0.36, -0.12, 0.0])
    d = start - CC
    u = N.norm(d - a * (d @ a))
    v = np.cross(a, u)
    th = np.arange(0, 2.6 * 2 * math.pi, 0.26)
    r = 0.55 * np.exp(-0.16 * th)
    P = CC + np.outer(r * np.cos(th), u) + np.outer(r * np.sin(th), v) + np.outer(0.32 * th / th[-1], a)
    rad = 0.15 * np.exp(-0.12 * th) + 0.035
    return P, rad


COCH, COCHR = _cochlea_pts()
AFF = _smooth([CC, (1.45, -0.35, 0.05), (2.15, 0.35, -0.2), BS + (-0.05, 0.02, 0)], 40)        # cochlea -> brainstem
EFF = _smooth([BS + (-0.3, 0.05, 0), (1.95, -0.95, -0.55), (0.6, -1.35, -0.7), (-0.4, -1.2, -0.62), M0 + (0.02, -0.05, 0)], 48)  # brainstem -> muscle


def _ring_yz(c, ry, rz, k=20):
    return [c + np.array([0.0, ry * math.cos(q), rz * math.sin(q)]) for q in np.linspace(0, 2 * math.pi, k, endpoint=False)]


def _ear(R, t, vib=0.0, con=0.0, hi=None, alpha=1.0, canal=True, inner=True, waves=0.0, loud=0.0, o=(0, 0, 0), k=1.0, stiff=0.0):
    """Draw the schematic middle ear. vib: vibration (0..1, exaggerated); con: stapedius contraction (0..1); hi: part -> (colour, amount)
    for drum, malleus, incus, stapes, muscle, cochlea; waves/loud: sound rings in the canal; o, k: offset and scale; stiff: amber glow
    on the bone joints (a stiffer chain)."""
    hi = hi or {}
    O, K = np.asarray(o, float), float(k)
    W = lambda q: O + K * np.asarray(q, float)

    def colr(part, base):
        c, a = hi.get(part, ("white", 0.0))
        return _mix(base, c, a)

    amp = vib * 0.05 * (1 - 0.55 * stiff) * math.sin(2 * math.pi * 1.4 * t)
    dx = np.array([amp, 0.0, 0.0])
    pull = con * np.array([0.0, -0.025, -0.06])
    # ear canal
    if canal:
        for x in np.linspace(-3.1, -1.5, 6):
            R.polyline([W(q) for q in _ring_yz(np.array([x, -0.05, 0]), 0.42, 0.42, 24)], "grey", 0.008, 0.35 * alpha, closed=True)
        for s in (1, -1):
            R.line(W((-3.1, -0.05 + 0.42 * s, 0)), W((-1.45, -0.05 + 0.5 * s, 0)), "grey", 0.01, 0.5 * alpha)
        if waves > 0.01:
            for j in range(4):
                u = ((t * 0.55 + j / 4) % 1.0)
                x = -3.05 + 1.5 * u
                a = waves * alpha * math.sin(math.pi * u) * (0.55 + 0.45 * loud)
                R.polyline([W(q) for q in _ring_yz(np.array([x, -0.05, 0]), 0.3, 0.3, 20)], "cyan", 0.012 + 0.016 * loud, a, closed=True)
    # eardrum: a shallow cone, apex at the umbo
    rim = _ring_yz(np.array([-1.42, -0.05, 0]), 0.56, 0.5, 20)
    ap = UMBO + dx
    dc = colr("drum", DRUM)
    for i in range(len(rim)):
        R.poly([W(ap), W(rim[i]), W(rim[(i + 1) % len(rim)])], dc, 0.55 * alpha)
    R.polyline([W(q) for q in rim], dc, 0.012, 0.8 * alpha, closed=True)
    # hammer (malleus): handle on the eardrum, head up in the attic
    mc = colr("malleus", BONE)
    R.polyline([W(q + dx) for q in MAL], mc, 0.06 * K, alpha)
    R.sphere(W(MALH + dx), 0.16 * K, mc, alpha)
    # anvil (incus)
    ic = colr("incus", BONE)
    R.sphere(W(INCB + dx), 0.14 * K, ic, alpha)
    R.line(W(INCB + dx), W(np.array([-0.6, 1.02, 0]) + dx), ic, 0.07 * K, alpha)
    R.polyline([W(q + dx) for q in INC], ic, 0.055 * K, alpha)
    # stirrup (stapes): head, two arches, footplate in the oval window
    sc = colr("stapes", BONE)
    head = STH + dx + pull
    R.sphere(W(head), 0.07 * K, sc, alpha)
    for s in (1, -1):
        R.polyline([W(head), W(np.array([-0.27, 0.09, 0.13 * s]) + dx + pull * 0.6), W(np.array([-0.06, 0.06, 0.19 * s]) + dx * 0.9 + pull * 0.2)],
                   sc, 0.045 * K, alpha)
    R.poly([W(q + dx * 0.9 + pull * 0.2) for q in _ring_yz(FP, 0.08, 0.22, 16)], sc, alpha)
    if stiff > 0.01:
        for q in (MALH, INCB, INC[-1], STH):
            R.sphere(W(q + dx), 0.07 * K, "amber", stiff * alpha, glow=True)
    # stapedius muscle (spindle) and its tendon to the stapes head
    mu = colr("muscle", MUSC)
    m1 = M0 + (M1 - M0) * (1 - 0.25 * con)
    for j, s in enumerate(np.linspace(0, 1, 8)):
        r = (0.035 + 0.085 * math.sin(math.pi * (0.15 + 0.7 * s))) * (1 + 0.35 * con)
        R.sphere(W(M0 + (m1 - M0) * s), r * K, mu, alpha, glow=(con > 0.5 and j == 4))
    R.line(W(m1), W(head + np.array([0.0, -0.04, -0.03])), _mix("white", mu, 0.4), 0.018 * K, alpha)
    R.poly([W(M0 + q) for q in ((-0.18, -0.12, 0.05), (0.15, -0.14, -0.05), (0.18, 0.0, -0.1), (-0.15, 0.02, 0.0))], "grey", 0.45 * alpha)
    # inner ear: vestibule, semicircular canals, cochlea
    if inner:
        cc = colr("cochlea", INNER)
        R.sphere(W(VEST), 0.2 * K, _mix(INNER, cc, 0.5), 0.6 * alpha)
        for n_, (cx, cy, cz) in enumerate(((0.32, 0.6, 0.0), (0.55, 0.42, -0.15), (0.3, 0.42, -0.3))):
            c0 = np.array([cx, cy, cz])
            if n_ == 0:
                ring = [c0 + (0.26 * math.cos(q), 0.26 * math.sin(q), 0) for q in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
            elif n_ == 1:
                ring = [c0 + (0.24 * math.cos(q), 0.24 * math.sin(q) * 0.3, 0.24 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
            else:
                ring = [c0 + (0, 0.24 * math.sin(q), 0.24 * math.cos(q)) for q in np.linspace(0, 2 * math.pi, 18, endpoint=False)]
            R.polyline([W(q) for q in ring], INNER, 0.035 * K, 0.7 * alpha, closed=True)
        for q, r in zip(COCH, COCHR):
            R.sphere(W(q), r * K, cc, 0.92 * alpha)


# ------------------------------------------------------------------ 1. a tiny muscle in your ear
def s_ear_hero(R, t, dur, p):
    """The schematic 3D middle ear (not to scale): sound rings travel down the ear canal and shake the eardrum and the three small
    bones; the stapedius muscle lights and tightens on its words (spindle shortens, pulls the stirrup), the sound gets louder, its
    name appears, then 'a computer model of the reflex' and a glowing route from the sound to the muscle. "at": [muscle, tightens,
    loud, stapedius, computer model, sound, muscle]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.15, 0.19, 0.28, 0.42, 0.61, 0.87, 0.92))]
    R.set_camera(yaw=0.32 + 0.1 * math.sin(0.16 * t), pitch=0.22, dist=4.9, target=(-0.8, 0.0, 0), zoom=ZOOM)
    R.fit_box = BOX
    m = grow(t, T[0], 0.5)
    con = grow(t, T[1], 0.8)
    loud = grow(t, T[2], 0.6)
    _ear(R, t, vib=1.0, con=con, hi={"muscle": ("red", 0.6 * m)}, waves=1.0, loud=loud, inner=True)
    _tag(R, M0 + (M1 - M0) * 0.5, (-1.9, -1.25, 0), "a tiny muscle", "red", m * (1 - grow(t, T[3], 0.4)), 0.03)
    _tag(R, M0 + (M1 - M0) * 0.5, (-1.9, -1.25, 0), "stapedius muscle", "red", grow(t, T[3], 0.5), 0.03)
    _tag(R, (-2.5, 0.25, 0), (-2.5, 0.95, 0), "loud sound", "cyan", loud, 0.03)
    _pill(R, "a computer model of the reflex, over time", 0.16, grow(t, T[4], 0.6), "white", 0.032)
    g = grow(t, T[5], 1.0)
    if g > 0:   # sound -> ear -> (loop) -> muscle
        route = [(-3.0, -0.05, 0), (-1.25, -0.08, 0), MALH, INCB, STH, FP, VEST, CC]
        R.polyline(_path_part(route, 0, g, 30), "amber", 0.022, 0.9)
        h = grow(t, T[6], 0.8)
        if h > 0:
            back = _smooth([CC, (0.4, -1.25, -0.4), (-0.4, -1.15, -0.55), M0 + (0.05, -0.05, 0)], 24)
            R.polyline(_path_part(back, 0, h, 20), "amber", 0.022, 0.9)
    _note(R, "schematic, not to scale; motion exaggerated")


# ------------------------------------------------------------------ 2. the parts
def s_ear_parts(R, t, dur, p):
    """The middle ear, part by part (schematic 3D, not to scale): sound rings shake the eardrum (lit, labelled), the three small bones
    light one after another as the shaking passes along (hammer, anvil, stirrup), the stirrup is named 'stirrup (stapes)', its
    footplate pushes on the inner ear and the cochlea lights, then the stapedius muscle lights and pulls on the stirrup.
    "at": [eardrum, three bones, last one, stirrup, stapes, cochlea, stapedius, pulls]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.19, 0.26, 0.48, 0.54, 0.61, 0.72, 0.81, 0.87))]
    R.set_camera(yaw=0.36 + 0.08 * math.sin(0.15 * t), pitch=0.2, dist=4.9, target=(-0.75, 0.05, 0), zoom=ZOOM)
    R.fit_box = BOX
    d = grow(t, T[0], 0.5)
    b = [grow(t, T[1] + 0.35 * i, 0.4) for i in range(3)]
    st = grow(t, T[3], 0.5)
    co = grow(t, T[5], 0.6)
    mu = grow(t, T[6], 0.5)
    hi = {"drum": ("pink", d), "malleus": ("amber", b[0]), "incus": ("amber", b[1]), "stapes": ("amber", max(b[2], st)),
          "cochlea": ("cyan", co), "muscle": ("red", mu)}
    _ear(R, t, vib=min(1.0, 0.25 + d), con=0.6 * grow(t, T[7], 0.8), hi=hi, waves=1.0)
    _tag(R, (-1.42, -0.5, 0.25), (-2.5, -0.75, 0), "eardrum", "pink", d, 0.03)
    _tag(R, MALH + (0, 0.12, 0), (-2.2, 1.05, 0), "hammer", "amber", b[0], 0.028)
    _tag(R, INCB + (0, 0.12, 0), (-0.7, 1.32, 0), "anvil", "amber", b[1], 0.028)
    _tag(R, STH + (0, 0.05, 0), (0.6, 1.22, 0), "stirrup (stapes)" if t > T[4] else "stirrup", "amber", st, 0.028)
    _tag(R, COCH[20], (2.3, -0.95, 0), "cochlea (inner ear)", "cyan", co, 0.03)
    _tag(R, FP + (0.0, -0.06, 0.2), (1.55, 0.45, 0), "pushes here: oval window", "white", grow(t, T[5] - 0.6, 0.5), 0.024)
    _tag(R, M0 + (M1 - M0) * 0.5, (-1.9, -1.05, 0), "stapedius muscle", "red", mu, 0.03)
    _pill(R, "pulls on the stirrup", 0.16, grow(t, T[7], 0.5), "red", 0.032)
    _note(R, "schematic, not to scale; motion exaggerated")


# ------------------------------------------------------------------ 3. the loop through the brainstem
def s_ear_loop(R, t, dur, p):
    """The reflex as a feedback loop (schematic, not to scale): the whole route is shown faint, then the cochlea turns sound into nerve
    signals (it glows and a bright pulse leaves it), the pulse travels along the hearing nerve up to the brainstem (schematic block),
    then nerve fibers carry it back out to the stapedius, which contracts as it arrives. "at": [loop, inner ear, nerve signals,
    brainstem, nerve fibers back, contracts]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.12, 0.24, 0.37, 0.54, 0.68, 0.9))]
    R.set_camera(yaw=0.2 + 0.06 * math.sin(0.15 * t), pitch=0.2, dist=7.4, target=(-0.05, 0.25, 0), zoom=ZOOM)
    R.fit_box = BOX
    lp = grow(t, T[0], 0.8)
    co = grow(t, T[1], 0.5)
    con = grow(t, T[5], 0.6)
    _ear(R, t, vib=1.0, con=con, hi={"cochlea": ("cyan", co), "muscle": ("red", 0.3 + 0.7 * con)}, waves=1.0, loud=0.5)
    for j, y in enumerate(np.linspace(BS[1], BS[1] + 1.05, 5)):   # brainstem, schematic
        R.sphere((BS[0], y, BS[2]), 0.36 - 0.02 * j, "violet", 0.5 + 0.4 * grow(t, T[3], 0.5))
    R.polyline(AFF, "cyan", 0.022, 0.3 + 0.25 * lp)
    R.polyline(EFF, "red", 0.022, 0.3 + 0.25 * lp)
    # the pulse: afferent between T2 and T3, efferent between T4 and T5
    ua = (t - T[2]) / max(0.3, T[3] - T[2])
    if 0 <= ua <= 1:
        R.polyline(_path_part(AFF, 0, ua, 24), "cyan", 0.03, 1.0)
        R.sphere(_path_pt(AFF, ua), 0.09, "white", 1.0, glow=True)
    elif ua > 1:
        R.polyline(AFF, "cyan", 0.03, 0.9)
    ue = (t - T[4]) / max(0.3, T[5] - T[4])
    if 0 <= ue <= 1:
        R.polyline(_path_part(EFF, 0, ue, 24), "red", 0.03, 1.0)
        R.sphere(_path_pt(EFF, ue), 0.09, "white", 1.0, glow=True)
    elif ue > 1:
        R.polyline(EFF, "red", 0.03, 0.9)
    _pill(R, "a feedback loop", 0.16, lp, "white", 0.034)
    _tag(R, COCH[24], (1.5, -1.85, 0.3), "inner ear: sound to nerve signals", "cyan", co, 0.026)
    _tag(R, BS + (0, 0.9, 0), (1.25, 2.05, -0.3), "brainstem", "violet", grow(t, T[3], 0.5), 0.03)
    _tag(R, _path_pt(EFF, 0.55), (-2.0, -1.75, -0.6), "nerve fibers back to the muscle", "red", grow(t, T[4], 0.5), 0.026)
    _tag(R, M0 + (M1 - M0) * 0.5, (-2.9, -0.65, -0.4), "contracts", "red", con, 0.03)
    _note(R, "schematic, not to scale")


# ------------------------------------------------------------------ 4. stiffer chain, low pitches turned down
def _tx(x):
    """Schematic 'sound passed on' against pitch (0 low .. 1 high): a broad hump."""
    return 0.75 * np.exp(-((x - 0.5) / 0.42) ** 2) + 0.1


def _cut(x):
    """Schematic share removed when the muscle contracts: most on the low side (shape only)."""
    return 0.62 / (1 + np.exp((x - 0.42) / 0.09))


def s_ear_stiff(R, t, dur, p):
    """Left: the three small bones (schematic) with the stapedius contracting; the joints glow amber ('stiffer chain') and the shaking
    shrinks. Right: a SCHEMATIC curve of sound passed into the inner ear against pitch (low to high, no values): 'relaxed' curve,
    then the 'muscle contracted' curve that is turned down mostly on the low-pitched side, the gap shaded. "at": [contracts, stiffer,
    changes how sound passes, mostly, low-pitched turned down]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.12, 0.32, 0.44, 0.7, 0.77))]
    _flat(R, t, target=(0.0, 0.05, 0), dist=6.6)
    con = grow(t, T[0], 0.8)
    st = grow(t, T[1], 0.6)
    _ear(R, t, vib=1.0, con=con, stiff=st, hi={"muscle": ("red", con)}, canal=False, inner=False, o=(-1.35, 0.05, 0), k=1.25)
    _tag(R, (-1.35 + 1.25 * M0[0] + 0.2, 0.05 + 1.25 * M0[1] + 0.3, 0), (-2.9, -1.4, 0), "muscle contracts", "red", con, 0.028)
    _tag(R, (-1.35 + 1.25 * INCB[0], 0.05 + 1.25 * INCB[1] + 0.2, 0), (-2.4, 1.65, 0), "stiffer chain of bones", "amber", st, 0.028)
    ox, oy, Wd, Ht = 0.55, -1.05, 2.9, 2.2
    g = grow(t, T[2], 0.6)
    R.arrow((ox, oy, 0), (ox + Wd + 0.2, oy, 0), "grey", 0.014, g, 0.1)
    R.arrow((ox, oy, 0), (ox, oy + Ht + 0.15, 0), "grey", 0.014, g, 0.1)
    R.label((ox + Wd / 2, oy - 0.3, 0), "pitch: low → high", "white", 0.026, g)
    R.label((ox + Wd - 0.4, oy + Ht + 0.3, 0), "sound passed on", "white", 0.026, g)
    xs = np.linspace(0, 1, 60)
    base = _tx(xs)
    X = lambda x: ox + x * Wd
    Y = lambda v: oy + v * Ht
    m = int(60 * grow(t, T[2], 1.2))
    if m > 1:
        R.polyline([(X(a), Y(b), 0) for a, b in zip(xs[:m], base[:m])], "white", 0.022, 0.9)
        R.label((X(0.5), Y(_tx(0.5)) + 0.3, 0), "relaxed", "white", 0.026, g)
    h = grow(t, T[4], 1.2)
    if h > 0:
        after = base * (1 - _cut(xs) * h)
        R.polyline([(X(a), Y(b), 0.01) for a, b in zip(xs, after)], "red", 0.026, 1.0)
        for i in range(0, 34, 2):
            R.poly([(X(xs[i]), Y(after[i]), -0.01), (X(xs[i + 1]), Y(after[i + 1]), -0.01),
                    (X(xs[i + 1]), Y(base[i + 1]), -0.01), (X(xs[i]), Y(base[i]), -0.01)], "red", 0.35 * h, shade=False)
        _tag(R, (X(0.15), Y(float((after[9] + base[9]) / 2)), 0), (X(0.55), Y(0.12), 0), "low pitches turned down most", "red", h, 0.026)
        R.label((X(1.0) + 0.1, Y(float(after[58])) - 0.3, 0), "muscle contracted", "red", 0.026, h)
    _pill(R, "mostly the low-pitched sound is turned down", 0.16, grow(t, T[3], 0.6), "white", 0.032)
    _note(R, "schematic: no values; bones not to scale")


# ------------------------------------------------------------------ 5. why have it?
def _wave(R, x0, x1, y, amp, freq, color, width=0.02, alpha=1.0, phase=0.0, n=140, env=None):
    xs = np.linspace(x0, x1, n)
    e = np.ones(n) if env is None else env(xs)
    R.polyline([(x, y + amp * ee * math.sin(2 * math.pi * freq * (x - x0) + phase), 0) for x, ee in zip(xs, e)], color, width, alpha)


def s_ear_why(R, t, dur, p):
    """Two ideas for why the reflex exists (schematic waves, no values). Idea 1 ('has been thought'): a loud sound (big wave) reaching
    the inner ear is turned down while the muscle is on. Idea 2 ('may'): low-pitched background noise (slow wave) and a high-pitched
    sound (fast small wave); in what reaches the inner ear the low-pitched part is turned down, so the high-pitched sound stands out.
    "at": [question, idea 1, loud turned down, idea 2, high-pitched, low-pitched noise, clearer]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.05, 0.25, 0.4, 0.52, 0.63, 0.78, 0.88))]
    _flat(R, t, target=(0.0, 0.0, 0))
    x0, x1 = -3.2, 3.2
    ph = 2.2 * t
    one = max(0.3 * (t < T[3]), grow(t, T[1], 0.6)) * (1 - grow(t, T[3] - 0.2, 0.4))
    if one > 0.01:
        red = grow(t, T[2], 1.0)
        env = lambda xs: 1 - 0.55 * red * (xs > -0.3) * np.clip((xs + 0.3) / 0.8, 0, 1)
        _wave(R, x0, x1, 0.15, 1.0, 0.55, "cyan", 0.03, one, ph, env=env)
        R.line((-0.3, -1.25, 0), (-0.3, 1.45, 0), "red", 0.012, 0.6 * one * red)
        R.label((-1.9, 1.45, 0), "loud sound", "cyan", 0.03, one)
        R.label((1.75, 1.45, 0), "muscle on: turned down", "red", 0.03, one * red)
        _pill(R, "long thought: it protects the ear from loud sounds", 0.16, grow(t, T[1], 0.5) * (1 - grow(t, T[3] - 0.3, 0.3)), "white", 0.03)
    two = grow(t, T[3], 0.6)
    if two > 0.01:
        hp = 0.3 + 0.7 * grow(t, T[4], 0.5)
        lp = 0.3 + 0.7 * grow(t, T[5], 0.5)
        cl = grow(t, T[6], 1.0)
        _wave(R, x0, x1, 1.05, 0.14, 2.6, "cyan", 0.02, two * hp, 3 * ph)
        R.label((x0 + 1.15, 1.45, 0), "high-pitched sound", "cyan", 0.028, two * hp)
        _wave(R, x0, x1, 0.15, 0.36, 0.32, "amber", 0.022, two * lp, ph)
        R.label((x0 + 1.55, 0.7, 0), "low-pitched background noise", "amber", 0.028, two * lp)
        # what reaches the inner ear: the sum, low part turned down as the reflex acts
        xs = np.linspace(x0, x1, 220)
        y = -0.85 + (0.36 * (1 - 0.7 * cl) * lp) * np.sin(2 * math.pi * 0.32 * (xs - x0) + ph) + 0.14 * hp * np.sin(2 * math.pi * 2.6 * (xs - x0) + 3 * ph)
        R.polyline([(x, v, 0) for x, v in zip(xs, y)], "white", 0.02, two * max(hp, lp))
        R.label((x0 + 1.4, -1.65, 0), "what reaches the inner ear", "white", 0.028, two * max(hp, lp))
        R.label((1.6, -1.65, 0), "low part turned down", "red", 0.028, two * cl)
        _pill(R, "maybe also: hearing high sounds over low noise", 0.16, grow(t, T[3] + 0.05, 0.4), "white", 0.03)
    if t < T[1]:
        _pill(R, "why have this reflex?", 0.16, grow(t, T[0], 0.5) * (1 - grow(t, T[1] - 0.45, 0.4)), "white", 0.036)
    R.bound((x0, 1.55, 0), 0.02); R.bound((x1, -1.7, 0), 0.02)
    _note(R, "schematic waves, no values")


# ------------------------------------------------------------------ 6. too slow for a bang
def _rise(x, x0, steep):
    """Schematic reflex response: zero before onset x0, then a smooth rise towards a plateau."""
    u = np.clip((np.asarray(x, float) - x0) * steep, 0, None)
    return 1 - np.exp(-u * u / (1 + u))


def s_ear_delay(R, t, dur, p):
    """A schematic time chart (no times shown): top row the sound, a sudden bang; bottom row the muscle response. A cursor sweeps left
    to right: the bang comes and goes, the response stays flat for a while (the gap is bracketed 'delay'), then rises; the bang is
    then marked 'already through before the muscle acts'. "at": [bang at the cursor, delay bracket, muscle responds, limits, bang note]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.1, 0.33, 0.42, 0.58, 0.88))]
    _flat(R, t, target=(0.0, 0.05, 0))
    ox, x1 = -3.0, 3.1
    xb, xr = -2.1, -0.3          # bang, onset of the response (shape only)
    yS, yM = 0.75, -1.15
    # the cursor reaches xb at T0 and xr at T2
    v = (xr - xb) / max(0.5, T[2] - T[0])
    xc = min(x1, xb + (t - T[0]) * v) if t > 0 else ox
    xc = max(ox, xc)
    for y, name, c in ((yS, "sound", "cyan"), (yM, "muscle response", "red")):
        R.arrow((ox, y, 0), (x1 + 0.2, y, 0), "grey", 0.012, 0.8, 0.1)
        R.label((ox + 0.5 + 0.35 * (c == "red"), y + (0.3 if c == "red" else -0.3), 0), name, c, 0.028)
    R.label((x1 - 0.2, yM - 0.3, 0), "time →", "grey", 0.026)
    xs = np.linspace(ox, xc, max(2, int(160 * (xc - ox) / (x1 - ox))))
    bang = np.exp(-((xs - xb) / 0.07) ** 2) * np.sin(55 * (xs - xb)) * (np.abs(xs - xb) < 0.35)
    R.polyline([(x, yS + 0.9 * b, 0) for x, b in zip(xs, bang)], "cyan", 0.02, 1.0)
    resp = _rise(xs, xr, 1.4)
    R.polyline([(x, yM + 1.2 * r, 0) for x, r in zip(xs, resp)], "red", 0.026, 1.0)
    R.sphere((xc, yM + 1.2 * float(_rise(xc, xr, 1.4)), 0), 0.06, "white", 1.0, glow=True)
    R.line((xc, yM - 0.1, -0.01), (xc, yS + 1.0, -0.01), "white", 0.006, 0.35)
    if xc > xb + 0.1:
        R.label((xb + 1.15, yS + 0.75, 0), "a sudden bang", "cyan", 0.028)
    g = grow(t, T[1], 0.5)
    if g > 0 and xc > xb:
        e = min(xc, xr)
        R.line((xb, yM - 0.3, 0), (e, yM - 0.3, 0), "amber", 0.02, g)
        for x in (xb, e):
            R.line((x, yM - 0.42, 0), (x, yM - 0.18, 0), "amber", 0.016, g)
        R.line((xb, yS - 0.05, -0.01), (xb, yM - 0.3, -0.01), "amber", 0.006, 0.5 * g)
        R.label(((xb + e) / 2, yM - 0.62, 0), "delay", "amber", 0.032, g)
    r = grow(t, T[2], 0.5)
    R.label((xr + 2.3, yM + 1.6, 0), "the muscle responds", "red", 0.028, r * (xc > xr + 0.3))
    _pill(R, "the reflex starts slowly", 0.16, grow(t, T[0], 0.5) * (1 - grow(t, T[3], 0.35)), "white", 0.034)
    _pill(R, "too late to guard against a sudden bang", 0.16, grow(t, T[3] + 0.4, 0.4), "amber", 0.032)
    w = grow(t, T[4], 0.5)
    if w > 0:
        R.sphere((xb, yS, 0), 0.32, "amber", 0.25 * w, glow=True)
        R.label((xb + 1.0, yS - 0.45, 0), "already through", "amber", 0.028, w)
    _note(R, "schematic: no times shown")


# ------------------------------------------------------------------ 7. hair cells, synapses and fiber types
_SYN = [np.array(v, float) for v in ((-1.62, -0.72, 0.12), (-1.36, -0.82, -0.1), (-1.08, -0.82, 0.1), (-0.82, -0.72, -0.08))]
_LOW = (0, 2)                               # which drawn fibers are the low-spontaneous-rate ones (any choice; shape only)
_FIB = [_smooth([s, s + (0.25, -0.45, 0), (0.6 + 0.12 * i, -0.2 - 0.42 * i + 0.4, 0.0), (3.0, 0.85 - 0.62 * i, 0.0)], 30) for i, s in enumerate(_SYN)]
_RNG = np.random.default_rng(31)
_SPK = [np.sort(_RNG.uniform(0, 60, 90 if i not in _LOW else 4)) for i in range(4)]   # spike times: many vs few (illustration)


def _hair_cell(R, a=1.0, glow=0.0):
    xs = np.array([-1.22, 0.1, 0.0])
    for j, y in enumerate(np.linspace(-0.55, 0.95, 9)):
        r = 0.42 * math.sqrt(max(0.05, 1 - ((y - 0.1) / 1.0) ** 2)) * (1 - 0.25 * (y > 0.5) * (y - 0.5))
        R.sphere(xs + (0, y, 0), max(0.22, r), _mix((0.5, 0.75, 0.6), "white", glow), 0.55 * a)
    for k in range(9):   # stereocilia bundle on top
        x = -1.5 + 0.07 * k
        R.line((x, 1.05, 0), (x + 0.02, 1.25 + 0.04 * k, 0), "white", 0.016, 0.9 * a)


def s_ear_synapse(R, t, dur, p):
    """Cochlear synaptopathy (illustration): an inner hair cell (stereocilia on top) and four nerve fibers leaving it, each joined at
    a synapse. The synapses glow as 'the connections'; then two fibers are marked 'low spontaneous rate' and an arrow says the reflex
    is thought to rely heavily on them; finally 'in silence': nerve spikes run along the fibers, many on the other fibers, only a few on
    the low-rate ones. "at": [synaptopathy, early hearing loss, connections, hair cells, nerve fibers, low rate, reflex relies,
    in silence]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.22, 0.32, 0.42, 0.5, 0.55, 0.77, 0.69, 0.88))]
    R.set_camera(yaw=0.12 * math.sin(0.12 * t), pitch=0.1, dist=6.6, target=(0.6, 0.1, 0), zoom=ZOOM)
    R.fit_box = (0.05, 0.215, 0.95, 0.79)
    hc = grow(t, T[3], 0.6)
    _hair_cell(R, 1.0, 0.4 * hc * (1 - grow(t, T[3] + 1.5, 0.6)))
    sy = grow(t, T[2], 0.5)
    lo = grow(t, T[5], 0.6)
    fb = grow(t, T[4], 0.5)
    sil = grow(t, T[7], 0.4)
    for i, (s, f) in enumerate(zip(_SYN, _FIB)):
        low = i in _LOW
        c = _mix("grey", "green" if low else "white", lo) if lo > 0 else _mix("grey", "white", fb)
        R.polyline(f, c, 0.03 if low and lo > 0 else 0.022, 0.9)
        R.sphere(s, 0.075 + 0.03 * sy * math.sin(4 * t) ** 2, _mix("grey", "amber", sy), 1.0, glow=sy > 0.5)
        # spikes travelling out along the fiber (illustration of firing; low-rate fibers fire little in silence)
        for st in _SPK[i]:
            u = (t - st * dur / 60) / 1.2
            if 0 <= u <= 1:
                R.sphere(_path_pt(f, u), 0.05, "white" if not low else "green", 0.35 + 0.65 * sil, glow=sil > 0.5)
    rel = grow(t, T[6], 0.6)
    _pill(R, "cochlear synaptopathy: an early form of hearing loss", 0.16, grow(t, T[0], 0.6) * (1 - grow(t, T[6] - 0.3, 0.3)), "amber", 0.03)
    _pill(R, "thought: the reflex relies heavily on low-spontaneous-rate fibers", 0.16, grow(t, T[6] + 0.05, 0.4), "green", 0.03)
    _tag(R, _SYN[0], (-2.7, -1.45, 0), "synapses: the connections", "amber", sy, 0.028)
    _tag(R, (-1.22, 0.75, 0.3), (-2.85, 1.35, 0), "hair cell", (0.6, 0.9, 0.7), hc, 0.03)
    _tag(R, _path_pt(_FIB[3], 0.92), (2.3, -1.5, 0), "nerve fibers", "white", fb, 0.028)
    for i in _LOW:   # a label at the end of each low-rate fiber, so no leader crosses another fiber
        R.label(_FIB[i][-1] + np.array([0.62, 0.0, 0]), "low rate", "green", 0.026, lo)
    _pill(R, "in silence: low-rate fibers fire relatively little", 0.835, sil, "green", 0.03)
    _note(R, "illustration, not to scale")


# ------------------------------------------------------------------ 8. not a simple test
def _gauge(R, c, r, val, a=1.0, color="white"):
    """A dial: a half ring and a needle; val 0..1."""
    pts = [c + r * np.array([math.cos(q), math.sin(q), 0]) for q in np.linspace(math.pi, 0, 24)]
    R.polyline(pts, "grey", 0.03, a)
    q = math.pi * (1 - val)
    R.line(c, c + 0.85 * r * np.array([math.cos(q), math.sin(q), 0]), color, 0.03, a)
    R.sphere(c, 0.06, color, a)


def s_ear_mix(R, t, dur, p):
    """Why a weaker reflex is not a simple test (schematic): three parts feed one measured reflex change (a dial). The dial needle drops
    ('weaker reflex'), a '?' appears ('synapses damaged?'), then outer hair cells and the middle ear light as they are named, each
    also feeding the same dial; finally 'a model that separates these parts' splits the flow into three dials, one per part.
    "at": [weaker, ?, outer hair cells, middle ear, model separates]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.06, 0.2, 0.5, 0.61, 0.75))]
    _flat(R, t, target=(0.15, 0.05, 0))
    src = [("synapses", "amber", np.array([-2.3, 1.1, 0])), ("outer hair cells", "cyan", np.array([-2.3, 0.0, 0])),
           ("middle ear", "violet", np.array([-2.3, -1.1, 0]))]
    lit = [1.0, grow(t, T[2], 0.5), grow(t, T[3], 0.5)]
    sep = grow(t, T[4], 1.2)
    D = np.array([1.6, -0.2, 0])
    val = 0.75 - 0.4 * grow(t, T[0], 1.0)
    for i, (name, c, P) in enumerate(src):
        a = 0.35 + 0.65 * lit[i]
        R.sphere(P, 0.17, c, a, glow=lit[i] > 0.5)
        R.label(P + (0, 0.36, 0), name, c, 0.028, a)
        Dk = np.array([1.6, 1.15 - 1.15 * i, 0])
        end = D + (Dk - D) * sep
        R.line(P + (0.2, 0, 0), end + (-0.55, 0.0, 0), c, 0.02, 0.4 + 0.5 * lit[i])
        u = ((t * 0.5 + i / 3) % 1.0)
        R.sphere(P + (0.2, 0, 0) + (end + (-0.55, 0, 0) - P - (0.2, 0, 0)) * u, 0.05, c, 0.9 * lit[i])
        if sep > 0.02:
            _gauge(R, Dk + (0, -0.15, 0), 0.38 * sep, (0.4, 0.55, 0.7)[i], sep, c)
    if sep < 0.98:
        _gauge(R, D + (0, -0.25, 0), 0.6, val, 1 - sep)
        R.label(D + (0, -0.62, 0), "measured reflex change", "white", 0.028, 1 - sep)
        R.label(D + (0, 0.62, 0), "weaker reflex", "red", 0.028, grow(t, T[0], 0.5) * (1 - sep))
    q = grow(t, T[1], 0.5) * (1 - sep)
    if q > 0:
        R.label(D + (0, 1.05, 0), "synapse damage? not by itself", "amber", 0.028, q)
    R.label((2.75, 1.65, 0), "a model separates the parts", "white", 0.028, sep)
    _pill(R, "one reading, several causes", 0.16, grow(t, T[1], 0.6), "white", 0.034)
    _note(R, "schematic")


# ------------------------------------------------------------------ 9. masses and springs
def _spring(R, a, b, color, coils=7, amp=0.13, w=0.022, alpha=1.0):
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = coils * 2 + 2
    pts = [a]
    for k in range(1, n):
        q = a + (b - a) * k / n
        pts.append(q + np.array([0, amp * (1 if k % 2 else -1), 0]) * (0 < k < n))
    pts.append(b)
    R.polyline(pts, color, w, alpha)


def _block(R, c, s, color, a=1.0):
    c = np.asarray(c, float)
    h = s / 2
    for (n, q) in (((0, 0, 1), [(-h, -h, h), (h, -h, h), (h, h, h), (-h, h, h)]), ((0, 1, 0), [(-h, h, -h), (h, h, -h), (h, h, h), (-h, h, h)]),
                   ((1, 0, 0), [(h, -h, -h), (h, h, -h), (h, h, h), (h, -h, h)])):
        R.poly([c + np.array(v) for v in q], color, a, edge="white")


def s_ear_lumped(R, t, dur, p):
    """Lumped-element model (schematic, no values, not the paper's exact pieces): the middle ear is redrawn as a few masses (blocks)
    joined by springs, from the eardrum to a wall standing for the cochlea; the masses jiggle. The last spring, 'stapes-cochlear
    stiffness', turns amber and its coils change as it is fitted, while below a small panel shows an ear-canal pressure change: a model
    curve (amber) settling onto a 'measured' curve (white dashed, illustration). "at": [lumped-element, a few simple pieces, masses,
    springs, one stiffness, stapes-cochlear, measured pressure]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.12, 0.35, 0.45, 0.49, 0.6, 0.71, 0.82))]
    _flat(R, t, target=(0.0, 0.1, 0), dist=6.6)
    ap = grow(t, T[0], 0.8)
    ms = grow(t, T[2], 0.4)
    sp = grow(t, T[3], 0.4)
    fit = grow(t, T[4], 0.5)
    y = 0.75
    xsM = [-2.0, -0.5, 1.0]
    ph = 2 * math.pi * 1.1 * t
    off = [0.07 * math.sin(ph - 0.5 * i) * ap for i in range(3)]
    names = ["eardrum", "hammer + anvil", "stapes"]
    for i, x in enumerate(xsM):
        _block(R, (x + off[i], y, 0), 0.5, _mix(BONE, "amber", 0.0) if i else DRUM, ap)
        R.label((x, y + 0.55, 0), names[i], "white", 0.024, ap)
    for i in range(2):
        _spring(R, (xsM[i] + 0.25 + off[i], y, 0), (xsM[i + 1] - 0.25 + off[i + 1], y, 0), _mix("grey", "white", sp), alpha=ap)
    # the fitted spring to the cochlea wall
    wall = 2.6
    R.poly([(wall, y - 0.6, -0.2), (wall + 0.18, y - 0.6, -0.2), (wall + 0.18, y + 0.6, 0.2), (wall, y + 0.6, 0.2)], INNER, 0.8 * ap)
    R.label((wall + 0.1, y + 0.82, 0), "cochlea", "cyan", 0.024, ap)
    k = 7 + int(round(4 * math.sin(2.2 * (t - T[5])) ** 2 * (t > T[5]) * (1 - grow(t, T[6] + 1.2, 0.8))))
    _spring(R, (xsM[2] + 0.25 + off[2], y, 0), (wall, y, 0), _mix("grey", "amber", fit), coils=k, w=0.03, alpha=ap)
    _tag(R, (1.95, y - 0.15, 0), (2.0, -0.05, 0), "stapes-cochlear stiffness", "amber", grow(t, T[5], 0.5), 0.026)
    _tag(R, (xsM[1] + off[1], y - 0.25, 0.25), (-0.5, -0.05, 0), "mass", "white", ms, 0.026)
    _tag(R, (-1.25, y - 0.13, 0), (-2.2, -0.05, 0), "spring", "white", sp, 0.026)
    # fitting panel: ear-canal pressure change, model settling onto measured (illustration)
    g = grow(t, T[6], 0.6)
    if g > 0:
        ox, oy, Wd, Ht = -2.0, -1.8, 4.0, 0.9
        R.line((ox, oy, 0), (ox + Wd, oy, 0), "grey", 0.012, g)
        R.label((ox + Wd / 2, oy + Ht + 0.2, 0), "ear-canal pressure change", "white", 0.024, g)
        xs = np.linspace(0, 1, 70)
        meas = 0.8 * (1 - np.exp(-xs / 0.18)) * np.exp(-xs / 1.6)
        for i in range(0, 68, 3):
            R.line((ox + Wd * xs[i], oy + Ht * meas[i], 0.03), (ox + Wd * xs[i + 1], oy + Ht * meas[i + 1], 0.03), "white", 0.024, g)
        err = 1 - grow(t, T[6] + 0.3, 2.0)
        mod = meas * (1 + 0.45 * err * np.sin(2.5 + 3 * xs))
        R.polyline([(ox + Wd * a, oy + Ht * b, -0.01) for a, b in zip(xs, mod)], "amber", 0.016, g)
        R.label((ox + Wd + 0.75, oy + 0.65, 0), "measured", "white", 0.024, g)
        R.label((ox + Wd + 0.75, oy + 0.3, 0), "model: fitted", "amber", 0.024, g)
    _pill(R, "a lumped-element model: masses and springs", 0.16, grow(t, T[1], 0.6), "white", 0.032)
    _note(R, "schematic: no values; fitting curves are an illustration")


# ------------------------------------------------------------------ 10. the combined model over time
def s_ear_chain(R, t, dur, p):
    """The combined, time-based model (schematic): three model parts snap together (middle ear as masses and springs, cochlea, nerve
    fibers), then four panels run over time with one shared cursor: sound in (a steady tone), nerve signals (spikes), a stiffer middle
    ear (stiffness rising after a delay) and the sound reaching the inner ear (turned down once the middle ear stiffens); arrows link
    them and a return arrow closes the reflex. "at": [middle ear, time-based, cochlea, nerve fibers, over time, sound in, nerve
    signals, stiffer middle ear, change reaching the inner ear]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.1, 0.16, 0.24, 0.29, 0.5, 0.58, 0.64, 0.73, 0.83))]
    _flat(R, t, target=(0.0, 0.05, 0), dist=6.6)
    blocks = [("middle ear", "violet", -1.6), ("cochlea", "cyan", 0.0), ("nerve fibers", "green", 1.6)]
    j = grow(t, T[1], 0.8)
    for i, (name, c, x) in enumerate(blocks):
        a = grow(t, (T[0], T[2], T[3])[i], 0.5)
        xx = x * (1 - 0.18 * j)
        R.poly([(xx - 0.6, 1.0, 0), (xx + 0.6, 1.0, 0), (xx + 0.6, 1.55, 0), (xx - 0.6, 1.55, 0)], c, 0.55 * a, edge="white")
        R.label((xx, 1.27, 0.02), name, "white", 0.026, a)
    if j > 0:
        R.polyline([(-2.05, 0.9, 0), (2.05, 0.9, 0), (2.05, 1.65, 0), (-2.05, 1.65, 0)], "white", 0.012, j, closed=True)
    # panels
    ox = [-3.4, -1.7, 0.0, 1.7]
    wd, ht, y0 = 1.5, 1.2, -1.15
    names = [("sound in", "cyan"), ("nerve signals", "green"), ("stiffer middle ear", "violet"), ("sound at inner ear", "amber")]
    cur = (t - T[4]) / max(1.0, dur - T[4] - 0.4)
    cur = max(0.0, min(1.0, cur))
    xs = np.linspace(0, 1, 90)
    onset = 0.35
    stiff = _rise(xs, onset, 6.0)
    tone = np.sin(2 * math.pi * 14 * xs) * (xs > 0.05)
    for i, (x0, (name, c)) in enumerate(zip(ox, names)):
        a = grow(t, T[5 + i], 0.5)
        if a <= 0.01:
            continue
        R.line((x0, y0, 0), (x0 + wd, y0, 0), "grey", 0.01, a)
        R.label((x0 + wd / 2, y0 + ht + 0.28, 0), name, c, 0.022, a)
        m = max(2, int(90 * cur))
        if i == 0:
            v = 0.45 + 0.35 * tone
        elif i == 1:
            v = 0.1 + 0.8 * ((np.sin(2 * math.pi * 9 * xs) > 0.93) * (xs > 0.07))
        elif i == 2:
            v = 0.1 + 0.8 * stiff
        else:
            v = 0.45 + 0.35 * tone * (1 - 0.6 * stiff)
        R.polyline([(x0 + wd * xx, y0 + ht * vv, 0) for xx, vv in zip(xs[:m], v[:m])], c, 0.018, a)
        if i < 3:
            R.arrow((x0 + wd + 0.03, y0 + ht / 2, 0), (x0 + wd + 0.22, y0 + ht / 2, 0), "white", 0.014, a, 0.08)
    if cur > 0:
        r = grow(t, T[8] + 0.5, 0.6)
        if r > 0:   # the reflex closes back on the middle ear
            R.polyline([(ox[1] + wd / 2, y0 - 0.15, 0), (ox[1] + wd / 2, y0 - 0.42, 0), (ox[2] + wd / 2, y0 - 0.42, 0)], "green", 0.014, r)
            R.arrow((ox[2] + wd / 2, y0 - 0.42, 0), (ox[2] + wd / 2, y0 - 0.15, 0), "green", 0.014, r, 0.08)
            R.label((ox[1] + wd + 0.1, y0 - 0.65, 0), "via the reflex", "green", 0.022, r)
    R.label((2.6, y0 - 0.3, 0), "time →", "grey", 0.022, grow(t, T[4], 0.5))
    _pill(R, "the combined model mimics the reflex over time", 0.16, grow(t, T[4], 0.6), "white", 0.032)
    _note(R, "schematic traces, no values")


# ------------------------------------------------------------------ 11. what the model got right
def s_ear_match(R, t, dur, p):
    """What the model reproduced (schematic, no values; model curves, not patient data). Left: reflex strength against time after the
    sound starts; the 'reported delay' is shown as a shaded gap and the model curve starts at its end ('model: matches'); then curves
    for higher sound levels rise faster (steeper; labelled softer / louder). Right: ear-canal pressure change, bigger for louder sound
    (three bars, direction only). "at": [delay, model curve, higher levels, level-dependent pressure]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.17, 0.21, 0.45, 0.66))]
    _flat(R, t, target=(0.05, 0.0, 0))
    ox, oy, Wd, Ht = -3.1, -1.25, 3.5, 2.4
    R.arrow((ox, oy, 0), (ox + Wd + 0.2, oy, 0), "grey", 0.014, 1.0, 0.1)
    R.arrow((ox, oy, 0), (ox, oy + Ht + 0.1, 0), "grey", 0.014, 1.0, 0.1)
    R.label((ox + Wd * 0.62, oy - 0.3, 0), "time after the sound starts →", "white", 0.024)
    R.label((ox + 0.8, oy + Ht + 0.3, 0), "reflex strength", "white", 0.024)
    x0 = 0.22
    d = grow(t, T[0], 0.6)
    if d > 0:
        R.poly([(ox, oy, -0.02), (ox + Wd * x0, oy, -0.02), (ox + Wd * x0, oy + Ht, -0.02), (ox, oy + Ht, -0.02)], "amber", 0.18 * d, shade=False)
        R.label((ox + Wd * x0 / 2 + 0.05, oy + Ht * 0.86, 0), "reported", "amber", 0.024, d)
        R.label((ox + Wd * x0 / 2 + 0.05, oy + Ht * 0.86 - 0.26, 0), "delay", "amber", 0.024, d)
    xs = np.linspace(0, 1, 90)
    levels = [(1.2, 0.55, "softer", "violet"), (2.2, 0.75, "", "cyan"), (4.5, 0.95, "louder", "green")]
    for k, (steep, top, name, c) in enumerate(levels):
        a = grow(t, T[1] + 0.2, 0.6) if k == 0 else grow(t, T[2] + 0.4 * (k - 1), 0.6)
        if a <= 0.01:
            continue
        v = top * _rise(xs, x0, steep * 3.2)
        m = max(2, int(90 * grow(t, (T[1] if k == 0 else T[2] + 0.4 * (k - 1)), 1.3)))
        R.polyline([(ox + Wd * x, oy + Ht * y, 0) for x, y in zip(xs[:m], v[:m])], c, 0.024, a)
        if name:
            R.label((ox + Wd + 0.45, oy + Ht * top, 0), name, c, 0.024, a * grow(t, T[2], 0.5))
    R.label((ox + Wd * 0.55, oy + Ht * 0.25, 0), "model: starts on time", "violet", 0.024, grow(t, T[1] + 0.6, 0.5) * (1 - grow(t, T[2], 0.5)))
    _pill(R, "faster reflex at higher sound levels", 0.16, grow(t, T[2], 0.5) * (1 - grow(t, T[3] - 0.3, 0.4)), "green", 0.032)
    # ear-canal pressure change: a differently shaped trace at each level (illustration; the source gives no direction or order)
    g = grow(t, T[3], 0.6)
    bx, Wp = 1.55, 1.9
    R.label((bx + Wp / 2, 1.45, 0), "ear-canal pressure change", "white", 0.024, g)
    xs2 = np.linspace(0, 1, 60)
    shapes = [0.32 * np.sin(math.pi * np.clip((xs2 - 0.2) / 0.7, 0, 1)),
              -0.28 * (1 - np.exp(-np.clip(xs2 - 0.2, 0, None) / 0.12)) + 0.1 * np.sin(9 * np.clip(xs2 - 0.2, 0, None)),
              0.22 * np.sin(2.2 * math.pi * np.clip(xs2 - 0.2, 0, None)) * np.exp(-np.clip(xs2 - 0.2, 0, None) / 0.5)]
    for k, (v, c, name) in enumerate(zip(shapes, ("violet", "cyan", "green"), ("softer", "", "louder"))):
        a = grow(t, T[3] + 0.3 * k, 0.5)
        if a <= 0.01:
            continue
        y0 = 0.85 - 0.95 * k
        R.line((bx, y0, 0), (bx + Wp, y0, 0), "grey", 0.008, 0.6 * a)
        R.polyline([(bx + Wp * x, y0 + y, 0) for x, y in zip(xs2, v)], c, 0.022, a)
        if name:
            R.label((bx + Wp + 0.45, y0, 0), name, c, 0.022, a)
    R.label((bx + Wp / 2, -1.45, 0), "illustration: shape changes with level", "grey", 0.022, g)
    _pill(R, "pressure change depends on how loud the sound is", 0.16, g, "white", 0.03)
    _note(R, "schematic model curves, no values; not patient data")


# ------------------------------------------------------------------ 12. what it got wrong
def _peak(x, x0, xp):
    """Schematic response that rises from x0, peaks at xp and eases down a little."""
    u = np.clip((np.asarray(x, float) - x0) / (xp - x0), 0, None)
    return np.where(u > 0, u ** 1.6 * np.exp(1.6 * (1 - u)) * 0.85 + 0.15 * np.minimum(u, 1) ** 2, 0.0) / 1.0


def s_ear_peak(R, t, dur, p):
    """Timing mismatch at high sound levels (schematic, no values): reflex strength against time for one loud sound; the model curve
    (cyan) reaches its largest value earlier than the curve the measurements report (white dashed, illustration); both peaks are marked
    with dashed drop lines and an arrow 'model: too early'. "at": [high levels, model curve, its peak, measurements, earlier arrow,
    timing doesn't match]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.19, 0.33, 0.45, 0.56, 0.62, 0.74))]
    _flat(R, t, target=(0.0, 0.0, 0))
    ox, oy, Wd, Ht = -3.0, -1.2, 5.8, 2.5
    R.arrow((ox, oy, 0), (ox + Wd + 0.2, oy, 0), "grey", 0.014, 1.0, 0.1)
    R.arrow((ox, oy, 0), (ox, oy + Ht + 0.1, 0), "grey", 0.014, 1.0, 0.1)
    R.label((ox + Wd - 0.9, oy - 0.3, 0), "time →", "white", 0.024)
    R.label((ox + 0.8, oy + Ht + 0.3, 0), "reflex strength", "white", 0.024)
    xs = np.linspace(0, 1, 120)
    x0, pm, pr = 0.08, 0.32, 0.62
    mod = _peak(xs, x0, pm)
    rep = _peak(xs, x0, pr)
    mod, rep = 0.92 * mod / mod.max(), 0.92 * rep / rep.max()
    a = grow(t, T[1], 0.5)
    m = max(2, int(120 * grow(t, T[1], 1.4)))
    if a > 0:
        R.polyline([(ox + Wd * x, oy + Ht * y, 0) for x, y in zip(xs[:m], mod[:m])], "cyan", 0.028, a)
        R.label((ox + Wd * 0.2, oy + Ht * 0.98, 0), "model", "cyan", 0.028, a)
    b = grow(t, T[3], 0.5)
    if b > 0:
        mm = max(2, int(120 * grow(t, T[3], 1.2)))
        for i in range(0, mm - 2, 3):
            R.line((ox + Wd * xs[i], oy + Ht * rep[i], 0), (ox + Wd * xs[i + 1], oy + Ht * rep[i + 1], 0), "white", 0.022, b)
        R.label((ox + Wd * 0.86, oy + Ht * 1.0, 0), "as measurements report", "white", 0.026, b)
    for (xp, c, g) in ((pm, "cyan", grow(t, T[2], 0.5)), (pr, "white", grow(t, T[3] + 0.8, 0.5))):
        if g > 0:
            yp = oy + Ht * 0.92
            R.sphere((ox + Wd * xp, yp, 0), 0.07, c, g, glow=True)
            for y in np.linspace(oy, yp - 0.1, 12)[::2]:
                R.line((ox + Wd * xp, y, 0), (ox + Wd * xp, y + 0.1, 0), c, 0.012, g)
    e = grow(t, T[4], 0.6)
    if e > 0:
        R.arrow((ox + Wd * pr - 0.05, oy + 0.35, 0), (ox + Wd * pm + 0.05, oy + 0.35, 0), "red", 0.022, e, 0.14)
        R.label((ox + Wd * (pm + pr) / 2, oy + 0.62, 0), "largest reflex: too early", "red", 0.026, e)
    _pill(R, "at high sound levels", 0.16, grow(t, T[0], 0.5) * (1 - grow(t, T[5], 0.4)), "white", 0.034)
    _pill(R, "its timing there doesn't yet match real ears", 0.16, grow(t, T[5], 0.5), "amber", 0.032)
    _note(R, "schematic curves, no values; measured curve is an illustration")


# ------------------------------------------------------------------ 13. predictions for hearing loss
def _grow_curve(x, th, slope):
    u = np.clip(np.asarray(x, float) - th, 0, None)
    return np.minimum(1.0, slope * u * u / (0.12 + u))


def s_ear_predict(R, t, dur, p):
    """Predicted reflex growth (schematic, no values, NO direction given in the source): reflex strength against sound level; one
    'model, healthy ear' curve; then for 'outer hair cell damage' and 'synaptopathy' a fan of possible dashed curves with a '?' (the
    starting level could move either way, the growth could be steeper or shallower); finally the starting level and the growth are
    marked. "at": [patterns, outer hair cells, synaptopathy, change, where it starts, how strongly it grows]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.17, 0.36, 0.45, 0.56, 0.69, 0.81))]
    _flat(R, t, target=(0.0, 0.0, 0))
    ox, oy, Wd, Ht = -3.0, -1.2, 4.6, 2.5
    R.arrow((ox, oy, 0), (ox + Wd + 0.2, oy, 0), "grey", 0.014, 1.0, 0.1)
    R.arrow((ox, oy, 0), (ox, oy + Ht + 0.1, 0), "grey", 0.014, 1.0, 0.1)
    R.label((ox + Wd * 0.9, oy - 0.32, 0), "sound level →", "white", 0.024)
    R.label((ox + 0.8, oy + Ht + 0.3, 0), "reflex strength", "white", 0.024)
    xs = np.linspace(0, 1, 100)
    th0, s0 = 0.35, 2.6
    base = _grow_curve(xs, th0, s0)
    R.polyline([(ox + Wd * x, oy + Ht * 0.9 * y, 0.01) for x, y in zip(xs, base)], "white", 0.026, 1.0)
    R.label((ox + Wd * 0.95, oy + Ht * 0.98, 0), "model: healthy ear", "white", 0.024)
    fans = [("outer hair cell damage", "cyan", T[1]), ("synaptopathy", "amber", T[2])]
    alt = [(-0.12, 1.0), (0.12, 1.0), (0.0, 0.55), (0.0, 1.8)]
    for k, (name, c, t0) in enumerate(fans):
        on = grow(t, t0, 0.6) * (1 - grow(t, fans[1][2] - 0.3, 0.4) if k == 0 else 1.0)
        a = on * (1 - 0.8 * grow(t, T[4] - 0.2, 0.5))
        lab = max(on, 0.55 * grow(t, t0, 0.6))
        R.label((ox + Wd + 1.05, oy + Ht * (0.55 - 0.3 * k), 0), name + ": ?", c, 0.028, lab)
        if a <= 0.01:
            continue
        for j, (dth, ks) in enumerate(alt):
            y = _grow_curve(xs, th0 + dth + 0.02 * k, s0 * ks)
            for i in range(2 * k, 97, 5):
                R.line((ox + Wd * xs[i], oy + Ht * 0.9 * y[i], 0), (ox + Wd * xs[i + 2], oy + Ht * 0.9 * y[i + 2], 0), c, 0.02, 0.85 * a)
    g = grow(t, T[4], 0.5)
    if g > 0:
        X = ox + Wd * th0
        R.line((X, oy - 0.08, 0), (X, oy + 0.35, 0), "green", 0.022, g)
        R.label((X, oy - 0.32, 0), "where it starts", "green", 0.026, g)
    h = grow(t, T[5], 0.5)
    if h > 0:
        i1, i2 = 50, 62
        P1 = (ox + Wd * xs[i1], oy + Ht * 0.9 * base[i1], 0.02)
        P2 = (ox + Wd * xs[i2], oy + Ht * 0.9 * base[i2], 0.02)
        R.line(P1, (P2[0], P1[1], 0.02), "green", 0.018, h)
        R.line((P2[0], P1[1], 0.02), P2, "green", 0.018, h)
        R.label((P1[0] - 1.45, (P1[1] + P2[1]) / 2, 0), "how strongly it grows", "green", 0.026, h)
    _pill(R, "predicted changes: direction not given here", 0.16, grow(t, T[3], 0.5), "white", 0.032)
    _note(R, "schematic: possible shifts only, no values")


# ------------------------------------------------------------------ 14. how sure are we?
def s_ear_close(R, t, dur, p):
    """Closing: the schematic 3D middle ear turning slowly, the stapedius lit; notes appear as they are said: 'predictions from a
    simulation', 'not patient results', 'next: tests in real ears', then the muscle glows with 'a clue to hearing health?'.
    "at": [simulation, not patients, tests in real ears, tiny muscle's reflex, clue]."""
    T = [dur * _at(p, i, d) for i, d in enumerate((0.08, 0.23, 0.36, 0.76, 0.86))]
    R.set_camera(yaw=0.15 + 0.045 * t, pitch=0.22, dist=5.0, target=(-0.5, 0.0, 0), zoom=ZOOM)
    R.fit_box = BOX
    m = grow(t, T[3], 0.6)
    _ear(R, t, vib=0.7, con=0.5 * m, hi={"muscle": ("red", 0.4 + 0.6 * m)}, waves=0.8)
    _pill(R, "predictions from a simulation", 0.16, grow(t, T[0], 0.5), "white", 0.03, 0.32)
    _pill(R, "not patient results", 0.16, grow(t, T[1], 0.5), "amber", 0.03, 0.68)
    _pill(R, "next: tests in real ears", 0.84, grow(t, T[2], 0.5), "green", 0.03)
    _tag(R, M0 + (M1 - M0) * 0.5, (-2.5, -1.15, 0), "a clue to hearing health?", "red", grow(t, T[4], 0.5), 0.03)
    _note(R, "schematic, not to scale")


SCENES.update({"ear_hero": s_ear_hero, "ear_parts": s_ear_parts, "ear_loop": s_ear_loop, "ear_stiff": s_ear_stiff, "ear_why": s_ear_why,
               "ear_delay": s_ear_delay, "ear_synapse": s_ear_synapse, "ear_mix": s_ear_mix, "ear_lumped": s_ear_lumped,
               "ear_chain": s_ear_chain, "ear_match": s_ear_match, "ear_peak": s_ear_peak, "ear_predict": s_ear_predict,
               "ear_close": s_ear_close})
