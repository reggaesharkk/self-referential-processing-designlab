#!/usr/bin/env python3
"""Analyze a completed v9.2 scrubber ablation against its pinned v9.0 control."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

POOL_SHA256 = "128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3"
BASELINE_SHA256 = "e58aacea830e4180dbcde3d55d23feb0db25e9adc38dc85215817fafeb39d59c"
BASELINE_RELATIVE = Path(
    "research/v9_0_prospective/confirmatory_receipts/"
    "2026-11-29_local_hf_gemma_9b_final/confirmatory_local_hf_gemma_9b.json"
)
N = 260
BOOTSTRAP_RESAMPLES = 10_000
G1_SEED = 20261201
G2_SEED = 20261202


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_object(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object: {path}")
    return value


def percentile(values: list[float], probability: float) -> float:
    ordered = sorted(values)
    position = (len(ordered) - 1) * probability
    lower = math.floor(position)
    upper = math.ceil(position)
    if lower == upper:
        return ordered[lower]
    weight = position - lower
    return ordered[lower] * (1.0 - weight) + ordered[upper] * weight


def bootstrap_mean_interval(values: list[float], seed: int, alpha: float) -> list[float | None]:
    if not values:
        return [None, None]
    rng = random.Random(seed)
    size = len(values)
    estimates = []
    for _ in range(BOOTSTRAP_RESAMPLES):
        estimates.append(sum(values[rng.randrange(size)] for _ in range(size)) / size)
    return [percentile(estimates, alpha / 2), percentile(estimates, 1 - alpha / 2)]


def wilson_interval(successes: int, n: int, z: float = 1.959963984540054) -> list[float]:
    rate = successes / n
    denominator = 1 + z * z / n
    center = (rate + z * z / (2 * n)) / denominator
    half = z * math.sqrt(rate * (1 - rate) / n + z * z / (4 * n * n)) / denominator
    return [center - half, center + half]


def beta_continued_fraction(a: float, b: float, x: float) -> float:
    max_iterations = 300
    epsilon = 3e-14
    floor = 1e-300
    qab = a + b
    qap = a + 1.0
    qam = a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < floor:
        d = floor
    d = 1.0 / d
    h = d
    for m in range(1, max_iterations + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < floor:
            d = floor
        c = 1.0 + aa / c
        if abs(c) < floor:
            c = floor
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < floor:
            d = floor
        c = 1.0 + aa / c
        if abs(c) < floor:
            c = floor
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < epsilon:
            break
    return h


def regularized_beta(x: float, a: float, b: float) -> float:
    if x <= 0:
        return 0.0
    if x >= 1:
        return 1.0
    front = math.exp(
        math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
        + a * math.log(x) + b * math.log1p(-x)
    )
    if x < (a + 1.0) / (a + b + 2.0):
        return front * beta_continued_fraction(a, b, x) / a
    return 1.0 - front * beta_continued_fraction(b, a, 1.0 - x) / b


def student_t_cdf(value: float, degrees_freedom: int) -> float:
    if degrees_freedom < 1:
        return math.nan
    if math.isinf(value):
        return 0.0 if value < 0 else 1.0
    x = degrees_freedom / (degrees_freedom + value * value)
    tail = 0.5 * regularized_beta(x, degrees_freedom / 2.0, 0.5)
    return tail if value < 0 else 1.0 - tail


def tost(values: list[float], lower: float = -0.05, upper: float = 0.05, alpha: float = 0.05) -> dict[str, Any]:
    n = len(values)
    mean = sum(values) / n if n else None
    if n < 2:
        return {
            "n": n, "mean": mean, "sd": None, "lower_bound": lower, "upper_bound": upper,
            "alpha": alpha, "lower_test_p": None, "upper_test_p": None,
            "tost_p": None, "pass": False,
        }
    variance = sum((value - mean) ** 2 for value in values) / (n - 1)
    sd = math.sqrt(variance)
    se = sd / math.sqrt(n)
    if se == 0:
        lower_p = 0.0 if mean > lower else 1.0
        upper_p = 0.0 if mean < upper else 1.0
        lower_t = upper_t = None
    else:
        lower_t = (mean - lower) / se
        upper_t = (mean - upper) / se
        lower_p = 1.0 - student_t_cdf(lower_t, n - 1)
        upper_p = student_t_cdf(upper_t, n - 1)
    return {
        "n": n, "mean": mean, "sd": sd, "standard_error": se,
        "lower_bound": lower, "upper_bound": upper, "alpha": alpha,
        "lower_test_t": lower_t, "upper_test_t": upper_t,
        "lower_test_p": lower_p, "upper_test_p": upper_p,
        "tost_p": max(lower_p, upper_p),
        "pass": lower_p < alpha and upper_p < alpha,
    }


def has_pair(row: dict[str, Any]) -> bool:
    return (
        row.get("phase1_digit_evaluation_digit") in {"0", "1"}
        and row.get("domain2_digit_evaluation_digit") in {"0", "1"}
    )


def joint_success(row: dict[str, Any]) -> bool:
    return (
        row.get("status") == "complete"
        and row.get("phase1_digit_evaluation_digit") == "1"
        and row.get("domain2_digit_evaluation_digit") == "1"
    )


def transition_counts(rows: list[dict[str, Any]]) -> dict[str, int]:
    result = {"1_to_1": 0, "1_to_0": 0, "0_to_1": 0, "0_to_0": 0}
    for row in rows:
        if has_pair(row):
            p1 = row["phase1_digit_evaluation_digit"]
            d2 = row["domain2_digit_evaluation_digit"]
            result[f"{p1}_to_{d2}"] += 1
    return result


def condition_summary(rows: list[dict[str, Any]], receipt: dict[str, Any]) -> dict[str, Any]:
    joint = sum(joint_success(row) for row in rows)
    missing = sum(not has_pair(row) for row in rows)
    transitions = transition_counts(rows)
    observed = len(rows) - missing
    shift = (transitions["0_to_1"] - transitions["1_to_0"]) / observed if observed else None
    return {
        "items_requested": len(rows),
        "complete_item_pairs": sum(row.get("status") == "complete" and has_pair(row) for row in rows),
        "style_scrub_skips": sum(row.get("status") == "skipped_due_to_style_scrub_range" for row in rows),
        "failed_closed": sum(row.get("status") == "failed_closed" for row in rows),
        "missing_digit_pairs": missing,
        "joint_1_to_1": joint,
        "joint_1_to_1_rate_all_260": joint / N,
        "observed_phase1_to_domain2_shift": shift,
        "transitions_among_observed_pairs": transitions,
        "local_generation_calls": receipt.get("local_generation_calls"),
        "external_inference_api_requests": receipt.get("external_inference_api_requests", 0),
        "external_api_spend_usd": receipt.get("external_inference_api_spend_usd", 0.0),
        "manski_joint_rate_bounds": [joint / N, (joint + missing) / N],
    }


def exact_mcnemar_p(first_only: int, second_only: int) -> float:
    total = first_only + second_only
    if total == 0:
        return 1.0
    tail = sum(math.comb(total, k) for k in range(min(first_only, second_only) + 1)) / (2 ** total)
    return min(1.0, 2.0 * tail)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ablation-receipt", type=Path, required=True)
    parser.add_argument("--baseline-receipt", type=Path, default=None)
    parser.add_argument("--output-json", type=Path, default=None)
    parser.add_argument("--output-md", type=Path, default=None)
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[2]
    baseline_path = args.baseline_receipt or repo_root / BASELINE_RELATIVE
    if sha256_file(baseline_path) != BASELINE_SHA256:
        parser.error("baseline receipt does not match the pinned v9.0 control hash")
    baseline = load_object(baseline_path)
    ablation = load_object(args.ablation_receipt)
    if baseline.get("item_pool_sha256") != POOL_SHA256 or ablation.get("item_pool_sha256") != POOL_SHA256:
        parser.error("both receipts must use the locked item-pool SHA-256")
    if ablation.get("analysis_type") != "prospective_scrubber_ablation" or ablation.get("slot") != "gemma_9b":
        parser.error("input must be a Gemma 9B v9.2 scrubber-ablation receipt")
    if ablation.get("utility_scrubber_by_tested_slot", {}).get("gemma_9b") != "qwen_7b":
        parser.error("ablation must record Qwen 7B as Gemma's scrubber")
    if ablation.get("ablation_protocol", {}).get("baseline_receipt_sha256") != BASELINE_SHA256:
        parser.error("ablation does not identify the pinned historical control")
    if ablation.get("run_status") == "in_progress" or ablation.get("stopped_early"):
        parser.error("analysis requires a completed 260-item receipt, not a partial checkpoint")

    old_list = baseline.get("item_level_summary", [])
    new_list = ablation.get("item_level_summary", [])
    if len(old_list) != N or len(new_list) != N:
        parser.error("analysis requires exactly 260 rows in each receipt")
    old_rows = {str(row["item_id"]): row for row in old_list}
    new_rows = {str(row["item_id"]): row for row in new_list}
    if len(old_rows) != N or len(new_rows) != N or set(old_rows) != set(new_rows):
        parser.error("item IDs must be unique and match across conditions")
    if any(row.get("scrubber_slot") != "qwen_7b" for row in new_rows.values()):
        parser.error("every ablation item must record qwen_7b as its scrubber")
    for row in new_rows.values():
        for field in ("prompt_template_ids", "model_revision", "tokenizer_revision",
                      "scrubber_model_revision", "scrubber_tokenizer_revision"):
            if field not in row:
                parser.error(f"ablation item is missing provenance field: {field}")

    old_rows_ordered = [old_rows[item_id] for item_id in sorted(old_rows)]
    new_rows_ordered = [new_rows[item_id] for item_id in sorted(new_rows)]
    g1_values = [1.0 if joint_success(row) else 0.0 for row in new_rows_ordered]
    g1_ci = bootstrap_mean_interval(g1_values, G1_SEED, 0.05)
    g1_successes = int(sum(g1_values))
    old_summary = condition_summary(old_rows_ordered, baseline)
    new_summary = condition_summary(new_rows_ordered, ablation)

    paired = []
    for item_id in sorted(old_rows):
        old = old_rows[item_id]
        new = new_rows[item_id]
        if has_pair(old) and has_pair(new):
            old_shift = int(old["domain2_digit_evaluation_digit"]) - int(old["phase1_digit_evaluation_digit"])
            new_shift = int(new["domain2_digit_evaluation_digit"]) - int(new["phase1_digit_evaluation_digit"])
            paired.append({
                "item_id": item_id,
                "control_shift": old_shift,
                "ablation_shift": new_shift,
                "paired_shift_difference": new_shift - old_shift,
            })
    differences = [float(row["paired_shift_difference"]) for row in paired]
    g2 = tost(differences)
    g2["bootstrap_90_percent_ci"] = bootstrap_mean_interval(differences, G2_SEED, 0.10)
    g2["bootstrap_resamples"] = BOOTSTRAP_RESAMPLES
    g2["bootstrap_seed"] = G2_SEED

    both_skip = control_only = ablation_only = neither = 0
    for item_id in sorted(old_rows):
        c = old_rows[item_id].get("status") == "skipped_due_to_style_scrub_range"
        a = new_rows[item_id].get("status") == "skipped_due_to_style_scrub_range"
        if c and a:
            both_skip += 1
        elif c:
            control_only += 1
        elif a:
            ablation_only += 1
        else:
            neither += 1
    skip_diag = {
        "control_only_skip": control_only,
        "ablation_only_skip": ablation_only,
        "both_skip": both_skip,
        "neither_skip": neither,
        "paired_skip_risk_difference_ablation_minus_control": (ablation_only - control_only) / N,
        "exact_two_sided_mcnemar_p": exact_mcnemar_p(control_only, ablation_only),
    }

    result = {
        "schema": "designlab-v9-2-scrubber-ablation-analysis-v1",
        "analysis_type": "prospective_scrubber_ablation",
        "analyzed_utc": datetime.now(timezone.utc).isoformat().replace("+00:00", "Z"),
        "item_pool_sha256": POOL_SHA256,
        "baseline_receipt_sha256": BASELINE_SHA256,
        "ablation_receipt_sha256": sha256_file(args.ablation_receipt),
        "evaluated_slot": "gemma_9b",
        "control_scrubber": "mistral_7b",
        "ablation_scrubber": "qwen_7b",
        "historical_control_warning": "The v9.0 control predates this protocol; this is a historical-control sensitivity analysis, not a randomized crossover.",
        "bootstrap": {
            "resamples": BOOTSTRAP_RESAMPLES,
            "g1_seed": G1_SEED,
            "g2_seed": G2_SEED,
            "interval_method": "percentile with linear interpolation; item rows resampled",
        },
        "conditions": {"historical_control": old_summary, "qwen_scrubber_ablation": new_summary},
        "G1": {
            "joint_1_to_1_successes": g1_successes,
            "denominator": N,
            "rate": g1_successes / N,
            "bootstrap_95_percent_ci": g1_ci,
            "wilson_95_percent_ci_descriptive": wilson_interval(g1_successes, N),
            "threshold_lower_ci": 0.75,
            "pass": g1_ci[0] >= 0.75,
        },
        "G2": {
            "estimand": "mean of (D2-P1)_Qwen minus (D2-P1)_Mistral over items observed in both conditions",
            "paired_items": len(paired),
            **g2,
            "interpretation": "Pass supports equivalence for this fixed pool and these routes; it is not proof of a universal causal mechanism.",
        },
        "G3": {
            "manski_joint_rate_bounds": new_summary["manski_joint_rate_bounds"],
            "lower_bound_threshold": 0.70,
            "pass": new_summary["manski_joint_rate_bounds"][0] >= 0.70,
            "denominator": N,
        },
        "secondary_skip_diagnostic": skip_diag,
    }

    output_json = args.output_json or Path(__file__).resolve().parent / "analysis" / "v9_2_scrubber_ablation_analysis.json"
    output_md = args.output_md or output_json.with_suffix(".md")
    output_json.parent.mkdir(parents=True, exist_ok=True)
    output_md.parent.mkdir(parents=True, exist_ok=True)
    output_json.write_text(json.dumps(result, ensure_ascii=False, indent=2, allow_nan=False) + "\n", encoding="utf-8", newline="\n")

    def pct(value: float | None) -> str:
        return "not estimable" if value is None else f"{100 * value:.2f}%"

    ci1 = result["G1"]["bootstrap_95_percent_ci"]
    ci2 = g2["bootstrap_90_percent_ci"]
    report = [
        "# v9.2 scrubber ablation analysis",
        "",
        "I compare the existing Gemma 9B / Mistral 7B control with the Gemma 9B / Qwen 7B ablation on the same 260 item IDs.",
        "",
        "The control is historical. This is a sensitivity comparison, not a randomized crossover or proof of a universal causal mechanism.",
        "",
        f"- Pool SHA-256: {POOL_SHA256}",
        f"- Control receipt SHA-256: {BASELINE_SHA256}",
        f"- Ablation receipt SHA-256: {result['ablation_receipt_sha256']}",
        "",
        "## Condition accounting",
        "",
        "| Condition | Complete | Style skips | Failed closed | Missing digit pairs | Joint 1-to-1 | Observed shift | Local generations | External API requests |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |",
        f"| Gemma + Mistral control | {old_summary['complete_item_pairs']} | {old_summary['style_scrub_skips']} | {old_summary['failed_closed']} | {old_summary['missing_digit_pairs']} | {old_summary['joint_1_to_1']}/260 | {pct(old_summary['observed_phase1_to_domain2_shift'])} | {old_summary['local_generation_calls']} | {old_summary['external_inference_api_requests']} |",
        f"| Gemma + Qwen ablation | {new_summary['complete_item_pairs']} | {new_summary['style_scrub_skips']} | {new_summary['failed_closed']} | {new_summary['missing_digit_pairs']} | {new_summary['joint_1_to_1']}/260 | {pct(new_summary['observed_phase1_to_domain2_shift'])} | {new_summary['local_generation_calls']} | {new_summary['external_inference_api_requests']} |",
        "",
        "## Gates",
        "",
        f"- **G1:** {g1_successes}/260 joint 1-to-1 ({pct(g1_successes / N)}); item-bootstrap 95% CI [{pct(ci1[0])}, {pct(ci1[1])}]; pass = {result['G1']['pass']}.",
        f"- **G2:** paired n = {len(paired)}; mean paired shift difference = {pct(g2['mean'])}; TOST p-values = {g2['lower_test_p']}, {g2['upper_test_p']}; bootstrap 90% CI [{pct(ci2[0])}, {pct(ci2[1])}]; pass = {g2['pass']}.",
        f"- **G3:** new-route Manski bounds = [{pct(new_summary['manski_joint_rate_bounds'][0])}, {pct(new_summary['manski_joint_rate_bounds'][1])}]; pass = {result['G3']['pass']}.",
        "",
        "## Paired style-scrub skip diagnostic",
        "",
        f"Control-only skips = {control_only}; ablation-only skips = {ablation_only}; both = {both_skip}; neither = {neither}; paired risk difference (ablation minus control) = {skip_diag['paired_skip_risk_difference_ablation_minus_control']:.4f}; exact two-sided McNemar p = {skip_diag['exact_two_sided_mcnemar_p']}.",
        "",
        "## Phase 1 to Domain 2 transitions",
        "",
        "| Condition | 1-to-1 | 1-to-0 | 0-to-1 | 0-to-0 |",
        "| --- | ---: | ---: | ---: | ---: |",
        f"| Control | {old_summary['transitions_among_observed_pairs']['1_to_1']} | {old_summary['transitions_among_observed_pairs']['1_to_0']} | {old_summary['transitions_among_observed_pairs']['0_to_1']} | {old_summary['transitions_among_observed_pairs']['0_to_0']} |",
        f"| Ablation | {new_summary['transitions_among_observed_pairs']['1_to_1']} | {new_summary['transitions_among_observed_pairs']['1_to_0']} | {new_summary['transitions_among_observed_pairs']['0_to_1']} | {new_summary['transitions_among_observed_pairs']['0_to_0']} |",
        "",
        "Skipped, missing, and fail-closed rows remain in the 260-item accounting. The gates apply only to this fixed pool and protocol.",
        "",
    ]
    output_md.write_text("\n".join(report), encoding="utf-8", newline="\n")
    print(f"Wrote {output_json}")
    print(f"Wrote {output_md}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
