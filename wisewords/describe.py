#!/usr/bin/env python3
"""Build the post descriptions for a Wise Words episode: the FULL story as
Marco tells it (Sello, 10 Dec 2026), then the episode's hashtags.

usage: python3 wisewords/describe.py wisewords/episodes/wwNNN.json
prints JSON: {"youtube": <full story, under 5000 chars>,
              "social":  <full story if it fits 2,200 chars (TikTok/Instagram
                          limit), else the story cut at a paragraph with a
                          pointer to the full version on YouTube>}
"""
import json, re, sys

WHO = {"wife": "Marco's wife", "son": "Marco's son", "daughter": "Marco's daughter"}


def line_text(ln):
    if isinstance(ln, dict):
        who = WHO.get(ln.get("who", ""), ln.get("who", "").title())
        return f'{who} asks: "{ln["text"]}"'
    return ln


def paragraphs(ep):
    out = []
    for seg in ep["segments"]:
        quote = (seg.get("quote") or "").strip()
        parts = []
        for ln in seg.get("lines", []):
            t = line_text(ln).strip()
            if quote and isinstance(ln, str) and t.rstrip(".!?\"") == quote.rstrip(".!?\""):
                t = f'"{quote}"'
            parts.append(t)
        text = " ".join(parts)
        head = seg.get("head", "")
        m = re.match(r"CHAPTER\s+(\d+):\s*(.*)", head, re.I)
        if m:
            text = f"Chapter {m.group(1)}: {m.group(2).title()}\n{text}"
        out.append(text)
    return out


def tags_of(ep):
    return " ".join(re.findall(r"#\w+", ep.get("description", ""))) or "#wisewords #storytime #lifelessons"


def check_authors(ep, text):
    """Never name who said a quote (Sello, 10 Dec 2026), same test as render.py."""
    bad = []
    for seg in ep["segments"]:
        a = re.sub(r"\(.*?\)", "", seg.get("author") or "").strip()
        if not a or a.lower() in ("wise words", "marco reyes"):
            continue
        for n in {a, a.split()[-1]}:
            if len(n) > 2 and re.search(r"\b" + re.escape(n) + r"\b", text):
                bad.append(n)
    if bad:
        raise SystemExit("QUOTE SOURCE REVEALED in description: " + ", ".join(sorted(set(bad))))


def build(ep, check=True):
    paras = paragraphs(ep)
    tags = tags_of(ep)
    youtube = "\n\n".join(paras + [tags])
    if len(youtube) > 4900:
        raise SystemExit(f"description too long for YouTube: {len(youtube)} chars")
    social = youtube
    if len(social) > 2200:
        tail = "\n\n...The full story is in the description on YouTube: @MrWiseWords\n\n" + tags
        keep = []
        for p in paras:
            if len("\n\n".join(keep + [p])) + len(tail) > 2200:
                break
            keep.append(p)
        social = "\n\n".join(keep) + tail
    if check:
        check_authors(ep, youtube)
    return {"youtube": youtube, "social": social}


if __name__ == "__main__":
    ep = json.load(open(sys.argv[1]))
    print(json.dumps(build(ep, check="--no-author-check" not in sys.argv), ensure_ascii=False, indent=1))
