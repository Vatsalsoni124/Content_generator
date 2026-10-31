# ADR-0010: Conservative scheduling priors and aggregate channel feedback

Date: 2026-10-31 · Status: **Proposed — approval pending**

Context: a new channel has no evidence for a personalized “best time.” Made-for-kids outputs cannot use comments or child profiles as a strategy signal. A posting-time recommendation must remain a reminder for the adult, never an automatic publication schedule.

## Recommendation

Represent each suggestion as a timezone-aware `Reminder` proposal with source (`editorial_prior`, `benchmark`, `channel_metrics`), confidence, rationale and evidence window. Default zone is **Asia/Kolkata**; store UTC instants plus IANA timezone and local wall time. General timezone support uses standard zoneinfo plus timezone data where needed on Windows. No naive datetimes or host-timezone assumptions.

Cold-start defaults: offer Friday 16:00–18:00 IST and weekend 10:00–11:00 IST as **low-confidence family/creator availability hypotheses**; stagger localized poem/story variants across different available days rather than burst-uploading four near-siblings. They are configurable editorial choices, not measured Indian-child behavior. Do not optimize late-night viewing for ages 4–7. Human can choose or dismiss suggestions, and an unreviewed/blocked draft gets no publish-ready reminder.

Buffer's original cross-channel analysis reports Shorts peaks on Friday at 16:00/18:00/19:00, plus broader evening patterns. Use as a weak prior only; do not transform a generic clock-time pattern into an asserted causal optimum for an Indian kids' channel. Weekend morning is our editorial hypothesis, not a cited Shorts result. Record benchmark URL/check date so an update does not silently rewrite old recommendations.

In Phase 4, export an ICS event and keep a persistent due list. Event generation is idempotent locally; calendar import/dedup/alarm delivery is client-dependent and tested, not guaranteed. Optional Google Calendar sync upserts an event only after its permissions/quota/billing behavior is verified. Laptop sleep means local notifications may be missed; next launch shows overdue items. Calendar time is never copied into YouTube `publishAt` or Meta scheduled-post fields.

## “Enough data” rule

Use authorized **own-channel aggregate metrics** only. Each row records channel/platform/video/concept/locale/format, actual human publication time, metric window/definition, aggregate views/watch time/retention where available, source/ingestion date and missing-data reason. No child/viewer identifiers, demographics profiling, comments or contact data. A recommendation change never weakens safety, originality or rights rules.

Before using channel-based time ranking, require **for that channel × platform × language × format cohort**:

- At least 30 published variants spanning at least 8 weeks, each with a complete 7-day observation window.
- At least 3 candidate time windows with at least 10 videos and 1,000 aggregate 7-day views per window. Count independent concepts: translated siblings are not independent evidence for the same cohort.
- Stable metric definitions and comparable duration/category cohorts; late uploads, known external promotion and missing metric windows excluded with recorded reasons. No synthetic views for draft/unpublished items.

These are conservative project heuristics, not statistical proof. If a cohort fails a threshold, retain the low-confidence prior; do not pool English/Hindi or story/poem silently to manufacture sample size. Missing metrics remain null, and totals never imply a known age of the audience.

Rank available windows using median 7-day qualified watch-time/retention measures with transparent sample counts and uncertainty. Compare fixed-duration cohorts so raw views alone do not reward longer content. If intervals overlap or topic/season/duration confounding dominates, report “no reliable difference” and retain a broad choice. No claim that observational posting-time correlation causes engagement. Keep a small, owner-approved variety of safe time slots to continue learning; no multi-armed-bandit or child-targeted addictive optimization in v1.

Analytics Strategist produces a `StrategyBrief` with evidence and bounded suggestions for topics, format balance and reminders. At run start, Scout receives the previous brief or explicit cold-start defaults; at run end, Analytics refreshes the next-run brief from prior published metrics. It never gives unpublished new drafts invented engagement. Phase 6 may add a separate metrics-ingestion command; no API ingestion feature is required in Phase 0.

## Alternatives and trade-offs

| Option | Benefit | Cost / reason not selected |
| --- | --- | --- |
| Priors → gated aggregate channel evidence | Useful on day one and honest about uncertainty | Slow learning for small separate cohorts; no magic optimal-time promise. |
| Fixed generic “best time” forever | Simple | Ignores locale/format/channel evidence and may rely on non-transferable benchmarks. |
| LLM guesses from trends | Easy narrative rationale | No empirical channel evidence; hallucinated confidence/seasonal assumptions. |
| Automated bandit/reinforcement optimizer | Potential faster experimentation at scale | Sparse/confounded data and inappropriate engagement incentives; unnecessary complexity. |

Revisit thresholds with actual channel volume and a documented analysis; preserve provenance and human choice. If aggregate metrics are unavailable or platform definitions change, fall back to owner-entered CSV and priors rather than scrape viewer data.

Evidence checked 2026-10-31: [original Buffer analysis](https://buffer.com/resources/best-time-to-post-on-youtube/), [YouTube channel reports](https://developers.google.com/youtube/analytics/channel_reports), [made-for-kids limitations](https://support.google.com/youtube/answer/9527654), [Calendar quotas/pricing](https://developers.google.com/workspace/calendar/api/guides/quota), [RFC 5545](https://www.rfc-editor.org/rfc/rfc5545).
