# Publishing integrations

Human intervention occurs only at final posting. The automated workflow prepares eligible media/metadata/reminders; it has no public-publish or scheduled-publication capability. Phase 0 PlatformDraftProvider only returns an unpublishable local manifest.

## YouTube

YouTube supports uploaded video resources with private visibility, not a universal API object equivalent to an unfinished Studio draft. A later adapter must explicitly request private visibility, then read back the actual status. Never omit visibility or set publishAt: the latter can schedule public publication without the final human click.

Research checked 2026-10-31: the current [videos.insert reference](https://developers.google.com/youtube/v3/docs/videos/insert) reports a Video Uploads quota bucket of 100 calls/day and 1 unit/call; older quota/audit guides differ. Do not hard-code historical 1,600-unit upload assumptions. The current [video resource](https://developers.google.com/youtube/v3/docs/videos) documents status fields including selfDeclaredMadeForKids and containsSyntheticMedia. Verify request mutability, read-back and actual project quotas in the Phase 5 test project.

Historical official guidance required an audit to remove private-only upload restrictions for some unverified projects created after 2020-07-28. Current reference pages do not consistently repeat that restriction. **Current project-specific audit/public-upload entitlement remains UNVERIFIED**; no private-lock protection is relied on. Explicit private and deny-public adapter tests are mandatory regardless of audit state.

Use creator OAuth with the least required scope (youtube.upload for upload), secure refresh-token storage, explicit consent and token revocation handling. Use resumable uploads and persisted session/receipt IDs; reconcile timeouts before retry. OAuth testing/review, quota extensions and actual account eligibility are separate spike tasks. These are one-time infrastructure setup, not recurring creative intervention.

The adult can later review the exact bundle and publish in Studio at the final action. Required made-for-kids/disclosure controls must be visible/verified then. No server service account is assumed to own a personal channel.

## Meta

Instagram/Facebook authentication paths differ. Instagram Login's professional-account route must not inherit linked-Page requirements from the separate Facebook Login route. Verify current permissions, app review/advanced access, account type, token lifecycle and media URL requirements against the chosen route.

[Instagram publishing docs](https://developers.facebook.com/docs/instagram-platform/instagram-api-with-instagram-login/content-publishing/) and [Meta's API collection](https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api) are the primary starting points. Exact native-draft persistence, expiry, disclosure fields and final UI handoff are **UNVERIFIED**. A transient upload container is not proof of a durable native draft. Instagram media_publish is excluded because it posts. Do not treat a future Facebook scheduled post as compatible with human-final-publish semantics.

Until a safe native private/draft handoff is verified, produce a complete export bundle and notify the adult for final platform posting. This is the authorized final posting stage, not manual scene generation or intermediate content repair. Never promise automation of a UI-only generation service.

## Approval and release rules

Bind the final decision to exact media/captions/thumbnail/metadata/rights/disclosure digests. Any edit invalidates the decision and requires automatic revalidation. Failed safety/rights/disclosure blocks cannot be bypassed at posting. Publishing a Phase 0 mock remains impossible even with an Approval record.

The phased plan is export bundle -> tested YouTube private upload -> separately verified Meta handoff. OAuth grants do not authorize posting publicly. Calendar reminders never mutate platform visibility.

