#!/usr/bin/env python3
"""Add this run's newly staged items to the newest media branch.

    python3 onlynerds/merge_staged.py STAGED/onlynerds FRESH/onlynerds

On 26 Dec 2026 a review was saved while a build was rendering. Both had changed manifest.json, the rebase stopped and an hour of rendering was
lost. An item already in the fresh copy is never touched, so a review, a hold or an upload recorded meanwhile always wins.
"""
import json, shutil, sys
from pathlib import Path

LISTS = {'manifest.json': 'slug', 'receipt-ledger.json': 'manifest_slug'}


def merge(staged, fresh):
    added = []
    for day in sorted(d for d in staged.iterdir() if d.is_dir()):
        target = fresh / day.name
        target.mkdir(parents=True, exist_ok=True)
        for name, key in LISTS.items():
            mine, theirs = day / name, target / name
            if not mine.exists():
                continue
            if not theirs.exists():
                shutil.copy(mine, theirs)
                added += [it[key] for it in json.loads(mine.read_text())['items'] if name == 'manifest.json']
                continue
            data = json.loads(theirs.read_text())
            known = {it.get(key) for it in data['items']}
            new = [it for it in json.loads(mine.read_text())['items'] if it.get(key) not in known]
            if new:
                data['items'] += new
                theirs.write_text(json.dumps(data, indent=1, ensure_ascii=False))
                added += [it[key] for it in new if name == 'manifest.json']
        mine, theirs = day / 'qc-failures.json', target / 'qc-failures.json'
        if mine.exists():
            shutil.copy(mine, theirs)
        elif theirs.exists():
            theirs.unlink()
    return added


if __name__ == '__main__':
    print('added to the newest media branch:', ', '.join(merge(Path(sys.argv[1]), Path(sys.argv[2]))) or 'nothing new')
