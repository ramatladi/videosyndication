# Only Nerds daily plans (run by a Claude scheduled task, 03:41 SAST)

Write TODAY's two plans, one video and one Short (Africa/Johannesburg date; Sello, 26 Dec 2026), for Only Nerds (@OnlyNerdsHQ) and push them; GitHub Actions
renders them in 4K and the Google upload app posts them at 15:00 (Short) and 19:00 (video) SAST.
Read onlynerds/GUIDE.md and onlynerds/STUDIO.md first; STUDIO.md's specialists and standard apply to every item. GUIDE.md's identity rules and its "Titles, thumbnails and the weekly deep video" section
are binding and override anything different in the task prompt, and so does its section "Two strands beside discoveries" (machines and events).

0. READY-MADE DAYS (Sello, 26 Dec 2026: "one video and one short per day" for the simulation specials). On 2026-12-27 and
   2026-12-28 the channel publishes only one video and one Short, already made and staged on the media branch by another
   session (slugs on-<date>-special-video and on-<date>-special-short). On those two dates the main run AND the backup run
   write no plans, render nothing and approve or reject nothing: stop with a one-line summary and no notification.
   From 2026-12-29 the normal day below applies again.
1. If onlynerds/plans/<today>/ already has short-1.json and video.json, stop. There is no short-2 any more.
2. TODAY'S STRAND first: GUIDE.md "Two strands beside discoveries" says which days the video or the Short is a machine or an event instead of an article. For those, do not take a
   database article: choose the subject with WebSearch, never one already in any plan's "title" or "url", save the facts you opened to /tmp/<role>-article.txt and give that to the reviewers as
   "the article". If the sources cannot be opened, or the item cannot pass, use an article as below and say so in the report. Everything else is unchanged.
   Article topics: read the Nerd articles straight from the Global Newsflix database with the Cloudflare D1 tool
   (d1_database_query, database globalnewsflix, id af13219e-ece9-466d-b54d-56a3afd9d3bb), READ-ONLY SELECTs only:
   `SELECT id, field, slug, title, dek, day FROM features WHERE kind='nerd' AND pub_state='live' ORDER BY published_ts DESC LIMIT 60`
   An article's URL is https://globalnewsflix.com/f/<id>/<slug> (the same address the site shows). Skip every URL
   already used in any onlynerds/plans/*/*.json ("url"). Choose the video's article, and on article days (below) the Short's from a DIFFERENT field, preferring
   ones that are easy to picture in 3D and interesting to a general audience; avoid a field used in the last two days
   where possible. For each chosen article get its full facts with
   `SELECT title, dek, body, key_points, facts, sources FROM features WHERE id=?` (body, key_points and facts are the
   published text; never write anything to this database). This replaced WebFetch of https://globalnewsflix.com/nerd/
   on 24 Dec 2026: in unattended runs that fetch waited for an approval nobody gave, which ended the runs of 23 and 24
   Dec after 6-7 minutes with no plans. Do not WebFetch the site for topics.
   If the D1 tool is missing or the query fails, do not end quietly and do not look for a way around it: send one
   PushNotification that starts "Only Nerds: no videos today", names the step and the exact error.
   SCIENCE FACT SHORT (Sello, 25 Dec 2026: the science facts of his games site moved here). On days of the month
   with an odd number, short-1 tells one of those facts instead of an article; on even days it tells an article. Call add_repo for ramatladi/nunagaming (access "read") and read its knowledge/<DATE>.json files with
   `gh api repos/ramatladi/nunagaming/contents/knowledge/<DATE>.json --jq .content | base64 -d`, newest first (today's may not exist yet), up to 30 days
   back. Take a fact about space, physics, chemistry, biology, animals, the human body, earth science, maths or technology that is easy to picture in 3D.
   Skip one whose source address is already the "url" of any plan, or whose subject was told in the past 30 days. "url" is the fact's own source
   address. Say only what the fact's text states, plus plain textbook explanation you are sure of: 80-170 words, about 35-75 s, and shorter is fine.
   Its reviewer gets the fact's text as "the article". Never mention or link the games site, its quiz or its page. If the repo cannot be
   read or no fact is left, use an article and say so in the report.

3. Follow STUDIO.md steps 1 to 4 for each item (script, science specialist, animation specialist, picture reviewer). Write the plans per GUIDE.md "Plan format": short-1 with "format": "short" (4-7 scenes, 60-150 s of
   narration, about 150-330 words), video with "format": "long" (9-16 scenes, 3-4.5 min, about 450-650 words).
   SATURDAYS: video is the weekly deep one instead, "format": "deep" (22-28 scenes, 8-10 min, 1,350-1,500 words).
   Write seo_title short and curious (20-45 characters, "This radar sees inside snow") and a "thumb" for every plan;
   put the search phrase in summary and keywords (GUIDE.md "SEO and description") and give every video scene a
   chapter name. Only facts the article states; say "a model shows" for theory and name limits honestly. Check every scene type
   and param against nerd3d.py (`python3 -c "import nerd3d as N; print(N.SCENE_GUIDE)"` in onlynerds/). Never
   mention or link the news site, never mention AI.
4. Preview one frame sheet per plan: `PREVIEW=1 python3 onlynerds/make.py <plan> /tmp/<role>` (needs
   `pip install --break-system-packages cairocffi opencv-python-headless kokoro-onnx soundfile` and the Kokoro files from setup.sh), take
   frames with ffmpeg and look at them with Read: the picture must match the narration, labels readable and not
   overlapping, nothing cut off. Fix the plan and re-preview if not. Check the length is inside the limits.
   Look at each thumbnail too: `python3 onlynerds/thumb.py <plan> /tmp/<role>-thumb.jpg`.
   Run the layout check on each plan: `python3 onlynerds/layout_check.py <plan> /tmp/<role>-layout.jpg` (both
   phone and desktop safe areas outlined, every scene at three moments) and look at it with Read: nothing may cross
   the red box, overlap, or be too small to read; change scene params or scene types until it is clean.
   Then the plan check, with the article's text (body, key_points and facts; for a science fact, the fact's text) saved to a file:
   `python3 onlynerds/plan_check.py <plan> --article /tmp/<role>-article.txt`. Every scene that draws an amount, an order, a trend or a cycle
   needs `"basis"`: the article's own words that state it. No such words in the article means another picture, never an invented shape.
   A scene of one plain fact is better as `stat` or a labelled picture than as `bars` or `versus` made up to fill it.
4b. Review BEFORE rendering (26 Dec 2026: the first version of nearly every plan failed REVIEW.md after a 30-minute render). Give the layout
   sheet, the plan and the article's text to a separate general-purpose Agent that did not write the plan, with the rubric of REVIEW.md. Fix what
   it fails and show it the new sheet, until it passes. These rounds are free: nothing is staged yet, so they are not REVIEW.md fix rounds.
5. Commit onlynerds/plans/<today>/ to main and push (pull --rebase and retry if rejected). The push starts
   .github/workflows/onlynerds-build.yml (render + quality gate, about 20-30 minutes).
6. Wait for the build: poll the media branch every 5 minutes (up to 45 min) for onlynerds/<today>/manifest.json with
   both items. If onlynerds/<today>/qc-failures.json appears, read why, fix those plans (raise "rev") and push
   again; at most two rounds.
7. Visual accuracy review (REVIEW.md, binding): for each staged item still "review": "pending", download
   <slug>-scenes.jpg, <slug>-review.jpg and <slug>-meta.json from
   https://github.com/ramatladi/videosyndication/releases/download/onlynerds-<today>/, give them with the article's
   facts and the rubric to a separate general-purpose Agent that did not write the plans, and approve or reject
   with onlynerds/review.py on a checkout of the media branch, then push media. Fix and re-review rejected ones
   (raise "rev") as REVIEW.md says. Finish this well before 15:00 SAST, the first slot.
   REPLACE instead of leaving an empty slot: when an item is rejected after its two fix rounds, leave that item rejected and, if its slot is
   still at least 3 hours away, write a NEW plan about a different article for the same role (next "rev", new "url", title and thumb), pass steps
   4 and 4b, push it and give it its own full review. One replacement per slot. It must pass like any other; if it does not, the slot stays empty.
