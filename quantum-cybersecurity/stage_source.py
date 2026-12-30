"""Resolve approved Quantum media locations without accepting arbitrary URLs."""
from __future__ import annotations

import os
import re
import sys

CHANNEL_ID = "UCSHzx2UADFeezlB2h3HKuyg"
REPO = "ramatladi/videosyndication"


def source_base(slug: str, release_tag: str, source_commit: str,
                video_sha: str, thumb_sha: str, channel_id: str) -> str:
    if re.fullmatch(r"qcy-\d{4}-\d{2}-\d{2}-(video|short)-[a-z0-9-]{1,50}", slug, flags=re.ASCII) is None:
        raise ValueError("Invalid Quantum slug")
    if channel_id != CHANNEL_ID:
        raise ValueError("Unexpected channel ID")
    if any(re.fullmatch(r"[a-f0-9]{64}", value) is None for value in (video_sha, thumb_sha)):
        raise ValueError("Both approved SHA-256 hashes are required")
    if bool(release_tag) == bool(source_commit):
        raise ValueError("Specify exactly one release tag or immutable source commit")
    if release_tag:
        if re.fullmatch(r"[a-zA-Z0-9_.-]{1,80}", release_tag) is None or release_tag in (".", ".."):
            raise ValueError("Invalid release tag")
        return f"https://github.com/{REPO}/releases/download/{release_tag}"
    if re.fullmatch(r"[a-f0-9]{40}", source_commit) is None:
        raise ValueError("Source commit must be an exact 40-character Git SHA")
    return f"https://raw.githubusercontent.com/{REPO}/{source_commit}/quantum-cybersecurity/{slug[4:14]}/approved"


if __name__ == "__main__":
    try:
        print(source_base(*(os.environ.get(key, "") for key in (
            "SLUG", "RELEASE_TAG", "SOURCE_COMMIT", "VIDEO_SHA", "THUMB_SHA", "CHANNEL_ID"
        ))))
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        sys.exit(1)
