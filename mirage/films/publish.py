"""Private YouTube scheduling for Mirage Tropical Records' daily music film and Short.
Usage: python3 publish.py EXPORT_DIR RECEIPT_DIR YYYY-MM-DD
Serialize all runs for this series and retain the receipt directory on every exit.
Sessions and OAuth data are never persisted. A lost final response requires
reconciliation by marker, never a blind retry of videos.insert.
"""
import datetime as dt
import fcntl
import hashlib
from http.client import HTTPException
import json
import os
from pathlib import Path
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.parse
import urllib.request

CHANNEL = "UCnp_vLPmcwZu6NNAWSsOKmg"
ORIGINAL = "ubNRZHxlvU0"
API = "https://www.googleapis.com/youtube/v3/"
UPLOAD = "https://www.googleapis.com/upload/youtube/v3/"
SCOPES = "https://www.googleapis.com/auth/"
SAST = dt.timezone(dt.timedelta(hours=2))
UTC = dt.timezone.utc
KINDS = ("full", "short")
SECRETS = ("YT_SK_CLIENT_ID", "YT_SK_CLIENT_SECRET", "YT_SK_REFRESH_MIRAGE", "YT_SK_CHANNEL_MIRAGE")
PREFIX = "mtr-film-v1-"


class Stop(Exception):
    """Only literal, safe error labels are shown to the operator."""


def require(test, reason):
    if not test:
        raise Stop(reason)


def valid_id(vid):
    return isinstance(vid, str) and re.fullmatch(r"[a-zA-Z0-9_-]{11}", vid)


def words(s):
    s = unicodedata.normalize("NFKD", s.casefold().replace("&", " and "))
    return " ".join(re.findall("[a-z0-9]+", s))


def song_in_title(title, meta):
    label = " " + words(title) + " "
    return all(" " + words(meta[key]) + " " in label for key in ("artist", "title"))


def check_source(api, meta):
    vid = meta.get("original_video_id")
    require(valid_id(vid) and all(words(meta[k]) for k in ("artist", "title")), "Missing release identity")
    source = api.videos([vid]).get(vid, {})
    sn = source.get("snippet", {})
    require(sn.get("channelId") == CHANNEL and source["status"].get("privacyStatus") == "public"
            and song_in_title(sn.get("title", ""), meta), "Source channel, artist or track mismatch")


def now():
    return dt.datetime.now(UTC)


def iso(t):
    return t.astimezone(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")


def parse(t):
    return dt.datetime.fromisoformat(t.replace("Z", "+00:00"))


def guard(t):
    require(parse(t) > now() + dt.timedelta(minutes=15), "Future publication window closed")


def encode(x):
    return json.dumps(x, ensure_ascii=False).encode("utf-8")


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


_opener = urllib.request.build_opener(NoRedirect)


def http(method, url, body=None, headers=None):
    """Keep HTTP response details, token payloads and resumable URIs out of logs."""
    req = urllib.request.Request(url, body, headers or {}, method=method)
    try:
        with _opener.open(req, timeout=180) as resp:
            return resp.status, resp.headers, resp.read()
    except urllib.error.HTTPError as exc:
        with exc:
            return exc.code, exc.headers, b""
    except (OSError, HTTPException):
        return 0, {}, b""


def call(method, url, body=None, headers=None):
    for attempt in range(4):
        code, head, data = http(method, url, body, headers)
        if code in (200, 201):
            return head, json.loads(data) if data else {}
        if method != "GET" or code not in (0, 429, 500, 502, 503, 504) or attempt == 3:
            raise Stop(f"Google request failed (HTTP {code})")
        time.sleep(2 ** attempt)


def status(t=None):
    s = dict(privacyStatus="private", selfDeclaredMadeForKids=False, containsSyntheticMedia=True,
             license="youtube", embeddable=True)
    if t:
        s["publishAt"] = t
    return s


class YouTube:
    def __init__(self):
        cid, secret, refresh, channel = [os.environ.get(k, "").strip() for k in SECRETS]
        require(all((cid, secret, refresh, channel)), "Mirage Google authorization missing")
        require(channel == CHANNEL, "Wrong registered channel")
        body = urllib.parse.urlencode(dict(client_id=cid, client_secret=secret,
                                          grant_type="refresh_token", refresh_token=refresh)).encode()
        _, creds = call("POST", "https://oauth2.googleapis.com/token", body,
                        {"Content-Type": "application/x-www-form-urlencoded"})
        require(creds.get("access_token"), "Google authorization failed")
        self.headers = {"Authorization": "Bearer " + creds["access_token"]}
        scopes = set(creds.get("scope", "").split())
        self.can_update = any(SCOPES + s in scopes for s in ("youtube", "youtube.force-ssl"))
        require(not scopes or self.can_update or SCOPES+"youtube.upload" in scopes,
                "Google upload permission missing")
        mine = self.get("channels", part="id,contentDetails", mine="true").get("items", [])
        require([c["id"] for c in mine] == [CHANNEL], "Google sign-in is for a different channel")
        self.playlist = mine[0]["contentDetails"]["relatedPlaylists"]["uploads"]
        originals = self.get("videos", part="snippet", id=ORIGINAL).get("items", [])
        require([(v.get("id"), v["snippet"]["channelId"]) for v in originals] == [(ORIGINAL, CHANNEL)],
                "The original release could not be verified on Mirage")

    def get(self, path, **params):
        return call("GET", API + path + "?" + urllib.parse.urlencode(params), headers=self.headers)[1]

    def videos(self, ids):
        if not ids:
            return {}
        return {v["id"]: v for v in self.get("videos", part="snippet,status", id=",".join(ids)).get("items", [])}

    def uploads(self):
        params = dict(playlistId=self.playlist, part="contentDetails", maxResults=50)
        visited = set()
        while True:
            page = self.get("playlistItems", **params)
            ids = [it["contentDetails"]["videoId"] for it in page.get("items", [])]
            videos = self.videos(ids)
            require(set(ids) == set(videos), "Channel history incomplete, cannot verify duplicates")
            yield from videos.values()
            token = page.get("nextPageToken")
            if not token:
                return
            require(token not in visited, "Incomplete upload playlist")
            visited.add(token)
            params["pageToken"] = token

    def thumbnail(self, vid, path):
        _, response = call("POST", UPLOAD + "thumbnails/set?uploadType=media&videoId=" + vid,
                           path.read_bytes(), dict(self.headers, **{"Content-Type": "image/jpeg"}))
        require(response.get("items"), "Google did not confirm the thumbnail")

    def schedule(self, vid, t):
        require(self.can_update, "No scope to update this private upload")
        guard(t)
        _, response = call("PUT", API + "videos?part=status", encode(dict(id=vid, status=status(t))),
                           dict(self.headers, **{"Content-Type": "application/json"}))
        require(response.get("id") == vid, "Schedule changed an unexpected ID")

    def upload(self, path, resource, commit_intent):
        size = path.stat().st_size
        head, _ = call("POST", UPLOAD + "videos?uploadType=resumable&part=snippet,status",
                       encode(resource), {**self.headers, "Content-Type": "application/json; charset=UTF-8",
                       "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)})
        uri = head.get("Location", "")
        parsed = urllib.parse.urlsplit(uri)
        require(parsed.scheme == "https" and parsed.netloc in ("www.googleapis.com", "youtube.googleapis.com")
                and parsed.path == "/upload/youtube/v3/videos", "Unexpected Google upload destination")
        # Only resume the same upload session. A server-side commit is possible
        # exclusively when sending the final chunk. Save our intent before it.
        offset, failures, probe = 0, 0, False
        with path.open("rb") as fp:
            while True:
                if probe:
                    data, scope = b"", f"bytes */{size}"
                else:
                    fp.seek(offset)
                    data = fp.read(8 * 1024 * 1024)
                    end = offset + len(data)
                    require(data and end <= size, "Upload media changed")
                    scope = f"bytes {offset}-{end-1}/{size}"
                    if end == size:
                        commit_intent()
                code, head, raw = http("PUT", uri, data, {**self.headers, "Content-Type": "video/mp4",
                                                        "Content-Range": scope, "Content-Length": str(len(data))})
                if code in (200, 201):
                    vid = json.loads(raw)["id"]
                    require(valid_id(vid), "Invalid YouTube receipt")
                    return vid
                if code == 308:
                    m = re.fullmatch(r"bytes=0-(\d+)", head.get("Range", ""))
                    position = int(m[1]) + 1 if m else 0
                    require(offset <= position < size, "Uncertain upload position, verify marker")
                    failures = failures + 1 if position == offset else 0
                    require(failures < 6, "Resumable upload stalled")
                    offset, probe = position, False
                    continue
                if code not in (0, 429, 500, 502, 503, 504) or failures >= 5:
                    raise Stop(f"Upload paused, reconcile before retry (HTTP {code})")
                time.sleep(2 ** failures)
                failures, probe = failures + 1, True


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def save(path, doc):
    tmp = path.with_suffix(".pending")
    with tmp.open("wb") as f:
        f.write(encode(doc) + b"\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def media_resource(meta, kind, item, can_update, full_id):
    detail = meta[kind]
    title, description = detail["title"].strip(), detail["description"].strip()
    if kind == "short":
        description += "\n\nWatch the full music video\nhttps://www.youtube.com/watch?v=" + full_id
    require(title and len(title) <= 100 and len(description.encode()) <= 5000
            and not re.search("[<>]", title+description), "Invalid metadata")
    tags = [item["marker"]]
    require(isinstance(detail["tags"], list), "Expected a tag list")
    for tag in detail["tags"]:
        tag = tag.strip()
        if tag and not tag.startswith(PREFIX) and sum(len(x.encode())+3 for x in tags + [tag]) <= 490:
            tags.append(tag)
    snippet = dict(title=title, description=description, tags=tags, categoryId="10",
                   defaultLanguage="en", defaultAudioLanguage="en")
    return dict(snippet=snippet, status=status(None if can_update else item["publish_at"]))


def reconcile(api, meta, doc, persist):
    """Recover a lost receipt from the whole owner playlist, never by title alone."""
    matches = {k: set() for k in KINDS}
    for v in api.uploads():
        sn = v["snippet"]
        require(sn["channelId"] == CHANNEL, "Unexpected item in uploads playlist")
        tags = sn.get("tags", [])
        title = sn.get("title", "")
        if v["id"] != meta["original_video_id"] and not any(doc[k]["marker"] in tags for k in KINDS):
            require(not (song_in_title(title, meta) and
                         re.search(r"\b(?:dance|music|performance) (?:video|film|shorts?)\b", words(title))),
                    "An existing performance of this track needs review")
        for k in KINDS:
            item = doc[k]
            if item["marker"] in tags:
                matches[k].add(v["id"])
                continue
            slot = v["status"].get("publishAt")
            require(not slot or parse(slot) != parse(item["publish_at"]), "Another video occupies this slot")
            require(sn.get("title", "").strip().casefold() != meta[k]["title"].strip().casefold(),
                    "Exact title exists without our marker, review it")
            for tag in tags:
                if tag.startswith(PREFIX) and (tag.startswith(PREFIX + doc["date"] + "-" + k + "-")
                        or tag.endswith("-" + k + "-" + doc["id"])):
                    raise Stop("Daily slot or release was already used")
    for k in KINDS:
        item = doc[k]
        if item.get("video_id"):
            matches[k].add(item["video_id"])
        require(len(matches[k]) <= 1, "Conflicting marker or saved video ID")
        if matches[k]:
            vid = next(iter(matches[k]))
            require(valid_id(vid), "Invalid video ID")
            item["video_id"] = vid
            persist()
        else:
            require(not item.get("commit_attempted"), "Ambiguous upload, awaiting marker reconciliation")
            guard(item["publish_at"])
    require(not doc["full"].get("video_id") or doc["full"]["video_id"] != doc["short"].get("video_id"),
            "Full video and Short cannot share an ID")


def inspect(v, item, require_schedule=False):
    require(v["snippet"]["channelId"] == CHANNEL and item["marker"] in v["snippet"].get("tags", []),
            "Incorrect channel or marker in Google receipt")
    st = v["status"]
    require(st.get("uploadStatus") in ("uploaded", "processed"), "YouTube rejected or failed the media")
    require(not st.get("selfDeclaredMadeForKids", False) and st.get("containsSyntheticMedia") is True,
            "YouTube disclosure mismatch")
    when = parse(item["publish_at"])
    if when <= now() and st.get("privacyStatus") == "public":
        return True
    require(st["privacyStatus"] == "private", "Unexpected privacy state")
    scheduled = st.get("publishAt")
    if scheduled:
        require(parse(scheduled) == when, "Unexpected publication time")
    elif require_schedule:
        raise Stop("Missing Google scheduling confirmation")
    return bool(scheduled)


def wait_for_owner(api, vid):
    for attempt in range(6):
        videos = api.videos([vid])
        if vid in videos:
            return videos[vid]
        if attempt < 5:
            time.sleep(2 ** attempt)
    raise Stop("Upload not yet visible to owner, resume later")


def run(export, receipts, day, api):
    date = dt.date.fromisoformat(day)
    require(date.isoformat() == day, "Invalid publication day")
    meta = json.loads((export / "meta.json").read_text("utf-8"))
    rid = meta["id"]
    require(re.fullmatch("mtr[0-9]{3,6}", rid) and rid not in ("mtr009", "mtr010"), "Invalid or replaced release")
    check_source(api, meta)
    require(meta["full"]["title"].strip().casefold() != meta["short"]["title"].strip().casefold(),
            "Full video and Short must have different titles")
    files = {k: export / (k + ".mp4") for k in KINDS}
    thumb = export / "thumb.jpg"
    require(0 < thumb.stat().st_size <= 2_000_000, "Long-form thumbnail missing or oversized")
    path = receipts / (day + ".json")
    doc = {"id": rid, "date": day, "channel_id": CHANNEL, "status": "pending",
           "original_video_id": meta["original_video_id"]}
    for other in receipts.glob("????-??-??.json"):
        old = json.loads(other.read_text("utf-8"))
        require(other.stem == old["date"] and old["channel_id"] == CHANNEL, "Unrecognized receipt")
        if other == path:
            require(old["id"] == rid and old["original_video_id"] == meta["original_video_id"],
                    "A different release is reserved for this day")
            doc = old
        else:
            require(old["id"] != rid and old.get("original_video_id") != meta["original_video_id"],
                    "Release already reserved on another date")
    existing = path.exists()
    for kind, hour in (("full", 12), ("short", 18)):
        t = iso(dt.datetime.combine(date, dt.time(hour), SAST))
        marker = f"{PREFIX}{day}-{kind}-{rid}"
        require(files[kind].stat().st_size > 0, "Empty media")
        if existing:
            item = doc[kind]
            require(item["publish_at"] == t and item["marker"] == marker,
                    "Receipt does not match the release and slot")
        else:
            doc[kind] = dict(marker=marker, publish_at=t, verified=False)
        media_resource(meta, kind, doc[kind], api.can_update, "placeholder")
    hashes = {k: sha(files[k]) for k in KINDS}
    require(hashes["full"] != hashes["short"], "Identical media for both formats")
    for k in KINDS:
        doc[k].setdefault("sha256", hashes[k])
    def persist():
        save(path, doc)
    reconcile(api, meta, doc, persist)
    for k in KINDS:
        if not doc[k].get("video_id"):
            doc[k]["sha256"] = hashes[k]
    persist()
    for kind in KINDS:
        item = doc[kind]
        if not item.get("video_id"):
            guard(item["publish_at"])
            resource = media_resource(meta, kind, item, api.can_update, doc["full"].get("video_id"))
            def committing():
                guard(item["publish_at"])
                item["commit_attempted"] = True
                persist()
            item["video_id"] = api.upload(files[kind], resource, committing)
            persist()
        vid = item["video_id"]
        require(kind == "full" or vid != doc["full"]["video_id"], "Short and video IDs collide")
        inspect(wait_for_owner(api, vid), item, require_schedule=not api.can_update)
        if kind == "full" and not item.get("thumbnail_set"):
            api.thumbnail(vid, thumb)
            item["thumbnail_set"] = True
            persist()

    ids = [doc[k]["video_id"] for k in KINDS]
    for attempt in range(41):
        current = api.videos(ids)
        processed = True
        for kind, vid in zip(KINDS, ids):
            require(vid in current, "Incomplete video readback")
            inspect(current[vid], doc[kind], require_schedule=not api.can_update)
            processed &= current[vid]["status"]["uploadStatus"] == "processed"
        if processed:
            break
        if attempt == 40:
            raise Stop("Processing pending, resume from retained receipts")
        time.sleep(15)

    for k, vid in zip(KINDS, ids):
        if not inspect(current[vid], doc[k]):
            api.schedule(vid, doc[k]["publish_at"])
    verified = api.videos(ids)
    for kind, vid in zip(KINDS, ids):
        require(vid in verified and verified[vid]["status"]["uploadStatus"] == "processed",
                "Final processing verification pending")
        inspect(verified[vid], doc[kind], require_schedule=True)
        require(verified[vid]["snippet"].get("categoryId") == "10", "Music category mismatch")
        if kind == "short":
            require("https://www.youtube.com/watch?v=" + ids[0] in verified[vid]["snippet"]["description"],
                    "Short missing full video link")
        doc[kind]["verified"] = True
    doc["status"] = "verified"
    persist()
    for k, vid in zip(KINDS, ids):
        print(k, "verified", doc[k]["publish_at"], "https://www.youtube.com/watch?v=" + vid)
    return doc


def main(args):
    try:
        require(len(args) == 3, "Expected export directory, receipt directory and ISO date")
        export, receipts = map(Path, args[:2])
        receipts.mkdir(parents=True, exist_ok=True)
        fd = os.open(receipts, os.O_RDONLY)
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
            run(export, receipts, args[2], YouTube())
        finally:
            os.close(fd)
        return 0
    except Stop as e:
        print("PAUSED", e)
    except Exception as e:
        print("PAUSED", type(e).__name__, "No additional upload attempted")
    return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
