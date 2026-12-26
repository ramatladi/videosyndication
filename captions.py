"""Captions of the narrator's words, a few at a time (Sello, 25 Dec 2026: "make captions, except where destructive").

The same rules as daily-brand-videos/scripts/v3/captions.py. Only for pictures with a free strip to write on: a caption may never cover
a product, its label, a job fact, a diagram or a page. Which channels have them: VIDEO_STANDARD.md. No caption files are uploaded.
"""
import re


def spread(start, end, text):
    """[(start, end, sentence)] for a paragraph spoken in one go: each sentence gets the share of the time its letters take."""
    lines = re.split(r"(?<=[a-z0-9)\"'’”][.?!])\s+(?=[A-Z0-9\"'“])", " ".join(text.split()))
    whole, clock, found = sum(len(line) + 1 for line in lines), start, []
    for line in lines:
        until = clock + (end - start) * (len(line) + 1) / whole
        found.append((clock, until, line))
        clock = until
    return found


def pieces(line, letters):
    """The sentence in readable pieces; a break after a comma is preferred, and no single short word is left for last."""
    out, now = [], []
    for word in line.split():
        if now and len(" ".join([*now, word])) > letters:
            out.append(now)
            now = []
        now.append(word)
        if word[-1] in ",;:" and len(" ".join(now)) >= letters * 0.6:
            out.append(now)
            now = []
    if now:
        if out and len(now) == 1 and len(out[-1]) > 2:
            now.insert(0, out[-1].pop())
        out.append(now)
    return [" ".join(words) for words in out]


def cues(start, end, text, letters):
    """[(start, end, words on screen)] for one spoken paragraph."""
    found = []
    for first, last, line in spread(start, end, text):
        parts = pieces(line, letters)
        whole, clock = sum(len(part) + 1 for part in parts), first
        for part in parts:
            until = clock + (last - first) * (len(part) + 1) / whole
            found.append((clock, until, part))
            clock = until
    return found


def stamp(seconds):
    hundredths = round(seconds * 100)
    return f"{hundredths // 360000}:{hundredths // 6000 % 60:02}:{hundredths // 100 % 60:02}.{hundredths % 100:02}"


def ass(frame, strip, found, size=96, font="Inter", on_light=False):
    """An ASS script that writes `found` inside `strip` (left, top, right, bottom) of a `frame` (width, height): dark letters on a light
    strip, white ones with a dark edge on any other."""
    (width, height), (left, top, right, bottom) = frame, strip
    ink, edge = ("&H00231A16", "&H00FFFFFF") if on_light else ("&H00FFFFFF", "&H00211511")
    safe = lambda text: re.sub(r"[{}\\\r\n]+", " ", text)
    middle = (left + right) // 2, (top + bottom) // 2
    return "\n".join([
        "[Script Info]", "ScriptType: v4.00+", f"PlayResX: {width}", f"PlayResY: {height}", "WrapStyle: 0", "ScaledBorderAndShadow: yes", "",
        "[V4+ Styles]", "Format: Name, Fontname, Fontsize, PrimaryColour, OutlineColour, BackColour, Bold, BorderStyle, Outline, Shadow, Alignment, "
        "MarginL, MarginR, MarginV",
        f"Style: Words,{font},{size},{ink},{edge},{edge},-1,1,{size // 16},0,5,{left},{width - right},0", "",
        "[Events]", "Format: Layer, Start, End, Style, Text",
        *(f"Dialogue: 0,{stamp(start)},{stamp(end)},Words,{{\\pos({middle[0]},{middle[1]})}}{safe(text)}" for start, end, text in found), ""])
