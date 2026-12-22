# Veritas Recruitment Agency — daily US tech jobs (YouTube)

Real, open US tech jobs read aloud by a natural voice and published to **Veritas Recruitment Agency** on YouTube
through the channel's Google upload app. Started 23 Oct 2026 (Sello).

## Every day: 1 Short + 1 video, for a US audience (from 30 Nov 2026)
Two different jobs a day, one per upload. Slots (US Eastern, `America/New_York`):

| Slot | Format | Time (ET) |
|---|---|---|
| S1 | Short | 08:15 |
| V1 | video | 11:45 |

Why two, not six (Sello, 29 Nov 2026): from 30 Oct to 29 Nov the channel posted 5–8 uploads a day and averaged about
12 views per upload; most Shorts got 1–10 views. Flooding near-identical uploads teaches YouTube to stop showing them.
Two stronger uploads a day replace the old S2, S3, V2 and S4 slots, which are retired: never fill them.

## What gets views (Metricool, Nov 2026)
- Big, well-known employers win: Amazon roles took most of the channel's views (one Amazon security Short reached 182).
  Prefer the best-known employer in the pool for both slots.
- Entry-level and hourly roles (IT Support Engineer I, Data Engineer I, new-grad) beat senior and staff roles, which
  almost never got views. Give the Short to the most broadly appealing entry or mid-level role.
- People find job videos through search, not the feed. Video titles must read like what a job seeker types (see Rules).

Short = 1080×1920, under 60 s (about 130–150 spoken words). Video = 1920×1080, about 2–3 minutes (300–380 words),
the fuller read: about the team, what you'll do, what you need, pay and benefits, how to apply.

## Continuity rules (Sello, 10 Nov 2026)

Every run works through these steps in order, before starting new work:

1. **Resume first.** Look for work from the last 36 hours that was made but never posted: a job file in veritas/jobs/ with no veritas/ledger.json entry, or a ledger entry whose status is not "scheduled". Check Metricool (getScheduledPosts on the brand, from that day to tomorrow) for a post with its title. If there is none, it never aired: render it again if its video file is gone, host it, schedule it in this run's slot (or at now + 30 minutes if this run's slot has passed), and update the ledger. Only then move on to new work, and never make new work for a slot this resumed item filled.
2. **Missed slots.** If a slot from the last 6 hours is empty because an earlier run failed or never ran, fill it with resumed or new work at now + 30 minutes, at most two make-up posts per run and 40 minutes apart. Leave slots older than 6 hours empty: never flood the channel to catch up.
3. **Record as you go.** Commit the job file right after writing it, and add the ledger or log entry right after createScheduledPost returns, so a run that dies part-way leaves enough behind for step 1 of the next run.
4. **Leftover hosted files.** Remove files on the media branch belonging to this series that are older than 24 hours, once Metricool has its copy (the post exists) or the item is logged as posted. Leave anything newer: it may belong to a run in progress.
5. **Refused or held steps.** If hosting, scheduling or any other step is refused or held for approval, do not retry it and do not look for another route around it. Leave the item committed but unposted, so step 1 of the next run picks it up, and send ONE PushNotification naming the step and the exact message.

## Rules
- **Jobs come only from Sello's own jobs collection, gathered from employers' own careers sites** (the daily task
  says where to read it). Never a job board or aggregator. Never name, link or hint at where the collection lives —
  not in a video, title, description, tag, file name or commit message.
- **US tech roles**: software, data, ML/AI, security, cloud/DevOps, networking, IT engineering. Posted in the last 4 days,
  seen by the collector in the last day, not closing within 3 days, pay published (preferred; required for videos).
  At most two jobs per employer per day, never a job already in `ledger.json`; mix seniority (new-grad/entry roles when
  there are any), cities and employers. Videos go to the roles with the richest postings.
- **Full details from the employer's own posting.** `fetch.py` (GitHub Actions) reads each posting from the employer's
  careers site; everything said and written comes from that text. Never invent pay, requirements or benefits; if the
  posting doesn't say it, leave it out. A job whose posting can't be fetched or has closed is replaced by a spare.
- **Own words.** The spoken script and the description summarise the posting in our own words (requirements and pay are
  facts and stay exact). No long verbatim copying of the employer's text.
- **Direct application link**: the job's official URL from the posting, first in the description. Every description
  also says Veritas is not the employer and not affiliated with it, and never charges candidates.
- **Voice**: Kokoro (`af_heart`, `am_michael`, `af_bella`, `am_fenrir`, rotating so consecutive uploads differ), natural speed (Short 1.05, video 1.0). Write what the voice
  should say in `lines` (numbers as words, acronyms spelled "A W S", "C plus plus", "four-oh-one-k") and the written
  form for captions in `show` wherever they differ (numbers as digits, $ amounts).
- **Never mention AI** as making, writing or choosing anything (jobs that involve AI are of course described as they are).
  YouTube: category SCIENCE_TECHNOLOGY, madeForKids false, isAiGeneratedContent false (Sello's standing preference).
- Discovery starts with a distinct reason to watch each episode. Choose the most useful verified detail for its audience,
  such as the team, a specific technology, a published pay range or an explicit remote option. Carry that detail across
  the spoken opening, title and first lines of the description.
- Title: start `yt_title` with the role or employer and the words a candidate would search. Include the location or
  workplace and the strongest fact that fits. Allow room for `#shorts` when applicable and keep the final title within
  100 characters. Use different wording and search intent for the Short and the full video.
- Description: write a unique `description_intro` that names the employer, role and location, and explains why the
  vacancy is worth a look. `describe.py` places the full official vacancy URL immediately below it and includes the
  job's duties, requirements, pay, benefits and how to apply. Add role-specific tags and a few relevant hashtags.

## Job file (`veritas/jobs/vraNNN.json`)
`id`, `format` (`short`|`video`), `voice`, `speed`, `source_id` (the jobs table id), `job` {employer, logo (slug in
`logos/logos.json`, or "" when there is none), title, short_title (the role in a few words, for the thumbnail), location,
workplace, pay (short form for the screen), pay_full, type, posted, ref, apply_url, apply_site — workplace, type, posted
and ref only when the posting itself states them, otherwise ""}, `details` {about,
duties[], needs[], nice[], benefits, notes[]}, `yt_title`, `description_intro`, `hashtags[]`, `tags[]`, `scenes[]` {head, bullets[]
(short screen points), lines[] (spoken), show[] (captions, null where the line reads as written)}.
Shorts: 5 scenes (The role · What you'll do · What you need · Pay · How to apply), one or two lines each.
Videos: 6 scenes (Today's job · About the team/company · What you'll do · What you need · Pay & benefits · How to apply).
Open with the job-specific reason to watch, then name Veritas Recruitment Agency and the vacancy. In full videos,
mention the official listing during the first scene. Close with a detail that helps the viewer apply, such as where
to find the requisition number or what material the employer requests. Point viewers to the application URL in the
description and invite them to follow Veritas for new US tech jobs. For Shorts, tell viewers they can copy the full URL
from the description. The last card's first point is "Application link in the description".
See `jobs/vra001.json` (Short) and `jobs/vra005.json` (video).

## Employer logos and thumbnails
- Every upload shows the employer's **official logo**, taken from the employer's own website or careers site (never a
  logo directory, image search or a redrawn copy). Logos live in `veritas/logos/` with `logos.json` (employer, tile colour,
  source URL). Reuse a logo already there.
- New employer: add `"logos": [{"slug", "employer", "pages": [its homepage, its careers site], "files": [known logo
  URLs, e.g. a Workday careers site's `https://<tenant>.wdN.myworkdayjobs.com/<site>/assets/logo`]}]` to the day's queue
  file; `fetch.py` saves every candidate the pages name (schema.org logo, og:logo/og:image, `<img>`/inline SVG marked
  as the logo, SVG/touch icons) to `veritas/fetched/<day>/logos/<slug>/`. Look at the candidates, pick the employer's
  full logo (wordmark, or mark plus name) at the best resolution, and run
  `python3 veritas/logo.py <slug> "<Employer>" <file> <source URL> [--bg "#RRGGBB"]` (`--bg` when the site publishes
  the logo in white: use the employer's own dark/brand colour). Never recolour, redraw or crop the logo. A site that
  blocks the fetch is not worked around: try the employer's other official pages (careers site, Workday/Lever/Greenhouse
  board), else leave `job.logo` "" and the employer's name is set in type.
- `python3 veritas/thumb.py veritas/jobs/vraNNN.json out/vraNNN_thumb.jpg` makes the thumbnail (video 1280x720, Short
  1080x1920 cover, not uploaded): logo, role (`short_title`), city, pay, "Application link in the description". `make.sh` runs it.

## On screen and uniqueness (Sello, 13 Dec 2026)
Each video shows the job's key content: the employer's official logo, the role, city (and workplace), the pay, and per
scene its head and short points (`scenes[].bullets`, at most about 6 words each), animated in as the voice reaches them.
The pay scene's first point (the one with $) becomes a big headline that counts up. The last scene's
"Application link in the description" gets a bouncing arrow. No captions: points are short facts, not the narration.
Every upload looks and sounds different. `render4k.py` derives from the job id: palette (10, consecutive ids never
share one), animated background (orbs, network, grid, waves, stripes, bokeh; consecutive ids never share one), and from a
per-job seed: layout (Short: left/center; video: split-left/split-right/header), card style, point markers, entrance
motion, font pairing, voice meter, progress indicator, intro motion, music key, chord progression, tempo and pluck
pattern. Pin any of them with `"style": {"palette": "deep-teal", "motif": "waves", ...}` in the job file.

## Build
`./veritas/make.sh veritas/jobs/vraNNN.json` → `out/vraNNN.mp4` (installs the voice model and fonts on first use; a
Short takes about 2.5 minutes, a video about 6). It stops with `SCRIPT TOO LONG` if a Short would reach 59 s — cut words.
Check frames at the start, middle and end with ffmpeg + Read: wordmark, title, employer, place, pay chip, card points
and captions legible, nothing overlapping or cut off, captions matching the voice's written form.

## Hosting and publishing
- Queue and fetched postings live on the `veritas-data` branch (`veritas/queue/YYYY-MM-DD.json` →
  `veritas/fetched/YYYY-MM-DD/*.json` via `.github/workflows/veritas-fetch.yml`); they are working files, not kept.
- Videos and thumbnails are hosted temporarily on the `media` branch (`vraNNN.mp4`, `vraNNN_thumb.jpg`, without touching
  other files) and removed once Metricool has copied them (`static.metricool.com`). For **videos only**, the 1280x720
  thumbnail goes to Metricool as `videoThumbnailUrl` (YouTube accepts custom thumbnails only once the channel is
  phone-verified; until then every video post shows "Could not upload video thumbnail" and that is expected).
  For **Shorts, omit `videoThumbnailUrl`** and do not host `vraNNN_thumb.jpg`: YouTube's API does not take custom
  thumbnails for Shorts, so sending one always fails. The Short's 1080x1920 thumbnail is a local cover image only.
- `ledger.json` records every upload: id, source_id, employer, title, url, format, slot, Metricool uuid, media URL.
