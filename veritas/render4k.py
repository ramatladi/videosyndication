"""Render a Veritas Recruitment Agency job video in Sello's 4K standard (VIDEO_STANDARD.md, 11 Dec 2026).

usage: python3 veritas/render4k.py veritas/jobs/vraNNN.json out.mp4
"short" = 2160x3840, "video" = 3840x2160, 25 fps, H.264 High yuv420p, AAC 48 kHz.
Narrator only: no captions, cards, bullets, pay chips or titles on screen (all of that is in the description).
The channel's official logo (its YouTube avatar, veritas/assets/channel_logo.jpg) opens and closes each item and
sits small in the corner in between; when the job names a city photo (job.photo, freely licensed, credited in the
description) it is shown whole with a slow pan; the employer is shown by its official logo (veritas/logos/), shown whole,
with a gold voice meter and one dot per part of the read. Everything stays inside the safe area:
Shorts clear of the top 8%, right 15% and bottom 20%; videos clear of the bottom 12%.
Needs $WORK/lines.json from tts.py.
"""
import os, sys, json, math, subprocess
import numpy as np, soundfile as sf
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from logotile import logo_tile

D = os.path.dirname(os.path.abspath(__file__))
JOB = json.load(open(sys.argv[1])); OUT = sys.argv[2]
SCENES, J = JOB["scenes"], JOB["job"]
SHORT = JOB["format"] == "short"
W, H = (2160, 3840) if SHORT else (3840, 2160)
FPS = 25
WORK = os.environ.get("WORK", "/tmp/veritas_work")
NAVY, NAVY2, GOLD = (11, 26, 47), (20, 44, 80), (212, 175, 55)
# safe area (x1, y1, x2, y2)
SAFE = (0, int(H * 0.08), int(W * 0.85), int(H * 0.80)) if SHORT else (0, 0, W, int(H * 0.88))
CX = (SAFE[0] + SAFE[2]) // 2

# ---------- timeline ----------
lines = json.load(open(os.path.join(WORK, "lines.json")))
IDENT_IN, LINE_GAP, SCENE_GAP, IDENT_OUT = 3.0, 0.28, 0.6, 3.5
t = IDENT_IN
for i, l in enumerate(lines):
    if i: t += SCENE_GAP if l["scene"] != lines[i - 1]["scene"] else LINE_GAP
    l["start"], l["end"] = t, t + l["dur"]; t += l["dur"]
SPEECH_END = t
TOTAL = t + 0.6 + IDENT_OUT
LIMIT = 179.0 if SHORT else 300.0
if TOTAL > LIMIT - 1: sys.exit(f"SCRIPT TOO LONG: {TOTAL:.1f}s (limit {LIMIT:.0f}s)")
NFR = int(math.ceil(TOTAL * FPS))
OUT_START = SPEECH_END + 0.6

# ---------- audio: voice over a soft pad, mastered, 48 kHz ----------
sr = lines[0]["sr"]; N = int(TOTAL * sr) + sr
voice = np.zeros(N, np.float32)
for l in lines:
    a, _ = sf.read(l["path"], dtype="float32"); s = int(l["start"] * sr); voice[s:s + len(a)] += a[: N - s]
tt = np.arange(N) / sr
chords = [(261.63, 329.63, 392.00, 493.88), (220.00, 261.63, 329.63, 392.00), (174.61, 220.00, 261.63, 329.63), (196.00, 246.94, 293.66, 392.00)]
pad = np.zeros(N, np.float32); bar = 4.0
for ci in range(int(TOTAL / bar) + 2):
    s0 = int(ci * bar * sr); s1 = min(N, int((ci + 1) * bar * sr + 0.5 * sr))
    if s0 >= N: break
    seg = tt[s0:s1] - ci * bar
    env = np.minimum(1, seg / 0.8) * np.minimum(1, np.maximum(0, (bar + 0.5 - seg) / 1.2))
    tone = sum(np.sin(2 * np.pi * f * seg) * 0.5 + np.sin(2 * np.pi * f * 0.5 * seg) * 0.25 for f in chords[ci % 4])
    pad[s0:s1] += (tone * env).astype(np.float32)
pad = np.convolve(pad, np.ones(32) / 32, mode="same").astype(np.float32)
speaking = np.convolve((np.abs(voice) > 0.02).astype(np.float32), np.ones(int(0.25 * sr)) / int(0.25 * sr), mode="same")
duck = 1 - 0.55 * np.clip(speaking * 3, 0, 1)
fade = np.minimum(1, tt / 1.0) * np.minimum(1, np.maximum(0, (TOTAL - tt) / 1.5))
pad *= (0.05 / (np.abs(pad).max() + 1e-9)) * duck * fade
mix = voice + pad
try:
    import pyloudnorm as pyln
    gain = 10 ** ((-15.0 - pyln.Meter(sr).integrated_loudness(mix)) / 20)
    mix = mix * min(gain, 0.95 / (np.abs(mix).max() + 1e-9))
except Exception:
    mix *= 0.89 / (np.abs(mix).max() + 1e-9)
mix = np.clip(mix, -0.98, 0.98).astype(np.float32)[: int(TOTAL * sr)]
WAV = os.path.join(WORK, "mix.wav"); sf.write(WAV, mix, sr)

# voice level per frame, for the meter (0..1)
hop = sr / FPS
lvl = np.array([np.sqrt(np.mean(voice[int(i * hop): int((i + 1) * hop)] ** 2) + 1e-12) for i in range(NFR + 1)])
lvl = np.clip(lvl / (np.percentile(lvl[lvl > 1e-4], 95) if (lvl > 1e-4).any() else 1), 0, 1.2)
lvl = np.convolve(lvl, np.ones(3) / 3, mode="same")

# ---------- background: deep navy, slow gold glows, fine diagonal lines (rendered at half size, panned) ----------
M = 200
bw, bh = (W + 2 * M) // 2, (H + 2 * M) // 2
yy, xx = np.mgrid[0:bh, 0:bw].astype(np.float32)
base = np.zeros((bh, bw, 3), np.float32)
for c in range(3): base[..., c] = NAVY[c] + (NAVY2[c] - NAVY[c]) * (yy / bh)
for (cx, cy, r, s) in ((0.78, 0.18, 0.55, 26), (0.15, 0.85, 0.5, 18)):
    g = np.exp(-(((xx - cx * bw) ** 2 + (yy - cy * bh) ** 2) / (2 * (r * min(bw, bh)) ** 2)))
    for c in range(3): base[..., c] += g * s * (GOLD[c] / 255)
base[((xx + yy) % 46) < 1.0] += 5
BG = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((W + 2 * M, H + 2 * M), Image.BICUBIC)
del base, xx, yy

def background(t):
    ox = int(M + (M - 10) * math.sin(t * 0.07)); oy = int(M + (M - 10) * math.cos(t * 0.05))
    return BG.crop((ox, oy, ox + W, oy + H))

# ---------- the channel's official logo (YouTube avatar), shown as a circle ----------
AV = Image.open(os.path.join(D, "assets", "channel_logo.jpg")).convert("RGB")
def avatar(size):
    im = AV.resize((size, size), Image.LANCZOS).convert("RGBA")
    m = Image.new("L", (size * 4, size * 4), 0); ImageDraw.Draw(m).ellipse((0, 0, size * 4 - 1, size * 4 - 1), fill=255)
    im.putalpha(m.resize((size, size), Image.LANCZOS))
    sh = Image.new("RGBA", (size + 120, size + 120), (0, 0, 0, 0))
    sm = Image.new("L", sh.size, 0); ImageDraw.Draw(sm).ellipse((60, 70, 60 + size, 70 + size), fill=150)
    sh.putalpha(sm.filter(ImageFilter.GaussianBlur(30))); sh.alpha_composite(im, (60, 60))
    return sh
IDENT = avatar(1150 if SHORT else 1050)
IDENT_POS = (CX - IDENT.width // 2, (SAFE[1] + SAFE[3]) // 2 - IDENT.height // 2)
MARK = avatar(300 if SHORT else 250)
MARK_POS = (SAFE[0] + 90, SAFE[1] + 70) if SHORT else (110, 90)

# ---------- optional city photo (job.photo: veritas/photos/<slug>.jpg, freely licensed, credited in the description) ----------
PHOTO = None
if J.get("photo"):
    src = J["photo"] if os.path.isabs(J["photo"]) else os.path.join(os.path.dirname(D), J["photo"])
    if os.path.exists(src): PHOTO = Image.open(src).convert("RGB")
    else: print("photo not found, rendering without it:", src)
if PHOTO is not None:   # the photo gets the top (Short) or left (video) of the frame; logo, meter and dots sit beside it
    if SHORT: PBOX = (130, SAFE[1] + 450, SAFE[2] - 60, SAFE[1] + 450 + 1150); COLX = CX
    else:     PBOX = (190, 470, 2090, 1820);                             COLX = 2980
else:
    PBOX, COLX = None, CX
if PBOX:
    bw_, bh_ = PBOX[2] - PBOX[0], PBOX[3] - PBOX[1]
    k = min(bw_ / PHOTO.width, bh_ / PHOTO.height)          # shown whole, never cropped
    pw, ph = int(PHOTO.width * k) // 2 * 2, int(PHOTO.height * k) // 2 * 2
    DRIFT = 1.06                                                 # a slow push across the photo while the job is read
    BIG = PHOTO.resize((int(pw * DRIFT), int(ph * DRIFT)), Image.LANCZOS)
    PMASK = Image.new("L", (pw * 2, ph * 2), 0); ImageDraw.Draw(PMASK).rounded_rectangle((0, 0, pw * 2 - 1, ph * 2 - 1), radius=56, fill=255)
    PMASK = PMASK.resize((pw, ph), Image.LANCZOS)
    PPOS = (PBOX[0] + (bw_ - pw) // 2, PBOX[1] + (bh_ - ph) // 2)
    PSHADOW = Image.new("RGBA", (pw + 240, ph + 240), (0, 0, 0, 0))
    m = Image.new("L", PSHADOW.size, 0); ImageDraw.Draw(m).rounded_rectangle((120, 150, 120 + pw, 150 + ph), radius=56, fill=150)
    PSHADOW.putalpha(m.filter(ImageFilter.GaussianBlur(50)))
    PRING = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ImageDraw.Draw(PRING).rounded_rectangle((2, 2, pw - 3, ph - 3), radius=56, outline=GOLD + (200,), width=6)

def photo_layer(t):
    """The photo at time t, panned slowly from one side of its slightly larger copy to the other."""
    u = ramp((t - IDENT_IN) / max(1.0, OUT_START - IDENT_IN))
    ox = int((BIG.width - pw) * (0.5 + 0.5 * math.cos(math.pi * (1 + u)) if (pw >= ph) else 0.5))
    oy = int((BIG.height - ph) * (0.5 if (pw >= ph) else 0.5 + 0.5 * math.cos(math.pi * (1 + u))))
    im = BIG.crop((ox, oy, ox + pw, oy + ph)).convert("RGBA"); im.putalpha(PMASK); im.alpha_composite(PRING)
    return im

# ---------- body layer: employer logo, meter frame (static parts) ----------
body = Image.new("RGBA", (W, H), (0, 0, 0, 0))
if PBOX: body.alpha_composite(PSHADOW, (PPOS[0] - 120, PPOS[1] - 120))
if not PBOX: tile = logo_tile(J.get("logo"), 560 if SHORT else 600, 1560 if SHORT else 2300, 90 if SHORT else 100)
elif SHORT:  tile = logo_tile(J.get("logo"), 400, 1400, 70)
else:        tile = logo_tile(J.get("logo"), 420, 1400, 80)
if tile is None:  # no official logo: a plain white tile with nothing on it would mislead; keep the channel mark only
    sys.exit("NO EMPLOYER LOGO: job.logo must name a logo in veritas/logos/logos.json for the 4K format")
mid = (SAFE[1] + SAFE[3]) // 2
if not PBOX: TILE_Y = mid - tile.height // 2 - (120 if SHORT else 160)
elif SHORT:  TILE_Y = PBOX[3] + 170
else:        TILE_Y = (PBOX[1] + PBOX[3]) // 2 - tile.height // 2 - 230
shadow = Image.new("RGBA", (tile.width + 200, tile.height + 200), (0, 0, 0, 0))
sm = Image.new("L", shadow.size, 0); ImageDraw.Draw(sm).rounded_rectangle((100, 120, 100 + tile.width, 120 + tile.height), radius=int(tile.height * 0.18), fill=140)
shadow.putalpha(sm.filter(ImageFilter.GaussianBlur(40)))
body.alpha_composite(shadow, (COLX - tile.width // 2 - 100, TILE_Y - 100))
body.alpha_composite(tile, (COLX - tile.width // 2, TILE_Y))
body.alpha_composite(MARK, MARK_POS)
NB = 37
METER_W = (1300 if SHORT else 1700) if not PBOX else (1200 if SHORT else 1300)
METER_Y = TILE_Y + tile.height + ((330 if SHORT else 300) if not PBOX else (250 if SHORT else 280))   # centre line of the meter
METER_HMAX = 200 if SHORT else 190
DOT_Y = METER_Y + METER_HMAX // 2 + (170 if SHORT else 130)
assert DOT_Y + 30 < SAFE[3], "layout leaves the safe area"
BAR_W = METER_W / NB
rng = np.random.default_rng(7); SHAPE = 0.55 + 0.45 * np.sin(np.linspace(0, math.pi, NB)) ; PH = rng.uniform(0, 6.28, NB)
scene_start = {}
for l in lines: scene_start.setdefault(l["scene"], l["start"])
NS = len(SCENES)

def scene_at(t):
    si = 0
    for s, st in scene_start.items():
        if t >= st - 0.05: si = s
    return si

def draw_dynamic(img, fi, t, alpha):
    d = ImageDraw.Draw(img, "RGBA")
    v = float(lvl[min(fi, len(lvl) - 1)])
    x0 = COLX - METER_W / 2
    for b in range(NB):
        wob = 0.65 + 0.35 * math.sin(t * 7.0 + PH[b])
        h = max(14, METER_HMAX * SHAPE[b] * min(1.0, v * wob))
        x = x0 + b * BAR_W + BAR_W * 0.22
        d.rounded_rectangle((x, METER_Y - h / 2, x + BAR_W * 0.56, METER_Y + h / 2), radius=int(BAR_W * 0.28), fill=GOLD + (int(235 * alpha),))
    si = scene_at(t); gap = 74 if SHORT else 64; r = 15 if SHORT else 13
    dx0 = COLX - (NS - 1) * gap / 2
    for k in range(NS):
        x = dx0 + k * gap
        if k <= si: d.ellipse((x - r, DOT_Y - r, x + r, DOT_Y + r), fill=GOLD + (int(255 * alpha),))
        else: d.ellipse((x - r, DOT_Y - r, x + r, DOT_Y + r), outline=GOLD + (int(170 * alpha),), width=4)

def with_alpha(im, a):
    if a >= 0.999: return im
    o = im.copy(); o.putalpha(im.getchannel("A").point(lambda p: int(p * a))); return o

def ramp(x): return max(0.0, min(1.0, x))

enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                        "-i", WAV, "-c:v", "libx264", "-profile:v", "high", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p",
                        "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-shortest", OUT], stdin=subprocess.PIPE)
for fi in range(NFR):
    t = fi / FPS
    a_ident = ramp(t / 0.6) * ramp((IDENT_IN - 0.2 - t) / 0.6) if t < IDENT_IN else ramp((t - OUT_START) / 0.7) * ramp((TOTAL - 0.1 - t) / 0.5)
    a_body = ramp((t - (IDENT_IN - 0.5)) / 0.6) * ramp((OUT_START + 0.2 - t) / 0.6)
    frame = background(t).convert("RGBA")
    if a_body > 0:
        frame.alpha_composite(with_alpha(body, a_body))
        if PBOX: frame.alpha_composite(with_alpha(photo_layer(t), a_body), PPOS)
        draw_dynamic(frame, fi, t, a_body)
    if a_ident > 0:
        s = 0.96 + 0.04 * a_ident
        im = with_alpha(IDENT, a_ident)
        if s < 0.999: im = im.resize((int(IDENT.width * s), int(IDENT.height * s)), Image.BILINEAR)
        frame.alpha_composite(im, (CX - im.width // 2, IDENT_POS[1] + (IDENT.height - im.height) // 2))
    enc.stdin.write(frame.convert("RGB").tobytes())
    if fi % (FPS * 10) == 0: print(f" frame {fi}/{NFR}", flush=True)
enc.stdin.close(); enc.wait()
if enc.returncode: sys.exit("encode failed")
print(f"rendered {OUT} {W}x{H} {TOTAL:.1f}s")
