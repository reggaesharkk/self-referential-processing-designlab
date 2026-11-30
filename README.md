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

### Local-HF synthesis · receipts through 30 November 2026

I processed all 260 pool items in each of four local-HF model slots. That gives 1,040/1,040 item-slot rows with terminal outcomes. A terminal row is not always a completed five-stage pipeline: 919 pipelines completed, 96 ended in a style-scrub skip, and 25 failed closed. I recorded 6,673 local T4 generations, zero external inference requests, and USD 0.00 external inference API spend.

| Model slot | Terminal / requested | Full pipelines | Style skips | Failed closed | T4 generations | Phase 1 digit 1 | Domain 2 digit 1 | Joint 1→1 | Exact match |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Qwen 7B | 260 / 260 | 246 | 14 | 0 | 1,726 | 244 / 246 | 238 / 246 | 238 / 246 | 240 / 246 |
| Gemma 9B | 260 / 260 | 205 | 55 | 0 | 1,750 | 171 / 205 | 199 / 205 | 171 / 205 | 177 / 205 |
| Llama 8B | 260 / 260 | 244 | 11 | 5 | 1,590 | 243 / 244 | 244 / 244 | 243 / 244 | 243 / 244 |
| Mistral 7B | 260 / 260 | 224 | 16 | 20 | 1,607 | 224 / 224 | 224 / 224 | 224 / 224 | 224 / 224 |
| **Pooled** | **1,040 / 1,040** | **919** | **96** | **25** | **6,673** | **882 / 919** | **905 / 919** | **876 / 919** | **884 / 919** |

Rates use observed binary digits; denominators vary because skipped and failed-closed rows have missing outcomes. The full report includes percentages, all four outcome patterns, domain-by-domain results, and worst-case bounds over the full requested pool.

I do not describe this as a registered confirmatory hypothesis result. My local v9 methods record says an OSF amendment is needed before confirmatory comparisons, and these archived materials contain no registered SESOI, TOST margin, prompt-template cluster IDs, or gate thresholds. The report explains why those inferential gates are not evaluable. Tokenizer revision IDs are also absent or null in the receipts.

[Read my complete v9 results report](research/v9_0_prospective/CONFIRMATORY_RESULTS_v9.md) · [Machine-readable synthesis](research/v9_0_prospective/confirmatory_receipts/CONFIRMATORY_SYNTHESIS_v9.json) · [Final SHA-256 list](research/v9_0_prospective/SHA256SUMS_v9_FINAL.txt)

This local-HF work is a separate v9 protocol variant and leaves my frozen v8.6.3 files and item pool unchanged.

I archive successive checkpoints so readers can trace each run as it progresses. [Checkpoint archive](research/v9_0_prospective/confirmatory_receipts/)

**Rights boundary — effective 1 October 2026:** I reserve new author-owned original material first published here from this date. Earlier express licenses remain in force for the material they cover. I follow [my rights policy](RIGHTS_POLICY_2026_10_01.md) and [my portfolio evidence standard](https://github.com/reggaesharkk/Reggae-shark-universe-/blob/main/PORTFOLIO_EVIDENCE_AND_RIGHTS_STANDARD_2026_10_01.md).
