# ADR-0010: Global cohort analytics and automatic reminders

Revision 2 · 2026-10-31 · **Accepted — owner approved 2026-10-31**

## Recommendation

Audience region is global; initial Hindi/English variants do not imply a country. Represent optional target regions/audience timezones separately from creator display timezone. Creator default display timezone can remain Asia/Kolkata from the owner's environment; it is not the global audience's best-time assumption. Store UTC instants plus IANA zone and source/rationale/confidence.

Cold start: automatically select a configured creator-availability window, initially 18:00 creator-local time if none exists, labelled low-confidence editorial prior. Do not require a runtime human choice, invent a global optimum or optimize late-night child viewing. If specific target timezones are configured, compare family-friendly local windows without claiming child behavioral data. Stagger poem/story/localized siblings; no burst publication, and only reminders are scheduled. Global festival/calendar relevance must carry explicit region/year/source rather than assume an all-India school calendar.

Published general benchmark ranges may inform weak priors; Buffer's own dataset reports Shorts Friday 16:00/18:00/19:00. That is not evidence for all global children or each language/channel. Store URL/check date; do not convert general observations into causal claims or silently change previous schedules.

Scheduling is automatic after final automated QA. A CalendarProvider creates an authenticated calendar event when a verified free integration is configured, with stable identity/upsert/reconciliation; a persistent due queue tracks actual attempts/delivery. ICS is an export artifact, **not a claimed unattended notification path unless subscription/import delivery is already configured**. No mid-run request to import a file. If calendar/reminder delivery is unavailable, report/retain pending delivery and retry; do not falsely mark reminded. No timer writes publishAt or posts publicly.

Metrics are authorized own-channel aggregates: actual human publication time, platform/channel/concept/locale/format, fixed observation window/definition, aggregate views/watch/retention where available, provenance and missing-data reason. No child/viewer IDs, comments, personal profiles or inferred child geography. New drafts have no engagement. Analytics changes cannot weaken content/safety/rights policy.

## Enough-data rule

For each channel x platform x language x format cohort: >=30 independent published concepts over >=8 weeks, complete 7-day windows; >=3 candidate time windows with >=10 videos and >=1,000 aggregate 7-day views each. Keep metric definitions/duration/category comparable; exclude known external promotion/missing windows transparently. Translations are not independent within a cohort. Don't pool languages silently to manufacture sample size.

Then rank window medians using qualified watch-time/retention and sample uncertainty; report no reliable difference when confounding/overlap dominates. These are project thresholds, not statistical proof. Missing values stay null. Until enough data exists, retain broad low-confidence choices. StrategyBrief feeds subsequent Scout/Planner/Scheduler automatically; no LLM guesses become empirical evidence.

## Alternatives / trade-offs

Fixed universal best-time rules ignore a global audience and channel evidence. LLM-only guessing invents confidence. Bandit/RL engagement optimization adds sparse-data complexity and inappropriate incentives. Priors plus gated aggregate analysis are slower but explainable. Free calendar/host suspension means timely delivery is not guaranteed; the durable queue catches up automatically when service returns.

Checked 2026-10-31: [original Buffer analysis](https://buffer.com/resources/best-time-to-post-on-youtube/), [YouTube channel reports](https://developers.google.com/youtube/analytics/channel_reports), [Calendar quota/pricing](https://developers.google.com/workspace/calendar/api/guides/quota), [RFC 5545](https://www.rfc-editor.org/rfc/rfc5545).
