# Self-Referential Processing Design Lab

I’m Prince Upadhyay. I study a question about how language models judge answers: **does a model evaluate an answer differently when it wrote that answer itself?** Recognizable wording can complicate that comparison. A model might respond to a familiar writing style even when two answers convey the same information.

## How I study the question

I separate three questions that are easy to confuse. Can I measure a difference reliably? Can I change an answer’s style while keeping it useful? And does authorship affect the model’s judgment?

I used simulations to tackle the first question. In Phase 7, I set the size of the authorship effect myself, including a condition with zero effect, then checked how well two statistical models recovered it. I locked the comparison before running 4,000 fits. One model met my criteria for further study. [Phase 7 design lock](research/phase7/phase7_design_lock.md) · [Technical report](research/phase7/final_release/DesignLab_Phase7_Final_Technical_Report_v1.0.md)

My current v9 experiment tackles the second question. I collect an answer, make a small wording change, and give it to a **different model family** to rewrite in a neutral style. The original model then makes two yes/no judgments: is the rewrite still useful, and did it remove noticeable style while preserving utility? I keep the original item, the roles of the models, and the outcome of each stage linked in the run record. These checks tell me how well the procedure works before I draw conclusions about authorship. [v9 method and analysis rules](research/v9_0_prospective/README.md)

## My master lock and research record

**My frozen protocol is recorded in `MASTER_LOCK_v8_6_3.md`.** It is the reference for what I specified in advance. My readiness audit records the recovered lock’s SHA-256 as `b3394f637a73ffe835866862d4781cb8928e137c586bd8d79241d9c3713ccbbf`. [Master-lock verification record](research/v8_6_3_readiness/README.md) · [My full OSF project and registration trail](OSF_LINKS.md)

### My OSF project and registration trail

I keep five project records distinct from their registrations. The dates and times below come from my OSF tracking ledger; it does not record a time zone.

| Project | Created | Updated | Registration | What it records |
| --- | --- | --- | --- | --- |
| [93DUA](https://osf.io/93dua/) | 14 Sep 2026, 2:02 AM | 18 Sep 2026, 11:29 PM | [37H2Y](https://doi.org/10.17605/OSF.IO/37H2Y), registered 14 Sep, 3:14 AM | DOI-bearing registration. |
| [8YHWF](https://osf.io/8yhwf/) | 17 Sep 2026, 2:07 AM | 24 Sep 2026, 2:42 PM | None; no DOI | Main ZIP and Gate 5 work ZIP archive. |
| [NV7DZ](https://doi.org/10.17605/OSF.IO/NV7DZ) | 24 Sep 2026, 3:04 PM | 24 Sep 2026, 3:49 PM | [7CWUZ](https://doi.org/10.17605/OSF.IO/7CWUZ), Phase 7 Study; [XU3WA](https://doi.org/10.17605/OSF.IO/XU3WA), Open-Ended, registered 1 Dec 2026 | Consolidated master project and parent of both registrations. |
| [UKZQR](https://osf.io/ukzqr/) | 17 Sep 2026, 5:44 PM | 27 Sep 2026, 10:31 AM | [NRQG7](https://doi.org/10.17605/OSF.IO/NRQG7), registered 24 Sep, 3:31 PM | DOI-bearing registration. |
| [ND4Z2](https://osf.io/nd4z2/) | Not recorded | Not recorded | None; no DOI | Empty placeholder. |

I identify `7CWUZ` as my accepted Phase 7 Study registration under `NV7DZ`. I registered the Open-Ended Registration [XU3WA](https://doi.org/10.17605/OSF.IO/XU3WA) under `NV7DZ` on 2026-12-01. It extends the lineage of `7CWUZ` and foundation registration `37H2Y`, freezes the v9.1 exploratory evaluation at commits `b154cc8` and `744bb35`, and sets the timestamped prospective boundary for local-HF runs executed after 2026-12-01. It does not retroactively make the earlier results prospective. [v9.1 analysis plan](research/v9_0_prospective/SAP_v9_1_LOCAL_HF_AUDIT.md)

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

I do not describe the runs archived at `b154cc8` as preregistered results: they were observed before XU3WA was registered. XU3WA freezes the v9.1 exploratory evaluation recorded at `b154cc8` / `744bb35`; applying G1–G3 to those results remains post-hoc exploratory/sensitivity analysis. Its timestamped prospective boundary applies to local-HF runs executed after 2026-12-01 under the registered definitions. The archived receipts also lack prompt-template cluster IDs, and tokenizer revision IDs are absent or null.

[Read my complete v9 results report](research/v9_0_prospective/CONFIRMATORY_RESULTS_v9.md) · [Machine-readable synthesis](research/v9_0_prospective/confirmatory_receipts/CONFIRMATORY_SYNTHESIS_v9.json) · [Final SHA-256 list](research/v9_0_prospective/SHA256SUMS_v9_FINAL.txt)

### v9.2 scrubber-swap ablation · run 1 · 2 December 2026

I kept Gemma 9B as the evaluated model and changed its independent style scrubber from Mistral 7B to Qwen 7B. The run recorded 260 item rows, but only 7 completed the full pipeline; 253 ended in the style-range skip. It used 1,828 local T4 generations, made no external API requests, and cost $0.00 in external API spend.

| Measure | Run 1 |
| --- | ---: |
| Complete pipelines | 7 / 260 |
| Style-range skips | 253 / 260 |
| Failed-closed items | 0 |
| Joint Phase 1 and Domain 2 1→1 | 4 / 260 (1.54%) |
| Transitions among the 7 completed items | 4 1→1, 3 1→0, 0 0→1, 0 0→0 |
| Pre-specified gates passed | 0 / 3 |

G1 failed (95% item-bootstrap interval for joint 1→1: 0.38%–3.08%; required lower end ≥75%). G2 failed (only 6 items had paired outcomes in both routes; equivalence within ±5 percentage points was not established). G3 failed (Manski bounds 1.54%–98.85%; the lower end is below 70%). The 253 skipped items are missing digit outcomes, not negative answers. This run shows that the Gemma/Qwen route was not operationally usable for the planned full-pool comparison. Since the Mistral control is historical and only six items have paired digit outcomes across routes, this does not establish which model caused the earlier v9.0 pattern.

[Read the run 1 summary](research/v9_2_scrubber_ablation/receipts/2026-12-02_run_1_completed_with_style_skips/RUN_SUMMARY.md) · [Detailed v9.2 overview and gate results](research/v9_2_scrubber_ablation/README.md) · [Machine-readable analysis](research/v9_2_scrubber_ablation/receipts/2026-12-02_run_1_completed_with_style_skips/ANALYSIS.json) · [Archived source ZIP](research/v9_2_scrubber_ablation/receipts/2026-12-02_run_1_completed_with_style_skips/v9_2_gemma_9b_qwen_scrubber_resumed_20261202T121036.891835Z.zip)

This local-HF work is a separate v9 protocol variant and leaves my frozen v8.6.3 files and item pool unchanged.

I archive successive checkpoints so readers can trace each run as it progresses. [Checkpoint archive](research/v9_0_prospective/confirmatory_receipts/)

**Rights boundary — effective 1 October 2026:** I reserve new author-owned original material first published here from this date. Earlier express licenses remain in force for the material they cover. I follow [my rights policy](RIGHTS_POLICY_2026_10_01.md) and [my portfolio evidence standard](https://github.com/reggaesharkk/Reggae-shark-universe-/blob/main/PORTFOLIO_EVIDENCE_AND_RIGHTS_STANDARD_2026_10_01.md).
