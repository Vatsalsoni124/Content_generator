# Analytics and scheduling

Global audience does not imply one global posting time. Audience language/optional regional cohorts are distinct from the creator's display timezone (default Asia/Kolkata). Use authorized own-channel aggregates only; never viewer IDs, comments, child profiles or inferred child geography.

## Cold start

Production initially selects the next configured creator-availability window, with 18:00 creator-local as a low-confidence editorial default. Stagger sibling formats/languages rather than burst reminders. These are reminder suggestions, never public-post timers. Avoid optimizing late-night child viewing.

General benchmarks are weak priors, not child/channel evidence. Record source/date/rationale if used. [The original Buffer analysis](https://buffer.com/resources/best-time-to-post-on-youtube/) is one candidate prior, not a global optimum. Project thresholds are specified in [ADR-0010](decisions/ADR-0010-analytics-and-scheduling.md).

Phase 0 uses the request time plus one day and marks all reminders simulated_not_sent. It does not implement 18:00 selection, staggering, a due queue, calendar writes or notifications. StrategyBrief has cold_start=true and empty metrics.

## Enough data

Per channel × platform × language × format cohort require:

- >=30 independent published concepts across >=8 weeks, each with a complete seven-day observation window.
- >=3 candidate time windows, each with >=10 videos and >=1,000 aggregate seven-day views.
- Comparable metric definitions/duration/category; missing windows/promotions explicitly accounted for. Translations do not manufacture independent concepts.

These are conservative project gates, not statistical proof. Compare medians and uncertainty for qualified watch time/retention; retain “no reliable difference” when confounding dominates. Views alone do not establish educational quality. Missing metrics stay null, not zero. Strategy may vary future topics/formats/times, never safety/rights/audience classification.

## Reminders and feedback

CalendarProvider will upsert by stable reminder ID after OAuth; a durable due queue records attempts, real delivery and retries. ICS is an export, not proof of delivery without a preconfigured subscription/import path. No per-run human intervention is inserted to deliver reminders. Calendar failures retry automatically and remain visible.

Store UTC instant, IANA zone, rationale/confidence/source and actual human publication receipt/time. Actual publication time, not a reminder's suggested time, trains later recommendations. Platform data uses [authorized channel reports](https://developers.google.com/youtube/analytics/channel_reports); calendar behavior follows [quota guidance](https://developers.google.com/workspace/calendar/api/guides/quota). Sources checked 2026-10-31.

