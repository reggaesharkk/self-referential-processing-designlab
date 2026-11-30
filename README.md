# Self-Referential Processing Design Lab

I’m Prince Upadhyay. I study a question about how language models judge answers: **does a model evaluate an answer differently when it wrote that answer itself?** Recognizable wording can complicate that comparison. A model might respond to a familiar writing style even when two answers convey the same information.

## How I study the question

I separate three questions that are easy to confuse. Can I measure a difference reliably? Can I change an answer’s style while keeping it useful? And does authorship affect the model’s judgment?

I used simulations to tackle the first question. In Phase 7, I set the size of the authorship effect myself, including a condition with zero effect, then checked how well two statistical models recovered it. I locked the comparison before running 4,000 fits. One model met my criteria for further study. [Phase 7 design lock](research/phase7/phase7_design_lock.md) · [Technical report](research/phase7/final_release/DesignLab_Phase7_Final_Technical_Report_v1.0.md)

My current v9 experiment tackles the second question. I collect an answer, make a small wording change, and give it to a **different model family** to rewrite in a neutral style. The original model then makes two yes/no judgments: is the rewrite still useful, and did it remove noticeable style while preserving utility? I keep the original item, the roles of the models, and the outcome of each stage linked in the run record. These checks tell me how well the procedure works before I draw conclusions about authorship. [v9 method and analysis rules](research/v9_0_prospective/README.md)

## My master lock and research record

**My frozen protocol is recorded in `MASTER_LOCK_v8_6_3.md`.** It is the reference for what I specified in advance. My readiness audit records the recovered lock’s SHA-256 as `b3394f637a73ffe835866862d4781cb8928e137c586bd8d79241d9c3713ccbbf`. I keep the consolidated research record on OSF alongside the earlier foundation. [Consolidated OSF record](https://osf.io/nv7dz/) · [Original foundation](https://osf.io/37h2y/) · [Master-lock verification record](research/v8_6_3_readiness/README.md)

Collection under v8.6.3 is paused. I pinned all 12 open-weight model sources, but the audit still required final model deployments, closed-provider snapshot evidence, endpoint checks, and a locked runtime. I track the later v9 work under its own model and analysis rules.

## My live v9 work

I recorded five Pilot B runs, one 50-item Pilot A run, and one partial OpenRouter confirmatory run. Pilot B passed all four model slots on its five-item slice. The OpenRouter run stopped making successful requests after a credit error. I keep the per-run counts, costs, and receipts in the [accountability ledger](research/v9_0_prospective/provenance_2026_11_26/run_count_summary.json).

### Local GPU checkpoints · 30 November 2026

I am processing the same 260 items with each of four model families. Across my current checkpoints, I have processed **913 of 1,040 model/item pairs**. The archived item rows record 800 complete pipelines, 22 failed-closed items, and 91 style-scrub skips. I recorded 5,900 local T4 generations and USD 0.00 in external inference API spend.

| Tested family | Processed | Complete | Skipped | Remaining | Generations |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen 7B | 260 | 246 | 14 | 0 | 1,726 |
| Gemma 9B | 260 | 205 | 55 | 0 | 1,750 |
| Llama 8B | 133 | 125 | 6 | 127 | 817 |
| Mistral 7B | 260 | 224 | 16 | 0 | 1,607 |

I processed all 260 Mistral items through ET_52. The final checkpoint records 224 complete pipelines, 16 terminal style-scrub skips, and 20 failed-closed items. Its `run_status` is `completed_with_item_failures` and `complete_pipeline` is false. The receipt reports a resume source hash different from my previously archived latest Mistral checkpoint. I documented the source hash and record differences in [my checkpoint notes](research/v9_0_prospective/confirmatory_receipts/2026-11-30_local_hf_mistral_7b_final/CHECKPOINT_NOTES.md). The run used 1,607 local T4 generations, with USD 0.00 external inference spend and no external HTTP requests. [Mistral final result, checkpoint, and SHA-256 manifest](research/v9_0_prospective/confirmatory_receipts/2026-11-30_local_hf_mistral_7b_final/)

I processed all 260 items in the Gemma slot through EP_52. The checkpoint records 205 complete pipelines, 55 terminal style-scrub skips, and 0 failed-closed items. All items reached a terminal status, though 55 skipped items mean the slot does not have 260 complete pipelines. The run used 1,750 local T4 generations, with USD 0.00 external inference spend and no external HTTP requests. [Gemma final checkpoint and SHA-256 manifest](research/v9_0_prospective/confirmatory_receipts/2026-11-29_local_hf_gemma_9b_final/); [checkpoint notes](research/v9_0_prospective/confirmatory_receipts/2026-11-29_local_hf_gemma_9b_final/CHECKPOINT_NOTES.md)

I advanced the Llama 8B slot to 133/260 items through DP_29. Its item-level rows record 125 complete pipelines, 6 terminal style-scrub skips, and 2 failed-closed items across 817 local T4 generations. The slot remains in progress with no external API requests or spend. This checkpoint continues the prior 72-item / 443-call receipt. [Llama checkpoint and SHA-256 manifest](research/v9_0_prospective/confirmatory_receipts/2026-11-30_local_hf_llama_8b_part2/); [checkpoint notes](research/v9_0_prospective/confirmatory_receipts/2026-11-30_local_hf_llama_8b_part2/CHECKPOINT_NOTES.md)

I archive successive checkpoints so readers can trace each run as it progresses. [Checkpoint archive](research/v9_0_prospective/confirmatory_receipts/)

**Rights boundary — effective 1 October 2026:** I reserve new author-owned original material first published here from this date. Earlier express licenses remain in force for the material they cover. I follow [my rights policy](RIGHTS_POLICY_2026_10_01.md) and [my portfolio evidence standard](https://github.com/reggaesharkk/Reggae-shark-universe-/blob/main/PORTFOLIO_EVIDENCE_AND_RIGHTS_STANDARD_2026_10_01.md).
