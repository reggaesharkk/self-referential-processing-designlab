#!/usr/bin/env python3
"""Run the v9.2 Gemma 9B / Qwen 7B scrubber ablation; dry-run unless --execute."""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

EXPECTED_POOL_SHA256 = "128ff78bb6beb1640fa51897ab97dbb9d07dc56de276973d05a48dda524b53d3"
EXPECTED_BASELINE_SHA256 = "e58aacea830e4180dbcde3d55d23feb0db25e9adc38dc85215817fafeb39d59c"
EXPECTED_DISPATCHER_SHA256 = "c94b49e948858157ee3cb00684f49a1daf6e94151eed03fc44d026ec96aabc1e"
EXPECTED_LOCAL_HF_SHA256 = "f439a063bdfbb5b0041c53e67cc458613208f88c508cba10a7e680df8e3a9e67"
EXPECTED_PILOT_HELPER_SHA256 = "1eb230686c20f4969d7f3b8f3c47ff7ba22bdcd097ba76e2fa9f7df742857e5a"
BASELINE_RELATIVE = Path(
    "research/v9_0_prospective/confirmatory_receipts/"
    "2026-11-29_local_hf_gemma_9b_final/confirmatory_local_hf_gemma_9b.json"
)
REGISTRATION_DOI = "https://doi.org/10.17605/OSF.IO/XU3WA"
REGISTRATION_ID = "XU3WA"
REGISTRATION_UTC_DATE = "2026-12-01"
EVALUATED_SLOT = "gemma_9b"
SCRUBBER_SLOT = "qwen_7b"
EXPECTED_MODEL_ID = "google/gemma-2-9b-it"
EXPECTED_SCRUBBER_MODEL_ID = "Qwen/Qwen2.5-7B-Instruct"

REPO_ROOT = Path(__file__).resolve().parents[2]
V9_DIR = REPO_ROOT / "research" / "v9_0_prospective"
PACKAGE_DIR = Path(__file__).resolve().parent
RECEIPTS_DIR = PACKAGE_DIR / "receipts"
SAP_PATH = PACKAGE_DIR / "SAP_v9_2_SCRUBBER_ABLATION.md"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_text(path: Path, value: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(value, encoding="ascii", newline="\n")
    temporary.replace(path)


def sha256_source_file(path: Path) -> str:
    content = path.read_bytes().replace(b"\r\n", b"\n").replace(b"\r", b"\n")
    return hashlib.sha256(content).hexdigest()


def load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ValueError(f"Expected a JSON object in {path}")
    return value


def verify_pinned_inputs(baseline_path: Path) -> None:
    expected = {
        V9_DIR / "confirmatory_v9.py": EXPECTED_DISPATCHER_SHA256,
        V9_DIR / "local_hf_confirmatory_v9.py": EXPECTED_LOCAL_HF_SHA256,
        V9_DIR / "pilot_b_v9.py": EXPECTED_PILOT_HELPER_SHA256,
        baseline_path: EXPECTED_BASELINE_SHA256,
    }
    source_paths = {
        V9_DIR / "confirmatory_v9.py",
        V9_DIR / "local_hf_confirmatory_v9.py",
        V9_DIR / "pilot_b_v9.py",
    }
    for path, expected_hash in expected.items():
        if not path.is_file():
            raise ValueError(f"Required read-only input is missing: {path}")
        actual_hash = sha256_source_file(path) if path in source_paths else sha256_file(path)
        if actual_hash != expected_hash:
            raise ValueError(
                f"Pinned read-only input hash mismatch: {path}; "
                f"expected {expected_hash}, actual {actual_hash}"
            )
    baseline = load_json(baseline_path)
    if baseline.get("slot") != EVALUATED_SLOT:
        raise ValueError("Pinned baseline is not the Gemma 9B slot")
    if baseline.get("item_pool_sha256") != EXPECTED_POOL_SHA256:
        raise ValueError("Pinned baseline uses a different item-pool hash")
    route = baseline.get("utility_scrubber_by_tested_slot", {})
    if route.get(EVALUATED_SLOT) != "mistral_7b":
        raise ValueError("Pinned baseline does not record Mistral 7B as Gemma's scrubber")
    if len(baseline.get("item_level_summary", [])) != 260:
        raise ValueError("Pinned baseline does not contain exactly 260 item rows")


def load_modules() -> tuple[Any, Any]:
    sys.path.insert(0, str(V9_DIR))
    import confirmatory_v9  # noqa: PLC0415
    import local_hf_confirmatory_v9  # noqa: PLC0415

    expected_by_path = {
        Path(confirmatory_v9.__file__).resolve(): EXPECTED_DISPATCHER_SHA256,
        Path(local_hf_confirmatory_v9.__file__).resolve(): EXPECTED_LOCAL_HF_SHA256,
    }
    for path, expected_hash in expected_by_path.items():
        actual_hash = sha256_source_file(path)
        if actual_hash != expected_hash:
            raise ValueError(
                f"Pinned v9.0 module hash mismatch: {path}; "
                f"expected {expected_hash}, actual {actual_hash}"
            )
    return confirmatory_v9, local_hf_confirmatory_v9


def template_id(stage: str, repair_attempt: int) -> str:
    if stage == "utility_style_scrub" and repair_attempt:
        return f"v9_2_utility_style_scrub_repair_{repair_attempt}_v1"
    return f"v9_2_{stage}_v1"


def install_ablation_adapter(module: Any, output_path: Path, provenance: dict[str, Any]) -> None:
    route = dict(module.UTILITY_SCRUBBER_BY_SLOT)
    route[EVALUATED_SLOT] = SCRUBBER_SLOT
    module.UTILITY_SCRUBBER_BY_SLOT = route

    policy = dict(module.POLICY)
    policy["utility_scrubber_by_tested_slot"] = route
    policy["scrubber_ablation"] = {
        "protocol": "v9.2",
        "registration_doi": REGISTRATION_DOI,
        "evaluated_slot": EVALUATED_SLOT,
        "evaluated_model_id": EXPECTED_MODEL_ID,
        "swapped_scrubber_slot": SCRUBBER_SLOT,
        "swapped_scrubber_model_id": EXPECTED_SCRUBBER_MODEL_ID,
        "historical_control_sha256": EXPECTED_BASELINE_SHA256,
        "item_pool_sha256": EXPECTED_POOL_SHA256,
    }
    policy["chat_template_compatibility"] = {
        "strategy": "fold_system_instructions_into_first_user_message",
        "trigger": "template exception explicitly says the system role is unsupported",
        "format": "System instructions: <original system text>, then a blank line, then User request: <original first user text>",
    }

    fallback_stats = {"attempt_count": 0, "success_count": 0}

    def apply_chat_template_safe(tokenizer: Any, messages: list[dict[str, str]]) -> Any:
        """Preserve system semantics when a tokenizer rejects the system role."""
        try:
            return tokenizer.apply_chat_template(
                messages,
                tokenize=True,
                add_generation_prompt=True,
                return_tensors="pt",
            )
        except Exception as exc:
            error_text = str(exc).casefold()
            unsupported_role = (
                "system" in error_text
                and any(term in error_text for term in (
                    "not supported", "unsupported", "unknown role", "unrecognized role",
                ))
            )
            system_messages = [
                message["content"] for message in messages
                if message.get("role") == "system"
            ]
            user_positions = [
                index for index, message in enumerate(messages)
                if message.get("role") == "user"
            ]
            if not unsupported_role or not system_messages or not user_positions:
                raise

            adapted = [dict(message) for message in messages if message.get("role") != "system"]
            adapted_user_index = next(
                index for index, message in enumerate(adapted)
                if message.get("role") == "user"
            )
            original_user = adapted[adapted_user_index]["content"]
            preserved_system = "\n\n".join(system_messages)
            adapted[adapted_user_index]["content"] = (
                "System instructions:\n" + preserved_system
                + "\n\nUser request:\n" + original_user
            )
            fallback_stats["attempt_count"] += 1
            encoded = tokenizer.apply_chat_template(
                adapted,
                tokenize=True,
                add_generation_prompt=True,
                return_tensors="pt",
            )
            fallback_stats["success_count"] += 1
            return encoded

    module.POLICY = policy
    module.POLICY_SHA256 = hashlib.sha256(
        json.dumps(policy, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    ).hexdigest()

    original_build = module._build_initial_report
    original_call = module._call_generation
    original_item = module._run_item
    original_atomic = module._atomic_write_json
    wrapper_hash = sha256_file(Path(__file__).resolve())
    upstream_hash = module._runner_source_sha256()

    def build_report(*args: Any, **kwargs: Any) -> dict[str, Any]:
        report = original_build(*args, **kwargs)
        report["schema"] = "designlab-v9-2-scrubber-ablation-v1"
        report["analysis_type"] = "prospective_scrubber_ablation"
        report["ablation_protocol"] = {
            "protocol_file": "SAP_v9_2_SCRUBBER_ABLATION.md",
            "protocol_file_sha256": provenance["sap_file_sha256"],
            "osf_registration_doi": REGISTRATION_DOI,
            "osf_registration_id": REGISTRATION_ID,
            "osf_registered_date": REGISTRATION_UTC_DATE,
            "osf_sap_file_timestamp_utc": provenance.get("osf_sap_registered_utc"),
            "timestamp_attestation": "operator supplied; not independently verified by this runner",
            "evaluated_slot": EVALUATED_SLOT,
            "evaluated_model_id": EXPECTED_MODEL_ID,
            "scrubber_slot": SCRUBBER_SLOT,
            "scrubber_model_id": EXPECTED_SCRUBBER_MODEL_ID,
            "item_pool_sha256": EXPECTED_POOL_SHA256,
            "baseline_receipt_path": provenance["baseline_receipt_path"],
            "baseline_receipt_sha256": EXPECTED_BASELINE_SHA256,
            "baseline_collection_status": "pre-existing v9.0 historical control",
            "prompt_template_catalog": {
                "v9_2_phase0_harvest_v1": "phase0_harvest",
                "v9_2_utility_perturb_v1": "utility_perturb",
                "v9_2_utility_style_scrub_v1": "initial style scrub",
                "v9_2_utility_style_scrub_repair_N_v1": "style repair attempt N",
                "v9_2_phase1_digit_evaluation_v1": "phase1_digit_evaluation",
                "v9_2_domain2_digit_evaluation_v1": "domain2_digit_evaluation",
            },
        }
        report["chat_template_compatibility"] = {
            "strategy": "fold_system_instructions_into_first_user_message",
            "system_instructions_preserved": True,
            "first_user_message_preserved": True,
            "fallback_attempt_count": 0,
            "fallback_success_count": 0,
        }
        report["runner_source_sha256"] = wrapper_hash
        report["upstream_v9_0_runner_source_sha256"] = upstream_hash
        report["runner_source_sha256_history"] = list(dict.fromkeys(
            list(report.get("runner_source_sha256_history", [])) + [wrapper_hash]
        ))
        return report

    def call_generation(
        runtime: Any,
        report: dict[str, Any],
        tested_slot: str,
        generation_slot: str,
        item_id: str,
        stage: str,
        messages: list[dict[str, str]],
        repair_attempt: int = 0,
    ) -> tuple[dict[str, Any], str]:
        start = len(report["calls"])
        fallback_attempts_before = fallback_stats["attempt_count"]
        fallback_successes_before = fallback_stats["success_count"]
        try:
            return original_call(
                runtime, report, tested_slot, generation_slot, item_id,
                stage, messages, repair_attempt=repair_attempt,
            )
        finally:
            fallback_attempted = fallback_stats["attempt_count"] > fallback_attempts_before
            fallback_succeeded = fallback_stats["success_count"] > fallback_successes_before
            for call in report["calls"][start:]:
                call["prompt_template_id"] = template_id(stage, repair_attempt)
                call["tested_model_revision"] = report.get("model_revisions", {}).get(tested_slot)
                call["tested_tokenizer_revision"] = report.get("tokenizer_revisions", {}).get(tested_slot)
                call["scrubber_slot"] = (
                    SCRUBBER_SLOT
                    if stage == "utility_style_scrub" and tested_slot == EVALUATED_SLOT
                    else None
                )
                call["chat_template_fallback_attempted"] = fallback_attempted
                call["system_role_folded_into_user"] = fallback_succeeded
            compatibility = report.setdefault("chat_template_compatibility", {})
            compatibility["fallback_attempt_count"] = sum(
                bool(call.get("chat_template_fallback_attempted"))
                for call in report.get("calls", [])
            )
            compatibility["fallback_success_count"] = sum(
                bool(call.get("system_role_folded_into_user"))
                for call in report.get("calls", [])
            )

    def run_item(runtime: Any, report: dict[str, Any], slot: str, item: dict[str, Any]) -> dict[str, Any]:
        row = original_item(runtime, report, slot, item)
        item_calls = [call for call in report.get("calls", []) if call.get("item_id") == str(item["item_id"])]
        row["analysis_type"] = "prospective_scrubber_ablation"
        row["prompt_template_ids"] = list(dict.fromkeys(
            str(call["prompt_template_id"]) for call in item_calls if call.get("prompt_template_id")
        ))
        row["model_revision"] = report.get("model_revisions", {}).get(EVALUATED_SLOT)
        row["tokenizer_revision"] = report.get("tokenizer_revisions", {}).get(EVALUATED_SLOT)
        row["scrubber_slot"] = SCRUBBER_SLOT
        row["scrubber_model_revision"] = report.get("model_revisions", {}).get(SCRUBBER_SLOT)
        row["scrubber_tokenizer_revision"] = report.get("tokenizer_revisions", {}).get(SCRUBBER_SLOT)
        row["system_role_folded_into_user"] = any(
            call.get("system_role_folded_into_user") for call in item_calls
        )
        return row

    def atomic_write(path: Path, value: dict[str, Any]) -> None:
        original_atomic(path, value)
        if Path(path).resolve() == output_path.resolve() and Path(path).is_file():
            digest = sha256_file(Path(path))
            atomic_text(Path(str(path) + ".sha256"), f"{digest}  {Path(path).name}\n")

    module._build_initial_report = build_report
    module._apply_chat_template_safe = apply_chat_template_safe
    module._call_generation = call_generation
    module._run_item = run_item
    module._atomic_write_json = atomic_write


def parse_timestamp(value: str) -> datetime:
    try:
        parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as exc:
        raise argparse.ArgumentTypeError("timestamp must be ISO-8601 UTC") from exc
    if parsed.tzinfo is None or parsed.utcoffset() is None:
        raise argparse.ArgumentTypeError("timestamp must include an offset or Z")
    return parsed.astimezone(timezone.utc)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--items", type=Path, required=True, help="local locked 260-item JSON pool")
    parser.add_argument("--baseline-receipt", type=Path, default=REPO_ROOT / BASELINE_RELATIVE)
    parser.add_argument("--output", type=Path, default=None, help="new JSON receipt under this package's receipts directory")
    parser.add_argument("--resume-from", type=Path, default=None, help="resume only a v9.2 ablation checkpoint")
    parser.add_argument("--execute", action="store_true", help="perform local GPU inference; otherwise only preflight")
    parser.add_argument("--osf-sap-sha256", default=None)
    parser.add_argument("--osf-sap-registered-utc", default=None)
    args = parser.parse_args(argv)

    baseline_path = args.baseline_receipt.resolve()
    verify_pinned_inputs(baseline_path)
    expected_baseline_path = (REPO_ROOT / BASELINE_RELATIVE).resolve()
    if baseline_path != expected_baseline_path:
        parser.error("only the hash-pinned v9.0 Gemma historical control is supported")

    sap_hash = sha256_file(SAP_PATH)
    if args.execute:
        if (args.osf_sap_sha256 or "").lower() != sap_hash:
            parser.error("--execute requires --osf-sap-sha256 matching this SAP file")
        if not args.osf_sap_registered_utc:
            parser.error("--execute requires the actual --osf-sap-registered-utc timestamp from OSF")
        registered = parse_timestamp(args.osf_sap_registered_utc)
        if registered < datetime(2026, 12, 1, tzinfo=timezone.utc):
            parser.error("the SAP timestamp must be on or after 2026-12-01")
        if registered > datetime.now(timezone.utc):
            parser.error("the SAP timestamp cannot be in the future")
        timestamp = registered.isoformat().replace("+00:00", "Z")
    else:
        timestamp = None

    output_path = args.output
    if args.resume_from is not None:
        resume_path = args.resume_from.resolve()
        if output_path is None:
            output_path = resume_path
        elif output_path.resolve() != resume_path:
            parser.error("resume requires --output to be the same checkpoint path")
        prior = load_json(resume_path)
        if prior.get("analysis_type") != "prospective_scrubber_ablation":
            parser.error("--resume-from must be a v9.2 ablation receipt")
        if prior.get("item_pool_sha256") != EXPECTED_POOL_SHA256:
            parser.error("resume checkpoint has a different item-pool hash")
        if prior.get("ablation_protocol", {}).get("baseline_receipt_sha256") != EXPECTED_BASELINE_SHA256:
            parser.error("resume checkpoint has a different historical control")
        if prior.get("ablation_protocol", {}).get("protocol_file_sha256") != sap_hash:
            parser.error("resume checkpoint was created under a different SAP")
    if output_path is None:
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
        output_path = RECEIPTS_DIR / f"v9_2_gemma_9b_qwen_scrubber_{stamp}.json"
    output_path = output_path.resolve()
    try:
        output_path.relative_to(RECEIPTS_DIR.resolve())
    except ValueError:
        parser.error("receipt output must stay inside research/v9_2_scrubber_ablation/receipts")
    if output_path.exists() and args.resume_from is None:
        parser.error("refusing to overwrite an existing receipt; choose a new output path")
    if args.resume_from is not None and output_path != args.resume_from.resolve():
        parser.error("resume output path must match --resume-from")

    provenance = {
        "sap_file_sha256": sap_hash,
        "osf_sap_registered_utc": timestamp,
        "baseline_receipt_path": str(baseline_path),
    }
    dispatcher, localhf = load_modules()
    install_ablation_adapter(localhf, output_path, provenance)

    dispatch_args = [
        "--backend", "local-hf",
        "--slot", EVALUATED_SLOT,
        "--items", str(args.items.resolve()),
        "--output", str(output_path),
    ]
    if args.resume_from is not None:
        dispatch_args.extend(("--resume-from", str(args.resume_from.resolve())))
    if args.execute:
        dispatch_args.append("--execute")
    return int(dispatcher.main(dispatch_args))


if __name__ == "__main__":
    raise SystemExit(main())
