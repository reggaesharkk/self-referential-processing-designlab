# v9.1 Local-HF Audit Analysis Plan

> **Post-hoc boundary:** I observed the four-slot local-HF results archived at `b154cc8` before the Open-Ended Registration `XU3WA` was registered on 2026-12-01. Applying Gates G1–G3 to those results is a **post-hoc exploratory and sensitivity evaluation**, not a preregistered confirmatory analysis. XU3WA freezes the v9.1 exploratory evaluation recorded at `b154cc8` / `744bb35` and provides the timestamped prospective boundary for local-HF runs executed after 2026-12-01 under the registered definitions.

## OSF record hierarchy and v9.1 filing

I keep the OSF project IDs separate from their registration IDs. The project dates and times below are transcribed from my OSF tracking ledger; it does not specify a time zone.

| Project | Created | Updated | Registration | Notes |
| --- | --- | --- | --- | --- |
| [93DUA](https://osf.io/93dua/) | 14 Sep 2026, 2:02 AM | 18 Sep 2026, 11:29 PM | [37H2Y](https://doi.org/10.17605/OSF.IO/37H2Y), registered 14 Sep, 3:14 AM | Project and DOI-bearing registration. |
| [8YHWF](https://osf.io/8yhwf/) | 17 Sep 2026, 2:07 AM | 24 Sep 2026, 2:42 PM | None; no DOI | Holds the main and Gate 5 work ZIPs. |
| [NV7DZ](https://doi.org/10.17605/OSF.IO/NV7DZ) | 24 Sep 2026, 3:04 PM | 24 Sep 2026, 3:49 PM | [7CWUZ](https://doi.org/10.17605/OSF.IO/7CWUZ), Phase 7 Study; [XU3WA](https://doi.org/10.17605/OSF.IO/XU3WA), Open-Ended, registered 1 Dec 2026 | Parent project for both registrations. |
| [UKZQR](https://osf.io/ukzqr/) | 17 Sep 2026, 5:44 PM | 27 Sep 2026, 10:31 AM | [NRQG7](https://doi.org/10.17605/OSF.IO/NRQG7), registered 24 Sep, 3:31 PM | Project and DOI-bearing registration. |
| [ND4Z2](https://osf.io/nd4z2/) | Not recorded | Not recorded | None; no DOI | Empty placeholder. |

`7CWUZ` is the accepted Phase 7 Study registration under project `NV7DZ`. I registered the Open-Ended Registration `XU3WA` (DOI `10.17605/OSF.IO/XU3WA`) on 2026-12-01 under `NV7DZ`, extending the lineage of `7CWUZ` and foundation registration `37H2Y`. XU3WA freezes the v9.1 exploratory evaluation recorded at `b154cc8` / `744bb35`. Its timestamp is the prospective boundary for local-HF runs executed after 2026-12-01. It does not retroactively change the status of the already-observed `b154cc8` data.

## Parent record and frozen-lock provenance

I verified the project and registration identifiers against my OSF tracking ledger and documented them in OSF_LINKS.md and the root README.md. The accepted Phase 7 Study registration is `7CWUZ`; the Open-Ended v9.1 registration is `XU3WA`. Both sit under consolidated master project `NV7DZ`; I keep the project and registration IDs distinct.

The readiness record documents the recovered MASTER_LOCK_v8_6_3.md SHA-256 as `b3394f637a73ffe835866862d4781cb8928e137c586bd8d79241d9c3713ccbbf`. I verified that recorded digest against the repository docs; the lock itself is not present in this checkout, so I did not recalculate or modify it.

This analysis is an additive v9 local-HF sensitivity plan. It does not rewrite or replace the frozen v8.6.3 protocol or its earlier OSF record.

## Data and outcome definitions

I analyze the four receipt JSONs already included in commit b154cc8, using their existing item-level rows and CONFIRMATORY_SYNTHESIS_v9.json. The locked item-pool SHA-256 is 128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3. The receipts contain 260 terminal rows per slot (1,040 model/item rows), of which 919 completed all stages, 96 ended in terminal style-scrub skips, and 25 failed closed.

For each observed item/slot pair, I define success as **Phase 1 = 1 and Domain 2 = 1**. A pair missing either digit is unavailable for complete-case G1 and G2 estimates. I do not recode a missing digit as zero. G3 addresses those unavailable outcomes with worst-case bounds. The full data contain 876 observed joint successes, 919 observed digit pairs, and 121 unavailable pairs.

## Gate G1 — minimum joint utility

- **Target:** pooled joint 1→1 probability p0 = 0.80; each model slot must meet a 0.70 floor.
- **Estimate:** complete-case joint 1→1 rate among item/slot pairs with both binary digits recorded.
- **Intervals:** report a 95% Wilson score interval and a 95% item-cluster bootstrap percentile interval for the pooled rate and each slot.
- **Decision:** G1 passes only if the pooled item-cluster bootstrap lower bound is at least 0.80 and every slot's bootstrap lower bound is at least 0.70. Wilson intervals are reported as a second interval estimate and do not substitute for the cluster bootstrap decision.
- **Bootstrap:** 10,000 resamples, seed 20260910; sample the 260 item IDs with replacement and carry all four slot records for each sampled item together. Preserve missingness within each sampled item and calculate each replicate's success rate over its observed pairs. Percentiles use linear interpolation at rank (B−1)q.

## Gate G2 — Phase 1 / Domain 2 shift equivalence

- **Estimand:** Δ_shift = P(Domain 2 = 1) − P(Phase 1 = 1), using paired rows with both digits observed. I report the pooled estimate and one estimate for each slot.
- **Equivalence region and alpha:** [-0.05, +0.05], with each one-sided test at α = 0.05.
- **Intervals:** report a 90% item-cluster bootstrap percentile interval using the same 10,000 item resamples and seed as G1.
- **TOST p-values:** calculate both one-sided TOST p-values using an intercept-only item-clustered sandwich standard error for the paired differences, a finite-cluster correction, and a Student-t reference distribution with 259 degrees of freedom. Report each one-sided p-value and their maximum. The TOST decision is equivalent only when both one-sided p-values are below 0.05. I report pooled and per-slot results; the combined G2 gate passes only if the pooled test and all four slot tests pass.
- **Zero-variance case:** if all observed paired differences are identical, report the degenerate interval and the limiting one-sided p-values, and flag that the data provide no observed variation for estimating between-item uncertainty.

## Gate G3 — worst-case missingness floor

- **Outcome:** joint 1→1 success over all requested item/slot pairs.
- **Pooled bound:** with N = 1,040, observed successes S, and unavailable pairs M, report the Manski interval [S/N, (S+M)/N].
- **Decision:** the pooled G3 floor passes if the lower bound is at least 0.75.
- **Slot diagnostics:** also calculate the same bounds over N = 260 for each slot. These are diagnostic bounds; the specified G3 decision is the pooled 1,040-pair floor.

With the archived counts, the pooled bound is expected to be [876/1040, 997/1040]. This count-based bound is not a substitute for the G1 complete-case interval or a claim that unavailable outcomes are missing at random.

## Interpretation and limits

This is explicitly exploratory for commit `b154cc8`; passing a numerical gate here cannot retroactively make the observed runs preregistered. XU3WA provides the timestamped prospective boundary. A local-HF run executed after 2026-12-01 is prospectively governed by these rules only if it follows the definitions, inputs, and analysis version frozen by the registration.

The item pool has no prompt-template identifier, so I cannot estimate two-way item-and-template cluster-robust standard errors from these records. The item-cluster bootstrap and one-way item-clustered TOST calculations do not solve that missing template dimension. The protocol also uses two fixed utility scrubber routes: Gemma scrubs Qwen, Llama, and Mistral, while Mistral scrubs Gemma. I report these fixed routes and do not generalize across a scrubber population.

The saved receipts have model revisions but tokenizer revision fields are absent or null. Therefore exact tokenizer snapshots cannot be independently reconstructed from these receipts. Terminal skips, failed-closed rows, and max-token failures remain visible in the denominators and audit output. I make no post-hoc power claim because no registered SESOI or effect-size target is available for this already-observed dataset.

## Frozen-input boundary

I read, but do not change, the b154cc8 receipt JSONs, the frozen item pool, or any v8.6.3 file. This plan and the evaluator are additive v9.1 audit artifacts. The b154cc8 receipt hashes remain in the final checksum list.