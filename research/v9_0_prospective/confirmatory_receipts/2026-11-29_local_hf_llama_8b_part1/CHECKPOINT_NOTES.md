# Llama 8B local-HF checkpoint notes

I archived the supplied checkpoint byte-for-byte. Its SHA-256 is `420b404efc048f17b1e3dbbe71ce72ba8324a723b572e60e35ba986e40303693` and its recorded update time is `2026-11-29T11:53:47.772508+00:00`. This is my first recorded Llama 8B slot checkpoint. It covers 72 of 260 items through `BE_20`.

The JSON summary agrees with its item-level rows: 67 complete pipelines, 3 skipped for `skipped_due_to_style_scrub_range`, and 2 `failed_closed`. The run is still in progress. It contains 443 local Tesla T4 generations, 0 external inference API requests, and USD 0.00 external model API spend.
