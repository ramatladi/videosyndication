# Wise Words with Marco Reyes — writing guide

**Title check before every post (Sello, 25 Dec 2026; binding, also where a task prompt does not mention it).** Right before each
`createScheduledPost`, run `python3 title_guard.py "<the exact title>"` from the repo root, for the YouTube title and for a TikTok, Instagram or
Facebook title if there is one. `HOLD` (exit code 1) means the title is cut off, has broken characters or is unfinished: rewrite it and run the
check again. Never post a held title and never change the check to let one through. It cannot tell whether a title is true, so read it against the
video as well.

**Two formats from 25 Dec 2026 (Sello):** the 20:00 VIDEO keeps the full 2:55 six-quote story described below; the two SHORTS
(08:00 and 18:00) are 35–50 second one-quote stories, see "Shorts: 35–50 seconds". This overrides any length, word count or quote
count in a task prompt.

A recurring story video, **exactly 2:55**, rendered in two versions from the same script:
`out/wwNNN.mp4` (1080×1920) and `out/wwNNN_yt.mp4` (1920×1080).
Marco Reyes — a round, jolly, old-school storyteller with a white handlebar moustache, red bow tie,
green cardigan and gold glasses parked on his bald head — tells one short story while we see him out in
the world (see "Marco on the move" below), and every turn in the story lands on a famous quote.
The studio art lives in `wisewords/scene.py`; `render.py` handles the camera (alternating wide and close
shots).

**No text on screen (Sello, 10 Dec 2026).** Episodes show no quotes, captions, titles, headline bands,
LIVE pill or lettering of any kind: Marco's voice carries everything. `render.py` draws none of them;
never add text back.

## Where episodes go (from ww030, 23 Oct 2026)
- YouTube channel "Marco Reyes - Mr. Wise Words" (@MrWiseWords, Metricool brand 7614792): from 30 Nov 2026 THREE uploads a day (Sello, 29 Nov 2026; it was six), every one a different episode: 2 Shorts (35–50 s, the 1080×1920 file, YouTube type "short") at 08:00 and 18:00 America/New_York, and 1 regular video (the 1920×1080 file, YouTube type "video") at 20:00. The 12:00 Short, 15:00 video and 22:00 Short are retired: never fill them. Why: at six a day the channel averaged about 20 views an upload, and after 15 Nov most uploads got 1–6 views; fewer, stronger episodes get more of YouTube's test audience each.
- TikTok + Instagram Reels (Metricool brand everythingyouwant_tv, 7321327): only the video-slot episode, as their 1080×1920 version, at the same time as the YouTube video.
- Nothing goes to the everythingyouwant_tv YouTube channel any more (episodes up to ww029 stay there).
- Titles and descriptions never carry #shorts.
- **The full story goes in the description (Sello, 10 Dec 2026).** The post text is the whole story as Marco
  tells it, chapter by chapter with the family questions, then the hashtags: build it with
  `python3 wisewords/describe.py wisewords/episodes/wwNNN.json`. Use its `youtube` text for YouTube and its
  `social` text (cut at 2,200 characters with a pointer to YouTube) for TikTok and Instagram. The episode's own
  `description` field only supplies the hashtags. describe.py also refuses any text that names a quote's author.

## Continuity rules (Sello, 10 Nov 2026)

Every run works through these steps in order, before starting new work:

1. **Resume first.** Look for work from the last 36 hours that was made but never posted: an episode JSON in wisewords/episodes/ with a row in wisewords/EPISODES.md. Check Metricool (getScheduledPosts on the brand, from that day to tomorrow) for a post with its title. A post whose YouTube status is ERROR also never aired, even though its title is there (23 Dec 2026: "Quota exceeded"): resume it in the next empty slot of the same kind, YouTube only if its other networks went out, unless a later post already carries the title. If there is none, it never aired: render it again if its video file is gone, host it, schedule it in this run's slot (or at now + 30 minutes if this run's slot has passed), and update the ledger. Only then move on to new work, and never make new work for a slot this resumed item filled. Episodes ww001–ww203 were deleted from the channel by Sello on 10 Dec 2026: never resume, re-render or re-post any of them.
   **Refused for the upload quota (30 Dec 2026).** Metricool's YouTube allowance is shared and is renewed at midnight Pacific time (03:00 ET). From
   23 to 30 December it was used up for 9 of the 32 posts due between 18:00 and 03:00 ET, and for 1 of 46 at other times; ww254 was refused twice
   in the 20:00 ET slot. So a refused VIDEO is not put back into a 20:00 ET slot: schedule it for a free time between 04:00 and 14:00 ET, at least
   40 minutes from any other post. It is then that day's VIDEO: mark that day's 20:00 ET slot FILLED in EPISODES.md. A run whose slot is marked
   FILLED for its date stops silently, even when Metricool shows no post in the slot. A refused SHORT goes into the next 08:00 ET slot.
2. **Missed slots.** If a slot from the last 6 hours is empty because an earlier run failed or never ran, fill it with resumed or new work at now + 30 minutes, at most two make-up posts per run and 40 minutes apart. Leave slots older than 6 hours empty: never flood the channel to catch up.
3. **Record as you go.** Commit the episode JSON and EPISODES.md file right after writing it, and add the ledger or log entry right after createScheduledPost returns, so a run that dies part-way leaves enough behind for step 1 of the next run.
4. **Leftover hosted files.** Remove files on the media branch belonging to this series that are older than 24 hours, once Metricool has its copy (the post exists) or the item is logged as posted. Leave anything newer: it may belong to a run in progress.
5. **Refused or held steps.** If hosting, scheduling or any other step is refused or held for approval, do not retry it and do not look for another route around it. Leave the item committed but unposted, so step 1 of the next run picks it up, and send ONE PushNotification naming the step and the exact message.

## Shorts: 35–50 seconds (Sello, 25 Dec 2026)
Why: the 2:55 Shorts lost most viewers early; the big Shorts channels run 28–58 seconds.
- `"format": "short"` at the top of the episode JSON, `"speed": 0.92`, **three segments, about 90–115 spoken words**. Working example:
  `wisewords/examples/ww_short_example.json` (40.8 s). `make.sh` then builds only `out/wwNNN.mp4` (1080×1920); check 35–50 s, not 175.
  The renderer stops with `SCRIPT TOO LONG` / `SCRIPT TOO SHORT` and the seconds to cut or add.
  1. Open (2–3 lines): the story's most striking moment first, then who it is and the one problem. No greeting, no "Good evening", no
     introduction of Marco or the show.
  2. The turn (3–4 lines): what goes wrong, then the ONE quote spoken in full by someone in the story, then what the person does next.
  3. Close (1–2 lines): how it ends, in one line that lands. No recap, no lesson list, no "Good night".
- It is a complete small story, never a trailer for the video or a cut of it. One quote only; the accuracy rule and the rule that no
  author is ever named apply unchanged. No family question. Pick a different person and problem from that day's video.
- A resumed Short that never aired and was written at 2:55 is first cut down to this format (same person, one quote), then rendered.
- Log its real length in EPISODES.md ("SHORT 08:00 ET, 0:42").

## Cover pictures never repeat (Sello, 25 Dec 2026)
Two videos in a row showed the same skydive. `reel.py` now opens every episode on the next scene in the library (18 in turn, by episode
number), so neighbouring uploads open on different pictures. For every YouTube post, Short or video, also send
`"videoCoverMilliseconds": 500` in createScheduledPost so the opening picture is the cover. If Metricool rejects the request with
VIDEO_THUMBNAIL_NOT_APPLICABLE, send it again without that field.

## Audience and tone
- **Audience: the USA, 18+ target.** The show is published as NOT "made for kids".
- **Keep it very simple** — short sentences and everyday words a 10-year-old could follow — but
  the story, characters and examples are fully adult: jobs, bills, layoffs, family, health,
  friendships, starting over. Nothing that makes the viewer feel like a child (no school
  classrooms, crayons, playgrounds, "the new kid", parents' rules).
- **Never call the audience children.** Greet "everyone"; say "you".
- Warm, wry, a little funny. Marco may make one gentle joke about himself per episode.
- American English: US spelling (pedaling, color, favorite, mom), US references and units (dollars, miles, Fahrenheit, 401(k), the DMV, Thanksgiving).

## Never mention AI
No caption, title, description, tag or spoken line may say or hint that AI or a computer wrote, made or
chose anything. Present every video as our own.

## Quotes
- Six quotes per video (one per Short), mixing eras and kinds of people (scientists, athletes, writers,
  leaders, philosophers, ancient sayings). Take them from BrainyQuote and other reputable
  quote sources (Wikiquote, Quote Investigator, the original speech, book or interview).
- **Accuracy rule:** use only quotes whose wording and attribution you can confirm. Check every
  quote on Wikiquote or Quote Investigator; if a quote is listed as "misattributed" or
  "disputed", don't use it (common traps: many "Einstein", "Mark Twain", "Buddha",
  "Maya Angelou", "Dr. Seuss" and "Oscar Wilde" lines).
- Each quote is under 25 words. No song lyrics, no poems or verse, no lines from films or TV.
- No quotes from living politicians, no political, religious or divisive topics, no tragedy.
- Reusing quotes is allowed (Sello, 10 Dec 2026: he deleted every episode up to ww203 from the channel, so old
  quotes may come back). Just don't repeat a quote used in the last 30 episodes of `wisewords/EPISODES.md`, and
  still avoid authors used in the last 6 episodes.
- **Never reveal who said a quote (Sello, 10 Dec 2026).** No spoken line, title, description, TikTok caption
  or tag may name the quote's author or hint who it is ("a famous inventor", "the Revolution writer"). The quote
  enters the story as something a character says, remembers, reads on a note or was told by someone in the story
  ("Her grandma used to say:", "Earl had taped a card to the mirror:"), and Marco never says where it came from.
  Still fill in `author` in the JSON and still confirm the wording and author on Wikiquote or Quote Investigator
  (the accuracy rule below this list stays), and keep listing authors in EPISODES.md, which is never published.
  `render.py` (run first by `make.sh`) stops with `QUOTE SOURCE REVEALED` if any author's name appears; rewrite
  that line, never blank out the `author` field to get past it.

## Structure of the 2:55 video: one story told through six quotes
Do NOT read a quote and then explain it. Marco tells ONE continuous story about one ordinary
American (a name, a town, a job, one problem) across six chapters. In each chapter something
happens, the character remembers or hears the quote at that moment, and what they do next
shows the lesson. The quote is the turning point, never a lecture. Never use a market-report,
stock-ticker or finance-jargon framing (indices, "trading at", "closed higher") — just a plain life story.
1. Open — COLD OPEN FIRST (from 30 Nov 2026): the very first spoken line is the story's most
   striking moment in one short sentence, before any greeting ("Forty-nine years old, and she had
   never once driven a car. Then the bus route was cut."). Viewers decide in the first two seconds
   whether to keep watching; a greeting there loses them. Then "Good evening, everyone. I'm Marco
   Reyes, and this is Wise Words." + who the story is about (≈4–5 lines in all). The open segment's
   `quote` field carries the same hook in a few words (it is not shown on screen).
2–7. Six chapters (`head`: "CHAPTER N: SHORT TITLE"), 4–5 lines each: what happens, how the
   quote enters (a memory, a note, something a friend says), the quote spoken in full as its
   own line, then the action it leads to.
8. Sign-off — a one-line recap of the six lessons as actions, then "I'm Marco Reyes. Good night."
Marco raises his hand exactly when he says the quote (nothing is shown on screen), so the quote line
must contain the quote's words as written in `quote`.

About **400–430 spoken words** in total. The renderer stops with `SCRIPT TOO LONG` / `SCRIPT TOO
SHORT` and the number of seconds to cut or add.

## Marco on the move: the scene reel (Sello, 10 Dec 2026; replaces the studio desk)
Marco no longer sits at the studio desk. He tells the story over a reel of short scenes made once with Creative
Claw from the saved "Marco Reyes" Character (`wisewords/host/scenes.json`): walking a city street, driving, on a
plane, on a beach at sunset, by a window at dusk, in a luxury car showroom, outside a seaside mansion, in a menswear
boutique, and (added 10 Dec 2026, each carrying the official Contifield, Frontier36 and Nuna Gaming logos with
their web addresses) hiking, tennis, ice hockey, skydiving, paragliding, in a Rolls-Royce Phantom, in a mine,
fishing with friends on a lake, riding a horse on the beach and on a quad bike in the city; and with his family:
his WIFE in their lounge, his SON on a golf course, his DAUGHTER beside his private jet, and his wife and daughter
receiving gift-wrapped Mercedes cars at the mansion (that scene takes turns with their own). His mouth is hidden in every scene (side or back view, or a face scarf; the wife and daughter wear a
niqab, the son a scarf), so nothing is lip-synced: Sello chose this because per-episode lip-sync costs too much.
`reel.py` cuts a new scene about every 7 seconds with a short cross-fade, changes scene at each chapter, mirrors a
scene used twice (never a branded scene: its logos would read backwards), starts a long clip at a different
point each time, and plays only the clean part of a clip when scenes.json gives an "end"; the wide (YouTube video) version uses each scene's own 16:9 clip ("wide" in scenes.json, made 11 Dec 2026 from the same first frame widened to 16:9) and fills the frame; only a scene without a "wide" clip falls back to the 9:16 clip in the middle over a blurred copy. A new scene needs both versions.
`STYLE=studio` brings back the old desk host (with its lip-sync check) for tests only.
- **Family questions.** In about two chapters per episode, one of Marco's family asks him a short question about
  the story, and he answers before carrying on: a line written as `{"who": "daughter", "text": "Dad, did she give
  up?"}` (who = wife, son or daughter) and `"scene": "<who>"` on that segment, so the chapter opens on that scene.
  One family member per episode, rotating wife, son, daughter. They call him "Marco" (wife) or "Dad". Keep each
  question under 15 words; it counts toward the spoken words.
- **Voices are free** (Kokoro, rendered in the workspace): Marco am_onyx, wife bf_emma (British English), son
  am_michael and daughter af_bella (American). Sello (10 Dec 2026): keep American and English accents; no paid voices.
- **Never make new scenes or clips in a daily run.** The library was made once; reuse it. Creative Claw credits are
  only spent when Sello asks for new scenes.

## The 3D Marco host (Sello, 1 Dec 2026; retired 10 Dec 2026, kept for STYLE=studio tests)
Marco is a 3D-animated host (saved in Creative Claw as the Character "Marco Reyes"), and his mouth is LIP-SYNCED to
his voice. Sello's rule (1 Dec 2026, after the first 3D episode went out with a mouth that ignored the voice): never
publish an episode whose mouth doesn't match the speech.
- How: `host.py` `Lips` takes the studio keyframe for the format and the same picture re-drawn once with the mouth
  slightly open, "ah", "oh", "ee" and the eyes shut (URLs in `wisewords/host/host.json` "lips"). For every frame it
  swaps in the mouth the voice calls for (loudness picks how open, brightness picks ee/ah/oh), closes it in every
  pause, blinks every few seconds and adds gentle breathing; `render.py` moves the camera. The three 8-second
  "talk/gesture/emphasis" loops are NOT used any more: their mouths moved on their own cycle (`LIPS=0` brings them back
  for tests only).
- Check: `make.sh` ends with `qc_lips.py`, which compares the mouth track with the finished video's soundtrack (mouth
  open in at least 75% of spoken frames, closed in at least 90% of pauses, offset within 2 frames). If it prints
  `LIP SYNC FAILED`, do not publish: fix and render again. Also look at one close frame mid-word and one in a pause.
- Never make new host images or clips in a daily run: they were made once, and Creative Claw credits belong to Mirage.
  Paid per-episode lip sync (about 15 credits a second, ~2,000 an episode) is not used for the same reason.

## Titles that get watched (Metricool, Nov 2026)
The best episodes (126–774 views) had titles that state a specific, surprising person and a turn:
"Too Shy to Speak, She Picked Up a Camera. Then Butte Saw Itself", "Everyone Said He Was Funny. Then
He Grabbed the Open Mic", "31 and Never Drove a Car. Then the Bus Broke Down". Write titles that way:
an age, job or trait + the problem, then a short "Then…" turn. Never put the quote count or the word
"quotes" in the title ("Six Famous Quotes Fixed It" titles got 1–4 views): the quotes are the reward
inside the story, not the hook.

## Episode JSON (`wisewords/episodes/wwNNN.json`)
```
{
  "voice": "am_onyx", "speed": 0.86,
  "segments": [
    {"head": "CHAPTER 1: THE COUCH",            // chapter label for the script only, not shown on screen
     "quote": "…exact quote…", "author": "Albert Einstein",
     "lines": ["spoken line", "spoken line", …]}   // one sentence or two short ones per line
  ],
  "youtube_title": "…under 70 chars, a story hook, no #shorts",   // see "Titles that get watched"
  "description": "…2 sentences + 3–5 hashtags (no #shorts), no quote authors named; only its hashtags are published, the post text is the full story from describe.py…",
  "tiktok_caption": "…under 150 chars with 3–5 hashtags…",
  "tags": ["quotes", "life advice", …]
}
```
The open and sign-off segments also need `head`, `quote` (a one-line summary card) and `author`.
Write numbers as words in `lines` ("one hundred percent") so the voice reads them right.

Build: `./wisewords/make.sh wisewords/episodes/wwNNN.json` → `out/wwNNN.mp4` + `out/wwNNN_yt.mp4` (about 8 minutes;
run it in the background and poll render.log for the two DONE lines).
