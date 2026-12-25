"""Render a Wise Words episode.

usage: python3 render.py episode.json out.mp4 [tall|wide]
  tall = 1080x1920 (TikTok / Instagram Reels), wide = 1920x1080 (regular YouTube video).
Marco and his studio fill the whole frame. No text on screen: no title, headline, captions or quote card.
"""
import os, sys, json, io, subprocess, random, math, re
import numpy as np, soundfile as sf, cairosvg, cv2
from PIL import Image

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import scene
import reel as reelmod

EP = json.load(open(sys.argv[1])); SEGMENTS = EP["segments"]


def _source_check(ep):
    """Sello (10 Dec 2026): never reveal who a quote is from. The `author` field stays in the JSON for
    the accuracy check and EPISODES.md, but no spoken line, title, description, caption or tag may name it."""
    texts = []
    for s in ep["segments"]:
        for l in s["lines"]:
            l = l["text"] if isinstance(l, dict) else l
            if s.get("quote") and s["quote"].strip(" .") in l: continue  # the quote line itself
            texts.append(("spoken line", l))
    for k in ("youtube_title", "description", "tiktok_caption"):
        if ep.get(k): texts.append((k, ep[k]))
    texts += [("tag", t) for t in ep.get("tags", [])]
    bad = []
    for s in ep["segments"]:
        a = re.sub(r"\(.*?\)", "", s.get("author") or "").strip()
        if not a or a.lower() in ("wise words", "marco reyes"): continue
        names = {a, a.split()[-1]}
        for where, txt in texts:
            for n in names:
                if len(n) > 2 and re.search(r"\b" + re.escape(n) + r"\b", txt):
                    bad.append(f'{where} names "{n}": {txt[:90]}')
    if bad:
        sys.exit("QUOTE SOURCE REVEALED (never say who said a quote):\n  " + "\n  ".join(dict.fromkeys(bad)))


_source_check(EP)
if os.environ.get("CHECK_ONLY"): sys.exit(0)
OUT = sys.argv[2]
FMT = sys.argv[3] if len(sys.argv) > 3 else "tall"
WORK = os.environ.get("WORK", "/tmp/wisewords_work"); os.makedirs(WORK, exist_ok=True)

W, H = (1080, 1920) if FMT == "tall" else (1920, 1080)
FPS, TOTAL = 30, 175.0
SHORT = EP.get("format") == "short"   # Sello, 25 Dec 2026: Shorts are one-quote stories of 35-50 s, tall only
if SHORT and FMT != "tall": sys.exit("SHORTS ARE TALL ONLY")


# ---------- timeline ----------
lines = json.load(open(os.path.join(WORK, "lines.json")))
speech = sum(l["dur"] for l in lines)
intro, outro, seg_gap = 1.2, 2.2, 2.0
n_within = sum(len(s["lines"]) - 1 for s in SEGMENTS)
if SHORT:
    intro, outro, seg_gap, gap = 0.15, 0.9, 0.55, 0.3      # the first word is spoken at once
    fixed = speech + intro + outro + seg_gap * (len(SEGMENTS) - 1)
    if fixed + gap * n_within > 50: sys.exit(f"SCRIPT TOO LONG: Shorts are 35-50 s; cut about {round(fixed + gap * n_within - 49)} seconds of speech")
    if fixed + 0.5 * n_within < 35: sys.exit(f"SCRIPT TOO SHORT: Shorts are 35-50 s; add about {round(36 - fixed - 0.5 * n_within)} seconds of speech")
    gap = max(gap, (35.0 - fixed) / max(1, n_within))
    TOTAL = round((fixed + gap * n_within) * FPS) / FPS
NFR = int(round(TOTAL * FPS))
if not SHORT: gap = (TOTAL - speech - intro - outro - seg_gap * (len(SEGMENTS) - 1)) / n_within
if not SHORT and gap < 0.35: sys.exit(f"SCRIPT TOO LONG: cut about {round((0.55 - gap) * n_within)} seconds of speech")
if not SHORT and gap > 1.35: sys.exit(f"SCRIPT TOO SHORT: add about {round((gap - 1.1) * n_within)} seconds of speech")
t = intro
for i, l in enumerate(lines):
    if i > 0:
        t += seg_gap if l["seg"] != lines[i - 1]["seg"] else gap
    l["start"] = t; t += l["dur"]; l["end"] = t
seg_start = {}
for l in lines:
    seg_start.setdefault(l["seg"], l["start"] - ((0.4 if SHORT else 0.6) if l["seg"] else intro))
seg_start[0] = 0.0
seg_starts = [seg_start[i] for i in range(len(SEGMENTS))]
seg_ends = seg_starts[1:] + [TOTAL]

def _w(x): return set(re.findall(r"[a-z']+", x.lower()))
qtime = {}
for si, s_ in enumerate(SEGMENTS):
    qw = _w(s_["quote"]); best = None
    for l in lines:
        if l["seg"] != si: continue
        ov = len(qw & _w(reelmod.text_of(s_["lines"][l["line"]]))) / max(1, len(qw))
        if ov >= 0.6 and (best is None or ov > best[0]): best = (ov, l["start"], l["dur"])
    qtime[si] = (best[1], best[2] * 0.9) if best else None

# ---------- audio ----------
SR = lines[0]["sr"]
audio = np.zeros(int(TOTAL * SR) + 1, dtype=np.float32)
for l in lines:
    a, _ = sf.read(l["path"], dtype="float32")
    s = int(l["start"] * SR); audio[s:s + len(a)] += a[: len(audio) - s]
voice = audio.copy()

def sting(at, notes, dur=1.6, vol=0.10):
    n = int(dur * SR); tt = np.arange(n) / SR
    env = np.exp(-tt * 3.0) * np.minimum(1, tt * 80)
    sig = sum(np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt) for f in notes)
    s = int(at * SR); audio[s:s + n] += (vol * env * sig / len(notes)).astype(np.float32)[: len(audio) - s]

if not SHORT: sting(0.0, [392.0, 493.9, 587.3], 2.0, 0.16)   # a Short opens on Marco's voice
for si in range(1, len(SEGMENTS)):
    sting(seg_start[si], [587.3, 784.0], 0.8, 0.05)
sting(TOTAL - 2.0, [293.7, 392.0, 493.9], 2.0, 0.14)
audio = np.clip(audio / max(1.0, np.abs(audio).max() / 0.95), -1, 1)
WAV = os.path.join(WORK, f"mix_{FMT}.wav"); sf.write(WAV, audio, SR)

hop = SR // FPS
rms = np.array([np.sqrt(np.mean(voice[i * hop:(i + 1) * hop] ** 2)) for i in range(NFR)])
ref = np.percentile(rms[rms > 0.005], 90) if (rms > 0.005).any() else 1
lvl = rms / ref

# ---------- scene reel (reel.py, default since 10 Dec 2026), 3D studio host (host.py) or the drawn studio ----------
import host as hostmod
STYLE = os.environ.get("STYLE", "scenes" if reelmod.config() else "studio")
REEL = reelmod.Reel(FMT, W, H, FPS, TOTAL, SEGMENTS, seg_starts, lines, WORK,
                    seed=int(re.sub(r"\D", "", os.path.basename(sys.argv[1])) or 0), shot=4.0 if SHORT else None) if STYLE == "scenes" else None
HOST = hostmod.config() if (REEL is None and os.environ.get("HOST", "1") != "0") else None
if REEL is not None:
    json.dump(REEL.shots, open(os.path.join(WORK, f"shots_{FMT}.json"), "w"), indent=1)
if HOST:
    qwin = [(q[0] - 0.4, q[0] + q[1] / 0.9 + 0.6) for si, q in qtime.items() if q and 0 < si < len(SEGMENTS) - 1]
    if HOST.get("lips") and os.environ.get("LIPS", "1") != "0":
        # lip-synced Marco: keyframe + mouth shapes driven by the voice (host.Lips); the loops' mouths ignored the voice
        BGW, BGH = int(round(W * hostmod.OVERSIZE / 2) * 2), int(round(H * hostmod.OVERSIZE / 2) * 2)
        FACE = HOST["face"][FMT]
        LIPS = hostmod.Lips(FMT, BGW, BGH, voice, SR, FPS, NFR, WORK); bgcap = None
        json.dump(LIPS.track, open(os.path.join(WORK, f"lips_{FMT}.json"), "w"))   # for qc_lips.py
    else:
        LIPS = None
        bg_path, BGW, BGH, FACE = hostmod.build_bg(FMT, W, H, FPS, TOTAL, qwin, WORK)
        bgcap = cv2.VideoCapture(bg_path)

def host_frame(fi, si, tt):
    """Background frame fi with the camera: wide shots drift slowly, odd chapters push in on Marco's face."""
    if LIPS is not None:
        f, ok = LIPS.frame(fi), True
    else:
        if PREV: bgcap.set(cv2.CAP_PROP_POS_FRAMES, fi)
        ok, f = bgcap.read()
    if not ok: f = host_frame.last
    host_frame.last = f
    p = (tt - seg_starts[si]) / max(1.0, seg_ends[si] - seg_starts[si])
    close = si % 2 == 1 and si < len(SEGMENTS) - 1
    z = min(hostmod.OVERSIZE, (1.15 + 0.05 * p) if close else (1.0 + 0.045 * p))
    cw, ch = BGW / z, BGH / z
    if close: cx, cy = FACE[0] * BGW, FACE[1] * BGH + ch * 0.12
    else: cx, cy = BGW / 2 + 0.01 * BGW * math.sin(tt / 7), BGH / 2
    cx = min(max(cx, cw / 2), BGW - cw / 2); cy = min(max(cy, ch / 2), BGH - ch / 2)
    x0, y0 = int(cx - cw / 2), int(cy - ch / 2)
    crop = f[y0:y0 + int(ch), x0:x0 + int(cw)]
    return Image.fromarray(cv2.cvtColor(cv2.resize(crop, (W, H), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2RGB))

# ---------- studio layers ----------
VW, VH = scene.VB
RS = W / VW if FMT == "wide" else H / VH          # px per scene unit at zoom 1
ZMAX = 1.3
SC = RS * ZMAX                                     # layers are drawn sharp enough for the closest shot
def svg_png(s):
    png = cairosvg.svg2png(bytestring=s.encode(), output_width=round(VW * SC), output_height=round(VH * SC))
    return Image.open(io.BytesIO(png)).convert("RGBA")
static = svg_png(scene.bg())
for layer in (scene.body(), scene.desk()):
    static.alpha_composite(svg_png(layer))
static = np.asarray(static.convert("RGB"))
hx0, hy0, hx1, hy1 = scene.HEAD_BOX
pad = 20
hbox = tuple(round(v * SC) for v in (hx0 - pad, hy0 - pad, hx1 + pad, hy1 + pad))
pivot = (round((scene.HEAD_PIVOT[0] - hx0 + pad) * SC), round((scene.HEAD_PIVOT[1] - hy0 + pad) * SC))
heads = {(m, e): svg_png(scene.head(m, e)).crop(hbox) for m in range(3) for e in range(2)}
hands = []
for mode in range(2):
    im = svg_png(scene.hands(mode)); bb = im.getbbox()
    hands.append((im.crop(bb), bb[:2]))
rot_cache = {}
def head_img(m, e, ang):
    k = (m, e, ang)
    if k not in rot_cache:
        rot_cache[k] = heads[(m, e)].rotate(ang, resample=Image.BICUBIC, center=pivot)
    return rot_cache[k]

# ---------- camera: alternating wide and close shots ----------
def view(si, tt):
    p = (tt - seg_starts[si]) / max(1.0, seg_ends[si] - seg_starts[si])
    close = si % 2 == 1 and si < len(SEGMENTS) - 1
    if FMT == "wide":
        z = (1.22 + 0.06 * p) if close else (1.0 + 0.045 * p)
        vw, vh = VW / z, VH / z
        cx = 600 + 0.14 * vw if close else 800 + 18 * math.sin(tt / 7)
        cy = 400 if close else 450
    else:
        z = (1.14 + 0.05 * p) if close else (1.0 + 0.045 * p)
        vh = VH / z; vw = vh * W / H
        cx = 600 + 10 * math.sin(tt / 7)
        cy = 420 if close else 450
    cx = min(max(cx, vw / 2), VW - vw / 2); cy = min(max(cy, vh / 2), VH - vh / 2)
    return cx - vw / 2, cy - vh / 2, vw, vh

# ---------- overlay: a soft vignette only, no text on screen ----------
yy = np.linspace(0, 1, H)[:, None]; xx = np.linspace(0, 1, W)[None, :]
vig = np.clip((np.sqrt(((xx - 0.5) / 0.75) ** 2 + ((yy - 0.47) / 0.75) ** 2) - 0.55) / 0.45, 0, 1) * 0.45
shade = np.zeros((H, W, 4), np.uint8); shade[..., 0:3] = (8, 10, 18); shade[..., 3] = (vig * 255).astype(np.uint8)
overlay = Image.fromarray(shade, "RGBA")

# ---------- frames ----------
PREV = [float(x) for x in os.environ.get("PREVIEW", "").split(",") if x]
ff = None if PREV else subprocess.Popen(
    ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
     "-i", "-", "-i", WAV, "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
     # the scene reel is real footage: cap the bitrate so each file stays under ~40 MB (media branch, Metricool)
     *(["-maxrate", "1700k", "-bufsize", "3400k"] if REEL is not None else []), "-pix_fmt", "yuv420p",
     "-c:a", "aac", "-b:a", "192k", "-t", str(TOTAL), "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
random.seed(3); blinks = set()
tb = 1.5
while tb < TOTAL:
    f0 = int(tb * FPS); blinks.update(range(f0, f0 + 4)); tb += random.uniform(2.8, 5.5)
mouth_prev = 0
for fi in (sorted(int(x * FPS) for x in PREV) if PREV else range(NFR)):
    tt = fi / FPS
    si = max(i for i, s in enumerate(seg_starts) if s <= tt)
    local = tt - seg_starts[si]
    lv = lvl[fi]
    m = 2 if lv > 0.55 else 1 if lv > 0.18 else 0
    if m == 2 and mouth_prev == 2 and fi % 3 == 0: m = 1
    mouth_prev = m
    qt = qtime.get(si)
    pointing = qt is not None and 0 < si < len(SEGMENTS) - 1 and qt[0] - 0.2 <= tt <= qt[0] + qt[1] / 0.9 + 0.6
    if REEL is not None:
        fr = REEL.frame(tt)
    elif HOST:
        fr = host_frame(fi, si, tt)
    else:
      # studio crop for this camera position, with Marco's head and hands
      left, top_, vw, vh = view(si, tt)
      box = (round(left * SC), round(top_ * SC), round((left + vw) * SC), round((top_ + vh) * SC))
      fr = Image.fromarray(static[box[1]:box[3], box[0]:box[2]])
      ang = round((1.4 * math.sin(tt * 2 * math.pi / 6.0) + (0.9 * math.sin(tt * 5.1) if lv > 0.18 else 0)) * 4) / 4
      hi = head_img(m, 1 if fi in blinks else 0, ang)
      bob = round(2.5 * SC * math.sin(tt * 2 * math.pi / 4.2))
      fr.paste(hi, (hbox[0] - box[0], hbox[1] - box[1] + bob), hi)
      him, hxy = hands[1 if pointing else 0]
      fr.paste(him, (hxy[0] - box[0], hxy[1] - box[1]), him)
      fr = Image.fromarray(cv2.resize(np.asarray(fr), (W, H), interpolation=cv2.INTER_LINEAR))
    fr.paste(overlay, (0, 0), overlay)
    if PREV: fr.save(os.path.join(WORK, f"{FMT}_{fi}.png")); continue
    ff.stdin.write(fr.tobytes())
    if fi % 750 == 0: print(FMT, "frame", fi, flush=True)
if ff: ff.stdin.close(); ff.wait()
print("done", OUT)
