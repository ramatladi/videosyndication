# Veritas Recruitment Agency — daily run (1 Short + 1 video)

> **Binding since 11 Dec 2026: read [VIDEO_STANDARD.md](../VIDEO_STANDARD.md) first.** 4K only (Shorts 2160x3840, videos 3840x2160), 2 Shorts + 1 video per channel per day, narrator plus the job's key facts on screen (Veritas exception, 13 Dec 2026: logo, role, city, pay, scene points, animated; never captions), the channel's official logo, a different look and sound for every upload, nothing overlapping. It overrides any resolution, caption, cadence or on-screen-text rule below. Old-format items are never staged or uploaded, and the publishers stay off until the first 4K batch is reviewed.

The scheduled task "Veritas Recruitment Agency — daily US tech jobs" (01:47 America/New_York) follows this file step by
step. From 30 Nov 2026 the channel gets TWO uploads a day (Sello, 29 Nov 2026, after a month of 5–8 uploads a day
averaged about 12 views each): one Short and one video, each a DIFFERENT open US tech job read aloud by a natural voice,
with the full job details and the employer's own application link in the description, on the Veritas Recruitment Agency
YouTube channel. Since 10 Dec 2026 uploads go through Sello's Google upload app, NOT Metricool (Sello gave the Metricool
slot "7610311" to another channel that day; never post Veritas through Metricool again): this run builds and stages the
videos on the media branch, and the GitHub Action .github/workflows/skincare-upload.yml uploads them to
@VeritasRecruitmentAgency with the YouTube Data API at their slot times (`veritas/stage.py`). Audience: the USA. Work fully
unattended — never stop to ask. Never name, link or hint at Global Newsflix (the site whose jobs collection is used)
anywhere: not in a video, title, description, tag, file name, commit message or the public repo. Nothing may say AI made,
wrote or chose anything.

Slots today (America/New_York): S1 SHORT 08:15, V1 VIDEO 11:45. TODAY = today's date in America/New_York (YYYY-MM-DD)
when this run started. The old S2, S3, V2 and S4 slots are retired: never fill them, never treat them as missing.
If this run was started by the "Veritas backup check" task (the appended text says so), it is a normal run: do
everything below for the slots still missing.

1. Duplicates and clean-up. Clone the media branch now (`git clone --depth 1 -b media
   https://github.com/ramatladi/videosyndication /tmp/mediahost`, or `git pull --rebase` there if it exists). A slot is
   filled if veritas/ledger.json (on origin/main) has a release with that slot, or a media-branch
   veritas/<date>/manifest.json item has that "slot_et". A slot that is already more than 3 hours in the past is missed:
   skip it and list it in the report. Clean-up: for every veritas/*/receipt-ledger.json row on the media branch that
   has a youtube_id, `git rm` its vraNNN.mp4 and vraNNN_thumb.jpg at the media-branch root if they are still there, and
   set that release's "youtube_id" (and "status": "uploaded") in veritas/ledger.json on main; commit and push both. If
   the upload app has not signed in to the channel yet (the workflow log says "not signed in yet (skipped):
   @VeritasRecruitmentAgency"), still build and stage: the videos wait on the media branch and go out once Sello signs in.
   If no missing slots remain, stop silently.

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
   <url>}, ...], "logos": [...], "photos": [...]} for the chosen jobs and spares, where "photos" has one entry per job
   city not yet in veritas/photos/ on main: {"slug": <lower-case-hyphen city, e.g. "new-york-city">, "article": <its
   English Wikipedia article title, e.g. "New York City">}, and where "logos" has one entry per employer among them that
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
   City photos: copy each fetched veritas/fetched/TODAY/photos/<slug>.{jpg,png} and its <slug>.json credit to
   veritas/photos/ on main (look at the photo with Read first: it must actually show the city, with no people as the
   subject and no watermark; if not, leave it out). A job whose city has no usable photo renders without one.

5. Write one job file per slot, veritas/jobs/vraNNN.json (`git pull --rebase origin main` first; NNN continues from the
   highest id in veritas/ledger.json and veritas/jobs/; if a push shows another run already used that number, renumber
   yours to the next free number), "format" "short" or "video" by slot, exactly in the structure of the examples
   (including job.logo = the employer's slug or "", job.photo = "veritas/photos/<city slug>.<ext>" when the city has a
   photo there (else leave it out; describe.py adds its credit to the description), and job.short_title = the role in a few words for the thumbnail):
   everything only from that job's fetched posting text; summarised in your own words (pay, requirements and benefits
   exact); no invented facts; "apply_url" = the job's URL; lines written for the voice (numbers as words, "A W S", "C plus
   plus", "four-oh-one-k") with "show" captions where the written form differs; voices rotate af_heart / am_michael / af_bella / am_fenrir (never the same voice as the previous upload);
   Shorts about 130–150 spoken words (5 scenes), videos 300–380 (6 scenes). yt_title follows the GUIDE's title rules
   (the video's title is search-first). Write a unique `description_intro` and a job-specific spoken opening and closing
   for each upload, following the guide. Verify the full official vacancy URL and pay before using them. The voice
   directs viewers to the application URL in the last scene and also in the first scene of the full video. The last
   card's first point is "Application link in the description".
   `python3 veritas/describe.py veritas/jobs/vraNNN.json` must succeed for each.

6. Independent fact check (mandatory): launch one Agent (general-purpose) that has not seen your work. Give it only the
   job file paths and, for each, the matching fetched posting saved to a local file (`git show
   origin/veritas-data:veritas/fetched/TODAY/<file>.json > /tmp/posting_<NNN>.json`). Ask it to check every fact in each
   job file (title, employer, location, workplace, pay, requirements, benefits, notes, apply_url, and what the spoken
   lines and bullets claim) against the posting and list every error with the correction. Apply its corrections.

7. Build: `./veritas/make.sh veritas/jobs/vraNNN.json` for each, both at once in the background with nohup (poll with
   sleep 60; a Short takes about 4 minutes, a video about 7–8). If it stops with SCRIPT TOO LONG, shorten the lines and
   rebuild. make.sh also writes out/vraNNN_thumb.jpg; look at every thumbnail with Read (logo sharp and whole, role, city
   and pay legible). Check every output: ffprobe size (2160x3840 Short, 3840x2160 video, within VIDEO_STANDARD limits); extract
   frames at 2 s, the middle and 2 s before the end and look at them with Read — channel logo, employer logo, role,
   place, pay and card points legible, nothing overlapping or cut off. render4k.py stops with LAYOUT if anything would
   leave the safe area or overlap. It prints the job's `style`; add it to the ledger entry, and if today's two uploads
   came out with the same palette or background, pin a different one with "style": {...} in the job file and rebuild.

8. Host temporarily WITHOUT touching other files (other series share the branch): `git clone --depth 1 -b media
   https://github.com/ramatladi/videosyndication /tmp/mediahost` (or pull if present), copy each out/vraNNN.mp4 (and, for
   the video only, out/vraNNN_thumb.jpg) in, commit and push (pull --rebase and retry if rejected); confirm each
   https://raw.githubusercontent.com/ramatladi/videosyndication/media/vraNNN.mp4 (and …/vraNNN_thumb.jpg) returns 200 with
   curl.

9. Stage each upload for the Google upload app: `python3 veritas/describe.py veritas/jobs/vraNNN.json` must succeed and
   neither the job file nor its output may contain "newsflix" or "news flix" in any letter case (if it does, rewrite
   it). Re-read veritas/ledger.json (`git pull --rebase origin main`) and the media branch just before staging: if that
   slot is now filled (another run got there first), remove your files from the media branch and drop your job file.
   Then, in /tmp/mediahost: `python3 /home/claude/videosyndication/veritas/stage.py /tmp/mediahost
   /home/claude/videosyndication/veritas/jobs/vraNNN.json <slot as YYYY-MM-DDTHH:MM America/New_York>` (videos also
   `--thumb out/vraNNN_thumb.jpg`; the thumbnail must already be in the media checkout). A slot already less than 30
   minutes away or past: use now + 30 minutes as the slot, at least 40 minutes apart from the day's other upload. Commit
   and push the media branch (pull --rebase and retry if rejected). The uploader runs hourly at :41; it schedules a
   future slot on YouTube (private until the slot time, then public) and posts an overdue one at once. Never post through
   Metricool, never upload to YouTube yourself.

10. Immediately after staging, add each upload to veritas/ledger.json ({"id", "source_id", "employer", "title", "url",
    "format", "date": TODAY, "slot": "TODAYTHH:MM" (the planned slot, even if published later), "status": "staged",
    "publisher": "google-app", "media_url": <raw media-branch URL>, "youtube_id": null}) and commit and push the job file
    and ledger to main (never videos). The video files stay on the media branch until a later run's step 1 sees their
    youtube_id.

11. Check the hand-off: `gh workflow run skincare-upload.yml --ref main` (or wait for the next hourly run), watch it with
    `gh run watch <id>` (at most 25 minutes) and read its log for your slugs: "uploaded <id> (scheduled …)" is success;
    "not signed in yet" means Sello still has to sign the channel in (say so in the report); "quota reached" means the
    next hourly run continues. Record any YouTube id in veritas/ledger.json.

12. Report: if all missing slots were scheduled, end with a short summary in your final reply (each slot: employer,
    role, city, pay, format, time ET, and the YouTube id or "staged, waiting for the uploader") and send no notification. If any slot could not be filled
    (no usable jobs, fetch failed, build failed twice, staging failed, missed because it was more than 3 hours past,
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
