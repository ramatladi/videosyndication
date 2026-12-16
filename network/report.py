"""Read-only summary of the 27-channel publisher. Never runs code from the receipt branch."""
import json
import os
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path

GROUPS = (
    ("Video channels and Pages", ("facebook", "vimeo", "dailymotion", "peertube", "rumble", "odysee")),
    ("Social profiles and boards", ("instagram", "threads", "linkedin", "pinterest", "snapchat")),
    ("Channels, feeds and blogs", ("telegram", "bluesky", "mastodon", "tumblr")),
)
PLATFORMS = tuple(name for _, group in GROUPS for name in group)
LABELS = {"peertube": "PeerTube", "linkedin": "LinkedIn"}
STATES = {"reserved", "accepted", "verified", "processed", "review", "title-match", "watching"}


def load(root, key, youtube, since):
    months = {since.strftime("%Y-%m"), (since + timedelta(days=7)).strftime("%Y-%m")}
    seen = set()
    for month in sorted(months):
        path = root / "receipts" / month / (key + ".json")
        if not path.exists():
            continue
        if path.is_symlink() or not path.resolve().is_relative_to(root.resolve()) or path.stat().st_size > 1_000_000:
            raise ValueError("Unexpected receipt file")
        doc = json.loads(path.read_text())
        if doc["month"] != month or doc["source"] != youtube:
            raise ValueError("Receipt belongs to a different month or source")
        for row in doc["items"]:
            if row["platform"] not in PLATFORMS or row["state"] not in STATES:
                raise ValueError("Unknown destination or state")
            if datetime.fromisoformat(row["time"]) < since:
                continue
            identity = row["platform"], row["youtube"]
            if identity in seen:
                raise ValueError("Duplicate platform and source video ID")
            seen.add(identity)
            yield row


def report(root, now):
    data = json.loads((root / "scripts/channels.json").read_text())
    sources = {**data["editions"], **data["brands"]}
    if (len(sources) != 27 or len(set(sources.values())) != 27 or len(data["editions"]) != 21
            or any(not re.fullmatch(r"[a-zA-Z0-9]{2,32}", k) or not re.fullmatch(r"UC[\w-]{22}", v, re.ASCII)
                   for k, v in sources.items())):
        raise ValueError("Invalid channel registry")
    lines = ["# Daily network delivery", "", "Last seven days through " + now.strftime("%d %b %Y %H:%M UTC"),
             "", "Each cell shows verified videos out of recorded deliveries. A dash means no receipt.",
             "An acknowledgement or matching title still needs confirmation."]
    history = {k: list(load(root, k, yt, now - timedelta(days=7))) for k, yt in sources.items()}
    total = Counter(r["state"] for rows in history.values() for r in rows)
    for title, group in GROUPS:
        lines += ["", "## " + title, "",
                  "| Source | " + " | ".join(LABELS.get(k, k.title()) for k in group) + " | Review |",
                  "|" + " --- |" * (len(group) + 2)]
        for key, youtube in sources.items():
            cells, reviews = [], 0
            for name in group:
                states = Counter(row["state"] for row in history[key] if row["platform"] == name)
                cells.append(f"{states['verified']}/{sum(states.values())}" if states else "—")
                reviews += states["reserved"] + states["review"]
            link = f"[{key}](https://www.youtube.com/channel/{youtube})"
            lines.append(f"| {link} | " + " | ".join(cells) + f" | {reviews} |")
    summary = f"{len(sources)} sources, {sum(total.values())} receipts, {total['verified']} verified."
    lines += ["", "## Network totals", "", summary, "", " | ".join(f"{k} {v}" for k, v in sorted(total.items())),
              "", "Review counts unresolved reservations and submissions needing review within each table. Check the provider before retrying.",
              "", "[Account configuration](https://github.com/ramatladi/daily-brand-videos/actions/workflows/syndication-reconcile.yml)"
              " · [Delivery records](https://github.com/ramatladi/daily-brand-videos/tree/syndication-receipts)"]
    return "\n".join(lines)


if __name__ == "__main__":
    body = report(Path(sys.argv[1]), datetime.now(timezone.utc))
    if os.getenv("GITHUB_STEP_SUMMARY"):
        print(next(line for line in body.splitlines() if " sources, " in line))
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as output:
            print(body, file=output)
    else:
        print(body)
