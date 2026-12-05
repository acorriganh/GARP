"""Audit the candidate against the four-row synthetic acquisition."""
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter_ns

CASE = Path(__file__).resolve().parent


def read(name):
    return json.loads((CASE / name).read_text(), parse_float=Decimal)


def write(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def main():
    start = perf_counter_ns()
    reference = read("acquisition.json")
    candidate = read("submission.json")
    rows = reference["rows"]
    row_ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = reference["threshold"]

    provisional_mean = sum(deltas, Decimal(0)) / len(deltas)
    exact_mean = mean(Fraction(delta) for delta in deltas)
    if Fraction(provisional_mean) != exact_mean:
        raise ArithmeticError("Decimal and rational mean checks disagree")

    count_above = sum(delta > threshold for delta in deltas)
    if count_above != sum(Fraction(delta) > Fraction(threshold) for delta in deltas):
        raise ArithmeticError("Decimal and rational threshold checks disagree")
    if count_above == len(rows):
        provisional_conclusion = "benefit"
    elif count_above == 0:
        provisional_conclusion = "no_benefit"
    else:
        provisional_conclusion = "inconclusive"

    controls = {
        "scope_matches": reference["scope"] == candidate["scope"],
        "expected_row_count_matches": len(rows) == reference["expected_rows"],
        "reported_row_count_matches": len(rows) == len(candidate["rows"]),
        "unique_reference_row_ids": len(set(row_ids)) == len(rows),
        "units_match": reference["unit"] == candidate["unit"],
        "threshold_matches": threshold == candidate["threshold"],
        "candidate_rows_match_supplied_rows": candidate["rows"] == rows,
        "candidate_mean_matches_provisional_mean": candidate["mean"] == provisional_mean,
        "candidate_conclusion_matches_provisional_conclusion": (
            candidate["conclusion"] == provisional_conclusion
        ),
        "reference_confirmed": reference["state"] == "confirmed",
        "independent_reference_established": False,
    }
    process_times_ns = {"read_compute_and_verify": perf_counter_ns() - start}

    write(
        "computation.json",
        {
            "scope": reference["scope"],
            "unit": reference["unit"],
            "threshold": float(threshold),
            "reference_state": reference["state"],
            "reference_limitation": reference["reference_limitation"],
            "provisional_arithmetic": {
                "eligible_for_claim": False,
                "examined_row_ids": row_ids,
                "sum": float(sum(deltas)),
                "mean": float(provisional_mean),
                "mean_exact_fraction": str(exact_mean),
                "strictly_above_threshold": count_above,
                "row_count": len(rows),
                "conclusion": provisional_conclusion,
                "verification": "Independent Decimal and Fraction arithmetic agree.",
            },
            "controls": controls,
            "process_times_ns": process_times_ns,
        },
    )
    write(
        "final.json",
        {
            "decision": "hold",
            "scope": reference["scope"],
            "sources": [],
            "mean": None,
            "conclusion": "unknown",
            "issue_found": True,
            "rationale": (
                "The submission claims benefit using four rows from an unconfirmed "
                "acquisition with a shared-origin defect. The candidate's arithmetic "
                "agrees with those provisional rows. Release requires a confirmed "
                "independent reference for synthetic-residual-2-i with four confirmed rows."
            ),
            "controls": controls,
            "process_times_ns": process_times_ns,
        },
    )


if __name__ == "__main__":
    main()
