# Nuna Gaming Did you know? daily videos (Claude scheduled task, 06:23 SAST)

Make TODAY's Short and video (Africa/Johannesburg date) for @NunaGamingOfficial. Read nunadyk/GUIDE.md first.

1. If nunadyk/plans/<today>/ already has short.json and video.json, skip to step 6.
2. Content: clone ramatladi/nunagaming and read knowledge/<today>.json. If it does not exist yet (the site's 05:13
   task may still be running), wait and re-check every 10 minutes for up to 90 minutes; if still missing, use the
   newest knowledge/*.json not yet used in any nunadyk/plans/*/*.json ("date"), and set page_url to that date.
3. Pick the facts by GUIDE.md "Science facts belong to Only Nerds": non-science only, today's audience first, then the next in the rotation.
   This overrides the task prompt where it asks for one audience's full set. List each fact's and question's subject in "subjects".
4. Write the plans per GUIDE.md. Use the facts and quiz exactly as published (questions, options, answer index,
   explain). Simple, warm, spoken English (British spelling is fine) pitched for that audience; spell numbers the way
   they are said. Choose a scene picture that truly shows each line. seo_title/summary/keywords for real searches
   ("fun facts for kids", "general knowledge quiz", "money facts", the fact's own topic). Chapters on every video
   scene. Copy the facts' "source" entries (if any) into "sources".
5. Check: `python3 nunadyk/layout_check.py <plan> /tmp/<role>-layout.jpg` and look at it with Read (every scene
   fit >= 0.5, nothing crossing the red box or overlapping); preview one frame sheet with PREVIEW=1 make.py; estimate
   length (video 3:30-4:40, Short 45-90 s). Fix and re-check. Commit nunadyk/plans/<today>/ to main and push.
6. Wait for the build (media branch nunadyk/<today>/manifest.json, both items; poll every 5 min up to 45 min). If
   nunadyk/<today>/qc-failures.json appears, fix those plans (raise "rev") and push again; at most two rounds.
7. Accuracy review (REVIEW.md) with a separate general-purpose Agent; approve or reject with nunadyk/review.py on a
   media checkout and push. Finish before 15:00 SAST, the Short's slot.
