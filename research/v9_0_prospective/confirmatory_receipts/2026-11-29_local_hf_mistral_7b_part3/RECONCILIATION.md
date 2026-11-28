# Mistral 7B local T4 checkpoint reconciliation

I archived the supplied checkpoint byte-for-byte. Its SHA-256 is `43b623cb5a7302494fb5da94a3e446d0ef3fb0c2aabfe840a8f9325bae0c84e0` and its `updated_utc` is `2026-11-28T20:12:18.622784+00:00`. It covers `185/260` item records, from `TR_01` through `TR_52`, `BE_01` through `BE_52`, `DP_01` through `DP_52`, and `EP_01` through `EP_29`.

The request described 157 complete, 13 skipped, and 15 failed-closed items. I counted the preserved `item_level_summary` rows in the attached JSON and found **156 complete, 12 skipped for `skipped_due_to_style_scrub_range`, and 17 `failed_closed`**. Both sets of counts total 185, but their status breakdowns differ. I left the supplied JSON unchanged, recorded the counts present in its rows in my ledger and READMEs, and retained this note so the discrepancy is visible.

The checkpoint contains 1,091 local T4 generations. Every call is marked `local_generation: true` and `http_request_sent: false`; its external inference API request count is 0 and estimated model API spend is USD 0.00.

The 185 item rows and 1,091 calls begin with the complete 93-item / 564-call Mistral part 2 checkpoint. I treat this as a continuation of the existing Mistral slot, not a new independent run. My run count is unchanged.
