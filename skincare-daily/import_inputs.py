"""Load a manually requested catalog snapshot without relying on browser downloads."""
import argparse
import datetime as dt
import json
import os
import re
from pathlib import Path
import tempfile

import sk


def restore(day, source, media):
    date = dt.date.fromisoformat(day)
    now = dt.datetime.now(dt.timezone.utc)
    snapshot = source / 'catalog.json'
    batch = source / day / 'plan.json'
    pictures = source / 'images.json'
    data = json.loads(snapshot.read_text())
    plan = json.loads(batch.read_text())
    age = now - dt.datetime.fromisoformat(data['fetched'])
    tomorrow = now.astimezone(dt.timezone(dt.timedelta(hours=2))).date() + dt.timedelta(days=1)
    if date != tomorrow or plan['date'] != day or not dt.timedelta(0) <= age < dt.timedelta(hours=24):
        raise ValueError('Stale or mismatched input date. Request a fresh run.')
    work = Path(sk.WORK)
    work.mkdir(parents=True, exist_ok=True)
    target = work / day
    if target.exists() or (Path(media) / 'skincare-daily' / day / 'manifest.json').exists():
        raise FileExistsError('Day already started. Check its existing files before resuming.')
    catalog = {p['handle']: p for p in data['products']}
    original = sk.WORK
    try:
        with tempfile.TemporaryDirectory(dir=work) as tmp:
            sk.WORK = tmp
            planned = sk.plan(day, str(snapshot.resolve()), media)
            if plan['items'] != planned or not planned:
                raise ValueError('Plan differs from current ledger. Request a fresh run.')
            payload = json.loads(pictures.read_text())
            wanted = sk.needed(planned)  # slot products plus Cape Town companions
            if set(payload) != {item['sku'] for item in wanted}:
                raise ValueError('SKU mismatch')
            for item in wanted:
                if not re.fullmatch(r'[A-Za-z0-9_.-]{1,80}', item['sku']):
                    raise ValueError('Invalid product code')
                entries = payload[item['sku']]
                expected = sk.image_list(catalog[item['handle']], item['sku'])
                if len(entries) < 2 or entries[0]['url'] != expected[0] or any(
                        entry['url'] not in expected or not entry.get('b64') for entry in entries):
                    raise ValueError('Packshot or listing image mismatch')
            del payload
            sk.ingest(day, [str(pictures)])
            staged = Path(tmp) / day
            (staged / 'catalog.json').write_text(json.dumps(data))
            plan['catalog'] = str((target / 'catalog.json').resolve())
            (staged / 'plan.json').write_text(json.dumps(plan, indent=1))
            os.rename(staged, target)
    finally:
        sk.WORK = original
    print('Inputs verified. Review every packshot and photo before running sk.py write.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('day')
    parser.add_argument('source', type=Path)
    parser.add_argument('media')
    args = parser.parse_args()
    restore(args.day, args.source, args.media)
