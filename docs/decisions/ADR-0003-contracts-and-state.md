# ADR-0003: Typed hand-offs and persistent approval state

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: poem/story and Hindi/English variants must not be lost or mixed between stages. Free-form agent messages and boolean “approved” flags do not provide a reliable contract.

## Recommendation

Use Pydantic v2 models as the single source for hand-offs and export their JSON Schema. Reject extra fields and validate at every provider/stage/storage boundary. Use canonical JSON serialization, explicit `schema_version`, UTC-aware timestamps, language/format IDs, and artifact references with hashes. Permit JSON's documented representations for UUID/date-time values through a single validated JSON-loading path; do not claim strict Python-object validation and JSON parsing are identical.

Proposed hand-off chain (full field definitions follow after approval):

| Stage | Typed input | Typed output |
| --- | --- | --- |
| Trend Scout | `RunRequest`, `ChannelConfig`, prior `StrategyBrief` or explicit cold-start default | `TrendBrief`: sourced candidates, freshness, observed/calendar/evergreen evidence type |
| Topic Researcher | `TrendBrief`, `ChannelConfig` | `ResearchBrief`: one `Topic`, verified facts/sources, original concept constraints |
| Content Planner | `ResearchBrief`, `ChannelConfig` | `ContentBundle`: one poem and one story per selected locale, each with `ContentPlan`, `Script`, `Storyboard`, captions |
| Asset Generator | `ContentBundle`, validated preflight `SafetyReport` | `AssetBundle`: original bundle + `Asset`/`LicenceEntry` records and narration/alignment manifest |
| Video Editor | `AssetBundle` | `RenderedBundle`: original identifiers/plans + media references, technical probe and provenance |
| QA/Safety Reviewer | `RenderedBundle`, prior originality history | `ReviewBundle`: rendered references + per-variant blocking `SafetyReport` |
| Draft/Scheduler | `ReviewBundle`, scheduling policy | `DraftBundle`: only passed variants as pending-review `VideoDraft`, metadata/disclosure/rights manifests, `Reminder` proposals; blocked variants retain reasons |
| Analytics Strategist | `DraftBundle`, permitted prior `Metric` snapshot | `StrategyBrief`: next-run recommendations, confidence, evidence and cold-start flag |

No agent needs a hidden copy of another agent's chat. Bundles carry references to prior immutable outputs rather than duplicating large media. Each scene/utterance/asset has a stable ID; locale variants share a concept ID but keep different script/audio/caption identities. Validate exact pair cardinality for each requested locale, unique IDs, referenced scenes/assets and ordered non-overlapping timestamps.

Additional persisted entities: `Run`, `StepAttempt`, `UsageRecord`, `Approval`, `Reminder`, `Metric`, `LicenceEntry`. Required prompt/config/provider/model/seed hashes are attached to outputs. Unknown quotas/cost/timestamps remain explicitly unknown, not fabricated zero values.

Run states: `pending`, `running`, `failed`, `blocked`, `awaiting_review`, `approved`, `rejected`. An all-blocked bundle produces no draft. Mixed results are represented per variant with an aggregate `awaiting_review` run and visible blocked-variant reasons; the required deliverable pair is not reported wholly successful. A resumed run cannot reset a blocked state without a new validated revision.

`Approval` binds an adult decision to a digest of media, captions, metadata, licence evidence, safety report and disclosure manifest. Changes invalidate approval and reminders/private-upload eligibility. QA cannot create approvals; a mock draft is permanently `dry_run` and ineligible for platform upload. Hard safety/rights failures cannot be overridden by approval; fix and re-review instead.

## Alternatives and trade-offs

| Option | Advantage | Why not selected |
| --- | --- | --- |
| Pydantic models + versioned JSON | Runtime validation, readable fixtures, generated schemas, Python ergonomics | Adds one core dependency and schema-migration responsibility. |
| Dicts / free-form agent messages | Fast prototypes | Missing/renamed fields and unvalidated references fail late; weak auditability. |
| Dataclasses + hand validation | Standard library, strong static typing possible | Reimplements recursive parsing/schema/error reporting that is explicitly needed here. |
| Protobuf/Avro event bus | Strong cross-language contracts | Schema compiler/message infrastructure adds no value to one process. |

Revisit binary/message-bus contracts only for an actual second service. Evidence checked 2026-10-31: [Pydantic strict validation](https://docs.pydantic.dev/latest/concepts/strict_mode/). Contract and approval semantics above are project decisions, not features supplied automatically by Pydantic.
