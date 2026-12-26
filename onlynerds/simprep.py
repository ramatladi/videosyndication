#!/usr/bin/env python3
"""Build the small data files the simulated scenes (sims.py) read: onlynerds/simdata/*. Run once; results are committed.
Inputs (public): Natural Earth land and city points, population projections as shown by contifield.com's population tool."""
import json, sys
from pathlib import Path
import numpy as np, cairocffi as cairo, cv2
SRC, OUT = Path(sys.argv[1]), Path(__file__).resolve().parent / "simdata"
W, H = 4096, 2048
T = json.load(open(SRC / "package/land-50m.json")); sc, tr = T["transform"]["scale"], T["transform"]["translate"]
arcs = [np.cumsum(np.array(a), 0) * sc + tr for a in T["arcs"]]
s = cairo.ImageSurface(cairo.FORMAT_A8, W, H); c = cairo.Context(s); c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD)
for g in T["objects"]["land"]["geometries"]:
    for poly in (g["arcs"] if g["type"] == "MultiPolygon" else [g["arcs"]]):
        for ring in poly:
            P = np.concatenate([arcs[i] if i >= 0 else arcs[~i][::-1] for i in ring])
            x = np.degrees(np.unwrap(np.radians(P[:, 0]))); y = P[:, 1]      # follow coasts across the 180 degree meridian
            if abs(x[-1] - x[0]) > 180:                                      # Antarctica goes right round: close it over the pole
                x, y = np.r_[x, x[-1], x[0]], np.r_[y, -90, -90]
            for sh in (-360, 0, 360):
                for k in range(len(x)):
                    (c.line_to if k else c.move_to)((x[k] + sh + 180) / 360 * W, (90 - y[k]) / 180 * H)
                c.close_path()
        c.set_source_rgba(1, 1, 1, 1); c.fill()
s.flush(); m = np.frombuffer(s.get_data(), np.uint8).reshape(H, -1)[:, :W].copy()
cv2.imwrite(str(OUT / "land.png"), m)
print("land share", (m / 255 * np.cos(np.linspace(np.pi / 2, -np.pi / 2, H))[:, None]).sum() / (W * np.cos(np.linspace(np.pi / 2, -np.pi / 2, H)).sum()))
# one dot = one million people, spread around each country's cities
pops = json.load(open(SRC / "pops.json")); cities = {}
for f in json.load(open(SRC / "ne_10m_populated_places_simple.geojson"))["features"]:
    p = f["properties"]
    if p["pop_max"] > 0: cities.setdefault(p["iso_a2"], []).append((p["longitude"], p["latitude"], p["pop_max"]))
rng = np.random.default_rng(4); now, end = 2026.98, 2037.84
rows = []
S0 = 8318e6 / sum(v[1] for v in pops.values()); e = {k: v[2] + (v[3] - v[2]) * (end - 2030.5) / 20 for k, v in pops.items()}; S1 = 9000e6 / sum(e.values())
def spread(cc, n):
    C = np.array(cities[cc]); w = C[:, 2] ** .8; out = []
    while len(out) < n:
        q = C[rng.choice(len(C), p=w / w.sum())]; lo, la = q[0] + rng.normal() * 1.1 / max(.3, np.cos(np.radians(q[1]))), q[1] + rng.normal() * 1.1
        x, y = int((lo + 180) / 360 * W) % W, int(np.clip((90 - la) / 180 * H, 0, H - 1))
        if m[y, x] > 100 or rng.random() < .02: out.append((lo, la))
    return out
def alloc(d, total):
    k = list(d); v = np.array([d[i] for i in k]); f = np.floor(v); r = np.argsort(-(v - f)); f[r[:int(round(total - f.sum()))]] += 1
    return dict(zip(k, f.astype(int)))
ok = {k for k in pops if k in cities}
A = alloc({k: pops[k][1] * S0 / 1e6 for k in ok}, 8318); B = alloc({k: e[k] * S1 / 1e6 for k in ok}, 9000)
born = lost = 0
for k in ok:
    a, b = A[k], B[k]; P = spread(k, max(a, b))
    for i, (lo, la) in enumerate(P):
        t0, t1 = 0., 2.
        if i >= a: t0 = rng.random(); born += 1            # appears between now and 2037
        if i >= b: t1 = rng.random(); lost += 1            # country shrinks
        rows.append((lo, la, t0, t1))
np.save(OUT / "people.npy", np.array(rows, np.float32)); print("dots", len(rows), "new", born, "gone", lost)
top = sorted(((B[k] - A[k], pops[k][0]) for k in ok), reverse=True); print(top[:8], top[-4:])
