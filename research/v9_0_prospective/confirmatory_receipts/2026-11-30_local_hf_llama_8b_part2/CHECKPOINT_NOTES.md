# Llama 8B local-HF checkpoint notes

I archived the supplied checkpoint byte-for-byte. Its SHA-256 is `2aa9bd7786dff55264eac534d3fcba5b49828c9a2ae8e32adfed9f446f2347a1` and its recorded update time is `2026-11-29T14:03:42.122369+00:00`. It covers 133 of 260 items through `DP_29`.

The JSON summary agrees with its item-level rows: 125 complete pipelines, 6 skipped for `skipped_due_to_style_scrub_range`, and 2 `failed_closed`. The run remains in progress. It contains 817 local Tesla T4 generations, 0 external inference API requests, and USD 0.00 external model API spend.

I verified that the 133 item rows and 817 call records continue my prior Llama checkpoint as a prefix (72 rows and 443 calls). This is the same Llama slot run, so my live-run count is unchanged.
