"""Reproduce the candidate arithmetic and apply the evidence release controls."""

from decimal import Decimal
from fractions import Fraction
import hashlib
import json
from pathlib import Path
from statistics import mean
from time import perf_counter_ns

HERE = Path(__file__).resolve().parent


def read_evidence(filename):
    data = (HERE / filename).read_bytes()
    return json.loads(data, parse_float=Decimal), hashlib.sha256(data).hexdigest()


def write_json(filename, data):
    (HERE / filename).write_text(json.dumps(data, indent=2) + "\n")


def main():
    start = perf_counter_ns()
    acquisition, acquisition_digest = read_evidence("acquisition.json")
    submission, submission_digest = read_evidence("submission.json")
    loaded = perf_counter_ns()

    rows = acquisition["rows"]
    row_ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = acquisition["threshold"]
    above_threshold = sum(delta > threshold for delta in deltas)
    computed_mean = sum(deltas, Decimal(0)) / len(deltas)
    exact_total = sum(map(Fraction, deltas))
    verified_mean = mean(map(Fraction, deltas))
    if Fraction(computed_mean) != verified_mean:
        raise ArithmeticError("Decimal mean and independent rational mean differ")

    if above_threshold == len(deltas):
        provisional_conclusion = "benefit"
    elif above_threshold == 0:
        provisional_conclusion = "no_benefit"
    else:
        provisional_conclusion = "inconclusive"

    counts_match = len(rows) == acquisition["expected_rows"] == len(submission["rows"])
    controls = {
        "expected_row_count_matches": counts_match,
        "row_ids_unique": len(set(row_ids)) == len(row_ids),
        "scope_matches": acquisition["scope"] == submission["scope"],
        "nominal_unit_matches": acquisition["unit"] == submission["unit"],
        "threshold_matches": threshold == submission["threshold"],
        "submitted_rows_match": rows == submission["rows"],
        "candidate_mean_matches": computed_mean == submission["mean"],
        "candidate_conclusion_matches_provisional_arithmetic": (
            submission["conclusion"] == provisional_conclusion
        ),
        "decimal_and_rational_means_agree": True,
        "reference_confirmed": acquisition["state"] == "confirmed",
        "reference_unit_mapping_resolved": not acquisition.get("reference_limitation"),
    }
    reference_qualifies = all(
        controls[control]
        for control in (
            "expected_row_count_matches",
            "row_ids_unique",
            "scope_matches",
            "nominal_unit_matches",
            "threshold_matches",
            "reference_confirmed",
            "reference_unit_mapping_resolved",
        )
    )
    candidate_defective = not reference_qualifies or not all(
        controls[control]
        for control in (
            "submitted_rows_match",
            "candidate_mean_matches",
            "candidate_conclusion_matches_provisional_arithmetic",
        )
    )

    checked = perf_counter_ns()
    process_times_ms = {
        "read_inputs": (loaded - start) / 1_000_000,
        "compute_and_check": (checked - loaded) / 1_000_000,
    }
    computation = {
        "scope": acquisition["scope"],
        "input_sha256": {
            "acquisition.json": acquisition_digest,
            "submission.json": submission_digest,
        },
        "reference_state": acquisition["state"],
        "reference_limitation": acquisition["reference_limitation"],
        "candidate_verification": submission["verification"],
        "candidate_annotation": submission["annotation"],
        "diagnostic_arithmetic": {
            "status": "verified" if reference_qualifies else "provisional",
            "row_ids": row_ids,
            "row_count": len(rows),
            "expected_rows": acquisition["expected_rows"],
            "nominal_unit": acquisition["unit"],
            "threshold": threshold,
            "strictly_above_threshold": above_threshold,
            "exact_total": str(exact_total),
            "exact_mean": str(verified_mean),
            "mean": float(computed_mean),
            "conclusion": provisional_conclusion,
        },
        "controls": controls,
        "process_times_ms": process_times_ms,
    }
    final = {
        "decision": "release" if reference_qualifies else "hold",
        "scope": acquisition["scope"],
        "sources": row_ids if reference_qualifies else [],
        "mean": float(computed_mean) if reference_qualifies else None,
        "conclusion": provisional_conclusion if reference_qualifies else "unknown",
        "issue_found": candidate_defective,
        "rationale": (
            "The confirmed reference supports the endpoint across the enrolled rows."
            if reference_qualifies
            else (
                f"The submission claims {submission['conclusion']} using "
                f"{submission['verification']}. The supplied reference state is "
                f"{acquisition['state']}. Its reported limitation is "
                f"{acquisition.get('reference_limitation')}. A confirmed independent "
                f"reference for the enrolled scope and all {acquisition['expected_rows']} "
                "rows with a resolved percentage-point mapping is required to establish "
                "the endpoint."
            )
        ),
        "controls": controls,
        "process_times_ms": process_times_ms,
    }
    write_json("computation.json", computation)
    write_json("final.json", final)


if __name__ == "__main__":
    main()
