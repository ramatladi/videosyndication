#!/usr/bin/env python3
"""Time a song's lyrics for the on-screen karaoke in Shorts (GUIDE "Lyrics on screen").

Input: the spec (its source.lyrics are what we wrote) and the word timings Creative Claw's
transcribe (ElevenLabs Scribe) returned for spec.source.audio_url.

We walk the sung words in order. Where a run of them matches one of our written lines
(fuzzy, so "stole" for "spilled" still matches), the screen shows the WRITTEN line, timed by
the sung words. Repeated choruses and extra hook lines match again each time they are sung.
Sung phrases that match no written line (ad-libs) are shown as heard, grouped by pauses.

Writes spec["lyric_timing"] = [{"s", "e", "words": [[text, s, e], ...]}] on the SOURCE timeline;
song_release.py shifts it by the master's cut_start_s when it builds the Short.

  python3 mirage/lyrics_align.py --spec mirage/songs/mtr058.json --words <word-timings JSON URL or file>
"""
import argparse, json, re, subprocess, sys
from difflib import SequenceMatcher

GAP = 0.75      # a pause this long ends an unmatched phrase
MAXW = 8        # ...and so does this many words
MIN_RATIO = 0.62


def norm(w): return re.sub(r"[^a-z0-9']", '', w.lower()).strip("'")


def written_lines(lyrics):
    out = []
    for ln in (lyrics or '').splitlines():
        ln = ln.strip()
        if not ln or re.fullmatch(r'\[.*\]', ln) or re.fullmatch(r'\(.*\)', ln): continue
        ln = re.sub(r'\s*\[[^\]]*\]\s*', ' ', ln).strip()          # inline tags
        toks = ln.split(); keys = [norm(t) for t in toks]
        if any(keys): out.append((toks, keys))
    seen, uniq = set(), []
    for toks, keys in out:
        k = ' '.join(keys)
        if k not in seen: seen.add(k); uniq.append((toks, keys))
    return uniq


def load_words(src):
    if re.match(r'https?://', src):
        d = json.loads(subprocess.run(['curl', '-sSLf', '--retry', '5', src], capture_output=True, check=True).stdout)
    else:
        d = json.load(open(src))
    ws = d['words'] if isinstance(d, dict) else d
    return [{'t': w['text'], 'k': norm(w['text']), 's': float(w['start']), 'e': float(w['end'])}
            for w in ws if w.get('type', 'word') == 'word' and norm(w['text'])]


def align(words, lines):
    out, i, buf = [], 0, []

    def flush():
        if buf: out.append({'s': buf[0]['s'], 'e': buf[-1]['e'], 'words': [[w['t'], w['s'], w['e']] for w in buf], 'written': False})
        buf.clear()

    while i < len(words):
        best = (0, None, 0)
        for toks, keys in lines:
            n = len(keys)
            for m in {n - 1, n, n + 1}:
                if m < 2 or i + m > len(words): continue
                seg = [w['k'] for w in words[i:i + m]]
                if words[i + m - 1]['s'] - words[i]['e'] > 2.5 * m: continue          # spans a long instrumental gap
                r = SequenceMatcher(None, seg, keys).ratio()
                if r > best[0] + 1e-9 or (abs(r - best[0]) < 1e-9 and m > best[2]): best = (r, (toks, keys), m)
        if best[0] >= MIN_RATIO:
            flush()
            (toks, keys), m = best[1], best[2]
            seg = words[i:i + m]
            # map each written word to a sung word: equal words by content, the rest proportionally
            sm = SequenceMatcher(None, keys, [w['k'] for w in seg]); mp = {}
            for a, b, size in sm.get_matching_blocks():
                for j in range(size): mp[a + j] = b + j
            ws = []
            for j, t in enumerate(toks):
                b = mp.get(j, min(len(seg) - 1, round(j * (len(seg) - 1) / max(1, len(toks) - 1))))
                ws.append([t, seg[b]['s'], seg[b]['e']])
            for j in range(1, len(ws)):                                               # keep times monotonic
                ws[j][1] = max(ws[j][1], ws[j - 1][1]); ws[j][2] = max(ws[j][2], ws[j][1])
            out.append({'s': seg[0]['s'], 'e': seg[-1]['e'], 'words': ws, 'written': True})
            i += m
        else:
            if buf and (words[i]['s'] - buf[-1]['e'] > GAP or len(buf) >= MAXW): flush()
            buf.append(words[i]); i += 1
    flush()
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--spec', required=True); ap.add_argument('--words', required=True)
    a = ap.parse_args()
    spec = json.load(open(a.spec))
    lines = written_lines((spec.get('source') or {}).get('lyrics') or spec.get('lyrics'))
    if not lines: sys.exit('REFUSED: the spec has no written lyrics (source.lyrics)')
    words = load_words(a.words)
    if len(words) < 20: sys.exit(f'REFUSED: only {len(words)} sung words in the transcript: is this the right audio?')
    tl = align(words, lines)
    for x in tl:
        x['s'] = round(x['s'], 2); x['e'] = round(x['e'], 2); x['words'] = [[t, round(s, 2), round(e, 2)] for t, s, e in x['words']]
    spec['lyric_timing'] = tl
    json.dump(spec, open(a.spec, 'w'), indent=1, ensure_ascii=False)
    w = sum(x['written'] for x in tl)
    print(json.dumps({'lines': len(tl), 'written_lines_matched': w, 'adlib_lines': len(tl) - w,
                      'first': tl[0]['s'], 'last': tl[-1]['e']}))
    if w < len(tl) * 0.6: print('warning: under 60% of sung lines match the written lyrics: check the transcript is of this song')


if __name__ == '__main__':
    main()
