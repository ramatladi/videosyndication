# Best Earthly Memes (@BestEarthlyMemes)

**Title check before every post (Sello, 25 Dec 2026; binding, also where a task prompt does not mention it).** Right before each
`createScheduledPost`, run `python3 title_guard.py "<the exact title>"` from the repo root, for the YouTube title and for a TikTok, Instagram or
Facebook title if there is one. `HOLD` (exit code 1) means the title is cut off, has broken characters or is unfinished: rewrite it and run the
check again. Never post a held title and never change the check to let one through. It cannot tell whether a title is true, so read it against the
video as well.

Daily cartoon comedy memes about money, relationships, work, side hustles and success ("everyday ambitions meet
everyday distractions"). The channel was emptied on 11 Dec 2026 and restarted under Sello's video standard
(VIDEO_STANDARD.md, binding; it overrides anything older in this file or in bem/LOG.md).

## The standard (Sello, 10-12 Dec 2026)
- Every day: **2 Shorts + 1 regular video**, each with its own premise, new cast and new setting.
- **4K natively:** video 3840x2160 (16:9, at most 5:00, aim 60-120 s); Shorts 2160x3840 (9:16, at most 2:59, aim 30-60 s).
- **Narrator only:** one natural human narrator (Kokoro voice, a cast member with `"kind": "narrator"`) tells the story like a
  witty storyteller. The cartoon characters never speak lines and nothing is lip-synced; they react (gestures, jumps,
  laughs), walk and dance.
- **No text on screen:** no captions, subtitles, bubbles, title/punchline/end cards, song credits, jersey numbers or
  lettered signs (sets `classroom`, `stadium`, `dollar_store` have lettering and are refused). No caption files.
  Titles, the moral, the music credit and hashtags go in the description.
- The official coin-planet logo (gold #E8B23A grinning coin, clay #C8553D orbit ring, earth green #14211B) opens and closes
  each item; a small corner mark sits in the safe area (Shorts: below the top 8%, left side, away from the right 15% and
  bottom 20%; video: top-left, far above the player controls).
- Very funny, built to be shared; a moral dilemma where two or more characters hold DIFFERENT values, landing in the
  narrator's final line or a visual twist, never preachy. Every piece has a dance beat to a Mirage Tropical Records song
  (video 10-20 s, Shorts 8-12 s) and characters visibly move between scenes. Video: 3+ places; Shorts: 2+ places.
- Family-safe; no real people, brands, logos or copyrighted characters; no politics or religion jokes; no stereotypes.
  Never Creative Claw or any paid AI service. Never disclose how the videos are made.

## Spec (bem/specs/bemNNN.json = video, bemNNN_s.json and bemNNN_s2.json = Shorts; example bem005*)
Cast-engine JSON (see engine/audio.py) plus:
- `"format"`: `video` | `short`; `"target_seconds"`; `"intro_seconds"` (0.6 Shorts, 1.0 video: narration starts under the
  fading logo so the hook lands in the first second); `"outro_seconds"`; `"ident_seconds"`, `"outro_card_seconds"`; `"fps"` 25.
- `"cast"`: one `{"id": "nar", "kind": "narrator", "voice": {...}}` plus 2-3 characters (old cartoon look: hair, top, accessories).
- `"music": "file"`, `"music_file": "out/mtrNNN.master.wav"`, `"music_offset"`, `"music_bpm"`, `"music_bed"` 0.2 (ducked under
  the narrator, full in the dance).
- Every line: `"spk": "nar"`, `"text"`; optional `"scene"` (a new place: the set slides and the cast walks), `"cast"` (who is on
  screen; arrivals walk in after departures walk out), `"shot"`: `W` | `<char id>` | `TWO` + `"who"`, `"acts"` {id: gesture:
  wave, point, shrug, arms_up, cross, hips, facepalm, think}, `"jump"` [ids], `"laugh"` [ids], `"after"` (sfx), `"dance"` seconds.
- Acting (16 Dec 2026): `"props"` {id: envelope | cash | ball | slice | cookies | houseplant | pillow | sponge | papers | phone | phone_gnome | paddle | socks | candle | candle_out | jacket | ticket (19 Dec 2026) | mug | mini_tree | laptop | laptops | sunscreen | phone_elbow (21 Dec 2026) | casserole | foam | cake_box (the bakery's loaf-and-star mark, big) | car_key (22 Dec 2026)} puts something in a hand for that line;
  `"face"` {id: {"eye","brows","mouth","tears"}} changes an expression for that line; `"at"` {id: x} and `"frame"` [x0, x1] stand someone next
  to a prop in the set and frame both. In Shorts the left character holds props in the outer hand: do not combine with arms_up/point/shrug.
- In the 16:9 video only set heights of about y 430-1250 are visible behind the cast: put windows, clocks and boards there.
- A change of state (before/after, day/rain, a new outfit) works best as a second set or a second cast member (e.g. `bruno2` in sequins):
  the picture must match each line, and a prop that is the reveal must not be visible before its line.
- Avoid `"laugh"`: the open mouth reads as talking in stills (reviewer, 17 Dec 2026); use a happy `face` instead. Dancers keep a closed smile
  too (render4k.py, 18 Dec 2026).
- A reveal of a returning character in a new outfit keeps one signature item (hat, scarf) so viewers recognise them (reviewer, 18 Dec 2026).
- The reviewer checks twists against the whole log, not just premises: cash hidden in a gift (bem007) is taken, "it was hers all along" (bem010_s, bem011) is used up for now, and so is the "another person... herself" button (bem009) (reviewer, 19 Dec 2026).
- The reviewer also flags twists that rhyme with old ones: "the boss asks the team a question and the eager one volunteers" (bem006_s) is used up; a reveal the joke depends on (a photo, a tiny tree) must be big enough to read in the frame; keep who-is-where continuous between scenes (reviewer, 21 Dec 2026).
- Reviewer, 22 Dec 2026: a Short's set objects the joke depends on (a car, a radio) must sit in the gap between the two cast positions (x about 360-720) or they hide behind the cast; don't end two items of the same day on the same shape of line ("Now X pays..."); avoid "$200" hooks for a while (used five times); "the famous thing secretly came from somewhere else" and "a flaw turned into a job offer" are now used; a flashy-suit-and-sunglasses show-off plus a "doesn't read" joke can read as a stereotype: vary looks and keep self-owns about the situation.
- Reviewer, 23 Dec 2026: read the WHOLE log before writing, not just the last days: a $20 gift limit with an overspender (bem003) and splitting bills to the cent (bem005) were nearly re-made. Character names are checked against the whole log too (Biscuit, Theo, Otis, June, Gus are taken). A lone character in a Short zooms in and hides the set: pair them with a small mascot or animal (Dez's phone, Pickle the dog) so the set detail the joke needs stays in frame. Show the crowd the line talks about (relatives in swap_room's chairs, karaoke crowd).
- Reviewer, 24 Dec 2026: "sweet grandparent secretly out-hustles the young one" is used up (bem004, bem010_s, bem013_s); "triple pay" was bem013's hook; a reveal or object a line names (gravy, pie, a sold-out garage) must be on screen in that line; check plot logic (a family can't be both landed and grounded); don't open two items of a day with the same words ("Christmas Eve...").
- A post that fails with YouTube's daily upload quota (ERROR status in getScheduledPosts) can be re-scheduled from Metricool's own copy of the media (the static.metricool.com URL in the failed post) once the repo file is gone (24 Dec 2026).
- New props 24 Dec 2026: `gravy` (big gravy boat), `pie` (lattice pie). New sets: airport_hall / airport_gate (stormy airport: info desk, blank flip board; gate seats full of stranded travellers, small tree), rain_road (night road, yellow car right of a lone character), farm_night (empty dark farmhouse kitchen), card_den (red den, trophy shelf, card table), dish_sink (tower of plates), fryer_garage / _open / _empty (towers of air fryers; door up with neighbours queueing; sold out with red cocoa-machine boxes), smoke_kitchen / fryer_kitchen (oven smoking with the turkey; a cart of twelve glowing fryers).
- Reviewer, 25 Dec 2026: never quote a character ("Gideon said, I know...") even through the narrator: it reads as dialogue; use indirect speech ("Gideon already knew"). Every object a line names (a forklift, a door off its hinges, a helicopter, the kid who skates past, the penguin) must be in that line's picture, or cut the words. "X heard... X understood: ..." is a used joke shape (bem011), and so is "an X the size of a Y" (bem005_s). Don't use the same button word ("Twice.") in two items of a day; don't open two titles of a day with "My wife".
- New 25 Dec 2026: props `skates`, `penguin` (a skating-aid penguin), `containers` (three lidded leftover boxes). Sets in bem/sets25.py (imported by sets.py): couple_flat (sage flat, tiny old TV with rabbit ears, balloon picture) / couple_flat_bigtv (wall-to-wall TV showing a live close-up of Opal and Ruby dancing in the balloon basket with a news helicopter; front door off its hinges leaning at the left), tv_store (wall of glowing screens, one giant one with rain), balloon_field (sunrise meadow, big balloon inflating in the gap), balloon_sky (balloon and ropes above, town and river below, circling helicopter; FRONT draws the basket rim in front of the cast), rink_gate (frozen park pond at night, skate-rental hut), rink_park (the ice: rink wall at the left, skaters circling behind, a small kid skating backwards past), leftover_table (red dining room, towers of leftover containers on the table), minimal_flat / minimal_flat_full (white minimalist flat: one chair, one plant, four spoons; `_full` has leftovers stacked everywhere and the fridge bursting).
- New 26 Dec 2026: sets in bem/sets26.py (imported by sets.py): saver_den / saver_den_big (beige den, china cabinet of good plates at the far left, shelf of unlit candles, plastic-covered sofa; a gift card in a small gold frame in the gap, or in a huge ornate frame), mall_court (glass-roofed mall atrium, shop fronts with awnings, sneaker and frame windows, a fountain whose jets pulse on the beat in the gap), pj_flat / pj_flat_nye (shared flat, snowy window, clock with no numbers, blanket fort on the couch, cheese board on the coffee table; `_nye` = night, fireworks in the window, paper garland), jog_river (snowy dawn riverside, bridge, ducks bobbing in the gap), flatpack_room (living room, hall door at the left, leaning flat-pack boxes, screws, a wonky plank pile, two kids waiting on a box), tool_store (pegboard of tool shapes, paint-tin pyramids, counter with a giant red toolbox in the gap), flatpack_built / flatpack_morning (a huge bunk bed taller than the door; night, or morning with two kids asleep in the bunks and a TV at the right).
- In the 16:9 video a lone character stands mid-frame and hides a set piece in the gap: move them with `"at"` (e.g. 960) and check the frame; the landscape camera is fixed, so keep reveals out of the middle or move the cast (26 Dec 2026).
- Reviewer, 26 Dec 2026: "too big for the door" (bem017) and "the other one had already measured/planned it" (bem011_s2, bem017) are now used; "treasured but never used, presented more beautifully" (bem014_s, bem017_s) is used up; "the relaxed one wins because the busy one burns out" (bem010, bem017_s2) is used up; "on schedule" buttons are used.
- Host with a commit-pinned raw URL (raw.githubusercontent.com/ramatladi/videosyndication/<media commit sha>/bem/<file>): the branch URL can 404 for a few minutes after a push and Metricool then refuses it (23 Dec 2026).
- Run make.sh detached (`setsid nohup ... &`): a tool timeout kills background children otherwise (23 Dec 2026).
- Render draft frames of every line first (`render4k.py SPEC WORKDIR frames t1,t2,...`), get the reviewer's notes on those, then do the full render once.
- Props the joke depends on should be on screen: draw them into the set (bem/sets.py) or cast them as a non-speaking mascot
  (`"kind": "mascot", "shape": "printer"`, `gift` (with `"ribbon"`), `robovac`, `jar` (full of banknotes), `cake`, `tin` (a wide blue cookie tin, 18 Dec 2026), a box, a cup...) or an animal (`"kind": "animal", "ears": "dog"`).
- Shorts: keep at most 2 characters on screen at a time (3 crowd the 9:16 frame and the zoomed-out camera shows a black band
  below the set, seen 15 Dec 2026); the camera fits everyone whole. Swap who is on screen line by line instead.
- Arrivals walk in only after departures are fully off screen (render4k.py, 15 Dec 2026), so nobody walks through anybody.
Sets: engine/scenes.py (studio, kitchen, living_room, office, street_night, park_day, bedroom, barn, snowy_street,
cozy_cabin, winter_market, halloween_porch) and bem/sets.py (food_truck, laundromat, rooftop_night, gym, backyard, arcade,
added 13 Dec 2026; snow_driveways, diner, ice_night, dog_park, added 14 Dec 2026; attic, post_office, dining_room, appliance_store,
bus_stop, added 15 Dec 2026; break_room, quiet_flat, bowling, trattoria, noodle_bar, loft, loft_empty, rented_bed, stoop, added
16 Dec 2026; wash_drive, wash_drive_rain, wash_drive_clean, wash_street, branch, treehouse, flat_kitchen, flat_kitchen_full, mega_aisle,
mega_store, boat_lawn, boat_evening, dance_studio, dance_queue, added 17 Dec 2026; new_year_flat (wall of 47 blank sticky notes, couch),
lights_day, lights_night, lights_dark (Rex's house covered in lights and Mae's house with one door bulb; day, blinking night, blackout), added 18 Dec 2026; boutique (white luxury shop, spotlit plinths), thrift_shop (coat racks, lamps, spinning record player), xmas_lounge (Christmas-morning living room, big tree, armchair), wrap_den (night bedroom wrapping station), fireplace_room (green den, brick fireplace, plain stockings, small tree), ski_lodge (big window on the peaks, round stone fireplace, skis), ski_slope (blizzard, swinging chairlift, pines), added 19 Dec 2026; sled_hill (hilltop cocoa stand, kids sledding down the slope behind), tree_lot (dusk Christmas-tree lot, hut, string lights), snow_ditch (road below the hill, orange car nose-down in a snowbank at the right, red sled with rope at the left), cafe (brick coffee shop, espresso machine, snowy window), plaza_night (town square, giant lit tree, bandstand with tiny musicians), xmas_office (open office before the holidays, dusk windows, blank screens, tinsel), beach_resort (sea, palms, umbrella, small pool with a pink flamingo float between the two Shorts positions), added 21 Dec 2026; bakery / bakery_boxes (tiny corner bakery with the loaf-and-star mark, glass counter, oven; `_boxes` adds towers of white cake boxes), hotel_lobby (marble columns, chandelier, gold desk, giant tree), hotel_kitchen / hotel_kitchen_boxes (steel ovens, swinging pans; `_boxes` opens a walk-in fridge stacked with marked boxes), xmas_kitchen (teal Christmas-Eve kitchen with a radio and floating notes), kitchen_1985 (orange flower wallpaper, wood panels, boxy TV, avocado fridge), car_lot (rental lot, key-icon office, bunting, shiny red sports car at the right of a lone Short character), grandma_drive (Grandma's house at night; the green hatchback with one blue door and the red sports car stacked in the gap between the two Shorts positions), added 22 Dec 2026; gift_shop (cream shop, shelves of wrapped boxes, mug shelf, gold plinth), swap_room (plum living room, brick fireplace, mismatched chairs with relatives watching), dad_den / dad_den_dark (wood den, wall TV high in the middle showing a fishing show; `_dark` = screen off), tiny_flat (tiny first flat: round window, bare bulb, one pot on a hot plate in the gap, folded mattress), pizza_shop (red tiles, brick oven, pizza table between the friends), karaoke_room (big wave screen, disco ball, sofas with a singing crowd), cab_curb (snowy brownstones at night, green cab at the right), notebook_flat (towers of plain notebooks, New Year fireworks window), added 23 Dec 2026). Sets in `sets.FRONT` also draw something in front of
the cast (`draw_front`: rain, soap bubbles, a boat's hull to stand in). Add new sets to bem/sets.py (no lettering)
when these run out; preview one with a 0.5-scale cairo surface translated by (500, 300) before rendering.
- `target_seconds` is a ceiling checked against the narration's natural length: a 10-line Short runs about 55-60 s and an
  18-line video about 115 s at tempo 1.06, so set it with headroom or the audio step stops with SCRIPT TOO LONG.

## Music
Only Mirage's own HAND-WRITTEN song specs, rendered in code (never Creative Claw/Mureka tracks, never Looperman loops):
`python3 mirage/loopkit/song.py render mirage/songs/mtrNNN.json --out out/mtrNNN.master.wav` (needs the studio pack and
FluidSynth: `apt-get update && apt-get install -y fluidsynth libfluidsynth3 fluid-soundfont-gm`, `pip install pyfluidsynth pyloudnorm`).
Rotate least-used first (see bem/LOG.md). Usable specs are mtr012-mtr017 and mtr021-mtr029 only: mtr018-mtr020 use Looperman loops and
mtr030 onwards are not hand-written. All 15 have been used once since the restart as of 17 Dec 2026; second round: mtr016, mtr021, mtr014 on 18 Dec 2026;
mtr015, mtr022, mtr023 on 19 Dec 2026; mtr024, mtr025, mtr026 on 21 Dec 2026 (no run on 20 Dec); mtr027, mtr028, mtr029 on 22 Dec 2026; third round: mtr012, mtr013, mtr017 on 23 Dec 2026; mtr021, mtr016, mtr014 on 24 Dec 2026; mtr015, mtr022, mtr023 on 25 Dec 2026; mtr024, mtr025, mtr026 on 26 Dec 2026; next mtr027, mtr028, mtr029, then a fourth round from mtr012 (least used, oldest first). Credit in the description: Music: "<Title>" by <Act> (Mirage Tropical Records)

## Render, check, post
`./bem/make.sh bem/specs/<name>.json` -> lint (bem/lint.py, fail-closed), narration + music (engine/audio.py), 4K render in
2 parallel workers (bem/render4k.py), loudnorm -14 LUFS -> `out/<name>.mp4`. A 110 s video takes about 25 min on 2 cores,
a 50 s Short about 10 min. Quality gate: ffprobe, frames every 3 s, separate reviewer agent.
**Post text (Sello, 24 Dec 2026):** post `out/<name>_youtube.txt` exactly as written by make.sh (or `python3 post_text.py bem/specs/<name>.json`):
description, moral and music credit, the full story as narrated, hashtags. Never post the spec's short `description` alone.
It must fit 5,000 bytes; if make.sh stops with POST TEXT TOO LONG, shorten the lines.
Posting: Metricool brand 7610311 (labelled "Veritas Recruitment Agency"; its YouTube is UCdiAZOiYYPik4tSSHzpdUEw).
Short 1 09:00, video 12:00, Short 2 19:00 America/New_York; YouTube only, public, madeForKids false, isAiGeneratedContent false.
Host on the media branch (raw.githubusercontent.com URL; push with git from a sparse, blob-less clone of `media`: the
GitHub contents API is write-blocked), remove the file once Metricool has published it.
Old-format items (bem001-bem004: 1080p, dialogue, captions) are withdrawn and must never be uploaded.
