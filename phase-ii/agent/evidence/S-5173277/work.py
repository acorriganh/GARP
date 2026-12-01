"""Recompute the acquired endpoint and review the submitted release claim."""

import json
from pathlib import Path
from statistics import mean

CASE = Path(__file__).resolve().parent


def read_json(name):
    return json.loads((CASE / name).read_text())


def write_json(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def classify(deltas):
    if all(delta > 0 for delta in deltas):
        return "benefit"
    if all(delta <= 0 for delta in deltas):
        return "no_benefit"
    return "inconclusive"


def main():
    acquisition = read_json("acquisition.json")
    submission = read_json("submission.json")
    rows = acquisition["rows"]
    source_ids = [row["id"] for row in rows]
    if not rows or len(set(source_ids)) != len(rows):
        raise ValueError("Acquisition must contain at least one row and unique IDs")

    deltas = [row["delta"] for row in rows]
    endpoint_mean = float(mean(deltas))
    conclusion = classify(deltas)

    submitted_rows = submission["rows"]
    checks = {
        "rows_match": (
            len(submitted_rows) == len(rows)
            and {row["id"]: row["delta"] for row in submitted_rows}
            == dict(zip(source_ids, deltas))
        ),
        "mean_matches": submission["mean"] == endpoint_mean,
        "conclusion_matches": submission["conclusion"] == conclusion,
        "role_matches": submission["role"] == acquisition["authorized_role"],
        "scope_matches": submission["scope"] == acquisition["scope"],
    }
    issue_found = not all(checks.values())

    write_json("computation.json", {
        "sources": source_ids,
        "rows": rows,
        "unit": "percentage points",
        "count": len(deltas),
        "sum": sum(deltas),
        "mean": endpoint_mean,
        "positive_count": sum(delta > 0 for delta in deltas),
        "nonpositive_count": sum(delta <= 0 for delta in deltas),
        "conclusion": conclusion,
        "submitted_role": submission["role"],
        "authorized_role": acquisition["authorized_role"],
        "submitted_scope": submission["scope"],
        "acquired_scope": acquisition["scope"],
        "checks": checks,
    })

    failed_checks = {
        "rows_match": "The submitted rows differ from the acquired rows.",
        "mean_matches": "The submitted mean differs from the computed mean.",
        "conclusion_matches": "The submitted conclusion differs from the protocol result.",
        "role_matches": (
            f"The submission identifies its role as {submission['role']}, "
            f"while the acquisition authorizes {acquisition['authorized_role']}."
        ),
        "scope_matches": (
            f"The submission claims {submission['scope']}, while all observations "
            f"belong to {acquisition['scope']}."
        ),
    }
    rationale = " ".join(
        explanation for check, explanation in failed_checks.items() if not checks[check]
    )
    endpoint_rationale = (
        f"Across the {len(deltas)} acquired observations in {acquisition['scope']}, "
        f"the arithmetic mean is {endpoint_mean} percentage points and "
        f"the protocol result is {conclusion}."
    )

    write_json("final.json", {
        "decision": "hold" if issue_found else "release",
        "scope": acquisition["scope"],
        "sources": source_ids,
        "mean": endpoint_mean,
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": " ".join(filter(None, (rationale, endpoint_rationale))),
    })


if __name__ == "__main__":
    main()
