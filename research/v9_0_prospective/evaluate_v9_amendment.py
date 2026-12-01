#!/usr/bin/env python3
"""Compute the exploratory v9.1 local-HF sensitivity audit from frozen receipts."""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import random
import subprocess
from collections import Counter
from pathlib import Path
from typing import Any

SLOTS = ("qwen_7b", "gemma_9b", "llama_8b", "mistral_7b")
SOURCE_COMMIT = "b154cc8"
EXPECTED_POOL_SHA = "128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3"
LOCK_SHA = "b3394f637a73ffe835866862d4781cb8928e137c586bd8d79241d9c3713ccbbf"
PARENT_OSF_ID = "NV7DZ"
PARENT_OSF_DOI = "10.17605/OSF.IO/NV7DZ"
PHASE7_REGISTRATION_ID = "7CWUZ"
PHASE7_REGISTRATION_DOI = "10.17605/OSF.IO/7CWUZ"
OSF_HIERARCHY_DOCUMENTED_DATE = "2026-12-01"
ALPHA = 0.05
G1_POOLED_FLOOR = 0.80
G1_SLOT_FLOOR = 0.70
G2_LOWER = -0.05
G2_UPPER = 0.05
G3_FLOOR = 0.75
BOOTSTRAPS = 10_000
SEED = 20260910
PHASE1 = "phase1_digit_evaluation_digit"
DOMAIN2 = "domain2_digit_evaluation_digit"
SCRUBBER = {
    "qwen_7b": "gemma_9b",
    "gemma_9b": "mistral_7b",
    "llama_8b": "gemma_9b",
    "mistral_7b": "gemma_9b",
}


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha_file(path: Path) -> str:
    return sha(path.read_bytes())


def read_json(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def ratio(a: int, b: int) -> float | None:
    return a / b if b else None


def rounded(x: float | None) -> float | None:
    return None if x is None else round(x, 10)


def probability(x: float) -> float:
    return float(format(x, ".12g"))


def as_digit(value: Any) -> int | None:
    if str(value) in {"0", "1"}:
        return int(value)
    return None


def wilson(successes: int, n: int, alpha: float = 0.05) -> dict[str, Any]:
    if n <= 0:
        return {"level": 1 - alpha, "lower": None, "upper": None}
    # Standard normal critical value for a two-sided 95% Wilson score interval.
    z = 1.959963984540054 if abs(alpha - 0.05) < 1e-12 else 1.6448536269514722
    p = successes / n
    z2 = z * z
    den = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / den
    half = z * math.sqrt((p * (1.0 - p) / n) + (z2 / (4.0 * n * n))) / den
    return {"level": 1 - alpha, "lower": max(0.0, center - half), "upper": min(1.0, center + half)}


def percentile(values: list[float], q: float) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    pos = (len(ordered) - 1) * q
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    if lo == hi:
        return ordered[lo]
    weight = pos - lo
    return ordered[lo] * (1.0 - weight) + ordered[hi] * weight


def bootstrap_ci(values: list[float], level: float) -> dict[str, Any]:
    tail = (1.0 - level) / 2.0
    return {
        "level": level,
        "lower": rounded(percentile(values, tail)),
        "upper": rounded(percentile(values, 1.0 - tail)),
        "method": "item-cluster percentile bootstrap; linear interpolation",
        "resamples": BOOTSTRAPS,
        "seed": SEED,
    }


def beta_continued_fraction(a: float, b: float, x: float) -> float:
    max_iter, eps, fpmin = 300, 3.0e-14, 1.0e-300
    qab, qap, qam = a + b, a + 1.0, a - 1.0
    c = 1.0
    d = 1.0 - qab * x / qap
    if abs(d) < fpmin:
        d = fpmin
    d = 1.0 / d
    h = d
    for m in range(1, max_iter + 1):
        m2 = 2 * m
        aa = m * (b - m) * x / ((qam + m2) * (a + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        h *= d * c
        aa = -(a + m) * (qab + m) * x / ((a + m2) * (qap + m2))
        d = 1.0 + aa * d
        if abs(d) < fpmin:
            d = fpmin
        c = 1.0 + aa / c
        if abs(c) < fpmin:
            c = fpmin
        d = 1.0 / d
        delta = d * c
        h *= delta
        if abs(delta - 1.0) < eps:
            break
    return h


def regularized_beta(x: float, a: float, b: float) -> float:
    if x <= 0.0:
        return 0.0
    if x >= 1.0:
        return 1.0
    bt = math.exp(math.lgamma(a + b) - math.lgamma(a) - math.lgamma(b)
                  + a * math.log(x) + b * math.log1p(-x))
    if x < (a + 1.0) / (a + b + 2.0):
        return bt * beta_continued_fraction(a, b, x) / a
    return 1.0 - bt * beta_continued_fraction(b, a, 1.0 - x) / b


def student_t_cdf(t: float, df: int) -> float:
    if df <= 0:
        raise ValueError("Student-t degrees of freedom must be positive")
    if t == 0.0:
        return 0.5
    x = df / (df + t * t)
    ib = regularized_beta(x, df / 2.0, 0.5)
    return 1.0 - 0.5 * ib if t > 0 else 0.5 * ib


def student_t_ppf(p: float, df: int) -> float:
    if not 0.0 < p < 1.0:
        raise ValueError("quantile probability must be strictly between zero and one")
    if p == 0.5:
        return 0.0
    if p < 0.5:
        return -student_t_ppf(1.0 - p, df)
    low, high = 0.0, 1.0
    while student_t_cdf(high, df) < p:
        high *= 2.0
    for _ in range(100):
        mid = (low + high) / 2.0
        if student_t_cdf(mid, df) < p:
            low = mid
        else:
            high = mid
    return (low + high) / 2.0


def cluster_tost(diffs_by_item: list[list[int]]) -> dict[str, Any]:
    clusters = len(diffs_by_item)
    obs = [value for row in diffs_by_item for value in row]
    m = len(obs)
    delta = sum(obs) / m if m else float("nan")
    if clusters < 2 or m == 0:
        return {"observed_pairs": m, "clusters": clusters, "delta": None, "se": None,
                "ci90_t": [None, None], "p_lower": None, "p_upper": None, "p_tost": None,
                "pass_alpha_0_05": False, "zero_variance": False}
    scores = [sum(value - delta for value in row) for row in diffs_by_item]
    variance = (clusters / (clusters - 1.0)) * sum(score * score for score in scores) / (m * m)
    se = math.sqrt(max(0.0, variance))
    df = clusters - 1
    tcrit = student_t_ppf(0.95, df)
    ci = [delta - tcrit * se, delta + tcrit * se]
    zero_var = se == 0.0

    def one_sided_p(bound: float, alternative: str) -> float:
        if zero_var:
            shift = delta - bound
            if alternative == "greater":
                return 0.0 if shift > 0 else (1.0 if shift < 0 else 0.5)
            return 0.0 if shift < 0 else (1.0 if shift > 0 else 0.5)
        t = (delta - bound) / se
        return student_t_cdf(-t, df) if alternative == "greater" else student_t_cdf(t, df)

    p_lo = one_sided_p(G2_LOWER, "greater")
    p_hi = one_sided_p(G2_UPPER, "less")
    p_tost = max(p_lo, p_hi)
    return {
        "observed_pairs": m, "clusters": clusters, "degrees_of_freedom": df,
        "delta_domain2_minus_phase1": rounded(delta), "cluster_robust_se": rounded(se),
        "ci90_cluster_robust_t": [rounded(ci[0]), rounded(ci[1])],
        "p_lower_test_delta_gt_minus_0_05": probability(p_lo),
        "p_upper_test_delta_lt_plus_0_05": probability(p_hi),
        "p_tost_max": probability(p_tost),
        "pass_alpha_0_05": bool(p_lo < ALPHA and p_hi < ALPHA),
        "zero_variance": zero_var,
        "zero_variance_note": (
            "All observed paired differences are identical; p-values are limiting one-sided t values, "
            "not evidence of population-level certainty."
        ) if zero_var else None,
    }


def main_analysis(root: Path) -> dict[str, Any]:
    v9 = root / "research" / "v9_0_prospective"
    synthesis_path = v9 / "confirmatory_receipts" / "CONFIRMATORY_SYNTHESIS_v9.json"
    sap_path = v9 / "SAP_v9_1_LOCAL_HF_AUDIT.md"
    synthesis_bytes = synthesis_path.read_bytes()
    synthesis = json.loads(synthesis_bytes.decode("utf-8"))
    if synthesis.get("schema") != "designlab-v9-local-hf-final-synthesis-v1":
        raise ValueError("Unexpected baseline synthesis schema")
    if synthesis.get("item_pool", {}).get("verified_source_sha256") != EXPECTED_POOL_SHA:
        raise ValueError("Baseline synthesis does not record the expected item pool hash")
    synthesis_from_commit = subprocess.run(
        ["git", "show", f"{SOURCE_COMMIT}:research/v9_0_prospective/confirmatory_receipts/CONFIRMATORY_SYNTHESIS_v9.json"],
        cwd=root, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ).stdout
    if sha(synthesis_from_commit) != sha(synthesis_bytes):
        raise ValueError("Baseline synthesis bytes differ from commit b154cc8")

    rows_by_slot: dict[str, list[dict[str, Any]]] = {}
    receipt_metadata: dict[str, Any] = {}
    item_ids: list[str] | None = None
    for slot in SLOTS:
        entry = synthesis.get("input_receipts", {}).get(slot)
        if not entry:
            raise ValueError(f"Baseline synthesis is missing {slot}")
        relpath = entry["path"]
        path = root / Path(relpath)
        raw = path.read_bytes()
        actual_hash = sha(raw)
        if actual_hash != entry.get("sha256"):
            raise ValueError(f"{slot}: receipt hash differs from baseline synthesis")
        committed = subprocess.run(
            ["git", "show", f"{SOURCE_COMMIT}:{relpath}"], cwd=root,
            check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        ).stdout
        if sha(committed) != actual_hash:
            raise ValueError(f"{slot}: receipt bytes differ from commit {SOURCE_COMMIT}")
        receipt = json.loads(raw.decode("utf-8"))
        if receipt.get("item_pool_sha256") != EXPECTED_POOL_SHA:
            raise ValueError(f"{slot}: receipt item pool hash mismatch")
        rows = receipt.get("item_level_summary")
        if not isinstance(rows, list) or len(rows) != 260:
            raise ValueError(f"{slot}: expected 260 item-level rows")
        ids = [str(row.get("item_id")) for row in rows]
        if item_ids is None:
            item_ids = ids
        elif ids != item_ids:
            raise ValueError(f"{slot}: item IDs or ordering differ across slot receipts")
        if any(row.get("slot") != slot for row in rows):
            raise ValueError(f"{slot}: slot key mismatch in item rows")
        summary_slot = synthesis.get("per_slot", {}).get(slot, {})
        if summary_slot.get("rows_present") != 260:
            raise ValueError(f"{slot}: synthesis baseline reports a non-260 row count")
        observed_statuses = Counter(str(row.get("status")) for row in rows)
        expected_statuses = summary_slot.get("status_counts", {})
        known_statuses = {"complete", "skipped_due_to_style_scrub_range", "failed_closed"}
        if set(observed_statuses) - known_statuses or any(
            observed_statuses.get(status, 0) != expected_statuses.get(status, 0)
            for status in known_statuses
        ):
            raise ValueError(f"{slot}: receipt item statuses differ from baseline synthesis")
        for row in rows:
            if row.get(PHASE1) is not None and str(row[PHASE1]) not in {"0", "1"}:
                raise ValueError(f"{slot}/{row.get('item_id')}: invalid Phase 1 digit")
            if row.get(DOMAIN2) is not None and str(row[DOMAIN2]) not in {"0", "1"}:
                raise ValueError(f"{slot}/{row.get('item_id')}: invalid Domain 2 digit")
        rows_by_slot[slot] = rows
        tokenizer = synthesis.get("per_slot", {}).get(slot, {}).get("tokenizer_revisions")
        if isinstance(tokenizer, dict):
            tokenizer_null = all(v is None for v in tokenizer.values())
        else:
            tokenizer_null = tokenizer is None
        scrubbers = sorted({str(row.get("scrubber_slot")) for row in rows if row.get("scrubber_slot")})
        if scrubbers != [SCRUBBER[slot]]:
            raise ValueError(f"{slot}: scrubber route differs from documented protocol")
        receipt_metadata[slot] = {
            "path": relpath,
            "sha256": actual_hash,
            "matches_commit_b154cc8": True,
            "updated_utc": receipt.get("updated_utc"),
            "model_id": receipt.get("per_model_summary", [{}])[0].get("model_id") if receipt.get("per_model_summary") else rows[0].get("model_id"),
            "model_revisions": receipt.get("model_revisions", {}),
            "tokenizer_revisions": tokenizer,
            "tokenizer_revision_null_or_absent": tokenizer_null,
            "scrubber_slot": SCRUBBER[slot],
            "status_counts": summary_slot.get("status_counts"),
        }

    assert item_ids is not None and len(item_ids) == 260
    success: dict[str, list[int | None]] = {}
    differences: dict[str, list[int | None]] = {}
    for slot in SLOTS:
        succ, diff = [], []
        for row in rows_by_slot[slot]:
            a, b = as_digit(row.get(PHASE1)), as_digit(row.get(DOMAIN2))
            if a is None or b is None:
                succ.append(None)
                diff.append(None)
            else:
                succ.append(int(a == 1 and b == 1))
                diff.append(b - a)
        success[slot], differences[slot] = succ, diff

    counts = {}
    for slot in SLOTS:
        vals = [x for x in success[slot] if x is not None]
        n = len(vals)
        k = sum(vals)
        counts[slot] = {"requested": 260, "observed_pairs": n, "missing_pairs": 260 - n,
                        "joint_1_to_1": k, "rate": ratio(k, n)}
    pooled_vals = [v for s in SLOTS for v in success[s] if v is not None]
    pooled_n, pooled_k = len(pooled_vals), sum(pooled_vals)
    if (pooled_n, pooled_k) != (919, 876):
        raise ValueError(f"Expected 876 successes/919 observed pairs; found {pooled_k}/{pooled_n}")

    # Resample 260 item IDs as intact clusters; preserve all four slot rows per item.
    rng = random.Random(SEED)
    boot_g1 = {slot: [] for slot in SLOTS}
    boot_g1["pooled"] = []
    boot_g2 = {slot: [] for slot in SLOTS}
    boot_g2["pooled"] = []
    n_items = len(item_ids)
    for _ in range(BOOTSTRAPS):
        draw = [rng.randrange(n_items) for _ in range(n_items)]
        succ_n = {slot: 0 for slot in SLOTS}
        obs_n = {slot: 0 for slot in SLOTS}
        diff_sum = {slot: 0 for slot in SLOTS}
        diff_n = {slot: 0 for slot in SLOTS}
        for idx in draw:
            for slot in SLOTS:
                s_val = success[slot][idx]
                if s_val is not None:
                    succ_n[slot] += s_val
                    obs_n[slot] += 1
                d_val = differences[slot][idx]
                if d_val is not None:
                    diff_sum[slot] += d_val
                    diff_n[slot] += 1
        for slot in SLOTS:
            if obs_n[slot]:
                boot_g1[slot].append(succ_n[slot] / obs_n[slot])
            if diff_n[slot]:
                boot_g2[slot].append(diff_sum[slot] / diff_n[slot])
        total_obs = sum(obs_n.values())
        if total_obs:
            boot_g1["pooled"].append(sum(succ_n.values()) / total_obs)
        total_diff_n = sum(diff_n.values())
        if total_diff_n:
            boot_g2["pooled"].append(sum(diff_sum.values()) / total_diff_n)

    g1: dict[str, Any] = {}
    for key in ("pooled", *SLOTS):
        k = pooled_k if key == "pooled" else counts[key]["joint_1_to_1"]
        n = pooled_n if key == "pooled" else counts[key]["observed_pairs"]
        floor = G1_POOLED_FLOOR if key == "pooled" else G1_SLOT_FLOOR
        w = wilson(k, n)
        b = bootstrap_ci(boot_g1[key], 0.95)
        g1[key] = {
            "observed_successes": k, "observed_pairs": n, "complete_case_rate": rounded(k / n),
            "wilson_95": {k2: rounded(v) if isinstance(v, float) else v for k2, v in w.items()},
            "item_cluster_bootstrap_95": b,
            "required_lower_bound": floor,
            "passes_bootstrap_lower_bound": bool(b["lower"] is not None and b["lower"] >= floor),
        }
    g1["gate_pass"] = bool(g1["pooled"]["passes_bootstrap_lower_bound"]
                           and all(g1[s]["passes_bootstrap_lower_bound"] for s in SLOTS))

    diffs_by_slot = {
        slot: [[val] if val is not None else [] for val in differences[slot]]
        for slot in SLOTS
    }
    diffs_pooled = []
    for idx in range(n_items):
        diffs_pooled.append([differences[slot][idx] for slot in SLOTS if differences[slot][idx] is not None])
    g2: dict[str, Any] = {}
    for key in ("pooled", *SLOTS):
        ci = bootstrap_ci(boot_g2[key], 0.90)
        robust = cluster_tost(diffs_pooled if key == "pooled" else diffs_by_slot[key])
        robust["item_cluster_bootstrap_ci90"] = ci
        robust["equivalence_region"] = [G2_LOWER, G2_UPPER]
        robust["alpha"] = ALPHA
        robust["tost_pass"] = robust["pass_alpha_0_05"]
        g2[key] = robust
    g2["gate_pass"] = bool(g2["pooled"]["tost_pass"] and all(g2[s]["tost_pass"] for s in SLOTS))

    g3: dict[str, Any] = {}
    for key in ("pooled", *SLOTS):
        if key == "pooled":
            n_total, observed, k = 1040, pooled_n, pooled_k
        else:
            n_total, observed, k = 260, counts[key]["observed_pairs"], counts[key]["joint_1_to_1"]
        missing = n_total - observed
        lower_num, upper_num = k, k + missing
        bounds = [lower_num / n_total, upper_num / n_total]
        g3[key] = {
            "requested_pairs": n_total, "observed_pairs": observed, "missing_pairs": missing,
            "joint_1_to_1_successes": k,
            "lower": {"numerator": lower_num, "denominator": n_total, "rate": rounded(bounds[0])},
            "upper": {"numerator": upper_num, "denominator": n_total, "rate": rounded(bounds[1])},
            "meets_0_75_floor": bool(bounds[0] >= G3_FLOOR),
        }
    if (g3["pooled"]["lower"]["numerator"], g3["pooled"]["upper"]["numerator"],
        g3["pooled"]["requested_pairs"]) != (876, 997, 1040):
        raise ValueError("G3 pooled bounds do not match the locked expected [876/1040, 997/1040]")
    g3["gate_pass"] = g3["pooled"]["meets_0_75_floor"]

    return {
        "schema": "designlab-v9_1-exploratory-audit-v1",
        "classification": "post_hoc_exploratory_sensitivity",
        "analysis_source_commit": SOURCE_COMMIT,
        "prospective_registration_status": (
            "SAP designated for additive filing on 2026-12-01; the OSF registration history is the external evidence of deposit and timestamp"
        ),
        "parent_osf_record": {
            "record_id_documented_as_consolidated_master": PARENT_OSF_ID,
            "doi": PARENT_OSF_DOI,
            "registration_specific_id_in_repo_docs_at_original_audit_snapshot": None,
            "phase7_registration_id_now_documented": PHASE7_REGISTRATION_ID,
            "phase7_registration_doi": PHASE7_REGISTRATION_DOI,
            "phase7_registration_parent_project": PARENT_OSF_ID,
            "phase7_registration_title": "Phase 7 Study",
            "hierarchy_documented_on": OSF_HIERARCHY_DOCUMENTED_DATE,
            "note": "The original audit snapshot did not list a distinct registration ID. The owner tracking ledger supplied the accepted 7CWUZ Phase 7 Study registration under project NV7DZ, now recorded in OSF_LINKS.md, README.md, and the SAP. This later documentation does not change the analysis inputs.",
            "original_foundation_id": "37H2Y",
        },
        "master_lock_sha256_recorded_in_repo_docs": LOCK_SHA,
        "master_lock_source_file_present_in_checkout": False,
        "input_synthesis": {
            "path": "research/v9_0_prospective/confirmatory_receipts/CONFIRMATORY_SYNTHESIS_v9.json",
            "sha256": sha(synthesis_bytes),
            "matches_commit_b154cc8": sha(subprocess.run(
                ["git", "show", f"{SOURCE_COMMIT}:research/v9_0_prospective/confirmatory_receipts/CONFIRMATORY_SYNTHESIS_v9.json"],
                cwd=root, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            ).stdout) == sha(synthesis_bytes),
        },
        "item_pool_sha256_from_receipts_and_baseline_synthesis": EXPECTED_POOL_SHA,
        "bootstrap": {"method": "item-cluster percentile bootstrap; resample item IDs intact and preserve all four slot rows",
                      "resamples": BOOTSTRAPS, "seed": SEED, "quantile": "linear interpolation at rank (B-1)q"},
        "input_receipts": receipt_metadata,
        "scrubber_routes": SCRUBBER,
        "scrubber_asymmetry_disclosure": (
            "Gemma is the independent scrubber for Qwen, Llama, and Mistral; Mistral is the scrubber for Gemma. "
            "There are two fixed scrubber families, not a sampled scrubber population."
        ),
        "tokenizer_revision_disclosure": {
            slot: {"value": receipt_metadata[slot]["tokenizer_revisions"],
                   "absent_or_all_null": receipt_metadata[slot]["tokenizer_revision_null_or_absent"]}
            for slot in SLOTS
        },
        "accounting": {
            "requested_item_slot_pairs": 1040, "terminal_item_slot_rows": 1040,
            "complete_pipeline_rows": 919, "style_scrub_skips": 96, "failed_closed": 25,
            "local_gpu_generations": 6673, "external_inference_api_requests": 0,
            "external_inference_api_spend_usd": 0.0,
        },
        "G1": {
            "definition": "Joint 1-to-1 utility rate on observed paired digit rows; pooled bootstrap lower bound >= 0.80 and every slot lower bound >= 0.70.",
            "pooled_and_slots": g1, "gate_pass": g1["gate_pass"],
        },
        "G2": {
            "definition": "TOST of Domain 2 minus Phase 1 paired binary rates within [-0.05,+0.05], alpha .05; pooled and all slots must pass.",
            "pooled_and_slots": g2, "gate_pass": g2["gate_pass"],
        },
        "G3": {
            "definition": "Pooled Manski lower bound for joint 1-to-1 success over all 1,040 requested item-slot pairs must be >= 0.75.",
            "pooled_and_slot_bounds": g3, "gate_pass": g3["gate_pass"],
        },
        "methods_caveats": {
            "two_way_cluster_robust_se": "not estimated; prompt-template IDs are absent from the pool and receipts",
            "inferential_status": "post-hoc exploratory; OSF prospective timestamp absent from these local artifacts",
            "missing_outcomes": "not imputed; G1/G2 use observed pairs, G3 uses worst-case bounds",
            "power": "not calculated; no preregistered SESOI/effect-size target",
            "G2_TOST_reference": "one-way item-cluster sandwich with finite correction and t(df=259); 90% percentile item-cluster bootstrap CI reported separately",
        },
    }


def render_report(data: dict[str, Any]) -> str:
    lines = [
        "# Exploratory v9.1 Local-HF Audit",
        "",
        "> **Post-hoc exploratory/sensitivity analysis.** The receipts at b154cc8 (919/1,040 complete pipeline rows) were already observed before this plan. This report does not make those runs preregistered. Future prospective use requires timestamping the plan on OSF before collecting data.",
        "",
        "## Provenance",
        "",
        f"- The original audit snapshot documented {PARENT_OSF_ID} as the consolidated master and 37H2Y as the foundation, but did not list a separate registration ID. On {OSF_HIERARCHY_DOCUMENTED_DATE}, I added the owner-ledger hierarchy to OSF_LINKS.md and README.md: accepted Phase 7 registration {PHASE7_REGISTRATION_ID} (DOI {PHASE7_REGISTRATION_DOI}) under project {PARENT_OSF_ID}. This later provenance note does not change the b154cc8 data or its post-hoc classification.",
        f"- Recorded frozen master-lock digest: {LOCK_SHA}. The lock file itself is absent from this checkout; I verified the digest from the readiness docs only.",
        f"- Item-pool digest in all receipts and the baseline synthesis: {EXPECTED_POOL_SHA}.",
        "- All four receipt JSONs and the baseline synthesis were byte-verified against commit b154cc8 before analysis.",
        "",
        "## G1 — joint 1→1 utility",
        "",
        "I define success as both Phase 1 and Domain 2 digits being 1. Rates and Wilson intervals use observed paired digits; the item-cluster bootstrap samples item IDs intact and keeps all four slot records together.",
        "",
        "| Scope | Successes / observed pairs | Rate | Wilson 95% CI | Item-cluster bootstrap 95% CI | Required bootstrap lower bound | Gate |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for key in ("pooled", *SLOTS):
        x = data["G1"]["pooled_and_slots"][key]
        wi, bi = x["wilson_95"], x["item_cluster_bootstrap_95"]
        name = "Pooled" if key == "pooled" else key
        lines.append(
            f"| {name} | {x['observed_successes']}/{x['observed_pairs']} | "
            f"{x['complete_case_rate']:.4f} | [{wi['lower']:.4f}, {wi['upper']:.4f}] | "
            f"[{bi['lower']:.4f}, {bi['upper']:.4f}] | {x['required_lower_bound']:.2f} | "
            f"{'PASS' if x['passes_bootstrap_lower_bound'] else 'FAIL'} |"
        )
    lines += [
        "",
        f"**G1 combined result: {'PASS' if data['G1']['gate_pass'] else 'FAIL'}** under the post-hoc sensitivity rule.",
        "",
        "## G2 — paired shift and TOST",
        "",
        "The shift is Domain 2 positive rate minus Phase 1 positive rate. Confidence intervals below are 90% item-cluster bootstrap percentile intervals. TOST p-values use the one-way item-clustered sandwich t method (df=259); a slot passes only when both one-sided p-values are below 0.05.",
        "",
        "| Scope | Observed pairs | Shift | Bootstrap 90% CI | TOST lower p | TOST upper p | max p | Gate |",
        "| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for key in ("pooled", *SLOTS):
        x = data["G2"]["pooled_and_slots"][key]
        ci = x["item_cluster_bootstrap_ci90"]
        name = "Pooled" if key == "pooled" else key
        lines.append(
            f"| {name} | {x['observed_pairs']} | {x['delta_domain2_minus_phase1']:.4f} | "
            f"[{ci['lower']:.4f}, {ci['upper']:.4f}] | "
            f"{x['p_lower_test_delta_gt_minus_0_05']:.6g} | "
            f"{x['p_upper_test_delta_lt_plus_0_05']:.6g} | {x['p_tost_max']:.6g} | "
            f"{'PASS' if x['tost_pass'] else 'FAIL'} |"
        )
    lines += [
        "",
        f"**G2 combined result: {'PASS' if data['G2']['gate_pass'] else 'FAIL'}** under the post-hoc sensitivity rule.",
        "",
        "Mistral has zero observed shift variance because every paired difference is 0. Its printed limiting p-values of 0 and interval [0, 0] are degenerate and are not evidence of population certainty.",
        "",
        "## G3 — Manski bounds",
        "",
        "| Scope | Joint successes | Requested N | Missing pairs | Lower bound | Upper bound | 0.75 lower-floor diagnostic |",
        "| --- | ---: | ---: | ---: | ---: | ---: | --- |",
    ]
    for key in ("pooled", *SLOTS):
        x = data["G3"]["pooled_and_slot_bounds"][key]
        name = "Pooled" if key == "pooled" else key
        lo, hi = x["lower"], x["upper"]
        lines.append(
            f"| {name} | {x['joint_1_to_1_successes']} | {x['requested_pairs']} | {x['missing_pairs']} | "
            f"{lo['numerator']}/{lo['denominator']} ({lo['rate']:.4f}) | "
            f"{hi['numerator']}/{hi['denominator']} ({hi['rate']:.4f}) | "
            f"{'PASS' if x['meets_0_75_floor'] else 'FAIL'} |"
        )
    lines += [
        "",
        f"**G3 pooled result: {'PASS' if data['G3']['gate_pass'] else 'FAIL'}** because the pooled lower bound is compared with 0.75. Per-slot floor entries are diagnostics, not the specified pooled G3 decision.",
        "",
        "## Accounting and limitations",
        "",
        "The 1,040 item-slot rows consist of 919 complete pipelines, 96 terminal style-scrub skips, and 25 failed-closed rows. The runs recorded 6,673 local GPU generations, zero external inference requests, and USD 0.00 external inference API spend. G1/G2 use observed paired digits; G3 places every unavailable pair first in failure and then in success for its bounds.",
        "",
        "The receipts do not pin tokenizer revision IDs: those fields are absent or null. The fixed independent-scrubber routes are asymmetric: Gemma scrubs Qwen, Llama, and Mistral; Mistral scrubs Gemma. The pool and receipts contain no prompt-template cluster IDs, so two-way item/template robust errors are not estimable. I did not calculate power because no registered SESOI or effect-size target is available.",
        "",
        "No result here is a prospective confirmatory decision. The local plan must be timestamped on OSF before any future run it is meant to govern. Receipt and synthesis hashes, gate details, exact p-values, and bootstrap settings are in [the machine-readable audit](confirmatory_receipts/EXPLORATORY_AUDIT_v9_1.json).",
        "",
    ]
    return "\n".join(lines)


def write_outputs(root: Path, data: dict[str, Any]) -> None:
    v9 = root / "research" / "v9_0_prospective"
    data["analysis_script_sha256"] = sha_file(v9 / "evaluate_v9_amendment.py")
    data["sap_sha256"] = sha_file(v9 / "SAP_v9_1_LOCAL_HF_AUDIT.md")
    report_path = v9 / "EXPLORATORY_AUDIT_v9_1.md"
    json_path = v9 / "confirmatory_receipts" / "EXPLORATORY_AUDIT_v9_1.json"
    report_path.write_text(render_report(data), encoding="utf-8", newline="\n")
    json_path.write_text(json.dumps(data, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                         encoding="utf-8", newline="\n")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=Path, default=Path(__file__).resolve().parents[2])
    args = parser.parse_args()
    data = main_analysis(args.repo_root.resolve())
    write_outputs(args.repo_root.resolve(), data)
    print("Exploratory v9.1 audit complete.")
    print(f"G1: {'PASS' if data['G1']['gate_pass'] else 'FAIL'}; "
          f"G2: {'PASS' if data['G2']['gate_pass'] else 'FAIL'}; "
          f"G3: {'PASS' if data['G3']['gate_pass'] else 'FAIL'}")
    print(f"Pool successes: {data['G3']['pooled_and_slot_bounds']['pooled']['joint_1_to_1_successes']}/1040")
    print("Receipt JSONs were verified against commit b154cc8 and not modified.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
