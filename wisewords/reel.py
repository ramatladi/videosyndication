"""Scene reel for Wise Words (Sello, 10 Dec 2026): Marco on the move instead of the studio desk.

Marco tells the story over a sequence of short scene clips from wisewords/host/scenes.json (walking, driving, on a
plane, at the beach, a dealership, a mansion, a boutique, and with his wife, son or daughter). His mouth is hidden in
every clip (side view, back view or a face scarf), so nothing needs lip-sync. Each shot plays one clip once (about
7 s) and cross-fades into the next; a clip used again in the same episode is mirrored and framed tighter so it
reads as a new angle. A segment with "scene": "<family member>" opens on that family scene, and every line spoken
by a family member plays over their scene.

Tall (9:16) output fills the frame. Wide (16:9) output (the regular YouTube video) uses each scene's own 16:9 clip
("wide" in scenes.json, Sello 11 Dec 2026) and fills the frame with it; a scene that has no wide clip yet falls back
to its 9:16 clip in the middle over a blurred, darkened copy of itself. No text is ever drawn.
"""
import json, os, random, urllib.request
import cv2, numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
CFG_PATH = os.path.join(HERE, "host", "scenes.json")
XFADE = 0.5          # seconds of cross-fade between shots
SHOT = 7.0           # target seconds per shot (clips are ~8 s)


def config():
    return json.load(open(CFG_PATH)) if os.path.exists(CFG_PATH) else None


def text_of(line):
    return line if isinstance(line, str) else line["text"]


def who_of(line):
    return "marco" if isinstance(line, str) else line.get("who", "marco")


def entries(value):
    """A scenes.json value is a URL, a {"url", "start", "end", "branded", "wide", "wide_start", "wide_end"} object,
    or a list of either. "wide" is the 16:9 version of the same scene; "start"/"end" trim only the 9:16 clip and
    "wide_start"/"wide_end" only the 16:9 one."""
    items = value if isinstance(value, list) else [value]
    return [{"url": it} if isinstance(it, str) else dict(it) for it in items]


def local_path(work, url):
    return os.path.join(work, "scene_" + os.path.basename(url.split("?")[0]))


def all_urls(cfg):
    """Every clip URL in scenes.json (9:16 and 16:9), for prefetching."""
    out = []
    for group in ("solo", "family"):
        for value in (cfg or {}).get(group, {}).values():
            for e in entries(value):
                out += [u for u in (e.get("url"), e.get("wide")) if u]
    return list(dict.fromkeys(out))


class Clip:
    def __init__(self, path, start=0.0, end=None, branded=False):
        cap = cv2.VideoCapture(path)
        fps = cap.get(cv2.CAP_PROP_FPS) or 24.0
        frames = []                                    # kept as JPEG bytes: 11 raw clips would need ~6 GB
        while True:
            ok, f = cap.read()
            if not ok: break
            frames.append(cv2.imencode(".jpg", f, [cv2.IMWRITE_JPEG_QUALITY, 94])[1].tobytes())
        cap.release()
        frames = frames[int(start * fps): int(end * fps) if end else None]   # only the usable part of the clip
        if len(frames) < fps * 3: raise RuntimeError(f"only {len(frames)} frames read from {path}")
        self.branded = branded                         # carries logos or words: never mirror it
        self.frames, self.fps = frames, fps
        self.dur = len(frames) / fps
        self._last = (-1, None)

    def at(self, t):
        i = min(len(self.frames) - 1, max(0, int(t * self.fps)))
        if self._last[0] != i:
            self._last = (i, cv2.imdecode(np.frombuffer(self.frames[i], np.uint8), cv2.IMREAD_COLOR))
        return self._last[1]


class Reel:
    def __init__(self, fmt, W, H, fps, total, segments, seg_starts, lines, work, seed=0, shot=None):
        self.SHOT = shot or SHOT                       # a Short changes picture about every 4 s
        self.cfg, self.fmt, self.W, self.H, self.FPS = config(), fmt, W, H, fps
        self.clips, self.variants = {}, {}
        for group in ("solo", "family"):
            for name, value in self.cfg[group].items():
                for i, e in enumerate(entries(value)):
                    key = name if i == 0 else f"{name}~{i}"
                    if fmt == "wide" and e.get("wide"):        # the scene's own 16:9 clip fills the YouTube frame
                        url, start, end = e["wide"], e.get("wide_start", 0.0), e.get("wide_end")
                    else:
                        url, start, end = e["url"], e.get("start", 0.0), e.get("end")
                    dst = local_path(work, url)
                    if not os.path.exists(dst) or os.path.getsize(dst) == 0:
                        part = f"{dst}.{os.getpid()}.part"   # tall and wide render in parallel: never read a half file
                        urllib.request.urlretrieve(url, part)
                        os.replace(part, dst)
                    self.clips[key] = Clip(dst, start, end, e.get("branded", False))
                    self.variants.setdefault(name, []).append(key)
        self.shots = self._plan(total, segments, seg_starts, lines, seed)

    def _plan(self, total, segments, seg_starts, lines, seed):
        rng = random.Random(seed)
        solo = list(self.cfg["solo"])
        # Every episode opens on the next scene in the library, so neighbouring uploads never share a cover
        # (24 Dec 2026: two videos in a row showed the same skydive).
        opener = solo.pop(seed % len(solo)); rng.shuffle(solo); solo.insert(0, opener)
        # time ranges that must show a family scene: lines spoken by a family member
        fam_lines = [(l["start"], l["end"], l["who"]) for l in lines if l.get("who", "marco") != "marco"]
        seg_scene = [s.get("scene") for s in segments]
        seg_ends = seg_starts[1:] + [total]
        shots, t, si_solo, used, last = [], 0.0, 0, {}, None
        while t < total - 0.5:
            si = max(i for i, s in enumerate(seg_starts) if s <= t + 0.01)
            name = None
            cut = None
            for a, b, who in fam_lines:                       # a family member speaks during this shot
                if a < t + self.SHOT + 1.0 and b > t and who in self.clips and who != last:
                    if a - t > 2.5: cut = a - 0.5             # too early: show something else, then cut to them as they speak
                    else: name = who
                    break
            if name is None and cut is None and seg_scene[si] in self.clips and t - seg_starts[si] < self.SHOT and seg_scene[si] != last:
                name = seg_scene[si]                          # the segment opens on its family scene
            # never the same scene twice in a row (a cross-fade into its own mirror ghosts)
            if name is None:
                name = solo[si_solo % len(solo)]; si_solo += 1
                if name == last: name = solo[si_solo % len(solo)]; si_solo += 1
            n = used.get(name, 0); used[name] = n + 1
            vs = self.variants.get(name, [name])
            key = vs[n % len(vs)]                             # family members with several scenes take turns
            clip = self.clips[key]
            length = max(2.0, min(clip.dur - 0.15, self.SHOT + XFADE))
            # a long clip starts somewhere new each time it is used
            span = max(0.0, clip.dur - 0.15 - length)
            offset = span * ((n * 0.618) % 1.0) if span > 1.0 else 0.0
            # snap a shot boundary to the next segment start when it is close, so chapters change scene
            nxt = min([e for e in seg_ends if e > t + 3.0] or [total])
            if 0 < nxt - t < length + 2.0 and nxt - t > 3.0: length = min(length, nxt - t + XFADE)
            if cut is not None: length = min(length, cut - t + XFADE)
            shots.append({"name": key, "start": t, "len": length, "offset": offset,
                          "mirror": n % 2 == 1 and not clip.branded, "zoom": 1.0 + 0.08 * (n % 3)})
            last = name
            t += length - XFADE
        shots[-1]["len"] = max(shots[-1]["len"], total - shots[-1]["start"] + 0.1)
        return shots

    def _shot_frame(self, sh, tt):
        clip = self.clips[sh["name"]]
        local = sh.get("offset", 0.0) + (tt - sh["start"]) * min(1.0, (clip.dur - 0.15) / max(sh["len"], 0.01))  # slow down if a shot runs long
        f = clip.at(local)
        if sh["mirror"]: f = cv2.flip(f, 1)
        p = (tt - sh["start"]) / max(sh["len"], 0.01)
        z = sh["zoom"] + 0.04 * p                      # gentle push-in on every shot
        h, w = f.shape[:2]; cw, ch = w / z, h / z
        x0, y0 = int((w - cw) / 2), int((h - ch) / 2 - 0.03 * h * (z - 1))
        y0 = max(0, min(h - int(ch), y0))
        return f[y0:y0 + int(ch), x0:x0 + int(cw)]

    def _place(self, f):
        h, w = f.shape[:2]
        if self.fmt == "tall" or (w > h) == (self.W > self.H):   # clip already has the output's shape: fill the frame
            s = max(self.W / w, self.H / h)
            if abs(w * s - self.W) > 2 or abs(h * s - self.H) > 2:   # cover, centred, if the ratio is a little off
                cw, ch = int(round(self.W / s)), int(round(self.H / s))
                x0, y0 = (w - cw) // 2, (h - ch) // 2
                f = f[y0:y0 + ch, x0:x0 + cw]
            return cv2.resize(f, (self.W, self.H), interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC)
        # wide: 9:16 clip centred over a blurred, darkened copy that covers the frame
        h, w = f.shape[:2]
        fg_h = self.H; fg_w = int(round(w * fg_h / h / 2) * 2)
        fg = cv2.resize(f, (fg_w, fg_h), interpolation=cv2.INTER_AREA)
        sw = 192; sh_ = int(sw * h / w)
        small = cv2.resize(f, (sw, sh_), interpolation=cv2.INTER_AREA)
        cy = (sh_ - 108) // 2
        small = small[max(0, cy):max(0, cy) + 108]
        bg = cv2.GaussianBlur(small, (0, 0), 6)
        bg = (cv2.resize(bg, (self.W, self.H), interpolation=cv2.INTER_LINEAR) * 0.6).astype(np.uint8)
        x = (self.W - fg_w) // 2
        bg[:, x:x + fg_w] = fg
        return bg

    def frame(self, tt):
        cur = [s for s in self.shots if s["start"] <= tt < s["start"] + s["len"]]
        if not cur: cur = [self.shots[-1]]
        if len(cur) >= 2:                               # cross-fade between the two overlapping shots
            a, b = cur[-2], cur[-1]
            k = min(1.0, max(0.0, (tt - b["start"]) / XFADE))
            fa, fb = self._place(self._shot_frame(a, tt)), self._place(self._shot_frame(b, tt))
            f = cv2.addWeighted(fa, 1 - k, fb, k, 0)
        else:
            f = self._place(self._shot_frame(cur[0], tt))
        return Image.fromarray(cv2.cvtColor(f, cv2.COLOR_BGR2RGB))
