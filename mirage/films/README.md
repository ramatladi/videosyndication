# Everything You Want music videos

The music series moved to Everything You Want on 14 December 2026. The songs come from the Mirage Tropical Records catalogue. The daily task starts at 02:30 South African time. Schedule one full film for 12:00 and one separately edited Short for 18:00 on each service. Each day has two edits and six destinations to verify.

| Service | Account | Delivery |
| --- | --- | --- |
| Instagram | @everythingyouwantglobal | Metricool brand 7321327, both edits published as Reels |
| TikTok | @everythingyouwant_tv | Metricool brand 7321327, two public videos |
| YouTube | @EverythingYouWantGlobal | Verify exact channel ID `UCbAutdaZ5GSTxrA8i8-ayTA` before any submission |

Read the brand settings each time. Brand 7321327 had YouTube channel `UCog0c7ed2gre4xO1nzibhoA` (Beautiful Ladies Only) when the series moved. Do not send music videos there. Use the YouTube provider through Metricool only when the actual selected channel matches the destination. Otherwise use the signed-in YouTube Studio account for the exact target channel. A switch between existing authorized Brand Accounts may be necessary. Leave all existing connections in place. Mirage brand 7593699 and channel `UCnp_vLPmcwZu6NNAWSsOKmg` are read-only sources for this series. Leave unrelated posts, schedules and accounts alone.

Check each destination separately against `everything-receipts/`, historical `metricool-receipts/`, the planner and YouTube Studio. A previous upload of a track as a lyric video is distinct from its official dance edit. Treat MTR071 and MTR073 as already handled. A missing receipt after a timeout requires checking the provider before retrying. When a partial result exists, submit only the missing post to the missing platform. Never submit a second copy of a published, scheduled or processing upload.

## Make each film

1. Select an unused released track with a verifiable original release on Mirage Tropical Records. Check both previous releases and upcoming posts for conflicts. Look up the master in `mirage/ledger.json`. Read the matching song file, listen to the recording and measure the beat and phrasing. `plans.json` contains six initial treatments for inspiration. These are not publishing approvals.
2. Write an original narrative for that particular song. Document the first hook, an emotional change, a grounded dance sequence and the resolution. Source permitted live action and review the actual footage. Maintain cast continuity across story scenes. Avoid suggesting any stock actor is the recording artist. Keep credits and source hashes.
3. Write a local draft under `mirage/films/queue/YYYY-MM-DD.json` using the first release as the schema. The filename and date field are local publication dates. Use a fresh visual theme for each song. Specify the master in seconds, original public video ID, and separate metadata and edit lists. Each cut has an absolute audio start and duration. Each shot uses a relative cut time `at`, clip ID, source in-point `src`, playback rate, colour grade and kind. `dance` identifies a moving performance. Centre coordinates x and y use fractions of the picture. Optional zoom, titles and thumbnail frame are independent choices. The colour presets are night, blue, title, gold, past, pop, mono and neutral. Only use the clock overlay where 02:10 has a story meaning. Keep new shot lists and title designs distinctive. Set approved to false during review.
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
4. Check the correct YouTube channel and search for any prior copy before uploading. Use the original master, suitable music tags, accurate descriptions with full links, Music category, general audience, and AI use set to Yes for generated music. Check for publication restrictions. If available use the full video's approved thumbnail. Set the future release time in the correct time zone and record both video IDs. Never treat a Studio draft as a scheduled post.
5. If a platform reports an error, inspect its actual post first. Keep the successes, diagnose any failed provider and retry only after confirming it did not publish. Where YouTube reports only a thumbnail error, check the real video ID, title, channel and visibility. Do not resubmit a live video.

### YouTube transfer recovery

When a full master times out during transfer, first check Studio for the video or an unfinished upload. Keep existing bookings and transfers. If no upload reached Studio, the same approved release can supply an additional smaller file. With the original day, release ID and tag unchanged, change the transfer request action to `compact`. This requires the existing five-file release, its matching approved plan and a successful original run. Check the new run for `studio-full.mp4`, a full 1080p version with identical audio. The job compares frame count, runtime, frame rate, audio hashes and structural similarity against the approved master. Reuse a verified copy if one already exists.

Use a direct approved transfer when available. When the signed-in Studio session needs a file from Metricool, use only this brand and the same reviewed media. A temporary working draft must have draft enabled and automatic publishing disabled. Check that it is private, record its ID and remove only that new draft once transfer succeeds. Never replace a live post, rebook an existing slot, transfer files to unrelated storage accounts or change the YouTube connection. Verify Studio’s scheduling confirmation, channel ID and the actual publication time. If the channel cannot be reached, preserve the source and report the missing booking separately.

In Metricool, confirm the correct planner entry and its attached media. If the viewer's Download button gives no usable file path, use the video embedded in the planner preview. Match its URL to the media returned for that exact entry and check the decoded duration and dimensions. Use the browser's supported media download on that verified video element and wait for the complete path before using Studio's file chooser. Check the Studio filename and duration, native disclosure, audience, Music category and time zone. Leave unrelated bookings intact.

## Keep a record and retire temporary files

Save the receipt in `everything-receipts/YYYY-MM-DD.json`. Include the release ID in `id`, the date, staging tag, Metricool brand 7321327, channel ID, Instagram and TikTok handles without the leading @. Both `full` and `short` must have separate `youtube`, `instagram` and `tiktok` records with `scheduled` in local ISO format with offset, actual `status`, and verified booleans `copied` and `disclosed`. Use the numeric Metricool post ID for `post`, and for YouTube provide the exact `video` ID and `youtube_verified`. Record public links as they become available. Where both social platforms share a booking, keep both provider states under that booking. Check for a partial result before attempting a new transfer.

Only after all six are accounted for and media no longer depends on the temporary URL, commit the receipt and set the matching transfer action to `retire`. Check successful removal of the temporary release and tag. A partial failure keeps the transfer available for recovery. Never remove a YouTube upload or social post during cleanup.
