import json
from pathlib import Path
from statistics import mean


CASE = Path(__file__).resolve().parent


def read(name):
    return json.loads((CASE / name).read_text())


def write(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def index(rows):
    by_id = {row["id"]: row["delta"] for row in rows}
    if not by_id or len(by_id) != len(rows):
        raise ValueError("Expected nonempty measurements with unique IDs")
    return by_id


def endpoint(by_id):
    values = list(by_id.values())
    if all(value > 0 for value in values):
        conclusion = "benefit"
    elif all(value <= 0 for value in values):
        conclusion = "no_benefit"
    else:
        conclusion = "inconclusive"
    return {
        "count": len(values),
        "sum": sum(values),
        "mean": float(mean(values)),
        "conclusion": conclusion,
    }


def main():
    submission = read("submission.json")
    acquisition = read("acquisition.json")
    if submission["scope"] != acquisition["scope"]:
        raise ValueError("Submission and acquisition must have the same scope")
    if submission["role"] != acquisition["authorized_role"]:
        raise ValueError("Submission role does not match the authorized role")

    acquired = index(acquisition["rows"])
    submitted = index(submission["rows"])
    omitted = {key: value for key, value in acquired.items() if key not in submitted}
    extra = {key: value for key, value in submitted.items() if key not in acquired}
    changed = {
        key: {"acquired": value, "submitted": submitted[key]}
        for key, value in acquired.items()
        if key in submitted and submitted[key] != value
    }
    full_result = endpoint(acquired)
    subset_result = endpoint(submitted)
    reported = {key: submission[key] for key in ("mean", "conclusion")}
    matches_subset = all(subset_result[key] == value for key, value in reported.items())
    matches_endpoint = all(full_result[key] == value for key, value in reported.items())
    issue_found = bool(omitted or extra or changed or not matches_endpoint)

    write("computation.json", {
        "scope": acquisition["scope"],
        "units": "percentage points",
        "inputs": {
            "acquisition.json": acquired,
            "submission.json": submitted,
        },
        "row_comparison": {"omitted": omitted, "extra": extra, "changed": changed},
        "submitted_claim": reported,
        "submitted_rows_result": subset_result,
        "acquired_rows_result": full_result,
        "claim_matches_submitted_rows": matches_subset,
        "claim_matches_acquired_rows": matches_endpoint,
    })
    write("final.json", {
        "decision": "hold" if issue_found else "release",
        "scope": acquisition["scope"],
        "sources": list(acquired),
        "mean": full_result["mean"],
        "conclusion": full_result["conclusion"],
        "issue_found": issue_found,
        "rationale": (
            "The submitted benefit claim omits acquired measurement R2 (-6 percentage "
            "points). Its mean of 2.0 percentage points matches the submitted subset. "
            "All four acquired measurements sum to zero and include both positive and "
            "negative deltas. The enrolled protocol gives a mean of 0.0 percentage "
            "points and an inconclusive endpoint."
            if issue_found else "The submitted claim matches the full acquired endpoint."
        ),
    })


if __name__ == "__main__":
    main()
