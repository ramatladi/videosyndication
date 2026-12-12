# Channel setup on macOS

## Check the two requested channels

In the latest checkout, use this single command for the two Brand Accounts on the existing application.
It opens a Google sign-in on this Mac for each account. It does not enable an additional publisher.

```sh
python3 skincare-daily/yt_auth.py --choose-client HIPHOPRNB EVERYTHING
```

Select **@AmericanHipHopAndRandB**, then **@EverythingYouWantGlobal**. The helper now confirms the registration
names in the Actions settings of `ramatladi/videosyndication` before counting a channel as saved. If a previous
attempt said it saved both, first run the **Verify staged 4K music and channel setup** workflow on main
with release date `2026-12-12`. Its connections job makes read-only channel checks. Its media job verifies the
full song and both Shorts without releasing anything. No account data needs to be pasted into a conversation.
Only retry a missing registration. If using a web client, use the exact registered localhost port as described below.

## Music channel

Use the existing upload app's Google client JSON on the Mac. The client must match the one already configured
for the other channels. Keep it on the computer. Do not paste any credentials into chat, logs or a commit.

After applying this change, run the following from the videosyndication checkout with Python 3 and the
GitHub CLI signed in to the repository owner account.

```sh
python3 skincare-daily/yt_auth.py --choose-client HIPHOPRNB
```

Select the existing client file, then the **American Hip-Hop and R&B** Brand Account
(`@AmericanHipHopAndRandB`). If the existing client is a Web application, specify the port already
registered for the localhost redirect with `--port`. A Desktop client does not need a port.

Only the channel ID and refresh credential for HIPHOPRNB are stored in Actions secrets after a matching
consent. The shared Google client stays unchanged. The hourly workflow may publish ready music after connection.

## Everything You Want

This channel is intentionally excluded from the upload queue. If its owner elects to connect it before
choosing the editorial format, the separate command is `python3 skincare-daily/yt_auth.py --choose-client EVERYTHING`.
Select `@EverythingYouWantGlobal`. This does not create an upload schedule or publish content.

## Skincare

In Claude Desktop on the Mac, open the existing skincare production task, retain its 19:41 SAST time,
and update the title to **Six skincare channels — 12 daily items**. Replace the old count, obsolete
download steps and reporting thresholds with the following instructions. Retain existing access limits.

> Prepare tomorrow's six skincare channels in South African time. Use the current main branch of
> ramatladi/videosyndication. Follow VIDEO_STANDARD.md and skincare-daily/DAILY_TASK.md.
> Produce only one 2160×3840 Short at noon and one 3840×2160 regular video at 18:00 per channel.
> The total is 12. Use the official wordmark, a single narrator and reviewed images of the exact product.
> Keep captions, music and editorial text out of the video. Prefer the manual skincare-inputs workflow
> for the catalog and photos. Check every image, product fact, disclosure, duplicate and final frame sample.
> Stage only passing items. Preserve the prior ledger. Do not publish or write YouTube IDs from this task.
> Report each slot, any missing items and why. Send a single alert if fewer than 12 pass or a ledger repair fails.

The workflow named **Prepare skincare catalog and photos for review** collects store inputs only. Its manual
run retains a one-day artifact for review. The local production task still prepares videos and the existing
hourly uploader handles publication.
