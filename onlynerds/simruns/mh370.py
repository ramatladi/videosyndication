#!/usr/bin/env python3
"""Runs behind the MH370 film (scenes: ../mh370.py). Writes ../simdata/mh370.npz and mh370_hit.npz.   python3 simruns/mh370.py
1 rings   distance rings from the logged signal delays (Ashton et al. 2015, J. Navigation 68(1); ATSB AE-2014-054 App. G)
2 routes  millions of plain constant-heading, constant-speed routes; those whose distance to the satellite is within 25 km of all six later rings at the right time are kept
3 dives   a 777-size glider with no engines and nobody steering, a small random imbalance, 400 runs
4 hits    a lattice airframe (about 7,000 nodes) meeting water in two ways (mh370_hit.c)
5 drift   floating pieces in a simplified southern Indian Ocean gyre with wind push and random eddies"""
import subprocess, tempfile, sys
from pathlib import Path
import numpy as np
OUT = Path(__file__).resolve().parent.parent / "simdata"; rng = np.random.default_rng(370); C = 299792.458
GES = np.array([-2368.8, 4881.1, -3342.0]); BIAS = -495679.
RING = [(18 + 25 / 60 + 27 / 3600, 12520), (19 + 41 / 60 + 3 / 3600, 11500), (20 + 41 / 60 + 5 / 3600, 11740), (21 + 41 / 60 + 27 / 3600, 12780), (22 + 41 / 60 + 22 / 3600, 14540), (24 + 11 / 60, 18040), (24 + 19 / 60 + 29 / 3600, 18400)]

def sat(h):                      # fits the published positions at 16:30, 18:25, 00:10 and 00:20 to within a few km
    f = (h - 16.5) / (24 + 1 / 3 - 16.5); return np.array([18122.9 + 55.5 * f, 38080. - 29.2 * f, 1206 * np.cos(np.radians(15.04) * (h - 19.6))])

def ecef(lon, lat, alt=10.67):
    lo, la = np.radians(lon), np.radians(lat); e2 = .00669438; N = 6378.137 / np.sqrt(1 - e2 * np.sin(la) ** 2)
    return np.stack([(N + alt) * np.cos(la) * np.cos(lo), (N + alt) * np.cos(la) * np.sin(lo), (N * (1 - e2) + alt) * np.sin(la)], -1)

def rng_km(h, bto): return C * (bto - BIAS) * 1e-6 / 2 - np.linalg.norm(sat(h) - GES)

rings = []
for h, b in RING:
    S = sat(h); D = rng_km(h, b); az = np.linspace(0, 2 * np.pi, 361); s0 = np.array([np.degrees(np.arctan2(S[1], S[0])), np.degrees(np.arcsin(S[2] / np.linalg.norm(S)))])
    a, lo, hi = np.radians(s0), np.zeros(361), np.full(361, 1.4)
    def pt(d):
        la = np.arcsin(np.sin(a[1]) * np.cos(d) + np.cos(a[1]) * np.sin(d) * np.cos(az)); return np.degrees(a[0] + np.arctan2(np.sin(az) * np.sin(d) * np.cos(a[1]), np.cos(d) - np.sin(a[1]) * np.sin(la))), np.degrees(la)
    for _ in range(40):
        m = (lo + hi) / 2; far = np.linalg.norm(ecef(*pt(m)) - S, axis=1) > D; hi, lo = np.where(far, m, hi), np.where(far, lo, m)
    rings.append(np.stack(pt(lo), -1))
R7 = rings[6]; k = [np.argmin(np.abs(R7[:, 1] - q) + 99 * (R7[:, 0] < 80)) for q in (-25, -30, -35, -38)]; print("7th ring crosses (lon, lat):", R7[k].round(2).tolist())

# ---- routes
n = 3_000_000; h0 = 18 + 22 / 60 + 12 / 3600; lon0, lat0 = 96.34, 6.58; turn = rng.uniform(18.43, 18.67, n); hd = rng.uniform(0, 360, n); kt = rng.uniform(380, 520, n)
def move(lon, lat, hdg, km):
    a = np.radians(hdg); la2 = lat + km * np.cos(a) / 111.1; return lon + km * np.sin(a) / (111.32 * np.cos(np.radians((lat + la2) / 2))), la2
lon1, lat1 = move(lon0, lat0, 296., 490 * 1.852 * (turn - h0)); ok = np.ones(n, bool); idx = np.arange(n)
def posn(h, i): return move(lon1[i], lat1[i], hd[i], kt[i] * 1.852 * (h - turn[i]))
for h, b in RING[1:]:
    lo, la = posn(h, idx); idx = idx[np.abs(np.linalg.norm(ecef(lo, la) - sat(h), axis=1) - rng_km(h, b)) < 25]; print(f"{h:.2f} h: {len(idx)} routes left")
hs = np.r_[h0, np.linspace(18.7, RING[6][0], 40)]; keep = rng.permutation(idx)[:900]
T = np.stack([np.stack(posn(h, keep), -1) if h > h0 else np.tile([lon0, lat0], (len(keep), 1)) for h in hs], 1); T = np.concatenate([T[:, :1], np.stack([lon1[keep], lat1[keep]], -1)[:, None], T[:, 1:]], 1)
e = np.stack(posn(RING[6][0], idx), -1); south = e[:, 1] < 0; q = e[south, 1]; print("of", n, "kept", len(idx), "south", south.sum(), "end latitude 5/50/95%", np.percentile(q, [5, 50, 95]).round(1), "speed", np.percentile(kt[idx][south], [5, 50, 95]).round())
sample = rng.integers(0, n, 500); A = np.stack([np.stack(posn(h, sample), -1) for h in np.linspace(18.7, RING[6][0], 24)], 1)

rng = np.random.default_rng(777)      # each run has its own seed, so one never changes another
# ---- dives: point-mass glider, trimmed for cruise lift, bank free to wander
N = 400; dt = .05; W = 174400.; Sw = 427.8; g = 9.81; ft = .3048
def atm(z):
    Tt = np.where(z < 11000, 288.15 - .0065 * z, 216.65); return np.where(z < 11000, 1.225 * (Tt / 288.15) ** 4.256, .3639 * np.exp(-(z - 11000) / 6342)), np.sqrt(401.9 * Tt)
z = np.full(N, 35000 * ft); V = np.full(N, 240.); gam = np.zeros(N); psi = np.zeros(N); x = np.zeros(N); y = np.zeros(N); phi = np.radians(rng.normal(0, 2., N)); tau = np.exp(rng.uniform(np.log(18), np.log(90), N)); bias = np.radians(rng.normal(0, .06, N))
r, a = atm(z); CL = W * g / (.5 * r * V ** 2 * Sw) * rng.uniform(.92, 1.08, N); P, live = [], np.ones(N, bool); hit = np.full(N, np.nan); vend = np.zeros(N); gend = np.zeros(N)
for i in range(int(2400 / dt)):
    if i % 20 == 0: P.append(np.stack([x, y, z, gam, psi, phi, V], -1).astype(np.float32))
    r, a = atm(z); M = V / a; q = .5 * r * V ** 2 * Sw; cl = CL * np.minimum(1, 1 - .9 * np.clip(M - .90, 0, .3)); D = q * (.0170 + .045 * cl ** 2 + 5.5 * np.clip(M - .86, 0, 1) ** 2); L = q * cl; L = np.minimum(L, 4.5 * W * g)
    V += live * dt * (-D / W - g * np.sin(gam)); gam += live * dt * (L * np.cos(phi) / W - g * np.cos(gam)) / V; psi += live * dt * L * np.sin(phi) / (W * V * np.maximum(np.cos(gam), .15)); phi += live * dt * (np.sin(2 * phi) / 2 / tau + bias * np.cos(phi))
    x += live * dt * V * np.cos(gam) * np.sin(psi); y += live * dt * V * np.cos(gam) * np.cos(psi); z += live * dt * V * np.sin(gam)
    d = live & (z <= 0); hit[d] = i * dt; vend[d] = V[d]; gend[d] = gam[d]; live &= ~d
    if not live.any(): break
P = np.array(P); print("dives landed", (~np.isnan(hit)).sum(), "seconds to water 5/50/95%", np.nanpercentile(hit, [5, 50, 95]).round())
vs = -P[..., 6] * np.sin(P[..., 3]) / ft * 60; ta = 220; j = ta; far = np.hypot(P[-1, :, 0] - P[j, :, 0], P[-1, :, 1] - P[j, :, 1]) / 1.852e3
up = hit > ta + 8
print("still flying at the last message", up.sum(), "distance from there to impact, NM 5/50/95%", np.percentile(far[up], [5, 50, 95]).round(1), "within 15 NM", (far[up] < 15).mean().round(2))
v1, v2 = vs[j], vs[j + 8]; best = (vs[:-8] >= 3800) & (vs[:-8] <= 14200) & (vs[8:] >= 14600) & (vs[8:] <= 25000); print("runs that pass through both signal windows 8 s apart at any time:", best.any(0).sum(), " at 220 s:", best[j].sum(), "peak descent median", np.median(vs.max(0)).round(), "end speed m/s", np.percentile(vend[up], [5, 50, 95]).round(), "end angle", np.degrees(np.percentile(gend, [5, 50, 95])).round())
np.save("/tmp/dive_dbg.npy", vs)

# ---- drift
rng = np.random.default_rng(508)
def land():
    import cv2; return cv2.imread(str(OUT / "land.png"), 0)
LM = land(); m = 6000; X = np.stack([rng.normal(92.9, .25, m), rng.normal(-35., .25, m)], -1); wind = rng.uniform(0, .022, m); ashore = np.full(m, -1); DP = []; E = rng.normal(0, .15, (m, 2))
for day in range(900):
    if day % 10 == 0: DP.append(X.astype(np.float32).copy())
    lo, la = X[:, 0], X[:, 1]
    u = np.where(la > -22, -.17 * np.exp(-((la + 14) / 7) ** 2), 0) + np.where(la <= -22, .11 * np.exp(-((la + 41) / 7) ** 2), 0) - .035 * np.exp(-((la + 24) / 7) ** 2); v = .055 * np.exp(-((lo - 100) / 14) ** 2) * (la < -15) + .02 * (la < -20)
    wu = np.where(la > -31, -6.5 * np.exp(-((la + 17) / 11) ** 2), 5.5 * np.clip((-31 - la) / 6, 0, 1)); wv = np.where(la > -34, 3.8 * np.exp(-((la + 21) / 11) ** 2), 0)
    E += -E / 12 + rng.normal(0, .15 * np.sqrt(2 / 12), (m, 2)); go = ashore < 0
    dx = (u + wind * wu + E[:, 0]) * 86.4 / (111.32 * np.cos(np.radians(la))); dy = (v + wind * wv + E[:, 1]) * 86.4 / 111.1; X = X + np.stack([dx, dy], -1) * go[:, None]
    on = LM[np.clip(((90 - X[:, 1]) / 180 * LM.shape[0]).astype(int), 0, LM.shape[0] - 1), ((X[:, 0] + 180) / 360 * LM.shape[1]).astype(int) % LM.shape[1]] > 100; ashore[on & go] = day
DP = np.array(DP); w = ashore >= 0; af = w & (X[:, 0] < 60); print("drift: ashore", w.sum(), "west side", af.sum(), "Australia", (w & (X[:, 0] > 105)).sum(), "west arrival days 5/50/95%", np.percentile(ashore[af], [5, 50, 95]) if af.any() else "-")
np.savez_compressed(OUT / "mh370.npz", rings=np.array(rings, np.float32), routes=T.astype(np.float32), tried=A.astype(np.float32), ends=e[::max(1, len(e) // 4000)].astype(np.float32), dive=P[:, :160], hit=hit[:160], drift=DP[:, :3000], ashore=ashore[:3000])
