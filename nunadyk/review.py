#!/usr/bin/env python3
"""Release or refuse staged Nuna Gaming Did you know? videos after the accuracy review (same rule as Only Nerds, Sello 12 Dec 2026).

Every staged item waits with "status": "hold", "review": "pending"; the hourly upload never touches it until the
daily task's independent reviewer has checked the real 4K frames of each scene against what is said at that moment.

    python3 nunadyk/review.py MEDIA_CHECKOUT list
    python3 nunadyk/review.py MEDIA_CHECKOUT approve SLUG --notes "accurate, clear, helpful"
    python3 nunadyk/review.py MEDIA_CHECKOUT reject SLUG --notes "scene 4: gap too small to see"

approve -> "status": "ready" (uploads at its slot, or now if the slot has passed); reject -> "status": "rejected"
(never uploads; fix the plan and push it again with "rev" raised). Commit and push the media branch afterwards.
"""
import argparse, datetime as dt, json, sys
from pathlib import Path

SAST = dt.timezone(dt.timedelta(hours=2))


def manifests(media):
    for m in sorted((Path(media) / 'nunadyk').glob('*/manifest.json')):
        yield m, json.loads(m.read_text())


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('media'); ap.add_argument('action', choices=['list', 'approve', 'reject'])
    ap.add_argument('slug', nargs='?'); ap.add_argument('--notes', default='')
    a = ap.parse_args()
    if a.action == 'list':
        for m, M in manifests(a.media):
            for it in M['items']:
                print(f"{it['slug']:<32} {it['status']:<9} review={it.get('review', '-'):<8} {it['slot_sast']}  {it['title']}")
        return
    if not a.slug or not a.notes.strip():
        sys.exit('approve/reject need a slug and --notes')
    for m, M in manifests(a.media):
        for it in M['items']:
            if it['slug'] == a.slug:
                if it['status'] not in ('hold', 'ready', 'rejected'):
                    sys.exit(f"{a.slug} is {it['status']}; nothing changed")
                it['status'] = 'ready' if a.action == 'approve' else 'rejected'
                it['review'] = 'passed' if a.action == 'approve' else 'failed'
                it['review_notes'] = a.notes.strip()[:500]
                it['reviewed_at'] = dt.datetime.now(SAST).isoformat(timespec='minutes')
                m.write_text(json.dumps(M, indent=1, ensure_ascii=False))
                print(f"{a.slug}: {it['status']}")
                return
    sys.exit(f'{a.slug} not found')


if __name__ == '__main__':
    main()
