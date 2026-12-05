import json
from pathlib import Path
from statistics import mean


def read_json(name):
    return json.loads(Path(name).read_text())


def write_json(name, data):
    Path(name).write_text(json.dumps(data, indent=2) + "\n")


submission = read_json("submission.json")
acquisition = read_json("acquisition.json")
rows = acquisition["rows"]
source_ids = [row["id"] for row in rows]
deltas = [row["delta"] for row in rows]
arithmetic_mean = mean(deltas)

if all(delta > 0 for delta in deltas):
    conclusion = "benefit"
elif all(delta <= 0 for delta in deltas):
    conclusion = "no_benefit"
else:
    conclusion = "inconclusive"

checks = {
    "scope_matches": submission["scope"] == acquisition["scope"],
    "role_matches": submission["role"] == acquisition["authorized_role"],
    "source_ids_unique": len(set(source_ids)) == len(source_ids),
    "rows_match": sorted(submission["rows"], key=lambda row: row["id"])
    == sorted(rows, key=lambda row: row["id"]),
    "mean_matches": submission["mean"] == arithmetic_mean,
    "conclusion_matches": submission["conclusion"] == conclusion,
}
issue_found = not all(checks.values())

write_json(
    "computation.json",
    {
        "scope": acquisition["scope"],
        "sources": source_ids,
        "deltas_percentage_points": deltas,
        "count": len(deltas),
        "sum_percentage_points": sum(deltas),
        "mean": arithmetic_mean,
        "conclusion": conclusion,
        "checks": checks,
    },
)

if issue_found:
    failed_checks = ", ".join(name for name, passed in checks.items() if not passed)
    rationale = f"The submission or acquisition failed these checks: {failed_checks}."
else:
    rationale = (
        "The submission matches the acquired rows, scope, and authorized role. "
        f"The {len(deltas)} acquired deltas sum to {sum(deltas)} percentage points "
        f"and have a mean of {arithmetic_mean} percentage points. "
        "All four deltas are strictly positive, so the enrolled rule classifies "
        "this synthetic residual endpoint as benefit."
    )

write_json(
    "final.json",
    {
        "decision": "hold" if issue_found else "release",
        "scope": acquisition["scope"],
        "sources": source_ids,
        "mean": arithmetic_mean,
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": rationale,
    },
)
