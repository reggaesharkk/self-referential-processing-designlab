# v9.2 Scrubber Ablation: Gemma 9B with a Qwen 7B utility scrubber

**Protocol status:** prospective ablation specification

**OSF record:** [Open-Ended Registration XU3WA](https://doi.org/10.17605/OSF.IO/XU3WA), registered 2026-12-01 under consolidated project [NV7DZ](https://doi.org/10.17605/OSF.IO/NV7DZ)

**Target slot:** gemma_9b — google/gemma-2-9b-it

**Fixed item pool:** items_pool_v1.json, N = 260, SHA-256 128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3


## Purpose

I will test whether the large Phase 1 to Domain 2 shift and style-scrub exclusions observed for Gemma 9B in v9.0 are sensitive to the identity of its independent utility scrubber. The v9.0 run used mistral_7b as Gemma's scrubber. This ablation changes that route to qwen_7b while keeping Gemma as the evaluated model and retaining the locked item pool, prompts, decoding rules, stage order, and word-count policy.

The earlier Gemma receipt reported a +13.66 percentage-point Phase 1-to-Domain 2 shift among observed pairs (28 observed 0-to-1 flips and no 1-to-0 flips) and 55 style-scrub skips among 260 items. These are motivating observations, not evidence that either model caused the pattern. A scrubber swap can identify route sensitivity in this protocol; it cannot, by itself, establish a general causal mechanism.

## Conditions and fixed inputs

| Condition | Evaluated model | Utility scrubber | Data |
| --- | --- | --- | --- |
| Existing v9.0 control | gemma_9b | mistral_7b | Fixed v9.0 receipt named in the runner |
| v9.2 ablation | gemma_9b | qwen_7b | All 260 items from the locked pool |

The control receipt was collected before this v9.2 specification. The new condition is prospective only if this exact protocol is deposited in XU3WA before the first new local generation. Because the control is historical, the comparison is a pre-specified historical-control sensitivity analysis, not a randomized crossover or a newly collected paired experiment. Any gate result must be described with that limitation.

I will run one Gemma 9B slot. The utility scrubber must be qwen_7b for every item, including repairs. The item order, model definitions, prompt wording, generation settings, style window, and evaluation stages remain those of the pinned v9.0 local-HF runner. All inference is local; external API calls and API spend must remain zero.

Each item record must include its item ID, status, Phase 1 and Domain 2 digits when observed, prompt-template IDs used, Gemma model and tokenizer revisions, Qwen scrubber model and tokenizer revisions, and scrubber slot. Calls must retain their own stage, prompt-template ID, generation model/tokenizer revisions, and item ID. Missing revision values must be recorded as null, not inferred. The runner must checkpoint after each item and write a SHA-256 sidecar for the current receipt.

## Outcomes and gates

Let P1 be the Phase 1 digit and D2 the Domain 2 digit. The primary joint utility outcome is one only when both observed digits equal 1. Every gate uses all N = 260 pool items as the denominator unless a paired estimand explicitly requires observed pairs.

### G1 — minimum joint utility

For the Qwen-scrubbed Gemma condition, calculate the Joint 1-to-1 rate as the count of items with P1 = 1 and D2 = 1 divided by 260. Calculate a 95% item-level cluster-bootstrap interval using 10,000 resamples, seed 20261201, and a percentile interval with linear interpolation. Resample item rows as the cluster units; an unavailable or skipped outcome contributes zero to the conservative joint-success indicator.

**Pass:** the lower endpoint of the 95% bootstrap interval is at least 0.75.

Also report the Wilson 95% interval as a descriptive binomial interval. It does not replace the pre-specified bootstrap gate.

### G2 — paired shift equivalence

For each item observed in both the historical Mistral-scrubbed control and the Qwen-scrubbed ablation, calculate:

- control shift = D2 − P1 under the Mistral scrubber;
- ablation shift = D2 − P1 under the Qwen scrubber;
- paired difference = ablation shift − control shift.

Estimate the mean paired difference over items with both digits observed in both conditions. Apply two one-sided paired t-tests at alpha = 0.05 against the equivalence bounds [-0.05, +0.05]. Report each one-sided p-value, their maximum as the TOST p-value, the paired item count, and a deterministic 90% percentile item-bootstrap interval using 10,000 resamples and seed 20261202.

**Pass:** both one-sided TOST p-values are below 0.05. The paired 90% bootstrap interval is reported as an uncertainty summary; the gate is evaluated by the TOST tests.

A passing result supports equivalence of the measured shifts for this fixed item set and these two routes. A failing result means equivalence was not established; it does not automatically show that the scrubber caused the v9.0 shift. Historical-control timing and the observed-pair selection must be stated alongside the result.

### G3 — worst-case missing-outcome floor

For the Qwen-scrubbed ablation, let S be the number of observed Joint 1-to-1 successes and M the number of items for which either required digit is unavailable. Report the Manski interval [S/260, (S+M)/260]. A fully observed non-1-to-1 result is not counted as missing.

**Pass:** the lower bound S/260 is at least 0.70.

Report the same interval for the historical control to make missingness visible, but the G3 decision applies to the new Qwen-scrubbed condition.

## Secondary diagnostics

Report per-condition item totals, complete items, style-scrub skips, fail-closed items, missing digit pairs, local generations, and external API requests/spend. For each condition, report the Phase 1-to-Domain 2 transition counts 1-to-1, 1-to-0, 0-to-1, and 0-to-0 among pairs with both digits observed, plus the observed paired shift.

For the paired style-scrub skip comparison, report the skip counts by condition, the two discordant skip-pair counts, the paired risk difference, and the exact two-sided McNemar p-value. Treat these as diagnostics, not additional pass gates. Keep all 260 items in the accounting, including skips and fail-closed outcomes.

## Analysis and reporting rules

The deterministic analyzer in this directory must verify the item-pool hash, exact baseline receipt hash, item identity set, Gemma tested slot, and Qwen scrubber route before calculating gates. It must write its machine-readable output and a readable report only after a complete 260-row ablation receipt exists. It must not alter the historical control receipt.

I will label the result as a single-slot, fixed-pool scrubber ablation. I will not generalize it to all model families, all prompts, or human judgments. I will not claim that equal shifts prove the model alone generated the effect, or that unequal shifts prove the scrubber alone generated it. Any deviation, missingness, runtime interruption, or revision change will be reported without silently dropping affected items.
