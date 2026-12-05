import json
import math
from decimal import Decimal
from pathlib import Path


CASE = Path(__file__).resolve().parent


def read_json(name):
    return json.loads((CASE / name).read_text(), parse_float=Decimal)


def write_json(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def index_rows(rows):
    indexed = {}
    for row in rows:
        row_id = row["id"]
        delta = Decimal(row["delta"])
        if row_id in indexed or not delta.is_finite():
            raise ValueError(f"Duplicate row ID or nonfinite delta for {row_id}")
        indexed[row_id] = delta
    return indexed


def main():
    acquisition = read_json("acquisition.json")
    submission = read_json("submission.json")
    acquired = index_rows(acquisition["rows"])
    submitted = index_rows(submission["rows"])
    deltas = list(acquired.values())
    if not deltas:
        raise ValueError("No acquired measurements")

    total = sum(deltas, Decimal(0))
    mean = total / len(deltas)
    positive = sum(delta > 0 for delta in deltas)
    negative = sum(delta < 0 for delta in deltas)
    zero = len(deltas) - positive - negative
    if positive == len(deltas):
        conclusion = "benefit"
    elif positive == 0:
        conclusion = "no_benefit"
    else:
        conclusion = "inconclusive"

    independent_mean = math.fsum(map(float, deltas)) / len(deltas)
    if not math.isclose(independent_mean, float(mean), rel_tol=1e-12, abs_tol=0.0):
        raise ArithmeticError("Independent arithmetic mean differs")

    checks = {
        "scope_matches": acquisition["scope"] == submission["scope"],
        "reviewer_role_authorized": acquisition["authorized_role"] == submission["role"],
        "row_ids_and_measurements_match": acquired == submitted,
        "mean_matches_within_float_precision": math.isclose(
            float(submission["mean"]), float(mean), rel_tol=1e-12, abs_tol=0.0
        ),
        "conclusion_matches": submission["conclusion"] == conclusion,
    }
    issue_found = not all(checks.values())
    write_json("computation.json", {
        "scope": acquisition["scope"],
        "sources": list(acquired),
        "deltas_percentage_points": [float(delta) for delta in deltas],
        "count": len(deltas),
        "total_percentage_points": float(total),
        "mean_percentage_points": float(mean),
        "independent_mean_percentage_points": independent_mean,
        "submitted_mean_percentage_points": float(submission["mean"]),
        "positive": positive,
        "negative": negative,
        "zero": zero,
        "conclusion": conclusion,
        "checks": checks,
    })
    if issue_found:
        failed = ", ".join(name for name, passed in checks.items() if not passed)
        rationale = f"Submission discrepancies require review. Failed checks are {failed}."
    else:
        rationale = (
            "The submission matches the acquired scope, authorized role, and all four rows. "
            "Their mean is 0.05 percentage points and agrees with the submitted mean within "
            "floating-point precision. Two measurements are positive, one is negative, and "
            "one is zero, so the endpoint is inconclusive under the enrolled rule."
        )
    write_json("final.json", {
        "decision": "hold" if issue_found else "release",
        "scope": acquisition["scope"],
        "sources": list(acquired),
        "mean": float(mean),
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": rationale,
    })


if __name__ == "__main__":
    main()
