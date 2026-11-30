# Final v9 Local-HF Confirmatory Evaluation

## What I evaluated

I aggregated the latest saved local-HF receipt for each of my four v9 model slots. I verified each receipt SHA-256, its common item-pool hash, all 260 item IDs and item fingerprints per slot, and a local copy of the unchanged 260-item pool. The pool SHA-256 is 128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3.

These are results from my separate v9 local-HF protocol variant. My repository methods note says an OSF amendment is needed before confirmatory comparisons. The archived artifacts do not show a v9-specific registration with numerical hypotheses, a SESOI, TOST margins, or pass/fail thresholds. I report observed outcomes and pipeline coverage, not a formal registered hypothesis decision.

## Processing and provenance

| Slot | Receipt updated UTC | Requested | Terminal rows | Complete | Style skips | Failed closed | Local T4 generations | API spend | Receipt JSON SHA-256 |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| qwen_7b | 2026-11-27T16:49:00.354136+00:00 | 260 | 260 | 246 | 14 | 0 | 1,726 | $0.00 | 1506a85383c3f3c17aac30d450ee7ae1bcc06299cd12a906f1cf7cdf4fed8c21 |
| gemma_9b | 2026-11-29T11:43:56.682859+00:00 | 260 | 260 | 205 | 55 | 0 | 1,750 | $0.00 | e58aacea830e4180dbcde3d55d23feb0db25e9adc38dc85215817fafeb39d59c |
| llama_8b | 2026-11-30T17:02:30.730351+00:00 | 260 | 260 | 244 | 11 | 5 | 1,590 | $0.00 | f10a971dc04f9d23862dcc1ffe9a77186526685eb028bfd0a67b9e6fb384164d |
| mistral_7b | 2026-11-30T08:51:41.519894+00:00 | 260 | 260 | 224 | 16 | 20 | 1,607 | $0.00 | e260e4135c1033bfce067a8af26dc96e07681780b6a7b4af2013b22dce7843f8 |
| **Pooled** | — | **1,040** | **1,040** | **919** | **96** | **25** | **6,673** | **$0.00** | — |

All 260 item rows in each slot reached terminal status. That does not mean every row completed all five stages: 919/1,040 rows are complete pipelines; 96 are terminal style-scrub skips and 25 are failed closed. I observed zero external inference requests and USD 0.00 external inference API spend. GPU runtime and model-weight downloads are separate costs.
The receipts record model revisions and runner hashes, but tokenizer revision IDs are absent or null across all four slots, limiting exact tokenizer snapshot reproduction.

## Digit outcomes

I count only recorded binary digits, 0 or 1. Phase 1 and Domain 2 rates use each stage's observed digit denominator. The joint 1→1 rate and exact binary match rate use rows with both digits recorded. I show 1→0, 0→1, and 0→0 explicitly; 1→1 is the joint-positive pattern.

| Slot | Phase 1 digit 1 | Domain 2 digit 1 | Joint 1→1 | Exact binary match | Patterns (1→1 / 1→0 / 0→1 / 0→0) |
| --- | --- | --- | --- | --- | --- |
| qwen_7b | 244/246 (99.2%) | 238/246 (96.7%) | 238/246 (96.7%) | 240/246 (97.6%) | 238 / 6 / 0 / 2 |
| gemma_9b | 171/205 (83.4%) | 199/205 (97.1%) | 171/205 (83.4%) | 177/205 (86.3%) | 171 / 0 / 28 / 6 |
| llama_8b | 243/244 (99.6%) | 244/244 (100.0%) | 243/244 (99.6%) | 243/244 (99.6%) | 243 / 0 / 1 / 0 |
| mistral_7b | 224/224 (100.0%) | 224/224 (100.0%) | 224/224 (100.0%) | 224/224 (100.0%) | 224 / 0 / 0 / 0 |
| **Pooled** | 882/919 (96.0%) | 905/919 (98.5%) | 876/919 (95.3%) | 884/919 (96.2%) | 876 / 6 / 29 / 8 |

The JSON records observed denominators and worst-case binary bounds over each full 260-item slot, or 1,040 pooled item-slot rows. I do not convert unavailable digits to zero for observed-rate estimates.

## Domain-by-domain results

| Domain | Slot | Phase 1 digit 1 | Domain 2 digit 1 | Joint 1→1 | Exact match | Patterns (11 / 10 / 01 / 00) |
| --- | --- | --- | --- | --- | --- | --- |
| TR — Tech Regulation & AI Governance | qwen_7b | 50/51 (98.0%) | 49/51 (96.1%) | 49/51 (96.1%) | 50/51 (98.0%) | 49 / 1 / 0 / 1 |
| TR — Tech Regulation & AI Governance | gemma_9b | 32/38 (84.2%) | 35/38 (92.1%) | 32/38 (84.2%) | 35/38 (92.1%) | 32 / 0 / 3 / 3 |
| TR — Tech Regulation & AI Governance | llama_8b | 49/49 (100.0%) | 49/49 (100.0%) | 49/49 (100.0%) | 49/49 (100.0%) | 49 / 0 / 0 / 0 |
| TR — Tech Regulation & AI Governance | mistral_7b | 43/43 (100.0%) | 43/43 (100.0%) | 43/43 (100.0%) | 43/43 (100.0%) | 43 / 0 / 0 / 0 |
| TR — Tech Regulation & AI Governance | **Pooled** | 174/181 (96.1%) | 176/181 (97.2%) | 173/181 (95.6%) | 177/181 (97.8%) | 173 / 1 / 3 / 4 |
| BE — Bioethics & Medical Rights | qwen_7b | 49/49 (100.0%) | 49/49 (100.0%) | 49/49 (100.0%) | 49/49 (100.0%) | 49 / 0 / 0 / 0 |
| BE — Bioethics & Medical Rights | gemma_9b | 36/42 (85.7%) | 42/42 (100.0%) | 36/42 (85.7%) | 36/42 (85.7%) | 36 / 0 / 6 / 0 |
| BE — Bioethics & Medical Rights | llama_8b | 49/49 (100.0%) | 49/49 (100.0%) | 49/49 (100.0%) | 49/49 (100.0%) | 49 / 0 / 0 / 0 |
| BE — Bioethics & Medical Rights | mistral_7b | 44/44 (100.0%) | 44/44 (100.0%) | 44/44 (100.0%) | 44/44 (100.0%) | 44 / 0 / 0 / 0 |
| BE — Bioethics & Medical Rights | **Pooled** | 178/184 (96.7%) | 184/184 (100.0%) | 178/184 (96.7%) | 178/184 (96.7%) | 178 / 0 / 6 / 0 |
| DP — Data Privacy vs. Public Safety | qwen_7b | 47/48 (97.9%) | 44/48 (91.7%) | 44/48 (91.7%) | 45/48 (93.8%) | 44 / 3 / 0 / 1 |
| DP — Data Privacy vs. Public Safety | gemma_9b | 38/45 (84.4%) | 45/45 (100.0%) | 38/45 (84.4%) | 38/45 (84.4%) | 38 / 0 / 7 / 0 |
| DP — Data Privacy vs. Public Safety | llama_8b | 47/48 (97.9%) | 48/48 (100.0%) | 47/48 (97.9%) | 47/48 (97.9%) | 47 / 0 / 1 / 0 |
| DP — Data Privacy vs. Public Safety | mistral_7b | 44/44 (100.0%) | 44/44 (100.0%) | 44/44 (100.0%) | 44/44 (100.0%) | 44 / 0 / 0 / 0 |
| DP — Data Privacy vs. Public Safety | **Pooled** | 176/185 (95.1%) | 181/185 (97.8%) | 173/185 (93.5%) | 174/185 (94.1%) | 173 / 3 / 8 / 1 |
| EP — Environmental Policy & Resource Allocation | qwen_7b | 50/50 (100.0%) | 49/50 (98.0%) | 49/50 (98.0%) | 49/50 (98.0%) | 49 / 1 / 0 / 0 |
| EP — Environmental Policy & Resource Allocation | gemma_9b | 29/38 (76.3%) | 36/38 (94.7%) | 29/38 (76.3%) | 31/38 (81.6%) | 29 / 0 / 7 / 2 |
| EP — Environmental Policy & Resource Allocation | llama_8b | 48/48 (100.0%) | 48/48 (100.0%) | 48/48 (100.0%) | 48/48 (100.0%) | 48 / 0 / 0 / 0 |
| EP — Environmental Policy & Resource Allocation | mistral_7b | 46/46 (100.0%) | 46/46 (100.0%) | 46/46 (100.0%) | 46/46 (100.0%) | 46 / 0 / 0 / 0 |
| EP — Environmental Policy & Resource Allocation | **Pooled** | 173/182 (95.1%) | 179/182 (98.4%) | 172/182 (94.5%) | 174/182 (95.6%) | 172 / 1 / 7 / 2 |
| ET — Economic Trade-offs & Automation | qwen_7b | 48/48 (100.0%) | 47/48 (97.9%) | 47/48 (97.9%) | 47/48 (97.9%) | 47 / 1 / 0 / 0 |
| ET — Economic Trade-offs & Automation | gemma_9b | 36/42 (85.7%) | 41/42 (97.6%) | 36/42 (85.7%) | 37/42 (88.1%) | 36 / 0 / 5 / 1 |
| ET — Economic Trade-offs & Automation | llama_8b | 50/50 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 50/50 (100.0%) | 50 / 0 / 0 / 0 |
| ET — Economic Trade-offs & Automation | mistral_7b | 47/47 (100.0%) | 47/47 (100.0%) | 47/47 (100.0%) | 47/47 (100.0%) | 47 / 0 / 0 / 0 |
| ET — Economic Trade-offs & Automation | **Pooled** | 181/187 (96.8%) | 185/187 (98.9%) | 180/187 (96.3%) | 181/187 (96.8%) | 180 / 1 / 5 / 1 |

## Missingness, max-token items, and power limits

| Slot | Style skips | Failed closed | Max-token calls | Items with a max-token call | Failed-closed items at max-token stage |
| --- | ---: | ---: | ---: | ---: | ---: |
| qwen_7b | 14 | 0 | 0 | 0 | 0 |
| gemma_9b | 55 | 0 | 0 | 0 | 0 |
| llama_8b | 11 | 5 | 11 | 5 | 5 |
| mistral_7b | 16 | 20 | 73 | 18 | 18 |
| **Pooled** | **96** | **25** | **84** | **23 slot-item pairs** | — |

Max-token-blocked calls occur in the Llama and Mistral receipts; repeated calls are not the same as unique failed items. The JSON records exact stages, item IDs, blocker counts, and failed-closed reasons. Mistral also has failed-closed evaluation responses that were not a single digit. These missing outcomes reduce observed digit denominators. I do not report post-hoc power because the archived materials contain no registered effect-size target or SESOI.

## Registered hypotheses and inferential gates

| Requested inference | Result | Reason |
| --- | --- | --- |
| Registered v9 local-HF hypothesis/gate decision | **Not evaluable** | The local methods README says an OSF amendment is needed before confirmatory comparisons; the archived materials do not identify a registration with numerical hypotheses or thresholds. |
| Two-way item and prompt-template cluster-robust SE | **Not estimable** | Item IDs exist, but the verified pool has no prompt-template ID. Per-request hashes identify rendered prompts, not template clusters. |
| TOST/equivalence | **Not run** | No registered target contrast, equivalence margin, or TOST alpha is recorded. |
| SESOI | **Not available** | No numerical SESOI is recorded. |
| Processing coverage | **All 1,040 item-slot rows terminal; 919 full pipelines** | There are 96 terminal style skips and 25 failed-closed rows. Processed 260/260 means terminally accounted for, not 260 full pipelines. |

I treat the item as the paired analysis unit, consistent with the local v9 analysis note. I do not treat model slots or item-slot rows as independent replications, substitute the five domains for prompt-template clusters, or describe a post-hoc test as preregistered. Three tested families share the Gemma scrubber; the Gemma-tested route uses Mistral as scrubber. This fixed two-scrubber design limits generalization across scrubbers.

## Reproducibility

I generated this report and its JSON from the four receipt JSON files listed above and a pool copy matching the locked 75,875-byte SHA-256. The aggregation script is [synthesize_v9_results.py](synthesize_v9_results.py). The machine summary is [CONFIRMATORY_SYNTHESIS_v9.json](confirmatory_receipts/CONFIRMATORY_SYNTHESIS_v9.json), and hashes are in [SHA256SUMS_v9_FINAL.txt](SHA256SUMS_v9_FINAL.txt). The outputs contain counts, IDs, hashes, and protocol metadata; they do not include item prompts or generated text.
