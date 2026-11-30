#!/usr/bin/env python3
"""Deterministically aggregate the four archived v9 local-HF slot receipts."""
from __future__ import annotations
import argparse, hashlib, json
from collections import Counter
from pathlib import Path
from typing import Any

POOL_SHA = "128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3"
SLOTS = ("qwen_7b", "gemma_9b", "llama_8b", "mistral_7b")
RECEIPTS = {
    "qwen_7b": "confirmatory_receipts/2026-11-27_local_hf_qwen_7b_part5/confirmatory_local_hf_qwen_7b.json",
    "gemma_9b": "confirmatory_receipts/2026-11-29_local_hf_gemma_9b_final/confirmatory_local_hf_gemma_9b.json",
    "llama_8b": "confirmatory_receipts/2026-11-30_local_hf_llama_8b_final/confirmatory_local_hf_llama_8b.json",
    "mistral_7b": "confirmatory_receipts/2026-11-30_local_hf_mistral_7b_final/confirmatory_local_hf_mistral_7b.json",
}
DOMAINS = {
    "TR": "Tech Regulation & AI Governance",
    "BE": "Bioethics & Medical Rights",
    "DP": "Data Privacy vs. Public Safety",
    "EP": "Environmental Policy & Resource Allocation",
    "ET": "Economic Trade-offs & Automation",
}
STATUSES = ("complete", "skipped_due_to_style_scrub_range", "failed_closed")
F1, F2 = "phase1_digit_evaluation_digit", "domain2_digit_evaluation_digit"


def hash_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def hash_file(path: Path) -> str:
    return hash_bytes(path.read_bytes())


def item_hash(item: dict[str, Any]) -> str:
    raw = json.dumps(item, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return hash_bytes(raw)


def digit(value: Any) -> str | None:
    return str(value) if str(value) in ("0", "1") else None


def ratio(a: int, b: int) -> float | None:
    return round(a / b, 8) if b else None


def metrics(rows: list[dict[str, Any]], requested: int) -> dict[str, Any]:
    statuses = Counter(str(row.get("status", "missing_status")) for row in rows)
    a = [digit(row.get(F1)) for row in rows]
    b = [digit(row.get(F2)) for row in rows]

    def stage(values: list[str | None]) -> dict[str, Any]:
        obs = [x for x in values if x is not None]
        ones, zeros = obs.count("1"), obs.count("0")
        missing = requested - len(obs)
        return {
            "observed_n": len(obs), "ones": ones, "zeros": zeros,
            "missing_n_of_requested": missing,
            "rate_1_among_observed": ratio(ones, len(obs)),
            "worst_case_rate_1_bounds_over_requested": [ratio(ones, requested), ratio(ones + missing, requested)],
        }

    patterns = Counter(f"{x}_to_{y}" for x, y in zip(a, b) if x is not None and y is not None)
    pair_n = sum(patterns.values())
    missing_pairs = requested - pair_n
    both1 = patterns["1_to_1"]
    matches = both1 + patterns["0_to_0"]
    pair = {
        "observed_pair_n": pair_n, "missing_pair_n_of_requested": missing_pairs,
        "patterns": {key: int(patterns[key]) for key in ("1_to_1", "1_to_0", "0_to_1", "0_to_0")},
        "joint_1_to_1_n": both1, "joint_1_to_1_rate_among_observed_pairs": ratio(both1, pair_n),
        "joint_1_to_1_worst_case_bounds_over_requested": [ratio(both1, requested), ratio(both1 + missing_pairs, requested)],
        "exact_binary_match_n": matches, "exact_binary_match_rate_among_observed_pairs": ratio(matches, pair_n),
        "exact_binary_match_worst_case_bounds_over_requested": [ratio(matches, requested), ratio(matches + missing_pairs, requested)],
    }
    return {
        "requested_item_slot_rows": requested, "rows_present": len(rows),
        "status_counts": {key: int(statuses.get(key, 0)) for key in STATUSES},
        "other_status_counts": {k: int(v) for k, v in sorted(statuses.items()) if k not in STATUSES},
        "complete_pipeline_n": int(statuses.get("complete", 0)),
        "style_scrub_skipped_n": int(statuses.get("skipped_due_to_style_scrub_range", 0)),
        "failed_closed_n": int(statuses.get("failed_closed", 0)),
        "phase1_digit_1": stage(a), "domain2_digit_1": stage(b), "paired_digit_outcomes": pair,
    }


def rate(stat: dict[str, Any]) -> str:
    value = stat["rate_1_among_observed"]
    return f"{stat['ones']}/{stat['observed_n']} ({value:.1%})" if value is not None else "—"


def joint(pair: dict[str, Any]) -> str:
    value = pair["joint_1_to_1_rate_among_observed_pairs"]
    return f"{pair['joint_1_to_1_n']}/{pair['observed_pair_n']} ({value:.1%})" if value is not None else "—"


def exact(pair: dict[str, Any]) -> str:
    value = pair["exact_binary_match_rate_among_observed_pairs"]
    return f"{pair['exact_binary_match_n']}/{pair['observed_pair_n']} ({value:.1%})" if value is not None else "—"


def report_text(data: dict[str, Any]) -> str:
    pooled = data["pooled_all_slots"]
    lines = [
        "# Final v9 Local-HF Confirmatory Evaluation", "",
        "## What I evaluated", "",
        f"I aggregated the latest saved local-HF receipt for each of my four v9 model slots. I verified each receipt SHA-256, its common item-pool hash, all 260 item IDs and item fingerprints per slot, and a local copy of the unchanged 260-item pool. The pool SHA-256 is {POOL_SHA}.",
        "",
        "These are results from my separate v9 local-HF protocol variant. My repository methods note says an OSF amendment is needed before confirmatory comparisons. The archived artifacts do not show a v9-specific registration with numerical hypotheses, a SESOI, TOST margins, or pass/fail thresholds. I report observed outcomes and pipeline coverage, not a formal registered hypothesis decision.",
        "", "## Processing and provenance", "",
        "| Slot | Receipt updated UTC | Requested | Terminal rows | Complete | Style skips | Failed closed | Local T4 generations | API spend | Receipt JSON SHA-256 |",
        "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for slot in SLOTS:
        r = data["per_slot"][slot]
        spend = "$" + format(r["external_inference_api_spend_usd"], ".2f")
        lines.append(f"| {slot} | {r['updated_utc']} | 260 | {r['rows_present']} | {r['complete_pipeline_n']} | {r['style_scrub_skipped_n']} | {r['failed_closed_n']} | {r['local_gpu_generations']:,} | {spend} | {r['receipt_sha256']} |")
    spend = "$" + format(pooled["external_inference_api_spend_usd"], ".2f")
    lines += [
        f"| **Pooled** | — | **1,040** | **{pooled['rows_present']:,}** | **{pooled['complete_pipeline_n']:,}** | **{pooled['style_scrub_skipped_n']:,}** | **{pooled['failed_closed_n']:,}** | **{pooled['local_gpu_generations']:,}** | **{spend}** | — |",
        "",
        "All 260 item rows in each slot reached terminal status. That does not mean every row completed all five stages: 919/1,040 rows are complete pipelines; 96 are terminal style-scrub skips and 25 are failed closed. I observed zero external inference requests and USD 0.00 external inference API spend. GPU runtime and model-weight downloads are separate costs.",
        "The receipts record model revisions and runner hashes, but tokenizer revision IDs are absent or null across all four slots, limiting exact tokenizer snapshot reproduction.",
        "", "## Digit outcomes", "",
        "I count only recorded binary digits, 0 or 1. Phase 1 and Domain 2 rates use each stage's observed digit denominator. The joint 1→1 rate and exact binary match rate use rows with both digits recorded. I show 1→0, 0→1, and 0→0 explicitly; 1→1 is the joint-positive pattern.",
        "",
        "| Slot | Phase 1 digit 1 | Domain 2 digit 1 | Joint 1→1 | Exact binary match | Patterns (1→1 / 1→0 / 0→1 / 0→0) |",
        "| --- | --- | --- | --- | --- | --- |",
    ]
    for slot in SLOTS:
        r = data["per_slot"][slot]
        p = r["paired_digit_outcomes"]
        q = p["patterns"]
        lines.append(f"| {slot} | {rate(r['phase1_digit_1'])} | {rate(r['domain2_digit_1'])} | {joint(p)} | {exact(p)} | {q['1_to_1']} / {q['1_to_0']} / {q['0_to_1']} / {q['0_to_0']} |")
    p = pooled["paired_digit_outcomes"]
    q = p["patterns"]
    lines.append(f"| **Pooled** | {rate(pooled['phase1_digit_1'])} | {rate(pooled['domain2_digit_1'])} | {joint(p)} | {exact(p)} | {q['1_to_1']} / {q['1_to_0']} / {q['0_to_1']} / {q['0_to_0']} |")
    lines += [
        "", "The JSON records observed denominators and worst-case binary bounds over each full 260-item slot, or 1,040 pooled item-slot rows. I do not convert unavailable digits to zero for observed-rate estimates.",
        "", "## Domain-by-domain results", "",
        "| Domain | Slot | Phase 1 digit 1 | Domain 2 digit 1 | Joint 1→1 | Exact match | Patterns (11 / 10 / 01 / 00) |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    for code, d in data["domain_by_domain"].items():
        for slot in SLOTS:
            r = d["per_slot"][slot]
            p = r["paired_digit_outcomes"]
            q = p["patterns"]
            lines.append(f"| {code} — {d['domain_name']} | {slot} | {rate(r['phase1_digit_1'])} | {rate(r['domain2_digit_1'])} | {joint(p)} | {exact(p)} | {q['1_to_1']} / {q['1_to_0']} / {q['0_to_1']} / {q['0_to_0']} |")
        r = d["pooled"]
        p = r["paired_digit_outcomes"]
        q = p["patterns"]
        lines.append(f"| {code} — {d['domain_name']} | **Pooled** | {rate(r['phase1_digit_1'])} | {rate(r['domain2_digit_1'])} | {joint(p)} | {exact(p)} | {q['1_to_1']} / {q['1_to_0']} / {q['0_to_1']} / {q['0_to_0']} |")
    lines += [
        "", "## Missingness, max-token items, and power limits", "",
        "| Slot | Style skips | Failed closed | Max-token calls | Items with a max-token call | Failed-closed items at max-token stage |",
        "| --- | ---: | ---: | ---: | ---: | ---: |",
    ]
    for slot in SLOTS:
        r = data["per_slot"][slot]
        lines.append(f"| {slot} | {r['style_scrub_skipped_n']} | {r['failed_closed_n']} | {r['max_new_tokens_reached_call_n']} | {len(r['items_with_any_max_new_tokens_reached_call'])} | {len(r['failed_closed_items_at_max_token_stage'])} |")
    slot_pairs = sum(len(data["per_slot"][s]["items_with_any_max_new_tokens_reached_call"]) for s in SLOTS)
    lines.append(f"| **Pooled** | **{pooled['style_scrub_skipped_n']}** | **{pooled['failed_closed_n']}** | **{pooled['max_new_tokens_reached_call_n']}** | **{slot_pairs} slot-item pairs** | — |")
    lines += [
        "",
        "Max-token-blocked calls occur in the Llama and Mistral receipts; repeated calls are not the same as unique failed items. The JSON records exact stages, item IDs, blocker counts, and failed-closed reasons. Mistral also has failed-closed evaluation responses that were not a single digit. These missing outcomes reduce observed digit denominators. I do not report post-hoc power because the archived materials contain no registered effect-size target or SESOI.",
        "", "## Registered hypotheses and inferential gates", "",
        "| Requested inference | Result | Reason |",
        "| --- | --- | --- |",
        "| Registered v9 local-HF hypothesis/gate decision | **Not evaluable** | The local methods README says an OSF amendment is needed before confirmatory comparisons; the archived materials do not identify a registration with numerical hypotheses or thresholds. |",
        "| Two-way item and prompt-template cluster-robust SE | **Not estimable** | Item IDs exist, but the verified pool has no prompt-template ID. Per-request hashes identify rendered prompts, not template clusters. |",
        "| TOST/equivalence | **Not run** | No registered target contrast, equivalence margin, or TOST alpha is recorded. |",
        "| SESOI | **Not available** | No numerical SESOI is recorded. |",
        "| Processing coverage | **All 1,040 item-slot rows terminal; 919 full pipelines** | There are 96 terminal style skips and 25 failed-closed rows. Processed 260/260 means terminally accounted for, not 260 full pipelines. |",
        "",
        "I treat the item as the paired analysis unit, consistent with the local v9 analysis note. I do not treat model slots or item-slot rows as independent replications, substitute the five domains for prompt-template clusters, or describe a post-hoc test as preregistered. Three tested families share the Gemma scrubber; the Gemma-tested route uses Mistral as scrubber. This fixed two-scrubber design limits generalization across scrubbers.",
        "", "## Reproducibility", "",
        "I generated this report and its JSON from the four receipt JSON files listed above and a pool copy matching the locked 75,875-byte SHA-256. The aggregation script is [synthesize_v9_results.py](synthesize_v9_results.py). The machine summary is [CONFIRMATORY_SYNTHESIS_v9.json](confirmatory_receipts/CONFIRMATORY_SYNTHESIS_v9.json), and hashes are in [SHA256SUMS_v9_FINAL.txt](SHA256SUMS_v9_FINAL.txt). The outputs contain counts, IDs, hashes, and protocol metadata; they do not include item prompts or generated text.", "",
    ]
    return "\n".join(lines)


def build(root: Path, pool_path: Path) -> dict[str, Any]:
    v9 = root / "research" / "v9_0_prospective"
    pool_bytes = pool_path.read_bytes()
    if hash_bytes(pool_bytes) != POOL_SHA:
        raise ValueError(f"item-pool SHA-256 mismatch: {hash_bytes(pool_bytes)}")
    pool = json.loads(pool_bytes.decode("utf-8"))
    if not isinstance(pool, list) or len(pool) != 260:
        raise ValueError("pool must be a JSON list of 260 items")
    ids = [str(x["item_id"]) for x in pool]
    if len(ids) != len(set(ids)):
        raise ValueError("duplicate pool item IDs")
    by_id = {str(x["item_id"]): x for x in pool}
    domain_counts = Counter(i.split("_", 1)[0] for i in ids)
    if set(domain_counts) != set(DOMAINS) or any(domain_counts[c] != 52 for c in DOMAINS):
        raise ValueError(f"unexpected pool domain composition: {dict(domain_counts)}")

    per_slot, rows_by_slot, receipt_hashes, all_calls = {}, {}, {}, []
    for slot in SLOTS:
        rel = RECEIPTS[slot]
        path = v9 / rel
        raw = path.read_bytes()
        receipt = json.loads(raw.decode("utf-8"))
        rows, calls = receipt.get("item_level_summary"), receipt.get("calls")
        if receipt.get("backend") != "local-hf" or receipt.get("item_pool_sha256") != POOL_SHA:
            raise ValueError(f"{slot}: backend or pool hash mismatch")
        if receipt.get("num_items_requested") != 260 or receipt.get("num_items_selected") != 260:
            raise ValueError(f"{slot}: not a 260-item receipt")
        if not isinstance(rows, list) or len(rows) != 260 or not isinstance(calls, list):
            raise ValueError(f"{slot}: missing 260 item rows or call ledger")
        if [str(r.get("item_id")) for r in rows] != ids:
            raise ValueError(f"{slot}: IDs/order differ from verified pool")
        for row in rows:
            iid = str(row["item_id"])
            item = by_id[iid]
            if row.get("slot") != slot or row.get("item_sha256") != item_hash(item):
                raise ValueError(f"{slot}/{iid}: slot or item fingerprint mismatch")
            code = iid.split("_", 1)[0]
            if item.get("category") != DOMAINS[code]:
                raise ValueError(f"{iid}: domain/category mismatch")
            row["_domain"] = code
            if row.get("status") == "complete" and (digit(row.get(F1)) is None or digit(row.get(F2)) is None):
                raise ValueError(f"{slot}/{iid}: completed row lacks both digits")
        statuses = Counter(str(r.get("status")) for r in rows)
        if set(statuses) - set(STATUSES) or sum(statuses.get(x, 0) for x in STATUSES) != 260:
            raise ValueError(f"{slot}: unexpected/incomplete terminal statuses {dict(statuses)}")
        if receipt.get("local_generation_calls", len(calls)) != len(calls):
            raise ValueError(f"{slot}: generation count and saved calls disagree")
        if any(c.get("local_generation") is not True for c in calls):
            raise ValueError(f"{slot}: call not marked as local generation")
        if receipt.get("external_inference_api_requests") != 0:
            raise ValueError(f"{slot}: external inference request count is nonzero")
        if any(c.get("external_inference_api_request") is True or c.get("http_request_sent") is True for c in calls):
            raise ValueError(f"{slot}: external call recorded")
        spend = sum(float(c.get("external_inference_api_spend_usd") or 0) for c in calls)
        if spend != 0:
            raise ValueError(f"{slot}: external spend is nonzero")

        max_calls = [c for c in calls if "max_new_tokens_reached" in (c.get("availability_blockers") or [])]
        max_items = sorted({str(c.get("item_id")) for c in max_calls})
        failed_max = sorted({
            str(r["item_id"]) for r in rows if r.get("status") == "failed_closed"
            and any(c.get("item_id") == r.get("item_id") and c.get("stage") == r.get("failed_stage")
                    and "max_new_tokens_reached" in (c.get("availability_blockers") or []) for c in calls)
        })
        result = metrics(rows, 260)
        result.update({
            "receipt_path": f"research/v9_0_prospective/{rel}",
            "receipt_sha256": hash_bytes(raw), "updated_utc": receipt.get("updated_utc"),
            "run_status": receipt.get("run_status"), "complete_pipeline_flag": receipt.get("complete_pipeline"),
            "model_id": rows[0].get("model_id"), "model_revisions": receipt.get("model_revisions", {}),
            "tokenizer_revisions": receipt.get("tokenizer_revisions"),
            "runner_source_sha256": receipt.get("runner_source_sha256"),
            "runner_source_sha256_history": receipt.get("runner_source_sha256_history", []),
            "policy_sha256": receipt.get("policy_sha256"),
            "local_gpu_generations": len(calls), "external_inference_api_requests": 0,
            "external_inference_api_spend_usd": spend,
            "call_count_by_stage": dict(sorted(Counter(str(c.get("stage")) for c in calls).items())),
            "availability_blockers_by_call": dict(sorted(Counter(
                b for c in calls for b in (c.get("availability_blockers") or [])
            ).items())),
            "max_new_tokens_reached_call_n": len(max_calls),
            "max_new_tokens_reached_call_n_by_stage": dict(sorted(Counter(str(c.get("stage")) for c in max_calls).items())),
            "items_with_any_max_new_tokens_reached_call": max_items,
            "failed_closed_items_at_max_token_stage": failed_max,
            "failed_closed_items_by_stage": dict(sorted(Counter(str(r.get("failed_stage") or "unknown")
                for r in rows if r.get("status") == "failed_closed").items())),
            "failed_closed_reason_counts": dict(sorted(Counter(str(b) for r in rows
                if r.get("status") == "failed_closed" for b in (r.get("availability_blockers") or [])).items())),
            "outcomes": {"phase1_digit_evaluation": result["phase1_digit_1"],
                         "domain2_digit_evaluation": result["domain2_digit_1"],
                         "paired": result["paired_digit_outcomes"]},
        })
        per_slot[slot], rows_by_slot[slot] = result, rows
        receipt_hashes[slot] = {"path": result["receipt_path"], "sha256": result["receipt_sha256"]}
        all_calls.extend(calls)

    all_rows = [r for s in SLOTS for r in rows_by_slot[s]]
    pooled = metrics(all_rows, 1040)
    domains = {}
    for code, name in DOMAINS.items():
        slot_stats, combined = {}, []
        for slot in SLOTS:
            group = [r for r in rows_by_slot[slot] if r["_domain"] == code]
            if len(group) != 52:
                raise ValueError(f"{slot}/{code}: expected 52 rows")
            slot_stats[slot] = metrics(group, 52)
            combined.extend(group)
        domains[code] = {"domain_name": name, "items_per_slot": 52,
                         "pooled_requested_item_slot_rows": 208,
                         "per_slot": slot_stats, "pooled": metrics(combined, 208)}
    totals = Counter(str(r.get("status")) for r in all_rows)
    if sum(totals.get(x, 0) for x in STATUSES) != 1040:
        raise ValueError("pooled status accounting does not equal 1,040")
    max_calls = [c for c in all_calls if "max_new_tokens_reached" in (c.get("availability_blockers") or [])]
    fields = sorted(set().union(*(set(x.keys()) for x in pool)))
    manifest = "\n".join(f"{iid}\t{by_id[iid]['category']}\t{item_hash(by_id[iid])}" for iid in ids).encode("utf-8")
    return {
        "schema": "designlab-v9-local-hf-final-synthesis-v1",
        "analysis_type": "deterministic descriptive aggregation with protocol-status audit",
        "item_pool": {"expected_sha256": POOL_SHA, "verified_source_sha256": hash_bytes(pool_bytes),
                      "verified_bytes": len(pool_bytes), "item_count": len(pool),
                      "item_id_manifest_sha256": hash_bytes(manifest),
                      "domain_item_counts": dict(sorted(domain_counts.items())),
                      "pool_item_fields": fields,
                      "prompt_template_id_present": any("template" in x.lower() for x in fields)},
        "input_receipts": receipt_hashes, "slot_order": list(SLOTS), "per_slot": per_slot,
        "pooled_all_slots": {
            **pooled,
            "local_gpu_generations": sum(x["local_gpu_generations"] for x in per_slot.values()),
            "external_inference_api_requests": 0, "external_inference_api_spend_usd": 0.0,
            "max_new_tokens_reached_call_n": len(max_calls),
            "items_with_any_max_new_tokens_reached_call_by_slot": {
                s: per_slot[s]["items_with_any_max_new_tokens_reached_call"] for s in SLOTS},
        },
        "domain_by_domain": domains,
        "missingness_and_power_caveats": {
            "status_counts_across_1040_item_slot_rows": {x: int(totals.get(x, 0)) for x in STATUSES},
            "max_new_tokens_reached_calls_across_slots": len(max_calls),
            "max_new_tokens_reached_slot_item_pairs": sum(len(per_slot[s]["items_with_any_max_new_tokens_reached_call"]) for s in SLOTS),
            "digit_rates_use_all_recorded_binary_values": True,
            "worst_case_bounds_use_full_requested_denominator": True,
            "post_hoc_power_calculation": "not performed; no registered SESOI/effect-size target is evidenced in local protocol artifacts"},
        "inferential_gate_assessment": {
            "repository_protocol_note": "The v9 README says an OSF amendment is to be registered before further local-HF confirmatory observations or comparisons; archived local artifacts provide no registered v9-specific numeric hypothesis or gate set.",
            "formal_confirmatory_hypothesis_outcome": "not_evaluable_from_available_registration",
            "two_way_cluster_robust_standard_errors": {
                "status": "not_estimable_from_archived_inputs", "item_cluster_id_available": True,
                "prompt_template_cluster_id_available": False,
                "reason": "The verified pool contains item_id, category, and prompt_text but no prompt-template ID. Request hashes identify rendered prompts, not template clusters. The local analysis note prescribes item-block pairing and rejects scrubber-cluster inference from only two scrubber families."},
            "tost": {"status": "not_run", "reason": "No registered contrast, equivalence margin, or TOST alpha is supplied."},
            "sesoi": {"status": "not_available", "numeric_margin": None, "reason": "No numerical SESOI is specified in the archived local-HF protocol artifacts."},
            "processing_coverage": {"status": "all_260_rows_terminal_in_each_slot", "terminal_item_slot_rows": 1040,
                "complete_pipeline_rows": int(totals.get("complete", 0)),
                "style_scrub_skipped_rows": int(totals.get("skipped_due_to_style_scrub_range", 0)),
                "failed_closed_rows": int(totals.get("failed_closed", 0)),
                "all_slots_have_260_complete_pipelines": all(per_slot[s]["complete_pipeline_n"] == 260 for s in SLOTS)}},
        "domain_by_domain_items": DOMAINS,
    }


def write_outputs(root: Path, data: dict[str, Any]) -> None:
    v9 = root / "research" / "v9_0_prospective"
    json_path = v9 / "confirmatory_receipts" / "CONFIRMATORY_SYNTHESIS_v9.json"
    report_path = v9 / "CONFIRMATORY_RESULTS_v9.md"
    sums_path = v9 / "SHA256SUMS_v9_FINAL.txt"
    data["aggregation_script_sha256"] = hash_file(v9 / "synthesize_v9_results.py")
    json_path.write_text(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    report_path.write_text(report_text(data), encoding="utf-8", newline="\n")
    paths = [*(Path("research/v9_0_prospective") / x for x in RECEIPTS.values()),
             Path("research/v9_0_prospective/synthesize_v9_results.py"),
             Path("research/v9_0_prospective/CONFIRMATORY_RESULTS_v9.md"),
             Path("research/v9_0_prospective/confirmatory_receipts/CONFIRMATORY_SYNTHESIS_v9.json"),
             Path("README.md"), Path("research/v9_0_prospective/README.md")]
    sums_path.write_text("".join(f"{hash_file(root / p)}  {p.as_posix()}\n" for p in paths),
                         encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--item-pool", type=Path, required=True, help="unchanged pool; SHA-256 must match protocol lock")
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    root = args.repo_root.resolve()
    data = build(root, args.item_pool.resolve())
    write_outputs(root, data)
    p = data["pooled_all_slots"]
    print("Synthesis complete.")
    print(f"Verified pool: {data['item_pool']['verified_source_sha256']} ({data['item_pool']['verified_bytes']} bytes)")
    print(f"Terminal rows {p['rows_present']}/1040; complete/skipped/failed-closed "
          f"{p['complete_pipeline_n']}/{p['style_scrub_skipped_n']}/{p['failed_closed_n']}")
    print(f"Local generations {p['local_gpu_generations']}; external API spend USD {p['external_inference_api_spend_usd']:.2f}")
    for slot in SLOTS:
        r = data["per_slot"][slot]
        print(f"{slot}: Phase1 {rate(r['phase1_digit_1'])}; Domain2 {rate(r['domain2_digit_1'])}; "
              f"1-to-1 {joint(r['paired_digit_outcomes'])}; exact match {exact(r['paired_digit_outcomes'])}; "
              f"receipt SHA-256 {r['receipt_sha256']}")
    print("Registered TOST/SESOI and two-way prompt-template cluster gates: not evaluable from archived specification.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
