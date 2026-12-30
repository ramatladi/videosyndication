# Covalenta — existing Google Web app (cloud-only)

The one-time consent page is [Covalenta YouTube](https://acne-youtube-automation.ramatladi-mphela.workers.dev/covalenta). Click Continue with Google, select exactly @CovalentaGlobal (UCDzutTIwngH6L7mmPuYSjPA), approve YouTube read and upload access. The existing Google Web client in globalnewsflix-video already has the Cloudflare Worker callback registered. Neither its client secret nor any other channel's refresh grant is copied. The newly created dedicated-client option remains unused and unchanged.

The Cloudflare Worker stores the separate grant encrypted under `covalenta_youtube` in its existing vault. A Google token is returned only over HTTPS to a signed GitHub Actions OIDC assertion matching this repository and owner's immutable IDs, exact main ref and one of the two explicitly allowed Covalenta workflow paths. The broker and runner each verify the channel ID and handle. No permanent Google credential is stored in GitHub for this route. Only the publishing jobs have id-token: write; rendering has no OIDC permission. The child publisher is given only the Covalenta short-lived token and channel ID, not the runner's OIDC request credential. Authentication failures stop uploads. The original dedicated and shared OAuth paths are unchanged for manual recovery.

## Deployment and rollback

On 30 December 2026, the Covalenta-only overlay was appended to the live Worker **acne-youtube-automation** version 8c42d8bf-1109-42c6-946d-e6116f66a8b7 (which contains an additional TopTenEverything handler not in the repository base). Cloudflare version cd9dbcdb-eb27-4dec-8687-6f1eb66edf87 inherited all bindings without changing their identities, runtime settings or existing fetch/scheduled handlers. Deployment 64f28847-87c5-4124-9d70-b4ca1b6406d2. The prior version is the rollback point.

Source overlay: `acnemedicine/cloudflare/covalenta-route.mjs`. To apply, insert the following route before the existing RTL route in `handle(r,env)`, then append the overlay source once:

```js
  if(path==='/covalenta'||path==='/covalenta/connect'||path==='/covalenta/token'||(path==='/oauth/callback'&&u.searchParams.get('state')?.startsWith('cov.')))return covConnect(r,env,u);
```

Do not replace the live Worker with the older repository base. Verify the deployed version and preserve all existing unrelated channel logic. Code tests use a composed Worker; the deployment was validated against the actual live baseline too.

The initial landscape is published via `.github/workflows/covalenta-first-release.yml`, which checks identity before upload and confirms a public processed receipt for the exact first slug. Subsequent scheduled video and Short production continues in `covalenta.yml` on GitHub-hosted runners. No Mac, Cloud Shell, Metricool, or user-hosted process is required.

Tests: `python3 -m unittest covalenta/test_covalenta.py covalenta/test_cloud.py covalenta/test_web_copy.py covalenta/test_broker.py`, `node --test covalenta/test_worker_route.mjs`, `python3 covalenta/test_upload_e2e.py --broker --immediate`, `python3 covalenta/test_upload_e2e.py --broker`, and shared publisher regression. Live Google consent and receipt are necessary to verify end-to-end publishing.
