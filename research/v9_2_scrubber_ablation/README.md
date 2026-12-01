# My v9.2 scrubber ablation

I am adding one prospective experiment to isolate a specific design choice in my v9.0 local-HF pipeline: which independent model rewrites Gemma 9B's answer before Gemma evaluates it.

In v9.0, Gemma 9B used Mistral 7B as its utility scrubber. The stored Gemma result had 55 style-scrub skips in the 260-item pool and a +13.66 percentage-point Phase 1-to-Domain 2 shift among observed pairs, including 28 transitions from 0 to 1. Those results prompted this question; they do not show which model caused the pattern.

In v9.2, I keep Gemma 9B as the evaluated model and switch its independent scrubber to Qwen 7B. I keep the same 260-item pool, pool hash, stages, prompt wording, deterministic generation policy, and 45-to-55 word scrub requirement. This folder contains the protocol, the adapter that applies the route change in memory, and an analyzer for the pre-specified gates.

## What the experiment can tell me

The run compares two routes on the same item IDs:

| Route | Evaluator and answer model | Independent utility scrubber |
| --- | --- | --- |
| Existing v9.0 control | Gemma 9B | Mistral 7B |
| New v9.2 condition | Gemma 9B | Qwen 7B |

If the measured shifts are equivalent, that is evidence that the shift was stable across these two scrubber routes for this fixed setup. If they differ, the result shows route sensitivity that deserves follow-up. Neither result proves a universal causal explanation. The control is a historical receipt, so this is not a randomized crossover.

## The three pre-specified gates

- **G1, joint utility:** The 95% item-bootstrap lower confidence limit for the rate of items receiving 1 on both Phase 1 and Domain 2 must be at least 0.75. All 260 items remain in the denominator.
- **G2, shift equivalence:** Compare each item's Domain 2 minus Phase 1 shift under the new route with the same item's shift under the historical route. Two one-sided paired t-tests must both pass at alpha 0.05 within the [-0.05, +0.05] equivalence range.
- **G3, missing-data floor:** The lower Manski bound for the new route's joint 1-to-1 rate, counting unavailable outcomes against success across all 260 items, must be at least 0.70.

The full estimands, intervals, seeds, missingness definitions, and limitations are in SAP_v9_2_SCRUBBER_ABLATION.md.

## Run only after the protocol is timestamped

The SAP references OSF Open-Ended Registration XU3WA under NV7DZ. Before any model generation, add this exact SAP file to that registration and record its actual OSF file timestamp. The runner asks for the SAP file SHA-256 and that timestamp before it will execute. It records those values as an operator attestation; it does not contact OSF or independently verify the upload.

The runner is dry-run by default. Supply the local, verified 260-item pool file explicitly. It writes one item checkpoint at a time under receipts and maintains a matching SHA-256 sidecar. Its only model-generation path is the local Hugging Face backend; it does not read API keys or send provider requests.

For Gemma tokenizers that reject a `system` role, the v9.2 adapter applies a compatibility fallback in memory: it preserves the complete system instructions and first user message, then places both into the first user turn with clear labels. The run receipt records each call where that fallback was attempted and succeeded. This adapts prompt formatting only; it does not change the instruction or user text. The frozen v9.0 source remains hash-pinned and untouched.

Example dry run from the repository root:

    python research/v9_2_scrubber_ablation/run_scrubber_ablation_v9_2.py --items items_pool_v1.json

After the SAP has been uploaded and its file digest and UTC timestamp recorded, execution is explicitly enabled:

    python research/v9_2_scrubber_ablation/run_scrubber_ablation_v9_2.py --items items_pool_v1.json --execute --osf-sap-sha256 YOUR_SAP_SHA256 --osf-sap-registered-utc 2026-12-01T12:00:00Z

Replace the example timestamp with the actual timestamp shown by OSF. The runner rejects a timestamp before 2026-12-01, a future timestamp, or a digest that does not match the local SAP. It requires a CUDA GPU with at least 14 GiB VRAM, as the reused v9.0 backend does. A run has not been executed by preparing this folder.

## Files

- SAP_v9_2_SCRUBBER_ABLATION.md — protocol and gates.
- run_scrubber_ablation_v9_2.py — additive adapter; it imports the frozen v9.0 dispatcher and patches the local-HF route in memory.
- analyze_scrubber_ablation_v9_2.py — validates and analyzes a completed ablation receipt against the pinned v9.0 control.
- receipts/README.md — receipt naming and provenance rules.
- MANIFEST_SHA256.txt — hashes of the files in this additive package, excluding the manifest itself.

The v9.0 code, receipts, frozen v8.6.3 files, and item-pool file are inputs only and are not modified by this package.
