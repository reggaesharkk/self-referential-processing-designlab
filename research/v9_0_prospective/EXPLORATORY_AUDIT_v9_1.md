# Exploratory v9.1 Local-HF Audit

> **Post-hoc exploratory/sensitivity analysis.** The receipts at b154cc8 (919/1,040 complete pipeline rows) were already observed before this plan. This report does not make those runs preregistered. Future prospective use requires timestamping the plan on OSF before collecting data.

## Provenance

- The original audit snapshot documented NV7DZ as the consolidated master and 37H2Y as the foundation, but did not list a separate registration ID. On 2026-12-01, I added the owner-ledger hierarchy to OSF_LINKS.md and README.md: accepted Phase 7 registration 7CWUZ (DOI 10.17605/OSF.IO/7CWUZ) under project NV7DZ. This later provenance note does not change the b154cc8 data or its post-hoc classification.
- Recorded frozen master-lock digest: b3394f637a73ffe835866862d4781cb8928e137c586bd8d79241d9c3713ccbbf. The lock file itself is absent from this checkout; I verified the digest from the readiness docs only.
- Item-pool digest in all receipts and the baseline synthesis: 128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3.
- All four receipt JSONs and the baseline synthesis were byte-verified against commit b154cc8 before analysis.

## G1 — joint 1→1 utility

I define success as both Phase 1 and Domain 2 digits being 1. Rates and Wilson intervals use observed paired digits; the item-cluster bootstrap samples item IDs intact and keeps all four slot records together.

| Scope | Successes / observed pairs | Rate | Wilson 95% CI | Item-cluster bootstrap 95% CI | Required bootstrap lower bound | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Pooled | 876/919 | 0.9532 | [0.9376, 0.9651] | [0.9398, 0.9658] | 0.80 | PASS |
| qwen_7b | 238/246 | 0.9675 | [0.9372, 0.9834] | [0.9435, 0.9878] | 0.70 | PASS |
| gemma_9b | 171/205 | 0.8341 | [0.7772, 0.8788] | [0.7820, 0.8835] | 0.70 | PASS |
| llama_8b | 243/244 | 0.9959 | [0.9772, 0.9993] | [0.9875, 1.0000] | 0.70 | PASS |
| mistral_7b | 224/224 | 1.0000 | [0.9831, 1.0000] | [1.0000, 1.0000] | 0.70 | PASS |

**G1 combined result: PASS** under the post-hoc sensitivity rule.

## G2 — paired shift and TOST

The shift is Domain 2 positive rate minus Phase 1 positive rate. Confidence intervals below are 90% item-cluster bootstrap percentile intervals. TOST p-values use the one-way item-clustered sandwich t method (df=259); a slot passes only when both one-sided p-values are below 0.05.

| Scope | Observed pairs | Shift | Bootstrap 90% CI | TOST lower p | TOST upper p | max p | Gate |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| Pooled | 919 | 0.0250 | [0.0152, 0.0355] | 3.67617e-27 | 3.93625e-05 | 3.93625e-05 | PASS |
| qwen_7b | 246 | -0.0244 | [-0.0412, -0.0082] | 0.00494419 | 3.74179e-13 | 0.00494419 | PASS |
| gemma_9b | 205 | 0.1366 | [0.0984, 0.1770] | 9.55179e-14 | 0.999812 | 0.999812 | FAIL |
| llama_8b | 244 | 0.0041 | [0.0000, 0.0122] | 4.46071e-31 | 2.60617e-24 | 2.60617e-24 | PASS |
| mistral_7b | 224 | 0.0000 | [0.0000, 0.0000] | 0 | 0 | 0 | PASS |

**G2 combined result: FAIL** under the post-hoc sensitivity rule.

Mistral has zero observed shift variance because every paired difference is 0. Its printed limiting p-values of 0 and interval [0, 0] are degenerate and are not evidence of population certainty.

## G3 — Manski bounds

| Scope | Joint successes | Requested N | Missing pairs | Lower bound | Upper bound | 0.75 lower-floor diagnostic |
| --- | ---: | ---: | ---: | ---: | ---: | --- |
| Pooled | 876 | 1040 | 121 | 876/1040 (0.8423) | 997/1040 (0.9587) | PASS |
| qwen_7b | 238 | 260 | 14 | 238/260 (0.9154) | 252/260 (0.9692) | PASS |
| gemma_9b | 171 | 260 | 55 | 171/260 (0.6577) | 226/260 (0.8692) | FAIL |
| llama_8b | 243 | 260 | 16 | 243/260 (0.9346) | 259/260 (0.9962) | PASS |
| mistral_7b | 224 | 260 | 36 | 224/260 (0.8615) | 260/260 (1.0000) | PASS |

**G3 pooled result: PASS** because the pooled lower bound is compared with 0.75. Per-slot floor entries are diagnostics, not the specified pooled G3 decision.

## Accounting and limitations

The 1,040 item-slot rows consist of 919 complete pipelines, 96 terminal style-scrub skips, and 25 failed-closed rows. The runs recorded 6,673 local GPU generations, zero external inference requests, and USD 0.00 external inference API spend. G1/G2 use observed paired digits; G3 places every unavailable pair first in failure and then in success for its bounds.

The receipts do not pin tokenizer revision IDs: those fields are absent or null. The fixed independent-scrubber routes are asymmetric: Gemma scrubs Qwen, Llama, and Mistral; Mistral scrubs Gemma. The pool and receipts contain no prompt-template cluster IDs, so two-way item/template robust errors are not estimable. I did not calculate power because no registered SESOI or effect-size target is available.

No result here is a prospective confirmatory decision. The local plan must be timestamped on OSF before any future run it is meant to govern. Receipt and synthesis hashes, gate details, exact p-values, and bootstrap settings are in [the machine-readable audit](confirmatory_receipts/EXPLORATORY_AUDIT_v9_1.json).
