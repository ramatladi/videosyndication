#!/usr/bin/env python3
"""Abstract spread model for the WHAT-IF scenes: dots and links only. It contains no exploit, protocol, address or malware logic.

A made-up organisation: 240 machines in 8 departments. A machine that is "locked" tries each linked machine once per step and succeeds with a
fixed chance, unless that machine is patched. Three worlds share the same machines, links, first machine and random draws:
  open     nothing patched, departments linked to each other
  patched  85% of machines patched, same links
  zoned    85% patched and no links between departments
The picture shows ONE run (SEED); RUNS runs give the averages printed in data/spread.json. Not a reconstruction of any real network.
"""
import json
from pathlib import Path
import numpy as np

N, DEPTS, STEPS, CHANCE, PATCHED, RUNS, SEED = 240, 8, 40, 0.18, 0.85, 400, 34
CASES = ("open", "patched", "zoned")


def world(rng):
    dept = np.repeat(np.arange(DEPTS), N // DEPTS)
    links = []
    for i in range(N):
        same = np.flatnonzero((dept == dept[i]) & (np.arange(N) != i))
        links += [(i, int(j)) for j in rng.choice(same, 5, replace=False)]
        links += [(i, int(j)) for j in rng.choice(np.flatnonzero(dept != dept[i]), 1)]
    links = sorted({(min(a, b), max(a, b)) for a, b in links})
    order = rng.permutation(N)                 # the same machines are patched in both patched worlds
    patched = np.zeros(N, bool); patched[order[: int(N * PATCHED)]] = True
    first = int(order[-1])                     # always an unpatched machine
    return dept, links, patched, first


def spread(case, dept, links, patched, first, seed):
    """Step at which each machine locks (-1 = never)."""
    safe = patched if case != "open" else np.zeros(N, bool)
    use = [(a, b) for a, b in links if case != "zoned" or dept[a] == dept[b]]
    near = [[] for _ in range(N)]
    for a, b in use:
        near[a].append(b); near[b].append(a)
    rng = np.random.default_rng(seed)
    luck = rng.random((STEPS + 1, N, N), dtype=np.float32) if N <= 300 else None
    at = np.full(N, -1); at[first] = 0
    for s in range(1, STEPS + 1):
        for i in np.flatnonzero((at >= 0) & (at < s)):
            for j in near[i]:
                if at[j] < 0 and not safe[j] and luck[s, i, j] < CHANCE:
                    at[j] = s
    return at


def main():
    out = {"machines": N, "departments": DEPTS, "patched_share": PATCHED, "runs": RUNS, "seed": SEED}
    tot = {c: [] for c in CASES}
    for r in range(RUNS):
        w = world(np.random.default_rng(1000 + r))
        for c in CASES:
            tot[c].append(int((spread(c, *w, 5000 + r) >= 0).sum()))
    out["average_locked"] = {c: round(float(np.mean(v)), 1) for c, v in tot.items()}
    out["range_90"] = {c: [int(np.percentile(v, 5)), int(np.percentile(v, 95))] for c, v in tot.items()}
    w = world(np.random.default_rng(SEED)); out["first"] = w[3]
    out["dept"] = w[0].tolist(); out["links"] = w[1]; out["patched"] = w[2].astype(int).tolist()
    out["locked_at"] = {c: spread(c, *w, SEED).tolist() for c in CASES}
    out["locked"] = {c: int((np.array(v) >= 0).sum()) for c, v in out["locked_at"].items()}
    (Path(__file__).parent / "data" / "spread.json").write_text(json.dumps(out))
    print({k: out[k] for k in ("average_locked", "range_90", "locked", "first")})


if __name__ == "__main__":
    main()
