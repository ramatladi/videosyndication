# Veritas Recruitment Agency — daily run (1 Short + 1 video)

The scheduled task "Veritas Recruitment Agency — daily US tech jobs" (01:47 America/New_York) follows this file step by
step. From 30 Nov 2026 the channel gets TWO uploads a day (Sello, 29 Nov 2026, after a month of 5–8 uploads a day
averaged about 12 views each): one Short and one video, each a DIFFERENT open US tech job read aloud by a natural voice,
with the full job details and the employer's own application link in the description, on the Veritas Recruitment Agency
YouTube channel through Metricool (brand "Veritas Recruitment Agency", blogId "7610311"). Audience: the USA. Work fully
unattended — never stop to ask. Never name, link or hint at Global Newsflix (the site whose jobs collection is used)
anywhere: not in a video, title, description, tag, file name, commit message or the public repo. Nothing may say AI made,
wrote or chose anything.

Slots today (America/New_York): S1 SHORT 08:15, V1 VIDEO 11:45. TODAY = today's date in America/New_York (YYYY-MM-DD)
when this run started. The old S2, S3, V2 and S4 slots are retired: never fill them, never treat them as missing.
If this run was started by the "Veritas backup check" task (the appended text says so), it is a normal run: do
everything below for the slots still missing.

1. Brand and duplicates. Call getBrandSettings and find brand 7610311 (label "Veritas Recruitment Agency"). If it has no
   youtubeData, the channel is not connected in Metricool: send ONE PushNotification ("Veritas: YouTube channel not
   connected in Metricool — nothing published today") and stop. Call getScheduledPosts (brandId "7610311", timezone
   "America/New_York") for TODAY 00:00 to 23:59. A slot is filled if Metricool already has a post within ±45 minutes of
   it, or veritas/ledger.json (on origin/main) has a release with that slot. A slot that is already more than 3 hours in
   the past is missed: skip it and list it in the report. If no missing slots remain, stop silently.

2. Repo. Work in the clone of ramatladi/videosyndication on main. Commits: user.name "ramatladi", user.email
   "rsmphela@gmail.com", message ending with "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>" and
   "Claude-Session: <this session URL>"; push to main (if rejected, `git pull --rebase origin main` and push again).
   Read veritas/GUIDE.md (especially "What gets views" and the title rules), veritas/ledger.json, veritas/jobs/vra001.json
   (a Short) and veritas/jobs/vra005.json (a video) fully and follow the guide exactly.

3. Pick the jobs (from Sello's jobs collection). Run d1_database_query on database "af13219e-ece9-466d-b54d-56a3afd9d3bb":
   `SELECT id, src, employer, title, location, url, cur, min, max, period, datetime(posted_ts/1000,'unixepoch') posted, closing_ts FROM jobs WHERE country='US' AND category IN ('it','data','engineering') AND usd_min IS NOT NULL AND seen_ts > (strftime('%s','now')-86400)*1000 AND posted_ts > (strftime('%s','now')-4*86400)*1000 AND (closing_ts IS NULL OR closing_ts > (strftime('%s','now')+3*86400)*1000) ORDER BY posted_ts DESC LIMIT 400`
   Choose one job per missing slot plus 3 spares, following the guide: US tech roles only (software, data, ML/AI,
   security, cloud/DevOps/SRE, networking, IT engineering — not mechanical, electrical, construction, sales or
   data-center facilities roles), never a source_id or URL already in veritas/ledger.json, two different employers.
   Prefer the best-known employers in the pool and entry or mid-level roles (GUIDE "What gets views"): the Short goes to
   the most broadly appealing entry-level or hourly role, the video to a well-known employer's role with the fullest
   posting.

4. Fetch the postings (GitHub Actions reads the employers' sites). `git fetch origin main && git checkout -B veritas-data
   origin/main`; write veritas/queue/TODAY.json as {"date": "TODAY", "jobs": [{"source_id": <id>, "src": <src>, "url":
   <url>}, ...], "logos": [...]} for the chosen jobs and spares, where "logos" has one entry per employer among them that
   has no logo yet in veritas/logos/logos.json on main: {"slug": <lower-case-hyphen name>, "employer": <name>, "pages":
   [the employer's homepage, its careers site], "files": [for a Workday job URL
   https://<tenant>.wdN.myworkdayjobs.com/<site>/...: "https://<tenant>.wdN.myworkdayjobs.com/<site>/assets/logo"]} (GUIDE
   "Employer logos and thumbnails"); commit ("Veritas: queue TODAY") and `git push -f origin veritas-data`; `git checkout
   main`. Find the run: `gh api "repos/ramatladi/videosyndication/actions/runs?branch=veritas-data&per_page=1"` (workflow
   "Veritas job postings"); poll every 20 s (max 15 minutes) until completed (if it concludes failure, push the queue once
   more with an added "retry": 1 field; if that fails too, drop the "logos" entries and push once more), then `git fetch
   origin +veritas-data:refs/remotes/origin/veritas-data` and read every `git show
   origin/veritas-data:veritas/fetched/TODAY/<file>.json`. Drop any job whose file has ok false, or whose posting says it
   is closed or no longer accepting applications, or whose pay/location contradicts the jobs table; replace it with a
   spare. If fewer jobs are usable than missing slots, fill the earliest slot and report the other.
   Logos: for each new employer, rasterize the candidates in veritas/fetched/TODAY/logos/<slug>/ (cairosvg for SVG) onto
   one contact sheet, look at it with Read, choose the employer's full official logo (wordmark, or mark plus name) at the
   best resolution, and run `python3 veritas/logo.py <slug> "<Employer>" <file> <source URL> [--bg "#RRGGBB"]` (--bg with
   the employer's own dark/brand colour only when the logo is published in white). Look at the resulting
   veritas/logos/<slug>.png. Never recolour, redraw or crop a logo, never take one from a third-party logo site, and never
   work around a site that blocks the fetch; with no usable official logo set "logo": "" and the name is set in type.
   Commit new logos (veritas/logos/) to main.

5. Write one job file per slot, veritas/jobs/vraNNN.json (`git pull --rebase origin main` first; NNN continues from the
   highest id in veritas/ledger.json and veritas/jobs/; if a push shows another run already used that number, renumber
   yours to the next free number), "format" "short" or "video" by slot, exactly in the structure of the examples
   (including job.logo = the employer's slug or "", and job.short_title = the role in a few words for the thumbnail):
   everything only from that job's fetched posting text; summarised in your own words (pay, requirements and benefits
   exact); no invented facts; "apply_url" = the job's URL; lines written for the voice (numbers as words, "A W S", "C plus
   plus", "four-oh-one-k") with "show" captions where the written form differs; voices alternate af_heart / am_michael;
   Shorts about 130–150 spoken words (5 scenes), videos 300–380 (6 scenes). yt_title follows the GUIDE's title rules
   (the video's title is search-first). The voice must direct viewers to the application link in the description exactly
   as the GUIDE says (videos: also in the first scene; every upload: the last scene's lines "To apply, find the direct
   application link in the description…", and the last card's first point "Application link in the description").
   `python3 veritas/describe.py veritas/jobs/vraNNN.json` must succeed for each.

6. Independent fact check (mandatory): launch one Agent (general-purpose) that has not seen your work. Give it only the
   job file paths and, for each, the matching fetched posting saved to a local file (`git show
   origin/veritas-data:veritas/fetched/TODAY/<file>.json > /tmp/posting_<NNN>.json`). Ask it to check every fact in each
   job file (title, employer, location, workplace, pay, requirements, benefits, notes, apply_url, and what the spoken
   lines and bullets claim) against the posting and list every error with the correction. Apply its corrections.

7. Build: `./veritas/make.sh veritas/jobs/vraNNN.json` for each, both at once in the background with nohup (poll with
   sleep 60; a Short takes about 3 minutes, a video about 6). If it stops with SCRIPT TOO LONG, shorten the lines and
   rebuild. make.sh also writes out/vraNNN_thumb.jpg; look at every thumbnail with Read (logo sharp and whole, role, city
   and pay legible). Check every output: ffprobe size (1080x1920 Short under 60 s; 1920x1080 video 75–330 s); extract
   frames at 2 s, the middle and 2 s before the end and look at them with Read — wordmark, title, employer logo, place,
   pay chip, card points and captions legible, nothing overlapping or cut off. Fix and rebuild anything that fails.

8. Host temporarily WITHOUT touching other files (other series share the branch): `git clone --depth 1 -b media
   https://github.com/ramatladi/videosyndication /tmp/mediahost` (or pull if present), copy each out/vraNNN.mp4 (and, for
   the video only, out/vraNNN_thumb.jpg) in, commit and push (pull --rebase and retry if rejected); confirm each
   https://raw.githubusercontent.com/ramatladi/videosyndication/media/vraNNN.mp4 (and …/vraNNN_thumb.jpg) returns 200 with
   curl.

9. Schedule each upload: `python3 veritas/describe.py veritas/jobs/vraNNN.json` → yt_title, description, tags. Before
   scheduling, confirm that neither the job file nor that output contains "newsflix" or "news flix" in any letter case
   (if it does, rewrite it). Immediately before each createScheduledPost, call getScheduledPosts again and `git pull
   --rebase origin main` to re-read the ledger: if that slot is now filled (another run got there first), do not
   schedule it — remove its files from the media branch and drop its job file. createScheduledPost blogId "7610311",
   date = its slot as an ISO time with the New York offset (a slot already less than 30 minutes away or past: now + 30
   minutes, at least 40 minutes apart from the day's other post). info: {"autoPublish": true, "descendants": [], "draft":
   false, "firstCommentText": "", "hasNotReadNotes": false, "media": ["<raw URL>"], "videoThumbnailUrl": "<raw thumb
   URL>" (videos only; omit for Shorts), "mediaAltText": [], "providers": [{"network": "youtube"}], "publicationDate":
   {"dateTime": "<slot local, YYYY-MM-DDTHH:MM:00>", "timezone": "America/New_York"}, "shortener": false,
   "smartLinkData": {"ids": []}, "text": "<description>", "youtubeData": {"title": "<yt_title>", "type":
   "<short|video>", "privacy": "public", "tags": <tags>, "category": "SCIENCE_TECHNOLOGY", "madeForKids": false,
   "isAiGeneratedContent": false}}. If a call times out or is unclear, wait 60 s and check getScheduledPosts before
   retrying once. Only if Metricool rejects the thumbnail itself (VIDEO_THUMBNAIL_NOT_APPLICABLE), schedule again without
   videoThumbnailUrl and say so in the report.

10. Immediately after each post exists, add it to veritas/ledger.json ({"id", "source_id", "employer", "title", "url",
    "format", "date": TODAY, "slot": "TODAYTHH:MM" (the planned slot, even if published later), "status": "scheduled",
    "metricool_uuid", "media_url": <media URL in the response>, "thumb_url": <videoThumbnailUrl in the response, or
    "">}) and commit and push the job file and ledger to main (never videos).

11. For each post whose response media URL starts with https://static.metricool.com, `git rm` its vraNNN.mp4 and
    vraNNN_thumb.jpg on the media branch, commit and push.

12. Report: if all missing slots were scheduled, end with a short summary in your final reply (each slot: employer,
    role, city, pay, format, time ET, Metricool plannerUrl) and send no notification. If any slot could not be filled
    (no usable jobs, fetch failed, build failed twice, Metricool refused, missed because it was more than 3 hours past,
    anything else), send ONE PushNotification saying exactly which slots are empty and why, and what you tried.

## Run discipline
- Time limit: 3 hours of working time. Time the session was paused does not count: if the clock jumps forward by more
  than 15 minutes between steps without you having waited (sleep or polling), the session was paused. After a pause, do
  not stop: re-check the time and the slots (step 1 and the re-check in step 9), keep filling the slots that are still
  ahead or less than 3 hours past, skip the ones more than 3 hours past, and report the pause. If the New York date has
  changed since the run started, stop starting new work for the old TODAY, clean up as below and report.
- When the time limit is reached, stop starting new work, finish or undo the step in progress so nothing is left
  half-done (no file left on the media branch without its post, no half-written ledger row), then report what was done
  and what was not.
- Never wait on a held or refused action. If a tool call is denied, blocked, or waiting for approval, do not retry it and
  do not look for another route around it. Skip that step, carry on with whatever can still be done safely, and report
  exactly which step was skipped and why.
- If the run cannot produce its main output, send ONE PushNotification saying what failed, why, and what you tried, even
  where the instructions above say to stop silently.
