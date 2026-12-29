# Covalenta on YouTube (@CovalentaGlobal)

Sello, 26 Dec 2026: **one video and one Short a day**, studio grade, with a natural, clear American female voice that costs nothing, posted through
the Google upload app. The channel (`UCDzutTIwngH6L7mmPuYSjPA`, under ramatladi.mphela@gmail.com) was the empty "CV and Interview Tips".

## How it runs
1. Plans wait in `covalenta/plans/<DATE>/short.json` and `video.json`. A Claude scheduled task keeps about ten days ahead (`TOPUP_TASK.md`).
2. `.github/workflows/covalenta.yml` renders tomorrow's pair at 10:20 UTC in 4K (`make.py`, `studio.html`), checks both (`stage.py`) and stages them on the `media` branch.
   Nothing that fails a check is staged. The video, thumbnail, scene sheet and details are on the release `covalenta-<DATE>`.
3. The same run uploads them once, scheduled for 15:30 (Short) and 19:30 (video) South African time, with `skincare-daily/yt_publish.py`. The runs at
   16:20 and 22:20 UTC only finish what the first one could not.

**Google app.** Covalenta uses the existing upload app: 2 of its 100 uploads a day and about ten other calls. YouTube forbids spreading one
use over several Google projects to get more allowance; if the app ever runs short, ask YouTube for more with its audit and quota extension form.

**Sign-in, once,** in the cloud (no Mac): `covalenta/CONNECT.md` (Google Cloud Shell, Covalenta's own Web client, secret `COVALENTA_YOUTUBE_OAUTH`; `covalenta/upload.py` uses it for Covalenta's uploads only; `covalenta/CONNECT_WEB.md` does the same with no GitHub sign-in: copy once, paste into GitHub's secret form). The older route, on a Mac with the shared app, still works: `python3 skincare-daily/yt_auth.py --choose-client COVALENTA --keep-shared-client`

**Voice:** Kokoro `af_heart` (Apache licence). **Music:** made in `make.py`. **Icons:** Phosphor (MIT). Captions show the narrator's words.

## Plan format
Top level: `format` (`short` or `long`), `kicker` (2-3 words), `title` (opening card), `thumb` (thumbnail words, up to 32 characters), `icon`, `seo_title` (20-70 characters),
`summary`, `keywords` (5-8 real searches), `hook` (first words spoken), `scenes`. Raise `rev` to replace a pair that is staged but not uploaded.

Each scene has `type`, `say`, `params` and, in videos, `chapter` on scenes that start a new part. A `cue` is a phrase copied exactly from that scene's `say`; the item appears as it is spoken.

| type | params |
|---|---|
| `points` | heading, icon, tone (`check`, `cross`, `warn`, `plain`, `number`), items [icon, text, cue], 2-4 items |
| `compare` | heading (optional), left and right: title, good (true or false), items [text], cues [phrase] |
| `doc` | title, icon, lines [label, value, cue, mark], 3-5 lines |
| `steps` | heading, items [icon, tag, text, cue], 3-4 items |
| `shares` | heading, icon, items [label, pct, cue, show], note. Made-up figures: `"show": false` and `"note": "Example only"` |
| `ask` | question, good, good_cue, bad, bad_cue |
| `hero` | icon, around [3-4 icons], text, cue |
| `big` | value, label, cue |

Icons: the file names in `icons/`. Never the same scene type twice in a row. Short: 5-7 scenes, 45-90 seconds, 110-200 words. Video: 11-15 scenes, 3 to 4:30 minutes, 450-650 words.

Preview the scenes in a minute: `SHEET=1 python3 covalenta/make.py PLAN.json /tmp/x`, then look at `/tmp/x/scenes.jpg`.

## Editorial rules
- Titles answer something people really type into YouTube. Three in four pairs are for customers (hiring, quotes, contracts, costs), one in four for professionals.
- American English, short spoken sentences, one idea each. Useful without Covalenta: advice first, the brand only at the end.
- Say "licensed professionals". **Never say how Covalenta checks them** (a trade secret), and never mention its margin, other brands of Sello's, AI or an email address.
- Do not promise that a service can be booked today.
- General guidance only. Laws, permits, license names and prices differ by place: say "in many areas" or "check your local rules". No invented statistics, prices or reviews.
- Electrical, gas, roofing, structural and medical topics cover hiring and asking, never how to do the dangerous work yourself.
