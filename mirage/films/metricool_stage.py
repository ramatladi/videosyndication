"""Validate one staging or retirement request. This module never posts on YouTube."""
from pathlib import Path
from datetime import date
import json
import re

ROOT = Path(__file__).resolve().parent

def check(condition, message):
    if not condition:
        raise ValueError(message)

def validate(root, request):
    action, day, rid, tag = (request[k] for k in ("action", "day", "id", "tag"))
    check(action in ("stage", "retire"), "Unexpected operation")
    check(date.fromisoformat(day).isoformat() == day, "Invalid queue date")
    check(re.fullmatch(r"mtr[0-9]{3,5}", rid), "Invalid release ID")
    check(re.fullmatch("mirage-" + rid + r"-[0-9a-f]{16}", tag), "Invalid staging tag")
    check(rid not in {"mtr009", "mtr010", "mtr071"}, "Excluded performance")
    plan = json.loads((root / "queue" / (day + ".json")).read_text())
    meta = plan["meta"]
    check(plan["date"] == day and plan.get("approved") is True and meta["id"] == rid, "Wrong or unapproved edit")
    rows = json.loads((root.parent / "ledger.json").read_text())["releases"]
    matches = [r for r in rows if r["release"] == rid]
    check(len(matches) == 1, "Ambiguous song")
    song = matches[0]
    check((song["artist"],song["title"],song["generated"]["audio_url"]) ==
          (meta["artist"],meta["title"],plan["track"]["url"]), "Catalogue mismatch")
    for receipt in (root/"receipts").glob("*.json"):
        prior = json.loads(receipt.read_text())
        check(prior["id"] != rid and prior["date"] != day, "Existing direct upload")
    found = []
    for receipt in (root/"metricool-receipts").glob("*.json"):
        prior = json.loads(receipt.read_text())
        if prior["id"] == rid or prior["date"] == day:
            found.append(prior)
    if action == "stage":
        check(not found, "Already reserved or published through Metricool")
    else:
        check(len(found) == 1, "Missing or ambiguous Metricool receipt")
        r = found[0]
        check((r["id"], r["date"], r["tag"], str(r["brand"]), r["channel"]) ==
              (rid, day, tag, "7593699", "UCnp_vLPmcwZu6NNAWSsOKmg"), "Different staging request")
        ids = set()
        for kind in ("full","short"):
            item = r[kind]
            warning_confirmed = (item["status"] == "ERROR" and item.get("youtube_verified") is True and
                                 item.get("warning") == "The YouTube post was published with some warnings: Could not upload video thumbnail." and
                                 re.fullmatch(r"[A-Za-z0-9_-]{11}", item.get("video","")) and
                                 item.get("url") in ("https://www.youtube.com/watch?v=" + item["video"],
                                                     "https://www.youtube.com/shorts/" + item["video"]))
            check((item["status"] in ("PUBLISHED","PENDING","SCHEDULED") or warning_confirmed) and
                  item["copied"] is True and re.fullmatch(r"[1-9][0-9]+",str(item["post"])), "Check both posts first")
            ids.add(str(item["post"]))
        check(len(ids) == 2, "Missing second post")
    return dict(action=action, day=day, tag=tag, rid=rid)

if __name__ == "__main__":
    for key, value in validate(ROOT, json.loads((ROOT/"metricool-request.json").read_text())).items():
        print(f"{key}={value}")
