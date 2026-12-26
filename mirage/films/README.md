# Everything You Want music videos

The music series moved to Everything You Want on 14 December 2026. The songs come from the Mirage Tropical Records catalogue. The daily task starts at 02:30 South African time. Schedule one full film for 12:00 and one separately edited Short for 18:00 on each service. Each day has two edits and six destinations to verify.

| Service | Account | Delivery |
| --- | --- | --- |
| Instagram | @everythingyouwantglobal | Metricool brand 7321327, both edits published as Reels |
| TikTok | @everythingyouwant_tv | Metricool brand 7321327, two public videos |
| YouTube | @EverythingYouWantGlobal | Verify exact channel ID `UCbAutdaZ5GSTxrA8i8-ayTA` before any submission |

Read the brand settings each time. Brand 7321327 had YouTube channel `UCog0c7ed2gre4xO1nzibhoA` (Beautiful Ladies Only) when the series moved. Do not send music videos there. Use [the Everything You Want GitHub uploader](../../everything/README.md) for all YouTube transfers. Leave existing connections in place. Work entirely in the cloud. Mirage brand 7593699 and channel `UCnp_vLPmcwZu6NNAWSsOKmg` are read-only sources for this series. Leave unrelated posts, schedules and accounts alone.

Check each destination separately against `everything-receipts/`, historical `metricool-receipts/`, the planner, `everything/bookings.json` at the repository root and YouTube API records. A previous upload of a track as a lyric video is distinct from its official dance edit. Treat MTR071 and MTR073 as already handled. A missing receipt after a timeout requires checking the provider before retrying. When a partial result exists, submit only the missing post to the missing platform. Never submit a second copy of a published, scheduled or processing upload.

## Never upload a master: GitHub renders it

An approved plan is all a delivery needs. The `stage` request below makes `.github/workflows/mirage-films.yml` download the licensed clips, render
both masters and host them. On 24 December the film was approved but never delivered, because the run looked for a way to move its own finished
files to GitHub and found none. There is none and none is needed: commit the plan and the stage request.

If the footage host is blocked where you work, use the draft step instead of stopping. Find clips on pexels.com in a browser, then commit
`mirage/films/draft-request.json` to main. Nothing it does can publish.

- `{"action":"footage","day":"YYYY-MM-DD","id":"mtrNNN","clips":["https://www.pexels.com/video/...-<id>/", ...]}` (6 to 24 clips) returns
  `facts.json` with each clip's address, SHA-256, size and duration, the song's hash, tempo, beats and loudness, and a contact sheet per clip.
- `{"action":"preview","day":"YYYY-MM-DD","id":"mtrNNN"}` renders the dated plan, approved or not, runs `verify.py`, and returns one frame per
  shot of both edits, the thumbnail and the result. Review these, repair the plan and ask again until it passes.

Results: `https://raw.githubusercontent.com/ramatladi/videosyndication/media/eyw-drafts/<day>/<action>/`. `.github/workflows/eyw-watch.yml` fails at
20:07 South African time when the next day has no booking, and names the step that stopped. A missed day stays missed.

## Make each film

1. Select an unused released track with a verifiable original release on Mirage Tropical Records. Check both previous releases and upcoming posts for conflicts. Look up the master in `mirage/ledger.json`. Read the matching song file, listen to the recording and measure the beat and phrasing. `plans.json` contains six initial treatments for inspiration. These are not publishing approvals.
2. Write an original narrative for that particular song. Document the first hook, an emotional change, a grounded dance sequence and the resolution. Source permitted live action and review the actual footage. Maintain cast continuity across story scenes. Avoid suggesting any stock actor is the recording artist. Keep credits and source hashes.
3. Write a draft in the cloud workspace under `mirage/films/queue/YYYY-MM-DD.json` using the first release as the schema. The filename and date field are local publication dates. Use a fresh visual theme for each song. Specify the master in seconds, original public video ID, and separate metadata and edit lists. Each cut has an absolute audio start and duration. Each shot uses a relative cut time `at`, clip ID, source in-point `src`, playback rate, colour grade and kind. `dance` identifies a moving performance. Centre coordinates x and y use fractions of the picture. Optional zoom, titles and thumbnail frame are independent choices. The colour presets are night, blue, title, gold, past, pop, mono and neutral. Only use the clock overlay where 02:10 has a story meaning. Keep new shot lists and title designs distinctive. Set approved to false during review.
4. On Ubuntu install ffmpeg, python3-pil, fonts-dejavu-core and fonts-dejavu-extra. From the repository root run the tests and render. Substitute the new date in the example.

```sh
python3 -m unittest discover -s mirage/films -p 'test_*.py'
python3 mirage/films/render.py mirage/films/queue/2026-12-15.json export
python3 mirage/films/verify.py mirage/films/queue/2026-12-15.json export
```

5. Watch both versions, examine shot boundaries and the thumbnail, and obtain an independent editorial review. Repair cuts that clip movements, obscure faces, show personal data, imply incorrect lip sync or cut off lyrics. Re-run both checks. Only after review, mark the dated plan approved and run verification again. Commit the approved plan to main. Keep downloads, export files, temporary frames and local sign-in material out of Git.

## Prepare the transfer

1. Check for an existing upload, a partially completed pair or a transfer still awaiting confirmation. Reuse an existing valid transfer when recovering a run. Resolve any uncertain result against the planner before retrying.
2. Create a unique tag with `mirage-`, the release ID, a hyphen and 16 lowercase hex digits from `secrets.token_hex(8)`. In `mirage/films/metricool-request.json` set `action` to `stage`, `id` to the release ID, `day` to the approved local date (YYYY-MM-DD) and `tag` to that new value. Commit this request and the reviewed queue entry on main. This triggers `.github/workflows/mirage-films.yml`. A change to the plan alone cannot publish a video.
3. Check the run against the actual commit. It verifies the catalogue and approval, renders and tests both cuts, validates the source and file hashes and stages just the approved masters, social copies and JPEG in a temporary public prerelease. Confirm the asset names, sizes and direct download checks in the run log before using the URLs. Never include credentials, source rushes or unreviewed material in a transfer.

## Deliver the reviewed pair

1. Check that the workflow completed and the correct five direct assets are available. The YouTube masters are `full.mp4` and `short.mp4`. The full video artwork is `thumb.jpg`. The two files named `social-full.mp4` and `social-short.mp4` preserve the H.264 video while encoding stereo AAC audio for Instagram. The script decodes each complete copy and checks runtime, frame count, channel count, sample rate and the 128 kbps audio ceiling.
2. Schedule the social versions with Metricool. Use a distinct entry for each format and select only Instagram and TikTok on brand 7321327 after verifying the exact account names. Use the appropriate social MP4 as the sole item in `media`. Set `saveExternalMediaFiles` and `autoPublish` true, `draft` and `shortener` false. Set the time with the Johannesburg UTC offset in the request and a local time with `Africa/Johannesburg` in the publication date object. Use the approved credits and concise, accurate captions. Disable automatic music substitution.
3. For the generated music, set Instagram `type` to `REEL`, `showReelOnFeed`, `autoPublish` and `isAiGenerated` true. Set TikTok `privacyOption` to `PUBLIC_TO_EVERYONE`, `isAigc` true and `autoAddMusic` false. Read back the native disclosures, hosted files, provider list, privacy and time. Leave Facebook excluded.
4. Use the [GitHub YouTube delivery procedure](../../everything/README.md) for the original approved masters. Verify the channel in Actions and submit only missing future slots. The music request pins the approved plan and its staging tag. The runner checks the media, sets the Music category and generated content disclosure, and records each YouTube ID separately. A thumbnail issue alone never warrants a re-upload.
5. Check the exact video and post IDs before recovering a partial or interrupted transfer. Keep partial progress in the cloud journal or a separate pending record outside the final receipt directories. A pending Google registration blocks YouTube only. Continue with the verified social networks.

## Keep a record and retire temporary files

Save the receipt in `everything-receipts/YYYY-MM-DD.json`. Include the release ID in `id`, the date, staging tag, Metricool brand 7321327, channel ID, Instagram and TikTok handles without the leading @. Both `full` and `short` must have separate `youtube`, `instagram` and `tiktok` records with `scheduled` in local ISO format with offset, actual `status`, and verified booleans `copied` and `disclosed`. Use the numeric Metricool post ID for `post`, and for YouTube provide the exact `video` ID and `youtube_verified`. Record public links as they become available. Where both social platforms share a booking, keep both provider states under that booking. Check for a partial result before attempting a new transfer.

Only after all six are accounted for and media no longer depends on the temporary URL, commit the receipt and set the matching transfer action to `retire`. Check successful removal of the temporary release and tag. A partial failure keeps the transfer available for recovery. Never remove a YouTube upload or social post during cleanup.
