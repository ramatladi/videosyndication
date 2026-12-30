# Post-Quantum Cybersecurity Experts: isolated cloud release contract

This directory supports the owner-authorized Post-Quantum Cybersecurity Experts channel (named Quantum Cybersecurity until 30 December 2026). It must never be activated until the immutable channel ID, display name, handle and dormant-channel selection have been verified in YouTube Studio.

## Channel name and handle change, 30 December 2026

The display name is now Post-Quantum Cybersecurity Experts and the handle is `@postquantumcybersecurity` (formerly `@QuantumCybersecurityHQ`). The channel ID, grant key, queue table, slugs and storage paths are unchanged. Every manifest must carry the new handle. Branding follows [branding/BRAND.md](branding/BRAND.md).

The live Worker `acne-youtube-automation` checks the exact channel title and the handle. Until its Quantum overlay carries `QCY_TITLE` and the new `QCY_HANDLE` from `quantum-route.mjs`, every queued row stops safely at `review`: queue nothing before that deployment. Patch only that overlay in the live bundle, which contains handlers that are not in this repository, and keep all bindings and secrets.

## Publication boundary

- Existing shared Google Web OAuth client; separate exact-channel encrypted vault record `quantum_cybersecurity_youtube`; no tokens exported to runners or browsers.
- Cloudflare's existing five-minute Worker cron, with a dedicated `quantum_release` D1 queue and isolated R2 prefix. No public queue mutation.
- The uploader receives only a trusted, manually or automatically reviewed manifest via the authorized cloud connector; verify immutable GitHub commit, index and part SHA-256, exact content size, exact channel identity, unique slug/title and public processed receipt.
- Existing uploaders, grants, shared configuration, and schedules are not replaced. Do not retry an ambiguous upload. Verify Studio/API inventory first; only reset an exact pre-send media failure after correction.

## Production staging

1. Accept only approved incident analysis based on verified authoritative sources, factual timelines and explicitly labeled defensive counterfactuals. Follow Only Nerds' actual production and quality gates and preserve its workflows. Use original or licensed visuals, natural narration, accurate captions, 4K landscape and separately edited Short where applicable. Do not reproduce working malicious techniques, secrets, credentials, exploit code or real victim system access. Do not publish allegations or guesses as fact.
2. Stage only approved MP4 and JPEG assets, respectively `<slug>.mp4` and `<slug>.jpg`, either on an existing GitHub release or at `quantum-cybersecurity/YYYY-MM-DD/approved/` in the existing repository’s authorized cloud media branch. The latter needs no GitHub Release creation permission; pin the full immutable commit SHA. Slug format: `qcy-YYYY-MM-DD-video-topic` or `qcy-YYYY-MM-DD-short-topic`.
3. Dispatch `quantum-stage-verified.yml` on main with exactly one existing release tag or source commit SHA and both approved hashes. Both source paths use the identical verified staging and immutable index checks. A branch push alone cannot queue or publish media. Verify workflow result; record immutable media commit and index SHA-256. The raw files are then in `quantum-cybersecurity/YYYY-MM-DD/worker/<slug>/`. Remove temporary public working copies only after verified publication and according to existing media retention policy.
4. Authorized cloud admin queues the validated manifest with due timestamp. Manifest JSON fields: slug, channel_id, handle, format, title, description, tags, made_for_kids (false), altered_or_synthetic_content (explicit boolean; apply YouTube's disclosure rules), sha256, thumbnail_sha256, index_sha256, media_commit, size. No upload is triggered by a branch or a public request; the live schedule acts only on explicitly approved queue rows.
5. Confirm receipt is public and processed, record video ID and status in existing GitHub media ledger with verified timestamp and thumbnail status. Never report staging or uploading as publication.

## Quality evidence

Credentialless simulated tests exercise exact channel ID/title/handle, offline consent, no overwrite of existing channel grants, malformed manifest, corrupt media, duplicate adoption, uncertain-send safety, and thumbnail refusal. They do not alone prove live OAuth, media-production quality, actual upload, or full portfolio-standard compliance.
