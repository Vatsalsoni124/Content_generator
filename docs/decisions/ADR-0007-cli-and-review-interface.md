# ADR-0007: CLI first and human interaction only at final posting

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

## Recommendation

Keep planned CLI commands run --dry-run, list-runs, show-run <id>, plus operational resume. Cloud timer normally launches/resumes work automatically. Dry-run is offline with mocks and cannot create publishable media/live calendar events. Choose the final-posting dashboard framework only after CLI exit checks; a small authenticated service exposes health/job/callback endpoints when hosted execution is implemented.

No human approval, prompt editing, manual scene upload or narration recording occurs between topic choice and ready_for_publish. Automatic judges/retries either produce a complete draft package or a durable wait/block. An infrastructure/error status is visible for diagnosis, not a routine invitation to approve an unsafe result.

At final posting, the adult can view the film and its automatic QA, title/description/tags, thumbnail, captions, rights and synthetic-disclosure checklist and decide whether to publish. Approval binds that exact bundle digest only here. No approval record means no human decision; an automated score cannot forge one. Any bound change triggers automatic revalidation and invalidates the old final decision.

Canonical draft lives in private managed object storage plus Postgres. Capability names distinguish private_export, private_upload, native_draft, unpublished_container and disclosure-field support. A provider must not promise save_draft universally. Final workflow must not demand the owner collect scenes or finish intermediate edits.

YouTube private upload is a later adapter: explicitly private, no publishAt, no reliance on audit/private-lock behavior while current/historical docs conflict. Meta's media_publish and Facebook scheduled publication are not draft preparation. An Instagram container is not proven durable native-draft interoperability, and share_to_feed=false still publishes a Reel. Preserve separate login/account/app-review requirements from the research.

The human performs the final publish action in the platform interface; graph jobs/reminders cannot make a post public. Where native draft/private APIs cannot support that flow, keep an exported ready-to-post package and include upload/metadata/disclosure completion within the final posting stage. Do not claim a one-click native draft path until it is verified. This is the only routine human stage.

Hosted UI is adult-only: authenticate/authorize the creator, keep secrets/server storage access on the server, validate file references, use private short-lived download links and protect mutations against CSRF. Global viewers consume exported videos, not the internal creator tool. Remote/multi-operator access needs explicit permissions; no public generation endpoint.

## Alternatives / trade-offs

CLI-first makes state/recovery testable before a UI. Dashboard-first prematurely chooses a stack. A separate mid-pipeline approval queue conflicts with the revised requirement. Fully automatic publication conflicts with the retained human-final-publish rule. Native platform drafts are an optional capability, not a universal assumption.

Evidence checked 2026-10-31: [YouTube upload](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert), [history](https://developers.google.com/youtube/data/revision_history), [Meta-owned collection](https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api). Unresolved fields/entitlements remain marked in the research.
