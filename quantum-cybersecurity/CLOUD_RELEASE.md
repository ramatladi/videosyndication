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

## Creative regression release stop — 1 January 2027

The owner requires every new release to match or exceed the approved launch Short, **An expired certificate helped hide this breach** (YouTube ID `K8dVKiluFVY`, exact channel `UCSHzx2UADFeezlB2h3HKuyg`). Its immutable source is `93bbb8960388aaf097600e0e19e0968c86144263` at `quantum-cybersecurity/2026-12-30/worker/qcy-2026-12-30-short-expired-certificate/`: 30,264,218 bytes, master SHA-256 `e1ae32e77ef526975001690c67a117e9e13b5fe7f902647baba9f7c3c51ccdeb`. Verify its index and all part hashes before comparison. Preserve the current BRAND.md, not historical branding. The original isolated 3D studio implementation was found in `quantum/first-episode` at `115e2b51aa55db6f702e9720602d6d2f99a035bb`; inspect/adapt its rendering and technical gates, not the old channel identity.

The WannaCry Email Drill Short (`XxidfZ4CMB0`, 30.79 seconds, 1080x1920, 24 fps) repeatedly shows a static flat contact-tree graphic; sampled frames at 0, 6.67, 13.33, 20, and 26.67 seconds confirm the layout repetition. The landscape feature (`WRzf0z9fNl8`, 139.42 seconds, 3840x2160, 24 fps) similarly repeats flat visual compositions. Both passed byte integrity and were published but technical validation alone cannot certify visual quality. The staging workflow currently validates source hashes, MP4/JPEG signatures and exact channel, not creative equivalence.

Before content is authorized for staging, require:

1. A separate fact specialist reviews sourced script before any pictures; an animation specialist builds original dynamic 3D or equivalent evidence-led scene geometry; an independent picture reviewer who did not write or render the item assesses all scenes at layout and rendered master stages. Follow Only Nerds STUDIO.md and REVIEW.md: every scene accurate >=4/5, clear >=3/5, helpful >=3/5, no whole-video issue. Do not self-approve; if a required specialist cannot be started, hold the item.
2. Inspect the actual complete reference and candidate masters side by side. Compare visual depth, meaningful motion, shot variety, narrative synchronisation, phone readability, camera/lighting, narration, sound and brand; no dimension may be below the reference. Record timecoded evidence and reviewer identity; ratings must derive from actual review. No flat slideshow or static infographic-first fallback. Native 4K landscape/30 fps where practical; report actual frame rate and source resolution honestly. Vertical must be reframed separately with a strong cold open.
3. Require technical gate (codec, dimensions, native motion, loudness, silence/black/frozen-frame detection, caption safety, ASR listen-back and pronunciation), rights and source register, accurate current branding and metadata. Direct audiovisual review must be based on the complete encoded file; never claim listening or visual review that wasn't possible.
4. Record a durable independent QA report bound to candidate video, thumbnail and reference SHA-256 hashes and approved metadata. Missing reference/master, missing reviewers, failed rubric or hash mismatch = HOLD, revise and re-review; no weaker substitute to meet a deadline. The SHA-pinned staging and cloud queue identity controls still apply. Only an owner-authorized extra release can use an existing narrowly scoped exception, and never bypass quality or idempotency.
5. Preserve the active daily 18:00 SAST one-landscape/one-Short schedule and isolated cloud publication route. An extra manual Short is distinct and must not consume either regular slot. Report actual public and processed receipt, or exact unresolved blocker; never mark a planned or staged release as published.

This document governs producer authorization. It does not implement cryptographic attestation or change the existing staging workflow; the scheduled producer must enforce the review stop until a tested code-level gate is separately approved.
