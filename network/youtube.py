"""Read the 27 public YouTube feeds without OAuth or a publishing credential."""
import json
import os
import re
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree as XML
from zoneinfo import ZoneInfo

SA = ZoneInfo("Africa/Johannesburg")
LIMIT = 1_000_000


class NoRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def feed(channel):
    if not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", channel):
        raise ValueError("Invalid source")
    url = "https://www.youtube.com/feeds/videos.xml?channel_id=" + channel
    req = Request(url, headers={"User-Agent": "DailyBrandVideos/1.0 (public channel feed reader)"})
    with build_opener(NoRedirects()).open(req, timeout=8) as response:
        return response.read(LIMIT + 1)


def entries(data, channel, day):
    if len(data) > LIMIT or b"\x00" in data or b"<!DOCTYPE" in data.upper() or b"<!ENTITY" in data.upper():
        raise ValueError("Unexpected document")
    root = XML.fromstring(data)
    if root.tag != "{http://www.w3.org/2005/Atom}feed":
        raise ValueError("Expected an Atom feed")
    ids = {}
    for node in root.findall("{*}entry"):
        uid = node.findtext("{*}videoId") or ""
        if node.findtext("{*}channelId") != channel or not re.fullmatch(r"[A-Za-z0-9_-]{11}", uid):
            raise ValueError("Unexpected owner or video")
        stamp = datetime.fromisoformat(node.findtext("{*}published") or "")
        if not stamp.tzinfo:
            raise ValueError("Missing time zone")
        if stamp.astimezone(SA).date() == day:
            ids[uid] = stamp
    return sorted(ids, key=ids.get)


def chosen_day(text, now):
    """The South African day to report: "yesterday", a date such as 2026-12-23, or today when left blank."""
    text = (text or "").strip()
    today = now.astimezone(SA).date()
    if text == "yesterday":
        return today - timedelta(days=1)
    day = datetime.strptime(text, "%Y-%m-%d").date() if text else today
    if day > today:
        raise ValueError("The day has not started yet")
    return day


def patient(read, channel, pause, tries=4):
    """YouTube's feed server answers 5xx for a moment now and then (19 of 27 feeds on 24 Dec 2026): ask again."""
    for attempt in range(1, tries + 1):
        try:
            return read(channel)
        except HTTPError as err:
            if err.code < 500 or attempt == tries:
                raise
            pause(attempt)


def public_report(registry, day, read=feed, pause=time.sleep):
    sources = {**registry["editions"], **registry["brands"]}
    if len(sources) != 27 or len(set(sources.values())) != 27 or any(
            not re.fullmatch(r"[a-zA-Z0-9]{2,32}", k) or not re.fullmatch(r"UC[A-Za-z0-9_-]{22}", v)
            for k, v in sources.items()):
        raise ValueError("Unexpected registry")
    report = [f"## YouTube public feeds for {day:%d %B %Y} (South Africa)", "",
              "These are items YouTube lists for the day, including posts from other workflows. "
              "Feeds can lag and hold only the latest 15 items. This check does not test playback.", "",
              "| Source | Public feed | Video links |", "| --- | --- | --- |"]
    checked = count = 0
    empty = []
    deadline = time.monotonic() + 240
    stopped = False
    for key, channel in sources.items():
        links, state = "—", "Not checked"
        if not stopped and time.monotonic() < deadline:
            pause(1)
            try:
                found = entries(patient(read, channel, pause), channel, day)
            except HTTPError as err:
                stopped = err.code in (401, 403, 429)
                state = "Unavailable (HTTP " + str(err.code) + ")"
            except (OSError, XML.ParseError, ValueError):
                state = "Unavailable"
            else:
                state = f"{len(found)} listed"
                links = " · ".join(f"[{uid}](https://www.youtube.com/watch?v={uid})" for uid in found) or "—"
                checked += 1
                count += len(found)
                if not found:
                    empty.append(key)
        report.append(f"| [{key}](https://www.youtube.com/channel/{channel}) | {state} | {links} |")
    if empty:
        report += ["", "Nothing listed for the day: " + ", ".join(empty) + "."]
    report += ["", f"Read {checked} of 27 feeds. Found {count} listings for the day."]
    return "\n".join(report)


if __name__ == "__main__":
    registry = json.loads(Path(sys.argv[1]).read_text())
    output = public_report(registry, chosen_day(os.environ.get("REPORT_DAY"), datetime.now(SA)))
    print(output)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a") as stream:
            print(output, file=stream)
