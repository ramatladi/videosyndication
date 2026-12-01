"""The 3D Marco Reyes host (Sello, 1 Dec 2026): replaces the drawn SVG Marco when wisewords/host/host.json exists.

host.json lists, per format ("wide" 16:9, "tall" 9:16), the studio keyframe and three seamless 8-second loops made
once with Creative Claw from the saved "Marco Reyes" Character:
  talk     - he tells the story, small nods, hands on the desk
  gesture  - an open-palm explaining gesture
  emphasis - leans in and raises a finger (used while he says each chapter's quote)
Every loop starts and ends on the keyframe, so any order joins without a jump. build_bg() strings them along the
episode's timeline into one silent background clip at OVERSIZE x the output size, so the render's camera can push in
without going soft. The loops are downloaded at render time (never committed); with no loops yet, the keyframe still
is used.
"""
import json, os, subprocess, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(HERE, "host", "host.json")
OVERSIZE = 1.2


def config():
    if not os.path.exists(CFG_PATH): return None
    return json.load(open(CFG_PATH))


def _get(url, work):
    dst = os.path.join(work, "host_" + url.rstrip("/").split("/")[-1])
    if not os.path.exists(dst) or os.path.getsize(dst) == 0:
        urllib.request.urlretrieve(url, dst)
    return dst


def _dur(path):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]))


def plan(total, clip_len, quote_windows):
    """Which loop plays when: the emphasis loop while a quote is spoken, otherwise talk, talk, gesture."""
    out, t, n = [], 0.0, 0
    while t < total:
        q = any(a < t + clip_len and b > t for a, b in quote_windows)
        kind = "emphasis" if q else ("gesture" if n % 3 == 2 else "talk")
        if not q: n += 1
        out.append(kind); t += clip_len
    return out


def build_bg(fmt, W, H, fps, total, quote_windows, work):
    cfg = config()
    BW, BH = int(round(W * OVERSIZE / 2) * 2), int(round(H * OVERSIZE / 2) * 2)
    out = os.path.join(work, f"host_bg_{fmt}.mp4")
    vf = (f"scale={BW}:{BH}:force_original_aspect_ratio=increase:flags=lanczos,crop={BW}:{BH},"
          f"unsharp=5:5:0.6:5:5:0,fps={fps},format=yuv420p")
    clips = (cfg.get("clips") or {}).get(fmt) or {}
    if all(clips.get(k) for k in ("talk", "gesture", "emphasis")):
        files = {k: _get(clips[k], work) for k in ("talk", "gesture", "emphasis")}
        clip_len = min(_dur(f) for f in files.values())
        lst = os.path.join(work, f"host_list_{fmt}.txt")
        with open(lst, "w") as fh:
            for kind in plan(total, clip_len, quote_windows):
                fh.write(f"file '{files[kind]}'\noutpoint {clip_len - 0.02:.3f}\n")
        cmd = ["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-an", "-vf", vf,
               "-t", f"{total:.3f}", "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", out]
    else:
        still = _get(cfg["keyframe"][fmt], work)
        cmd = ["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(fps), "-t", f"{total:.3f}", "-i", still,
               "-vf", vf, "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", out]
    subprocess.run(cmd, check=True)
    return out, BW, BH, cfg["face"][fmt]


# ---------------------------------------------------------------------------------------------------------------
# Lip sync (Sello, 1 Dec 2026: "there is no sync between the character and speech").
# The talking loops moved Marco's mouth on their own cycle, unrelated to the voice. Paid lip sync costs about
# 15 credits a second (~2,000 an episode), so the mouth is driven here from the voice track instead:
# host.json "lips"[fmt] holds the studio keyframe re-drawn once with the mouth closed (the keyframe itself),
# slightly open, "ah", "oh", "ee", and with the eyes closed. Every frame takes the keyframe and swaps in the
# mouth region of the shape the voice calls for at that moment (loudness -> how open, spectral brightness ->
# ee / ah / oh), and blinks every few seconds. The body breathes gently; the camera moves in render.py.
# ---------------------------------------------------------------------------------------------------------------
import numpy as np

SHAPES = ("closed", "slight", "ah", "oh", "ee")


def _load(url_or_path, work, W, H):
    import cv2
    p = url_or_path if os.path.exists(url_or_path) else _get(url_or_path, work)
    return cv2.resize(cv2.imread(p), (W, H), interpolation=cv2.INTER_AREA)


def _align(base, im, box):
    """Sub-pixel affine alignment of an edited keyframe to the keyframe on the face box (the edits drift ~1 px)."""
    import cv2
    x0, y0, x1, y1 = box
    g1 = cv2.cvtColor(base[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    g2 = cv2.cvtColor(im[y0:y1, x0:x1], cv2.COLOR_BGR2GRAY).astype(np.float32)
    M = np.eye(2, 3, dtype=np.float32)
    try:
        _, M = cv2.findTransformECC(g1, g2, M, cv2.MOTION_AFFINE,
                                    (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-6), None, 5)
    except cv2.error:
        return im
    T = np.array([[1, 0, x0], [0, 1, y0], [0, 0, 1]], np.float32)
    full = (T @ np.vstack([M, [0, 0, 1]]) @ np.linalg.inv(T))[:2]
    return cv2.warpAffine(im, full, (base.shape[1], base.shape[0]),
                          flags=cv2.INTER_LANCZOS4 | cv2.WARP_INVERSE_MAP, borderMode=cv2.BORDER_REPLICATE)


def _region(base, ims, box, grow):
    """Feathered mask of where the given edits differ from the keyframe inside box (the mouth, or the eyes)."""
    import cv2
    x0, y0, x1, y1 = box
    d = np.zeros(base.shape[:2], np.float32)
    for im in ims:
        dd = cv2.GaussianBlur(np.abs(im.astype(np.float32) - base.astype(np.float32)).mean(2), (0, 0), 3)
        d = np.maximum(d, dd)
    m = np.zeros_like(d); m[y0:y1, x0:x1] = (d[y0:y1, x0:x1] > 14).astype(np.float32)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8))
    if n > 1:                                           # keep the largest blob: the mouth (or both eyes, see below)
        keep = np.argsort(-st[1:, cv2.CC_STAT_AREA])[: (2 if grow < 0 else 1)] + 1
        m = np.isin(lab, keep).astype(np.float32)
    g = abs(grow)
    m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (g, g)))
    return cv2.GaussianBlur(m, (0, 0), g / 3)[..., None]


class Lips:
    def __init__(self, fmt, W, H, voice, sr, fps, nfr, work):
        import cv2
        cfg = config()["lips"][fmt]
        self.base = _load(config()["keyframe"][fmt], work, W, H)
        fx, fy = config()["face"][fmt]
        s = int(0.16 * max(W, H)) if fmt == "wide" else int(0.13 * max(W, H))
        cx, cy = int(fx * W), int(fy * H)
        face = (max(0, cx - s), max(0, cy - s), min(W, cx + s), min(H, cy + int(1.4 * s)))
        img = {k: _align(self.base, _load(cfg[k], work, W, H), face) for k in SHAPES[1:] + ("blink",)}
        img["closed"] = self.base
        # mouth: below the eyes; eyes: the band above the nose
        mbox = (face[0], cy + int(0.05 * s), face[2], face[3])
        ebox = (face[0], face[1], face[2], cy + int(0.05 * s))
        self.mm = _region(self.base, [img[k] for k in SHAPES[1:]], mbox, max(9, s // 12))
        self.em = _region(self.base, [img["blink"]], ebox, -max(7, s // 16))
        ys, xs = np.nonzero(self.mm[..., 0] > 0.01); self.mb = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
        ys, xs = np.nonzero(self.em[..., 0] > 0.01); self.eb = (ys.min(), ys.max() + 1, xs.min(), xs.max() + 1)
        a, b, c, d = self.mb
        self.mouth = {k: img[k][a:b, c:d].astype(np.float32) for k in SHAPES}
        self.mmask = self.mm[a:b, c:d]
        a, b, c, d = self.eb
        self.eyes = img["blink"][a:b, c:d].astype(np.float32); self.emask = self.em[a:b, c:d]
        self.W, self.H, self.fps = W, H, fps
        self.track = self._track(voice, sr, fps, nfr)
        rng = np.random.default_rng(7); self.blinks = {}
        t = 1.2
        while t < nfr / fps:                                 # blink every 2.5-5.5 s: half, shut, shut, half
            f0 = int(t * fps)
            for i, a_ in enumerate((0.5, 1.0, 1.0, 0.5)): self.blinks[f0 + i] = a_
            t += rng.uniform(2.5, 5.5)
        self.mask_debug = (self.mm, self.em)

    @staticmethod
    def _track(voice, sr, fps, nfr):
        """Mouth shape per frame from the voice: loudness picks how open, spectral brightness picks ee/ah/oh."""
        hop, win = sr / fps, 1024
        lead = int(0.03 * sr)                              # the mouth leads the sound by ~1 frame, like real speech
        rms, cen = np.zeros(nfr), np.zeros(nfr)
        hann = np.hanning(win); fr = np.fft.rfftfreq(win, 1 / sr)
        band = (fr > 200) & (fr < 4000)
        for f in range(nfr):
            c = int(f * hop) + lead
            seg = voice[max(0, c - win // 2): c + win // 2]
            if len(seg) < win: seg = np.pad(seg, (0, win - len(seg)))
            rms[f] = np.sqrt(np.mean(seg ** 2))
            sp = np.abs(np.fft.rfft(seg * hann))[band]
            cen[f] = (fr[band] * sp).sum() / (sp.sum() + 1e-9)
        talk = rms > 0.004
        ref = np.percentile(rms[talk], 85) if talk.any() else 1.0
        lv = rms / ref
        c_lo, c_hi = (np.percentile(cen[lv > 0.35], (30, 75)) if (lv > 0.35).sum() > 20 else (900, 1800))
        out = []
        for f in range(nfr):
            if lv[f] < 0.10: k = "closed"
            elif lv[f] < 0.38: k = "slight"
            elif cen[f] > c_hi: k = "ee"
            elif cen[f] < c_lo: k = "oh"
            else: k = "ah"
            out.append(k)
        for f in range(1, nfr - 1):                        # no single-frame flickers
            if out[f] != out[f - 1] and out[f] != out[f + 1] and out[f - 1] == out[f + 1]: out[f] = out[f - 1]
        return out

    def frame(self, fi, out=None):
        import cv2
        f = self.base.copy() if out is None else np.copyto(out, self.base) or out
        a, b, c, d = self.mb
        k, kp = self.track[fi], self.track[fi - 1] if fi else self.track[0]
        m = self.mouth[k] if k == kp else 0.6 * self.mouth[k] + 0.4 * self.mouth[kp]   # soften shape changes
        reg = f[a:b, c:d].astype(np.float32)
        f[a:b, c:d] = (reg * (1 - self.mmask) + m * self.mmask).astype(np.uint8)
        bl = self.blinks.get(fi)
        if bl:
            a, b, c, d = self.eb
            reg = f[a:b, c:d].astype(np.float32); al = self.emask * bl
            f[a:b, c:d] = (reg * (1 - al) + self.eyes * al).astype(np.uint8)
        # gentle breathing: a slow 0.4% rise of everything above the desk line, anchored at the bottom
        t = fi / self.fps; sc = 1 + 0.004 * (0.5 - 0.5 * np.cos(2 * np.pi * t / 4.6))
        M = np.float32([[1, 0, 0], [0, sc, self.H * (1 - sc)]])
        return cv2.warpAffine(f, M, (self.W, self.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
