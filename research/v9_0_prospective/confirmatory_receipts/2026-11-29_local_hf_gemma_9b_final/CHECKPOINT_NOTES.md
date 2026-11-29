# Gemma 9B final checkpoint notes

I archived the supplied ZIP byte-for-byte and saved its JSON checkpoint byte-for-byte. The ZIP SHA-256 is `40c1c2a66abfff7a4330efd44da29b7e7ae0a6f18ed5f076ac234157c15c02aa`. The checkpoint SHA-256 is `e58aacea830e4180dbcde3d55d23feb0db25e9adc38dc85215817fafeb39d59c` and its recorded update time is `2026-11-29T11:43:56.682859+00:00`.

All 260 item records reached a terminal status. The item rows and summary agree: 205 complete pipelines, 55 skipped for `skipped_due_to_style_scrub_range`, and 0 `failed_closed`. The checkpoint marks the run `completed_with_item_failures` and `complete_pipeline: false` because 55 items were skipped. It contains 1,750 local Tesla T4 generations, 0 external inference API requests, and USD 0.00 external model API spend.

I verified that the full item and call histories continue the prior Gemma checkpoint as a prefix (190 item rows and 1,284 calls). This updates the existing Gemma slot. My independent live-run count is unchanged.
