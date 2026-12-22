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
    check(action in ("stage", "compact", "retire"), "Unexpected operation")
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
    for receipt in list((root/"metricool-receipts").glob("*.json")) + list((root/"everything-receipts").glob("*.json")):
        prior = json.loads(receipt.read_text())
        if prior["id"] == rid or prior["date"] == day:
            found.append(prior)
    if action in ("stage", "compact"):
        check(not found, "Already reserved or published through Metricool")
    else:
        check(len(found) == 1, "Missing or ambiguous Metricool receipt")
        r = found[0]
        check((r["id"], r["date"], r["tag"], str(r["brand"]), r["channel"]) ==
              (rid, day, tag, "7321327", "UCbAutdaZ5GSTxrA8i8-ayTA"), "Different staging request")
        check(r.get("instagram") == "everythingyouwantglobal" and r.get("tiktok") == "everythingyouwant_tv",
              "Incorrect social profiles")
        used = {"youtube": set(), "instagram": set(), "tiktok": set()}
        for kind, slot in (("full","12:00"),("short","18:00")):
            item = r[kind]
            for network in used:
                post = item.get(network,{})
                check(post.get("status") in ("PUBLISHED","PENDING","SCHEDULED") and
                      post.get("copied") is True and post.get("disclosed") is True and
                      post.get("scheduled") == f"{day}T{slot}:00+02:00", "Verify each post, time and disclosure")
                if network == "youtube":
                    value = post.get("video","")
                    check(re.fullmatch(r"[a-zA-Z0-9_-]{11}",value) and post.get("youtube_verified") is True,
                          "Unverified YouTube upload")
                else:
                    value = str(post.get("post",""))
                    check(re.fullmatch(r"[1-9][0-9]+",value), "Missing social receipt")
                check(value not in used[network], "Duplicate format")
                used[network].add(value)
    return dict(action=action, day=day, tag=tag, rid=rid)

if __name__ == "__main__":
    for key, value in validate(ROOT, json.loads((ROOT/"metricool-request.json").read_text())).items():
        print(f"{key}={value}")
