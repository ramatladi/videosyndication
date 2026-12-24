"""Title, description and tags of a Veritas Recruitment Agency upload, from its job file.

usage: python3 veritas/describe.py veritas/jobs/vraNNN.json  -> JSON {yt_title, description, tags}
The description carries the full job details and the employer's own application link, ahead of everything else.
YouTube limits: title 100 characters, description 5,000.
"""
import sys, os, json

JOB = json.load(open(sys.argv[1])); J, X = JOB["job"], JOB["details"]
short = JOB["format"] == "short"
bul = lambda xs: "\n".join(f"• {x}" for x in xs)
intro = (JOB.get("description_intro") or f"{J['employer']} is hiring: {J['title']} in {J['location']}").strip()
parts = [
    intro,
    "",
    "OFFICIAL JOB LISTING AND APPLICATION",
    J["apply_url"],
    "",
    f"💵 Pay: {J['pay_full']}",
    f"🏢 Employer: {J['employer']}",
    f"📍 Location: {J['location']}" + (f" ({J['workplace']})" if J.get("workplace") else ""),
]
# Type, posted date and job ID only when the posting itself states them (empty = left out).
if J.get("type"): parts.append(f"🕒 Type: {J['type']}")
facts = ([f"Posted: {J['posted']}"] if J.get("posted") else []) + ([f"Job ID: {J['ref']}"] if J.get("ref") else [])
if facts: parts.append("🗓 " + "  ·  ".join(facts))
head = parts
# The full narration, in its written form (Sello, 24 Dec 2026), then the job details. YouTube allows 5,000 bytes: the
# narration, link, facts and disclaimer always stay; details the narration already covers give way first.
said = [(S.get("show") or [None] * len(S["lines"]))[i] or line for S in JOB["scenes"] for i, line in enumerate(S["lines"])]
sections = {
    "about": ["", "ABOUT THE ROLE", X["about"]],
    "duties": ["", "WHAT YOU'LL DO", bul(X["duties"])],
    "needs": ["", "WHAT YOU NEED", bul(X["needs"])],
    "nice": ["", "NICE TO HAVE", bul(X["nice"])] if X.get("nice") else [],
    "benefits": ["", "PAY & BENEFITS", X["benefits"]],
    "notes": ["", "GOOD TO KNOW", bul(X["notes"])] if X.get("notes") else [],
}
parts = []
parts += [
    "",
    f"How to apply: {'copy the full job listing URL above' if short else 'open the official job listing above'}. "
    f"Check {J['apply_site']} for current availability and application instructions.",
    "",
    f"Veritas Recruitment Agency shares open US tech roles published on employers' own careers sites. We are not "
    f"{J['employer']} and are not affiliated with it. We never charge candidates and never ask for payment or bank details.",
    "",
    "🔔 Subscribe for new US tech jobs every day.",
]
if J.get("photo"):   # the city photo is freely licensed and must be credited (veritas/photos/<slug>.json)
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    c = json.load(open(os.path.join(root, os.path.splitext(J["photo"])[0] + ".json")))
    parts += ["", f"Photo of {c['article']}: {c['author'] or 'Wikimedia Commons contributor'}, {c['licence']}, via Wikimedia Commons ({c['page']})"]
parts += [
    "",
    " ".join(JOB["hashtags"] + (["#shorts"] if short else [])),
]
script = ["", "FULL NARRATION", "\n".join(said)]
for drop in ("", "about", "duties", "nice", "notes", "needs", "benefits"):
    sections.pop(drop, None)
    desc = "\n".join([*head, *(line for part in sections.values() for line in part), *script, *parts]).replace("<", "").replace(">", "")
    if len(desc.encode()) <= 5000:
        break
title = JOB["yt_title"] + (" #shorts" if short and "#shorts" not in JOB["yt_title"] else "")
assert len(title) <= 100, f"title too long ({len(title)})"
assert len(desc.encode()) <= 5000, f"description too long ({len(desc)})"
print(json.dumps({"yt_title": title, "description": desc, "tags": JOB["tags"]}, ensure_ascii=False, indent=1))
