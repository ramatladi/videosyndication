# Covalenta first release: Cloudflare fallback

30 December 2026: the owner authorised and connected the existing Google Web upload app to the exact YouTube channel UCDzutTIwngH6L7mmPuYSjPA. The underlying Google Brand Account still uses the label “CV and Interview Tips”; Studio displayed the current channel as Covalenta. The encrypted separate grant was confirmed in D1, without inspecting or exporting it.

GitHub Actions run 52655130626 (including latest rerun) failed before upload, HTTP 403 at the OIDC broker. The isolated direct Worker fallback consumes the existing encrypted grant and selects exactly the owner-approved landscape cov-2026-12-30-video. The approved manifest is pinned in covalenta-first-release.mjs, with exact media and thumbnail digests. No other channels, slots, grants or credential values are accessed. It checks the channel ID and handle, inventory and media hash before an atomic D1 claim; an ambiguous upload will not automatically repeat. It verifies processing and public visibility and makes one thumbnail attempt.

Deployment: Cloudflare acne-youtube-automation version e01d1681-4da3-4bbc-bec3-108062dd203e, deployment d029cb7b-a68d-4513-8b62-32bf5e8f8aee. Previous version a45d4b0d-5e10-4781-a8e5-9aa329cb3856. All existing resource bindings and runtime settings checked identical. The existing cron runs every five minutes. Its scheduled handler has an added isolated waitUntil(covFirstTick(env).catch(...)) beside the existing handlers. The live base contains other overlays not in this repository; preserve those on any deployment. Append the new overlay only once. Do not overwrite live with the older repository base.

D1 covalenta_first_release contains exactly one owner-approved queued slug, with status, video ID, note and updated timestamp. No credentials are present. It must remain an auditable receipt. Do not rerun the GitHub immediate upload concurrently; reconcile the exact public video ID into the canonical media ledger after confirmation. Do not queue a second item through this one-time overlay.

Tests: node --test covalenta/test_first_worker_route.mjs and covalenta/test_worker_route.mjs; exact live base composition separately exercised. The recurring GitHub direct broker still requires connectivity remediation, and its uploads are not currently verified.

## Recurring uploads: one deployment is still needed (30 December 2026)

1. Fixed: `broker.py` now names itself. Cloudflare refused Python's default User-Agent (error 1010) before the Worker ran.
2. Not deployed: run 52790296022 then reached the Worker and stopped at `check: jwks-fetch`. The live route asks for GitHub's keys with
   `redirect:'error'`, which Workers reject below compatibility date 2026-12-22 (this Worker: 2026-11-04). `covalenta-route.mjs` now uses
   `redirect:'manual'`; a redirect still fails closed, because only a 2xx answer is accepted. Change that one word in the live composite,
   preserving its other overlays, bindings and settings. The next `Covalenta YouTube` run then shows whether uploads work.
