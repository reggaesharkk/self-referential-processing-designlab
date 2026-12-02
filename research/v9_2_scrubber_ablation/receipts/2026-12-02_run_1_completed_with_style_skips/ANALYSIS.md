# v9.2 scrubber ablation analysis

I compare the existing Gemma 9B / Mistral 7B control with the Gemma 9B / Qwen 7B ablation on the same 260 item IDs.

The control is historical. This is a sensitivity comparison, not a randomized crossover or proof of a universal causal mechanism.

- Pool SHA-256: 128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3
- Control receipt SHA-256: e58aacea830e4180dbcde3d55d23feb0db25e9adc38dc85215817fafeb39d59c
- Ablation receipt SHA-256: 91ca30f71c6222f87cb36d59c9016a7b1a991e8ec394482b6720fcbc8decd412

## Condition accounting

| Condition | Complete | Style skips | Failed closed | Missing digit pairs | Joint 1-to-1 | Observed shift | Local generations | External API requests |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gemma + Mistral control | 205 | 55 | 0 | 55 | 171/260 | 13.66% | 1750 | 0 |
| Gemma + Qwen ablation | 7 | 253 | 0 | 253 | 4/260 | -42.86% | 1828 | 0 |

## Gates

- **G1:** 4/260 joint 1-to-1 (1.54%); item-bootstrap 95% CI [0.38%, 3.08%]; pass = False.
- **G2:** paired n = 6; mean paired shift difference = -66.67%; TOST p-values = 0.9382256373147879, 0.042122512420096556; bootstrap 90% CI [-116.67%, -16.67%]; pass = False.
- **G3:** new-route Manski bounds = [1.54%, 98.85%]; pass = False.

## Paired style-scrub skip diagnostic

Control-only skips = 1; ablation-only skips = 199; both = 54; neither = 6; paired risk difference (ablation minus control) = 0.7615; exact two-sided McNemar p = 2.501652141700179e-58.

## Phase 1 to Domain 2 transitions

| Condition | 1-to-1 | 1-to-0 | 0-to-1 | 0-to-0 |
| --- | ---: | ---: | ---: | ---: |
| Control | 171 | 0 | 28 | 6 |
| Ablation | 4 | 3 | 0 | 0 |

Skipped, missing, and fail-closed rows remain in the 260-item accounting. The gates apply only to this fixed pool and protocol.
