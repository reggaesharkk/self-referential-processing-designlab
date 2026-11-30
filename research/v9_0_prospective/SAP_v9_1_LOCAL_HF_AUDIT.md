# v9.1 Local-HF Audit Analysis Plan

> **Post-hoc boundary:** The four-slot local-HF results archived at commit b154cc8 had already been observed before I wrote this plan. Applying Gates G1–G3 to those results is a **post-hoc exploratory and sensitivity evaluation**, not a preregistered confirmatory analysis. I will treat the OSF registration timestamp for this plan as the prospective boundary: only runs collected after the plan is timestamped on OSF may be described as prospectively governed by these gates. This local file and its Git commit do not themselves create an OSF timestamp.

## Parent record and frozen-lock provenance

I verified the following identifiers from the repository's existing OSF_LINKS.md, root README.md, and research/v8_6_3_readiness/README.md:

- Parent OSF record documented as the **consolidated master**: OSF.IO/NV7DZ, DOI 10.17605/OSF.IO/NV7DZ.
- Original foundation record: OSF.IO/37H2Y, DOI 10.17605/OSF.IO/37H2Y.
- A distinct OSF registration identifier is **not separately stated** in those repository documents. I do not relabel the consolidated-master record ID as a registration ID.
- The readiness record documents the recovered MASTER_LOCK_v8_6_3.md SHA-256 as  b3394f637a73ffe835866862d4781cb8928e137c586bd8d79241d9c3713ccbbf. I verified that recorded digest against the repository docs; the lock itself is not present in this checkout, so I did not recalculate or modify it.

This analysis is an additive v9 local-HF sensitivity plan. It does not amend, reproduce, or replace the frozen v8.6.3 protocol or its OSF record.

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

This is explicitly exploratory for commit b154cc8; passing a numerical gate here cannot retroactively make the observed runs preregistered. A future run is prospectively governed by this plan only after an OSF timestamp exists and the registration identifies the same gates, inputs, and analysis version before data collection.

The item pool has no prompt-template identifier, so I cannot estimate two-way item-and-template cluster-robust standard errors from these records. The item-cluster bootstrap and one-way item-clustered TOST calculations do not solve that missing template dimension. The protocol also uses two fixed utility scrubber routes: Gemma scrubs Qwen, Llama, and Mistral, while Mistral scrubs Gemma. I report these fixed routes and do not generalize across a scrubber population.

The saved receipts have model revisions but tokenizer revision fields are absent or null. Therefore exact tokenizer snapshots cannot be independently reconstructed from these receipts. Terminal skips, failed-closed rows, and max-token failures remain visible in the denominators and audit output. I make no post-hoc power claim because no registered SESOI or effect-size target is available for this already-observed dataset.

## Frozen-input boundary

I read, but do not change, the b154cc8 receipt JSONs, the frozen item pool, or any v8.6.3 file. This plan and the evaluator are additive v9.1 audit artifacts. The b154cc8 receipt hashes remain in the final checksum list.