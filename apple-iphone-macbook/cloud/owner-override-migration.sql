CREATE TABLE apple_approvals_next (
slug TEXT PRIMARY KEY,
manifest TEXT NOT NULL CHECK(json_valid(manifest) AND json_extract(manifest,'$.channel_id')='UCsBPaRwzqx6znY7SmYh9ytw' AND json_extract(manifest,'$.handle')='@iPhoneMacBookExplained' AND json_extract(manifest,'$.format') IN ('video','short') AND json_extract(manifest,'$.slug')=slug),
review_sha256 TEXT NOT NULL CHECK(length(review_sha256)=64 AND review_sha256 NOT GLOB '*[^a-f0-9]*'),
review_json TEXT NOT NULL CHECK(json_valid(review_json) AND COALESCE(json_extract(review_json,'$.sha256')=json_extract(manifest,'$.sha256') AND json_extract(review_json,'$.visual_status')='pass' AND (json_extract(review_json,'$.direct_audio_status')='pass' OR (
json_extract(review_json,'$.direct_audio_status')='na' AND
json_extract(review_json,'$.audio_mode')='silent' AND
json_type(review_json,'$.audio_streams')='integer' AND json_extract(review_json,'$.audio_streams')=0 AND
json_type(review_json,'$.owner_silent_format_approved')='true' AND
json_type(review_json,'$.all_video_frames_identical_to_reviewed_master')='true' AND
json_extract(review_json,'$.visual_source_master_sha256')='93ae43f6eed0b4d6141166b061e77296f9b5e1ceaaf723b384207a862a90d501' AND
slug='aip-2027-01-01-short-cool-macbook' AND json_extract(manifest,'$.format')='short' AND
json_extract(manifest,'$.sha256')='82a01059b4cc495e6851a3213479ee91a834a4f3634e2fab951ceec51e2ed2c1' AND
length(json_extract(review_json,'$.silent_technical_evidence_sha256'))=64 AND
json_extract(review_json,'$.silent_technical_evidence_sha256') NOT GLOB '*[^a-f0-9]*'
) OR (
json_extract(review_json,'$.direct_audio_status')='owner_authorized_with_review_limitations' AND
slug='aip-2027-01-01-short-cool-macbook-audio' AND json_extract(manifest,'$.format')='short' AND
json_extract(manifest,'$.sha256')='ba82195a3b1bb885dd992e2ac21d08ee09a23a8c7c8a661a95adfcafc9471385' AND
json_extract(manifest,'$.media_commit')='a92b3363f690904b14536b073003026bbd4acf13' AND
json_extract(review_json,'$.audio_mode')='narration_with_quiet_piano' AND
json_type(review_json,'$.audio_streams')='integer' AND json_extract(review_json,'$.audio_streams')=1 AND
json_type(review_json,'$.owner_publication_authorized')='true' AND
json_type(review_json,'$.review_limitations_disclosed')='true' AND
json_extract(review_json,'$.owner_instruction')='I deleted silent video, so upload now' AND
json_extract(review_json,'$.prior_review_hold_sha256')='e47135b4673ff9c23631ea32efb8fef2f3805a37545c35bb34fa8603767d23df' AND
json_extract(review_json,'$.music_balance_status')='unverified' AND
json_extract(review_json,'$.caption_sync_status')='unverified'
)) AND json_extract(review_json,'$.facts_status')='pass' AND json_extract(review_json,'$.rights_status')='pass' AND json_extract(review_json,'$.technical_status')='pass' AND json_extract(review_json,'$.full_coverage')=1,0)),
approved INTEGER NOT NULL);
INSERT INTO apple_approvals_next SELECT * FROM apple_approvals;
DROP TRIGGER apple_require_approval;
DROP TABLE apple_approvals;
ALTER TABLE apple_approvals_next RENAME TO apple_approvals;
CREATE TRIGGER apple_approval_immutable_update BEFORE UPDATE ON apple_approvals BEGIN SELECT RAISE(ABORT,'immutable approval'); END;
CREATE TRIGGER apple_approval_immutable_delete BEFORE DELETE ON apple_approvals BEGIN SELECT RAISE(ABORT,'immutable approval'); END;
CREATE TRIGGER apple_require_approval BEFORE INSERT ON apple_release WHEN NEW.status!='queued' OR NOT EXISTS(SELECT 1 FROM apple_approvals a WHERE a.slug=NEW.slug AND a.manifest=NEW.manifest AND json_extract(a.manifest,'$.title')=NEW.title) BEGIN SELECT RAISE(ABORT,'approved exact manifest required'); END;
DROP INDEX apple_weekly_unique;
CREATE UNIQUE INDEX apple_weekly_unique ON apple_release(CAST((due/1000+266400)/604800 AS INTEGER),json_extract(manifest,'$.format')) WHERE slug NOT IN ('aip-2027-01-01-short-cool-macbook','aip-2027-01-01-short-cool-macbook-audio');