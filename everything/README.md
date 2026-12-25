# Everything You Want cloud publishing

**Music videos only (Sello, 25 Dec 2026).** This is the channel's one niche. The viral series below has ended: `intake.py` refuses a viral booking and
`viral_stage.py` refuses a new viral transfer. Do not start, stage or book one, here or directly in Metricool. Existing posts stay as they are, and
`retire` still cleans up an earlier transfer. To bring the series back, set `SERIES_OPEN` in `everything/intake.py`.

Two scheduled tasks run in Africa/Johannesburg. They choose and verify the content, read the planner, submit approved edits and reconcile delivery. GitHub-hosted Linux runners handle the YouTube bytes. Metricool fetches the social edits directly from their temporary URLs. No desktop uploader is involved.

| Series | Start | YouTube | Metricool brand 7321327 |
| --- | --- | --- | --- |
| Music | 02:30 | Full at 12:00 and Short at 18:00 | Instagram and TikTok at the same times |
| Viral (ended 25 Dec 2026) | 10:00 | Separate full video and Short at nonconflicting times | Instagram, TikTok and Facebook |

Before any write verify Instagram `everythingyouwantglobal`, TikTok `everythingyouwant_tv` and, for viral only, Facebook page `100728725356141`. Exclude YouTube from this Metricool brand. Only channel `UCbAutdaZ5GSTxrA8i8-ayTA` with handle `@EverythingYouWantGlobal` is accepted for YouTube. Keep Mirage and other channels unchanged.

## Before every run

1. Check both series' receipts, the current and next planner days, `everything/bookings.json` and recent GitHub jobs. Preserve all bookings for MTR067, MTR071 and MTR073. Do not post to expired slots. Do not repeat an uncertain transfer.
2. Run [channel verification](https://github.com/ramatladi/videosyndication/actions/workflows/eyw-channel.yml) on main, or commit a fresh nonce in `everything/check.json`. The workflow reads the current dedicated registration or the shared app with an Everything-specific grant. Require fresh Google confirmation before booking YouTube. If missing, use [one-time cloud setup](CONNECT.md). Finish reachable social bookings and preserve the pending assets.
3. Wait for any in-flight delivery. To check actual YouTube status without uploading, run [YouTube delivery](https://github.com/ramatladi/videosyndication/actions/workflows/eyw-publish.yml) manually on main or commit `{"action":"inspect","nonce":"unique-value"}` to `everything/request.json`. Manual dispatch is read-only. An action of `check` runs only offline checks. A change to the code, a booking or a render plan does not post a video.
4. Commit only to the latest main using its expected parent SHA. Recheck the affected files after any concurrent edit. Validate each workflow by the exact commit and conclusion. Never put tokens, authorization codes, client JSON, private links or raw camera files into this public repository.

## Music

Use [the approved film workflow](../mirage/films/README.md) for staging and social delivery. Confirm its prerelease has the five reviewed assets and belongs to the approved date and tag. Use the queue JSON file's exact SHA-256, including its final newline. Replace all example values in the following request. The placeholder is deliberately invalid.

```json
{
  "action": "schedule", "channel": "UCbAutdaZ5GSTxrA8i8-ayTA",
  "series": "music", "day": "YYYY-MM-DD", "id": "mtrNNN",
  "tag": "mirage-mtrNNN-<16 lowercase hex digits>",
  "plan_sha256": "<64 lowercase hex digits>",
  "formats": ["full", "short"], "approved": true, "qa_passed": true, "rights_checked": true
}
```

The approved plan supplies both titles, descriptions, tags and durations. The uploader adds the generated music credit, uses Music category 10, sets general audience and enables the native AI disclosure. Masters come from the GitHub Actions release, with full-length artwork supplied separately. Send the social versions to the verified profiles with the native AI fields enabled. Preserve the soundtrack.

## Viral media

Use the reviewed real-person footage and original edit for this series. If the exact approved masters are already available as static Metricool planner MP4s belonging to brand 7321327, use the corresponding `url` in each format object instead of a release tag. Never use a vertical copy for the landscape upload.

For a new transfer, place only the reviewed cloud render recipe, its source checksums, rights manifest and credits under `everything/viral/viral-<slug>/`. Its `render.py` receives an empty export directory as its only argument and runs on Ubuntu with Python 3, Pillow, FFmpeg and DejaVu fonts. Retrieve licensed inputs over HTTPS and verify their hashes. Review the exact recipe, footage and both edits before approval. Export four H.264/AAC MP4s. The full YouTube video is 1920 by 1080, 60 to 180 seconds. Its Short is 1080 by 1920, 15 to 60 seconds. Export separate vertical social versions of each with the same durations.

Commit the following approved request to `everything/viral-transfer.json`. Replace each placeholder and set actual durations. Generate a new tag suffix with `secrets.token_hex(8)`.

```json
{
  "action": "stage", "day": "YYYY-MM-DD", "id": "viral-<slug>",
  "tag": "eyw-viral-<slug>-<16 lowercase hex digits>",
  "renderer_sha256": "<reviewed render.py SHA-256>", "full_duration": 94.0, "short_duration": 32.0,
  "approved": true, "qa_passed": true, "rights_checked": true
}
```

Check the [viral transfer job](https://github.com/ramatladi/videosyndication/actions/workflows/eyw-viral.yml), which runs the renderer separately from publishing credentials. Confirm all four hashes, dimensions, durations, audio and playback. Review the final files again before booking. The temporary prerelease is public. Use only material cleared for release. Use `social-full.mp4` and `social-short.mp4` as direct URLs with Metricool auto-publish and external media copying enabled. Verify that the three social profiles have the right media. Use `full.mp4` and `short.mp4` for YouTube. Set explicit, accurate disclosure decisions and a start time at least 20 minutes ahead, avoiding all existing slots.

```json
{
  "action": "schedule", "channel": "UCbAutdaZ5GSTxrA8i8-ayTA",
  "series": "viral", "day": "YYYY-MM-DD", "id": "viral-<slug>",
  "tag": "eyw-viral-<slug>-<16 lowercase hex digits>",
  "formats": ["full", "short"], "approved": true, "qa_passed": true, "rights_checked": true,
  "full": {"at":"YYYY-MM-DDT14:00:00+02:00","duration":94.0,"sha256":"<full digest>",
    "title":"<approved title>","description":"<credits>","tags":[],"synthetic":false},
  "short": {"at":"YYYY-MM-DDT20:00:00+02:00","duration":32.0,"sha256":"<short digest>",
    "title":"<different title>","description":"<credits>","tags":[],"synthetic":false}
}
```

## Delivery and recovery

Commit the completed schedule request to `everything/request.json`. Use only the missing formats. The GitHub job reads and validates the request, refreshes Google access, verifies ownership and the uploads playlist, checks recent uploads, compares schedule times and reserves each format in `everything/bookings.json` before starting its single resumable transfer. Calendar slots use local time with the UTC offset. A new request must be within three days of publication.

Inspect the resulting journal and provider status. A reserved entry without a video ID needs reconciliation against the authenticated channel before any retry. A received ID always takes precedence over retrying. A processing status requires another read. The native disclosure comes from the insert response. If the receipt says `verify-disclosure`, review that ID and preserve it. Never upload a second copy to fix a thumbnail, a missing verification or a timeout. Confirm public visibility after the release time. Keep external receipts with exact dates, statuses and links. Record partial results outside the final receipt directories until the full set is verified.

For music, use the six-entry receipt and retirement process in the film guide. For viral, save `everything/viral-receipts/YYYY-MM-DD.json` with `day`, `id`, `tag`, `channel`, `brand`, `instagram`, `tiktok`, `facebook` and the two format objects. Each format has four network records. Include verified `copied` and `verified` booleans, the actual `status`, schedule and the YouTube `video` ID or Metricool `post` ID. Once all eight deliveries are verified and independent of the transfer, change only the matching viral transfer action to `retire`. Verify deletion of that temporary tag and release. Never delete a platform post during cleanup.

[YouTube resumable transfers](https://developers.google.com/youtube/v3/guides/using_resumable_upload_protocol) · [YouTube video status fields](https://developers.google.com/youtube/v3/docs/videos#status)
