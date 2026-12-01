# v9.2 ablation receipts

This directory is reserved for Gemma 9B runs using Qwen 7B as the utility scrubber.

The runner writes a unique JSON checkpoint here, flushes it after every item, and writes a SHA-256 sidecar after each checkpoint update. Do not replace an earlier run. For a resumed run, use the same JSON output path and pass it as both the output and resume source through the runner's --resume-from option.

No v9.2 generation receipt is included at setup time. A protocol file or code commit is not a model run. Only receipts created by actual local-HF execution belong here.
