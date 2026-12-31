# Mirage Tropical Records (YouTube)

**Title check before every post (Sello, 25 Dec 2026; binding, also where a task prompt does not mention it).** Right before each
`createScheduledPost`, run `python3 title_guard.py "<the exact title>"` from the repo root, for the YouTube title and for a TikTok, Instagram or
Facebook title if there is one. `HOLD` (exit code 1) means the title is cut off, has broken characters or is unfinished: rewrite it and run the
check again. Never post a held title and never change the check to let one through. It cannot tell whether a title is true, so read it against the
video as well.

Instrumental house/disco on the **Mirage Tropical Records** YouTube channel through Metricool (brand "Mirage Tropical
Records", blogId **7593699**, YouTube only, timezone Africa/Johannesburg). Started 22 Oct 2026 (Sello).

## Since 26 Oct 2026: every song is written by hand, one act per sub-genre
Sello heard the procedural engine's tracks as "AI-ish" (random melody, fake-sounding, flat) and paused uploads on 25 Oct.
On 26 Oct he approved hand-written songs ("it is better") and asked: **write all the songs by hand, use a different artist
name per sub-genre (not all DJs), and upload as per the schedule.**

- **Acts (since 1 Nov 2026): a roster of 1000 fictional acts.** Sello asked for "more DJs and artists up to 1000,
  representing male/female and ethnicities". `artists.json` holds `roster`: style -> about 66 acts each (producers and
  players, DJs, duos, collectives/bands), with `kind`, `gender` (female/male, or female/male/mixed for groups) and `heritage`
  (the cultural origin of the names used, across 52 heritages from every continent). Every style has the same gender balance
  and a spread of heritages; no heritage is tied to a style. The 15 original acts (Saltglass Society = deep, Aurelle Vane =
  melodic, DJ Saltwater = house, Sahel Bloom = afro, Coco Meridian = tropical, Prism Kites = future bass, Glossy Boulevard =
  nu-disco, Northline Arc = progressive, DJ Concrete Palm = tech, Seraphine Tide = trance, Honey Static = vocal, Ellis
  Honeywell = soulful, Disco Lantern Club = disco, Les Nuits Pastel = French house, Neon Tamarind = indie dance) are first in
  their rosters (`original: true`).
  **Rotation:** `song_release.py next` credits the release to the act in its style with the fewest releases (roster order
  breaks ties), so every act gets a song before any repeats. `check` accepts only an active act of the spec's style.
  **Name check at first use:** before an act's first release, a quick WebSearch of the act's name must not show an existing
  well-known artist; if it does, set `"retired": true` on that act in `artists.json`, commit, and run `next` again.
  The roster is built by `roster/build_roster.py` (deterministic); edit acts by hand in `artists.json` after that.
  The act's name is on the video's brand pill (names are at most 20 characters so they fit), in the title and in the
  description. Releases before mtr012 are DJ Velvet Purple.
- **Writing a song = writing a spec** `mirage/songs/mtrNNN.json` by hand (format in `loopkit/song.py`'s docstring): 8 bars
  of chord voicings + bass roots, a keys comping rhythm, a bass line (intervals from each root), an 8-bar hook, pad layers
  (+ optional arpeggio) and three drum patterns (main / alt for drop 2 / tops without kick) in 16th-note steps.
  `song_release.py next` gives the release id, the style from the 24-slot rotation and its act.
- **Craft rules (what made the approved songs work):**
  - A real progression with smooth voice leading (hold common tones; move other voices by step), voicings an octave+ above
    the bass, 4-5 notes. Minor keys for deep/melodic/afro/progressive most of the time; major for tropical/disco/nu-disco/
    house/future bass often.
  - The hook is a **singable phrase**: a 1-2 bar motif, repeated, answered, and resolved on bar 8 (call bars 1-4, answer 5-8;
    reuse rhythms). Strong-beat and long notes are chord tones or gentle tensions (9th/11th/13th); never a minor 2nd above a
    chord tone. 4-8 notes a bar, a range of about an octave, the peak note once or twice.
  - Bass locks to the kick and outlines the chord (root/octave/fifth), with a walk-up or walk-down into bar 1 at bar 8.
  - Drums: four-on-the-floor kick (half-time feel for future bass), clap/snare on 2 and 4, offbeat open hats, 16th hats with
    accents, and genre percussion (congas/bongos/shaker for afro/organic/melodic; tambourine/ride for disco/progressive).
  - Instrument palettes (all real recordings): Steinway (`piano_steinway`), `gm_ep`/`gm_ep2` (Rhodes), `gm_organ`, guitars
    (`gm_guitar_clean`, `gm_guitar_muted`, `gm_guitar_nylon`), basses (`upright_bass`, `gm_bass_finger`, `gm_bass_pick`,
    `gm_bass_slap`, `gm_bass_fretless`), `string_section`, `violins`/`violas`/`celli`, `violin_pizz`, `brass_section`, `trumpet`,
    `trumpet_stac`, `horn`, `trombone`, `flute`, `clarinet`, `tenor_sax`, `harp`, `vibraphone`, `marimba`, `kalimba`,
    `glockenspiel`, `xylophone`, `gm_steel_drums`; drums `909`/`808` kits + studio hand percussion. Typical:
    deep = piano/Rhodes + upright or finger bass; melodic = flute/harp/strings/piano; afro = marimba/kalimba + Rhodes +
    heavy percussion; progressive = pizzicato+harp plucks, piano, rolling offbeat bass; tropical = steel drums/marimba/
    nylon guitar, 100-112 BPM; nu-disco/disco = slap/pick bass, muted guitar, strings, brass stabs; soulful = Rhodes/organ +
    sax; trance = strings/pizz arps, 132-140 BPM; future bass = 140-160 BPM, half-time drums, big brass/string chords.
  - Key and tempo: vary from the last releases (`next` lists them). A song may follow the public tempo/key/genre of a song in
    Sello's library (`taste/refs.json`), recorded in the spec's `reference`; melodies, chords and arrangement stay original.
- **Checks (fail-closed):** `song_release.py check` lints the writing (key, clashes, ranges, repetition, bass downbeats,
  drum parts, the act matches the style) and refuses a hook more than 55% the same as any earlier spec, a copy of an earlier
  progression + hook rhythm, or a used title. `build` then renders, exports and runs the blocking QC (`qc.py`); nothing
  is scheduled unless QC passes. Machine ears (`ears.py`) are recorded but informational. Nothing is described as listened to.
- **Sound:** `loopkit/song.py` plays the parts on the CC0 studio pack (VSCO 2 CE + VCSL, repo `samples` branch), FluidR3 GM
  recordings (gm_*) and TR-909/808 recordings (`loopkit/drumkit.py` fetches them from npm: @fluid-music/tr-909, tr-808),
  then `loopkit/arrange.py` arranges 2:59 (intro, build, drop, break, build, drop 2, outro), ducks bass/pad/keys to the kick,
  keeps the low end mono and masters (-10/-11 LUFS).
  The Looperman drum loops Sello supplied were used only for the in-session samples (their licence forbids redistribution, so
  they are not in the repo).

## Looperman loops first, hand-written as the fallback (Sello, 26 Oct 2026)
"Use Looperman where completeness and accuracy are met, use other sources as a fallback." Sello keeps a Looperman loop
library in his Google Drive (folder "looperman", one WAV per loop + CSVs). In a session with the Google Drive connector,
download the WAVs one by one (`download_file_content`; files over ~5.5 MB fail), decode them into
/home/claude/loops/<cat>/, then run `python3 mirage/loopkit/verify.py /home/claude/loops`:
- **completeness:** bar-exact, decodable, not silent; **accuracy:** the key comes from the audio — the uploader's label is
  kept only when the audio agrees (about half of the labels were wrong); unverifiable loops go to `_unverified/`.
- Pick loops whose bar-by-bar chords agree (no semitone clashes between their strongest notes) and name them in the
  spec's `loops` (roles keys, bass, melody, melody2, pad, vocals, drums_main, drums_alt, drums_tops; a Looperman id is
  enough). Roles without a fitting verified loop are written by hand; `song.py check` verifies those hand-written chords
  against what the keys/melody loop actually plays in each bar. A melody loop is not reused within 30 songs and a
  keys+melody pair never.
- Vocals are allowed (Sello, 26 Oct). Wordless vocal loops (ahs, oohs) keep the "Instrumental" title; a vocal with lyrics
  would need the title changed.
- Loops are never committed (Looperman forbids redistribution); the ledger records which loops each release used.
- Scheduled runs have no Google Drive access, so they write the whole song by hand (the fallback). Looperman-led songs are
  made in sessions with Sello and scheduled ahead (mtr018, mtr019 were the first).

## Creative Claw tracks (Sello approved Creative Claw, 1 Nov 2026)
A release can be a full track made by Creative Claw instead of a hand-written spec. Its spec carries `source`
(`generator: creative-claw`, `model`, `job_id`, completed `audio_url` on cdn.creativeclaw.co, `prompt`, and `lyrics` when sung) and
`vocals: true|false`. `build` downloads it, `gen_master.py` cuts the first 179 s (bar-aligned 8 s fade), folds the low end to
mono, sets about -12 LUFS, measures tempo and key from the audio (the description states the measured values, which can differ
from the request) and then runs the same export, blocking QC and video steps. A track shorter than 179 s is refused.
- Models: `music/mureka-v9.5` (30 credits; instrumental without lyrics, sung with our own original lyrics),
  `music/lyria-3.5` (~16, approximate length, may come out under 179 s), `music/minimax-music-3` (~72 for 3 min, lyrics-led).
- Sung songs (`vocals: true`) drop "Instrumental" from the video's style line, the title, description and tags
  (`describe.py --vocals`). Lyrics are written fresh for each song (original words, nothing borrowed, no mention of AI).
- YouTube `isAiGeneratedContent` stays false (Sello, 1 Nov 2026).
- First tests: Mureka afro instrumental (job 59ad2f19) and the sung deep house test "Stay Till The Blue" (job 417fb00d,
  build id cctest01, not released).

### Creative Claw only, one song a day (Sello, 1 Nov 2026)
Sello loaded $100 of Creative Claw credits and retired every other way of making songs: **no more hand-written or
Looperman (free sample) songs**. Every new upload is a Mureka song sung with original lyrics, **one a day for 12 months**:
Shorts **Mon/Wed/Fri/Sun 19:55**, videos **Tue/Thu/Sat 23:55** (`mureka_slots.json`); the 07:55 and 11:55 slots and the
other days' 19:55/23:55 stay empty. `song_release.py next --slot <YYYY-MM-DDTHH:MM>` prints `make.source` `mureka` or
`none`. Budget: 7 x 30 = 210 credits a week, 10,920 a year of the 11,040 loaded (about 4 remakes of slack). The hand-written
tooling (loopkit, craft rules above) stays in the repo for reference but is not used for new releases. For each song:
1. Credits: `get_credits_balance`. Under 30, or the Creative Claw tools are missing in the run → do NOT write the song by
   hand: leave the slot empty and notify Sello (top-up or reconnection needed).
2. Lyrics: write ORIGINAL lyrics for the act and style (verse, pre-chorus, chorus, verse 2, chorus, bridge, final chorus;
   short singable lines, a clear hook in the chorus title line; nothing borrowed from existing songs, no brand names, no
   mention of AI). Voice from the act: female act → female lead, male → male lead, mixed duo → duet, group → lead + backing.
   Title: original 2-4 words, usually from the hook; WebSearch it as for any title.
   From mtr057 every song follows "Love songs only, written to be hits" below (it overrides this step where they differ).
3. Prompt (the GUIDE palette for the style): "<Genre> song, about 3.5 minutes, <bpm> BPM, <key>. <mood>. <voice and
   harmonies>. <3-6 instruments from the palette>. <drum pattern of the style>. Structure: instrumental intro (16 bars),
   verse, pre-chorus, chorus, short instrumental break, verse 2, chorus, stripped bridge, final chorus, instrumental outro
   that fades." From mtr057 use the hit structure below instead (short intro, chorus early). Clean, wide mix with a tight mono low end." Vary key and tempo from `recent`.
4. `generate_music` (model music/mureka-v9.5, prompt, lyrics); poll `check_job` (~2-3 min) for the cdn.creativeclaw.co URL.
5. Spec `songs/mtrNNN.json`: id, title, artist, style, `vocals: true`, `source` {generator "creative-claw", model, job_id,
   audio_url, prompt, lyrics}. `check`, then `build` (it measures key/BPM into the spec), then the usual video checks,
   `describe.py ... --vocals` (key/BPM from the spec after the build) and scheduling. A track under 179 s is refused:
   generate once more (another 30 credits); if that also fails, leave the slot empty and notify Sello.

### Love songs only, written to be hits (Sello, 29 Nov 2026)
Every Mirage song from mtr057 is about something that happens in a romantic relationship, and every song is written to
become a hit. `song_release.py next` prints the `theme` for the slot, rotating through the whole story of a relationship
(first spark, crush, first date, falling in love, devotion, missing you, jealousy, the argument, break-up, heartbreak,
making up, moving on, commitment, making it together, the one that got away, rekindled love). Put it in the spec as
`"theme"` (check refuses a song without it) and build the title, the lyrics and the prompt around it.

Hit-writing rules (binding):
1. **One feeling, one situation.** The whole song is one clear moment in that theme, told to "you", in everyday words
   anyone could say out loud. No abstract poetry, no beach-and-sunset filler; the place is only the backdrop.
2. **Title = the hook.** 2-4 words a listener would type into a search box after hearing it ("Don't Call Me Back",
   "Stay One More Night"). It is the first or last line of the chorus and is sung at least three times in each chorus.
3. **Chorus early.** Vocals start by 0:10; the first chorus lands by about 0:40, so a Short's viewers hear the hook before
   they scroll. Structure for the prompt: 4-bar intro, verse 1 (short), pre-chorus, chorus, post-chorus (a wordless or
   one-word vocal hook over the drop), verse 2, pre-chorus, chorus, bridge (the emotional turn), final chorus raised
   (key change or extra harmonies), short outro.
4. **The first line hooks.** Open verse 1 on a specific, vivid moment ("Your jacket's still on my chair"), not scenery.
5. **Contrast and lift.** Verses low and conversational, pre-chorus building, chorus higher, wider and repeated; the
   post-chorus hook is short enough to hum after one listen.
6. **Fresh, specific detail** in the verses (a text left on read, a key on the counter, a song in the car) and no stock
   rhymes (fire/desire, heart/apart) unless the line turns them.
7. **Before generating,** read the chorus out loud: if the title is not obvious, the hook is not singable in one breath,
   or the feeling is unclear, rewrite it.
Prompt additions: "<theme> love song, radio-ready pop topline over <genre>, chorus by 0:40, big catchy hook, emotional
lead vocal, short intro" + the style palette as before.

### One song a day: house -> R&B/pop -> amapiano -> hip hop (Sello, 10 Dec 2026, latest; overrides "Three songs a day")
From 11 Dec 2026 Mirage posts **one song a day** again. The genre rotates **any house style -> R&B/pop -> amapiano ->
hip hop** and the format alternates **Short at 19:55 / video at 23:55** (SAST). `song_release.py day_plan()` decides it; the
format pattern flips every 4 days (S V S V | V S V S) so every genre gets both formats. `next --slot` prints make.source
"mureka" only for today's planned slot, and "none" for every other slot, so the 09:37 (19:55 Short), 16:37 (backup) and
19:37 (23:55 video) tasks simply stop on the days that are not theirs. The 07:43 11:55-Short task is switched off.
"rnb" songs are R&B/pop crossovers (a pop-leaning topline over R&B production). Budget: 30 credits a day again.

### Hit-style titles on every upload (Sello, 10 Dec 2026)
Every sung release uses the hit format: YouTube title `<Act> - <Title> | <how it sounds> | <use>, <theme song>`
(e.g. "Dr English Amapiano - Start Again Slowly | Log Drum Groove, Soft Piano Chords | Beach Music, Love Song"; Shorts add
" #shorts"; max 100 characters), and the description opens with "🔥 Written to be a hit…". `describe.py` does this automatically from
`HIT_REFS` / `HIT_USES` per style (varied by title); `--sounds-like` and `--uses` override it. **Never another artist's name** in a
title, description or tag (YouTube audit, 25 Dec 2026; this replaces the "Drake Vibes" / "For fans of" wording of 10 Dec).

### Unique design for every upload (Sello, 10 Dec 2026)
"Each video must be unique, including art work, where artist name and song are placed in the video, including text type,
color, etc." `mirage/design.py` gives every release its own design and `song_release.py build` stores it in the spec
(`"design"`) and the ledger, and passes it to video.py / video_short.py:
- layout (videos: classic, left, right, top, split, card; Shorts: classic, left, right, card), i.e. where the act's name,
  the title, the style line and the equalizer sit;
- badge for the act's name (pill, solid bar, outline box, plain text), title font (22 open-licence display fonts fetched
  from Google Fonts on GitHub), label font, colour palette (16), equalizer style (bars, mirror, thin, dots), upper or title
  case, outline stroke, title in the accent colour.
`choose()` never repeats a full design (ledger + specs) and avoids the layout, title font and palette of the last 3
releases. Frame checks still apply: everything legible, nothing over a face; if a design hides a face, crop or choose the
photo differently rather than editing the design by hand. A resumed song keeps its design when the format is the same.

### Three songs a day: one R&B, one Hip Hop, one house (superseded the same day) (Sello, 10 Dec 2026; overrides "one song a day" wherever they differ)
From 11 Dec 2026 Mirage uploads **three songs every day**: Shorts at **11:55** and **19:55**, a video at **23:55** (SAST),
all Creative Claw Mureka songs as before (`mureka_slots.json`). Each day has exactly one **R&B** (`rnb`), one **Hip Hop**
(`hiphop`) and one **house-family** song. `song_release.py next --slot <date>T<time>` decides it (`genre_group` in its
output): the three genres rotate through the three slots day by day, so each genre gets the 23:55 video every third day.
The house song follows `HOUSE_CYCLE` (every house style plus amapiano, so Dr English Amapiano and every house act still
get releases). `pending` only lists songs of the slot's genre, so a run never resumes another slot's song.
- Scheduled tasks: 07:43 → 11:55 Short, 09:37 → 19:55 Short, 16:37 → backup check of the 19:55 Short, 19:37 → 23:55 video.
  A make-up goes to the next free time of the SAME slot (11:55, 19:55 or 23:55), never within 60 minutes of another
  Mirage post.
- Budget: 90 credits a day (630 a week, plus ~8 for Short lyric timing). Sello accepted on 10 Dec 2026 that the credits
  run out around mid-March 2027; runs notify him when credits fall under **630** (one week left).
- Variety: each genre now releases daily, so use `recent_same_style` from `next` as well as `recent` to keep key, tempo,
  title words and lead sounds different from that genre's last songs.

### Amapiano, R&B and Hip Hop (Sello, 10 Dec 2026)
Three styles joined the rotation (`CYCLE` in `song_release.py`, now 27 slots, each new style once per cycle) with their own
acts in `artists.json` (added by hand, not by `build_roster.py`). Every other rule still applies: love-song themes and the
hit-writing rules, original lyrics, Mureka only, the photo tiers and rotation, nothing mentions AI.
- **Amapiano** (`amapiano`): one act only, **Dr English Amapiano**, always sung in **English** (no other language, no
  borrowed phrases). The act has no set gender: alternate a male and a female lead from one release to the next (look at
  the act's previous spec). Palette: log-drum bass (the signature bouncing, pitched log drum), jazzy piano and Rhodes chords,
  airy pads, shakers and cabasa, soft kick on 1 and 3 with off-kilter percussion, occasional sax or flute; 110-115 BPM,
  minor keys or dorian; long instrumental breaks are fine but the chorus still lands by about 0:40.
- **R&B** (`rnb`): acts named from combinations of US states and cities (Savannah Denver, Houston & Vermont …). Sung,
  intimate and smooth: Rhodes or electric piano, warm sub or 808 bass, finger snaps or rim clicks, soft trap or swung
  hi-hats, lush stacked backing vocals and ad-libs; 68-100 BPM (slow jams 68-80, midtempo 85-100), minor 7th and 9th
  chords. Voice from the act as usual (duos and vocal groups: lead + harmonies).
- **Hip Hop** (`hiphop`): acts named the same way (Oakland Minnesota, Queens Arizona …). Verses are **rapped** (clear,
  rhythmic, conversational bars that tell the theme's story; mark them `[Verse 1 - Rap]` in the lyrics), the chorus is a
  **sung** melodic hook with the title (rapper & singer acts sing it themselves; others get a sung hook in the same
  gender). Clean lyrics: no profanity, no violence, no drugs, no brand names. Palette: either boom-bap (dusty piano or soul
  chords, upright-style bass, crisp swung drums, vinyl warmth; 86-96 BPM) or melodic trap (808 bass, rolling hi-hats,
  sparse piano/guitar; 130-150 BPM half-time). Prompt opens "<theme> love song, radio-ready hip hop, rapped verses, sung
  catchy hook, chorus by 0:40" and names the rapper's voice (male/female, tone, flow).
- Labels and text: the video shows "Amapiano", "R&B" or "Hip Hop"; `describe.py` uses genre tags for them instead of the
  house tags.

### Lyrics in the description (Sello, 29 Nov 2026)
`describe.py` puts the theme and the full lyrics of a sung song into the YouTube description (found in the spec by title,
or `--spec`), adds love-song search tags ("<title> lyrics", "love song", "breakup song" … by theme), and credits every
photo. It refuses a description over 5,000 characters: shorten the mood line, never cut the lyrics.

### Lyrics on screen in Shorts (Sello, 1 Dec 2026)

Every sung Short shows the lyrics karaoke-style: the current line sits above the equalizer and each word lights up gold as it is sung. From mtr058 on, `song_release.py build --format short` refuses a sung song without timed lyrics. Before building:

1. Creative Claw `transcribe` on `source.audio_url` (ElevenLabs Scribe, about 4 credits). Then `check_job` on that job and take the "Word timestamps JSON" URL.
2. `python3 mirage/lyrics_align.py --spec mirage/songs/<id>.json --words <that URL>`. It matches the sung words to our written lines (shows the WRITTEN line, timed by the singing; repeated choruses match each time) and writes `lyric_timing` into the spec. Ad-libs that match no written line are shown as heard.
3. If it warns that under 60% of the sung lines match, the transcript is of the wrong audio: check `audio_url`, do not publish without lyrics.

The build shifts the timings by the master's cut, so nothing else is needed. Long videos keep the clean look (lyrics in the description only).

### Free clips between the photos (Sello, 31 Dec 2026)
`song_release.py build` adds **3 free video clips** by itself (`mirage/clips.py` picks them from `clips.json` by theme, format and
what earlier releases used) and writes them into the spec, so `describe.py` credits them. Nothing to search for; keep choosing the
4 photos as below. The picture now changes about every 15 seconds: each clip plays once and the photos come round again with
another camera move. **Commit the spec after the build**, because the clips are recorded there. A clip that cannot be downloaded is
left out. **The build now takes about 15 minutes: start it in the background and poll until it prints its result**, never as one
foreground command. `--clips 0` turns them off. To grow the library, add 4K Pixabay clips to `clips.json` after looking at four frames of
each: adults only, no logos, no readable text, no children anywhere in the frame.

### Photo rotation (Sello, 29 Nov 2026)
Every video and Short rotates through **4 photos** (about 15 s at a time, soft cross-fades, a different slow camera move on
each) instead of one still. `build --photo <lead> --extra-photo <2> --extra-photo <3> --extra-photo <4>`.
- Photo 1 (the lead, the opening frame): chosen by the existing tiers (bikini, then fashion, then nature). It stays an
  attractive adult woman: every top release so far had one, and the two scenery-only uploads got 18 and 57 views.
- Photos 2-4 fit the song's theme: at least one tasteful **adult couple** shot that tells the theme (laughing together,
  dancing, a hug at sunset, walking apart on a beach for a break-up; no kissing close-ups, nothing sexual), plus another
  woman / fashion shot and at most one scenery shot. Same rules for every photo: clearly adults, tasteful, no logos, text,
  watermarks or alcohol branding, never a photo already in the ledger (check page URL and id), crop and look at each
  with Read. Use `--photo-kind couple` only when the lead itself is a couple.
- Record them in the spec as `"photo": {..., "extra": [{"url", "page", "photographer", "kind", "source"}, ...]}` so the
  description credits them all. If a run cannot find three extra qualifying photos within its API budget, build with
  the ones it has (one photo is still allowed) and say so in the report.

### Pending songs, missed slots and the backup check (Sello, 10 Nov 2026)
On 9 Nov the 09:37 run built mtr035 and then its session was paused for ~20 hours; the 19:55 slot passed with nothing
posted and the song existed only in the dead workspace (it went out as a make-up Short on 10 Nov 19:55). So:
1. **Save progress as you go.** As soon as `generate_music` completes, write `songs/mtrNNN.json` with `"status": "pending"`
   (plus the source block) and commit + push it. After choosing the photo, add `"photo": {"url", "page", "photographer", "kind"}`
   to the spec and push again; after a passing build (it writes `key`/`bpm`) push again. `record` removes `status` once the
   post is in the ledger.
2. **Resume before generating.** `song_release.py next` lists `pending` (generated, never scheduled, oldest first). If it
   is non-empty, release `pending[0]`: no new generation (no credits), reuse its photo if it has one (re-crop for the
   format), rebuild, post, record. New release ids skip past pending ones.
3. **Missed-slot rule.** Check the clock and Metricool right before hosting and again right before `createScheduledPost`.
   If the run's slot is less than 20 minutes away or has passed, schedule the finished Short at the next free 19:55 SAST
   (today if still 20+ minutes away, otherwise tomorrow), never in the past and never two Mirage posts within 60 minutes;
   notify Sello that it went out as a make-up. Never leave a file on the media branch without its post.
4. **Backup check (16:37 SAST Mon/Wed/Fri/Sun).** If today's 19:55 Short is missing in Metricool and the ledger, it
   resumes a pending song, or makes the song itself if none exists, following the same steps; if it cannot finish by
   19:35 it notifies Sello.

5. **Failed songs are replaced, never retried forever (Sello, 14 Nov 2026).** "Lanterns On The River" (mtr039) failed
   the QC click check on every take from 13 to 14 Nov, and because it stayed `pending` every Short and video run resumed
   it, failed again and posted nothing (13 Nov 19:55 Short and 14 Nov 23:55 video missed). So:
   - A song gets at most **two takes** (the first generation and one regeneration with the same lyrics). If take 2 also
     fails QC (or the track is refused as too short), run
     `python3 mirage/song_release.py drop --spec mirage/songs/mtrNNN.json --reason "<what failed>"`, commit and push.
     A dropped spec keeps its id as a record and `next` never offers it again.
   - Then make an **entirely new song** for the same slot in the same run: run `next` again (it gives a new id), and write
     a new title, new lyrics and a new prompt, with a different key and tempo and a different lead sound from the dropped
     one (a click is often a hard percussive or plucked transient, so lean on pads, keys and smoother leads for the new
     take). It still gets the normal two takes.
   - A resumed pending song counts its earlier takes: if its spec already says it was regenerated (commit message or
     `source.regenerated`), resume means one build attempt only; if that fails, drop it and make a new song.
   - At most **one** new song per run after a drop (so no more than 4 generations, 120 credits, in a run). If the new song
     also fails twice, drop it too, leave the slot empty and notify Sello with both titles and the QC messages.
   - Never weaken QC, never post a song that failed it, and never hand-write a fallback.
   - Notify Sello (one PushNotification) whenever a song is dropped, so a run of bad takes is visible early.

## Schedule
- **Since 11 Dec 2026: ONE song a day** (house -> R&B/pop -> amapiano -> hip hop, alternating Short 19:55 / video 23:55;
  see "One song a day" above). Briefly planned the same day:
- three Creative Claw songs a day (Shorts 11:55 and 19:55, video 23:55; one R&B, one Hip Hop, one
  house-family song each day). See "Three songs a day" above. The one-a-day schedule below is history.
- **Since 2 Nov 2026: one Creative Claw song a day** (see "Creative Claw only" above): Shorts Mon/Wed/Fri/Sun 19:55, videos
  Tue/Thu/Sat 23:55. The 09:37 task makes the 19:55 Shorts (Mon/Wed/Fri/Sun), the 19:37 task the 23:55 videos (Tue/Thu/Sat).
  The four-a-day schedule below is history.
- **Four uploads a day (Sello, 26 Oct 2026): 2 videos + 2 Shorts (SAST):** 23:55 **video**, 07:55 Short, 11:55 **video**,
  19:55 Short. (23-26 Oct it was six a day, adding 03:55 and 15:55 Shorts.) Every upload is a different song.
- Two scheduled tasks share the day: 19:37 → 23:55 video + 07:55 Short (next day); 09:37 → 11:55 video + 19:55 Short.
- The old-engine posts mtr009 (26 Oct 23:55) and mtr010 (27 Oct 03:55) were replaced before publishing by mtr014/mtr015.

## Photo (Sello, 23 Oct), in this order of preference
1. **Bikini:** one or more attractive adult women in bikinis/swimsuits, any setting (beach, pool, boat, island, coastline…).
2. **Fashion models** (only when no unused qualifying bikini photo can be found): adult fashion models, any outfit, any setting.
3. **Nature** (only when neither can be found): tropical/nature scenery, no person in focus.
Tasteful throughout: clearly adults, face visible, natural or glamour poses, no nudity or see-through clothing, no close-up
body crops, no rear/thong-focused shots, no logos, text, watermarks or alcohol branding. Free Unsplash License only (never
Unsplash+ / premium_photo), never reused (`ledger.json`). Landscape for the video (pre-crop to 16:9 if the centre crop would
cut the head), portrait for the Short. **The photo credit is in the description only — never on the video.**
For a video, the face must sit between the brand pill (top ~20% of the frame, and the slow zoom grows 12%) and the
equalizer/title (below ~62%): when the subject's head is near the top of a landscape photo with plain sky above, run
`python3 mirage/reframe.py photo.jpg photo_169.jpg --extend-top 130..200` and preview before building.
Unsplash photo pages are read with WebFetch from search-result URLs; images download from images.unsplash.com.

## Text
Title `<Title> - <Act> | <Genre> Instrumental` (Shorts add ` #shorts`); description and tags from `describe.py --artist`:
`🎧 <Act> - <Title> (<Genre> Instrumental)`, a one-line mood/instrument hook, subscribe + like call, track/artist/label/genre/
key/BPM lines, photo credit + page URL, a "<genre> for …" keyword line and hashtags. Nothing mentions AI. YouTube: category
MUSIC, madeForKids false, isAiGeneratedContent false (Sello's standing preference).
Set `"shortener": true` in every Metricool post, so the long photo links show as short ones (Sello, 24 Dec 2026; proven on
Beautiful Ladies Only the same day). It changes only the links.
Media is hosted temporarily on the repo's `media` branch (`mtrNNN.mp4`) and removed once Metricool has copied it.

## Files
- `song_release.py` — `next` / `check --spec` / `build --spec --format video|short ...` / `record --spec ...`.
- `songs/` — every hand-written song spec (the uniqueness catalogue).
- `loopkit/` — `song.py` (lint + performance), `drumkit.py` (909/808 + hand percussion), `arrange.py` (arrangement, mix,
  master), `parts.py` (shared note renderer); `song_lido.py` / `song_sunbird.py` are the first hand-written drafts.
- `artists.json` — the 1000-act roster (`roster/build_roster.py` built it). `video.py` / `video_short.py` (`--artist`), `describe.py` (`--artist`).
- `ledger.json` — every release (format, slot, title, act, style, key, tempo, photo, Metricool uuid, ears).
- Legacy (before 26 Oct): `make_release.py` + djvelvetgrey engine v4 studio mode, `catalog.json`, `taste/` research.

### American Hip Hop and R&B channel (Sello, 11 Dec 2026)
Every Mirage `hiphop` and `rnb` (R&B/pop) release also goes to the separate YouTube channel **American Hip Hop and R&B**
(@AmericanHipHopAndRandB), never through Metricool. Mirage runs do nothing extra: `.github/workflows/hiphoprnb-build.yml`
(02:23 and 20:23 SAST) reads `mirage/ledger.json`, rebuilds each new Hip Hop / R&B release with `mirage/hiphoprnb.py`
(its own design, starting on a different photo, and its own title and description, never Mirage's wording or a title
used before on the channel) and stages it on the media branch under `hiphoprnb/<DATE>/`; the hourly
`skincare-upload.yml` publishes it with the YouTube Data API (channel key HIPHOPRNB, sign-in via
`skincare-daily/yt_auth.py`). Only Hip Hop and R&B/pop: house, disco and amapiano never go to this channel.
