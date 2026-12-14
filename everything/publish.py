"""EYW-only scheduled uploads. Write an intent before opening a single resumable session."""
import base64
import json
import os
from pathlib import Path
import re
import sys
import time
from urllib.parse import urlencode, urlsplit
from datetime import datetime, timedelta
from channel import API, CHANNEL, authorize, Blocked, http, require
from intake import (SAST, JOURNAL, REQUEST, api, gitfile, guard_runner, check_current, clock,
                    check_time, jobs, sha)

UPLOAD = "https://www.googleapis.com/upload/youtube/v3/"
CHUNK = 8 * 1024 * 1024


def encode(data):
    return json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode()


def snippet(job):
    marker = "eyw-" + job["id"] + "-" + job["kind"]
    return dict(job["snippet"], tags=job["snippet"]["tags"] + [marker])


def body(job):
    return dict(snippet=snippet(job), status=dict(privacyStatus="private", publishAt=job["at"],
                selfDeclaredMadeForKids=False, containsSyntheticMedia=job["synthetic"]))


def session_ok(url):
    u = urlsplit(url)
    return (u.scheme == "https" and u.netloc in ("www.googleapis.com", "youtube.googleapis.com",
            "upload.youtube.com", "upload.googleapis.com") and u.path == "/upload/youtube/v3/videos"
            and u.query and not u.fragment)


def transfer(url, path, headers):
    """Retry a dropped connection within the same session, never start a second insert."""
    require(session_ok(url), "Unexpected upload service")
    total = path.stat().st_size
    pos = fails = 0
    query = False
    with path.open("rb") as f:
        while True:
            if query:
                payload, scope = b"", f"bytes */{total}"
            else:
                f.seek(pos)
                payload = f.read(CHUNK)
                require(payload, "No confirmation for final video chunk")
                scope = f"bytes {pos}-{pos+len(payload)-1}/{total}"
            code, head, data = http("PUT", url, {**headers,"Content-Type":"video/mp4",
                 "Content-Length":str(len(payload)), "Content-Range":scope},payload,timeout=180)
            if code in (200,201):
                return json.loads(data)
            if code == 308:
                value = head.get("Range", "")
                m = re.fullmatch(r"bytes=0-(\d+)", value)
                require(m or not value, "Unexpected resumable range")
                next_pos = int(m.group(1))+1 if m else 0
                require(pos <= next_pos <= min(total,pos+(CHUNK if query else len(payload))), "Invalid offset")
                if next_pos > pos:
                    fails = 0
                elif not query or next_pos == total:
                    fails += 1
                pos = next_pos
                query = pos == total
            elif code in (0,408,429,500,502,503,504):
                fails += 1
                query = True
            else:
                raise Blocked(f"Upload interrupted (HTTP {code}). Reconcile before any retry.")
            require(fails <= 5, "Resumable session stalled. Reconcile before any retry.")
            if fails:
                time.sleep(min(2**fails,30))


class YouTube:
    def __init__(self):
        token, self.playlist = authorize()
        self.headers = {"Authorization":"Bearer " + token}

    def get(self, path, **params):
        for delay in (0,2,5):
            time.sleep(delay)
            code,_,data = http("GET",API+path+"?"+urlencode(params),self.headers)
            if code == 200:
                return json.loads(data)
            if code not in (0,408,429,500,502,503,504):
                break
        raise Blocked(f"Unable to verify YouTube records (HTTP {code})")

    def videos(self, ids):
        videos = self.get("videos",part="snippet,status",id=",".join(ids))["items"]
        require(all(v["snippet"]["channelId"] == CHANNEL for v in videos), "Foreign owner in upload history")
        return {v["id"]:v for v in videos}

    def history(self):
        q = dict(playlistId=self.playlist, part="contentDetails", maxResults=50)
        for page in range(20):
            data = self.get("playlistItems", **q)
            ids = [i["contentDetails"]["videoId"] for i in data["items"]]
            if ids:
                records = self.videos(ids)
                require(len(records)==len(ids), "Incomplete YouTube history. Inspect missing records.")
                yield from records.values()
            if not data.get("nextPageToken"):
                break
            q["pageToken"] = data["nextPageToken"]

    def insert(self, job, path):
        size = path.stat().st_size
        code, head, _ = http("POST", UPLOAD+"videos?uploadType=resumable&part=snippet,status",
            {**self.headers, "Content-Type":"application/json; charset=UTF-8",
             "X-Upload-Content-Type":"video/mp4", "X-Upload-Content-Length":str(size)},encode(body(job)))
        require(code in (200,201) and head.get("Location"), f"YouTube session could not be confirmed (HTTP {code})")
        return transfer(head["Location"], path, self.headers)

    def thumbnail(self, video, path):
        code, _, data = http("POST",UPLOAD+"thumbnails/set?uploadType=media&videoId="+video,
                             {**self.headers,"Content-Type":"image/jpeg"},path.read_bytes())
        return bool(code == 200 and json.loads(data).get("items"))


class Journal:
    def __init__(self):
        self.version, raw = gitfile(JOURNAL)
        self.rows = json.loads(raw)
        require(isinstance(self.rows, dict), "Booking journal unavailable")

    def save(self, key, row):
        self.rows[key] = row
        raw = (json.dumps(self.rows,indent=2,sort_keys=True) + "\n").encode()
        req = dict(message=f"Record Everything You Want {key} ({row['state']})",
                   content=base64.b64encode(raw).decode(), sha=self.version, branch="main")
        response = api("contents/"+JOURNAL, encode(req))
        self.version = response["content"]["sha"]

    def check(self, job, digest):
        entry = self.rows.get(job["key"])
        if entry is not None:
            require(entry["id"] == job["id"] and entry["at"] == job["at"] and entry["sha256"] == digest
                    and entry["channel"] == CHANNEL and entry["synthetic"] is job["synthetic"],
                    "Existing booking differs. No upload.")
            return entry
        for key, row in self.rows.items():
            require(row["sha256"] != digest and (row["id"],row["kind"]) != (job["id"],job["kind"])
                    and row["at"] != job["at"], "Duplicate file, release or slot")
            if key.rsplit("/",1)[0] == job["key"].rsplit("/",1)[0]:
                require(row["id"] == job["id"], "A different project occupies this day")
        return None


def conflict(job, history):
    title = job["snippet"]["title"].strip().casefold()
    marker = snippet(job)["tags"][-1]
    for video in history:
        meta, st = video["snippet"], video["status"]
        if (marker in meta.get("tags",[]) or meta["title"].strip().casefold() == title
                or (st.get("publishAt") and clock(st["publishAt"]) == clock(job["at"]))):
            return True
    return False


def review(job, record, allow_live=False):
    sn, st = record["snippet"], record["status"]
    require(sn["channelId"] == CHANNEL and sn["title"] == job["snippet"]["title"]
            and sn["categoryId"] == job["snippet"]["categoryId"], "Video identity or category differs")
    require(not st.get("selfDeclaredMadeForKids") and not st.get("madeForKids")
            and st["uploadStatus"] in ("uploaded","processed"), "Check audience or processing status")
    if allow_live and st["privacyStatus"] == "public" and clock(job["at"]) <= datetime.now(SAST):
        return "published"
    require(st["privacyStatus"] == "private" and st.get("publishAt")
            and clock(st["publishAt"]) == clock(job["at"]), "YouTube has not confirmed the scheduled time")
    return "scheduled" if st["uploadStatus"] == "processed" else "processing"


def send(client, journal, job, out, digest, existing):
    key, path = job["key"], out/(job["kind"]+".mp4")
    row = existing
    if not row:
        check_current()
        check_time(clock(job["at"]), datetime.now(SAST))
        row = {k:job[k] for k in ("id","kind","at","synthetic")}
        row.update(channel=CHANNEL,sha256=digest,state="reserved",run=os.environ["GITHUB_RUN_ID"])
        journal.save(key,row)
        # If a response or journal write is lost, the reservation blocks any second insert.
        created = client.insert(job,path)
        vid = created.get("id","")
        require(re.fullmatch(r"[A-Za-z0-9_-]{11}",vid), "Missing video ID. Reconcile the reservation.")
        row.update(video=vid,state="received")
        print("YouTube returned", key, vid, flush=True)
        # YouTube exposes the disclosure in the write response, not in videos.list.
        row["disclosure_confirmed"] = created.get("status",{}).get("containsSyntheticMedia") is job["synthetic"]
        journal.save(key,row)
        review(job,created)
    require(row.get("video"), "Unresolved reservation. Inspect the channel before retrying.")
    vid = row["video"]
    current = client.videos([vid])
    require(vid in current, "Video not yet visible. Preserve the booking and recheck.")
    state = review(job,current[vid],allow_live=True)
    if job["kind"]=="full" and (out/"thumb.jpg").exists() and not row.get("thumbnail_set"):
        row["thumbnail_set"] = client.thumbnail(vid,out/"thumb.jpg")
        if not row["thumbnail_set"]:
            print("Artwork was not confirmed. Keep the existing video ID.")
    row["state"] = state if row.get("disclosure_confirmed") else "verify-disclosure"
    journal.save(key,row)
    print(key,vid,row["state"],row["at"])
    require(row.get("disclosure_confirmed"), "Missing disclosure confirmation. Review this ID without re-uploading.")


def schedule(r, out):
    work = jobs(r)
    hashes = json.loads((out/"hashes.json").read_bytes())
    for name,digest in hashes.items():
        require(name in ("full.mp4","short.mp4","thumb.jpg") and sha(out/name)==digest,
                "Preflight file changed")
    client, journal = YouTube(), Journal()
    history = list(client.history())
    pending = []
    for job in work:
        digest = hashes[job["kind"]+".mp4"]
        existing = journal.check(job,digest)
        if not existing:
            require(not conflict(job,history), "YouTube already has this title, slot or release. Reconcile first.")
        pending.append((job,digest,existing))
    failures = 0
    for job,digest,existing in pending:
        try:
            send(client,journal,job,out,digest,existing)
        except Blocked as exc:
            print(job["key"],str(exc))
            failures += 1
            # A reservation remains authoritative after any ambiguous result.
            journal = Journal()
    require(not failures,"At least one delivery needs review. Preserve all reservations.")


def inspect():
    client = YouTube()
    journal = Journal()
    entries = list(journal.rows.items())
    for key,row in entries:
        if not row.get("video"):
            print(key,"unresolved reservation")
            continue
        if row.get("state") == "published" and clock(row["at"]) < datetime.now(SAST)-timedelta(days=3):
            continue
        vid = row["video"]
        require(re.fullmatch(r"[A-Za-z0-9_-]{11}",vid), "Invalid receipt")
        record = client.videos([vid]).get(vid)
        if not record:
            print(key,vid,"unconfirmed")
            continue
        st = record["status"]
        print(key,vid,st["privacyStatus"],st.get("publishAt","-"),st["uploadStatus"],
              "disclosure-confirmed" if row.get("disclosure_confirmed") else "verify-disclosure")
    print("Verified channel and inspected bookings. No uploads performed.")


if __name__ == "__main__":
    try:
        guard_runner()
        if sys.argv[1:] == ["inspect"]:
            inspect()
        else:
            require(sys.argv[1:] == ["schedule"] and os.environ["GITHUB_EVENT_NAME"] == "push",
                    "Only a new approved request on main can schedule uploads")
            check_current()
            request = json.loads(REQUEST.read_bytes())
            require(request["action"]=="schedule","No publishing request")
            schedule(request, Path(os.environ["RUNNER_TEMP"]) / "edits")
    except Blocked as exc:
        sys.exit(str(exc))
    except Exception:
        sys.exit("Stopped without exposing credentials. Check the journal and YouTube before retrying.")
