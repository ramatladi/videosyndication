# YouTube video standard (binding, Sello 11 Dec 2026)

Applies to every channel produced from this repo **except** Beautiful Ladies Only, Mirage Tropical Records,
Wise Words / Marco Reyes and Best United States Cartoons. It overrides any older rule in a channel's GUIDE.md or
DAILY_TASK.md that conflicts (resolution, captions, cadence, on-screen text).

On 11 Dec 2026 every in-scope channel was emptied to start from scratch. Nothing in the old format may be
published again; earlier staged items in the old format must never be uploaded.

## Cadence
- Per channel per day: **2 Shorts + 1 regular video**.
- **Exception, the six skincare channels (Sello, 12 Dec 2026): 1 Short + 1 regular video per channel per day**
  (6 items a day in all). This overrides every other skincare count, including any count in the scheduled task's
  own prompt (e.g. "36 items" or "4 Shorts + 2 videos"). Stage only these two slots per channel; extra items are
  never staged.
- Shorts at most **2 min 59 s**; regular videos at most **5 min**.

## Channel-specific (Sello, 12 Dec 2026)
- **American Hip Hop & R&B (music):** no narrator; the **only text on screen is the song's lyrics** (current line,
  sung words gold) plus the channel's official logo. Built by `mirage/hiphoprnb_4k.py`, 4K, 1 video + 2 Shorts a day.
- **Best Earthly Memes (cartoon comedy):** narrator only; the characters do not speak lines and nothing is written
  on screen.
- **Global Newsflix:** every edition is narrated in English, including the non-English editions.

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
The old publishers (`skincare-upload.yml`, `acne-upload.yml`, `hiphoprnb-build.yml`) were **disabled** on
11 Dec 2026 and the queued Acne Medicine jobs were **held**, so no old-format item goes out. They stay disabled
until Sello (or a session he is working in) has looked at a channel's first 4K batch and switches its publisher
back on. Scheduled runs never re-enable a publisher themselves: they stage the 4K batch, report it as
"staged, waiting for the publisher to be re-enabled", and never stage or upload an old-format item.
