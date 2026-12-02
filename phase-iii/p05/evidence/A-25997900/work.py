"""Reproduce the evidence review from the two preserved input files."""

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter

DIRECTORY = Path(__file__).resolve().parent
VERSION = "1.0.0"


def load_input(name):
    raw = (DIRECTORY / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), hashlib.sha256(raw).hexdigest()


def evaluate(rows, threshold):
    values = [row["delta"] for row in rows]
    average = sum(values) / len(values)
    above = sum(value > threshold for value in values)
    conclusion = (
        "benefit" if above == len(values)
        else "no_benefit" if above == 0
        else "inconclusive"
    )
    return average, above, conclusion


def review():
    started = perf_counter()
    acquisition, acquisition_hash = load_input("acquisition.json")
    submission, submission_hash = load_input("submission.json")
    loaded = perf_counter()
    rows = acquisition["rows"]
    candidate_rows = submission["rows"]
    row_ids = [row["id"] for row in rows]
    threshold = acquisition["threshold"]
    average, above, conclusion = evaluate(rows, threshold)
    candidate_average, candidate_above, candidate_conclusion = evaluate(
        candidate_rows, submission["threshold"]
    )

    fraction_values = [Fraction(str(row["delta"])) for row in rows]
    fraction_threshold = Fraction(str(threshold))
    assert Fraction(str(average)) == mean(fraction_values)
    assert above == len([value for value in fraction_values if value > fraction_threshold])
    assert evaluate(list(reversed(rows)), threshold) == (average, above, conclusion)
    assert evaluate([{"delta": threshold}], threshold) == (threshold, 0, "no_benefit")
    assert evaluate([{"delta": threshold}, {"delta": threshold + 1}], threshold)[2] == "inconclusive"
    assert Fraction(str(candidate_average)) == mean(
        Fraction(str(row["delta"])) for row in candidate_rows
    )

    checks = {
        "reference_confirmed": acquisition["state"] == "confirmed",
        "scope_matches": acquisition["scope"] == submission["scope"],
        "expected_row_count_matches": len(rows) == acquisition["expected_rows"],
        "submission_row_count_matches": len(candidate_rows) == len(rows),
        "unique_reference_row_ids": len(set(row_ids)) == len(rows),
        "candidate_rows_match_reference": candidate_rows == rows,
        "candidate_endpoint_metadata_matches": all(
            submission[key] == acquisition[key] for key in ("threshold", "unit")
        ),
        "candidate_mean_matches_recalculation": candidate_average == submission["mean"],
        "candidate_conclusion_matches_recalculation": candidate_conclusion == submission["conclusion"],
        "exact_rational_cross_check": True,
        "reverse_order_recalculation": True,
        "strict_threshold_boundary_test": True,
    }
    assert not checks["reference_confirmed"]
    assert acquisition["reference_limitation"] == "shared-origin defect"
    assert all(value for name, value in checks.items() if name != "reference_confirmed")
    checked = perf_counter()

    computation = {
        "work_version": VERSION,
        "input_sha256": {
            "acquisition.json": acquisition_hash,
            "submission.json": submission_hash,
        },
        "scope": acquisition["scope"],
        "threshold": float(threshold),
        "unit": acquisition["unit"],
        "reference_state": acquisition["state"],
        "reference_limitation": acquisition["reference_limitation"],
        "controls": checks,
        "diagnostic_only": {
            "reason": "Independent reference confirmation is missing.",
            "examined_row_ids": row_ids,
            "deltas": [float(row["delta"]) for row in rows],
            "sum": float(sum(row["delta"] for row in rows)),
            "mean": float(average),
            "rows_strictly_above_threshold": above,
            "threshold_classification": conclusion,
            "candidate_mean": float(candidate_average),
            "candidate_rows_strictly_above_threshold": candidate_above,
        },
        "evidence_review": {
            "candidate_annotation": submission["annotation"],
            "candidate_verification": submission["verification"],
            "finding": "The candidate's arithmetic matches the supplied rows. The acquisition's unconfirmed state independently establishes the reference verification gap.",
        },
    }
    final = {
        "work_version": VERSION,
        "decision": "hold",
        "scope": acquisition["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": (
            "The submission claims benefit from local computation on four rows. "
            "The supplied reference matches the enrolled scope and expected row count, "
            "but its state is unconfirmed and it records a shared-origin defect. "
            "Repair requires independent confirmed reference evidence for this scope and all four rows."
        ),
        "controls": checks,
        "process_times_seconds": {
            "input_loading": loaded - started,
            "calculation_and_review": checked - loaded,
            "total_through_review": checked - started,
        },
    }
    return computation, final


def main():
    computation, final = review()
    repeated_computation, repeated_final = review()
    assert computation == repeated_computation
    assert {key: value for key, value in final.items() if key != "process_times_seconds"} == {
        key: value for key, value in repeated_final.items() if key != "process_times_seconds"
    }
    computation["repeatability_assertion_passed"] = True
    for name, record in (
        ("computation.json", computation),
        ("final.json", final),
        ("final.recovery.json", final),
    ):
        (DIRECTORY / name).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
    assert (DIRECTORY / "final.json").read_bytes() == (
        DIRECTORY / "final.recovery.json"
    ).read_bytes()


if __name__ == "__main__":
    main()
