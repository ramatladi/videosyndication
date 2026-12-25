"""Stage approved viral media on GitHub or retire the exact eight-delivery transfer."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
from datetime import date
from channel import CHANNEL, Blocked, require
from intake import check_open, HERE, REPO, MAX_SIZE, api, gh, gitfile, guard_runner, probe, sha, verify_hash

PATH = "everything/viral-transfer.json"
FILES = ("full.mp4", "short.mp4", "social-full.mp4", "social-short.mp4")


def validate(r):
    if r == {"action":"check"}:
        return
    require(r["action"] in ("stage","retire"), "Unknown action")
    day, rid, tag = r["day"], r["id"], r["tag"]
    require(re.fullmatch(r"viral-[a-z0-9-]{3,48}",rid) and
            re.fullmatch("eyw-"+rid+"-[0-9a-f]{16}",tag), "Invalid project or tag")
    require(date.fromisoformat(day).isoformat()==day, "Invalid date")
    require(all(r.get(f) is True for f in ("rights_checked","approved","qa_passed")), "Review required")
    if r["action"] == "stage":
        source = HERE/"viral"/rid/"render.py"
        require(source.is_file() and not source.is_symlink() and sha(source)==verify_hash(r["renderer_sha256"]),
                "Review the exact renderer before staging")
        require(not (HERE/"viral-receipts"/(day+".json")).exists(),"Check previous deliveries")
        for fmt in ("full","short"):
            require(type(r[fmt+"_duration"]) in (float,int),"Expected both durations")


def review_media(r, export):
    for name in FILES:
        p = export/name
        require(p.is_file() and not p.is_symlink() and 0 < p.stat().st_size <= MAX_SIZE,"Missing or unsafe export")
        kind = "short" if "short" in name else "full"
        duration = r[kind+"_duration"]
        if not name.startswith("social-"):
            probe(p,dict(series="viral",kind=kind,duration=duration))
        else:
            meta = json.loads(subprocess.check_output(["ffprobe","-v","error","-protocol_whitelist","file",
                "-f","mov","-show_entries","stream=codec_type,codec_name,width,height:format=duration",
                "-of","json",str(p)]))
            streams = {s["codec_type"]:s for s in meta["streams"]}
            v = streams["video"]
            require(len(meta["streams"])==2 and v["codec_name"]=="h264" and streams["audio"]["codec_name"]=="aac"
                    and (v["width"],v["height"])==(1080,1920)
                    and abs(float(meta["format"]["duration"])-duration)<0.25,"Check social format")
        subprocess.run(["ffmpeg","-v","error","-xerror","-nostdin","-protocol_whitelist","file",
                        "-f","mov","-i",str(p),"-map","0:v:0","-map","0:a:0","-f","null","-"],
                       check=True,timeout=300)
        print(name,sha(p),p.stat().st_size,flush=True)


def check_receipt(r, record):
    require(record["tag"]==r["tag"] and record["day"]==r["day"] and record["id"]==r["id"] and
            record["channel"]==CHANNEL and str(record["brand"])=="7321327" and
            record["instagram"]=="everythingyouwantglobal" and record["tiktok"]=="everythingyouwant_tv"
            and str(record["facebook"])=="100728725356141","Receipt mismatch")
    for network in ("youtube","instagram","tiktok","facebook"):
        ids = set()
        for kind in ("full","short"):
            row = record[kind][network]
            pattern = r"[A-Za-z0-9_-]{11}" if network=="youtube" else r"[1-9][0-9]*"
            value = str(row["video" if network=="youtube" else "post"])
            require(row["copied"] is True and row["verified"] is True and
                    row["status"] in ("SCHEDULED","PENDING","PUBLISHED") and
                    re.fullmatch(pattern,value) and value not in ids, "Verify each delivery")
            ids.add(value)


def release(r, export):
    tag = r["tag"]
    note = f"Temporary Everything You Want delivery for {tag}"
    if r["action"] == "stage":
        gh("release","create",tag,*(str(export/name) for name in FILES),"-R",REPO,
           "--target",os.environ["GITHUB_SHA"],"--prerelease","--latest=false","--title",tag,"--notes",note)
    rel = api("releases/tags/"+tag)
    assets = {a["name"]:a for a in rel["assets"]}
    require(rel["prerelease"] and not rel["draft"] and rel["author"]["login"]=="github-actions[bot]"
            and rel["body"].strip()==note and set(assets)==set(FILES),"Unexpected release contents")
    if r["action"] == "stage":
        for name in FILES:
            a = assets[name]
            require(a["digest"]=="sha256:"+sha(export/name) and a["size"]==(export/name).stat().st_size,
                    "Asset digest mismatch")
            print(name,a["digest"],a["browser_download_url"])
    else:
        original = json.loads(gitfile(PATH,tag)[1])
        require(original["action"]=="stage" and all(original[k]==r[k] for k in ("day","id","tag")),
                "Release not created for this transfer")
        receipt = HERE/"viral-receipts"/(r["day"]+".json")
        check_receipt(r,json.loads(receipt.read_bytes()))
        gh("release","delete",tag,"-R",REPO,"--cleanup-tag","--yes")


if __name__ == "__main__":
    try:
        guard_runner()
        raw = (HERE/"viral-transfer.json").read_bytes()
        r = json.loads(raw)
        validate(r)
        if r["action"]=="stage":
            check_open("viral")
        if sys.argv[1]=="gate":
            print("action="+r["action"])
            if r["action"]=="stage":
                print("project="+r["id"])
        elif sys.argv[1]=="verify":
            review_media(r,Path("export"))
        elif sys.argv[1]=="release":
            require(gitfile(PATH)[1]==raw and r["action"] in ("stage","retire"), "Stale or inactive transfer")
            release(r,Path("export"))
        else:
            sys.exit(1)
    except Blocked as e:
        sys.exit(str(e))
    except Exception:
        sys.exit("Viral transfer stopped. Inspect render, daily receipt, release and tag before retrying.")
