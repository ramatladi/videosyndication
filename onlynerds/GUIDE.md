# Only Nerds (@OnlyNerdsHQ)

Sello, 12 Dec 2026: a YouTube channel of code-drawn 3D (and other-dimension) explainers of new discoveries and
inventions, **1 video + 1 Short a day** (Sello, 26 Dec 2026; was 2 Shorts + 1 video), published through the Google upload app (YouTube Data API), not
Metricool. https://www.youtube.com/@OnlyNerdsHQ

## Titles, thumbnails and the weekly deep video (Sello, 25 Dec 2026; overrides any older rule or task prompt)
- **Title (`seo_title`): short, plain and curious, 20–45 characters** (55 is refused). Say the one surprising thing the way you would tell a
  friend, in a full short sentence or question: "This radar sees inside snow", "Why galaxies grow bars", "A robot learned this in an hour".
  No colon, no "|", no "Explained", no "in 3D", no name of a method. It must be exactly true. The search phrase people type goes in the
  first words of `summary` and first in `keywords`, not in the title.
- **Thumbnail (`thumb`, required):** `{"scene": 3, "text": "SEES INSIDE SNOW", "at": 0.7}`: the scene's number in this plan, 2–5 big words (at
  most 26 characters, not a copy of the title) and how far into the scene. `thumb.py` draws that scene large on a bright background.
  Choose a scene that is a picture by itself (globe, robot, surface, lattice, orbits, vortex, race, star, helix…), not stat, bars, curve or
  versus. Preview in a second: `python3 onlynerds/thumb.py PLAN.json /tmp/thumb.jpg`, look at it with Read, and at 160 px wide too.
- **Saturday's video is the weekly deep one: `"format": "deep"`, 8–10 minutes** (480–599 s; refused outside that), in the 19:00 slot in
  place of the regular video; the Short stays. One big question, 22–28 scenes, **1,350–1,500 words**, at least 9 picture types, a
  chapter on every scene that starts a new part (6–10 chapters). Build it like a story: the puzzle, why it matters, what people tried,
  how it works step by step, the evidence, what it can't do yet, what comes next. If one article cannot carry it, use two or three
  published articles from the same field; never stretch or invent. Its narration (about 8,500 characters) cannot fit YouTube's 5,000-character
  description, so `make.py` publishes the summary, the chapters and the first sentence of every scene instead of the full script.

## Studio standard (Sello, 26 Dec 2026: "this level of expertise, quality, best practices, must apply to other videos")
`specials/simulated-future.json` and `simulated-past.json` are the reference: every video and Short is made the way they were. `STUDIO.md` says how
and is binding: separate specialist agents for science, animation and picture review, on every item, every day.

## Two strands beside discoveries (Sello, 30 Dec 2026; binding, overrides any older rule or task prompt on topics)
**Machines** ("Only Nerds should dismantle and reconstruct complex and everyday machines for educational purposes") and **events** ("simulate popular
events that recently occurred or those that occurred in the past with limited evidence, apply science and engineering including dismantling on impact and
other end-to-end considerations"). Still one video and one Short a day; these take the place of the article on their days:

| Day (SAST) | Video 19:00 | Short 15:00 |
|---|---|---|
| Monday | machine, everyday (toaster, lock, sewing machine, zip) | as DAILY_TASK.md step 2 |
| Wednesday | event | as step 2 |
| Friday | machine, complex (jet engine, lift, MRI scanner, dishwasher pump) | as step 2 |
| Sunday | article | machine, one mechanism taken apart and rebuilt |
| other days | article (Saturday: the deep one) | as step 2 |

**Machine rules.** Describe the machine once in `machines/<name>.json` (format and shapes: `machine.py`; example `desk_fan`; `python3 -m pytest onlynerds/test_machine.py`
checks it) and use `m_run` (it works), `m_apart` (comes apart in the real order, each part named as it leaves: about 2 s a step), `m_part` (what one part does), `m_together` (goes back). Story: what it does for you,
open it, how each part passes work to the next, the clever idea, rebuild it, what usually fails. Parts, order and gear ratios come from a service manual, patent, maker's
page or textbook opened that day ("source" and the plan's "url"). Change the generic shapes by a new shape in `machine.py` when they do not show the real part. No brand logos.
Never teach how to open something that can kill (mains capacitors, microwave ovens, CRTs, gas, airbags, high-pressure tanks) without saying plainly not to do it at home. No
weapons, explosives, lock-picking or safety-device defeat.

**Event rules.** `mh370.py`, `simruns/mh370.py` and `plans/2026-12-30/mh370.json` are the reference. Choose crashes, collapses, sinkings, explosions, natural disasters or
feats that people search for, best where evidence is thin or an anniversary is near.
- Facts only from official investigations and peer-reviewed work opened that day. For an event under 30 days old use only what the investigating body has published; if it has published nothing, choose another.
- Run real physics (committed in `simruns/`), from cause to aftermath: motion, forces, how the structure breaks on impact, where the pieces go. Vary the assumptions and say what holds in every run.
- Say on screen what is a model, what is assumed, what is disputed and what is unknown. Never name a cause or blame a person the investigators did not.
- Real people died in many of these: no people, bodies, cabins, screams, blood or fire for effect; no jokes; a plain title and thumbnail; say the number lost once, with respect.
- No attacks, murders, suicides or wars, and nothing that shows how to cause harm.

## Identity rules
- The channel is **Only Nerds only**. Never mention, link, credit or show any news site (Global Newsflix included)
  in narration, on screen, in titles, descriptions or tags. Topics come from https://globalnewsflix.com/nerd/
  articles, but that is never visible.
- Channel standard (11 Dec 2026): 4K, narrator only (no captions or dictation text on screen), the Only Nerds logo
  throughout, fits every screen. Short <= 2:59 (2160x3840), video <= 5:00 (3840x2160); Saturday's deep video 8–10 min.
- Every picture is drawn in code (`nerd3d.py`); no AI images, no stock footage. Nothing mentions AI.
- Uploads are public, not made for kids, AI/altered-content label OFF.

## Pipeline
1. **Daily Claude scheduled task** (see `DAILY_TASK.md`) picks a new Nerd article for the video, and for the Short an article from another field or a science fact, on alternate days (step 2)
   and writes `onlynerds/plans/<DATE>/short-1.json` and `video.json`, then pushes to main.
2. **`.github/workflows/onlynerds-build.yml`** (on that push, plus an 11:17 SAST backup) renders each plan in 4K with
   `make.py`, checks it, attaches the MP4 + thumbnail to the release `onlynerds-<DATE>`, and stages it on the media
   branch in `onlynerds/<DATE>/manifest.json`.
3. **`.github/workflows/onlynerds-upload.yml`** (hourly, at :47) uploads each staged item to the channel (key `ONLYNERDS`),
   scheduled for its slot: Short at 15:00, video at 19:00 SAST (08:00, 12:00 New York).
   Overdue items post at once, an hour apart. Results go to `onlynerds/<DATE>/yt/<slug>.json` on media.

## One-time sign-in (Sello, on his own computer)
The upload app needs the channel's own YouTube sign-in, saved as the GitHub secrets `YT_SK_REFRESH_ONLYNERDS` and
`YT_SK_CHANNEL_ONLYNERDS`:

    python3 skincare-daily/yt_auth.py path/to/client_secret_XXXX.json ONLYNERDS --keep-shared-client

Pick the **Only Nerds** channel on Google's page and Allow. Until this is done, staged videos wait on the media
branch (the upload run reports "not signed in yet") and post once the sign-in exists.

## Plan format
```json
{
 "format": "short" | "long" | "deep",
 "field": "Physics",
 "url": "<source article URL (kept out of every public text)>",
 "title": "on-screen title card: short, plain (<= 70 chars)",
 "seo_title": "YouTube title: short, curious, true, 20-45 chars (This radar sees inside snow)",
 "thumb": {"scene": 3, "text": "2-5 BIG WORDS", "at": 0.7},
 "hook": "first spoken line: a question or surprising fact",
 "summary": "first lines of the description: 1-2 sentences that say what it is, with the main search phrase",
 "keywords": ["6-10 search phrases people type, most important first (become tags + hashtags)"],
 "scenes": [{"type": "<scene>", "params": {...}, "say": "narration for this scene",
             "chapter": "video only: 2-5 word chapter name"}]
}
```
Scenes (`python3 -c "import nerd3d as N; print(N.SCENE_GUIDE)"` from this folder lists the parameters):
lattice, cone, surface, curve, bars, stat, versus, molecule, orbits, helix, network, particles, globe, shells,
robot, chip, dimensions, wave, cells, signals, race (burning fuses), tally (repeated trials), star (hub-and-leaf
network), lorenz (real chaotic 'butterfly'), trace (a value against a threshold), vortex (polar vortex), loop (a cycle of
steps). The title card and outro are added automatically.

- Short: 4-7 scenes, about 60-150 seconds of narration in total (each scene ~2-4 sentences).
- Video: 9-16 scenes, about 3-4.5 minutes; it is trimmed to 5:00 if longer, so do not exceed ~4:40.
- Each scene's picture must match what its line says. Use `dimensions` when explaining dimensions or 4D ideas,
  `stat` for one key number, `versus` for comparisons, `curve`/`bars` for data.
- Plain, warm, accurate English (American spelling, global audience). Explain jargon at once. Numbers said the way
  a person reads them aloud. Never invent facts beyond the article.

## SEO and description (Sello, 12 Dec 2026)
`make.py` builds the YouTube text from the plan: title = `seo_title` (+ `#shorts` for Shorts); description = summary,
an "In this video" keyword line, **chapters** (videos: from each scene's `chapter` and its real start time), the
**full narration** word for word, a channel line with the subscribe link, and 3-6 hashtags; tags = keywords + topic
tags. Write `summary` and `keywords` for search: the exact phrase a curious person would type
(e.g. "graphene phonons explained", "robot learns new task fast"), not jargon only experts use.

## Quality gate (Sello, 12 Dec 2026: must render well on phones and desktops, nothing overlapping or cut off)
- Every scene is auto-fitted inside the safe area: Shorts (6-84% wide, 12-76% high: clear of YouTube's side
  buttons, top bar and bottom title block on phones), videos (5-95%, 10-88%: clear of the player edges and controls).
  Labels never overlap each other and are larger in 16:9 videos so they read on a phone held upright.
- `stage.py` refuses to stage (so nothing uploads) if: a scene had to shrink below 50%, labels could not be kept
  apart, it is not 4K or too long, there is a black stretch >= 1.5 s or a silent gap >= 4 s, loudness is outside
  -26..-8 LUFS, the title is not 20-55 chars, there is no `thumb` text, any narration line is missing from the description, or anything
  mentions the news site. Refusals are written to the media branch as `onlynerds/<DATE>/qc-failures.json`.
- Also refused: wrong codecs (H.264/yuv420p, AAC, 30 fps), audio and picture lengths differing, a file that is not
  fast-start, a bad thumbnail (1280x720 or 720x1280, under 2 MB), loudness away from -14 LUFS or true peak above
  -1 dB, narration faster or slower than 1.9-3.3 words/s, scenes under 3.5 s or over 30 s, two scenes in a row
  with the same picture type or too few picture types, symbols the voice would misread, a shouting or clickbait
  title, a description that does not open with the search phrase, fewer than 5 tags, more than 15 hashtags, and a
  listen-back check: the narration is transcribed (faster-whisper) and must match the script within 15%.
- Each staged item gets on its release: `<slug>-review.jpg` (12 frames, safe area outlined), `<slug>-scenes.jpg`
  (three real frames per scene) and `<slug>-meta.json` (scene timings and narration).
- **Nothing uploads until the visual accuracy review passes** (`REVIEW.md`): staged items wait as "hold"; an
  independent reviewer checks each scene's real frames against its narration and the article, then
  `review.py approve` releases it to the hourly upload, or `review.py reject` blocks it until the plan is fixed.

Check the plan before rendering: `python3 onlynerds/plan_check.py PLAN.json --article ARTICLE.txt`; the build refuses a plan that fails it.
Preview locally: `PREVIEW=1 python3 onlynerds/make.py onlynerds/examples/short.json /tmp/on` (one-third size).
