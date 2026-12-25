# Nuna Gaming "Did you know?" videos (@NunaGamingOfficial)

Sello, 14 Dec 2026: publish videos about the content of https://nunagaming.com/did-you-know/ to the Nuna Gaming
YouTube channel (https://www.youtube.com/@NunaGamingOfficial), **one Short and one regular video per day**, through
the Google upload app (YouTube Data API), like Only Nerds. Source of truth for the content: the nunagaming repo's
`knowledge/<DATE>.json` (ramatladi/nunagaming, written each morning at 05:13 SAST by the "Did you know?" task).
Each day has four audiences (primary, high-school, university, working), each with 3 facts and a 5-question quiz.

## Science facts belong to Only Nerds (Sello, 25 Dec 2026)
From the videos of 26 Dec 2026 this overrides everything below, REVIEW.md and the task prompt where they differ: **no science on Nuna Gaming.**
Science means space, physics, chemistry, biology, animals and plants, the human body, medicine, earth science and weather, maths, computing and
technology. Those facts still appear on the website; Only Nerds takes them for its own videos (onlynerds/DAILY_TASK.md step 2).
- The video takes 3 facts and 5 quiz questions that are NOT science from today's `knowledge/<DATE>.json`: today's audience first, then the next ones
  in the rotation until there are enough. The Short takes the most surprising remaining non-science fact and one non-science question, never one
  that the video uses. Do not say "for university" (or another audience) in a title when the facts come from several.
- If today's file has too few, use non-science facts and questions of the past 14 days that no plan has used. If there are still too few, make only
  the Short. Never fill up with science.
- Every plan carries `"subjects"`: one entry for each fact and quiz question, in order, from: history, geography, languages, literature, art, music,
  film, sport, food, games, money, work, everyday life, culture. The build refuses a plan without it, or with any other subject. Judge by what the
  fact is really about: "the first webcam" is technology, "Marie Curie's two Nobel Prizes" is science.
- Titles and keywords name the subject ("History facts and quiz"), never "science facts".

## Channel rules
- Channel standard (11 Dec 2026): 4K, one narrator only (no captions, subtitles or dictation text on screen), the
  official Nuna Gaming logo (`brand/nuna/`, made from nunagaming.com's icon.svg), fits every screen.
  Short <= 2:59 (2160x3840), video <= 5:00 (3840x2160). On-screen text is limited to titles, short picture labels
  and the quiz cards (question + four answers), which a quiz needs to be playable.
- Every picture is drawn in code (Only Nerds engine, `onlynerds/nerd3d.py`); no AI video or images, no stock footage.
  Nothing mentions AI. Uploads are public, not made for kids, AI/altered-content label OFF, category Education.
- Family-friendly; facts must be the site's (verified) facts. Narration may add a sentence of plain explanation but
  no new claims unless checked against a reputable source (put it in the plan's `sources`).
- Each description links to that day's page https://nunagaming.com/did-you-know/<DATE>/ (Sello's own site).

## What to make each day
- **Video** (`video.json`, slot 19:00 SAST): ONE audience's full set: its 3 facts (2-3 scenes each) then its 5-question
  quiz (a `quiz` scene followed by its `reveal` scene, per question). 3:30-4:40. Audience rotates daily:
  primary -> high-school -> university -> working (by days since 2026-12-15, mod 4; 2026-12-15 = primary).
- **Short** (`short.json`, slot 15:00 SAST): the single most surprising fact of the NEXT audience in the rotation
  (so a different audience from the video), 3-5 scenes, then ONE quiz question from that audience (quiz + reveal).
  45-90 seconds.

## Pipeline
1. Daily Claude scheduled task (`DAILY_TASK.md`) writes `nunadyk/plans/<DATE>/short.json` and `video.json` and pushes.
2. `.github/workflows/nunadyk-build.yml` renders in 4K with `make.py`, runs the quality gate in `stage.py`
   (same checks as Only Nerds, plus: every quiz is followed by its matching reveal, 4 different options, and the
   reveal says the right answer), attaches files to the release `nunadyk-<DATE>`, stages them on the media branch in
   `nunadyk/<DATE>/manifest.json` as "hold".
3. Accuracy review (`REVIEW.md`) by a separate agent, then `review.py approve` releases each item.
4. ramatladi/daily-brand-videos `.github/workflows/nunadyk-publish.yml` (every 30 min) uploads approved items once
   their slot has passed, with that repo's existing Nuna Gaming sign-in (environment youtube-brand-nunagaming).
   Each upload is tagged nunadyk-<DATE>-<role>, so nothing posts twice. nunadyk-upload.yml here is retired.

## Sign-in
None needed here: the channel's sign-in already lives in daily-brand-videos (it also posts the game
walkthroughs). To check an upload, see that repo's "Nuna Gaming Did you know publish" runs (NUNADYK_UPLOADED lines).

## Plan format
```json
{
 "format": "short" | "long",
 "audience": "primary" | "high-school" | "university" | "working",
 "subjects": ["history", "geography", ".."],
 "date": "YYYY-MM-DD",
 "title": "title card: short, plain (<= 70 chars)",
 "seo_title": "YouTube title, main search phrase first, 45-90 chars, honest",
 "hook": "first spoken line: a question or the surprising fact",
 "summary": "first lines of the description, with the main search phrase",
 "keywords": ["6-10 search phrases"],
 "page_url": "https://nunagaming.com/did-you-know/<DATE>/",
 "sources": [{"name": "..", "url": "https://.."}],
 "scenes": [{"type": "..", "params": {..}, "say": "..", "chapter": "video only: 2-5 words"}]
}
```
Picture scenes: everything in `python3 -c "import nerd3d as N; print(N.SCENE_GUIDE)"` (run in onlynerds/) plus
- `quiz`: {"question", "options": [4], "answer": 0-3}: narrator reads the question and the four answers, ending with
  a short prompt like "Have a think." Never say the answer here.
- `reveal`: the SAME params as the quiz before it: "The answer is <exact option text>." plus the explain line.
Title card and outro (logo, nunagaming.com, @NunaGamingOfficial) are added automatically.

Rules the gate enforces: no two scenes in a row of the same type; scenes 3.5-30 s; 1.9-3.3 words/s; write numbers
and symbols as spoken (no %, /, &); every scene must fit at >= 50% (check with `layout_check.py`; `stat` and
`particles` often shrink too much in Shorts, so prefer bars, versus, globe, orbits, molecule, network, cells there).
Each picture must truly show what the line says (e.g. `orbits`/`globe` for space, `cells`/`helix` for biology,
`bars`/`curve` for numbers and money, `versus` for comparisons, `molecule` for chemistry).

Preview: `PREVIEW=1 python3 nunadyk/make.py nunadyk/examples/short.json /tmp/nd` (needs cairocffi, kokoro-onnx,
soundfile and the Kokoro files from setup.sh).
