#!/usr/bin/env python3
"""Closed captions (SRT) for a finished Only Nerds video, from meta.json's exact scene times: python3 onlynerds/captions.py OUT_DIR"""
import json, re, sys
from pathlib import Path

PAD = 0.55   # make.py leaves this much silence before and after each line


def chunks(say, width=74):
    out = []
    for s in re.split(r"(?<=[.?!:])\s+", say):
        cur = ""
        for w in s.split():
            if cur and len(cur) + 1 + len(w) > width:
                out.append(cur); cur = w
            else:
                cur = (cur + " " + w).strip()
        if out and len(cur) < 14 and len(out[-1]) + len(cur) < width + 14:
            out[-1] += " " + cur
        else:
            out.append(cur)
    return out


def srt(meta):
    f = lambda t: f"{int(t // 3600):02d}:{int(t // 60 % 60):02d}:{int(t % 60):02d},{int(round(t % 1 * 1000)) % 1000:03d}"
    rows, n = [], 0
    for s in meta["scenes"]:
        c = chunks(s["say"]); total = sum(len(x) + 6 for x in c); t = s["start"] + PAD; span = s["dur"] - 2 * PAD
        for x in c:
            d = span * (len(x) + 6) / total; n += 1; cut = x
            if len(x) > 42:
                m = min((i for i, ch in enumerate(x) if ch == " "), key=lambda i: abs(i - len(x) / 2)); cut = x[:m] + "\n" + x[m + 1:]
            rows.append(f"{n}\n{f(t)} --> {f(t + d - .04)}\n{cut}\n"); t += d
    return "\n".join(rows)


if __name__ == "__main__":
    d = Path(sys.argv[1]); (d / "captions.srt").write_text(srt(json.loads((d / "meta.json").read_text()))); print(d / "captions.srt")
