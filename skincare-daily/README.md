# skincare-daily

Daily production for the six skincare channels. Read `DAILY_TASK.md`; the code is `sk.py`.

## Catalog snapshot JS (run in the built-in browser on https://dermalogica.co.za/collections/all)

```js
let all=[];for(let p=1;p<6;p++){const r=await fetch('/products.json?limit=250&page='+p).then(r=>r.json());if(!r.products.length)break;all=all.concat(r.products)}
const out=[];async function one(p){try{const html=await fetch('/products/'+p.handle).then(r=>r.text());const d=new DOMParser().parseFromString(html,'text/html');d.querySelectorAll('script,style,header,footer,nav').forEach(e=>e.remove());let t=(d.querySelector('main')||d.body).innerText.replace(/\s+/g,' ');
out.push({handle:p.handle,title:p.title,type:p.product_type,tags:p.tags,variants:p.variants.map(v=>({id:v.id,title:v.title,sku:v.sku,available:v.available,price:v.price,img:v.featured_image&&v.featured_image.src})),images:p.images.map(i=>({src:i.src,w:i.width,h:i.height,variant_ids:i.variant_ids})),body:p.body_html.replace(/<[^>]+>/g,' ').replace(/\s+/g,' ').trim(),text:t.slice(0,6000)})}catch(e){out.push({handle:p.handle,error:String(e)})}}
for(let i=0;i<all.length;i+=8){await Promise.all(all.slice(i,i+8).map(one))}
const blob=new Blob([JSON.stringify({fetched:new Date().toISOString(),products:out})],{type:'application/json'});const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download='catalog.json';document.body.appendChild(a);a.click();a.remove();
out.length+' products'
```

## History
- 7 Nov: launch (12 items, `skincare-launch/v2.1`). 8-9 Nov: hand-written batches. 10-11 Nov onward: `sk.py`.
- 11 Nov 2026: fallback tiers + rolling 7-day window, kit-contents check, self-healing ledger, Downloads clean-up (Sello).
- 12 Nov 2026: catalog exhausted for 5 slots (Cape Town 10:00/12:00/18:00, Rosebank 08:00/20:00): every candidate repeated an
  earlier script. Known parser gap: when a listing's body starts with "Usage: ..." before "recommended for:", `parse()` keeps
  only the usage line as the description (pro-collagen banking serum); that item was hand-fixed from its own listing text.
- 15 Nov 2026: 13 and 14 Nov were never staged (only `fetch/` queues on media), so `heal` did not see them; it now lists such
  days as `never_staged` with all 36 slots as gaps. `history()` now counts a heal day's new (not yet staged) picks in the 7-day
  window, so tomorrow's plan can't reuse them on the same channel. Catalog still exhausted under the 0.85 guard: 15 Nov heal
  filled 1 of 17 gaps, 12 Nov heal 0 of 5, 16 Nov only 6 of 36 slots.
- 16 Nov 2026 run (for 17 Nov): fixes in `sk.py`: (1) the 7-day window and the script/visual no-repeat check now look both ways
  (a heal day may not reuse a product or script from a *later* day); (2) a Short whose repeated description was dropped and
  that is left with only the cover and end card is rejected (it "passed" the overlap guard at 0.0 with no content);
  (3) `parse()` drops sentences with percentages or clinical-study/consumer-perception wording from descriptions and
  benefits, and skips a leading "Usage: ..." line before "recommended for:". Placeholder dry-run of `write` across all
  heal days and 17 Nov: the catalog is exhausted under the 0.85 guard (17 Nov: 3 of 36; heals: 15 Nov 1, others 0).
  Daily milkfoliant 13g dropped: its store packshot carries a beauty-award badge.
- 23 Nov 2026 run (for 24 Nov): the regular-video title template "Dermalogica {N} Review: {T}, How to Use It" became
  "Dermalogica {N}: {T}, and How to Use It" (no "review" framing; the rules exclude review claims). Store packshots with an
  award badge (daily microfoliant 111429, liquid peelfoliant 111461, special cleansing gel 110639) were banned for the day
  and replanned. Heal backlog at the start: 328 slots over 12-22 Nov (14, 20 and 22 Nov never staged); one run renders about 70-80
  items in its 3 hours, so heals go oldest day first after tomorrow's 36.
- 25 Nov 2026 run (for 26 Nov): fixes in `sk.py`: (1) `verify` hashes an earlier run's file from the committed blob when the
  sparse media checkout doesn't have it (heal-day `stage` failed on the day's existing items); (2) regular videos on the standard
  angle add the listing's own label, key ingredients and sizes until ~120 words (two came out under 45 s); (3) a benefits line
  written as "Provides X, Gives Y, Brightens Z" counts as three benefits; (4) a kit Short still over budget trims its directions
  scene to whole sentences. Award-badge packshots banned for the day: daily microfoliant (all sizes), daily milkfoliant,
  special cleansing gel, liquid peelfoliant. Heal days staged after tomorrow: a heal day's new thumbnails count in tomorrow's
  14-day crossday check, so re-run `render` (it re-picks thumbnails) if `stage` comes after a heal.
- 26 Nov 2026 run (for 27 Nov): `DESK_TITLE['sun']` is now "Daytime Routine" (titles and hashtags said "Daily SPF" on serums and
  creams with no SPF); `fit100()` cuts over-long titles at a word, never mid-word, and angle titles prefer templates that fit in 100
  characters. Renders run two at a time (the container has 2 CPUs): about 0.8 items a minute in total, so ~100 items per run.
  Heal days 14-17 Nov planned first (heal-first rule), then 27 Nov.
- 29 Nov 2026 run (for 30 Nov): heal backlog 14-29 Nov (20, 22, 25, 27, 28, 29 never staged). Heal-first: 14-21 Nov planned and
  rendered first. Heal-day thumbnails kept failing the 14-day check at 37-39 (limit 40), so `thumbs()` now also tries the SKU's other
  reviewed listing images (not in skip.json, not NOPE) and three vertical crops of each photo (`thumb.centering`, read by
  `feature.thumbnail`); `stage` lists a thumbnail photo among the item's listing images; the dHash scratch file is per process
  (two renders run in parallel). `american()` now also covers "magnetise" (store copy on magnetic[+] afterglow cleanser).
- 30 Nov 2026 run (for 1 Dec): heal backlog at the start: 13-21 Nov partial (64 slot gaps) plus 22, 25, 27-30 Nov never staged.
  Placeholder dry-run of `write`: 13-15, 17, 18 Nov had no eligible product left (both-way 7-day window), 16 Nov 1, 19 Nov 3,
  20 Nov 1, 21 Nov 27, 22 Nov 19 (sandwiched between full 21 and 23 Nov), 25 and 27 Nov 36 each. Award-badge packshots banned by
  product name (all sizes): special cleansing gel, liquid peelfoliant, daily milkfoliant, daily microfoliant (19 Nov's 3 picks were
  all of these, so 19 Nov stays unfilled). 16 Nov's one gap (biolumin-c gel moisturiser 50 mL) again rendered at 40 s and failed
  the 45 s QA: its listing is too thin for a regular video. Renders ran ~0.6-0.7 items a minute; 1 Dec not produced (heal-first).
- 2 Dec 2026 run (for 3 Dec): store reachable again (28 Nov-2 Dec runs had no store access, so 28 and 30 Nov, 1 and 2 Dec were
  never staged). Heal backlog at the start: 207 slot gaps. Placeholder dry-run with the award-badge bans: 13-22 Nov have no
  eligible product left (16 Nov's biolumin-c gel moisturiser also banned: too thin for 45 s), 27 Nov 1, 28 Nov 34, 29 Nov 1,
  30 Nov / 1 Dec / 2 Dec / 3 Dec 36 each. Heal-first, oldest first. Banned by name for its packshot: skin transformation duo
  ("#1 best selling" + clinical claims printed on the box). Fixes: `parse()` uses the listing's own FAQ sentence "Recommended
  for a, b, and c." when the "recommended for:" bullet list arrives space-joined (golden hour stick read "all skin types anyone
  looking for a glow dryness ..."); a kit Short at 59.65 s re-rendered with `speed: 1.04`; one Short's AAC true peak came out
  at -0.07 dBTP (limit -0.5) and got a lower-ceiling limiter pass (same filter chain as `feature.master`, limit 0.70).
  Renders ~0.8-1.0 items a minute with two workers; `thumbs()` for a 33-36 item day takes ~8-12 min on one core, so start the next
  day's renders while the previous day finalizes.
- 6 Dec 2026 run (for 7 Dec): store reachable; heal backlog at the start 233 slot gaps (3-6 Dec never staged). Placeholder dry-run:
  13 Nov 1, 16 Nov 1, 17 Nov 1, 20 Nov 1, 28 Nov 2, 29 Nov 1, 1 Dec 1, 2 Dec 23, 3 Dec 35, 4 Dec 34, 5 Dec 35, 6 Dec 29, 7 Dec 36
  (14, 15, 18, 19, 21, 22 Nov: no eligible product). Fixes: (1) `stage` on the sparse media checkout started `images/sources.json`
  from `[]` (the file is outside the sparse patterns) and so dropped every earlier row of a heal day; it now starts from the
  committed file (`git show HEAD:...`). Rows for 13, 17, 20, 29 Nov were restored from history; 16, 20, 29 Nov had already
  lost rows in earlier runs. (2) `stage` stopped on old `unfilled_slots` rows that carry `channel` instead of `handle`.
  (3) `parse()` drops results-in-time claims ("in just 4 weeks", "after just 1 application", "within days") from
  descriptions, benefits and the tagline: the 2 Dec run had withdrawn a 28 Nov Short for exactly this, and this run's
  first 28 Nov heal render repeated it (undone on media before publishing).
- 7 Dec 2026 run (for 8 Dec): store reachable. Heal at the start: 13-15, 18-22, 28, 29 Nov partial (no_row 4/4/2/2/5/7/8/17/2/7) and
  3-7 Dec never staged. Placeholder dry-run: every Nov gap has no eligible product once the award-badge packshots are banned
  (19 and 28 Nov's only picks were exactly those). Fix: `PACKSHOT_BAN` in `sk.py` now bans those products by name in `plan()`
  (special cleansing gel, liquid peelfoliant, daily milkfoliant, daily microfoliant, skin transformation duo), so the daily hand
  ban is no longer needed. Renders ran ~1.3 items a minute with two `feature.py` workers.
- 10 Dec 2026 run (for 11 Dec, 18-item format): store reachable. Heal: 12-09 and 12-10 never staged (18 slots each, planned with
  `plan` since `planheal` needs a manifest); every Nov/early-Dec gap except 28 Nov and 8 Dec had no eligible product; the 28 Nov
  pick failed `write`, and the 8 Dec pick (biolumin-c gel moisturiser 50 mL, regular video) again rendered under 45 s. Fix:
  `VIDEO_THIN_BAN` in `sk.py` keeps listings too thin for a regular video out of `video` slots (Shorts still allowed).
  `fit100()` no longer leaves a parenthesis open when it cuts a title (11 Dec: "...Ingredients and Directions (Layering", fixed by hand).
- 11 Dec 2026 run (for 12 Dec): store reachable and the catalog snapshot ran (138 products), but no file reached ~/Downloads:
  a script-triggered download did nothing, and a click on a page link opened a save dialog in the desktop app that an
  unattended run cannot answer (computer use has no granted apps). The workspace and the Mac shell still can't reach
  dermalogica.co.za or cdn.shopify.com, so no catalog or images could be brought in and 12 Dec was not produced. Heal refreshed
  the ledgers only (no missing renders; 50 `no_row` gaps over 13 Nov-8 Dec, unchanged). Needs a download path that saves
  without a dialog (or the store/CDN allowed in the workspace network settings) before the next run.
- 12 Dec 2026 run (for 13 Dec): store reachable in the built-in browser and the catalog snapshot built in the page (138 products),
  but the download again opened a save dialog and no file reached ~/Downloads. The `skincare-inputs` artifact of run 48952775011
  (the one the 13 Dec review matches) could not be fetched either: its blob-storage URL is blocked from the workspace, and fetching
  it from the Mac shell was refused. 13 Dec not produced; heal found 12 Dec never staged (12 expired slots), ledgers unchanged.
  Needs one of: blob storage (productionresultssa12.blob.core.windows.net) or dermalogica.co.za + cdn.shopify.com allowed in the
  workspace network settings, or a built-in-browser download that saves without a dialog.
- 13 Dec 2026 run (for 14 Dec): dispatched `skincare-inputs.yml` (run 49142360963, success, inputs for 14 Dec), but its artifact
  could not be fetched: the blob-storage redirect (productionresultssa32.blob.core.windows.net) is refused by the workspace proxy,
  and the same signed URL fetched from the Mac shell returned 403. Direct store fallback: the catalog snapshot built in the
  built-in browser (138 products, ~0.9 MB), but the download again raised a save dialog and nothing reached ~/Downloads.
  dermalogica.co.za and cdn.shopify.com still refused from the workspace. 14 Dec not produced; heal: 12 and 13 Dec never staged
  (24 expired slots). No files were left on the Mac. Still needs one of: *.blob.core.windows.net, or dermalogica.co.za +
  cdn.shopify.com, allowed in the workspace network settings, or a built-in-browser download that saves without a dialog.
- 14 Dec 2026 run (for 15 Dec): dispatched `skincare-inputs.yml` (run 49351444986, success), but its artifact blob
  (productionresultssa31.blob.core.windows.net) is refused by the workspace proxy, and fetching the signed URL from the Mac
  shell was refused by the session's permission guard. Direct store fallback: the store opened in the built-in browser, but a
  test download again raised a save dialog and nothing reached ~/Downloads; printing data through the browser tool only returns
  it inline (no file), so it can't carry a catalog or images. 15 Dec not produced; heal: 12, 13 and 14 Dec never staged
  (36 expired slots), no missing renders, no rows awaiting a youtube_id. No files were left on the Mac. Same fix still needed:
  *.blob.core.windows.net (or dermalogica.co.za + cdn.shopify.com) allowed in the workspace network settings, or a
  built-in-browser download that saves without a dialog.
- 15 Dec 2026 run (for 16 Dec): `skincare-inputs.yml` gained a `hand-over` job that pushes the bundle to the `skincare-inputs`
  branch, so the workspace reads it with git (the artifact blob was refused 11-14 Dec, so 12-15 Dec were never produced).
  16 Dec produced in full: 12 of 12 rendered and passed QA; 34 listing images with percentages, before/after, clinical,
  "#1"/best-seller, expert-quote or founder content put in skip.json.
- 15 Dec 2026 (afternoon): `--replace` (skincare-upload.yml input `replace`) swaps a slot's upload for its restaged file.
  The Google upload app's sign-ins only have upload permission, so YouTube refuses the API delete (403
  insufficientPermissions): delete the old copy in YouTube Studio first, then run `replace`, which sees the video gone,
  clears the receipt and uploads the new file into the same slot. Used for 16 Dec (all 12 re-rendered full-frame and
  rescheduled 12:00/18:00) and American Hip Hop and R&B's ahr-mtr069 (2X8grIjosEA -> hSxLSH_bmag, rebuilt with
  `hiphoprnb-build.yml` input `rebuild`).
- 15 Dec 2026 evening run (for 16 Dec): 16 Dec was already complete (12 of 12 staged, checksums re-verified, all 12 with a youtube_id),
  so nothing was rendered. Heal: 12-15 Dec never staged (48 slots; 12-14 Dec expired). A same-day repair of 15 Dec was planned
  (12 products) but had no images: `skincare-inputs.yml` only prepares tomorrow's date (`collect_inputs.py` already accepts
  `--date`, the workflow doesn't pass it), `import_inputs.py` only accepts tomorrow, the workspace is refused by the store and
  its CDN, and a built-in-browser download still stops at a save dialog.
- 16 Dec 2026 run (for 17 Dec): 12 of 12 staged through the GitHub route (inputs run 49863053173). Fixes: (1) `plan()` counts Cape Town
  compare/routine companions in that channel's 7-day window (`shown_companions`): the first plan picked biolumin-c heat aging
  protector for Cape Town a day after it was the compare companion; (2) "get + keep your glow kit (2 full-size)" joined `PACKSHOT_BAN` (its
  box prints "3x more vitamin C" and "more luminous after 1 day"); (3) `feature.img()` flattens transparent packshots onto white
  (111520INT opened on black; QA's `cover_ok` caught it) and QA compares with the same flattened image. Image review and
  hand-edited scripts for the ten non-Cape Town items are in `reviews/2026-12-17.json` (44 of 110 images excluded; 111331's packshot
  is the tube marked 50 mL, not the unmarked default). `thumbs()` had put headlines over store tiles that carry their own
  text on five thumbnails; those were re-picked by hand with plain layouts. Cape Town narration and some scene images were also polished by
  hand in features.json after `write`.
- 17 Dec 2026 run (for 18 Dec): 12 of 12 staged, all tier (a), through the GitHub route (inputs run 50117496952; the first run, 50116858782, was
  replaced: its plan had a kit with a clinical claim on the box and a night-only retinol serum in a morning routine, and 45 listings were
  lost to HTTP errors). Fixes: (1) "hydration you can feel kit (2 full-size)" joined `PACKSHOT_BAN`; (2) `capetown.night_only()` keeps night
  products out of morning routines; (3) `collect_inputs.read()` waits and retries on 429/503 and logs the HTTP code (not yet run against the
  store); (4) `feature.py`: `product_alignment: left` no longer stops the render, three products on a Short's cover are shown large,
  compare/routine thumbnails have four arrangements, and a photo thumbnail takes an optional `bleed`. Image review and scripts:
  `reviews/2026-12-18.json`; scene images, the Cape Town routine narration and four thumbnails were set by hand after `write`. Short and video
  products were exchanged within three channels (the plan's `swapped` note) so the product with more photos carries the video.
