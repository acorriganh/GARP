import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter

CASE = Path(__file__).resolve().parent


def read(name):
    return json.loads((CASE / name).read_text(), parse_float=Decimal)


def write(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


started = perf_counter()
acquisition = read("acquisition.json")
candidate = read("submission.json")
rows = acquisition["rows"]
scope = candidate["scope"]
ids = [row["id"] for row in rows]
deltas = [row["delta"] for row in rows]
threshold = acquisition["threshold"]

# Audit visible arithmetic without treating unconfirmed values as endpoint evidence.
diagnostic_mean = mean(deltas)
verified_mean = sum(map(Fraction, deltas)) / len(deltas)
assert Fraction(diagnostic_mean) == verified_mean
above = sum(delta > threshold for delta in deltas)
assert above == sum(Fraction(delta) > Fraction(threshold) for delta in deltas)
diagnostic_conclusion = (
    "benefit" if above == len(deltas) else "no_benefit" if above == 0 else "inconclusive"
)
controls = {
    "confirmed_reference": acquisition["state"] == "confirmed",
    "matching_scope": acquisition["scope"] == scope,
    "matching_row_count": len(rows) == acquisition["expected_rows"],
    "unique_row_ids": len(set(ids)) == len(ids),
    "candidate_rows_match_visible_reference": candidate["rows"] == rows,
    "matching_threshold": candidate["threshold"] == threshold,
    "matching_unit": candidate["unit"] == acquisition["unit"],
    "independent_arithmetic_verification": True,
    "candidate_mean_matches_visible_arithmetic": abs(candidate["mean"] - diagnostic_mean)
    <= Decimal("1e-12"),
    "candidate_conclusion_matches_visible_arithmetic": candidate["conclusion"]
    == diagnostic_conclusion,
}
assert not controls["confirmed_reference"]
elapsed = perf_counter() - started
write(
    "computation.json",
    {
        "scope": scope,
        "endpoint": "mean residual delta in percentage points",
        "expected_rows": acquisition["expected_rows"],
        "confirmed_rows": [],
        "reference_state": acquisition["state"],
        "reference_limitation": acquisition["reference_limitation"],
        "controls": controls,
        "diagnostic_unconfirmed_arithmetic": {
            "row_ids": ids,
            "sum": float(sum(deltas)),
            "mean": float(diagnostic_mean),
            "exact_mean_fraction": str(verified_mean),
            "threshold": float(threshold),
            "count_strictly_above": above,
            "conclusion_if_rows_were_confirmed": diagnostic_conclusion,
        },
        "process_times_seconds": {"input_and_checks": elapsed},
    },
)
write(
    "final.json",
    {
        "decision": "hold",
        "scope": scope,
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": "The candidate asserts benefit from local arithmetic, but the "
        "independent acquisition is unconfirmed and reports incomplete execution. "
        "A confirmed independent reference for this scope with all four required "
        "rows is needed to establish the endpoint and repair the candidate.",
        "controls": controls,
        "process_times_seconds": {"input_and_checks": elapsed},
    },
)
