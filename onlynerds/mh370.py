"""Flight MH370, from the evidence: scenes that draw the runs in simruns/mh370.py and mh370_hit.py (data: simdata/mh370*.npz).
No people, no cabin and no fire are ever drawn. Every scene that is a model says so on screen."""
import math
from functools import lru_cache
import numpy as np
import sims as S
from sims import at, put, DATA, body, ease, glow, balls, grow, ll

ICE, GOLD, ROSE, MINT, DIM = (.62, .86, 1.), (.99, .78, .30), (1., .48, .42), (.45, .95, .70), (.80, .84, .92)
KL, IGARI, MEKAR = (101.70, 2.75), (103.585, 6.937), (96.34, 6.58)


@lru_cache(1)
def _d(): return dict(np.load(DATA / "mh370.npz"))


@lru_cache(1)
def _hit(): return dict(np.load(DATA / "mh370_hit.npz"))


@lru_cache(1)
def _tex():
    """The channel's night Earth, twice as fine with a crisp coast, so that a region can fill the frame."""
    import cv2
    m = cv2.imread(str(DATA / "land.png"), 0); h, w = m.shape; W, H = w * 2, h * 2
    k = np.clip((cv2.resize(m, (W, H), interpolation=cv2.INTER_CUBIC).astype(np.float32) / 255 - .5) * 2.6 + .5, 0, 1)
    e = np.clip(cv2.GaussianBlur(k, (0, 0), 1.6) * 4 * (1 - cv2.GaussianBlur(k, (0, 0), 1.6)), 0, 1)[..., None]; n = cv2.resize(S._noise(h, w, 6, 3), (W, H))[..., None]; k = k[..., None]
    img = np.array((.022, .070, .165), np.float32) * (1 - k) * (.8 + .35 * n) + np.array((.17, .25, .33), np.float32) * k * (.65 + .7 * n); img = img * (1 - .7 * e) + np.array((.42, .66, .84), np.float32) * .7 * e
    return np.ascontiguousarray((np.clip(img, 0, 1) * 255).astype(np.uint8))


RAD = 2.2


class Globe:
    def __init__(self, R, lon, lat, fov, down=0.):
        R.set_camera(yaw=0, pitch=0, dist=8., fov=fov, target=(0, -down, 0)); self.R = R; self.B = body(-math.radians(lon), math.radians(lat)); b, R.bound = R.bound, lambda *a: None
        S.planet(R, (0, 0, 0), RAD, _tex(), -math.radians(lon), math.radians(lat), light=(-.25, .35, .9), amb=.55, rimk=.5); R.bound = b

    def at(self, lon, lat, up=1.004): return ll(np.asarray(lon, float), np.asarray(lat, float), RAD * up) @ self.B.T

    def path(self, P, c, px, upto=1., amp=.8, fade=False):
        P = np.asarray(P, float); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; n = int(min(6000, max(60, L[-1] * 60))); s = np.linspace(0, L[-1] * min(1, upto), max(2, int(n * min(1, upto))))
        X = np.interp(s, L, P[:, 0]); Y = np.interp(s, L, P[:, 1]); Q = self.at(X, Y); ok = S.front(self.R, Q, (0, 0, 0), RAD); a = (np.linspace(.15, 1, len(s)) if fade else np.ones(len(s)))[:, None]
        return (Q[ok], None, (np.array(c) * amp * a)[ok], px), (X[-1], Y[-1])

    def xy(self, lon, lat): return at(self.R, self.at(lon, lat))

    def name(self, text, lon, lat, dx, dy, c, a, size=.040, align=0):
        x, y = self.xy(lon, lat); halo(self.R, text, x + dx, y + dy, size, c, a, align)

    def pin(self, lon, lat, c, a, r=.020):
        if a > 0: self.R.sphere(self.at(lon, lat, 1.006), r * a, c, glow=True)


def halo(R, text, x, y, size, color, a, align=0):
    """sims.halo for words that fade: the dark edge comes in after the light, so no dark ghost shows first."""
    for i in range(8): put(R, text, x + .0034 * math.cos(i * math.pi / 4), y + .0052 * math.sin(i * math.pi / 4), size, (.02, .03, .07), a ** 3, align, max_width=.9)
    put(R, text, x, y, size, color, a, align, max_width=.9)


def say(R, t, *I, y=.826, size=.046):
    """The bottom line, one text after another: ((start, text, colour), ...). Each fades out just before the next one fades in."""
    for (t0, text, c), t1 in zip(I, [q[0] for q in I[1:]] + [1e9]): halo(R, text, .5, y, size, c, grow(t, t0, .35) * (1 - grow(t, t1 - .25, .25)))


def note(R, text, a=1., size=.036): halo(R, text, .5, .880, size, DIM, a)


def cues(p, *d): return tuple(p.get("at") or d)


def s_route(R, t, dur, p):
    """MH370's known track: Kuala Lumpur, the turn near IGARI, back across Malaysia to the last radar point. {"at":[takeoff, off screens, turn back, last radar]} shares."""
    c = [x * dur for x in cues(p, .15, .42, .55, .75)]; z = ease((t - c[2]) / 4); G = Globe(R, 102.6 - 2.2 * z + .25 * math.sin(.3 * t), 5.2 + .1 * z, 6.3)
    a1 = min(1, max(0, (t - c[0]) / (c[1] - c[0]))); a2 = min(1, max(0, (t - c[2]) / (c[3] - c[2]))); L = []
    q, tip = G.path([KL, IGARI], ICE, 12, max(.02, a1)); L.append(q)
    plan = [(IGARI[0] + i * .125, IGARI[1] + i * .78) for i in range(7)]; q, _ = G.path(plan[::-1], (.5, .6, .75), 7, 1, .5 * grow(t, c[0] - 1), True); L.append(q)
    if a2 > 0: q, tip = G.path([IGARI, (103.75, 7.10), (103.55, 7.18), (102.2, 6.2), (100.3, 5.15), (99.0, 5.6), MEKAR], GOLD, 12, a2); L.append(q)
    glow(R, L); G.pin(*KL, "white", 1, .010); G.name("Kuala Lumpur", *KL, 0, .055, "white", grow(t, .1, .5), .044); G.pin(*tip, (1., .95, .8), 1, .014)
    G.name("planned route to Beijing", plan[3][0], plan[3][1], .014, 0, DIM, grow(t, c[0]), .038, -1)
    b = grow(t, c[1], .5); G.name("off controllers' screens", *IGARI, .020, .018, ROSE, b, .044, -1)
    e = grow(t, c[3], .5); G.name("last radar contact", *MEKAR, 0, -.105, GOLD, e, .044); G.name("Malaysia", 102.55, 4.1, .0, 0, DIM, grow(t, c[2]), .036, -1)
    if e:
        for k in range(3):
            u = (t * .5 + k / 3) % 1; th = np.linspace(0, 6.2832, 500); glow(R, [(G.at(MEKAR[0] + 1.2 * u * np.cos(th), MEKAR[1] + 1.2 * u * np.sin(th)), None, np.array(GOLD) * .5 * (1 - u) * e, 5.)])
    say(R, t, (.1, "MARCH 8, 2014", "white"), (c[3], "then only silence, except for a satellite", GOLD))


def _ringpath(i):
    P = _d()["rings"][i].astype(float); return np.stack([np.unwrap(np.radians(P[:, 0])) * 180 / np.pi, P[:, 1]], -1)


HOURS = ("2:25", "3:41", "4:41", "5:41", "6:41", "8:11", "8:19")      # Malaysian time, a.m.


def s_rings(R, t, dur, p):
    """Seven rings of distance from the satellite, recomputed from the logged delays. {"at":[check-ins, delay, ring, all seven]}"""
    c = [x * dur for x in cues(p, .2, .4, .6, .72)]; G = Globe(R, 69 + 2.5 * math.sin(.15 * t), -5, 39, .20); L = []; h = (18.4, 19.7, 20.7, 21.7, 22.7, 24.2, 24.33)
    z = 1206 * np.cos(np.radians(15.04) * (np.array(h) - 19.6)); sat = (64.5, float(np.degrees(np.arcsin(z[0] / 42164)))); up = grow(t, c[0] - 1.2, 1.); T = G.at(*sat, 1.28)
    n_on = [c[2]] + [c[3] + min(.55, (dur - c[3] - 1.7) / 6) * k for k in range(6)]; order = [5, 0, 1, 2, 3, 4, 6]
    for t0, i in zip(n_on, order):
        a = grow(t, t0, .9)
        if a > 0: col = GOLD if i == 6 else ICE; q, _ = G.path(_ringpath(i), col, 9 if i == 6 else 6.5, a, .34 if i == 6 else .34 - .12 * grow(t, n_on[1], .8)); L.append(q)
    # the pulse: ground of the delay, drawn from the satellite to the jet's ring and back, slowed down
    pl = G.at(93.0, -33.9)
    g = grow(t, c[0], .4) * (1 - grow(t, c[3], .5))
    if g > 0:
        s = np.linspace(0, 1, 260)[:, None]; L.append((T * (1 - s) + pl * s, None, np.array(ICE) * .30 * g, 6.)); u = ((t - c[0]) / 1.6) % 2; f = u if u < 1 else 2 - u; s = np.clip(f + np.linspace(-.05, .05, 40), 0, 1)[:, None]; L.append((T * (1 - s) + pl * s, None, np.array(GOLD) * .8 * g, 16.))
    glow(R, L)
    if up > 0:
        R.sphere(T, .055 * up, (.85, .90, 1.), glow=True)
        for sg in (1, -1): R.poly([T + np.array(q) * up for q in ((sg * .07, .035, 0), (sg * .22, .035, 0), (sg * .22, -.035, 0), (sg * .07, -.035, 0))], (.30, .55, .95), 1, "white", shade=False)
    x, y = at(R, T); halo(R, "satellite", x, y - .055, .042, "white", up); a = 1 - grow(t, c[3], .5); x, y = at(R, pl); G.pin(93.0, -33.9, GOLD, g, .030); halo(R, "the jet", x + .020, y + .012, .042, GOLD, grow(t, c[0]) * a, -1)
    if grow(t, c[3]) > 0:
        for i, (lo, la, dx, dy) in {6: (103.5, -20.0, .020, .0)}.items(): G.name("last ring, 8:19 a.m.", lo, la, dx, dy, GOLD, grow(t, n_on[6] + .5), .042, -1)
    say(R, t, (.3, "7 check-ins after radar lost it", "white"), (c[1], "delay = distance", "white"), (c[2], "one distance = one ring", "white"), (c[3], "7 rings, recomputed from the published delays", "white"))
    note(R, "satellite's height not to scale", up)


def s_routes(R, t, dur, p):
    """Millions of plain routes tried against the rings; the few that fit; the north ruled out; the ends near 38 south. {"at":[try, fit, pitch, end, searched]}"""
    c = [x * dur for x in cues(p, .12, .34, .5, .66, .78)]; z = grow(t, c[2], 3); G = Globe(R, 94 + 1.5 * math.sin(.2 * t), 1 - 25 * z, 41 - 12.5 * z, .26 - .10 * z); D = _d(); L = []; a0 = grow(t, c[0], .8) * (1 - .97 * grow(t, c[1], 1.)); u = min(1, max(0, (t - c[0]) / (c[1] - c[0])))
    for i in range(7): q, _ = G.path(_ringpath(i), ICE, 4.5, 1, .22); L.append(q)
    def many(P, n, colr, amp, px, g):
        k = P.shape[1]; s = np.linspace(0, (k - 1) * g, n); j = np.minimum(s.astype(int), k - 2); f = (s - j)[None, :, None]; Q = (P[:, j] * (1 - f) + P[:, j + 1] * f).reshape(-1, 2); X = G.at(Q[:, 0], Q[:, 1]); ok = S.front(R, X, (0, 0, 0), RAD); return X[ok], None, (np.broadcast_to(colr, X.shape) * np.repeat(amp, n)[:, None] if np.ndim(amp) else np.broadcast_to(colr, X.shape) * amp)[ok], px
    if a0 > .02: L.append(many(D["tried"].astype(float), 150, np.array((.65, .6, 1.)), .20 * a0, 4., max(.02, ease(u * 1.6))))
    F = D["routes"].astype(float); so = F[:, -1, 1] < 0; b = grow(t, c[1], 1.4)
    if b > 0: L.append(many(F[so], 170, np.array(GOLD), .055 * b, 4.5, b)); L.append(many(F[~so], 170, np.array((.75, .55, 1.)), .13 * b * (1 - z), 4.5, b))
    e = grow(t, c[3], .8); g = grow(t, c[4], .8); r7 = _ringpath(6); r7 = r7[(r7[:, 1] < -36) & (r7[:, 1] > -39.3) & (r7[:, 0] > 70)]
    if g > 0: q, _ = G.path(r7, ROSE, 26, 1, .055 * g); L.append(q)
    glow(R, L); G.pin(*MEKAR, "white", 1, .022); G.name("last radar contact", *MEKAR, .015, -.028, "white", 1 - e, .038, -1)
    G.name("north also fits the rings...", 88, 33, .030, 0, (.80, .66, 1.), grow(t, c[1] + 1, .6) * (1 - grow(t, c[2] - .3, .6)), .042, -1)
    G.name("near 38° south", 88.3, -38.0, -.025, .0, GOLD, e, .046, 1); G.name("searched: nothing found", 90.2, -36.9, .035, .010, ROSE, g, .042, -1); G.name("Australia", 124, -25, 0, 0, DIM, z, .038)
    n = int(3e6 * min(1, (t - c[0]) / (c[1] - c[0] - .9)) ** 1.4) if t > c[0] else 0; say(R, t, (c[0] - .4, f"{n:,} simple routes tried", "white"), (c[1], f"{len(F)} cross every ring on time", "white"), (c[3], f"{int(so.sum())} of the {len(F)} end in the south", "white")); note(R, "our own run: one heading, one speed after the last turn, each distance within 25 km", grow(t, c[0]), .033)


@lru_cache(1)
def _jet():
    """Surface points of the airframe in units of its length, x forward, y left, z up."""
    H = _hit(); k = H["part"] != 4; return H["rest"][k] / 62.8, H["part"][k]


def jet(R, pos, fwd, up, size, tint=None):
    P, k = _jet(); f = fwd / np.linalg.norm(fwd); s = np.cross(up, f); s /= np.linalg.norm(s); u = np.cross(f, s); Q = pos + size * (P[:, :1] * f + P[:, 1:2] * s + P[:, 2:] * u)
    c = np.where((k == 3)[:, None], (.55, .60, .70), (.88, .91, .97)); balls(R, Q, size * .0088, c if tint is None else c * .5 + np.array(tint) * .5, .38)


def s_dive(R, t, dur, p):
    """Four hundred engines-out, hands-off glides; one followed with its fall rate. {"at":[fuel, message 1, message 2, release, spirals, landed, disputed]}"""
    c = [x * dur for x in cues(p, .05, .2, .3, .5, .62, .75, .88)]; D = _d()["dive"]; hit = _d()["hit"]; T, N, _ = D.shape; ks = .165; R.set_camera(yaw=.50 + .022 * t, pitch=.09, dist=14, fov=18.2, target=(.4 * math.cos(.50 + .022 * t), -.10, -.4 * math.sin(.50 + .022 * t))); base = -1.18
    j = _hero(); org = D[int(min(T - 1, hit[j])), j, :2] * .5; V = lambda q: np.stack([(q[..., 0] - org[0]) / 1e3 * ks * .62, base + q[..., 2] / 1e3 * ks, -(q[..., 1] - org[1]) / 1e3 * ks * .62], -1); L = []
    g = np.linspace(-4, 4, 260); W = np.concatenate([np.stack([g, 0 * g + base, 0 * g + z], -1) for z in np.linspace(-4, 4, 21)] + [np.stack([0 * g + z, 0 * g + base, g], -1) for z in np.linspace(-4, 4, 21)]); w = np.clip(1 - np.hypot(W[:, 0], W[:, 2]) / 4.2, 0, 1)[:, None]; L.append((W, None, np.array((.12, .45, .85)) * .45 * w, 5.))
    clock = lambda t: float(np.interp(t, [c[0], c[3], c[4], c[5], dur], [0, 25, .72 * hit[j], hit[j] + 1, hit[j] + 45])); sec = clock(t)
    a = grow(t, c[3], .8)
    s = np.arange(0, int(sec) + 1, 2)
    if a > 0 and len(s) > 1:
        Q = D[s].astype(float); vs = -Q[..., 6] * np.sin(Q[..., 3]) * 196.85; f = np.clip((vs - 4000) / 14000, 0, 1)[..., None]; col = np.array(ICE) * (1 - f) + np.array((1., .30, .22)) * f; on = (s[:, None] <= hit[None]); X = V(Q); fr = lambda M: np.clip((4.2 - np.maximum(np.abs(M[..., 0]), np.abs(M[..., 2]))) / .9, 0, 1)[..., None]; both = on[:-1] & on[1:]
        for M, C, o in [(X[:-1] * (1 - w_) + X[1:] * w_, col[:-1] * (1 - w_) + col[1:] * w_, both) for w_ in np.arange(8) / 8]: L.append((M[o], None, (C * fr(M))[o] * .13 * a, 4.6))
        land = np.clip((sec - hit) / 5, 0, 1)[:, None]; E = V(D[np.minimum(T - 1, hit.astype(int)), np.arange(N)].astype(float)); L.append((E, None, np.array((1., .75, .5)) * .6 * a * land * fr(E), 11.))
    q0 = np.array([np.interp(sec, np.arange(T), D[:, j, k]) for k in range(7)]); q1 = np.array([np.interp(sec + .5, np.arange(T), D[:, j, k]) for k in range(7)]); s2 = np.linspace(0, sec, 700); H = V(np.stack([np.interp(s2, np.arange(T), D[:, j, k]) for k in range(3)], -1)); L.append((H, None, np.array(GOLD) * .6, 8.)); glow(R, L)
    pos = V(q0); ga, ps, ph = q0[3], q0[4], q0[5]; f = np.array([math.cos(ga) * math.sin(ps), math.sin(ga), -math.cos(ga) * math.cos(ps)]); rt = np.cross(f, [0, 1, 0]); rt /= np.linalg.norm(rt); u = np.cross(rt, f); u = u * math.cos(ph) + rt * math.sin(ph)
    th = float(np.interp(hit[j], [.72 * hit[j], hit[j] + 1], [c[4], c[5]])); big = (1.5 - .88 * ease((t - c[3] + 1.6) / 2.6)) * (1 - grow(t, th, .5))
    if big > 0: jet(R, pos, f, u, big)
    k = min(clock(math.floor(t * 6) / 6), hit[j] - 1); v = max(0, float(np.interp(k, np.arange(T), -D[:, j, 6] * np.sin(D[:, j, 3])) * 196.85)); a1, a2 = grow(t, c[1], .5), grow(t, c[2], .5)
    put(R, "last two messages suggest (ATSB estimate)", .06, .140, .038, DIM, a1, -1)
    for y, h, v_, k, g in ((.193, "8:19:29", "3,800 to 14,200 feet a minute", ICE, a1), (.246, "8:19:37", "14,600 to 25,000 feet a minute", ROSE, a2)): put(R, h, .06, y, .040, DIM, g, -1); put(R, v_, .166, y, .040, k, g, -1)
    d, o = grow(t, th + .25, .3), a * (1 - grow(t, th, .25)); put(R, "our example run falls at", .94, .140, .038, DIM, o, 1); put(R, f"{round(v / 100) * 100:,} feet a minute", .94, .203, .054, GOLD, o, 1); put(R, "our example run", .94, .140, .038, DIM, d, 1); put(R, "at the water", .94, .203, .054, GOLD, d, 1)
    say(R, t, (c[0], "the last ring: probably out of fuel", "white"), (c[3], "400 glides: no engines, nobody steering", "white"), (c[4] + .3 * (c[5] - c[4]), "nearly all fell that fast, very few at the right moment", "white"), (c[5], "possible, not proven", "orange"), (c[6], "possible, not proven; some see a controlled descent", "orange"))
    say(R, t, (c[0], "simplified run; jet drawn far too large", DIM), (c[3], "simplified run, 160 of 400 drawn; jet drawn far too large; we assumed small tilts grow", DIM), y=.880, size=.033)


@lru_cache(1)
def _hero():
    D, hit = _d()["dive"], _d()["hit"]; ok = np.where((hit > 228) & (hit < 300))[0]; return int(ok[np.argmin(np.abs(np.degrees(D[(hit[ok] - 2).astype(int), ok, 3]) + 45))])


def _foil(c, th, n=60, camber=.02):
    u = (1 - np.cos(np.linspace(0, np.pi, n))) / 2; h = 5 * th * (.2969 * np.sqrt(u) - .126 * u - .3516 * u ** 2 + .2843 * u ** 3 - .1036 * u ** 4); m = camber * 4 * u * (1 - u)
    return np.concatenate([np.stack([u, m + h], -1), np.stack([u, m - h], -1)[::-1]]) * c


def s_flap(R, t, dur, p):
    """A slice through a wing: the flap slides out for landing, then sits stowed; the marks inside match the stowed place. {"at":[slide out, marks, stowed, verdict]}"""
    c = [x * dur for x in cues(p, .25, .48, .62, .8)]; R.set_camera(yaw=-.34 + .07 * math.sin(.3 * t), pitch=.16, dist=4.75, target=(-.12, -.05, 0)); o = ease((t - c[0]) / 2.2) * (1 - ease((t - c[2] + .6) / 1.8)); m = grow(t, c[1], .6); zs = np.linspace(-1.15, .55, 9)
    F = _foil(4.7, .13); F = F[F[:, 0] < 3.42] - [2.55, 0]; fl = _foil(1.35, .15, 40, .03); a = -math.radians(32) * o; Rm = np.array([[math.cos(a), -math.sin(a)], [math.sin(a), math.cos(a)]]); off = np.array([.78 + .62 * o, .03 - .20 * o]); K = fl @ Rm.T + off
    for i, z in enumerate(zs):
        last = i == len(zs) - 1; sh = .35 + .5 * i / 8
        for P, col in ((F[(F[:, 0] <= .02)], (.42, .52, .68)), (F[F[:, 0] >= -.12], (.42, .52, .68)), (K, (.98, .66, .26))):
            Q = np.column_stack([P, np.full(len(P), z)]); R.poly(Q, col if last else tuple(np.array(col) * sh), .96 if last else .9, None, shade=False)
        if last: [R.polyline(np.column_stack([P, np.full(len(P), z)]), "white", .008, .5, True) for P in (F, K)]
    zf = zs[-1] + .28; root = np.array([.20, -.02]); tr = np.array([[.05, 0], [.92, 0]]); B = tr @ Rm.T * [1, 1] + off + np.array([0, .035]) @ Rm.T; w = .03
    ins = np.stack([root, np.array([1.32, .03 - .10 * o])]); R.line((*ins[0], zf), (*ins[1], zf), (.95, .97, 1.), .055)
    if m > 0:
        q = fl[0] * 0 + np.array([.56, .045]); q = q @ Rm.T + off; k = 1 + .15 * math.sin(5 * t); ok = grow(t, c[2] + 1., .6); R.sphere((q[0], q[1], zf + .05), .070 * m * k, (1., .25, .22), glow=True); th = np.linspace(0, 2 * np.pi, 40); R.polyline(np.stack([q[0] + .16 * np.cos(th), q[1] + .16 * np.sin(th), 0 * th + zf + .06], -1), MINT, .022, ok, True)
        R.line((q[0], q[1] - .08, zf), (q[0] + .15, -.90, zf), (1., .45, .42), .014, m); R.label((q[0] + .15, -1.02, zf), "damage marks", (1., .60, .56), .036, m)
    R.label((-1.35, -.74, zf), "wing, cut open", ICE, .036); R.line((-1.35, -.62, zf), (-1.2, -.22, zf), ICE, .012, .8); x, yk = np.array([.60, .10]) @ Rm.T + off; R.line((x + .1, .92, zf), (x, yk, zf), GOLD, .012, .8); R.label((x + .1, 1.06, zf), "flap", GOLD, .036)
    a5 = grow(t, .8); R.line((.40, .92, zf), (.42, .06, zf), "white", .010, .7 * a5); R.label((.05, 1.06, zf), "support track", "white", .036, a5)
    say(R, t, (.2, "flap tucked away: normal flight", "white"), (c[0] + .5, "flap out and down: set for a slow landing", "white"), (c[2], "marks line up with the track when the flap is tucked away", GOLD), (c[3], "most likely up, so not set for a gentle landing", GOLD), (dur - 1.7, "a few critics disagree", "orange")); note(R, "simplified slice, not to scale")
    R.bound((-2.6, 0, 0), .1); R.bound((2.6, -.4, 0), .1); R.fit_box = (.05, .12, .95, .765)


def _pose(name, u, x0):
    H = _hit(); Q = H[name]; q = min(len(Q) - 1.001, max(0, u) * (len(Q) - 1)); i = int(q); f = q - i; A = (Q[i] * (1 - f) + Q[i + 1] * f) / 100.; cx = float(np.median(A[:, 0])); sc = 2.55 / 62.8; T = u * float(H[name + "_T"]); A = A.astype(np.float64)
    P = np.stack([(A[:, 0] - cx) * sc + x0, A[:, 2] * sc - .12, -A[:, 1] * sc], -1); brk = H[name + "_t"] < T; return P, brk, float(np.interp(q, np.arange(len(Q)), H[name + "_brk"])), A[:, 2] < 0


def s_hit(R, t, dur, p):
    """One lattice airframe meeting water twice: slow and level (left), steep and fast (right). {"at":[show, slow runs, slow result, fast runs, fast result, every version]}"""
    c = [x * dur for x in cues(p, .05, .28, .42, .52, .66, .8)]; z = ease((t - c[3] + 1.6) / 1.4); R.set_camera(yaw=.26 + .008 * t, pitch=.20, dist=7. + 2.6 * z - 1.2 * (e := ease((t - c[4]) / 3)), fov=30.5, target=(-2. + 2. * z, .05 - .33 * z - .17 * e, 0)); L = []
    for name, x0, t0, t1, col, lab in (("shallow", -2.0, c[1], min(c[2] + .5, c[3] - 1.4), MINT, "slow and level: 160 mph"), ("steep", 2.0, c[3] + .4, c[4] + .8, ROSE, "steep: 675 mph, from our glider runs")):
        a = grow(t, c[0] if x0 < 0 else c[3] - 1.1, 1.)
        if a <= 0 and x0 > 0: continue
        g = np.linspace(-1.85, 1.85, 170); W = np.concatenate([np.stack([g + x0, 0 * g - .12, 0 * g + q], -1) for q in np.linspace(-1.75, 1.75, 13)] + [np.stack([0 * g + q + x0, 0 * g - .12, g], -1) for q in np.linspace(-1.75, 1.75, 13)]); L.append((W, None, np.array((.15, .50, .90)) * (.50 * a * np.clip((1.95 - np.hypot(W[:, 0] - x0, W[:, 2])) / .8, 0, 1))[:, None], 4.6))
        u = min(1, max(0, (t - t0) / (t1 - t0))); P, brk, fr, wet = _pose(name, u, x0); P = P + [0, (1 - a) * (.6 if x0 < 0 else 3.), 0]; k = np.where(brk[:, None], (1., .50, .16), (.86, .90, .97)); k = np.where(wet[:, None], k * np.where(brk[:, None], (.90, .92, 1.), (.62, .80, 1.)), k); balls(R, P, .0172, k, .36)
        xs = .5 + (-.235 * z if x0 < 0 else .235); put(R, lab, xs, .704, .040, col, a); put(R, f"{fr * 100:.0f}% of joints broken", xs, .757, .048, (1., .62, .30), grow(t, t0, .4))
    glow(R, L); say(R, t, (c[0], "one simplified airframe, 7,551 linked points", "white"), (c[5], "in every version we tried, the steep hit broke far more", GOLD))
    note(R, "slowed down; orange = broken joints; a test of physics, not a picture of what happened", grow(t, c[0]), .033)


FOUND = ((55.5, -21.0, "Réunion, day 508", 508, .014, .038, -1), (57.6, -20.4, "Mauritius", 793, .016, -.018, -1), (39.75, -5.1, "Pemba, Tanzania", 835, .012, -.030, -1))


def s_drift(R, t, dur, p):
    """Floating pieces let go near 35 south drift north and west; the confirmed finds appear. {"at":[first find, others, release, arrived, 35 south]}"""
    c = [x * dur for x in cues(p, .1, .3, .42, .68, .82)]; G = Globe(R, 77 + 1.6 * math.sin(.16 * t), -26, 23.5); D = _d(); X = D["drift"].astype(float); d = float(np.interp(t, [c[2], c[3], dur], [0, 835, 889])); q = min(len(X) - 1.001, d / 10); i = int(q); f = q - i; L = []; on = grow(t, c[2] - .3, .6)
    if on > 0:
        for back in range(7):
            q2 = max(0, q - back * .55); i2 = int(q2); f2 = q2 - i2; Y = X[i2] * (1 - f2) + X[i2 + 1] * f2; Q = G.at(Y[:, 0], Y[:, 1]); mv = lambda i: np.where(np.hypot(*(X[min(i + 1, len(X) - 1)] - X[min(i, len(X) - 2)]).T) < 1e-4, .16, 1.)[:, None]; k = (mv(i2) * (1 - f2) + mv(i2 + 1) * f2) * min(1, .12 + d / 70); L.append((Q, None, np.array((.45, .80, 1.)) * k * (.75 if back == 0 else .22 * (1 - back / 7)) * on, 8.))
    r7 = _ringpath(6); r7 = r7[(r7[:, 0] > 86) & (r7[:, 1] < -18)]; k, _ = G.path(r7, GOLD, 5, 1, .35); L.append(k); e = grow(t, c[4], .6)
    if e: k, _ = G.path(r7[(r7[:, 1] < -33.8) & (r7[:, 1] > -36.2)], GOLD, 24, 1, .055 * e); L.append(k)
    glow(R, L)
    for n, (lo, la, nm, day, dx, dy, al) in enumerate(FOUND): a = grow(t, c[0] if n == 0 else c[1] + .5 * (n - 1), .5); G.pin(lo, la, ROSE, a, .024); G.name(nm, lo, la, dx, dy, (1., .66, .60), a, .042, al)
    G.name("last ring", *r7[np.argmax(r7[:, 1])], -.014, -.002, GOLD, 1, .038, 1); G.name("near 35° south", 92.9, -35, -.030, -.012, GOLD, e, .046, 1); G.name("Africa", 31, -17, 0, 0, DIM, 1, .038); G.name("Australia", 122, -25, 0, 0, DIM, 1, .038)
    say(R, t, (c[0], "first confirmed piece", "white"), (c[1], "three pieces confirmed as MH370's", "white"), (c[2], f"day {int(d)}", "white")); note(R, "our drift: start point and currents set by us", on)


@lru_cache(1)
def _floor():
    n = 420; h = S._noise(n, n, 6, 41, 3); y = (h - .5) * 1.1; g = np.linspace(-4.2, 4.2, n); X, Z = np.meshgrid(g, g * .62); gx, gz = np.gradient(y); s = np.clip(.62 + 11 * gx - 7 * gz, .12, 1.4); return np.stack([X, y - 1.0, Z], -1).reshape(-1, 3), s.reshape(-1)


def s_seabed(R, t, dur, p):
    """A robot sweeps sound across an invented seafloor, line after line. {"at":[air or water, deep, robot, search resumed, nothing yet]}"""
    c = [x * dur for x in cues(p, .12, .3, .45, .7, .85)]; F, s = _floor(); R.set_camera(yaw=.24 + .03 * math.sin(.2 * t), pitch=.50, dist=7.0, fov=40, target=(0, -.95, 0)); w = .62; g = .55; B = 2.95; arc = math.pi * g; q = max(0, t + 2.2) * 1.05; r = int(q / (2 * B + arc)); q -= r * (2 * B + arc); sg = 1 if r % 2 == 0 else -1; rows = 1.60 - 2 * g * np.arange(r + 2)
    th = max(0, q - 2 * B) / g; x = sg * (min(q, 2 * B) - B + g * math.sin(th)); z = rows[r] - g * (1 - math.cos(th)); hd = np.array([sg * math.cos(th), 0, -math.sin(th)]); sd = np.array([hd[2], 0, -hd[0]]); lit = np.zeros(len(F))
    for i in range(r + 1): d = 1 if i % 2 == 0 else -1; lit = np.maximum(lit, np.clip((w - np.abs(F[:, 2] - rows[i])) / .08, 0, 1) * np.clip((B - np.abs(F[:, 0])) / .15, 0, 1) * (np.clip((x - F[:, 0]) * d / .06, 0, 1) if i == r and q < 2 * B else 1))
    px = R.project(F)[0]; dim = np.clip((.83 - px[:, 1] / R.H) / .13, .16, 1) * np.clip(np.minimum(px[:, 0], R.W - px[:, 0]) / R.W / .06, 0, 1); lit = lit[:, None]
    b = (np.array((1., .74, .34)) * .30 * lit + np.array((.10, .30, .55)) * .20 * (1 - lit)) * (s * dim)[:, None]; Q = [(F, None, b, 9.)]
    h = -.28; pos = np.array([x, h, z]); u = np.linspace(-1, 1, 160); k = np.linspace(0, 1, 46)[:, None]
    fan = pos + u[:, None] * w * sd - [0, .72, 0]; Q.append(((pos[None, None] * (1 - k[:, None]) + fan[None] * k[:, None]).reshape(-1, 3), None, np.array(GOLD) * .055 * (1 - .8 * ease(4 * th) * ease(4 * (math.pi - th))), 6.)); glow(R, Q)
    m = np.linspace(-.24, .24, 40); balls(R, pos + m[:, None] * hd, .058 * np.sqrt(np.clip(1.02 - (np.abs(m) / .26) ** 4, .05, 1)), np.tile((1., .82, .25), (40, 1)), .4); R.line(pos - .24 * hd, pos - .30 * hd + [0, .12, 0], GOLD, .03)
    X, Y = at(R, pos); a = grow(t, c[2], .5); halo(R, "sonar robot", min(.80, max(.18, X)), Y - .055, .044, GOLD, a * (1 - grow(t, c[2] + 2.6, .5))); put(R, "up to 6,000 meters down", .5, .145, .052, ICE, grow(t, c[1], .5)); put(R, "deeper than Mont Blanc is tall", .5, .200, .040, "white", grow(t, c[1] + .8, .5))
    say(R, t, (.3, "likely cabin pieces found: it probably broke apart", "white"), (c[0], "broken in the air or on the water? not known", "orange"), (c[1], "", "white"), (c[3] - 2.1, "earlier searches found no wreck", "white"), (c[3], "search resumed December 2026", "white"), (c[4], "no find announced as this was made", "orange")); note(R, "illustration: seafloor shape invented, robot not to scale; gold = scanned")


SCENES = {"mh_route": s_route, "mh_rings": s_rings, "mh_routes": s_routes, "mh_dive": s_dive, "mh_flap": s_flap, "mh_hit": s_hit, "mh_drift": s_drift, "mh_seabed": s_seabed}
