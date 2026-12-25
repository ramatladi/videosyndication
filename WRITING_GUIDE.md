# Writing a new episode

**Title check before every post (Sello, 25 Dec 2026; binding, also where a task prompt does not mention it).** Right before each
`createScheduledPost`, run `python3 title_guard.py "<the exact title>"` from the repo root, for the YouTube title and for a TikTok, Instagram or
Facebook title if there is one. `HOLD` (exit code 1) means the title is cut off, has broken characters or is unfinished: rewrite it and run the
check again. Never post a held title and never change the check to let one through. It cannot tell whether a title is true, so read it against the
video as well.

Every episode is a fresh, original animated skit built on **what is trending in the United States this week**.
Each render makes two files: `out/epNNN.mp4` (9:16, for TikTok and Instagram) and `out/epNNN_yt.mp4` (16:9, posted to YouTube as a regular video, not a Short).
Each episode gets its **own cast and setting**, designed for that trend. Don't reuse the same characters day after day
(a character may return only if the trend calls for a recurring bit, and never two days in a row).

Episodes use the **cast engine**: one JSON file in `episodes/` with `"engine": "cast"`.
Full working example: `episodes/examples/cast_example.json`.
(The original barn episodes 001–002 used the legacy Marigold/Pip/Gourdon renderer — don't use that for new episodes.)

## Where episodes go (from 24 Oct 2026)
- YouTube channel **Best United States Cartoons** (@BestUnitedStatesCartoons, Metricool brand 7615469) gets three uploads a day, each a new episode
  (Sello cut it from six on 10 Dec 2026):
  1 regular video (1920×1080, type "video") at 12:00 America/New_York, 175–895 s, and
  2 Shorts (1080×1920, type "short", 35–50 s) at 10:00 and 18:00 America/New_York.
  The old 08:00 video slot and the 15:00 and 21:00 Short slots are retired: never fill them.
- TikTok + Instagram (brand 7321327) get only the video-slot episode, as their 9:16 version.
- Nothing goes to the everythingyouwant_tv YouTube channel any more (episodes up to 031 stay there).
- Films stay at 895 s or less, because the channel is not phone-verified.

### YouTube post text: the full dialogue (Sello, 24 Dec 2026)
Every YouTube video and Short carries everything that is said in it. `make_episode.sh` writes the post text to
`out/epNNN_youtube.txt` (description, "Full dialogue", hashtags; also `python3 post_text.py episodes/epNNN.json`). Use that file,
unchanged, as the Metricool `text` of the YouTube post (brand 7615469), also for resumed episodes and whatever a task prompt says about
the description. TikTok and Instagram keep the short description, because their captions are limited to 2,200 characters.
The text must fit 5,000 bytes: about 4,600 characters of dialogue including names. If the build stops with POST TEXT TOO LONG,
shorten or cut lines (this also caps films at roughly 4 to 5 minutes); never cut the text itself.

### Shorts
**Shorts run 35–50 seconds (Sello, 25 Dec 2026).** This replaces 2:55 and overrides any length, `target_seconds` or line count in a
task prompt. Why: only 42% of viewers stayed on the 2:55 Shorts, and the big Shorts channels run 28–58 s.
- `"format": "short"`, `"style": "cinema"`, `"length_reason": "YouTube Short"`; **14–18 short lines, about 95–125 words**, no `target_seconds`.
  The renderer ignores the intro card for Shorts and opens on the first spoken line; it stops with `SCRIPT TOO LONG` / `SCRIPT TOO
  SHORT` outside 35–50 s. Cut or add lines; never pad with pauses. Working example: `episodes/examples/short_example.json` (36.5 s).
- One joke, told whole: line 1 is the hook and names the situation, two quick escalations, a turn at about 25–30 s, a last button line.
  One to three places, two or three characters, 2–4 sound effects. A longer idea belongs in the 12:00 video, not in a Short.
- A resumed Short that never aired and was written at 2:55 is first cut down to this format, then rendered.
- Render vertical only: `SHAPES=vertical ./make_episode.sh episodes/epNNN.json` (1080×1920, 35–50 s, under 60 MB).
- Description: 2–3 lines + 3–5 general hashtags and #shorts (the full dialogue is added for you, see "YouTube post text"). Log the row as `SHORT · title (0:42)` with its real length.

### What gets watched on Best United States Cartoons (Metricool, Nov 2026)
Binding for both cartoon tasks (Shorts and films) from 30 Nov 2026, for `youtube_title`, the premise and the intro hook.
- The hits were everyday, instantly relatable moments, told in a title that reads like a text message or a one-line
  scene, with a short turn and one emoji: "The email said free donuts. The whole office ran. The new guy sent it 🍩"
  (1,295 views), "Mom just texted: five minutes away. Go. Go. GO. 🏃" (1,022), "She texted back 'Had fun.' WITH a
  period. We need to talk about it 📱" (557), "Grandma replied with one letter. K. With a period. 😳" (255).
  Write every title like that: first person or a plain scene, a specific detail, then the twist; at most 90 characters.
- Never add a label suffix such as "| Funny Cartoon", "| Funny Family Cartoon" or "| Funny Office Cartoon": those
  titles averaged under 10 views. Never title an episode as an event or a list ("The Thanksgiving Lineup Just Dropped",
  "Then vs Now: …", "It's Time: The Great Christmas Switch"): 3–7 views.
- Pick premises from universal situations people live every week (family group chats, mom and grandma, the office,
  roommates, pets, bosses, siblings) and use the day's trend only as the format; a holiday or a date is seasoning,
  never the whole joke.
- The intro hook says the title's situation in the first two seconds; the first spoken line is already the joke's set-up.

### Trade secret
Never disclose how the cartoons are made or that they are based on trends. No title, description, tag, hashtag, caption, intro card,
on-screen text or line of dialogue may use the words trend, trending, viral, inspired by, based on, remake or parody; name TikTok,
Instagram, Reels, YouTube Shorts or Google Trends as a source; use a hashtag that names a trend, format or sound (use only general
hashtags such as #cartoon #animation #funny #comedy #cartoons plus topic words like #roommates or #halloween); or mention tools, code,
rendering, voices, scripts, scheduling or automation. Present every episode simply as an original cartoon. The trend research stays
internal: only in the episode JSON's "trend" and "length_reason" fields and EPISODES.md.

## 0. Resume an unaired episode first (from 8 Nov 2026)

Runs sometimes die partway through, for example when the cloud machine restarts during a long render. When that happens the episode file and its EPISODES.md row are already committed, but the video was never posted. So before researching or writing anything new, every run of the cartoon tasks (films and Shorts) does this:

1. Look at the EPISODES.md rows from the last 36 hours that match this run's format (non-SHORT rows for the film task, SHORT rows for the Shorts task).
2. For each, call getScheduledPosts on brand 7615469 for the day of that row through tomorrow, and look for a post whose YouTube title equals the episode's youtube_title. A post whose YouTube status is ERROR also never aired, even though its title is there (23 Dec 2026: "Quota exceeded"): resume it in the next empty slot of the same kind, YouTube only if its other networks went out, unless a later post already carries the title.
3. If an episode has no post, it never aired: do not write a new episode for this slot. Render that episode from its existing episodes/epNNN.json (same shapes as the task normally renders), check it as usual, host it, schedule it in this run's slot with its existing title, description, tags and caption, and remove it from the media branch once Metricool has its copy. Add "(aired late)" to the end of its EPISODES.md title cell.
4. Only when no unaired episode is found, carry on with step 1 below as normal.

### Continuity rules (Sello, 10 Nov 2026)
Same protection as Mirage, Wise Words, Veritas and Beautiful Ladies Only, so a usage-limit outage, a stalled session, a machine restart or a refused step no longer loses a slot. They apply to both cartoon tasks (films and Shorts), in this order, before new work:

1. **Resume first** (step 0 above). If this run's own slot has already passed, schedule the resumed episode at now + 30 minutes. Never make new work for a slot a resumed episode filled.
2. **Missed slots.** If a slot of this task from the last 6 hours is empty because an earlier run failed, stalled or never ran, fill it with resumed or new work at now + 30 minutes: at most two make-up posts per run, 40 minutes apart. Leave slots older than 6 hours empty: never flood the channel to catch up.
3. **Record as you go.** Commit and push episodes/epNNN.json and its EPISODES.md row right after writing them, before rendering, so a run that dies during the render leaves the episode behind for step 1 of the next run. Write episodes one at a time: never leave a written episode only on the machine.
4. **Leftover hosted files.** Remove cartoon files (epNNN.mp4, epNNN_yt.mp4) on the media branch that are older than 24 hours once Metricool has its copy (the post exists) or the episode is logged as aired. Leave anything newer: it may belong to a run in progress. A run that stops before scheduling takes its own just-hosted file back off the media branch.
5. **Refused or held steps.** If hosting, scheduling or any other step is refused or held for approval, do not retry it and do not look for another route around it. Leave the episode committed but unposted, so step 1 of the next run picks it up, and send ONE PushNotification naming the step and the exact message.

Keep long films quick to finish: write and commit the episode, then render straight away, so most of a run's time is the render and a restart costs as little as possible.

## 1. Find the trend (every episode)
Research before writing (WebSearch/WebFetch), US-focused, this week:
- TikTok trends this month (e.g. newengen.com/insights "<month> <year> TikTok trends"; also "TikTok trending sounds this week")
- Instagram Reels trends, YouTube Shorts trends
- Google Trends US daily: https://trends.google.com/trends/trendingsearches/daily?geo=US

Pick the **most trending format or topic that works as a dialogue skit** (POV, "answer in one word", documentary narration,
"tell me without telling me", absurd-rule skit, bait-and-switch, reaction, interview, a viral challenge acted out by characters,
a big sports weekend, a holiday, the weather, a hyped release referred to generically…). Prefer a different format from the last 3 episodes in `EPISODES.md`.

**Never:** tragedies, crime, violence, politics, health scares, real people or their names, brand / team / show / product names,
logos, copyrighted characters, lyrics or quotes. Refer to things generically ("the big game", "that new show everyone is watching").
All-ages, US-English.

## Cinema style — REQUIRED for Best United States Cartoons (Sello, 10 Dec 2026)
**REAL LIFE RULE (Sello, 10 Dec 2026 — overrides anything else in this guide or in a task prompt, including
"talking objects" or "animals speak with a human voice"):** only PEOPLE speak. Animals and objects may be in the
scene but never talk; a dog can bark (`"bark": "<dog id>"` on a line plays two woofs after it and opens the dog's
mouth). Everything happens the way it would in reality: realistic situations, behaviour, places, looks and
proportions; no talking objects, no magic, no animals acting like people. The joke or the emotion comes from what
real people say and do (and how a real dog behaves). Every line must match what the viewer sees on screen.
The renderer refuses a script that gives dialogue to a non-person (NON-HUMAN SPEAKER).

Every new episode for this channel (regular videos and Shorts) sets `"style": "cinema"`. The old round-headed cast and the
old sets below belong to Best Earthly Memes and must not be used here any more; the looks and identity of this channel must
be clearly different. Aim for a feature-film feel: hilarious where it's funny, touching where it's emotional.
Full example: `episodes/examples/cinema_example.json` ("Coming Home").

**Places (`scene`, set per line — move between at least 3, mixing indoor and outdoor; a Short uses one to three):**
outdoor `beach` (ocean, waves, sailboat, gulls, kite, beach ball), `snowy_street` (houses with lights, snowfall, passing
cars with headlights), `city_street` (traffic both ways, traffic light, shops, pedestrians), `park` (swings, slide, a dog
chasing a ball), `train_station` (a train pulls in with passengers, then leaves; station clock; travellers);
indoor `airport` (planes taxi and take off behind the glass, departures board, travellers with suitcases), `plane_cabin`
(clouds rushing past the windows), `cozy_home` (fireplace, Christmas tree, snow outside the window), `kitchen_home`.
A change of place fades through black; put `"shot": "EST"` on the first line in a new place (establishing wide shot).

**Only people speak (Sello, 10 Dec 2026):** every speaking character is a `person`. Animals (`dog`) and objects can be in
the scene, react with emotions (`react`) and make their own sounds (`after`: `bark`, `meow`), but they never have dialogue
and need no voice. This overrides any instruction to use talking animals or talking objects: give that role to a person
(the owner, a neighbour, a shop clerk) and let the animal or object be the silent reason for the joke. The renderer stops
with ONLY PEOPLE SPEAK if a line is given to a non-person.

**Shots:** `EST` (establishing wide), `W` (wide), `TWO` (speaker and the last other speaker), `CU` (speaker close-up),
or a character id to show someone else, e.g. `"shot": "biscuit"` to cut to the dog while a person talks.

**Who is on screen (`cast` on a line):** list who is present from that line on. A character added in the same place
walks in (visitors arriving, someone coming home); one left out walks off. Without `cast`, everyone is present.

**Emotions:** `emotion` on a line (for the speakers) and `react` `{"id": emotion}` for listeners:
happy, laugh, sad, cry (real tears run down the cheeks), surprised, angry, love, worried, neutral.
Gestures: talk, wave, point, shrug, arms_up, cross, hips, facepalm, think, reach (arms open), hug, wipe (wiping tears),
clap, heart (hands on heart), throw, hold. `jump: true` for a happy jump.
Things people carry (`props` on a line, `{"id": "receipt" | "cup" | "phone" | "tickets" | "monkey"}` — monkey is a small plush toy monkey, from episode 242): what each person holds in one hand from that
line on, until the next `props` in the same place (`{}` puts everything down). Use it so the line matches what the viewer sees (from episode 232).
Sound after a line (`after`): bark, meow, doorbell, plane, train_horn, car_horn, chime, heartbeat, plus the older sting, boing, whoosh,
applause, rimshot, record_scratch, ding. Each place has its own ambient sound automatically.
Music: `cinematic` (piano and strings), `tender` (slower, for emotional stories), `adventure` (bouncy, for chases and
big plans), or the older upbeat | lofi | dramatic | spooky.

**Cast spec (cinema):** `{"id", "name", "kind": "person" | "dog", "label_color", "voice"}` (people only have a `voice`; a dog has none) plus
- person: `age` kid | teen | adult | elder; `build` slim | average | broad; `skin` (hex); `eyes` (iris hex); `lashes`,
  `freckles` (true/false); `jaw` soft | square | narrow;
  `hair` `{"style": short | swept | wavy_long | long | bob | curls | ponytail | bun | silver_bun | braids | buzz | bald | bald_fringe, "color"}`;
  `facial_hair` moustache | beard (+ `facial_hair_color`); `glasses` (frame hex); `lipstick`, `earrings`, `scarf` (hex);
  `hat` beanie | pilot | sunhat | cap (optionally `"beanie:#hex"`);
  `outfit` `{"top", "top_style": sweater | tshirt | hoodie | jacket | coat | dress | uniform, "pattern": stripes | zigzag | plaid,
  "accent", "accent2", "inner", "tie", "bottom", "bottom_style": pants | skirt | shorts, "legs", "overalls"}`; `shoes`.
- dog (silent): `fur`, `collar`, `eyes`; no `voice`.
Mix ages and skin tones, give each person a distinct silhouette (hair, outfit colour, height) so the cast reads at a glance.

## 2. Design the cast for the trend (2–4 characters)
(For this channel use the Cinema style spec above; the spec below is the older look, still used by Best Earthly Memes.)
Each cast member: `{"id", "name", "kind", "color", ... , "voice": {...}}`
- `kind`: `human` | `animal` | `mascot` (a talking object or creature)
- `color`: skin (human), fur (animal) or body colour (mascot) — hex
- `scale`: optional 0.85–1.15 (kids smaller, big personalities bigger)
- **human**: `hair` `{"style": short|long|curly|afro|bun|ponytail|spiky|mohawk|bald, "color"}`
- **animal**: `ears`: cat|fox|bear|mouse|bunny|dog; optional `snout` (default true), `belly`, `inner` colours
- **mascot**: `shape`: gumdrop|box|cup|phone|ghost|pumpkin|egg|ball|football|toast; optional `case` (phone), `sleeve`/`lid` (cup), `crust` (toast)
- clothes (human/animal): `top` `{"color", "pattern": plain|stripes|dots|jersey|hoodie|suit|apron, "pattern_color", "number"}`, `bottom`, `shoes`
- `accessories` (list, optional `:#hex` colour): glasses, sunglasses, cap, beanie, crown, headphones, mic_headset, bow, tophat, witchhat,
  party_hat, chef_hat, tie, scarf, whistle, halo, horns, mustache, beard — e.g. `"cap:#c0392b"` (`bow` is a hair bow worn on the head, not a bow tie; use `tie` for men)
- face: `eye`: round|big|sleepy|happy; `brows`: neutral|angry|worried|raised; `mouth` when silent: smile|flat|frown; `blush`: true/false
- `label_color`: optional caption name colour
- **voice** `{"id", "pitch", "tempo"}` — natural HUMAN voices only, never cartoon voices. `id` is one of:
  US female `af_heart` `af_bella` `af_nicole` (soft/whispery) `af_sarah` `af_jessica` `af_river` `af_nova` `af_kore` `af_aoede`;
  US male `am_michael` `am_adam` `am_eric` `am_liam` `am_onyx` (deep) `am_echo` `am_puck` (playful) `am_fenrir` (gruff);
  British female `bf_emma` `bf_isabella` `bf_alice` `bf_lily`; British male `bm_george` `bm_lewis` `bm_daniel` `bm_fable`.
  `pitch` −2…+2 semitones only (subtle), `tempo` 0.85–1.15. Animals and talking objects still speak with a normal human
  voice (that contrast is part of the joke) — Best Earthly Memes only; on Best United States Cartoons only people speak
(see REAL LIFE RULE above). Give every character a different `id`.

Make the look tell the joke instantly: a referee with a whistle and stripes, a dramatic cat in a suit, a phone that's "too online",
a sleepy coffee cup, a ghost at a party, etc.

## Never mention AI
No caption, title, description, hook card, tag or line of dialogue may say or hint that AI, a chatbot or a computer
wrote, made or chose anything ("we asked AI…", "an AI wrote this…", "ChatGPT…"). Present every video as our own.

## 3. Scene, music, hook
- `scene`: studio | kitchen | living_room | classroom | office | street_night | park_day | stadium | bedroom | halloween_porch | barn
- `desk`: true puts a desk in front (podcast, news, interview, talk show — best with `studio` or `office`)
- `music`: upbeat | lofi | dramatic (documentary/serious) | spooky
- `intro`: on-screen hook card, 2–3 short lowercase lines, the last one smaller — usually the trend's own phrasing (e.g. "pov:", "answer in one word", "tell me you're X without telling me")

## 4. Length and script
- **Length (`target_seconds`), regular videos only (Shorts are 35–50 s, see "Shorts"):** pick a length that fits the trend: about as long as the original trend content runs,
  never under **175 (2:55)** and never over **1795 (29:55)**. Quick one-clip formats (POV, one-word answers, a dance
  or prank reveal) stay at 175–240. Formats with more story behind them (documentary narration, storytime, a home tour,
  a series, a big event or holiday with many angles) can run 300–600. Go past 600 (10 minutes) only when the trend itself
  is long-form, because TikTok takes 10 minutes at most. Instagram Reels take 3 minutes at most, so anything over 180
  goes to YouTube and TikTok only. Write the reason in `length_reason`.
- **Lines:** about **22 lines per minute** of `target_seconds` (58–70 lines for 2:55, about 110 for 5:00, about 220 for 10:00).
  The engine stretches pauses and the outro to land exactly on the target. If the render step says `SCRIPT TOO LONG`
  or `SCRIPT TOO SHORT`, cut or add lines by the amount it gives.
  Keep sentences short, every line under about 20 words.
- **Structure:** hook in the first 2 lines, then 3 escalating beats (each with its own mini-punchline and a sound effect),
  a twist at about 70% of the running time, and a final button line. For episodes over 5 minutes, add one more beat
  per extra 2–3 minutes, give each beat its own small story turn, and bring back an earlier joke every couple of minutes
  so it stays funny all the way through.
- Speakable text only: no emoji, no stage directions, numbers as words, no abbreviations or ALL CAPS.
- Line: `{"spk": "<id>" | ["id1","id2"] | "all", "text", "shot", "gesture", "jump", "pre", "post", "after"}`
  - `shot`: `CU` close-up on speaker (default), `TWO` speaker + the last other speaker, `W` wide (everyone), or a cast id for a reaction close-up
  - `gesture`: talk (default while speaking), wave, point, shrug, arms_up, cross, hips, facepalm, think
  - `jump`: true = speaker hops (excitement)
  - `pre`/`post`: silence before/after in seconds (defaults 0 / 0.45); `pre` 0.8–1.0 = awkward pause
  - `after`: sound effect after the line — sting, boing, whoosh, applause, rimshot, record_scratch, ding (use 4–7 per 2:55, roughly 2 per extra minute)

## 5. Metadata
`id`, `slug`, `title`, `trend` (what trend and where), `target_seconds`, `length_reason`, `youtube_title` (≤ 90 chars),
`description` (2–3 lines + hashtags incl. the trend's hashtag; no #shorts, because YouTube gets a regular 16:9 video),
`tags` (6–10), `tiktok_caption` (≤ 150 chars with hashtags).

After writing, add a row to the END of `EPISODES.md`: `| NNN | date | title | Trend: … — premise | cast | key jokes |`.
