#!/usr/bin/env python3
"""Record the independent review of a staged item: python3 quantum/review.py MEDIA DAY ROLE pass|fail --sha SHA256 --notes "..."
A pass is tied to the exact file reviewed and never releases it: the item stays on hold until the upload route's owner takes it."""
import argparse, datetime as dt, json, sys
from pathlib import Path


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("media"); ap.add_argument("day"); ap.add_argument("role"); ap.add_argument("verdict", choices=["pass", "fail"])
    ap.add_argument("--sha", required=True); ap.add_argument("--notes", required=True); a = ap.parse_args(argv)
    p = Path(a.media) / "quantum" / a.day / a.role / "manifest.json"; it = json.loads(p.read_text())
    if it["sha256"] != a.sha:
        sys.exit("that is not the staged file: nothing changed")
    if a.verdict == "pass" and it["technical_gate"] != "passed":
        sys.exit("the technical gate failed: it cannot pass review")
    it.update(review="passed" if a.verdict == "pass" else "failed", reviewed_sha256=a.sha, review_notes=a.notes[:800], status="hold",
              hold_reason="needs a Google grant for this exact channel" if a.verdict == "pass" else "failed review",
              reviewed_at=dt.datetime.now(dt.timezone(dt.timedelta(hours=2))).isoformat(timespec="seconds"))
    p.write_text(json.dumps(it, indent=1, ensure_ascii=False)); print(it["slug"], it["review"], it["status"])


if __name__ == "__main__":
    main()
