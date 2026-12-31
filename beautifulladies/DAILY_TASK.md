# Beautiful Ladies Only — daily publishing task

**Title check before every post (Sello, 25 Dec 2026; binding, also where a task prompt does not mention it).** Right before each
`createScheduledPost`, run `python3 title_guard.py "<the exact title>"` from the repo root, for the YouTube title and for a TikTok, Instagram or
Facebook title if there is one. `HOLD` (exit code 1) means the title is cut off, has broken characters or is unfinished: rewrite it and run the
check again. Never post a held title and never change the check to let one through. It cannot tell whether a title is true, so read it against the
video as well.

Channel: YouTube **Beautiful Ladies Only** (@BeautifulLadiesOnly, channel ID `UCog0c7ed2gre4xO1nzibhoA`).
In Metricool it sits under the brand **"everythingyouwant_tv"** (blogId `7321327`, timezone Africa/Johannesburg).
Post to **YouTube only**. Never add that brand's Facebook, Instagram or TikTok accounts.

Each run builds and schedules the **next day's** batch: **5 Shorts and 1 video** (from 2 Dec 2026).

## What gets views (Metricool, Nov 2026; Sello asked on 1 Dec 2026 for every upload to aim at the most views)
- Shorts are the channel: they averaged about 450 views, and the best reached 1,000–1,830. The 3-minute videos averaged
  about 65, so the channel now makes 5 Shorts and 1 video a day instead of 4 and 2.
- Shorts stay **30 seconds** (Sello, 1 Dec 2026): 6 pictures x 5 s (4 photos + 2 clips), the strongest photo first.
- Titles: the best ones named one concrete look or place and carried one emoji: "Pool Days & Ocean Swims 🌊",
  "Beach Day Calm 👒 Summer Dresses & Swimwear", "Turquoise & Sunshine 🌊 Beach & Summer Style" (1,600–1,830 views).
  Write every title that way: a colour, a garment or a setting, one emoji, under 60 characters before " #shorts". Never
  "Relaxing Slideshow", "Lookbook" or "3 Minutes of …" (those averaged under 60 views).
- Photo 1 of every Short is the day's strongest bikini or swimwear shot: it is the frame people decide on.

## Continuity rules (Sello, 10 Nov 2026)

Every run works through these steps in order, before starting new work:

1. **Resume first.** Look for work from the last 36 hours that was made but never posted: a day plan (beautifulladies/days_<date>.json) or ledger entry for today or tomorrow whose posts are not all in Metricool. If today's posts are missing because yesterday's batch failed, fill today's remaining slots before building tomorrow's batch. Check Metricool (getScheduledPosts on the brand, from that day to tomorrow) for a post with its title. A post whose YouTube status is ERROR also never aired, even though its title is there (23 Dec 2026: "Quota exceeded"): resume it in the next empty slot of the same kind, YouTube only if its other networks went out, unless a later post already carries the title. If there is none, it never aired: render it again if its video file is gone, host it, schedule it in this run's slot (or at now + 30 minutes if this run's slot has passed), and update the ledger. Only then move on to new work, and never make new work for a slot this resumed item filled.
2. **Missed slots.** If a slot from the last 6 hours is empty because an earlier run failed or never ran, fill it with resumed or new work at now + 30 minutes, at most two make-up posts per run and 40 minutes apart. Leave slots older than 6 hours empty: never flood the channel to catch up.
3. **Record as you go.** Commit the day plan file right after writing it, and add the ledger or log entry right after createScheduledPost returns, so a run that dies part-way leaves enough behind for step 1 of the next run.
4. **Leftover hosted files.** Remove files on the media branch belonging to this series that are older than 24 hours, once Metricool has its copy (the post exists) or the item is logged as posted. Leave anything newer: it may belong to a run in progress.
5. **Refused or held steps.** If hosting, scheduling or any other step is refused or held for approval, do not retry it and do not look for another route around it. Leave the item committed but unposted, so step 1 of the next run picks it up, and send ONE PushNotification naming the step and the exact message.

6. **Never end a run with nothing (added 13 Nov 2026).** The 11 and 12 Nov runs stopped at the photo step ("blocked on photo fetch") and the channel posted nothing from 11 to 13 Nov. If fewer than 24 fresh photos turn up, work down this list before giving up:
   a. Try more of the search queries in step 2 (at least 8 different ones), and other free-search words such as maxi-dress-beach, one-piece-swimsuit, woman-yacht, beach-dress, swimwear-model, sundress, woman-resort, island-woman.
   b. If WebFetch of the search pages is refused or returns nothing, use WebSearch with `allowed_domains: ["unsplash.com"]` for the same words, WebFetch the individual photo pages it returns (`https://unsplash.com/photos/...`) and read the images.unsplash.com photo ID, photographer and alt text from each page.
   c. Use the `reserve` list in `ledger.json`: photos already reviewed and accepted but not yet used (move each one into `photos` with today's date when you use it). Top the reserve back up whenever a search gives more good photos than the day needs.
   d. If there are still not enough, make the Shorts first (5 photos each, then the videos), and schedule whatever is complete. A partial day is better than an empty one.
   e. Only if not one item can be made, send ONE PushNotification saying which of a–d failed and the exact error messages.

## Content rules (Sello's choices, 4 Nov 2026)
- Photos come from free sites only: Unsplash (free licence, not Unsplash+). Bikini and swimwear photos come first; any photo of a beautiful lady is fine.
- Present it as swimwear, beach fashion, travel and lifestyle. Titles, captions and thumbnails must not be suggestive.
- Only adults who are clearly adults. If age is in any doubt, skip the photo. Skip any photo whose alt text says "girl" or "teen".
- Use full-figure or lifestyle shots only. No body-part close-ups, no rear-focused shots, no bedroom or lingerie shots, no wet-shirt or similar shots, and no photos marked `flagged`. Look at every photo on a contact sheet before using it.
- Credit every photo twice: on screen (build.py does this) and in the description, with the photographer's name and Unsplash link.
- Music: existing Mirage Tropical Records tracks from Creative Claw (cdn.creativeclaw.co), kept in `tracks.json`. Every run adds newly released Mirage tracks and rotates the whole pool, least recently used first (see step 4). **Never generate new music for this channel**, because those credits are budgeted for Mirage.
- YouTube: `madeForKids: false`, `isAiGeneratedContent: false`, category `TRAVEL_EVENTS`, privacy public. Shorts use `type: "short"` with "#shorts" in the title.

## Formats
- Short: 1080x1920, 6 pictures (4 photos + 2 clips) × 5 s = 30 s ("secs": 5); music starts at the track's chorus, 40–60 s in.
- Video: 1920x1080, 12 pictures (9 photos + 3 clips) × 15 s = 3:00; music starts at 0. A video may reuse photos from that day's Shorts.

## Free video clips (Sello, 31 Dec 2026)
- From now on each Short has **4 photos and 2 clips** (still 6 x 5 s = 30 s) and the video **9 photos and 3 clips**. The first
  picture of a Short stays the day's strongest photo. If too few good clips turn up, fill the places with photos: clips never hold
  a post back.
- Find them with the Pixabay **videos** search, same key as the photo search: `https://pixabay.com/api/videos/?key=…&q=<query>&safesearch=true&video_type=film&per_page=40`.
  Queries: summer dress, woman beach walk, fashion model, beach fashion, woman sunset, resort, swimwear fashion, sun hat. Never
  write the key into a file, commit or message. Skip a hit with `isAiGenerated`.
- **Portrait clips (taller than wide) for Shorts**, landscape for the video; at least 1080 px on the short side, and at least as
  long as the scene (5 s in a Short, 15 s in the video).
- The content rules above apply to **every second** of a clip: make a strip of four frames across its whole length and look at it.
  Clearly adult, full figure or lifestyle, tasteful, no close-ups of the body, no rear-focused shots.
- Ledger entry, under `photos` like a photo: `"pixabay-video-<id>": {"source": "pixabay-video", "video": "<large url>", "photographer": "<user>", "date": "…"}`.
  `build.py` downloads it and credits "Video: … / Pixabay" on screen. In the description, credit it with
  `https://pixabay.com/videos/id-<id>/`. The 60-day no-repeat rule covers clips too.

## Daily slots (SAST, best YouTube hours from Metricool)
Shorts at 10:00, 12:00, 14:00, 16:00 and 19:00. The video at 17:00.

## Steps
1. `cd beautifulladies`. Read `ledger.json`. Never reuse a slug from `photos` used in the last 60 days, and never use a slug listed in `rejected`.
2. Find fresh photos. WebFetch Unsplash search pages, `https://unsplash.com/s/photos/<query>?license=free`, and ask for the image URL, the photo page URL (its slug is the last part), the photographer and the alt text. Rotate queries such as bikini-beach, swimwear-fashion, woman-beach, summer-dress-beach, woman-pool, woman-travel, resort-fashion, tropical-woman and beach-hat. You need at least 30 new usable photos plus 4 spare (6 per Short; the video may reuse them). The shell can reach images.unsplash.com but not unsplash.com.
3. Download candidates with `https://images.unsplash.com/<photo-id>?w=1440&q=85&fm=jpg`, build a labelled contact sheet with Pillow, look at it, and apply the content rules. Add every rejected slug to `rejected`, and add each accepted slug to `photos` as `{image, photographer, date}`.
4. Music: run `python3 tracks.py sync` (adds any new release in `../mirage/ledger.json` that has a Creative Claw `audio_url` and is at least 3:05 long), then `python3 tracks.py pick YYYY-MM-DD`. Use its `track_url` and `start` for each slot. Mention any newly added track in the report to Sello.
5. Write `days_YYYY-MM-DD.json` in the same shape as `days_2026-11-04.json`. Give each photo a short, non-suggestive mood caption, such as "Golden hour glow" or "Island time". Don't invent locations.
6. Pixabay photos (ledger `source: "pixabay"`, slug `pixabay-<id>`): download `largeImageURL` to `work/img/pixabay-<id>.jpg` as soon as you find it (the link expires); build.py then uses that file and credits "/ Pixabay" on screen. Credit lines in descriptions name the right site.
7. Run `python3 build.py days_YYYY-MM-DD.json`. Shorts take about 1.5 min each and videos about 4 min. Run long builds in the background and poll. Check one frame from each output.
8. Host the files: `git clone --depth 1 -b media https://github.com/ramatladi/videosyndication /tmp/mediahost`, copy them in as `blo-YYYYMMDD-short1..5.mp4` and `blo-YYYYMMDD-video1.mp4`, then commit and push. If the push is rejected, run `pull --rebase` and retry. Confirm that each `https://raw.githubusercontent.com/ramatladi/videosyndication/media/<file>` returns 200.
9. Schedule each file with Metricool `createScheduledPost`. The description is a one-line hook, then "Photos from Unsplash (Unsplash License), credited to:" with a bullet per photo (name – link), then "Music: “<title>” by <artist> (<style>) from Mirage Tropical Records." (or "Music: <style> from Mirage Tropical Records." when the track has no title), then 3–4 hashtags. Set `"shortener": true` in every post, so the long photo links show as short ones (Sello, 24 Dec 2026). If a call times out, check `getScheduledPosts` before retrying, and retry once at most.
10. Add the day to `ledger.posts` with its files and Metricool IDs. Commit `ledger.json`, `tracks.json` and the day file to `main` (fetch and rebase first), then push.
