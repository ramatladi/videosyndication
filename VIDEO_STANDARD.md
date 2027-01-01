# YouTube video standard (binding, Sello 11 Dec 2026)

Applies to every channel produced from this repo **except** Beautiful Ladies Only, Mirage Tropical Records,
Wise Words / Marco Reyes and Best United States Cartoons. It overrides any older rule in a channel's GUIDE.md or
DAILY_TASK.md that conflicts (resolution, captions, cadence, on-screen text).

On 11 Dec 2026 every in-scope channel was emptied to start from scratch. Nothing in the old format may be
published again; earlier staged items in the old format must never be uploaded.

## Cadence
- Per channel per day: **2 Shorts + 1 regular video**.
- **Exception, the six skincare channels (Sello, 12 Dec 2026): 1 Short + 1 regular video per channel per day**
  (12 items across all six channels each day). This overrides every other skincare count, including any count in the scheduled task's
  own prompt (e.g. "36 items" or "4 Shorts + 2 videos"). Stage only these two slots per channel; extra items are
  never staged.
- **Exception, the 21 Global Newsflix news editions (Sello, 16 Dec 2026): 1 Short + 1 regular video per edition per
  day**, each covering several stories and long enough to fill most of its limit. Built by `scripts/v3/news.py` in
  `daily-brand-videos`, once a day. The brand channels keep 2 Shorts + 1 video.
- **Exception, brand channels (Sello, 25 Dec 2026): up to 2 Shorts + 1 video, and only when the title answers a search people really
  type** (`daily-brand-videos/scripts/brand_video/demand.py` checks it). An empty brand slot is then correct, not a fault: never fill it.
- **Only Nerds (Sello, 25 Dec 2026):** every Saturday the regular video is one deep video of **8–10 minutes** (`"format": "deep"`).
- Shorts at most **2 min 59 s**; regular videos at most **5 min** (the Only Nerds Saturday video: 10 min).

## Channel-specific (Sello, 12 Dec 2026)
- **American Hip Hop & R&B (music):** no narrator; the **only text on screen is the song's lyrics** (current line,
  sung words gold) plus the channel's official logo. Built by `mirage/hiphoprnb_4k.py`, 4K, 1 video + 2 Shorts a day.
- **Best Earthly Memes (cartoon comedy):** narrator only; the characters do not speak lines and nothing is written
  on screen.
- **Veritas Recruitment Agency (Sello, 13 Dec 2026):** shows the job's **key content on screen**: employer's
  official logo, role, city, pay, and each scene's short points (`scenes[].bullets`), animated in as the narrator
  reaches them, with the pay counted up. These are short facts, never the narration word for word (no captions,
  no subtitles, no caption files). Every upload must look and sound different: `veritas/render4k.py` picks the
  palette, animated background, layout, card style, motion, fonts and music per job (see its header).
- **Global Newsflix:** every edition is narrated in English, including the non-English editions.

## Captions (Sello, 25 Dec 2026: "make captions, except where destructive")
Captions are the narrator's own words, a few at a time, drawn on the picture where nothing is hidden. This overrides "no text on
screen" below for the channels that have them. No caption files are uploaded: each costs 400 quota units.

| Channels | Captions |
| --- | --- |
| Global Newsflix (21), MutualChapter article photos | Yes, low in the frame |
| Six skincare channels, Shorts | Yes, in the free strip between the wordmark and the picture (`skincare-launch/feature.py`) |
| Friendly College, Best United States Cartoons | Yes, they already had their own |
| Six skincare channels, landscape videos; Acne Medicine | No: the product and its label fill the frame |
| Website recordings, game screenshots, product shelves | No: they would cover the page |
| Only Nerds | No: they would cover or shrink the diagrams and their labels |
| Veritas | No: the key job facts are already on screen |
| Marco Reyes, Best Earthly Memes, Beautiful Ladies Only, music channels | No: Sello's own rules for them |

## Picture
- **4K only.** Shorts 2160x3840 (9:16); videos 3840x2160 (16:9). Render natively at 4K (no 1080p upscale of
  text-heavy frames); H.264 High, yuv420p, 25-30 fps, AAC 48 kHz.
- **Fits every device, nothing overlaps.** Keep the logo and any important subject inside the safe area: Shorts
  clear of the top ~8% (status bar/search) and the right ~15% and bottom ~20% (Shorts buttons and caption);
  videos clear of the bottom ~12% (player controls). Never put two elements on top of each other.
- **The channel's official logo or wordmark** (the one on its website / YouTube avatar) opens and closes each item,
  plus a small corner mark during the item. Never an improvised logo.
- Photos and packshots are shown whole and sharp: if their shape differs from the frame, fit them over a soft,
  darkened blur of themselves rather than cropping people or products.

## Several pictures, and free videos where they fit (Sello, 31 Dec 2026; every channel, including the ones this standard leaves out)
- A video or Short that uses pictures shows **several different ones**. One picture never fills a whole item, and none stays on
  screen longer than about 20 seconds. This overrides any fixed photo count in a scheduled task's own prompt.
- **Free video clips** go in between where they fit the subject: Pixabay or Pexels, free licence, 4K for the 4K channels, adults
  only, no logos or readable text, never AI-made. Look at four frames across the whole clip before using one, and credit it in
  the description like a photo. Portrait clips for Shorts, landscape clips for videos.
- A clip is decoration, not evidence: never show one as if it were the product, the job, the country or the event being described.
- **Not for:** Global Newsflix (only images from the story's own source), website recordings, the drawn and animated channels
  (Only Nerds, Best United States Cartoons, Best Earthly Memes, Did you know), Veritas, Covalenta, and Marco Reyes.

| Channel | How it works |
| --- | --- |
| Mirage Tropical Records, American Hip Hop & R&B | The build adds 3 reviewed clips from `mirage/clips.json` by itself |
| Glacier Models, MutualChapter | `daily-brand-videos` adds reviewed photos and clips by itself |
| Acne Medicine | `clip-…` entries in `acnemedicine/photos/pool.json` |
| Beautiful Ladies Only | `pixabay-video` entries in its ledger |
| Six skincare channels | Store images only; `sk.py plan` picks products with enough of them |
| Everything You Want | Already real footage |

## Pronunciation (Sello, 1 Jan 2027: everything said the way it is said in real life)
- Every narrator speaks through the `speech` folder (`from speech import Kokoro`, never `from kokoro_onnx import Kokoro`). It reads
  years, numbers, money, scores, dates, times, units, abbreviations and acronyms as people say them, and uses the voice's own
  dictionary, a reviewed list of names and foreign words (`speech/words.txt`) and the sound rules of other languages.
- **Write scripts normally**: "2026", "$1.5bn", "WHO", "São Paulo", "Mbeki". No made-up spellings ("Covah-lenta", "A P I"): they
  end up in descriptions and captions. Scripts that spell numbers out in words still work.
- Before rendering, run `python3 -m speech "<line>"` on any line with a name, foreign word, acronym or figure that is new to the
  channel. It prints the words and the sounds. If one is wrong, look up how it is really said (broadcaster, dictionary or the
  organisation itself), add one line to `speech/words.txt`, run `python3 -m unittest speech.test_speech`, and commit it with the video.
- The same folder lives in `daily-brand-videos/scripts/speech`. A change here is copied there.

## Sound and text
- **Narrator only.** A natural human voice tells the story.
- **No text on screen** that transcribes or repeats the narration: no captions, no karaoke, no subtitles, no
  title cards, no bullet points, no price chips, no credits on screen. **No closed-caption files** are uploaded.
  Product names, sources, prices, links and photo credits go in the **description**.
- Text that is genuinely part of the subject (a product's own label in its packshot, a site's own page in a capture)
  is fine.

## Quality gate (blocking, before staging)
1. `ffprobe`: exact 4K size for the format, length within the limit, audio present.
2. Frames at 10%, 50% and 90% (and the first and last second), viewed with Read at phone size and desktop size:
   logo correct and inside the safe area, no narration text, nothing cut off or overlapping, subject whole.
3. Anything that fails is fixed and rebuilt; never staged.

## Publishing hand-off
Sello (12 Dec 2026) asked for the publishers to run again without waiting for his review. They do so behind an
upload-time guard: `standard_guard.py` probes every file just before upload, and anything that is not 4K in the
right orientation, runs over its limit or has no audio is marked `WITHDRAWN_OLD_FORMAT` and never uploaded.
Caption files are never uploaded. The five old-format Acne Medicine jobs held in the Cloudflare worker on
11 Dec 2026 stay held.
