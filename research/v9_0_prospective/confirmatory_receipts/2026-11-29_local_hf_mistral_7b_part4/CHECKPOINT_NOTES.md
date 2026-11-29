# Mistral 7B local-HF checkpoint notes

I archived this local T4 checkpoint byte-for-byte. Its SHA-256 is `f8acf7e8486bd47dae0be2d515bb50fe688d035c12b4726117edaa28bfeacbb6`; its recorded update time is `2026-11-28T21:58:00.732824+00:00`. It contains 207 of 260 item records, through `EP_51`.

The preserved item-level rows and top-level checkpoint summary agree: 176 complete, 13 skipped for `skipped_due_to_style_scrub_range`, and 18 `failed_closed`. The run remains in progress and has not stopped early.

I verified that all 207 item records and 1,248 calls preserve the full prior Mistral part 3 checkpoint as a prefix (185 rows and 1,091 calls). This is a continuation of the same Mistral slot, so I have not increased the independent live-run count.

The checkpoint records a Tesla T4, local-HF backend, 0 external inference API requests, and USD 0.00 external model API spend. Every recorded call is marked local and has `http_request_sent: false`.
