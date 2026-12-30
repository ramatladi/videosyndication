# Quantum Cybersecurity (@QuantumCybersecurityHQ)

Channel ID **UCSHzx2UADFeezlB2h3HKuyg** (permanent; `channel.json`). Real security incidents rebuilt in 3D from the evidence, for defenders.
Isolated from every other channel: own folder, engine copy, brand, workflow, release (`quantum-<DATE>`) and media folder (`quantum/<DATE>/<role>/`).

## Standard
`onlynerds/STUDIO.md`, `onlynerds/REVIEW.md` and `VIDEO_STANDARD.md` apply as they are: separate specialists for facts, animation and picture review on
every item; 4K drawn in code; no AI pictures or stock; nothing is approved by whoever made it. `stage.py` imports Only Nerds' own technical gate.
Cadence, once an upload route exists: one video (at most 5:00) and one separately edited Short (at most 2:59) a day.

What this channel adds:
1. **Evidence first.** `sources/<DATE>-<incident>.md` lists the primary sources and every fact used. Official disclosures, regulators, CERT, CISA, NCSC, courts,
   vendors' own advisories, NIST and ISO. If a source was later corrected, use the correction. If two sources differ, say only what both support.
2. **Badge and source on screen in every scene:** CONFIRMED (documented), WHAT IF (our simulation, and the narrator says so), WHAT TO DO (standards guidance).
3. **Shape of an episode:** what happened, when, how it got in (in general terms), which controls failed, what it cost people, a what-if, what to do now.
4. **Defence only.** No ports, commands, payloads, exploit names, indicators or steps an attacker could follow; no testing of real systems.
   What-ifs run on invented networks (`spread_sim.py` has dots and links, nothing else).
5. **People.** Never guess about a person's motive, guilt or competence. Name organisations only as the official record does.
6. **Captions** are the narrator's words in their own strip, where no picture may go, and an exact `.srt` is staged too.
7. **No repeats:** one incident is told once per format (`plan_check.py`).

## Make an episode
    python3 quantum/plan_check.py PLAN.json          facts/what-if labels, sources, safety, duplicates
    python3 quantum/sheet.py PLAN.json OUT.jpg       every scene after every cue
    PREVIEW=1 python3 quantum/make.py PLAN.json DIR  small render
Commit `plans/<DATE>/video.json` and `short-1.json`. `quantum-build.yml` renders, runs the gates and stages on hold with SHA-256 sums.
An independent reviewer checks the real frames; `review.py` records the verdict against the exact file hash. A fix needs a higher `"rev"`.

## Publishing
Not possible from this folder: there is no upload code, secret or schedule. Every item stays `"status": "hold"`. The owner of the Google upload app adds a
route that holds a grant for exactly this channel ID, checks ID, handle and SHA-256 before uploading, and records the video ID. Never use another channel's grant.
