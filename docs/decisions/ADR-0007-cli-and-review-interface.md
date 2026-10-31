# ADR-0007: CLI first and an explicit draft/export boundary

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: Phase 0 needs an inspectable offline pipeline, not a web product. “Draft” means different things to local storage, YouTube and Meta; content review approval must never authorize automatic public release.

## Recommendation

Start with stdlib argparse CLI. Planned commands: `content-generator run --dry-run`, `content-generator list-runs`, `content-generator show-run <id>`; also `run --dry-run --resume <id>` for interrupted mock runs. JSON-friendly output plus human-readable summaries expose stage/variant failures, artifact locations, costs/quota and review state. Resume cannot change a run's frozen config in place.

The **canonical draft is local**: video/thumbnail references plus title, description, tags, captions, attribution, licence evidence, synthetic-disclosure decision and QA report. Phase 0 uses mock drafts marked ineligible for upload. Later a review screen presents actual video/audio and all blocked reasons, supports adult approve/reject, and records the reviewed bundle digest.

**Defer selecting or scaffolding the dashboard stack until the CLI checks pass.** Evaluate a small server-rendered FastAPI/HTML app versus Streamlit then. It binds to loopback, has no child accounts/analytics, cannot read arbitrary local files, and must protect mutations against cross-site requests. Any remote/multi-user exposure requires a separate ADR. Media playback, accessibility, pending/blocked distinctions and approval invalidation matter more than frontend complexity.

Provider capabilities describe reality instead of requiring every platform to implement a fictitious `save_draft` operation:

| Capability | Permitted meaning / boundary |
| --- | --- |
| `local_export` | Write reviewed package; adult uploads with platform UI. Universal baseline. |
| `private_upload` | Later YouTube adapter only after verification; explicitly private, no `publishAt`, read back status. Private upload is not a promise of a native unfinished Studio draft. |
| `native_draft` | False/unknown unless documented and tested for that API version/account. Unknown cannot be treated as supported. |
| `unpublished_container` | A preparation object, not a durable native draft. Expiry and ability to finish manually must be verified. |
| `synthetic_disclosure` | Supported fields/methods declared by platform/version; otherwise mandatory manual field checklist. No invented request attributes. |

No v1 public/unlisted upload, `media_publish`, Page publish mutation, or platform automatic scheduling request exists in the application's callable providers. An adult clicking approve inside this tool is **content approval**, not the final publish click; final publishing occurs in YouTube/Meta's own interface. Reminders can invite that action but never execute it.

YouTube's current insert reference conflicts with historical private-lock/audit guidance. Always send private and verify actual project policy before enabling uploads. API compliance audits, quota extensions and OAuth verification are distinct. A private-locked upload may also prevent the owner publishing it; do not promise manual release before resolving the restriction.

Meta's professional-account APIs can publish via container/finalization, but native draft interoperability is not established. `share_to_feed=false` still produces a Reel, not a private draft. Facebook Login's linked Page requirement is not generalized to Instagram Login. Current app review/business verification, container expiry and endpoint-specific unpublished/scheduled support remain Phase 5 spikes. No public asset-hosting step is introduced merely to prepare a private local draft.

## Alternatives and trade-offs

| Option | Benefit | Cost / reason not selected |
| --- | --- | --- |
| CLI first | Minimal dependencies; scripts/tests and troubleshooting work offline | Less comfortable media review until Phase 3. |
| Dashboard first | Immediate visual review and controls | Delays pipeline contracts; prematurely picks a web stack. |
| Desktop/Electron app | Polished local media experience | Packaging/updates and extra runtime too early. |
| Platform-native drafts first | Reduces manual export where truly supported | Unverified semantics/review requirements can violate the manual publish invariant. |

Revisit UI technology after the complete CLI dry-run is verified. Revisit publishing only with a documented test-account capability matrix. Sources checked 2026-10-31: [YouTube insert](https://developers.google.com/youtube/data/reference/rest/v3/videos/insert), [API history](https://developers.google.com/youtube/data/revision_history), [developer policies](https://developers.google.com/youtube/terms/developer-policies), [Meta-owned Instagram collection](https://www.postman.com/meta/instagram/documentation/6yqw8pt/instagram-api).
