# Mirage Tropical Records music films

The series pairs an uncut stereo recording with a widescreen performance film and a separately directed vertical Short. Each date has room for one full video at 12:00 and one Short at 18:00 in Johannesburg. Other releases and existing uploads are left alone. The first date for this series is 15 December 2026. The previous pair for MTR071 was already published on 14 December.

## Connect the channel once

Run `python3 mirage/films/connect.py` on the Mac with the existing YouTube desktop app and signed-in GitHub CLI. Choose the existing app JSON in the local picker. Select **@MirageTropicalRecords** on Google's consent page. The helper checks the handle and channel ID before registering that channel in Actions. It leaves the shared client and all other channels unchanged. Never put a token, client file or consent code in the repository or a message.

The publisher restricts uploads to `UCnp_vLPmcwZu6NNAWSsOKmg`. It validates the owner, source video, title, artist, previously uploaded videos, date and saved receipts. If the selected video was posted elsewhere, stop. Both formats use the Music category. Generated music is disclosed. The Short includes the full film link.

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
6. The Actions workflow checks on each new queue commit, on manual dispatch and twice in the morning to recover any missed submission. It selects the earliest eligible date from today and tomorrow. It never backfills expired slots. Missing registration, mismatched footage, failed checks and ambiguous uploads stop publication. Unknown upload outcomes require reconciliation against the channel before further retries. The public confirmation for each upload is its actual YouTube ID, date and verified scheduling state in `receipts/`. A render or an approved plan alone does not confirm a YouTube booking.

If a date is missed without any upload or receipt, the daily producer can prepare a revised plan for an open date. Partial receipts must be reconciled before any rebooking. Never replace or delete an existing public upload during recovery.
