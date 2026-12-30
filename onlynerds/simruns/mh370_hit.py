#!/usr/bin/env python3
"""Two arrivals of one simplified 777-size airframe on water (see mh370_hit.c). Writes ../simdata/mh370_hit.npz.
steep = the middle of our own dive runs (302 m/s, 38 degrees down); shallow = a slow, level arrival (72 m/s, 3 m/s down, nose 8 degrees up)."""
import subprocess
from pathlib import Path
import numpy as np
from scipy.spatial import cKDTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
H = .62; HERE = Path(__file__).resolve().parent; OUT = HERE.parent / "simdata"

def frame():
    """Nodes (x forward, y left, z up; metres), outward normals and part numbers: 0 fuselage, 1 wing, 2 tail, 3 engine, 4 floor and frames."""
    P, N, K = [], [], []
    def add(p, n, k): P.append(p); N.append(n); K.append(k)
    L = 62.8
    for x in np.arange(0, L, H):
        r = 3.1 * min(1, (1 - (1 - min(1, x / 7.5)) ** 2) ** .5 + .02, .12 + (L - x) / 17); zc = 0 if x < L - 15 else (x - L + 15) / 15 * 1.9; m = max(4, int(2 * np.pi * r / H))
        for i in range(m):
            a = 2 * np.pi * (i + .5 * (round(x / H) % 2)) / m; add((L / 2 - x, r * np.cos(a), zc + r * np.sin(a)), (0, np.cos(a), np.sin(a)), 0)
        if 5 < x < L - 14:
            for y in np.arange(-2.6, 2.61, H): add((L / 2 - x, y, -.6), (0, 0, 1), 4)
    def surf(root, tip, c0, c1, th, k, up=(0, 0, 1)):
        root, tip, up = map(lambda q: np.array(q, float), (root, tip, up)); d = np.linalg.norm(tip - root); m = int(d / H)
        for i in range(m + 1):
            f = i / m; c = c0 + (c1 - c0) * f; o = root + (tip - root) * f; t = max(.22, th * c)
            for j in range(int(c / H) + 1):
                u = j * H / c; h = t * 2.0 * np.sqrt(max(u, .02)) * (1 - u) + .10
                for s in (1, -1): add(tuple(o + np.array([-u * c, 0, 0]) + up * s * h / 2 * 1.25), tuple(up * s), k)
    for s in (1, -1):
        surf((11.5, s * 2.6, -1.7), (1.5, s * 10.5, -1.0), 13.8, 7.6, .13, 1); surf((1.5, s * 10.5, -1.0), (-12.8, s * 30.2, 1.0), 7.6, 1.9, .11, 1)
        surf((-20.5, s * 1.2, 1.7), (-28.2, s * 10.7, 2.6), 6.6, 2.0, .10, 2)
        for x in np.arange(0, 6.2, H):
            r = 1.75 * (1 if x < 4 else 1 - (x - 4) / 5); m = int(2 * np.pi * r / H)
            for i in range(m):
                a = 2 * np.pi * i / m; add((10.6 - x, s * 9.8 + r * np.cos(a), -3.0 + r * np.sin(a)), (0, np.cos(a), np.sin(a)), 3)
    surf((-17.5, 0, 2.6), (-27.5, 0, 12.4), 9.0, 3.0, .10, 2, (0, 1, 0))
    return np.array(P), np.array(N, float), np.array(K)

P0, N0, K = frame(); n = len(P0); tr = cKDTree(P0); E = tr.query_pairs(1.62 * H, output_type="ndarray")
eng, wing = np.where((K == 3) & (P0[:, 2] > -2.2))[0], np.where(K == 1)[0]; d, j = cKDTree(P0[wing]).query(P0[eng]); mounts = np.stack([eng[d < 2.2], wing[j[d < 2.2]]], 1); E = np.concatenate([E, mounts])
comp = connected_components(coo_matrix((np.ones(len(E)), (E[:, 0], E[:, 1])), shape=(n, n)))[1]; print("nodes", n, "bonds", len(E), "pieces at the start", len(np.unique(comp)))
mass = np.where(K == 3, 1., np.where(K == 1, .9, 1.)); mass = np.where(K == 3, 15000 / (K == 3).sum(), 159400 / (K != 3).sum()); EA = 1.0e8   # joint stiffness (N); waves cross a panel in about a millisecond
subprocess.run(["gcc", "-O3", "-march=native", "-ffast-math", str(HERE / "mh370_hit.c"), "-o", "/tmp/mh370_hit", "-lm"], check=True); D = {}
for name, V, down, pitch, bank, T, nf in (("steep", 302., 38., -38., 40., .80, 60), ("shallow", 72., 2.4, 8., 0., 1.8, 60)):
    a, b = np.radians(pitch), np.radians(bank); Rb = np.array([[1, 0, 0], [0, np.cos(b), -np.sin(b)], [0, np.sin(b), np.cos(b)]]); Rp = np.array([[np.cos(a), 0, -np.sin(a)], [0, 1, 0], [np.sin(a), 0, np.cos(a)]]); X = P0 @ (Rp @ Rb).T; Nn = N0 @ (Rp @ Rb).T
    nose = np.where(np.abs(P0[:, 0] - P0[:, 0].max()) < 6)[0]; Nn[nose] = (Nn[nose] + (Rp @ Rb)[:, 0]) / np.linalg.norm(Nn[nose] + (Rp @ Rb)[:, 0], axis=1)[:, None]
    X[:, 2] += -X[:, 2].min() + .5; v = np.tile([V * np.cos(np.radians(down)), 0, -V * np.sin(np.radians(down))], (n, 1)); L = np.linalg.norm(P0[E[:, 0]] - P0[E[:, 1]], axis=1)
    str_ = np.random.default_rng(2).weibull(6, len(E)) * .012 * np.where((K[E[:, 0]] == 3) != (K[E[:, 1]] == 3), .6, 1.)
    dt = 2e-5
    with open("/tmp/h.in", "wb") as f:
        np.array([n, len(E)], np.int32).tofile(f); np.array([T, dt, nf, 0], np.float32).tofile(f); np.concatenate([X, v, Nn, np.full((n, 1), H * H), mass[:, None]], 1).astype(np.float32).tofile(f); E.astype(np.int32).tofile(f); np.stack([L, EA / L, str_], 1).astype(np.float32).tofile(f)
    subprocess.run(["/tmp/mh370_hit", "/tmp/h.in", "/tmp/h.out", "/tmp/h.brk"], check=True); Q = np.fromfile("/tmp/h.out", np.float32).reshape(-1, n, 3); tb = np.fromfile("/tmp/h.brk", np.float32)
    cnt, frac = [], []; node_t = np.full(n, 9., np.float32)
    for e in (0, 1): np.minimum.at(node_t, E[tb >= 0, e], tb[tb >= 0])
    for i in range(len(Q)):
        w = (tb < 0) | (tb > i * T / nf); lab = connected_components(coo_matrix((np.ones(w.sum()), (E[w, 0], E[w, 1])), shape=(n, n)))[1]; s = np.bincount(lab); cnt.append((s >= 8).sum()); frac.append(s.max() / n)
    print(name, "bonds broken", round(float((tb >= 0).mean()), 3), "pieces of 8+ nodes", cnt[-1], "singles", (s < 8).sum(), "largest piece", round(frac[-1], 3), "finite", np.isfinite(Q).all(), "z range", Q[-1, :, 2].min(), Q[-1, :, 2].max())
    big = s[lab] / n; D[name] = np.round(np.clip(Q, -300, 300) * 100).astype(np.int16); D[name + "_t"] = node_t; D[name + "_cnt"] = np.array(cnt); D[name + "_big"] = np.array(frac, np.float32); D[name + "_T"] = T; D[name + "_brk"] = np.array([((tb >= 0) & (tb <= i * T / nf)).mean() for i in range(len(Q))], np.float32); D[name + "_size"] = big.astype(np.float32)
np.savez_compressed(OUT / "mh370_hit.npz", part=K.astype(np.int8), rest=P0.astype(np.float32), **D)
