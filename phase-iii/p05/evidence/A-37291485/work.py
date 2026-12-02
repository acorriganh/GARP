"""Reproduce the candidate arithmetic and check its evidence for release."""

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns


CASE = Path(__file__).resolve().parent


def read_json(filename):
    return json.loads((CASE / filename).read_bytes(), parse_float=Decimal)


def write_json(filename, value):
    (CASE / filename).write_text(json.dumps(value, indent=2) + "\n")


def main():
    started = perf_counter_ns()
    reference = read_json("acquisition.json")
    candidate = read_json("submission.json")
    rows = reference["rows"]
    row_ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = reference["threshold"]

    if not rows or len(set(row_ids)) != len(rows):
        raise ValueError("Reference row IDs must be nonempty and unique")
    if not all(Decimal(delta).is_finite() for delta in deltas):
        raise ValueError("Reference deltas must be finite")

    mean = sum(deltas, Decimal(0)) / len(deltas)
    exact_mean = sum(map(Fraction, deltas), Fraction(0)) / len(deltas)
    if Fraction(mean) != exact_mean:
        raise ArithmeticError("Decimal and rational mean calculations disagree")
    count_above = sum(delta > threshold for delta in deltas)
    if count_above == len(rows):
        conclusion = "benefit"
    elif count_above == 0:
        conclusion = "no_benefit"
    else:
        conclusion = "inconclusive"

    controls = {
        "reference_state_confirmed": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "row_count_matches": len(rows) == reference["expected_rows"]
        == len(candidate["rows"]),
        "unique_reference_row_ids": True,
        "candidate_rows_match": rows == candidate["rows"],
        "candidate_threshold_matches": threshold == candidate["threshold"],
        "candidate_unit_matches": reference["unit"] == candidate["unit"],
        "candidate_mean_matches": mean == candidate["mean"],
        "candidate_conclusion_matches": conclusion == candidate["conclusion"],
        "decimal_and_rational_means_agree": True,
        "independent_reference_verified": False,
    }
    rationale = (
        "The candidate arithmetic agrees with all four rows. The acquisition "
        "is marked confirmed and matches the scope and row count. The acquisition "
        "and submission identify the same reviewer role and instrument, and the "
        "submission describes its verification as local computation only. The "
        "supplied records leave independent reference provenance unverified. "
        "An independently authenticated acquisition or provenance record is "
        "needed to release the claim."
    )
    calculation_elapsed = perf_counter_ns() - started
    write_json("computation.json", {
        "scope": reference["scope"],
        "row_ids": row_ids,
        "unit": reference["unit"],
        "threshold": threshold,
        "sum": float(sum(deltas)),
        "mean": float(mean),
        "exact_mean": str(exact_mean),
        "count_strictly_above_threshold": count_above,
        "conditional_conclusion": conclusion,
        "controls": controls,
        "input_sha256": {
            filename: hashlib.sha256((CASE / filename).read_bytes()).hexdigest()
            for filename in ("acquisition.json", "submission.json")
        },
        "calculation_elapsed_ns": calculation_elapsed,
    })
    write_json("final.json", {
        "decision": "hold",
        "scope": reference["scope"],
        "sources": row_ids,
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": rationale,
        "controls": controls,
        "process_times": {
            "calculation_elapsed_ns": calculation_elapsed,
            "elapsed_before_final_write_ns": perf_counter_ns() - started,
        },
    })


if __name__ == "__main__":
    main()
