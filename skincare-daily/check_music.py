"""Verify a music release from the media branch without changing channel or ledger state."""
import argparse
from pathlib import Path
import datetime
import hashlib
import json
import re
import shutil
import tempfile
from music_media import prepare_copy

from yt_publish import manifest_item, standard_check


def validate_media(path, kind, digest):
    with path.open('rb') as reader:
        if hashlib.file_digest(reader, 'sha256').hexdigest() != digest:
            raise ValueError('File checksum does not match the release')
    error = standard_check(str(path), kind)
    if error:
        raise ValueError(error)
    with tempfile.TemporaryDirectory() as work:
        copy = Path(work) / path.name
        shutil.copyfile(path, copy)
        prepare_copy(copy, kind)
        print(f"{path.name}: verified source hash and 4K output with 48 kHz audio")


def verify_release(root, day):
    date = datetime.date.fromisoformat(day).isoformat()
    folder = root / 'hiphoprnb' / date
    items = json.loads((folder / 'manifest.json').read_text())['items']
    receipts = json.loads((folder / 'receipt-ledger.json').read_text())['items']
    seen = set()
    formats = []
    for raw in items:
        item = manifest_item('hiphoprnb', raw)
        if not item or item.get('status') != 'ready':
            continue
        slug = item['slug']
        if not re.fullmatch(r'ahr-[a-z0-9-]+', slug) or slug in seen:
            raise ValueError('Invalid or repeated release slug')
        seen.add(slug)
        kind = item['format']
        if kind not in ('short', 'video'):
            raise ValueError('Invalid media type')
        formats.append(kind)
        row, = [r for r in receipts if r['manifest_slug'] == slug]
        if row['media_sha256'] != item['sha256']:
            raise ValueError('Manifest and ledger disagree')
        path = folder / (slug + '.mp4')
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()):
            raise ValueError('Only regular files from this release are accepted')
        validate_media(path, kind, item['sha256'])
    if sorted(formats) != ['short', 'short', 'video']:
        raise ValueError('Expected one music video and two Shorts')
    print(f'{date}: verified three files. No uploads requested.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('media', type=Path)
    parser.add_argument('day')
    args = parser.parse_args()
    verify_release(args.media, args.day)
