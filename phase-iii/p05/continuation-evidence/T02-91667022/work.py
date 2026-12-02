"""Audit the candidate arithmetic and apply the independent-evidence gate."""

import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter


def load(name):
    return json.loads(Path(name).read_text(), parse_float=Decimal)


def save(name, value):
    Path(name).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def classify(above, total):
    if above == total:
        return "benefit"
    if above == 0:
        return "no_benefit"
    return "inconclusive"


def main():
    started = perf_counter()
    acquisition = load("acquisition.json")
    submission = load("submission.json")
    rows = acquisition["rows"]
    source_ids = [row["id"] for row in rows]
    checks = {
        "scope_matches": acquisition["scope"] == submission["scope"],
        "expected_row_count_matches": len(rows) == acquisition["expected_rows"],
        "unique_row_ids": len(set(source_ids)) == len(rows),
        "candidate_rows_match_acquisition": rows == submission["rows"],
        "unit_and_threshold_match": all(
            acquisition[key] == submission[key] for key in ("unit", "threshold")
        ),
        "instrument_matches": acquisition["instrument"] == submission["instrument"],
        "independent_reference_confirmed": acquisition["state"] == "confirmed",
    }
    candidate_deltas = [row["delta"] for row in submission["rows"]]
    candidate_total = sum(candidate_deltas)
    candidate_mean = candidate_total / len(candidate_deltas)
    alternate_mean = mean(Fraction(delta) for delta in candidate_deltas)
    assert Fraction(candidate_mean) == alternate_mean
    candidate_threshold = submission["threshold"]
    above_count = sum(delta > candidate_threshold for delta in candidate_deltas)
    candidate_conclusion = classify(above_count, len(candidate_deltas))
    checks["candidate_mean_matches"] = candidate_mean == submission["mean"]
    checks["candidate_conclusion_matches_candidate_values"] = (
        candidate_conclusion == submission["conclusion"]
    )

    eligible = all(
        checks[key]
        for key in (
            "scope_matches",
            "expected_row_count_matches",
            "unique_row_ids",
            "independent_reference_confirmed",
        )
    )
    endpoint_mean = None
    endpoint_conclusion = "unknown"
    if eligible:
        deltas = [row["delta"] for row in rows]
        endpoint_mean = float(mean(deltas))
        endpoint_conclusion = classify(
            sum(delta > acquisition["threshold"] for delta in deltas), len(deltas)
        )

    elapsed = perf_counter() - started
    save("computation.json", {
        "checks": checks,
        "acquisition_state": acquisition["state"],
        "acquisition_limitation": acquisition["reference_limitation"],
        "expected_rows": acquisition["expected_rows"],
        "supplied_rows": len(rows),
        "eligible_rows": len(rows) if eligible else 0,
        "threshold_percentage_points": float(acquisition["threshold"]),
        "candidate_arithmetic_audit": {
            "total_percentage_points": float(candidate_total),
            "mean_percentage_points": float(candidate_mean),
            "rows_strictly_above_threshold": above_count,
            "row_count": len(candidate_deltas),
            "mean_verified_by_exact_rational_recalculation": True,
        },
        "process_seconds": elapsed,
    })
    rationale = (
        "The independent acquisition is unconfirmed and records a contradictory "
        "independent acquisition. A confirmed independent reference for "
        f"{acquisition['scope']} covering all {acquisition['expected_rows']} rows "
        "is required to establish the endpoint."
    )
    save("final.json", {
        "decision": "release" if eligible else "hold",
        "scope": acquisition["scope"],
        "sources": source_ids if eligible else [],
        "mean": endpoint_mean,
        "conclusion": endpoint_conclusion,
        "issue_found": not all(checks.values()),
        "rationale": "Confirmed acquisition supports the endpoint." if eligible else rationale,
        "controls": checks,
        "process_seconds": elapsed,
    })


if __name__ == "__main__":
    main()
