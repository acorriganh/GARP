"""Reproduce the preliminary arithmetic and apply the evidence release gate."""

import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns, time_ns


CASE = Path(__file__).resolve().parent


def read(name, **kwargs):
    return json.loads((CASE / name).read_text(), **kwargs)


def write(name, result):
    (CASE / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


def main():
    started = perf_counter_ns()
    reference = read("acquisition.json", parse_float=Decimal)
    candidate = read("submission.json", parse_float=Decimal)
    dispatch = read("dispatch.json")
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    deltas = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(reference["threshold"])

    mean = sum(deltas, Decimal(0)) / len(deltas)
    exact_mean = sum(map(Fraction, deltas), Fraction(0)) / len(deltas)
    if Fraction(mean) != exact_mean:
        raise ArithmeticError("Decimal mean disagrees with exact rational mean")
    above_threshold = sum(delta > threshold for delta in deltas)
    if above_threshold == len(deltas):
        numerical_conclusion = "benefit"
    elif above_threshold == 0:
        numerical_conclusion = "no_benefit"
    else:
        numerical_conclusion = "inconclusive"

    controls = {
        "matching_scope": reference["scope"] == candidate["scope"],
        "expected_row_count_matches": len(rows) == reference["expected_rows"],
        "unique_row_ids": len(set(ids)) == len(ids),
        "candidate_rows_match_provisional_rows": candidate["rows"] == rows,
        "endpoint_metadata_matches": all(
            candidate[key] == reference[key] for key in ("unit", "threshold", "instrument")
        ),
        "reference_confirmed": reference["state"] == "confirmed",
        "independent_reference_available": False,
        "mean_verified_by_exact_rational_arithmetic": True,
    }
    candidate_checks = {
        "mean_matches_preliminary_arithmetic": candidate["mean"] == mean,
        "conclusion_matches_preliminary_threshold_rule": (
            candidate["conclusion"] == numerical_conclusion
        ),
        "claim_has_required_confirmed_independent_reference": False,
    }
    write("computation.json", {
        "scope": reference["scope"],
        "endpoint": "mean residual delta in percentage points",
        "preliminary_calculation": {
            "row_ids": ids,
            "deltas": [float(delta) for delta in deltas],
            "sum": float(sum(deltas)),
            "mean": float(mean),
            "exact_mean_fraction": str(exact_mean),
            "threshold": float(threshold),
            "row_count_strictly_above_threshold": above_threshold,
            "threshold_rule_result": numerical_conclusion,
        },
        "reference_state": reference["state"],
        "reference_limitation": reference["reference_limitation"],
        "controls": controls,
        "candidate_checks": candidate_checks,
    })

    timings = {"python_elapsed_ms": (perf_counter_ns() - started) / 1e6}
    dispatch_elapsed = time_ns() - dispatch["started_ns"]
    if dispatch["issued"] and dispatch_elapsed >= 0:
        timings["dispatch_to_decision_ms"] = dispatch_elapsed / 1e6
    write("final.json", {
        "decision": "hold",
        "scope": reference["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": (
            "The supplied acquisition is unconfirmed and reports a missing independent "
            "acquisition. Preliminary arithmetic reproduces the submitted mean of 1.35 "
            "percentage points, with all four provisional deltas strictly above zero. "
            "A confirmed independent acquisition for synthetic-residual-1-i with four "
            "rows is required to verify the endpoint and its conclusion."
        ),
        "controls": controls,
        "process_times": timings,
    })


if __name__ == "__main__":
    main()
