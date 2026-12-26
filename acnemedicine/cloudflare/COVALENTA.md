# Covalenta sign-in page

`/covalenta` on this worker connects @CovalentaGlobal (`UCDzutTIwngH6L7mmPuYSjPA`) in a browser, through the same Google web client and callback
as `/rtl` and `/tte`. The callback accepts only that channel and stores its grant, encrypted, as `cov_youtube`. No other channel's grant is read.

`POST /covalenta/token` gives an hour of upload access to one caller: a run of `.github/workflows/covalenta.yml` on `main`, proven by GitHub's
signed OIDC identity (issuer, audience, repository, branch, workflow, expiry and signature are all checked). The refresh token never leaves the worker.
Uploads, limits and receipts stay in `skincare-daily/yt_publish.py`.

To connect again (for example after the grant is revoked), delete the `cov_youtube` row from `vault`, then open `/covalenta`.

Deploy: the live worker is edited by several tasks, so first read its live code and carry over anything that is not in `worker.mjs` here.
Tests: `node --test test.mjs rtl.test.mjs covalenta.test.mjs`
