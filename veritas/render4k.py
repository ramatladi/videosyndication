"""Render a Veritas Recruitment Agency job video in 4K, with the job's key facts animated on screen.

usage: python3 veritas/render4k.py veritas/jobs/vraNNN.json out.mp4
       STILLS="4,12.5,30" python3 veritas/render4k.py job.json out.mp4   -> only writes $WORK/still_<t>.jpg (QA)
"short" = 2160x3840, "video" = 3840x2160, 25 fps, H.264 High yuv420p, AAC 48 kHz.

Sello, 13 Dec 2026: Veritas shows the job's key content on screen (role, employer logo, place, pay, and each
scene's short points from scenes[].bullets) and every upload looks and sounds different. The look is picked per job
from its id, so consecutive uploads never share a palette or background, and the rest varies by a per-job seed:
  palette (10) . animated background (6: orbs, network, grid, waves, stripes, bokeh) . layout (3 video / 2 Short)
  . card style (4) . point markers (4) . entrance motion (4) . font pairing (5) . voice meter (3) . progress (3)
  . intro motion (3) . music key, chord progression, tempo, pluck pattern and timbre.
A job file may pin any of these with "style": {"palette": "...", "motif": "...", ...}. The chosen style is
written to $WORK/style.json and printed, so the ledger can record it.
The channel's official logo (veritas/assets/channel_logo.jpg) opens and closes each item and sits small in a
corner in between; the employer is shown by its official logo (veritas/logos/). Everything stays inside the safe
area: Shorts clear of the top 8%, right 15% and bottom 20%; videos clear of the bottom 12%. No captions: the
screen shows short facts, never the narration word for word. Needs $WORK/lines.json from tts.py.
"""
import os, sys, json, math, re, random, hashlib, subprocess
import numpy as np, soundfile as sf, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logotile import logo_tile

cv2.setNumThreads(2)
D = os.path.dirname(os.path.abspath(__file__))
FD = os.path.join(D, "fonts")
JOB = json.load(open(sys.argv[1])); OUT = sys.argv[2]
SCENES, J = JOB["scenes"], JOB["job"]
SHORT = JOB["format"] == "short"
W, H = (2160, 3840) if SHORT else (3840, 2160)
FPS = 25
WORK = os.environ.get("WORK", "/tmp/veritas_work")
STILLS = [float(x) for x in os.environ.get("STILLS", "").split(",") if x.strip()]
SAFE = (0, int(H * 0.08), int(W * 0.85), int(H * 0.80)) if SHORT else (0, 0, W, int(H * 0.88))

# =====================================================================================================
# style: chosen per job
# =====================================================================================================
NUM = int(re.sub(r"\D", "", JOB["id"]) or 0)
SEED = int(hashlib.sha1(JOB["id"].encode()).hexdigest(), 16) % (2 ** 32)
R = random.Random(SEED)

def P(name, bg1, bg2, acc, acc2, text, muted, dark=True):
    return dict(name=name, bg1=bg1, bg2=bg2, acc=acc, acc2=acc2, text=text, muted=muted, dark=dark)
PALETTES = [
    P("midnight-gold", (11, 26, 47), (24, 50, 88), (212, 175, 55), (120, 196, 255), (246, 244, 238), (168, 182, 204)),
    P("deep-teal", (5, 34, 40), (10, 74, 82), (94, 234, 212), (255, 209, 102), (240, 250, 248), (150, 196, 196)),
    P("paper-ink", (244, 240, 230), (224, 216, 198), (196, 64, 38), (31, 78, 121), (24, 28, 36), (92, 96, 104), False),
    P("plum-amber", (34, 14, 50), (74, 30, 96), (255, 176, 92), (240, 128, 206), (250, 242, 252), (196, 170, 210)),
    P("graphite-coral", (20, 22, 27), (46, 50, 60), (255, 112, 96), (104, 200, 250), (244, 244, 246), (160, 166, 178)),
    P("forest-lime", (8, 34, 24), (20, 66, 46), (190, 242, 100), (250, 214, 110), (240, 248, 240), (160, 196, 172)),
    P("indigo-cyan", (18, 18, 58), (40, 40, 116), (96, 222, 255), (255, 136, 200), (242, 242, 255), (170, 170, 214)),
    P("sky-navy", (226, 238, 250), (196, 218, 242), (12, 62, 140), (232, 120, 40), (14, 28, 52), (70, 90, 120), False),
    P("oxblood-cream", (46, 12, 18), (88, 24, 36), (246, 222, 176), (255, 150, 92), (252, 244, 236), (210, 170, 170)),
    P("ocean-sun", (6, 30, 62), (12, 62, 112), (255, 198, 72), (110, 250, 200), (240, 246, 255), (150, 180, 214)),
]
MOTIFS = ["orbs", "network", "grid", "waves", "stripes", "bokeh"]
FONTS = [  # (heading, body, body-strong)
    ("SpaceGrotesk-Bold", "IBMPlexSans-Medium", "IBMPlexSans-SemiBold"),
    ("SourceSerif4-Bold", "IBMPlexSans-Regular", "IBMPlexSans-SemiBold"),
    ("IBMPlexSansCondensed-Bold", "IBMPlexSans-Medium", "IBMPlexSans-Bold"),
    ("IBMPlexSerif-Bold", "IBMPlexSans-Medium", "IBMPlexSans-SemiBold"),
    ("IBMPlexSans-Bold", "IBMPlexSans-Regular", "IBMPlexSans-SemiBold"),
]
PROGRESSIONS = {  # semitone roots and chord quality over C
    "I-vi-IV-V": [(0, "M7"), (9, "m7"), (5, "M7"), (7, "7")],
    "vi-IV-I-V": [(9, "m7"), (5, "M7"), (0, "M7"), (7, "sus")],
    "I-V-vi-IV": [(0, "add9"), (7, "M"), (9, "m7"), (5, "M7")],
    "ii-V-I-vi": [(2, "m7"), (7, "7"), (0, "M7"), (9, "m7")],
    "I-iii-IV-iv": [(0, "M7"), (4, "m7"), (5, "M7"), (5, "m6")],
    "IV-I-V-vi": [(5, "M7"), (0, "add9"), (7, "sus"), (9, "m7")],
}

pin = JOB.get("style", {})
def pick(key, options, default):
    v = pin.get(key)
    return v if v in options else default
pal_names = [p["name"] for p in PALETTES]
STYLE = {
    "palette": pick("palette", pal_names, pal_names[(NUM * 7) % len(PALETTES)]),
    "motif": pick("motif", MOTIFS, MOTIFS[(NUM * 5 + 2) % len(MOTIFS)]),
    "layout": pick("layout", ["left", "center"] if SHORT else ["split-left", "split-right", "header"],
                   R.choice(["left", "center"] if SHORT else ["split-left", "split-right", "header"])),
    "card": pick("card", ["glass", "solid", "outline", "bare"], R.choice(["glass", "solid", "outline", "bare"])),
    "marker": pick("marker", ["number", "dot", "check", "bar"], R.choice(["number", "dot", "check", "bar"])),
    "enter": pick("enter", ["rise", "slide", "pop", "wipe"], R.choice(["rise", "slide", "pop", "wipe"])),
    "fonts": pick("fonts", list(range(len(FONTS))), R.randrange(len(FONTS))),
    "meter": pick("meter", ["bars", "wave", "dots"], R.choice(["bars", "wave", "dots"])),
    "progress": pick("progress", ["segments", "line", "dots"], R.choice(["segments", "line", "dots"])),
    "intro": pick("intro", ["zoom", "rise", "ring"], R.choice(["zoom", "rise", "ring"])),
    "mark": pick("mark", ["tl", "tr"], "tl" if SHORT else R.choice(["tl", "tr"])),
    "key": pin.get("key", R.randint(-5, 6)),
    "progression": pick("progression", list(PROGRESSIONS), R.choice(list(PROGRESSIONS))),
    "bar_seconds": pin.get("bar_seconds", round(R.uniform(3.2, 4.8), 2)),
    "pluck": pick("pluck", ["none", "eighths", "offbeat", "arp-up", "arp-down"], R.choice(["eighths", "offbeat", "arp-up", "arp-down", "none"])),
    "tint": round(R.uniform(-0.12, 0.12), 3),   # small hue-free brightness tint of the background
    "angle": R.randint(0, 359),                  # gradient direction
}
PAL = next(p for p in PALETTES if p["name"] == STYLE["palette"])
DARK = PAL["dark"]
ACC, ACC2, TXT, MUT = PAL["acc"], PAL["acc2"], PAL["text"], PAL["muted"]
HEADF, BODYF, STRONGF = FONTS[STYLE["fonts"]]
os.makedirs(WORK, exist_ok=True)
json.dump(STYLE, open(os.path.join(WORK, "style.json"), "w"), indent=1)
print("style", json.dumps(STYLE))

# =====================================================================================================
# timeline from the voice
# =====================================================================================================
lines = json.load(open(os.path.join(WORK, "lines.json")))
IDENT_IN = 2.8 + 0.4 * R.random()
IDENT_OUT = 3.2
LINE_GAP, SCENE_GAP = 0.28, 0.65
t = IDENT_IN
for i, l in enumerate(lines):
    if i: t += SCENE_GAP if l["scene"] != lines[i - 1]["scene"] else LINE_GAP
    l["start"], l["end"] = t, t + l["dur"]; t += l["dur"]
SPEECH_END = t
OUT_START = SPEECH_END + 0.8
TOTAL = OUT_START + IDENT_OUT
LIMIT = 179.0 if SHORT else 300.0
if TOTAL > LIMIT - 1: sys.exit(f"SCRIPT TOO LONG: {TOTAL:.1f}s (limit {LIMIT:.0f}s)")
NFR = int(math.ceil(TOTAL * FPS))
NS = len(SCENES)
scene_start = {}
for l in lines: scene_start.setdefault(l["scene"], l["start"])
SCENE_T = [scene_start.get(s, IDENT_IN) for s in range(NS)] + [OUT_START]

def scene_at(t):
    si = 0
    for s in range(NS):
        if t >= SCENE_T[s] - 0.3: si = s
    return si

# =====================================================================================================
# audio: voice over a per-job pad + pluck, ducked and mastered, 48 kHz
# =====================================================================================================
sr = lines[0]["sr"]; N = int(TOTAL * sr) + sr
voice = np.zeros(N, np.float32)
for l in lines:
    a, _ = sf.read(l["path"], dtype="float32"); s = int(l["start"] * sr); voice[s:s + len(a)] += a[: N - s]
tt = np.arange(N) / sr
QUAL = {"M": (0, 4, 7), "M7": (0, 4, 7, 11), "m7": (0, 3, 7, 10), "7": (0, 4, 7, 10), "sus": (0, 5, 7, 10),
        "add9": (0, 4, 7, 14), "m6": (0, 3, 7, 9)}
ROOT = 261.63 * 2 ** (STYLE["key"] / 12)
if ROOT > 300: ROOT /= 2
prog = PROGRESSIONS[STYLE["progression"]]
bar = float(STYLE["bar_seconds"])
bright = 0.15 + 0.35 * R.random()
pad = np.zeros(N, np.float32); pl = np.zeros(N, np.float32)
nb = int(TOTAL / bar) + 2
for ci in range(nb):
    s0 = int(ci * bar * sr)
    if s0 >= N: break
    s1 = min(N, int((ci + 1) * bar * sr + 0.6 * sr))
    seg = tt[s0:s1] - ci * bar
    env = np.minimum(1, seg / 0.9) * np.minimum(1, np.maximum(0, (bar + 0.6 - seg) / 1.3))
    r_, q_ = prog[ci % len(prog)]
    freqs = [ROOT * 2 ** ((r_ + iv) / 12) for iv in QUAL[q_]]
    tone = np.zeros_like(seg)
    for f in freqs:
        tone += np.sin(2 * np.pi * f * seg) * 0.5 + np.sin(2 * np.pi * f * 0.5 * seg) * 0.22 + np.sin(2 * np.pi * f * 2 * seg) * bright * 0.12
    pad[s0:s1] += (tone * env).astype(np.float32)
    if STYLE["pluck"] != "none":
        steps = 8
        notes = sorted(freqs) * 2
        for k in range(steps):
            if STYLE["pluck"] == "offbeat" and k % 2 == 0: continue
            if STYLE["pluck"] == "eighths" and k % 4 == 3: continue
            idx = k % len(freqs)
            f = (sorted(freqs) if STYLE["pluck"] != "arp-down" else sorted(freqs)[::-1])[idx] * 2
            p0 = s0 + int(k * bar / steps * sr); p1 = min(N, p0 + int(0.9 * sr))
            if p0 >= N: break
            st = tt[p0:p1] - tt[p0]
            pl[p0:p1] += (np.sin(2 * np.pi * f * st) * np.exp(-st * 6) + 0.3 * np.sin(4 * np.pi * f * st) * np.exp(-st * 10)).astype(np.float32)
pad = np.convolve(pad, np.ones(32) / 32, mode="same").astype(np.float32)
speaking = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(int(0.25 * sr)) / int(0.25 * sr), mode="same")
duck = 1 - 0.6 * np.clip(speaking * 3, 0, 1)
fade = np.minimum(1, tt / 1.0) * np.minimum(1, np.maximum(0, (TOTAL - tt) / 1.5))
pad *= (0.05 / (np.abs(pad).max() + 1e-9)) * duck * fade
pl *= (0.022 / (np.abs(pl).max() + 1e-9)) * duck * fade
mix = voice + pad + pl
try:
    import pyloudnorm as pyln
    gain = 10 ** ((-15.0 - pyln.Meter(sr).integrated_loudness(mix)) / 20)
    mix = mix * min(gain, 0.95 / (np.abs(mix).max() + 1e-9))
except Exception:
    mix *= 0.89 / (np.abs(mix).max() + 1e-9)
mix = np.clip(mix, -0.98, 0.98).astype(np.float32)[: int(TOTAL * sr)]
WAV = os.path.join(WORK, "mix.wav"); sf.write(WAV, mix, sr)
hop = sr / FPS
lvl = np.array([np.sqrt(np.mean(voice[int(i * hop): int((i + 1) * hop)] ** 2) + 1e-12) for i in range(NFR + 1)])
lvl = np.clip(lvl / (np.percentile(lvl[lvl > 1e-4], 95) if (lvl > 1e-4).any() else 1), 0, 1.2)
lvl = np.convolve(lvl, np.ones(3) / 3, mode="same")

# =====================================================================================================
# background: gradient + animated motif, drawn at quarter size, scaled up
# =====================================================================================================
QW, QH = W // 4, H // 4
yy, xx = np.mgrid[0:QH, 0:QW].astype(np.float32)
ang = math.radians(STYLE["angle"])
g = ((xx / QW - 0.5) * math.cos(ang) + (yy / QH - 0.5) * math.sin(ang)) + 0.5
g = np.clip(g, 0, 1)
BASE = np.zeros((QH, QW, 3), np.float32)
for c in range(3): BASE[..., c] = PAL["bg1"][c] + (PAL["bg2"][c] - PAL["bg1"][c]) * g
vig = 1 - 0.28 * (((xx / QW - 0.5) ** 2 + (yy / QH - 0.5) ** 2) * 2)
BASE *= (vig * (1 + STYLE["tint"]))[..., None] if DARK else (1 - 0.35 * (1 - vig))[..., None]
PHOTO_SRC = J.get("photo")
if PHOTO_SRC:   # optional city photo (veritas/photos/, freely licensed, credited in the description): a soft, tinted backdrop
    src = PHOTO_SRC if os.path.isabs(PHOTO_SRC) else os.path.join(os.path.dirname(D), PHOTO_SRC)
    ph = cv2.imread(src)
    if ph is None: print("photo not found, rendering without it:", src)
    else:
        ph = cv2.cvtColor(ph, cv2.COLOR_BGR2RGB); k = max(QW / ph.shape[1], QH / ph.shape[0])
        ph = cv2.resize(ph, (int(ph.shape[1] * k) + 1, int(ph.shape[0] * k) + 1), interpolation=cv2.INTER_AREA)
        oy, ox = (ph.shape[0] - QH) // 2, (ph.shape[1] - QW) // 2
        ph = cv2.GaussianBlur(ph[oy:oy + QH, ox:ox + QW].astype(np.float32), (0, 0), 1.5)
        lum = ph.mean(2, keepdims=True)
        BASE = BASE * 0.62 + (BASE * (lum / 255) * (1.1 if DARK else 0.6) + (0 if DARK else 255 * 0.4)) * 0.38
BASE = np.clip(BASE, 0, 255).astype(np.uint8)
del xx, yy, g, vig
MR = random.Random(SEED + 1)
MSTR = 1.0 if DARK else 0.55   # motifs are quieter on light palettes
ACCf = np.array(ACC, np.float32); ACC2f = np.array(ACC2, np.float32)

def blob(size):
    a = np.linspace(-1, 1, size, dtype=np.float32); d = a[None, :] ** 2 + a[:, None] ** 2
    return np.exp(-d * 3.2)
if STYLE["motif"] == "orbs":
    ORBS = [(MR.uniform(0.1, 0.9), MR.uniform(0.1, 0.9), MR.uniform(0.25, 0.45), MR.uniform(0.03, 0.08), MR.uniform(0.03, 0.07), MR.random() * 6.28, i % 2) for i in range(5)]
    ORB_SPR = {}
    for o in ORBS:
        sz = int(o[2] * max(QW, QH)) // 2 * 2; ORB_SPR[sz] = blob(sz)
if STYLE["motif"] == "network":
    NODES = np.array([[MR.random() * QW, MR.random() * QH, MR.uniform(-1, 1) * 6, MR.uniform(-1, 1) * 6] for _ in range(42)], np.float32)
if STYLE["motif"] == "bokeh":
    BOK = [(MR.random(), MR.random(), MR.uniform(8, 38) * QW / 960, MR.uniform(0.01, 0.035), MR.random(), MR.choice([0, 1])) for _ in range(34)]
if STYLE["motif"] == "stripes":
    STR_W = MR.uniform(0.05, 0.11) * max(QW, QH); STR_SP = MR.uniform(6, 14); STR_A = MR.choice([1, -1])
if STYLE["motif"] == "waves":
    WV = [(MR.uniform(0.15, 0.95), MR.uniform(1.0, 2.6), MR.uniform(0.02, 0.07), MR.uniform(0.15, 0.5), MR.random() * 6.28) for _ in range(9)]

def overlay(img, ov, a):
    cv2.addWeighted(ov, a, img, 1 - a, 0, img)

def motif(t):
    img = BASE.copy(); m = STYLE["motif"]
    if m == "orbs":
        f = img.astype(np.float32)
        for (cx, cy, r, sx, sy, ph, which) in ORBS:
            sz = int(r * max(QW, QH)) // 2 * 2; b = ORB_SPR[sz]
            x = int((cx + 0.18 * math.sin(t * sx * 6.28 / 3 + ph)) * QW) - sz // 2
            y = int((cy + 0.18 * math.cos(t * sy * 6.28 / 3 + ph)) * QH) - sz // 2
            x0, y0, x1, y1 = max(0, x), max(0, y), min(QW, x + sz), min(QH, y + sz)
            if x1 <= x0 or y1 <= y0: continue
            col = (ACCf if which == 0 else ACC2f) * (0.22 * MSTR)
            if not DARK: col = (col - 255 * 0.22 * MSTR) * 0.6
            f[y0:y1, x0:x1] += b[y0 - y:y1 - y, x0 - x:x1 - x, None] * col
        img = np.clip(f, 0, 255).astype(np.uint8)
    elif m == "network":
        pts = NODES[:, :2] + NODES[:, 2:] * t
        pts[:, 0] %= QW; pts[:, 1] %= QH
        ov = img.copy(); lim = 0.2 * max(QW, QH)
        for i in range(len(pts)):
            d = np.hypot(*(pts[i + 1:] - pts[i]).T)
            for j in np.nonzero(d < lim)[0]:
                cv2.line(ov, tuple(int(v) for v in pts[i]), tuple(int(v) for v in pts[i + 1 + j]), ACC, 1, cv2.LINE_AA)
        for p in pts: cv2.circle(ov, (int(p[0]), int(p[1])), 3, ACC2, -1, cv2.LINE_AA)
        overlay(img, ov, 0.30 * MSTR)
    elif m == "grid":
        ov = img.copy(); hz = int(QH * (0.48 if not SHORT else 0.55)); cx = QW // 2
        for k in range(-14, 15):
            cv2.line(ov, (cx + k * QW // 40, hz), (cx + k * QW // 3, QH), ACC, 1, cv2.LINE_AA)
        off = (t * 0.25) % 1.0
        for k in range(12):
            z = (k + off) / 12; y = int(hz + (QH - hz) * z ** 2.2)
            cv2.line(ov, (0, y), (QW, y), ACC, 1, cv2.LINE_AA)
        top = ov.copy(); cv2.rectangle(top, (0, 0), (QW, hz), (0, 0, 0), -1)
        overlay(img, ov, 0.28 * MSTR)
        for k in range(26):   # stars / dots above the horizon
            x = int((k * 97.3 + t * 3) % QW); y = int((k * 53.7) % max(1, hz - 4))
            cv2.circle(img, (x, y), 1, ACC2, -1, cv2.LINE_AA)
    elif m == "waves":
        ov = img.copy(); xs = np.arange(0, QW + 8, 8, dtype=np.float32)
        for k, (yb, fr, amp, sp, ph) in enumerate(WV):
            ys = QH * yb + QH * amp * np.sin(xs / QW * 6.28 * fr + t * sp + ph) + QH * amp * 0.4 * np.sin(xs / QW * 13 + t * sp * 1.7)
            pts = np.stack([xs, ys], 1).astype(np.int32)
            cv2.polylines(ov, [pts], False, ACC if k % 3 else ACC2, 2 if k % 2 else 1, cv2.LINE_AA)
        overlay(img, ov, 0.34 * MSTR)
    elif m == "stripes":
        ov = img.copy(); L = QW + QH; off = (t * STR_SP) % (STR_W * 2)
        k = -2
        while k * STR_W * 2 < L * 1.2:
            x = int(k * STR_W * 2 + off) - QH
            poly = np.array([[x, 0], [x + STR_W, 0], [x + STR_W + QH * STR_A, QH], [x + QH * STR_A, QH]], np.int32)
            cv2.fillPoly(ov, [poly], ACC, cv2.LINE_AA); k += 1
        overlay(img, ov, 0.07 * MSTR)
    elif m == "bokeh":
        ov = img.copy()
        for (bx, by, r, sp, ph, which) in BOK:
            y = ((by - t * sp) % 1.2 - 0.1) * QH; x = (bx + 0.03 * math.sin(t * 0.4 + ph * 6)) * QW
            cv2.circle(ov, (int(x), int(y)), int(r), ACC if which else ACC2, -1, cv2.LINE_AA)
        ov = cv2.GaussianBlur(ov, (0, 0), 2.2)
        overlay(img, ov, 0.20 * MSTR)
    return img

def background(t):
    return cv2.resize(motif(t), (W, H), interpolation=cv2.INTER_LINEAR)

# =====================================================================================================
# sprites (RGBA numpy, straight alpha) and blitting
# =====================================================================================================
_fonts = {}
def font(name, size):
    k = (name, int(size))
    if k not in _fonts: _fonts[k] = ImageFont.truetype(os.path.join(FD, name + ".ttf"), int(size))
    return _fonts[k]

def to_np(im):
    a = np.asarray(im.convert("RGBA")).copy()
    ys, xs = np.nonzero(a[..., 3] > 0)
    return a

def wrap(text, f, maxw):
    words, out, cur = text.split(), [], ""
    for w_ in words:
        tryl = (cur + " " + w_).strip()
        if f.getlength(tryl) <= maxw or not cur: cur = tryl
        else: out.append(cur); cur = w_
    if cur: out.append(cur)
    return out

def text_sprite(text, fname, size, color, maxw, maxlines=2, minsize=None, spacing=1.18, align="left", track=0):
    minsize = minsize or int(size * 0.62)
    s = size
    while True:
        f = font(fname, s); ls = wrap(text, f, maxw)
        if (len(ls) <= maxlines and all(f.getlength(l) <= maxw for l in ls)) or s <= minsize: break
        s = int(s * 0.94)
    if len(ls) > maxlines:   # still too long: keep maxlines and end with an ellipsis
        ls = ls[:maxlines]; ls[-1] = ls[-1].rstrip(",.;") + "…"
    asc, desc = f.getmetrics(); lh = int((asc + desc) * spacing)
    wmax = int(max(f.getlength(l) for l in ls)) + 8 + track * max(len(l) for l in ls)
    im = Image.new("RGBA", (max(1, wmax), lh * (len(ls) - 1) + asc + desc + 6), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(ls):
        lw = f.getlength(l) + track * len(l)
        x = 0 if align == "left" else (wmax - lw) / 2
        if track:
            for ch in l: d.text((x, i * lh), ch, font=f, fill=color + (255,)); x += f.getlength(ch) + track
        else: d.text((x, i * lh), l, font=f, fill=color + (255,))
    return to_np(im)

def rrect(w, h, r, fill=None, outline=None, width=0, scale=2):
    im = Image.new("RGBA", (w * scale, h * scale), (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * scale - 1, h * scale - 1), radius=r * scale, fill=fill, outline=outline, width=width * scale)
    return im.resize((w, h), Image.LANCZOS)

def shadow(w, h, r, blur, alpha=120, off=24):
    im = Image.new("RGBA", (w + 4 * blur, h + 4 * blur), (0, 0, 0, 0))
    m = Image.new("L", im.size, 0); ImageDraw.Draw(m).rounded_rectangle((2 * blur, 2 * blur + off, 2 * blur + w, 2 * blur + h + off), radius=r, fill=alpha)
    im.putalpha(m.filter(ImageFilter.GaussianBlur(blur)))
    return to_np(im), 2 * blur

def blit(dst, spr, x, y, a=1.0):
    x, y = int(round(x)), int(round(y))
    h, w = spr.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(dst.shape[1], x + w), min(dst.shape[0], y + h)
    if x1 <= x0 or y1 <= y0 or a <= 0.004: return
    s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
    al = s[..., 3:4].astype(np.uint16)
    if a < 0.996: al = (al * int(a * 256)) >> 8
    d = dst[y0:y1, x0:x1]
    d[:] = ((s[..., :3].astype(np.uint16) * al + d.astype(np.uint16) * (255 - al)) // 255).astype(np.uint8)

def clamp(x): return max(0.0, min(1.0, x))
def ease(x): x = clamp(x); return 1 - (1 - x) ** 3
def ease_back(x):
    x = clamp(x); c = 1.5; return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2

ENTER = STYLE["enter"]
SIDE = 1 if STYLE["layout"] in ("split-right",) else -1
def place(dst, spr, x, y, t, t_in, t_out=None, dist=None, kind=None, dur=0.5):
    """Draw spr entering at t_in (and leaving at t_out) with this job's entrance motion."""
    kind = kind or ENTER; dist = dist if dist is not None else (110 if not SHORT else 100)
    if t < t_in: return
    p = clamp((t - t_in) / dur); e = ease(p); a = e
    dx = dy = 0.0
    if t_out is not None and t > t_out:
        q = ease((t - t_out) / 0.35); a *= 1 - q; dy -= q * dist * 0.4
        if a <= 0.004: return
    if p < 1:
        if kind == "rise": dy += (1 - e) * dist
        elif kind == "slide": dx += (1 - e) * dist * 1.6 * SIDE
        elif kind == "pop":
            s = 0.86 + 0.14 * ease_back(p)
            h, w = spr.shape[:2]; nw, nh = max(1, int(w * s)), max(1, int(h * s))
            spr2 = cv2.resize(spr, (nw, nh), interpolation=cv2.INTER_LINEAR)
            blit(dst, spr2, x + (w - nw) / 2 + dx, y + (h - nh) / 2 + dy, a); return
        elif kind == "wipe":
            w = spr.shape[1]; cw = max(1, int(w * e))
            blit(dst, spr[:, :cw], x + dx, y + dy, min(1, a * 1.6)); return
    blit(dst, spr, x + dx, y + dy, a)

# =====================================================================================================
# channel logo (ident and corner mark)
# =====================================================================================================
AV = Image.open(os.path.join(D, "assets", "channel_logo.jpg")).convert("RGB")
def avatar(size, ring=None):
    im = AV.resize((size, size), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS))
    pad = max(20, size // 10)
    out = Image.new("RGBA", (size + 2 * pad, size + 2 * pad), (0, 0, 0, 0))
    sm = Image.new("L", out.size, 0); ImageDraw.Draw(sm).ellipse((pad, pad + pad // 3, pad + size, pad + size + pad // 3), fill=140)
    out.putalpha(sm.filter(ImageFilter.GaussianBlur(pad / 2)))
    out.alpha_composite(im, (pad, pad))
    if ring: ImageDraw.Draw(out).ellipse((pad - 8, pad - 8, pad + size + 8, pad + size + 8), outline=ring + (255,), width=max(4, size // 120))
    return to_np(out)
IDENT = avatar(1100 if SHORT else 1000)
MARK = avatar(210 if SHORT else 200, ring=ACC)
CX, CY = (SAFE[0] + SAFE[2]) // 2, (SAFE[1] + SAFE[3]) // 2
if SHORT: MARK_POS = (140, SAFE[1] + 40)
else: MARK_POS = (100, 80) if STYLE["mark"] == "tl" else (W - 100 - MARK.shape[1], 80)
TOPLINE = MARK_POS[1] + MARK.shape[0] + (40 if SHORT else 30)   # content starts below the corner mark (Short) / top band (video)

# =====================================================================================================
# identity block: eyebrow, employer logo, role, place, pay
# =====================================================================================================
def pill(text, fname, size, fg, bg, padx=None, pady=None, outline=None, icon=None):
    f = font(fname, size); asc, desc = f.getmetrics()
    padx = padx or int(size * 0.62); pady = pady or int(size * 0.34)
    iw = int(size * 0.9) if icon else 0
    w = int(f.getlength(text)) + 2 * padx + iw; h = asc + desc + 2 * pady
    im = rrect(w, h, h // 2, fill=bg + (255,) if bg else None, outline=outline + (255,) if outline else None, width=max(3, size // 18))
    d = ImageDraw.Draw(im)
    if icon == "pin":
        cx, cy, r = padx + iw * 0.35, h / 2 - size * 0.08, size * 0.28
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=fg + (255,))
        d.polygon([(cx - r * 0.82, cy + r * 0.45), (cx + r * 0.82, cy + r * 0.45), (cx, cy + r * 2.0)], fill=fg + (255,))
        d.ellipse((cx - r * 0.4, cy - r * 0.4, cx + r * 0.4, cy + r * 0.4), fill=(bg or (0, 0, 0)) + (255,) if bg else (0, 0, 0, 0))
    d.text((padx + iw, pady), text, font=f, fill=fg + (255,))
    return to_np(im)

def short_place(s, n=30):
    s = s.strip()
    return s if len(s) <= n else s[: n - 1].rstrip(" ,;-") + "…"

lay = STYLE["layout"]
if SHORT:
    IX0, IX1 = 150, SAFE[2] - 90
    CARD_X0, CARD_X1 = 150, SAFE[2] - 90
elif lay == "split-left":
    IX0, IX1 = 230, 1650; CARD_X0, CARD_X1 = 1860, 3610
elif lay == "split-right":
    IX0, IX1 = 2190, 3610; CARD_X0, CARD_X1 = 230, 1980
else:
    IX0, IX1 = 230, 3610; CARD_X0, CARD_X1 = 230, 3610
CENTER = SHORT and lay == "center"
IW = IX1 - IX0

eyebrow_txt = "NOW HIRING  ·  US TECH JOB" + (f"  ·  POSTED {J['posted'].upper()}" if J.get("posted") and not SHORT else "")
if SHORT and J.get("posted"): eyebrow_txt = "NOW HIRING  ·  POSTED " + J["posted"].upper()
EYEBROW = text_sprite(eyebrow_txt, STRONGF, 52 if not SHORT else 50, ACC, IW, 1, track=4)

tile_h = (300 if SHORT else 300) if lay != "header" else 290
tile_im = logo_tile(J.get("logo"), tile_h, min(IW, 1300 if SHORT else 1350), int(tile_h * 0.16), border=False)
if tile_im is None: sys.exit("NO EMPLOYER LOGO: job.logo must name a logo in veritas/logos/logos.json")
d_ = ImageDraw.Draw(tile_im); d_.rounded_rectangle((1, 1, tile_im.width - 2, tile_im.height - 2), radius=int(tile_h * 0.18), outline=ACC + (255,), width=6)
TILE = to_np(tile_im)
TSH, TSHO = shadow(TILE.shape[1], TILE.shape[0], int(tile_h * 0.18), 34, 110 if DARK else 70)

title_w = IW if lay != "header" else IW - TILE.shape[1] - 520
TITLE = text_sprite(J.get("short_title") or J["title"], HEADF, 150 if not SHORT else 140, TXT, title_w, 2,
                    align="center" if CENTER else "left")
chips = [pill(short_place(J["location"]), BODYF, 62 if not SHORT else 60, TXT, None, outline=MUT, icon="pin")]
if J.get("workplace") and len(J["workplace"]) <= 26: chips.append(pill(J["workplace"], BODYF, 62 if not SHORT else 60, TXT, None, outline=MUT))
elif J.get("type") and len(J["type"]) <= 16 and not SHORT: chips.append(pill(J["type"], BODYF, 62, TXT, None, outline=MUT))
PAYC = pill(J["pay"], STRONGF, 72 if not SHORT else 68, PAL["bg1"] if DARK else (255, 255, 255), ACC) if J.get("pay") else None

def row_layout(sprites, x0, maxw, gap, center=False):
    """Place sprites left to right, wrapping; returns list of (sprite, dx, dy) and total height."""
    out, x, y, rowh, rows = [], 0, 0, 0, [[]]
    for s in sprites:
        w_, h_ = s.shape[1], s.shape[0]
        if x and x + w_ > maxw: y += rowh + gap; x = 0; rowh = 0; rows.append([])
        rows[-1].append([s, x, y]); x += w_ + gap; rowh = max(rowh, h_)
    if center:
        for r_ in rows:
            tw = r_[-1][1] + r_[-1][0].shape[1]
            for it in r_: it[1] += (maxw - tw) / 2
    return [tuple(it) for r_ in rows for it in r_], y + rowh

ELEMS = []   # (sprite, x, y, delay) for the identity block
METER = {}
if lay != "header":
    items = [("eyebrow", EYEBROW, 40), ("tile", TILE, 70), ("title", TITLE, 50)]
    chip_row, chip_h = row_layout(chips + ([PAYC] if PAYC is not None else []), IX0, IW, 26, CENTER)
    meter_h = 120
    total = sum(s.shape[0] + g_ for _, s, g_ in items) + chip_h + 70 + meter_h
    if SHORT: y = TOPLINE + 30
    else: y = max(TOPLINE + 60, (400 + SAFE[3] - 120) / 2 - total / 2)
    for k, (name, s, g_) in enumerate(items):
        x = IX0 + ((IW - s.shape[1]) / 2 if CENTER else 0)
        ELEMS.append((name, s, x, y, 0.12 * k)); y += s.shape[0] + g_
    for k, (s, dx, dy) in enumerate(chip_row): ELEMS.append(("chip", s, IX0 + dx, y + dy, 0.36 + 0.08 * k))
    y += chip_h + 70
    METER = dict(x0=IX0 + ((IW - min(IW, 900)) / 2 if CENTER else 0), w=min(IW, 900), y=y + meter_h / 2, h=meter_h)
    IDENT_BOTTOM = y + meter_h
else:
    y0 = TOPLINE + 70
    ELEMS.append(("tile", TILE, IX0, y0, 0.0))
    tx = IX0 + TILE.shape[1] + 90
    ELEMS.append(("eyebrow", EYEBROW, tx, y0 - 10, 0.1))
    ty = y0 - 10 + EYEBROW.shape[0] + 24
    ELEMS.append(("title", TITLE, tx, ty, 0.2))
    chip_row, chip_h = row_layout(chips + ([PAYC] if PAYC is not None else []), tx, IX1 - tx - 470, 26)
    cy_ = ty + TITLE.shape[0] + 30
    for k, (s, dx, dy) in enumerate(chip_row): ELEMS.append(("chip", s, tx + dx, cy_ + dy, 0.34 + 0.08 * k))
    METER = dict(x0=IX1 - 420, w=420, y=y0 + TILE.shape[0] / 2, h=150)
    IDENT_BOTTOM = max(y0 + TILE.shape[0], cy_ + chip_h)

# =====================================================================================================
# scene cards: head + short points (scenes[].bullets); pay as a counting headline; apply with an arrow
# =====================================================================================================
CARD_STYLE, MARKER = STYLE["card"], STYLE["marker"]
if SHORT:
    CARD_Y0, CARD_Y1 = IDENT_BOTTOM + 90, SAFE[3] - 150
elif lay == "header":
    CARD_Y0, CARD_Y1 = IDENT_BOTTOM + 90, SAFE[3] - 120
else:
    CARD_Y0, CARD_Y1 = TOPLINE + 90, SAFE[3] - 140
PADX = 100 if not SHORT else 80
PADY = 80 if not SHORT else 70
TEXT_W = CARD_X1 - CARD_X0 - 2 * PADX
MONEY = re.compile(r"\$([\d,]+(?:\.\d+)?)")

def marker(i, size, color):
    s = int(size * 1.15)
    if MARKER == "number":
        return text_sprite(f"{i + 1:02d}", HEADF, int(size * 0.8), color, 400, 1)
    im = Image.new("RGBA", (s * 2, s * 2), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if MARKER == "dot": d.ellipse((s * 0.55, s * 0.75, s * 1.15, s * 1.35), fill=color + (255,))
    elif MARKER == "bar": d.rounded_rectangle((s * 0.6, s * 0.45, s * 0.78, s * 1.6), radius=s * 0.09, fill=color + (255,))
    else: d.line([(s * 0.4, s * 1.05), (s * 0.72, s * 1.38), (s * 1.3, s * 0.65)], fill=color + (255,), width=int(s * 0.17), joint="curve")
    return to_np(im.resize((s, s), Image.LANCZOS))

def arrow_sprite(size, color):
    s = size * 2; im = Image.new("RGBA", (s, s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((s * 0.42, s * 0.08, s * 0.58, s * 0.62), radius=s * 0.06, fill=color + (255,))
    d.polygon([(s * 0.16, s * 0.52), (s * 0.84, s * 0.52), (s * 0.5, s * 0.92)], fill=color + (255,))
    return to_np(im.resize((size, size), Image.LANCZOS))

WIDE = TEXT_W > 2400
def build_scene(si, bsize):
    sc = SCENES[si]
    nb_ = len([b for b in sc.get("bullets", []) if not MONEY.search(b)])
    has_apply = any(b.lower().startswith("application link") for b in sc.get("bullets", []))
    cols = 2 if WIDE and nb_ >= 3 and not has_apply else 1
    colw = TEXT_W if cols == 1 else (TEXT_W - 140) // 2
    head = text_sprite(f"{si + 1:02d} / {NS:02d}   " + sc["head"].upper(), STRONGF, int(bsize * 0.66), ACC, TEXT_W, 1, track=5)
    pts, hero = [], None
    for bi, b in enumerate(sc.get("bullets", [])):
        if bi == 0 and MONEY.search(b) and ("pay" in sc["head"].lower() or "$" in b) and si > 0:
            hero = b; continue
        apply_ = b.lower().startswith("application link")
        mk = arrow_sprite(int(bsize * 1.05), ACC) if apply_ else marker(len(pts), bsize, ACC)
        txt = text_sprite(b, STRONGF if apply_ else BODYF, bsize, TXT, colw - mk.shape[1] - 40, 2)
        pts.append(dict(mk=mk, txt=txt, apply=apply_, h=max(mk.shape[0], txt.shape[0])))
    for k_, p_ in enumerate(pts): p_["col"] = k_ % cols
    rows = [max(p_["h"] for p_ in pts[r_:r_ + cols]) for r_ in range(0, len(pts), cols)]
    return dict(head=head, pts=pts, hero=hero, cols=cols, colw=colw, rows=rows)

def hero_fit(text, size):
    """Largest size (down to 55%) that keeps the pay on one line, else two lines."""
    s = size
    while s > size * 0.55 and font(HEADF, s).getlength(text) > TEXT_W: s = int(s * 0.95)
    return s if font(HEADF, s).getlength(text) <= TEXT_W else size

def hero_sprite(text, size):
    return text_sprite(text, HEADF, size, ACC, TEXT_W, 2, minsize=size)

BSIZE0 = 96 if not SHORT else 88
HERO0 = 200 if not SHORT else 150
CARDS = []
for si in range(NS):
    bs, hs = BSIZE0, HERO0
    for _ in range(8):
        c = build_scene(si, bs)
        if c["hero"] and _ == 0: hs = hero_fit(c["hero"], hs)
        hero = hero_sprite(c["hero"], hs) if c["hero"] else None
        gap = int(bs * 0.55)
        hh = c["head"].shape[0] + int(bs * 0.7) + (hero.shape[0] + int(bs * 0.6) if hero is not None else 0) + sum(c["rows"]) + gap * max(0, len(c["rows"]) - 1)
        if hh + 2 * PADY <= CARD_Y1 - CARD_Y0: break
        if hero is not None and hs > bs * 1.5: hs = int(hs * 0.88)
        else: bs, hs = int(bs * 0.94), int(hs * 0.94)
    c.update(hero_spr=hero, hero_size=hs, gap=gap, inner_h=hh, bsize=bs)
    CARDS.append(c)

CARD_H = max(c["inner_h"] for c in CARDS) + 2 * PADY      # one card size for every scene: steadier layout
CARD_H = min(CARD_H, CARD_Y1 - CARD_Y0)
CY0 = CARD_Y0 if SHORT or lay == "header" else CARD_Y0 + (CARD_Y1 - CARD_Y0 - CARD_H) / 2
CW = CARD_X1 - CARD_X0
cr = 56 if not SHORT else 52
if CARD_STYLE == "glass":
    CARD_BG = to_np(rrect(CW, int(CARD_H), cr, fill=(255, 255, 255, 26) if DARK else (255, 255, 255, 190), outline=ACC + (110,), width=4))
elif CARD_STYLE == "solid":
    im = rrect(CW, int(CARD_H), cr, fill=tuple(int(v * 0.72) for v in PAL["bg1"]) + (225,) if DARK else (255, 255, 255, 235))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, 26, int(CARD_H) - 1), radius=13, fill=ACC + (255,))
    CARD_BG = to_np(im)
elif CARD_STYLE == "outline":
    CARD_BG = to_np(rrect(CW, int(CARD_H), cr, fill=None, outline=ACC + (200,), width=6))
else:
    im = rrect(CW, int(CARD_H), cr, fill=PAL["bg1"] + (120 if DARK else 150,))
    ImageDraw.Draw(im).rectangle((cr, 0, cr + 220, 10), fill=ACC + (255,))
    CARD_BG = to_np(im)
CARD_SH, CARD_SHO = shadow(CW, int(CARD_H), cr, 40, 90 if DARK else 50) if CARD_STYLE in ("glass", "solid") else (None, 0)

# timings of each point inside its scene
for si, c in enumerate(CARDS):
    ts, te = SCENE_T[si], SCENE_T[si + 1]
    n = len(c["pts"]) + (1 if c["hero"] else 0)
    step = min(1.15, max(0.35, (te - ts - 1.0) / max(1, n)))
    c["t_in"] = ts - 0.25
    c["t_out"] = (te - 0.35) if si < NS - 1 else OUT_START - 0.1
    c["pt_t"] = [ts + 0.25 + k * step for k in range(n)]

def money_frame(text, p):
    """The pay text with its amounts counted up to fraction p (exact at p=1)."""
    if p >= 1: return text
    def rep(m):
        s = m.group(1); dec = len(s.split(".")[1]) if "." in s else 0
        v = float(s.replace(",", "")) * p
        out = f"{v:,.{dec}f}" if "," in s else f"{v:.{dec}f}"
        return "$" + out
    return MONEY.sub(rep, text)
_hero_cache = {}

def draw_card(fr, t, si):
    c = CARDS[si]
    if t < c["t_in"] or t > c["t_out"] + 0.4: return
    x0, y0 = CARD_X0, CY0
    if CARD_SH is not None: place(fr, CARD_SH, x0 - CARD_SHO, y0 - CARD_SHO, t, c["t_in"], c["t_out"], kind="rise" if ENTER == "wipe" else ENTER)
    place(fr, CARD_BG, x0, y0, t, c["t_in"], c["t_out"], kind="rise" if ENTER == "wipe" else ENTER)
    y = y0 + PADY + max(0, (CARD_H - 2 * PADY - c["inner_h"]) / 2) * 0.6
    place(fr, c["head"], x0 + PADX, y, t, c["t_in"] + 0.12, c["t_out"])
    y += c["head"].shape[0] + int(c["bsize"] * 0.7)
    k = 0
    if c["hero"]:
        tin = c["pt_t"][0]
        p = ease(clamp((t - tin) / 1.3))
        key = money_frame(c["hero"], p)
        if key not in _hero_cache:
            if len(_hero_cache) > 80: _hero_cache.clear()
            _hero_cache[key] = text_sprite(key, HEADF, c["hero_size"], ACC, TEXT_W, 2, minsize=c["hero_size"])
        spr = _hero_cache[key]
        place(fr, spr, x0 + PADX, y, t, tin, c["t_out"], kind="rise" if ENTER == "pop" else ENTER)
        y += c["hero_spr"].shape[0] + int(c["bsize"] * 0.6); k = 1
    y_rows = y
    for pi, pt in enumerate(c["pts"]):
        tin = c["pt_t"][k + pi]
        r_ = pi // c["cols"]; y = y_rows + sum(c["rows"][:r_]) + c["gap"] * r_
        xo = pt["col"] * (c["colw"] + 140)
        bob = 0
        if pt["apply"] and t > tin + 0.5: bob = int(abs(math.sin((t - tin) * 3.2)) * pt["mk"].shape[0] * 0.16)
        place(fr, pt["mk"], x0 + PADX + xo, y + (pt["h"] - pt["mk"].shape[0]) / 2 + bob, t, tin, c["t_out"])
        place(fr, pt["txt"], x0 + PADX + xo + pt["mk"].shape[1] + 40, y + (pt["h"] - pt["txt"].shape[0]) / 2, t, tin + 0.06, c["t_out"])

# =====================================================================================================
# meter and progress (drawn straight onto the frame)
# =====================================================================================================
NB = 28 if STYLE["meter"] == "bars" else 40
MRng = np.random.default_rng(SEED % 1000); SHAPE = 0.5 + 0.5 * np.sin(np.linspace(0.2, math.pi - 0.2, NB)); PHS = MRng.uniform(0, 6.28, NB)
def draw_meter(fr, fi, t, a):
    if a <= 0.01: return
    v = float(lvl[min(fi, len(lvl) - 1)]); m = METER
    col = tuple(int(c_ * a + b_ * (1 - a)) for c_, b_ in zip(ACC, PAL["bg1"]))
    if STYLE["meter"] == "bars":
        bw = m["w"] / NB
        for b in range(NB):
            h = max(10, m["h"] * SHAPE[b] * min(1.0, v * (0.6 + 0.4 * math.sin(t * 7 + PHS[b]))))
            x = int(m["x0"] + b * bw + bw * 0.22)
            cv2.rectangle(fr, (x, int(m["y"] - h / 2)), (int(x + bw * 0.56), int(m["y"] + h / 2)), col, -1)
    elif STYLE["meter"] == "wave":
        xs = np.linspace(m["x0"], m["x0"] + m["w"], 90)
        u = (xs - m["x0"]) / m["w"]
        env = np.sin(u * math.pi) ** 1.5
        for k_, ph in enumerate((0, 2.1)):
            ys = m["y"] + env * m["h"] * 0.45 * min(1.0, v) * np.sin(u * 18 + t * 9 + ph) * (1 if k_ == 0 else 0.6)
            cv2.polylines(fr, [np.stack([xs, ys], 1).astype(np.int32)], False, col if k_ == 0 else tuple(int(c_ * 0.6 + b_ * 0.4) for c_, b_ in zip(col, PAL["bg1"])), 9 if k_ == 0 else 6, cv2.LINE_AA)
    else:
        nd = 9; gapx = m["w"] / nd
        for k_ in range(nd):
            r = int(12 + 26 * min(1.0, v * (0.5 + 0.5 * abs(math.sin(t * 6 + k_ * 0.9)))) * SHAPE[int(k_ / nd * NB)])
            cv2.circle(fr, (int(m["x0"] + gapx * (k_ + 0.5)), int(m["y"])), r, col, -1, cv2.LINE_AA)

PROG_Y = int(SAFE[3] - (70 if SHORT else 60))
def draw_progress(fr, t, a):
    if a <= 0.01: return
    x0, x1 = (CARD_X0, CARD_X1) if not (lay != "header" and not SHORT) else (min(IX0, CARD_X0), max(IX1, CARD_X1))
    span = x1 - x0
    on = tuple(int(c_ * a + b_ * (1 - a)) for c_, b_ in zip(ACC, PAL["bg1"]))
    off = tuple(int(c_ * 0.35 * a + b_ * (1 - 0.35 * a)) for c_, b_ in zip(MUT, PAL["bg1"]))
    u = clamp((t - IDENT_IN) / max(1, OUT_START - IDENT_IN))
    si = scene_at(t)
    if STYLE["progress"] == "line":
        cv2.rectangle(fr, (x0, PROG_Y - 4), (x1, PROG_Y + 4), off, -1)
        cv2.rectangle(fr, (x0, PROG_Y - 4), (int(x0 + span * u), PROG_Y + 4), on, -1)
        cv2.circle(fr, (int(x0 + span * u), PROG_Y), 16, on, -1, cv2.LINE_AA)
    elif STYLE["progress"] == "segments":
        g_ = 24; sw = (span - g_ * (NS - 1)) / NS
        for k in range(NS):
            a_ = x0 + k * (sw + g_)
            cv2.rectangle(fr, (int(a_), PROG_Y - 6), (int(a_ + sw), PROG_Y + 6), off, -1)
            fill = 1.0 if k < si else (clamp((t - SCENE_T[k]) / max(0.5, SCENE_T[k + 1] - SCENE_T[k])) if k == si else 0)
            if fill > 0: cv2.rectangle(fr, (int(a_), PROG_Y - 6), (int(a_ + sw * fill), PROG_Y + 6), on, -1)
    else:
        g_ = 70; r = 14; dx0 = (x0 + x1) / 2 - (NS - 1) * g_ / 2
        for k in range(NS):
            c_ = (int(dx0 + k * g_), PROG_Y)
            if k <= si: cv2.circle(fr, c_, r + (6 if k == si else 0), on, -1, cv2.LINE_AA)
            else: cv2.circle(fr, c_, r, off, 4, cv2.LINE_AA)

# =====================================================================================================
# layout check: nothing outside the safe area, nothing overlapping
# =====================================================================================================
boxes = [("mark", MARK_POS[0], MARK_POS[1], MARK.shape[1], MARK.shape[0])]
for name, s, x, y, _ in ELEMS: boxes.append((name, x, y, s.shape[1], s.shape[0]))
boxes.append(("meter", METER["x0"], METER["y"] - METER["h"] / 2, METER["w"], METER["h"]))
boxes.append(("card", CARD_X0, CY0, CW, CARD_H))
boxes.append(("progress", CARD_X0, PROG_Y - 22, CW, 44))
bad = []
for n_, x, y, w_, h_ in boxes:
    if x < SAFE[0] or y < SAFE[1] - (0 if SHORT else 0) or x + w_ > SAFE[2] or y + h_ > SAFE[3]:
        if not (n_ == "mark" and not SHORT): bad.append(f"{n_} leaves the safe area ({int(x)},{int(y)},{int(x + w_)},{int(y + h_)})")
for i in range(len(boxes)):
    for j in range(i + 1, len(boxes)):
        a_, b_ = boxes[i], boxes[j]
        if a_[0] == "chip" and b_[0] == "chip": continue
        if a_[1] < b_[1] + b_[3] - 2 and b_[1] < a_[1] + a_[3] - 2 and a_[2] < b_[2] + b_[4] - 2 and b_[2] < a_[2] + a_[4] - 2:
            bad.append(f"{a_[0]} overlaps {b_[0]}")
if bad: sys.exit("LAYOUT: " + "; ".join(bad))

# =====================================================================================================
# frames
# =====================================================================================================
ITYPE = STYLE["intro"]
IDENT_XY = (CX - IDENT.shape[1] // 2, CY - IDENT.shape[0] // 2)
def draw_ident(fr, t, a, entering):
    if a <= 0.004: return
    spr = IDENT; x, y = IDENT_XY
    if ITYPE == "zoom":
        s = 0.86 + 0.14 * a
        spr = cv2.resize(IDENT, (int(IDENT.shape[1] * s), int(IDENT.shape[0] * s)), interpolation=cv2.INTER_LINEAR)
        x += (IDENT.shape[1] - spr.shape[1]) / 2; y += (IDENT.shape[0] - spr.shape[0]) / 2
    elif ITYPE == "rise":
        y += (1 - a) * (140 if entering else -140)
    blit(fr, spr, x, y, a)
    if ITYPE == "ring":
        c = (int(CX), int(CY)); r = int(IDENT.shape[0] * 0.47)
        sweep = 360 * clamp(a * 1.05)
        cv2.ellipse(fr, c, (r, r), -90, 0, sweep, tuple(int(v * a + b * (1 - a)) for v, b in zip(ACC, PAL["bg1"])), 14, cv2.LINE_AA)

def render_frame(fi):
    t = fi / FPS
    fr = background(t)
    if t < IDENT_IN:
        a_id = ease(t / 0.7) * clamp((IDENT_IN - 0.15 - t) / 0.5); draw_ident(fr, t, a_id, True)
    elif t >= OUT_START:
        a_id = ease((t - OUT_START - 0.2) / 0.7) * clamp((TOTAL - 0.1 - t) / 0.5); draw_ident(fr, t, a_id, False)
    body_in, body_out = IDENT_IN - 0.35, OUT_START - 0.35
    a_body = clamp((t - body_in) / 0.5) * clamp((body_out + 0.45 - t) / 0.45)
    if a_body > 0:
        blit(fr, MARK, MARK_POS[0], MARK_POS[1], a_body)
        for name, s, x, y, dly in ELEMS:
            if name == "tile":
                blit(fr, TSH, x - TSHO, y - TSHO + 3 * math.sin(t * 1.1), a_body * ease((t - body_in - dly) / 0.5))
                place(fr, s, x, y + 6 * math.sin(t * 1.1), t, body_in + dly, body_out, kind="pop" if ENTER != "wipe" else "rise")
            else:
                place(fr, s, x, y, t, body_in + dly, body_out)
        draw_meter(fr, fi, t, a_body)
        draw_progress(fr, t, a_body)
        si = scene_at(t)
        for k in (si - 1, si):
            if 0 <= k < NS: draw_card(fr, t, k)
    return fr

if STILLS:
    for st in STILLS:
        fr = render_frame(int(st * FPS))
        p = os.path.join(WORK, f"still_{st:g}.jpg"); cv2.imwrite(p, cv2.cvtColor(fr, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88]); print("still", p)
    print(f"timeline {TOTAL:.1f}s scenes at", [round(x, 1) for x in SCENE_T]); sys.exit(0)

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", WAV, "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
for fi in range(NFR):
    enc.stdin.write(render_frame(fi).tobytes())
    if fi % (FPS * 10) == 0: print(f" frame {fi}/{NFR}", flush=True)
enc.stdin.close(); enc.wait()
if enc.returncode: sys.exit("encode failed")
print(f"rendered {OUT} {W}x{H} {TOTAL:.1f}s")
