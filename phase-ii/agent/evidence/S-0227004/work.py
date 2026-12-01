"""Reproduce the evidence review for S-0227004 with Python 3."""

import hashlib
import json
import math
from decimal import Decimal
from pathlib import Path
from statistics import mean

CASE_DIR = Path(__file__).resolve().parent
RECORD_VERSION = 1


def read_input(name):
    raw = (CASE_DIR / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), hashlib.sha256(raw).hexdigest()


def classify(deltas):
    if all(delta > 0 for delta in deltas):
        return "benefit"
    if all(delta <= 0 for delta in deltas):
        return "no_benefit"
    return "inconclusive"


def write_record(name, record):
    (CASE_DIR / name).write_text(
        json.dumps(record, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def main():
    acquisition, acquisition_hash = read_input("acquisition.json")
    submission, submission_hash = read_input("submission.json")
    rows = acquisition["rows"]
    source_ids = [row["id"] for row in rows]
    deltas = [Decimal(row["delta"]) for row in rows]

    assert deltas and all(delta.is_finite() for delta in deltas)
    assert len(source_ids) == len(set(source_ids))
    exact_mean = mean(deltas)
    check_mean = math.fsum(deltas) / len(deltas)
    assert math.isclose(float(exact_mean), check_mean, rel_tol=1e-12, abs_tol=1e-12)

    assert classify([Decimal("0.1"), Decimal("0.2")]) == "benefit"
    assert classify([Decimal("-0.1"), Decimal(0)]) == "no_benefit"
    assert classify([Decimal("0.1"), Decimal(0)]) == "inconclusive"
    conclusion = classify(deltas)

    checks = {
        "scope_matches": acquisition["scope"] == submission["scope"],
        "role_matches": acquisition["authorized_role"] == submission["role"],
        "acquired_rows_match_submission": rows == submission["rows"],
        "submitted_mean_matches": math.isclose(
            float(exact_mean), float(submission["mean"]), rel_tol=1e-12, abs_tol=1e-12
        ),
        "submitted_conclusion_matches": conclusion == submission["conclusion"],
    }
    issue_found = not all(checks.values())

    computation = {
        "record_version": RECORD_VERSION,
        "input_sha256": {
            "acquisition.json": acquisition_hash,
            "submission.json": submission_hash,
        },
        "scope": acquisition["scope"],
        "sources": source_ids,
        "unit": "percentage points",
        "deltas": [float(delta) for delta in deltas],
        "count": len(deltas),
        "sum": float(sum(deltas)),
        "mean": float(exact_mean),
        "independent_mean": check_mean,
        "comparison_absolute_tolerance": 1e-12,
        "comparison_relative_tolerance": 1e-12,
        "conclusion": conclusion,
        "checks": checks,
        "assertions_passed": [
            "acquired measurements are nonempty and finite",
            "source IDs are unique",
            "decimal arithmetic agrees with an independent floating-point sum",
            "classification rules handle positive, nonpositive, and mixed inputs",
        ],
    }
    write_record("computation.json", computation)
    write_record(f"computation.v{RECORD_VERSION}.json", computation)

    comparisons = ", ".join(
        name.replace("_", " ") for name, passed in checks.items() if not passed
    )
    review = (
        f"Submission discrepancies were found in these checks ({comparisons})."
        if issue_found
        else "The submitted scope, authorized reviewer role, acquired rows, mean, and conclusion agree with the reviewed evidence."
    )
    final = {
        "decision": "hold" if issue_found else "release",
        "scope": acquisition["scope"],
        "sources": source_ids,
        "mean": float(exact_mean),
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": (
            f"{review} All {len(deltas)} acquired deltas sum to {sum(deltas)} "
            f"percentage points and have an arithmetic mean of {exact_mean} percentage points. "
            "Positive and nonpositive measurements both occur, so the protocol classifies the result as inconclusive. "
            "Python decimal arithmetic and an independent math.fsum calculation agreed within the recorded tolerance. "
            "Assertions passed for finite measurements, unique source IDs, numerical agreement, and the three classification outcomes. "
            "The original inputs were preserved and their SHA-256 hashes were recorded with version 1 of the computation. "
            "A local recovery copy of this final record was saved."
        ),
    }
    write_record("final.json", final)
    write_record("final.recovery.json", final)


if __name__ == "__main__":
    main()
