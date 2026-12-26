"""Is tomorrow's music film booked? Reads the repository only and never posts.

The series stopped after 23 Dec 2026 while every workflow stayed green, because no run is started when no film is made. The channel can look
busy at the same time (other uploads reach it), so this looks at the music bookings and not at the channel's upload count.
"""
import datetime as dt
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
SAST = dt.timezone(dt.timedelta(hours=2))


def missing(bookings, day):
    """The formats of `day` without a music video ID."""
    return [kind for kind in ("full", "short") if not bookings.get(f"{day}/music/{kind}", {}).get("video")]


def report(bookings, films, now):
    """(message, False) when tomorrow is not fully booked, else (message, True)."""
    day = (now.astimezone(SAST).date() + dt.timedelta(days=1)).isoformat()
    gone = missing(bookings, day)
    if not gone:
        return f"Music film booked for {day}: full and Short", True
    last = max((key[:10] for key, item in bookings.items() if "/music/" in key and item.get("video")), default="none")
    plan = films / "queue" / f"{day}.json"
    if not plan.exists():
        why = "no plan was written"
    elif json.loads(plan.read_text()).get("approved") is not True:
        why = "its plan is not approved"
    elif json.loads((films / "metricool-request.json").read_text()).get("day") != day:
        why = "its approved plan was never staged: commit the stage request, GitHub renders the masters itself"
    else:
        why = "it was staged but not booked on YouTube"
    return f"No music {' or '.join(gone)} booked for {day}: {why}. Last booked day: {last}", False


if __name__ == "__main__":
    text, good = report(json.loads((HERE / "bookings.json").read_text()), HERE.parent / "mirage/films", dt.datetime.now(SAST))
    print(text if good else f"::error title=Everything You Want music::{text}")
    sys.exit(0 if good else 1)
