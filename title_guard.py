"""Editorial check of a title and description just before upload, for every channel that yt_publish.py serves.

Fails closed on text nobody would publish on purpose: titles cut off part-way, broken or undecoded characters, impossible dates and times.
It cannot tell whether a claim is true. The same rules as scripts/v3/quality.py in daily-brand-videos; standard library only.

    python3 title_guard.py "A title" ["another" ...]      exit code 1 if any is held (for channels scheduled through Metricool)
"""
import re
import sys
import unicodedata

COUNT = re.compile(r"\s*\+\s*\d*(?:\s*more)?\s*(?:\.{2,}|…)?\s*$")
HASHTAGS = re.compile(r"(?:\s*#\w+)+\s*$")
GENERIC = re.compile(r"\s[–—-]\s(?:one\s)?(?:journal|quick)\s+tips?$", re.I)
# Words no finished title ends in.
NEVER_LAST = set("a an the and or but nor than because whose their your our its my every if while when whether although".split())
OPEN_CLAUSE = re.compile(r"\b(?:when|while|because|until) (?:the|a|an|his|her|its|their|your|this|these) [\w’'-]+$", re.I)
# The replacement character, SentencePiece's "unknown" sign, control and invisible characters, private-use code points.
BROKEN = re.compile("[\ufffd\u2047\u00ad\u200b-\u200f\u202a-\u202e\u2060-\u2064\ufeff\ue000-\uf8ff\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]")
MOJIBAKE = re.compile(r"Ã[\x80-\xbf©¨¼¶¤±³ª«®¯°²´µ¸¹º»½¾¿]|â€|Â[ £©®°·»«]|ï¿½|&(?:amp|quot|lt|gt|nbsp|#\d+);")
BAD_TIME = re.compile(r"\b(?:1[3-9]|2[0-4])(?::\d\d)?\s*(?:[ap]\.?m\b)|\b(?:[ap]\.m\.\s*){2}", re.I)
MONTHS = "January February March April May June July August September October November December".split()
BAD_DATE = re.compile(rf"\b(?:3[2-9]|[4-9]\d)(?:st|nd|rd|th)? (?:{'|'.join(MONTHS)})\b|\b(?:{'|'.join(MONTHS)}) (?:3[2-9]|[4-9]\d)\b(?!,? ?\d)|"
                      r"\b3[01] February\b|\bFebruary 3[01]\b|\b31 (?:April|June|September|November)\b|\b(?:April|June|September|November) 31\b")


def stem_of(title):
    """The headline: no hashtags, channel suffix or emoji."""
    text = HASHTAGS.sub("", title)
    text = "".join(c for c in text if unicodedata.category(c) not in ("So", "Sk", "Cs") and c not in "\u200d\ufe0f")
    return COUNT.sub("", text.strip()).strip()


def text_faults(text):
    """Broken characters anywhere in a title, script or description."""
    faults = []
    text = text.replace("\u200d", "").replace("\ufe0f", "")   # joiners inside emoji
    if found := BROKEN.search(text):
        faults.append(f"broken character U+{ord(found[0]):04X} ({unicodedata.name(found[0], 'unnamed')})")
    if found := MOJIBAKE.search(text):
        faults.append(f"wrongly decoded text {found[0]!r}")
    foreign = [c for c in text if c.isalpha() and not unicodedata.name(c, "").startswith(("LATIN", "MODIFIER", "FEMININE", "MASCULINE", "GREEK", "MICRO"))]
    if foreign:
        faults.append(f"untranslated letters {''.join(foreign[:12])!r}")
    if found := BAD_TIME.search(text):
        faults.append(f"impossible time {found[0].strip()!r}")
    if found := BAD_DATE.search(text):
        faults.append(f"impossible date {found[0]!r}")
    return faults


def title_faults(title):
    """Why this title is unfinished or unusable. Story titles may end in "Then One Moved In", so only words that never end one count."""
    faults = text_faults(title)
    if not 0 < len(title) <= 100:
        faults.append(f"{len(title)} characters, YouTube allows 100")
    if re.search(r"\.{2,}|…", title):
        faults.append("cut off with dots")
    if GENERIC.search(HASHTAGS.sub("", title).strip()):
        faults.append("generic ending instead of the subject")
    stem = GENERIC.sub("", stem_of(title)).strip()
    words = re.findall(r"[\w’'-]+", stem)
    if len(words) < 2:
        return [*faults, "no complete headline"]
    last, question = words[-1].lower(), re.match(r"(?:how|what|where|who|why|which)\b", stem, re.I) or stem.endswith("?")
    if last in NEVER_LAST:
        faults.append(f"unfinished: ends in {words[-1]!r}")
    elif not question and (found := OPEN_CLAUSE.search(stem)):
        faults.append(f"unfinished clause {found[0]!r}")
    if re.search(r"[,;:–—(/&-]$", stem):
        faults.append("unfinished: ends in punctuation")
    for left, right in ("()", "[]", "“”", "«»"):
        if stem.count(left) != stem.count(right):
            faults.append(f"unmatched {left if stem.count(left) > stem.count(right) else right}")
    if stem.count('"') % 2:
        faults.append('unmatched "')
    return faults


def item_faults(title, description):
    return list(dict.fromkeys([*title_faults(title), *(f"description: {fault}" for fault in text_faults(description))]))


if __name__ == "__main__":
    bad = 0
    for given in sys.argv[1:]:
        found = title_faults(given)
        bad += bool(found)
        print(("HOLD " if found else "ok   ") + given + ("  <-  " + "; ".join(found) if found else ""))
    sys.exit(bool(bad))
