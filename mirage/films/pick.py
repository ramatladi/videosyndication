"""Select a single reviewed release. Never post expired slots as a catch-up."""
import datetime as dt
import json, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent
SAST=dt.timezone(dt.timedelta(hours=2))

def choose(root,clock):
    ledger={r["release"]:r for r in json.loads((root.parent/"ledger.json").read_text())["releases"]}
    used={"mtr009","mtr010","mtr071"}
    receipts={}
    for path in sorted((root/"receipts").glob("*.json")):
        r=json.loads(path.read_text())
        if r["date"]!=path.stem or r["id"] in used: raise ValueError("Inconsistent receipt")
        used.add(r["id"])
        receipts[path.stem]=r
    for n in (0,1):
        date=clock.date()+dt.timedelta(days=n)
        key=date.isoformat()
        plan=root/"queue"/(key+".json")
        if not plan.exists(): continue
        d=json.loads(plan.read_text())
        r=receipts.get(key)
        if r and r.get("status")=="verified": continue
        if not d.get("approved") is True: continue
        if n==0 and clock.hour>=11 and not r: continue
        if n==0 and clock.hour>=17: continue
        m=d["meta"]
        if d["date"]!=key or (r and r['id']!=m["id"]) or (not r and m["id"] in used):
            raise ValueError("Song or date already in use")
        song=ledger[m["id"]]
        if (song["artist"],song["title"],song["generated"]["audio_url"])!=(m["artist"],m["title"],d["track"]["url"]):
            raise ValueError("Catalogue identity mismatch")
        return key
    return ""

if __name__=="__main__":
    print("day="+choose(ROOT,dt.datetime.now(SAST)))
