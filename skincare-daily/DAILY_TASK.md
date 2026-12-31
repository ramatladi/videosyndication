# Six skincare channels: daily production task

Read [VIDEO_STANDARD.md](../VIDEO_STANDARD.md) first. Prepare one Short at 12:00 and one regular video
at 18:00 SAST for each channel, for a maximum of 12 items a day. This supersedes earlier counts and times.
Render at 2160×3840 for Shorts and 3840×2160 for regular videos. Use only the narrator, the official site
wordmark and the reviewed product images. Keep the timing transcript local. Every Short carries
captions of the narrator's words, which the renderer writes in the free strip between the wordmark and the picture (Sello, 25 Dec
2026); reviewers check that they are readable and touch neither. Landscape videos have none: the product fills the frame there. No
title cards, music or other added text belong in the video, and no caption files are uploaded. The separate thumbnail may contain product copy.

Scheduled run: produce and stage tomorrow's batch for the six
skincare channels below, then hand it to the publisher through the media-branch manifest and receipt ledger.
**The GitHub Action `.github/workflows/skincare-upload.yml` publishes** (hourly, `skincare-daily/yt_publish.py`, YouTube
Data API with the Google app; Codex no longer takes part, 11 Nov 2026). This run never uploads to YouTube, never
schedules posts, never touches Metricool or YouTube Studio, and never writes a `youtube_id`. For additional channels preserve the shared client by running
`python3 skincare-daily/yt_auth.py <client_secret.json> <KEY> --keep-shared-client` locally.
Work unattended; never stop to ask. Sello set these rules on 11 Nov 2026.

| Domain | Handle | Desk | SAST slots |
|---|---|---|---|
| skincare.joburg | @SkincareJoburgRosebank | Rosebank: moisturizers & textures | Short 12:00 and video 18:00 |
| skincare.durban | @SkincareDurbanWestville | Westville: body care | same |
| dermatologist.joburg | @DermatologistJoburgMidrand | Midrand: building a routine | same |
| dermatology.joburg | @DermatologyJoburgBedfordview | Bedfordview: labels & ingredients | same |
| dermatology.durban | @DermatologyDurbanUmhlanga | uMhlanga: hydration & layering | same |
| dermatology.capetown | @DermatologyCapeTown | Cape Town: daily sun care | same |

Standing rules (unchanged): American English (exact official product names keep the store's spelling); American female
Kokoro voices; exact Dermalogica store packshot per SKU (Sello authorised store images and thumbnails, 7 Nov 2026);
facts only from the item's own dermalogica.co.za listing; no before/after, clinical-percentage, review, award or
customer-quote images or claims; commission disclosure in the description only; no AI-content labels
(`altered_or_synthetic_content: false`); unique scripts, titles and visuals, never relabel an earlier video.
Renderer and QA: `skincare-launch/feature.py`, `skincare-launch/qa_feature.py` (see `skincare-launch/PRODUCTION.md`).
Pipeline: `skincare-daily/sk.py` (all commands below).

## Dermatology Cape Town formats (Sello, 13 Dec 2026)
@DermatologyCapeTown no longer posts one product explainer a day. `sk.py plan` gives its Short and video two different
formats from a daily rotation (`skincare-daily/capetown.py`): **compare** (two products of the same kind side by side),
**buy** (how to order on dermatology.capetown, step by step; every third guide covers the Namibia store), **routine**
(cleanser, the product, SPF or serum, each from its own directions), **qa** (what is it, who is it for, how to use it) and
**feature**. Companion products are listed under `companions` in the plan and manifest; their images are collected and
reviewed like any slot product. Every Cape Town upload links to the store's own product pages
(`https://dermatology.capetown/p/<handle>/`), carries the store disclosure instead of the commission line (never naming the
operating company, on any skincare channel: Sello, 30 Dec 2026), gets
search-first titles, chapters, tags and hashtags, and its own accent, backdrop, layout and voice. Store terms in narration
(invoice, 3-day EFT window, delivery times and free-delivery threshold) come from `capetown.STORE`; update it whenever
`config/market-stores.json` in xneelo-site-redesigns changes. Prices and the sale stay out of the narration.

## Product selection: standing fallback (a thin catalog never blocks a slot)
Rolling **7-day no-repeat window per channel** (a product may return to a channel after 7 days; one product appears
at most once per day across all six channels). For every slot `sk.py plan` takes the first tier that has a product,
applies it automatically and logs the tier and reason in `plan.json` and the manifest (`selection`):

- **(a)** an unused SKU in the channel's desk (product and SKU not used anywhere in the last 7 days);
- **(b)** a different size or kit (new SKU) of a desk product not used on this channel in the last 7 days, with a new
  script and new visuals;
- **(c)** a face product covered from the channel's angle: Westville only when the listing's directions cover the
  neck/chest; Cape Town only when the listing itself talks about UV, daytime, free radicals or environmental stress;
- **(d)** the least recently used desk or angle product outside the channel's 7-day window (new script and visuals).

**Returning products (Sello, 23 Nov 2026).** A product that already has videos never leaves a slot empty: `sk.py write`
gives it a different angle when its script would repeat (more than 60% shared wording with any earlier video):
an ingredient read from its own label, its place in a routine (its own directions), or its sizes (its own variants),
spreading the angles and title wordings across the day. The 0.85 script-overlap limit applies only to the same
channel's videos of that product within its 7-day window, never across all channels and all time. Each item records
`angle`, `script_overlap_max` (all channels) and `script_overlap_channel_7d` in features.json.

Pictures (Sello, 31 Dec 2026): every item shows several different store images. `sk.py plan` therefore prefers products with at least
3 usable store images for a Short and 4 for a video, and takes a thinner one only when nothing else is left. Never repeat one
packshot scene after scene. No stock clips here: the videos show the exact product.

Kits: components and sizes come only from the kit's own listing ("What's inside" / "Kit includes"); `sk.py write`
checks that every component and size appears in the facts and the narration (`kit_check`), and the planner skips kits
whose listing doesn't name its contents. Never take kit contents from another product's page.

## Steps (time limit 3 hours; retry a failed step once, then carry on and list it in the report)
0. Setup: add_repo ramatladi/videosyndication (push); `git clone --depth 20 https://github.com/ramatladi/videosyndication /home/claude/videosyndication`;
   `bash setup.sh` (Kokoro voices, fonts); media checkout without videos:
   `git clone --filter=blob:none --no-checkout -b media https://github.com/ramatladi/videosyndication /tmp/launch-media && cd /tmp/launch-media && git sparse-checkout set --no-cone '/skincare-daily/*/*.json' '/skincare-daily/*/renders/*/*.jpg' '/skincare-launch/v2.1/*' && git checkout media`.
   DATE = tomorrow (Africa/Johannesburg). If `skincare-daily/DATE/manifest.json` already lists 12 ready items in the current format, skip to step 8.
1. **Check the ledger** (before any new work): `python3 skincare-daily/sk.py heal /tmp/launch-media DATE`. For every earlier
   day it refreshes the receipt ledger from the manifest (rows the publisher reads: `staged_awaiting_youtube_receipt`, checksums
   verified; rows with a `youtube_id` are never touched). If a day still lists `missing_render` or a slot with no row,
   report it separately. Prioritize DATE. Expired slots cannot go live after their South African calendar day. For a same-day repair use
   `sk.py planheal DAY CATALOG MEDIA` instead of `plan`: it keeps the day's staged items (`existing`) and plans only the
   gaps; `fetchjs`/`write` skip existing items and `stage` writes `plan/features/qa-heal-<run date>.json` beside the
   originals (never overwrites them) and records still-empty slots under `unfilled_slots`.
2. **Catalog and photos**. Use the manual Actions workflow `skincare-inputs.yml` on main first.
   It prepares tomorrow's public store listings and variant images using the same plan and product history.
   It has read-only repository access, no YouTube connection, and no separate schedule. Use the inputs
   from the matching successful manual run only. A pull-request test does not retain the files.
   - Since 15 Dec 2026 the run's `hand-over` job also puts the same bundle on the `skincare-inputs` branch (replaced each
     run; `FOR_DATE` and `RUN_ID` say which). Read it with git, which works from the workspace where the artifact's blob
     storage does not: `git -C /home/claude/videosyndication fetch --depth 1 origin +refs/heads/skincare-inputs:refs/remotes/origin/skincare-inputs`
     then `git -C /home/claude/videosyndication archive origin/skincare-inputs | tar -x -C INPUT_DIRECTORY`.
   - Otherwise download its `skincare-inputs` artifact into a clean, run-specific directory. Confirm the date matches
     DATE and that it contains `catalog.json`, `DATE/plan.json` and `images.json`. Keep these files local.
   - Use `python3 skincare-daily/import_inputs.py DATE INPUT_DIRECTORY /tmp/launch-media` to check the plan
     against the current ledger, verify the image bytes and build the local image index. Proceed to step 5.
   - On a stale plan, retry once with fresh inputs. For unavailable Actions access, use the direct store
     route below. If a save dialog prevents transfer, report the block and keep all previous files intact.
     Never treat a previous catalog as current. Do not skip image review or other quality checks.
   - **Direct store fallback**: open https://dermalogica.co.za/collections/all in the built-in browser (load the built-in-browser skill;
   the workspace and the device shell cannot reach the store). Run the catalog snapshot JS from `skincare-daily/README.md`
   (same-origin `/products.json` plus each product page's text) — it downloads one JSON into ~/Downloads. Find it with
   device_bash (`ls -at ~/mnt/Downloads | head`; it is a hidden `.Q6L2SF6YDW.com.anthropic.claudefordesktop.*` file),
   stage it with device_stage_files and save it as `/home/claude/skwork/catalog-DATE.json`.
   Note (12 Nov run): the hidden file can later be renamed to a visible name (the catalog became `catalog.json`) or
   vanish. Stage each download as soon as it reaches full size, and run image chunks one at a time (stage, then next).
   Record the exact local paths of the catalog and image bundles downloaded by this run for step 8.
3. **Plan for direct store fallback**: `SK_WORK=/home/claude/skwork python3 skincare-daily/sk.py plan DATE /home/claude/skwork/catalog-DATE.json /tmp/launch-media`.
4. **Images for direct store fallback**: `python3 skincare-daily/sk.py fetchjs DATE /tmp/launch-media`, commit and push the queue
   (`skincare-daily/DATE/fetch/`) to media (the media checkout is sparse: always `git add --sparse ...`), then run each printed JS in the store tab (one call per chunk; if the call
   times out it keeps running: poll ~/mnt/Downloads until the bundle appears). Stage the bundles and
   `python3 skincare-daily/sk.py ingest DATE <bundle paths>` (SHA-256 checked per image).
5. **Look at the images**: build a labelled contact sheet per 6 products from `skwork/DATE/img` and view it. Add any
   before/after, clinical-claim, percentage, review/quote, award or person-of-note image to `skwork/DATE/skip.json`
   (exact file names as in `img/`, extension included: some store images are `.jpg`, not `.png`). The packshot must show the exact product and size. Use index 00 unless the dated
   review in `skincare-daily/reviews/` specifies a verified plain shot from that exact listing. For the 13 December
   2026 batch the approved clear 30 mL bottle for SKU 111508 replaces a default image containing promotional text.
   The review selects source images by SKU and SHA-256 for scenes and thumbnails. Reject any outdated packshot,
   inspect any new product separately and still check every final render. The 13 December review corresponds to
   the `skincare-inputs` artifact from run 48952775011. Use it only while fresh and while the ledger still matches.
   The same review includes edited narration and metadata for those 12 specific variants, channels and formats.
   Check the latest listing and final video before staging. A changed product description needs fresh review.
6. **Write + render**: `SK_MEDIA=/tmp/launch-media python3 skincare-daily/sk.py write DATE` (prints kit/text/overlap
   problems; a slot with a problem is replanned with the next product). If a replanned product has no images yet
   ("fewer than 2 store images"), run `fetchjs` again (it queues only the missing SKUs), ingest, and `write` again.
   If slots still fail on script overlap after the replans, the catalog is exhausted for those desks: never lower the
   0.85 overlap guard; leave the slot empty and list it in the manifest under `unfilled_slots` (with the reason) and in
   the report. (Heal will see it as a `no_row` gap next day and try again.) `stage` now writes `unfilled_slots` itself.
   `replan` bans a product with a script-overlap or kit problem for every slot of the day (it's the product, not the
   slot), and never bans a product only because its images haven't been fetched yet (run `fetchjs` again instead).
   `write` also rejects a script that repeats an earlier video of the product nearly word for word (similarity >= 0.9,
   22 Dec 2026): when every built-in angle is used up, add fresh listing-based copy for that variant under `editorial` in
   `skincare-daily/reviews/DATE.json`, or let the slot be replanned.
   Tip: to avoid fetching images for products that will fail the overlap guard, dry-run `write` with placeholder images
   first (13 Nov run) and fetch only the picks that pass.
   Then `python3 skincare-daily/sk.py render DATE` as a background job of this session (about 1.5 min per item, so
   allow time for 12 4K encodes) and keep polling until it finishes: a background process dies when the session's reply ends, so
   never end the turn while it runs. `render` also picks each thumbnail's most distinct layout (14-day + batch dHash). It renders, retries failures once one by one, runs QA and the 14-day
   thumbnail check. Inspect the first and last seconds and the 10%, 50% and 90% frames on phone and desktop contact sheets. Fix and re-render anything that fails.
7. **Stage**: `python3 skincare-daily/sk.py stage DATE /tmp/launch-media` — copies renders/images, writes the manifest
   (hashes, selection tier, QA), verifies every hash and writes the receipt ledger rows the publisher expects, so no slot is left
   as `missing_render`. Commit and push the media branch (pull --rebase and retry if rejected); confirm a few
   raw.githubusercontent.com URLs return 200.
8. **Clean up the Mac**: close the store tab. Move the catalog and image bundles recorded by this run to the Trash
   if the device permits it. Verify each file belongs to this run before moving it. Leave any file you cannot move
   intact and list it in the report. Finish the run without requesting permanent deletion access or waiting for
   cleanup approval.
   Delete /home/claude/skwork/DATE/img after staging.
9. **Commit code changes** (main): only sk.py / docs fixes, never media. Commit as user.name "ramatladi",
   user.email "rsmphela@gmail.com", messages ending with the session's attribution lines.
10. **Report** (final reply): per channel both titles with SAST slots and selection tier; anything not staged and why;
   earlier days healed; ledger counts (staged, missing_render, youtube_id recorded). Send ONE PushNotification only if
   fewer than 12 items were staged or a heal failed.
