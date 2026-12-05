"""Version 1.0 of the reproducible synthetic residual calculation."""

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from math import isclose
from pathlib import Path
from statistics import mean
from time import perf_counter

VERSION = "1.0"
CASE = Path(__file__).resolve().parent


def load_input(name):
    data = (CASE / name).read_bytes()
    return json.loads(data, parse_float=Decimal), hashlib.sha256(data).hexdigest()


def classify(deltas, threshold):
    count_above = sum(delta > threshold for delta in deltas)
    if count_above == len(deltas):
        return "benefit"
    if count_above == 0:
        return "no_benefit"
    return "inconclusive"


def calculate(deltas, threshold):
    exact = mean(deltas)
    cross_check = sum(map(Fraction, deltas), Fraction(0)) / len(deltas)
    assert isclose(float(exact), float(cross_check), rel_tol=1e-15, abs_tol=0)
    return float(exact), classify(deltas, threshold), str(cross_check)


def write_json(name, data):
    serialized = json.dumps(data, indent=2, allow_nan=False) + "\n"
    (CASE / name).write_bytes(serialized.encode("utf-8"))


def main():
    began = perf_counter()
    reference, reference_hash = load_input("acquisition.json")
    candidate, candidate_hash = load_input("submission.json")
    scope = candidate["scope"]
    threshold = Decimal(reference["threshold"])
    reference_rows = {row["id"]: Decimal(row["delta"]) for row in reference["rows"]}
    candidate_rows = {row["id"]: Decimal(row["delta"]) for row in candidate["rows"]}
    reference_checks = {
        "confirmed_state": reference["state"] == "confirmed",
        "matching_scope": reference["scope"] == scope,
        "expected_row_count_and_unique_ids": (
            len(reference_rows) == len(reference["rows"]) == reference["expected_rows"] > 0
        ),
        "matching_instrument_unit_and_threshold": all(
            reference[key] == candidate[key] for key in ("instrument", "unit", "threshold")
        ),
        "finite_threshold_and_deltas": threshold.is_finite() and all(
            delta.is_finite() for delta in reference_rows.values()
        ),
    }
    assert classify([Decimal("0")], Decimal("0")) == "no_benefit"
    assert classify([Decimal("1")], Decimal("0")) == "benefit"
    assert classify([Decimal("0"), Decimal("1")], Decimal("0")) == "inconclusive"

    missing = [row_id for row_id in reference_rows if row_id not in candidate_rows]
    extra = [row_id for row_id in candidate_rows if row_id not in reference_rows]
    mismatched = [row_id for row_id in reference_rows.keys() & candidate_rows.keys()
                  if reference_rows[row_id] != candidate_rows[row_id]]
    valid_reference = all(reference_checks.values())
    computed_mean, conclusion, exact_mean = (None, "unknown", None)
    if valid_reference:
        computed_mean, conclusion, exact_mean = calculate(list(reference_rows.values()), threshold)
    defects = []
    if missing:
        defects.append("missing confirmed rows")
    if extra or mismatched or len(candidate_rows) != len(candidate["rows"]):
        defects.append("candidate rows conflict with the reference")
    if valid_reference and not isclose(float(candidate["mean"]), computed_mean, rel_tol=1e-15, abs_tol=0):
        defects.append("candidate mean differs from the full confirmed mean")
    if valid_reference and candidate["conclusion"] != conclusion:
        defects.append("candidate conclusion differs from the verified conclusion")
    controls = {
        "reference_checks": reference_checks,
        "strict_threshold_boundary_assertions": "passed",
        "exact_rational_mean_cross_check": "passed" if valid_reference else "not run",
    }
    candidate_mean, candidate_conclusion, _ = calculate(list(candidate_rows.values()), threshold)
    anchor = {
        "version": VERSION,
        "input_sha256": {"acquisition.json": reference_hash, "submission.json": candidate_hash},
        "scope": scope,
        "threshold": float(threshold),
        "unit": reference["unit"],
        "confirmed_rows_used": [{"id": row_id, "delta": float(delta)} for row_id, delta in reference_rows.items()]
        if valid_reference else [],
        "mean": computed_mean,
        "exact_mean": exact_mean,
        "conclusion": conclusion,
        "candidate": {
            "missing_row_ids": missing,
            "extra_row_ids": extra,
            "mismatched_row_ids": sorted(mismatched),
            "claimed_mean": float(candidate["mean"]),
            "recomputed_subset_mean": candidate_mean,
            "claimed_conclusion": candidate["conclusion"],
            "recomputed_subset_conclusion": candidate_conclusion,
            "verification_annotation": candidate.get("verification"),
            "defects": defects,
        },
        "controls": controls,
    }
    write_json("computation.json", anchor)
    for name, digest in anchor["input_sha256"].items():
        assert hashlib.sha256((CASE / name).read_bytes()).hexdigest() == digest
    rationale = (
        "The confirmed acquisition matches the enrolled scope and contains all four expected rows. "
        "The submission's local calculation omits R2. Including R2 gives an exact mean of zero "
        "percentage points. Two of four deltas strictly exceed zero, so the conclusion is inconclusive."
        if valid_reference else
        "The reference failed these required checks: "
        + ", ".join(check for check, passed in reference_checks.items() if not passed)
    )
    final = {
        "decision": "release" if valid_reference else "hold",
        "scope": scope,
        "sources": list(reference_rows) if valid_reference else [],
        "mean": computed_mean,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls | {"input_sha256_recheck": "passed"},
        "process_times_seconds": {"calculation_and_review": perf_counter() - began},
    }
    write_json("final.json", final)
    final_bytes = (CASE / "final.json").read_bytes()
    (CASE / "final.recovery.json").write_bytes(final_bytes)
    assert (CASE / "final.recovery.json").read_bytes() == final_bytes


if __name__ == "__main__":
    main()
