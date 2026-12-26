# Keep Covalenta's plans ten days ahead

1. Read `covalenta/GUIDE.md`. List the dates from tomorrow to ten days ahead (South African dates) that lack `short.json` or `video.json`. If none, go to step 5.
2. Choose topics no earlier plan has covered (read every `seo_title` in `covalenta/plans/`). Vary the trade or profession and the question from day to day; the day's Short and video differ too.
   Ideas: Covalenta's newest articles at https://covalenta.com/advice and /insights, and searches such as "how to hire a plumber", "electrician cost", "roof replacement questions",
   "how to choose an accountant", "contractor red flags", "what is a change order", "how to write a scope of work", "how to price a job".
   Check a title: `python -m scripts.brand_video.demand "title"` in ramatladi/daily-brand-videos (skip this if the search box cannot be reached from the session, and say so).
3. Write the plans. Check every factual sentence against a reputable source; leave out what you cannot confirm.
4. For each plan run `python3 -m unittest covalenta/test_covalenta.py` and `SHEET=1 python3 covalenta/make.py PLAN /tmp/x`. It must print "layout OK". Look at `scenes.jpg`:
   words complete, picture right for what is said, nothing crowded. Fix, then commit the plans to `main` and push.
5. Look back: the last runs of `.github/workflows/covalenta.yml`, `covalenta/<DATE>/yt/*.json` on `media`, and two recent scene sheets on the releases. Fix a failed plan (raise `rev`). Report anything that was not published and why.
