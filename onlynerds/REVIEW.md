# Only Nerds visual accuracy review (Sello, 12 Dec 2026)

Every staged video waits ("status": "hold", "review": "pending") until this review passes. The automatic gate in
stage.py checks the file (layout, 4K, codecs, loudness, black/silent/frozen stretches, pace, SEO text, listen-back
transcript); this review checks the **explanation**: is each picture right, clear and useful for what is said?

## Inputs (all on the release onlynerds-<DATE>)
- `<slug>-scenes.jpg`: one row per scene, three real 4K frames (25/55/85% through it), rows numbered 0..n.
- `<slug>-meta.json`: `scenes[n]` = type, params, start, dur and the exact narration (`say`) for row n; plus title,
  description, tags, speech_error_rate.
- `<slug>-review.jpg`: 12 frames with the phone/desktop safe area outlined.
- The source article (the plan's `url`) for fact checking.

## Who reviews
A separate general-purpose Agent that has not seen the plan being written. Give it the three files above (as images
and text), the article's facts, and this rubric. It must look at every row.

## Rubric (each scene, score 1-5)
1. **Accurate**: the picture does not contradict the science (right structure, right direction of change, right
   relative sizes/values, the dimension shown matches the dimension named, numbers on screen match the narration
   and the article).
2. **Clear**: a viewer can see the point in the frames (the change is visible, the label is next to the right
   thing, nothing important is tiny, hidden or cut off).
3. **Helpful**: the picture adds understanding, rather than decorating (a generic particle cloud under a specific
   claim scores low).
Plus for the whole video: the hook in the first seconds, the title and thumbnail honestly match the content, the
description and narration agree, no claim beyond the article, no mention of a news site or AI.

## Verdict
- **Pass**: every scene Accurate >= 4, Clear >= 3, Helpful >= 3, and no whole-video issue. Then
  `python3 onlynerds/review.py media approve <slug> --notes "<one line>"`.
- **Fail**: anything below that. `python3 onlynerds/review.py media reject <slug> --notes "<scene n: what is wrong>"`,
  then fix the plan (change the scene type or params, rewrite the line, or cut the scene), raise its `"rev"` by one,
  re-run layout_check.py, push it, wait for the new build and review the new version the same way. At most two
  fix rounds; if it still fails, leave it rejected for good and report it. DAILY_TASK.md step 7 says when another article may take the slot.
Commit and push the media branch after every approve/reject (pull --rebase and retry if rejected).
