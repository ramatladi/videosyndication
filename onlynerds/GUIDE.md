# Only Nerds (@OnlyNerdsHQ)

Sello, 12 Dec 2026: a YouTube channel of code-drawn 3D (and other-dimension) explainers of new discoveries and
inventions, **2 Shorts + 1 regular video a day**, published through the Google upload app (YouTube Data API), not
Metricool. https://www.youtube.com/@OnlyNerdsHQ

## Identity rules
- The channel is **Only Nerds only**. Never mention, link, credit or show any news site (Global Newsflix included)
  in narration, on screen, in titles, descriptions or tags. Topics come from https://globalnewsflix.com/nerd/
  articles, but that is never visible.
- Channel standard (11 Dec 2026): 4K, narrator only (no captions or dictation text on screen), the Only Nerds logo
  throughout, fits every screen. Short <= 2:59 (2160x3840), video <= 5:00 (3840x2160).
- Every picture is drawn in code (`nerd3d.py`); no AI images, no stock footage. Nothing mentions AI.
- Uploads are public, not made for kids, AI/altered-content label OFF.

## Pipeline
1. **Daily Claude scheduled task** (see `DAILY_TASK.md`) picks three new Nerd articles from three different fields
   and writes `onlynerds/plans/<DATE>/short-1.json`, `video.json`, `short-2.json`, then pushes to main.
2. **`.github/workflows/onlynerds-build.yml`** (on that push, plus an 11:17 SAST backup) renders each plan in 4K with
   `make.py`, checks it, attaches the MP4 + thumbnail to the release `onlynerds-<DATE>`, and stages it on the media
   branch in `onlynerds/<DATE>/manifest.json`.
3. **`.github/workflows/onlynerds-upload.yml`** (hourly, at :47) uploads each staged item to the channel (key `ONLYNERDS`),
   scheduled for its slot: Short 1 at 15:00, video at 19:00, Short 2 at 23:00 SAST (08:00, 12:00, 16:00 New York).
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
 "format": "short" | "long",
 "field": "Physics",
 "url": "<source article URL (kept out of every public text)>",
 "title": "<= 90 chars, plain, curiosity-led, no clickbait lies>",
 "hook": "first spoken line: a question or surprising fact",
 "summary": "1-2 sentence YouTube description in your own words",
 "tags": ["4-8 topic tags"],
 "scenes": [{"type": "<scene>", "params": {...}, "say": "narration for this scene"}]
}
```
Scenes (`python3 -c "import nerd3d as N; print(N.SCENE_GUIDE)"` from this folder lists the parameters):
lattice, cone, surface, curve, bars, stat, versus, molecule, orbits, helix, network, particles, globe, shells,
robot, chip, dimensions, wave, cells. The title card and outro are added automatically.

- Short: 4-7 scenes, about 60-150 seconds of narration in total (each scene ~2-4 sentences).
- Video: 9-16 scenes, about 3-4.5 minutes; it is trimmed to 5:00 if longer, so do not exceed ~4:40.
- Each scene's picture must match what its line says. Use `dimensions` when explaining dimensions or 4D ideas,
  `stat` for one key number, `versus` for comparisons, `curve`/`bars` for data.
- Plain, warm, accurate English (American spelling, global audience). Explain jargon at once. Numbers said the way
  a person reads them aloud. Never invent facts beyond the article.

Preview locally: `PREVIEW=1 python3 onlynerds/make.py onlynerds/examples/short.json /tmp/on` (one-third size).
