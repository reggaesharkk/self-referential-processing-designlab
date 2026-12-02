# v9.2 run 1 — Gemma 9B with the Qwen 7B scrubber

I ran the prospective scrubber-swap condition on the locked 260-item pool. Gemma 9B remained the evaluated model; Qwen 7B rewrote its answers in the style-scrub stage. The run used a local Tesla T4 backend and made no external API requests.

## What the receipt records

- **Pool:** 260 requested; pool SHA-256 128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3.
- **Item rows:** 260 terminal item records: 7 complete pipelines, 253 skipped_due_to_style_scrub_range, and 0 failed-closed items.
- **Generations:** 1,828 local model generations.
- **External API use:** 0 requests; **$0.00** spend.
- **Checkpoint time:** 2026-12-02T14:00:24.899959+00:00.
- **Execution status:** completed_with_item_failures; the runner returned exit code 2 because the full pipeline did not complete for all items. The checkpoint still contains all 260 item records.

The 253 skips have no paired digit outcomes. They are missing outcomes, not negative answers.

## Outcomes and pre-specified gates

Among the 7 complete pipelines, the Phase 1 → Domain 2 transitions were 4 1→1, 3 1→0, 0 0→1, and 0 0→0. That is 4 joint 1→1 outcomes out of the full denominator of 260 (1.54%). The observed shift among the seven complete pairs was −42.86 percentage points; it is highly selected by the style-scrub skips and should not be read as a full-pool shift estimate.

| Gate | Result | Decision |
| --- | --- | --- |
| G1 — joint 1→1 rate; 95% item-bootstrap CI | 4/260 = 1.54%; CI [0.38%, 3.08%]; required lower bound ≥75% | **Fail** |
| G2 — paired shift equivalence within ±5 percentage points | 6 items paired across both routes; mean difference −66.67 pp; TOST p-values 0.9382 and 0.0421; 90% bootstrap CI [−116.67, −16.67] pp | **Fail; equivalence not established** |
| G3 — Manski joint-rate bounds | [1.54%, 98.85%]; required lower bound ≥70% | **Fail** |

The historical Gemma/Mistral control had 205 complete pipelines and 55 style skips. The paired skip diagnostic found 199 ablation-only skips, 1 control-only skip, 54 skips in both, and 6 items with neither skip (exact two-sided McNemar p = 2.50×10⁻⁵⁸). This is a strong operational difference between the two archived routes for this pool. The control is historical, not randomized, and only six items have digit outcomes in both routes; this result therefore does not establish which model caused the earlier shift or a general causal mechanism.

## Provenance and files

The source ZIP is preserved unchanged. Its embedded checksums, the receipt sidecar, and the pool hash were verified before analysis. The runner metadata identifies source commit cfcf3bf84c8da06c646cc300b4b7964115d1aa8f, runner SHA-256 7f706c1aa073703c67a72b9d58cdd74aba3d3c109b7bbccdad2ad02817da7261, and SAP SHA-256 b6ad844488d59e1a6de519ec33d1a0a86fbc9bf864e12f27d0addbe27664804d. The metadata records the OSF SAP timestamp as operator-supplied (2026-12-01T11:50:00Z); this analysis does not independently verify that timestamp.

- The ZIP is the original downloaded package, including the complete JSON checkpoint, pool copy, log, metadata, and source checksums.
- The JSON sidecar is the checksum for the checkpoint inside the ZIP.
- run_metadata.json and the resume log are extracted copies from the source ZIP.
- ANALYSIS.md and ANALYSIS.json are output from analyze_scrubber_ablation_v9_2.py against the pinned historical control.
- SHA256SUMS.txt hashes the files in this run folder, excluding the manifest itself.

Source ZIP SHA-256: ee858215c42cde1d4ff968dee1fee32b54807a05d632fdb6247b2f1e35a55a3c. Receipt JSON SHA-256: 91ca30f71c6222f87cb36d59c9016a7b1a991e8ec394482b6720fcbc8decd412.