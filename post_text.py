#!/usr/bin/env python3
"""The YouTube post text of a cartoon or Best Earthly Memes item: its description, then everything that is said in it,
then the hashtags (Sello, 24 Dec 2026: every video and Short carries its full script in the description).

usage: python3 post_text.py episodes/epNNN.json | bem/specs/bemNNN.json   -> prints the text; exit 1 if it cannot fit
YouTube allows 5,000 bytes and the words are never cut, so a script that does not fit must be shortened before rendering.
"""
import json, sys

LIMIT = 5000


def spoken(ep):
    """Lines as said: "Name: words" in a dialogue, plain sentences when one narrator tells the story."""
    narrators = {c['id'] for c in ep['cast'] if c.get('kind') == 'narrator'}
    names = {c['id']: c.get('name') or c['id'].title() for c in ep['cast']}
    turns = []
    for line in ep['lines']:
        who = tuple(line['spk']) if isinstance(line['spk'], list) else (line['spk'],)   # a list speaks together
        text = ' '.join(str(line.get('text', '')).split())
        if not text:
            continue
        if turns and turns[-1][0] == who and not narrators.issuperset(who):
            turns[-1][1] += ' ' + text
        else:
            turns.append([who, text])
    return [text if narrators.issuperset(who) else f"{' and '.join(names.get(w, w) for w in who)}: {text}" for who, text in turns]


def build(ep):
    blocks = ep.get('description', '').strip().split('\n\n')
    tags = blocks.pop() if blocks and blocks[-1].startswith('#') else ''
    speakers = {w for l in ep['lines'] for w in (l['spk'] if isinstance(l['spk'], list) else [l['spk']])}
    story = all(c.get('kind') == 'narrator' for c in ep['cast'] if c['id'] in speakers)
    said = ('Full story\n' if story else 'Full dialogue\n') + '\n'.join(spoken(ep))
    text = '\n\n'.join(b for b in [*blocks, said, tags] if b).replace('<', '').replace('>', '')
    size = len(text.encode())
    if size > LIMIT:
        raise SystemExit(f'POST TEXT TOO LONG: {size} of {LIMIT} bytes. Shorten the lines; never cut the text in the description.')
    return text


if __name__ == '__main__':
    print(build(json.load(open(sys.argv[1]))))
