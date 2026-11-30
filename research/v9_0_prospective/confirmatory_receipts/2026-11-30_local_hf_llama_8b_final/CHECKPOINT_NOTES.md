# Llama 8B final local-HF checkpoint notes

I archived the supplied ZIP and checkpoint JSON byte-for-byte. The ZIP SHA-256 is `f9b7356dc04bfd85590c398588cb104df05ccd7cbae6df5b95995f3d9044029c`. The JSON SHA-256 is `f10a971dc04f9d23862dcc1ffe9a77186526685eb028bfd0a67b9e6fb384164d` and its recorded update time is `2026-11-30T17:02:30.730351+00:00`.

All 260 items reached a terminal status. The item rows and summary agree: 244 complete pipelines, 11 skipped for `skipped_due_to_style_scrub_range`, and 5 `failed_closed`. The run reports `completed_with_item_failures` and `complete_pipeline: false`. It contains 1,590 local Tesla T4 generations, 0 external inference API requests, and USD 0.00 external model API spend.

I verified that the complete item and call histories continue the prior Llama checkpoint as a prefix (133 rows and 817 calls). The ZIP's resume metadata names source SHA-256 `47d7aa82fb8ffc43e75233dbc47514877cf049a04a4b36a912ff43001dcd0d40`, which differs from my latest archived Llama checkpoint SHA-256 `2aa9bd7786dff55264eac534d3fcba5b49828c9a2ae8e32adfed9f446f2347a1`. The stored histories nevertheless match that archived checkpoint as a prefix. I record the difference here and in the run ledger. This is a continuation of the same Llama slot run, so I have not increased the independent live-run count.
