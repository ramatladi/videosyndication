#!/usr/bin/env python3
"""Refuse a plan before the long render: python3 quantum/plan_check.py PLAN.json
Honest labels, sources, no repeat of an incident, nothing an attacker could use."""
import json, re, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OFFICIAL = ("nao.org.uk", "nhs.uk", "gov.uk", "microsoft.com", "cisa.gov", "nist.gov", "doi.org/10.6028", "iso.org", "ncsc.gov.uk", "europa.eu",
            "ic3.gov", "govinfo.gov", "sec.gov", "justice.gov", "gao.gov", "congress.gov", "senate.gov", "house.gov", "enisa", "cyber.gov.au",
            "cyber.gc.ca", "oaic.gov.au", "ico.org.uk", "gov.za", "parliament.uk")
# operational detail has no place on this channel: ports, commands, payload or exploit names, indicators, how-to phrasing
OPERATIONAL = re.compile(r"\b(port\s+\w+|tcp|udp|eternal\w+|doublepulsar|metasploit|mimikatz|shellcode|payload|exploit code|proof of concept|cve-\d+|"
                         r"powershell|cmd\.exe|sha-?256|md5|here'?s how to (?:attack|exploit|hack|get in)|step one of the attack)\b|\b\d{1,3}(?:\.\d{1,3}){3}\b", re.I)


def problems(plan, others=()):
    out = []
    for k in ("incident", "title", "seo_title", "summary", "keywords", "thumb", "source_links", "scenes", "outro_say"):
        if not plan.get(k):
            out.append(f"plan has no {k}")
    if out:
        return out
    links = plan["source_links"]
    if len(links) < 3 or not all(any(o in x for o in OFFICIAL) for x in links):
        out.append("source_links needs at least three, all from official bodies, vendors' own advisories or standards")
    if not plan.get("cold_open") and not plan.get("hook_source"):
        out.append("the hook needs hook_source")
    kinds = [s.get("status") for s in plan["scenes"]]
    for n, s in enumerate(plan["scenes"], 1):
        where = f"scene {n} ({s.get('type')})"
        if s.get("status") not in ("confirmed", "whatif", "guidance"):
            out.append(f"{where} is not marked confirmed, whatif or guidance")
        if not s.get("source"):
            out.append(f"{where} shows no source")
        if s.get("status") == "whatif" and not re.search(r"what-if|what if", s["say"], re.I):
            out.append(f"{where} is a what-if the narrator does not call one")
        if s.get("status") == "whatif" and "simulation" not in s["say"]:
            out.append(f"{where} does not say it is a simulation")
        if s.get("status") == "confirmed" and re.search(r"\b(would have|might have|what if|what-if|imagine)\b", s["say"], re.I) and not re.search(r"\b(said|says|review|auditors?|audit|agency)\b", s["say"], re.I):
            out.append(f"{where} tells a counterfactual as a confirmed fact")
        i = 0
        for c in s.get("cues") or []:
            j = s["say"].find(c, i)
            if j < 0:
                out.append(f"{where} cue {c!r} is not in the line, or out of order")
            i = max(i, j)
    if "confirmed" not in kinds or "guidance" not in kinds:
        out.append("an episode needs confirmed facts and defensive guidance")
    text = " ".join([plan["title"], plan["seo_title"], plan["summary"], plan.get("hook", ""), plan["outro_say"]] + [s["say"] for s in plan["scenes"]])
    for m in OPERATIONAL.finditer(text):
        out.append(f"operational detail: {m.group(0)!r}")
    if not 20 <= len(plan["seo_title"]) <= 45:
        out.append(f"seo_title is {len(plan['seo_title'])} characters (want 20-45)")
    if not (2 <= len(plan["thumb"]["text"].split()) <= 5 and len(plan["thumb"]["text"]) <= 26):
        out.append("thumb text must be 2-5 words, at most 26 characters")
    for name, o in others:
        if o.get("incident") == plan["incident"] and o.get("format") == plan["format"]:
            out.append(f"this incident already has a {plan['format']} plan: {name}")
        if o.get("seo_title", "").lower() == plan["seo_title"].lower():
            out.append(f"title already used: {name}")
    return out


def rivals(path):
    path = Path(path).resolve()
    return [(str(f.relative_to(HERE)), json.loads(f.read_text())) for f in sorted((HERE / "plans").glob("*/*.json")) if f.resolve() != path]


if __name__ == "__main__":
    found = problems(json.loads(Path(sys.argv[1]).read_text()), rivals(sys.argv[1]))
    print("\n".join(found) or "plan check passed"); sys.exit(bool(found))
