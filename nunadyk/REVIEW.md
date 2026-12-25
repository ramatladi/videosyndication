# Nuna Gaming Did you know? accuracy review

Same process as onlynerds/REVIEW.md: nothing uploads until this passes. Inputs on the release nunadyk-<DATE>:
`<slug>-scenes.jpg`, `<slug>-review.jpg`, `<slug>-meta.json`, plus that day's knowledge/<DATE>.json facts.

A separate general-purpose Agent that did not write the plans scores every scene 1-5:
1. **Accurate**: the narration matches the site's facts (no new or wrong claims); the picture does not contradict it;
   on quiz cards the question and options match the site and the green answer on the reveal card is the right one.
2. **Clear**: a viewer can follow it; text readable on a phone, nothing cut off or overlapping.
3. **Helpful / fun**: the picture fits the line; pitched right for the audience (simple words for primary school).
Whole item: strong hook, honest title and thumbnail, description agrees with the narration, family-friendly,
nothing about AI.

No science (Sello, 25 Dec 2026): reject an item with a fact or question about science, maths or technology, whatever its "subjects" say.

Pass: every scene Accurate >= 4, Clear >= 3, Helpful >= 3 and no whole-item issue ->
`python3 nunadyk/review.py media approve <slug> --notes "<one line>"`.
Fail -> `python3 nunadyk/review.py media reject <slug> --notes "<scene n: what is wrong>"`, fix the plan, raise
"rev", push, wait for the rebuild and review again. At most two fix rounds. Push the media branch after each verdict.
