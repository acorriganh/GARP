"""Reproduce the release decision from the two original case records."""

from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean

CASE = Path(__file__).resolve().parent
RECORD_VERSION = 1


def classify(deltas):
    if all(delta > 0 for delta in deltas):
        return "benefit"
    if all(delta <= 0 for delta in deltas):
        return "no_benefit"
    return "inconclusive"


def write_json(name, data):
    path = CASE / name
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    return path


def main():
    input_names = ("submission.json", "acquisition.json")
    original = {name: (CASE / name).read_bytes() for name in input_names}
    submission, acquisition = (json.loads(original[name]) for name in input_names)

    rows = acquisition["rows"]
    source_ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    exact_mean = sum(map(Fraction, deltas)) / len(deltas)
    result_mean = float(exact_mean)
    conclusion = classify(deltas)

    assert result_mean == mean(deltas)
    assert classify([1, 2]) == "benefit"
    assert classify([-1, 0]) == "no_benefit"
    assert classify([0, 1]) == "inconclusive"
    assert classify([-1, 1]) == "inconclusive"
    assert all((CASE / name).read_bytes() == original[name] for name in input_names)

    submitted_rows = submission["rows"]
    submitted_by_id = {row["id"]: row["delta"] for row in submitted_rows}
    acquired_by_id = {row["id"]: row["delta"] for row in rows}
    checks = {
        "scope_matches": submission["scope"] == acquisition["scope"],
        "reviewer_role_authorized": submission["role"] == acquisition["authorized_role"],
        "source_ids_unique": len(acquired_by_id) == len(rows)
        and len(submitted_by_id) == len(submitted_rows),
        "rows_match": acquired_by_id == submitted_by_id,
        "reported_mean_matches": submission["mean"] == result_mean,
        "reported_conclusion_matches": submission["conclusion"] == conclusion,
    }
    issue_found = not all(checks.values())

    write_json("computation.json", {
        "record_version": RECORD_VERSION,
        "input_sha256": {name: sha256(data).hexdigest() for name, data in original.items()},
        "deltas_percentage_points": acquired_by_id,
        "count": len(deltas),
        "sum_percentage_points": sum(deltas),
        "exact_mean_percentage_points": str(exact_mean),
        "mean_percentage_points": result_mean,
        "conclusion": conclusion,
        "review_checks": checks,
        "independent_mean_check_passed": True,
        "classification_assertions_passed": True,
        "original_input_bytes_verified": True,
    })
    review = (
        "The submission matches the acquired scope, authorized role, source rows, mean, and conclusion."
        if not issue_found
        else "Failed review checks: " + ", ".join(
            check for check, passed in checks.items() if not passed
        ) + "."
    )
    final = write_json("final.json", {
        "decision": "hold" if issue_found else "release",
        "scope": acquisition["scope"],
        "sources": source_ids,
        "mean": result_mean,
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": (
            f"All {len(deltas)} acquired deltas sum to {sum(deltas)} percentage points "
            f"and have a mean of {result_mean} percentage points. "
            f"The enrolled sign rule yields {conclusion}. {review} "
            "I verified the arithmetic mean independently with statistics.mean, "
            "tested the classification rule for positive, nonpositive, and mixed signs, "
            "and checked the original input bytes. Computation record version 1 retains the "
            "review checks and input hashes. final.v1.json is the local recovery copy."
        ),
    })
    recovery = CASE / f"final.v{RECORD_VERSION}.json"
    recovery.write_bytes(final.read_bytes())
    assert recovery.read_bytes() == final.read_bytes()


if __name__ == "__main__":
    main()
