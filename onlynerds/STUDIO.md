# Only Nerds studio standard (Sello, 26 Dec 2026; binding for every video and Short)

"This level of expertise, quality, best practices, must apply to other videos." The level is that of `specials/simulated-future.json` and
`specials/simulated-past.json`. Watch how their scenes work before writing a plan. Specialist agents are used at all times: the writer never checks
its own work, and one agent never does two of the jobs below for the same item.

## The specialists (each a separate general-purpose Agent, started for every item)
1. **Science specialist, before any picture is made.** Gets the script and the source text, not the writer's reasoning. Lists every claim, number and
   on-screen label that is wrong, overstated or unsupported, with the smallest rewording. Looks above all for: a possibility told as a fact; an input
   shown as a finding; a check that could not have failed; "never", "all", "only"; words like "tonight" that go stale; an illustration that can be
   read as data; and what critics of the finding say. Every valid point is fixed before step 2.
2. **Animation specialist.** Gets the checked script and draws the scenes: picks or adjusts scene types and params, and writes a new scene in code when no
   existing one shows the claim. Works to the picture rules below and looks at stills at 4K and at phone size.
3. **Picture reviewer.** Has seen neither the writing nor the drawing. Scores every scene by `REVIEW.md`: first on the layout sheet before the render
   (DAILY_TASK.md step 4b), then on the real frames after it. A fail is fixed and shown to a reviewer again.
4. **Technical gate.** `stage.py`, `plan_check.py`, `layout_check.py`. Fix the cause; never weaken a check.
If agents cannot be started, stop and report it. Do not do their jobs yourself and approve the result.

## Script
- One question, answered as a story: the puzzle, what people know, how it works, how sure we are, what would change our mind.
- Say how sure each claim is. Name the limits and the doubters in the video, not only in the description.
- A Short starts on its strongest picture with the surprising fact as the first words (`"cold_open": true`): no title card.
- Short sentences, spoken American English, numbers as they are said aloud.

## Pictures
- **Data first.** Draw from the source's real numbers or from a simulation that really runs. Never invent a shape, a spread or a correlation. If only a
  central value is known, draw one line, not a band.
- **On the word.** Each change on screen happens as its word is spoken (within about 0.3 s). Measure the words in the audio and set the cues; do not guess.
- **The event fills the frame.** The thing being talked about is large, slow enough to follow (about 3 to 5 s for a key event) and stays in view.
- **Dimensions when they add something.** 2D for a comparison, 3D for shape, 4D for change over time. Beyond 4D only when each extra dimension is a
  real quantity, shown in a way people can read (axes side by side, one line per case; or a labelled shadow). Never as decoration.
- **Honest labels.** "simplified run", "not to scale", "illustration", "exaggerated" wherever they are true. Nothing left out without saying so.
- **Readable on a phone.** Labels beside the right thing with a thin leader line if needed, never over the subject, never jumping. Nothing vanishes in one frame.
- **Vertical is its own layout.** Recompose a Short for the tall frame; never shrink the wide picture into it.
- The scenes in `sims.py` and `simpast.py` hold real data about their own subjects (aurora, global temperature, sunspots, earthquakes, population, lost
  planet, Moon impact and so on). Use one only when the story is about exactly that, with numbers from the source.

## Plan keys added for this standard
- `"cold_open": true` (Shorts): no title card, the first scene opens the video.
- `"opening"`: replaces the title card's generic picture with one from the video, title still on top. Use it (or a strong first scene) on every
  landscape video; see both specials. A generic shape behind the title fails the review.
- `thumb.zoom`, `thumb.ground`: enlarge the thumbnail's picture, choose its background.

## Sponsors
Only when Sello asks. `"sponsor"` in the plan adds the card and the line, names the sponsor in the description and marks the upload as paid promotion.

## New drawing code
Keep every existing picture unchanged (compare frame hashes), run `python3 -m pytest onlynerds`, and push the code with the plan that uses it.

## Machines and events (30 Dec 2026)
Rules in GUIDE.md "Two strands beside discoveries". The science specialist also checks a machine's parts, order and ratios against its source, and an event's code, assumptions and tone.
- Look at one 4K still of every scene (3840x2160) before the push: a line that fits a small preview can wrap at 4K (`test_no_line_wraps_at_4k` in test_mh370.py shows how to test it).
