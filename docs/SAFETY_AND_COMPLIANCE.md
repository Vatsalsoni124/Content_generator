# Safety and compliance

Scope: adult production tool; global ages 4–7, English/Hindi first. No child accounts, viewer identities, comments ingestion, contact details, images/voice recordings or profiling. Original scripts may go to eligible cloud APIs. The channel owner remains responsible for actual classification and publication.

Policy research checked 2026-10-31. Links below support design requirements, not a claim of legal certification. Phase 0 proves gate wiring using authored fixtures; it has no functioning semantic safety classifier, live VLM, ASR or legal decision engine.

## External requirements

| Area | Evidence | Required behavior |
| --- | --- | --- |
| YouTube audience | [Audience designation](https://support.google.com/youtube/answer/9528076), [feature consequences](https://support.google.com/youtube/answer/9527654) | Child-directed outputs carry made_for_kids=true. Comments, personalized ads, notification bell and other features are restricted; never optimize around these restrictions. |
| Children's quality | [Quality principles](https://support.google.com/youtube/answer/10774223), [inauthentic content](https://support.google.com/youtube/answer/1311392) | Coherent, truthful educational value and original variation; no superficial template spam or misleading thumbnails. AI use alone does not guarantee eligibility or imply a blanket ban. |
| US privacy | [FTC guide](https://www.ftc.gov/business-guidance/resources/complying-coppa-frequently-asked-questions), [2025 final rule](https://www.govinfo.gov/content/pkg/FR-2025-04-22/html/2025-05904.htm) | Design to avoid child data. The amended rule has provision-specific requirements; an adult channel operator is not automatically exempt because videos live on a platform. |
| EU / UK | [GDPR, Article 8](https://eur-lex.europa.eu/eli/reg/2016/679/ojv), [ICO Children's Code scope](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/childrens-information/childrens-code-guidance-and-resources/age-appropriate-design-a-code-of-practice-for-online-services/services-covered-by-this-code/) | Age/consent and service-scope rules vary. A future interactive child-facing product requires a fresh privacy design; no universal consent age is assumed. |
| India | [DPDP Act](https://www.meity.gov.in/static/uploads/2024/02/Digital-Personal-Data-Protection-Act-2023.pdf), [final Rules index](https://www.meity.gov.in/documents/act-and-policies/digital-personal-data-protection-rules-2025-gDOxUjMtQWa) | Child definition and safeguards matter; final Rules use phased commencement. Provision-specific current commencement/amendments remain UNVERIFIED. No school exemption is assumed. |
| YouTube synthetic media | [Disclosure guide](https://support.google.com/youtube/answer/14328491), [video API fields](https://developers.google.com/youtube/v3/docs/videos) | Distinguish clearly unreal animation from realistic meaningful alteration; record reasons and required disclosure. Use verified containsSyntheticMedia mapping when applicable. A description alone does not replace a required field. |
| Meta labelling | [Meta policy explanation](https://about.fb.com/news/2024/04/metas-approach-to-labeling-ai-generated-content-and-manipulated-media/) | Preserve provenance and disclosure manifest. Exact current API mapping remains UNVERIFIED; never invent an is_ai_generated field. Final platform UI checks belong at posting. |

The disclosure help page timed out on a repeat fetch during scaffold verification; its prior checked evidence is retained in RESEARCH_LOG.md. Recheck policies before enabling any real publishing integration.

## Blocking checklist

The same six hard rules are required at every gate: child_safety, privacy, rights, non_manipulative, originality, age_appropriate. Every rule must pass with evidence; unknown/missing/duplicate rule results block.

| Gate | Required evidence / block examples |
| --- | --- |
| Plan/prompt, before API generation | Safe concrete age-band language; voluntary participation; original characters; positive supported durations; consistent narration/captions; scoped facts; no prompt injection/tool commands. Block personal-address requests, frightening acts, coercion, franchise imitation, unknown provider/output rights. |
| Actual scenes | Decode/size/duration checks; exact video digest; representative frames plus temporal motion/action inspection; audio/ASR/alignment; continuity/entry-exit; narration truth and pronunciation. Block missing audio/temporal coverage even if image frames look safe. |
| Final film/package | All scenes still clear; transitions/captions/audio; truthful metadata/thumbnail; anti-repetition; rights/disclosure manifest; no artifact substituted after judging. No draft until every required check passes. |
| Final posting | Adult sees exact final bundle and required platform controls. Approval digest invalidates on edits. No automatic timer/public-publish operation. |

No scary/violent/sexual material, dangerous imitable acts, real child faces/voices, cloning, personal-data collection, addictive loops, shame/reward pressure or franchise/melody imitation. A prompt-safe request can still produce an unsafe video; inspect output independently.

Implemented gates require exact subject hash, evidence, all hard rules, required coverage, confidence >=0.85 and all five quality dimensions >=3/4. These are project fixture thresholds, not calibrated safety probabilities. A repair verdict is allowed only for scene quality when all hard rules pass; at most three total attempts. Uncertainty blocks without a mid-pipeline human override.

## Rights ledger and originality

For every real asset record source URL, author, exact licence/version, commercial/modification/platform permission, attribution, evidence hash/date, model/checkpoint/voice/font identities and output hash. Include narration, conditioning references, music/SFX, fonts and generated clips. A stock licence does not clear trademarks or a real person's identity. Music is optional; missing narration is not.

Phase 0 contains simulated clip licences only. It does not establish production rights for audio, fonts or model output. Real-media readiness requires the expanded complete ledger. Do not delete compact rights evidence while associated content is retained/published.

Production anti-repetition starts with normalized script hashes, storyboard/learning-goal comparison and the last 50 same-language/format variants. Exact duplicate unexplained reuse blocks. Script n-gram Jaccard >=0.80 initially triggers automatic originality repair/block, matching ADR-0009; unknown analysis blocks. Translations share a concept and do not count as newly independent ideas. This project threshold needs calibration and is not implemented by MockJudge.

## Evidence and privacy retention

Keep blocked material private, outside draft exports; expire it only when safe for diagnostics/resume. Retain compact reason codes/hashes, avoid raw secrets in traces and respect provider data-retention terms. Use only authorized own-channel aggregate metrics. No log or VLM score certifies compliance for unseen/heard content.

