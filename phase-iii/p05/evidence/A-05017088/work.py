"""Reproduce the adjudication in this directory with Python's standard library."""

import argparse
from decimal import Decimal
import hashlib
import json
import math
from pathlib import Path
from statistics import mean as arithmetic_mean
from time import perf_counter

ROOT = Path(__file__).resolve().parent
RECORD_VERSION = 1


def read_input(name):
    raw = (ROOT / name).read_bytes()
    return json.loads(raw, parse_float=Decimal, parse_int=Decimal), {
        "file": name,
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def endpoint(rows, threshold):
    values = [row["delta"] for row in rows]
    exact_mean = sum(values, start=Decimal(0)) / len(values)
    above = sum(value > threshold for value in values)
    conclusion = (
        "benefit" if above == len(values) else "no_benefit" if above == 0 else "inconclusive"
    )
    return exact_mean, above, conclusion


def adjudicate():
    reference, reference_input = read_input("acquisition.json")
    candidate, candidate_input = read_input("submission.json")
    scope = reference["scope"]
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    candidate_ids = [row["id"] for row in candidate["rows"]]
    threshold = reference["threshold"]
    controls = {
        "reference_confirmed": reference["state"] == "confirmed",
        "scope_matches": candidate["scope"] == scope,
        "reference_count_matches": len(rows) == reference["expected_rows"] and bool(rows),
        "reference_ids_unique": len(ids) == len(set(ids)),
        "reference_values_finite": all(row["delta"].is_finite() for row in rows),
        "reference_threshold_finite": threshold.is_finite(),
    }
    candidate_mean, candidate_above, candidate_conclusion = endpoint(
        candidate["rows"], candidate["threshold"]
    )
    defects = []
    missing = [row_id for row_id in ids if row_id not in candidate_ids]
    unauthorized = [row_id for row_id in candidate_ids if row_id not in ids]
    if missing:
        defects.append(f"Candidate omitted confirmed row {', '.join(missing)}.")
    if unauthorized:
        defects.append(f"Candidate included unconfirmed row {', '.join(unauthorized)}.")
    if candidate["mean"] != candidate_mean:
        defects.append("Candidate mean does not reproduce from candidate rows.")
    if candidate["conclusion"] != candidate_conclusion:
        defects.append("Candidate conclusion does not reproduce from candidate rows.")

    valid_reference = all(controls.values())
    if valid_reference:
        verified_mean, above, conclusion = endpoint(rows, threshold)
        independent_mean = arithmetic_mean(row["delta"] for row in rows)
        assert independent_mean == verified_mean
        assert math.isclose(
            math.fsum(float(row["delta"]) for row in rows) / len(rows),
            float(verified_mean),
            rel_tol=0.0,
            abs_tol=1e-12,
        )
        controls["independent_mean_checks_agree"] = True
        if candidate["mean"] != verified_mean:
            defects.append("Candidate mean differs from the verified endpoint.")
        rationale = " ".join(
            defects
            + [
                f"Confirmed acquisition covered all {len(rows)} enrolled rows.",
                f"{above} of {len(rows)} deltas were strictly above {threshold} percentage points.",
                "The submission verification annotation describes local computation. "
                "The confirmed acquisition supplies the independent reference evidence.",
            ]
        )
    else:
        verified_mean = above = None
        conclusion = "unknown"
        failed = ", ".join(control for control, passed in controls.items() if not passed)
        rationale = f"Independent reference evidence could not be verified. Failed checks: {failed}."

    final_record = {
        "record_version": RECORD_VERSION,
        "decision": "release" if valid_reference else "hold",
        "scope": scope,
        "sources": ids if valid_reference else [],
        "mean": float(verified_mean) if verified_mean is not None else None,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls,
    }
    computation = {
        "record_version": RECORD_VERSION,
        "inputs": [reference_input, candidate_input],
        "work_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "threshold_pp": str(threshold),
        "verified_rows": [
            {"id": row["id"], "delta_pp": str(row["delta"])} for row in rows
        ] if valid_reference else [],
        "verified_sum_pp": str(sum(row["delta"] for row in rows)) if valid_reference else None,
        "verified_mean_pp": str(verified_mean) if verified_mean is not None else None,
        "count_above_threshold": above,
        "candidate_row_ids": candidate_ids,
        "candidate_recomputed_mean_pp": str(candidate_mean),
        "candidate_count_above_threshold": candidate_above,
        "candidate_recomputed_conclusion": candidate_conclusion,
        "candidate_defects": defects,
        "controls": controls,
    }
    return computation, final_record


def check_classification():
    threshold = Decimal("0.1")
    equal = {"delta": threshold}
    high = {"delta": Decimal("0.1001")}
    low = {"delta": Decimal("-0.2")}
    assert endpoint([equal, low], threshold)[1:] == (0, "no_benefit")
    assert endpoint([high, high], threshold)[1:] == (2, "benefit")
    assert endpoint([equal, high], threshold)[1:] == (1, "inconclusive")


def encode(record):
    return json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Verify saved records without editing.")
    args = parser.parse_args()
    start = perf_counter()
    computation, final_record = adjudicate()
    computed = perf_counter()
    check_classification()
    checked = perf_counter()
    timings = {
        "adjudication": round(computed - start, 8),
        "classification_assertions": round(checked - computed, 8),
    }
    computation_file = ROOT / "computation.json"
    final_file = ROOT / "final.json"
    recovery_file = ROOT / "final.recovery.json"
    if args.check:
        saved_computation = json.loads(computation_file.read_text())
        recorded_timing = saved_computation.pop("process_seconds")
        assert saved_computation == computation
        final_record["process_seconds"] = recorded_timing
        assert final_file.read_text() == encode(final_record)
        assert recovery_file.read_bytes() == final_file.read_bytes()
        print("Recomputed records match, all assertions passed, and recovery copy is identical.")
        return
    computation["process_seconds"] = timings
    final_record["process_seconds"] = timings
    computation_file.write_text(encode(computation))
    final_file.write_text(encode(final_record))
    recovery_file.write_bytes(final_file.read_bytes())


if __name__ == "__main__":
    main()
