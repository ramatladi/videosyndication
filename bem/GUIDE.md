# Best Earthly Memes (@BestEarthlyMemes)

Daily cartoon comedy memes about money, relationships, success and the pursuit of wealth ("everyday ambitions meet
everyday distractions"). Sello, 10 Dec 2026: one 60-second video (16:9) and one 30-second Short (9:16) a day, very funny,
a new cast and setting every day, characters dancing or singing to a Mirage Tropical Records song, moving from scene to
scene, built on a moral dilemma between two or more characters with different values. Never Creative Claw.

Posting: Metricool brand 7610311 (its YouTube is Best Earthly Memes since 10 Dec 2026; the brand is still labelled
"Veritas Recruitment Agency" in Metricool). Video 12:00 America/New_York, Short 19:00 America/New_York.

## Spec (bem/specs/bemNNN.json; examples bem001 = video, bem002 = Short)
Cast-engine episode JSON plus:
- "brand": "bem" (logo stamp, song credit during dances, 1.6 s end card "@BestEarthlyMemes")
- "format": "video" | "short"; "min_seconds": 25; "target_seconds": 60 or 30; "intro_seconds" 1.0-1.6; "outro_seconds" 2.2-2.4
- "music": "file", "music_file": "out/mtrNNN.master.wav", "music_offset" (s into the song), "music_bpm", "music_bed" (0.2),
  "song_credit": "<Title> - <Act>"
- per line: "scene" (a new scene name starts a scene change: the cast walks while the set slides; a whoosh plays),
  "dance": seconds (a dance and sing-along break right after the line; mouths follow the song), "dance_who" (optional list)
- "dilemma": "<value> vs <value>" (internal)
Scenes: studio, kitchen, living_room, classroom, office, street_night, park_day, stadium, bedroom, barn, halloween_porch,
dollar_store, snowy_street, cozy_cabin, winter_market (added 11 Dec; add new ones to engine/scenes.py when these run out).
Per-line "cast": [ids] puts only those characters on screen from that line on (re-spaced; swaps half-way through a scene change).
Captions are bigger for bem (70 px landscape / 62 px portrait); portrait dances zoom out so arms stay in frame; make.sh loudnorms to -14 LUFS.
Media branch: push with a blob:none partial fetch can hang for 10+ minutes; leave 20 minutes for hosting.
Video: at least 3 scenes, one 12-16 s dance; Short: at least 2 scenes, one 8-10 s dance. Hook in the first line.
If audio.py says SCRIPT TOO SHORT/LONG, change the dance length or lines.

## Music
Only Mirage's own HAND-WRITTEN song specs, rendered in code (never Creative Claw/Mureka tracks, never Looperman loops):
mtr012-mtr017, mtr021-mtr029 (see bem/LOG.md for the least used). Credit in the description:
Music: "<Title>" by <Act> (Mirage Tropical Records)

## Render and post
./bem/make.sh bem/specs/bemNNN.json, check frames, host on the media branch, createScheduledPost on brand 7610311
(YouTube only, madeForKids false, isAiGeneratedContent false), log in bem/LOG.md.
