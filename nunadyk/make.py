#!/usr/bin/env python3
"""Make a 4K Nuna Gaming "Did you know?" video from a scene plan.

Sello, 14 Dec 2026: publish videos about the content of https://nunagaming.com/did-you-know/ (daily facts and
quizzes for primary school, high school, university and working life) to the Nuna Gaming YouTube channel
(@NunaGamingOfficial): one Short and one regular video a day.

It reuses the Only Nerds engine (onlynerds/make.py + nerd3d.py: code-drawn 3D scenes, Kokoro narration, 4K,
narrator only) with Nuna Gaming's own identity: the official Nuna Gaming logo, its own title and outro cards, and
two quiz scenes ("quiz": the question with its four answers on cards; "reveal": the right answer lit up).

Usage: python3 nunadyk/make.py PLAN.json OUT_DIR   (PREVIEW=1 renders at one-third size)
Output: OUT_DIR/video.mp4, OUT_DIR/thumbnail.jpg, OUT_DIR/meta.json
"""
import math, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "onlynerds"))
import importlib.util  # noqa: E402
import nerd3d as N  # noqa: E402

_spec = importlib.util.spec_from_file_location("onlynerds_make", HERE.parent / "onlynerds" / "make.py")
M = importlib.util.module_from_spec(_spec)  # the Only Nerds engine's make.py, loaded under its own name
_spec.loader.exec_module(M)

HANDLE = "@NunaGamingOfficial"
SITE = "https://nunagaming.com/did-you-know/"
CORNER = "nuna/wordmark-white.png"
AUDIENCE = {"primary": "Primary school", "high-school": "High school", "university": "University",
            "working": "Working life"}
ACCENT = {"primary": "amber", "high-school": "cyan", "university": "violet", "working": "green"}

# Nuna Gaming identity: its own brand folder, and every corner logo the engine asks for becomes Nuna's wordmark
N.BRAND_DIR = HERE / "brand"
_screen_logo = N.Renderer.screen_logo


def _logo(self, name, x, y, height, alpha=1.0):
    if name.startswith("onlynerds/"):
        name, height = CORNER, height * 1.5  # the Nuna wordmark has two lines: larger so GAMING reads on phones
    _screen_logo(self, name, x, y, height, alpha)


N.Renderer.screen_logo = _logo

_auto_fit = N.Renderer.auto_fit


def _fresh_fit(self, fn, dur, p, samples=14):
    """Forget the previous scene's fit box first: the title card's small box was squeezing the scene after it."""
    self.fit_box = None
    _auto_fit(self, fn, dur, p, samples)


N.Renderer.auto_fit = _fresh_fit


def s_title(R, t, dur, p):
    """Opening card: the Nuna Gaming badge, a ring of bright spheres, "Did you know?" and the title."""
    R.set_camera(yaw=0.35 * t, pitch=0.32, dist=6.4)
    wide = R.W >= R.H
    k = N.grow(t, 0, 1.2)
    acc = p.get("accent", "amber")
    n = 72
    for i in range(n):
        a = 2 * math.pi * i / n + 0.2 * t
        rr = 1.9 + 0.08 * math.sin(4 * a + 1.5 * t)
        R.sphere((rr * math.cos(a), 0.18 * math.sin(3 * a + t), rr * math.sin(a)), 0.045,
                 [acc, "blue", "white"][i % 3], 0.9 * k, glow=(i % 6 == 0))
    y = 0.30 if wide else 0.27
    R.screen_logo("nuna/badge-1024.png", 0.5, y, 0.30 if wide else 0.17, N.grow(t, 0.1, 0.7))
    R.fit_box = (0.05, 0.12, 0.95, 0.50) if wide else (0.06, 0.15, 0.84, 0.40)
    R.screen_text("DID YOU KNOW?", 0.5, 0.58 if wide else 0.46, 0.06, acc, N.grow(t, 0.5), pill=False, weight="Bold")
    R.screen_text(p.get("field", "").upper(), 0.5, 0.66 if wide else 0.515, 0.03, "white", N.grow(t, 0.7), pill=False,
                  weight="SemiBold")
    R.screen_text(p.get("title", ""), 0.5, 0.77 if wide else 0.61, 0.05 if wide else 0.056, "white", N.grow(t, 0.9),
                  weight="Bold", max_width=0.8 if wide else 0.74)


def s_outro(R, t, dur, p):
    """Closing card: the badge, the site address and the channel handle."""
    R.set_camera(yaw=0.25 * t, pitch=0.25, dist=6)
    for i in range(60):
        a = 2 * math.pi * i / 60 + 0.3 * t
        R.sphere((1.5 * math.cos(a), 0.2 * math.sin(2 * a + t * 0.5), 1.5 * math.sin(a)), 0.04,
                 N.SEQ[i % 3], 0.8)
    wide = R.W >= R.H
    y = R.cy / R.H
    R.screen_logo("nuna/badge-1024.png", 0.5, y, 0.30 if wide else 0.17, N.grow(t, 0, 0.8))
    R.fit_box = (0.25 if wide else 0.06, y - (0.22 if wide else 0.12), 0.75 if wide else 0.84, y + (0.22 if wide else 0.12))
    R.screen_text("nunagaming.com", 0.5, y + (0.27 if wide else 0.15), 0.05, "white", N.grow(t, 0.4), pill=True,
                  weight="Bold")
    R.screen_text(HANDLE, 0.5, y + (0.36 if wide else 0.205), 0.032, "grey", N.grow(t, 0.7), weight="SemiBold")


def _timer(R, t, dur, p, frac):
    """A small 3D countdown ring at the top of a quiz card (keeps the picture moving)."""
    wide = R.W >= R.H
    R.set_camera(yaw=0.0, pitch=0.25 + 0.04 * math.sin(t), dist=15)
    acc = p.get("accent", "amber")
    m = 40
    for i in range(m):
        a = 2 * math.pi * i / m
        on = i / m <= frac
        # running lights: a swell travels round the ring, so a long card never looks (or measures) frozen
        swell = max(0.0, math.sin(4 * a - 4.0 * t))
        R.sphere((0.9 * math.sin(a), 0.9 * math.cos(a), 0), (0.065 + 0.055 * swell) if on else 0.05 + 0.055 * swell,
                 acc if on else "grey", 1.0 if on else 0.4 + 0.5 * swell, glow=on and swell > 0.8)
    R.sphere((0, 0, 0), 0.34 + 0.12 * math.sin(3 * t), p.get("center", "blue"), glow=True)
    R.fit_box = (0.40, 0.09, 0.60, 0.25) if wide else (0.27, 0.12, 0.63, 0.215)


def _cards(R, t, p, reveal):
    wide = R.W >= R.H
    opts = [str(x) for x in (p.get("options") or [])][:4]
    ans = int(p.get("answer", -1))
    # a long question on a phone card wraps to four lines: slightly smaller, so it never touches the countdown ring
    qlen = len(p.get("question", ""))
    q_size = 0.058 if wide else (0.062 if qlen <= 42 else (0.050 if qlen <= 80 else 0.042))
    # extra lines grow upwards too: sit a long question a little lower for a clear gap under the ring
    tall = len(p.get("question", "")) > (80 if wide else 42)
    q_y = (0.36 if tall else 0.35) if wide else (0.284 if tall else 0.275)
    # a very long question on a phone card (over 80 characters, five or six lines) sits lower, under the ring,
    # and the answers move down with it so nothing overlaps
    very_long = not wide and qlen > 80
    if very_long:
        q_y = 0.305
    # R.cx already centres phone cards on the safe area, so x = 0.5 (not 0.45) keeps text off its left edge
    R.screen_text(p.get("question", ""), 0.5, q_y, q_size,
                  "white", N.grow(t, 0.1, 0.5), pill=False, weight="Bold", max_width=0.84 if wide else 0.62)
    # long answers would wrap to three lines in the 2x2 grid and run into the row below: one column instead
    longest = max((len(o) for o in opts), default=0)
    one_col = wide and longest > 28
    # long answers on a phone card get a smaller pill, so it stays inside the safe area
    phone_size = 0.058 if longest <= 16 else 0.050
    # very long answers (over 56 characters) on a wide card: a smaller one-column pill keeps each on one line
    wide_size = 0.046 if longest <= 56 else 0.038
    for i, o in enumerate(opts):
        if one_col:
            x, y, mw = (0.5, 0.535 + 0.098 * i, 0.86) if longest <= 56 else (0.5, 0.52 + 0.09 * i, 0.9)
        elif wide:
            x, y, mw = (0.29 if i % 2 == 0 else 0.71), (0.56 if i < 2 else 0.73), 0.4
        else:
            x, y, mw = 0.5, (0.445 if very_long else 0.41) + (0.08 if very_long else 0.088) * i, 0.74
        color = "white"
        if reveal:
            color = "green" if i == ans else "grey"
        R.screen_text(f"{'ABCD'[i]}.  {o}", x, y, wide_size if one_col else (0.052 if wide else phone_size), color,
                      N.grow(t, 0.4 + 0.25 * i, 0.4) * (1.0 if not reveal or i == ans else 0.55),
                      pill=True, weight="Bold" if reveal and i == ans else "SemiBold", max_width=mw)


def s_quiz(R, t, dur, p):
    """Quiz question card: {"question":"..","options":[4 answers],"answer":0-3}. The narrator reads the question and
    the four answers; a ring counts down. The answer is NOT shown (the next scene, "reveal", shows it)."""
    _timer(R, t, dur, p, 1 - t / max(dur, 0.1))
    _cards(R, t, p, reveal=False)


def s_reveal(R, t, dur, p):
    """Answer card for the quiz scene just before it (same params): the right answer lit green, the others dimmed;
    the narrator says the answer and why."""
    _timer(R, t, dur, dict(p, center="green"), 1.0)
    _cards(R, t, p, reveal=True)


N.SCENES.update({"title": s_title, "outro": s_outro, "quiz": s_quiz, "reveal": s_reveal})
N.SCENE_GUIDE.update({"quiz": (s_quiz.__doc__ or "").strip().replace("\n", " "),
                      "reveal": (s_reveal.__doc__ or "").strip().replace("\n", " ")})

_validate = M.validate


def validate(plan):
    plan = dict(plan)
    plan.setdefault("outro_say", "Play free games and a new Did you know quiz every day at Nuna Gaming dot com. "
                                 "Subscribe for more.")
    fmt, title, scenes = _validate(plan)
    aud = plan.get("audience", "")
    scenes[0]["params"].update({"field": AUDIENCE.get(aud, plan.get("field", "")), "accent": ACCENT.get(aud, "amber")})
    scenes[0]["chapter"] = "Intro"
    scenes[-1]["chapter"] = "Play more at nunagaming.com"
    for s in scenes:
        if s["type"] in ("quiz", "reveal"):
            s["params"].setdefault("accent", ACCENT.get(aud, "amber"))
    return fmt, title, scenes


def describe(plan, fmt, title, scenes, total):
    """YouTube title, description (summary, chapters, full narration, links, hashtags) and tags."""
    aud = plan.get("audience", "")
    page = plan.get("page_url") or SITE
    keywords = [str(k).strip() for k in plan.get("keywords") or [] if str(k).strip()]
    seo_title = " ".join(str(plan.get("seo_title") or title).split())
    yt_title = (seo_title[:90] + (" #shorts" if fmt == "short" else ""))[:100]
    parts = [" ".join(str(plan.get("summary") or title).split())]
    if keywords:
        parts.append("In this " + ("Short" if fmt == "short" else "video") + ": " + ", ".join(keywords[:8]) + ".")
    if fmt == "long":
        ch, last = [], -99
        for s in scenes:
            if s["type"] == "reveal":  # a chapter must never open on the answer card (it would spoil the quiz)
                continue
            if s["start"] - last >= 10 or not ch:
                name = s.get("chapter") or " ".join(s["say"].split()[:6]).rstrip(",.;:") + "…"
                ch.append(f"{M.stamp(s['start'])} {name}"); last = s["start"]
        if len(ch) >= 3:
            parts.append("Chapters\n" + "\n".join(ch))
    parts.append(f"Read today's facts and take all four quizzes (primary school, high school, university and working "
                 f"life): {page}")
    parts.append("Full narration\n" + "\n\n".join(s["say"] for s in scenes))
    src = [x for x in plan.get("sources") or [] if isinstance(x, dict) and x.get("url")]
    if src:
        parts.append("Sources\n" + "\n".join(f"{x.get('name', 'Source')}: {x['url']}" for x in src[:6]))
    parts.append("Nuna Gaming: free browser games with no download, plus a new Did you know? page of facts and "
                 f"quizzes every day at https://nunagaming.com. Subscribe: https://www.youtube.com/{HANDLE}")
    tags_h = ["#DidYouKnow", "#" + "".join(AUDIENCE.get(aud, "Trivia").title().split()), "#Quiz", "#FunFacts",
              "#NunaGaming"] + (["#Shorts"] if fmt == "short" else [])
    parts.append(" ".join(tags_h[:6]))
    desc = "\n\n".join(parts)
    # The narration is never cut (Sello, 24 Dec 2026): keywords, chapters, then sources give way.
    for start in ("In this ", "Chapters\n", "Sources\n"):
        if len(desc.encode()) > 4900:
            parts = [x for x in parts if not x.startswith(start)]
            desc = "\n\n".join(parts)
    if len(desc.encode()) > 5000:
        raise SystemExit(f"DESCRIPTION TOO LONG ({len(desc.encode())} bytes): shorten the narration")
    desc = desc.replace("<", "").replace(">", "")
    tags, seen = [], set()
    for t in keywords + ["did you know", "fun facts", "trivia quiz", "general knowledge quiz",
                         AUDIENCE.get(aud, "facts").lower() + " quiz", "Nuna Gaming"]:
        t = t.replace("<", "").replace(">", "")
        if t.lower() not in seen:
            seen.add(t.lower()); tags.append(t)
    return {"title": yt_title.replace("<", "").replace(">", ""), "description": desc, "tags": tags,
            "format": fmt, "seconds": round(total, 1), "transcript": [s["say"] for s in scenes]}


# How the narrator must say a few names; only the voice uses these, all written text keeps the right spelling
SPOKEN = {"García Márquez": "Garcia Marquez", "Allende": "a yenday", "Betelgeuse": "Beetle juice",
          "Ctrl + C": "control C", "R1,210": "one thousand two hundred and ten rand",
          "1202": "twelve oh two", "1921": "nineteen twenty-one", "1922": "nineteen twenty-two",
          "1910": "nineteen ten", "1920": "nineteen twenty", "1931": "nineteen thirty-one", "1948": "nineteen forty-eight",
          "1961": "nineteen sixty-one", "1845": "eighteen forty-five", "2021": "twenty twenty-one",
          "Henry VIII": "Henry the Eighth",
          "1613": "sixteen thirteen", "1614": "sixteen fourteen",
          "1492": "fourteen ninety-two", "1582": "fifteen eighty-two", "1666": "sixteen sixty-six", "1752": "seventeen fifty-two",
          "1975": "nineteen seventy-five", "1997": "nineteen ninety-seven", "UK monetary": "U K monetary"}  # the year, as it is said
# since 1 Jan 2027 speech/ says years, rand, kings and foreign names by itself: new names go in speech/words.txt, not here
_tts = M.tts


def tts(text):
    for name, said in SPOKEN.items():
        text = text.replace(name, said)
    return _tts(text)


M.validate, M.describe, M.tts = validate, describe, tts


def _nuna_thumb(plan, tw, th):
    """Nuna Gaming thumbnail: the opening "Did you know?" card with the Nuna badge, at full brightness (as before
    25 Dec 2026). The Only Nerds engine's bright thumbnail (onlynerds/thumb.py) carries the Only Nerds wordmark."""
    import numpy as np
    from PIL import Image
    params = validate(plan)[2][0]["params"]
    T = N.Renderer(tw, th)
    T.auto_fit(N.SCENES["title"], 6, params)
    N.SCENES["title"](T, 3.0, 6, params)
    buf = np.frombuffer(T.frame(), np.uint8).reshape(th, -1)[:, : tw * 4].reshape(th, tw, 4)
    return Image.fromarray(buf[..., [2, 1, 0]].copy())


class _Thumb:
    draw = staticmethod(_nuna_thumb)


M.thumb = _Thumb

if __name__ == "__main__":
    M.main()
