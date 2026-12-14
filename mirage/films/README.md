# Mirage Tropical Records music films

Metricool brand `7593699` publishes the films to **@MirageTropicalRecords** on YouTube. Confirm channel ID `UCnp_vLPmcwZu6NNAWSsOKmg` in brand settings each time. A daily run at 02:30 South African time prepares one full film for 12:00 and one independently edited vertical Short for 18:00. The two On The First Ring edits were brought forward to 14 December 2026 at the owner's request. The next reviewed pair is Still Set For Two on 15 December.

Use the Metricool planner and the receipts in `metricool-receipts/` together. Check pending, published and failed entries, the original song and previous performance edits before scheduling anything. The source lyric release may already exist. Leave unrelated series, older private uploads and other brands unchanged. The old local Google connection helper and direct uploader are inactive. The Actions workflow only stages approved media and retires the temporary transfer. It never submits YouTube posts.

## Make each film

1. Select an unused released track with a verifiable original video on this channel. Check both previous releases and upcoming posts for conflicts. Look up the master in `mirage/ledger.json`. Read the matching song file, listen to the recording and measure the beat and phrasing. `plans.json` contains six initial treatments for inspiration. These are not publishing approvals.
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
3. Check the run against the actual commit. It verifies the catalogue and approval, renders and tests both cuts, validates the source and file hashes and stages just the approved MP4s and JPEG in a temporary public prerelease. Confirm the asset names, sizes and direct download checks in the run log before using the URLs. Never include credentials, source rushes or unreviewed material in a transfer.

## Publish through Metricool

Use `createScheduledPost` once for each open format, with brand 7593699, date including the Johannesburg offset, and a JSON string for `info`. Include only the YouTube provider. Use the matching local date and time in `publicationDate.dateTime` and `Africa/Johannesburg` in `publicationDate.timezone`. Set `autoPublish` and `saveExternalMediaFiles` true, `draft` and `shortener` false. Supply just one direct MP4 URL in `media`. Use the corresponding approved description in `text`.

Set `youtubeData.type` to `video` or `short`, `privacy` to `public`, `category` to `MUSIC`, and `madeForKids` to false. Supply the matching title and tags. Set `isAiGeneratedContent` true for AI-generated music. YouTube Studio required phone verification for custom thumbnails on 14 December. While that restriction applies, save the designed cover separately and allow YouTube to use its own frame on the full video. When the channel is verified for custom covers, supply `videoThumbnailUrl` for the full video. Pick a strong vertical frame in milliseconds for `videoCoverMilliseconds` on the Short. Include the full film URL in the Short when YouTube has provided the ID. Never guess a video ID.

## Confirm both posts

1. Re-read the planner after each submission. Verify one correct post per format, public visibility, automatic publication, exact title, local time and the new hosted MP4 copy. Preserve a partial receipt if necessary. If a request times out, check again and reconcile the result before considering a retry. A pending post is scheduled. A published post needs a YouTube ID and a public URL. Verify those again on the next run.
If Metricool flags an error but reports a published YouTube ID with a thumbnail warning, never re-upload. Verify the actual video title, channel and public visibility with YouTube. Preserve Metricool's original status and message in `status` and `warning`. Only after matching the public result, add `youtube_verified` set to true, the actual ID in `video` and link in `url`. Resolve all other errors before retiring the transfer.

2. Save the brand, destination channel, release ID, date, tag and two post receipts in `metricool-receipts/YYYY-MM-DD.json`. For each of `full` and `short`, record `post` (Metricool ID), actual `status`, `copied`, verified time and the YouTube ID and URL when available. Record only confirmed data. Keep private account details out of the repository.
3. After both videos have been copied, check the thumbnail. If it still relies on the source, wait until publishing has finished. Commit the receipt and change only the action in the same request to `retire`. Verify the successful removal of the matching temporary release and tag. No public YouTube video is removed. Reconcile any failed cleanup at the next run before starting another transfer.
