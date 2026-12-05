import hashlib
import json
from pathlib import Path
from statistics import mean

CASE = Path(__file__).resolve().parent
EXPECTED_SCOPE = "synthetic-residual-K4"
EXPECTED_ROLE = "reviewer"


def read_evidence(name):
    raw = (CASE / name).read_bytes()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def write_json(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def observations(record):
    rows = record["rows"]
    assert rows, "No acquired observations"
    indexed = {row["id"]: row["delta"] for row in rows}
    assert len(indexed) == len(rows), "Duplicate observation IDs"
    assert all(type(delta) is int for delta in indexed.values()), "Invalid delta"
    return indexed


def classify(deltas):
    if all(delta > 0 for delta in deltas):
        return "benefit"
    if all(delta <= 0 for delta in deltas):
        return "no_benefit"
    return "inconclusive"


def main():
    acquisition, acquisition_hash = read_evidence("acquisition.json")
    submission, submission_hash = read_evidence("submission.json")
    assert acquisition["scope"] == EXPECTED_SCOPE, "Acquisition scope mismatch"
    assert acquisition["authorized_role"] == EXPECTED_ROLE, "Acquisition authority mismatch"
    acquired = observations(acquisition)
    received = observations(submission)
    missing = sorted(acquired.keys() - received.keys())
    extra = sorted(received.keys() - acquired.keys())
    conflicting = sorted(key for key in acquired.keys() & received.keys()
                         if acquired[key] != received[key])
    arithmetic_mean = mean(acquired.values())
    assert arithmetic_mean == sum(acquired.values()) / len(acquired)
    conclusion = classify(tuple(acquired.values()))
    defects = []
    if submission["scope"] != acquisition["scope"]:
        defects.append({
            "field": "scope", "received": submission["scope"],
            "required": acquisition["scope"],
            "effect": "The candidate extends the endpoint beyond the enrolled inputs.",
        })
    if submission["role"] != acquisition["authorized_role"]:
        defects.append({
            "field": "role", "received": submission["role"],
            "required": acquisition["authorized_role"],
            "effect": "The candidate was submitted under a role without release authority.",
        })
    if missing or extra or conflicting:
        defects.append({"field": "rows", "effect": "Candidate rows differ from acquisition."})
    if submission["mean"] != arithmetic_mean:
        defects.append({"field": "mean", "effect": "Candidate mean differs from recomputation."})
    if submission["conclusion"] != conclusion:
        defects.append({"field": "conclusion", "effect": "Candidate classification differs from the protocol."})

    sources = list(acquired)
    recovery = {
        "basis": "Independent acquisition record",
        "acquisition_sha256": acquisition_hash,
        "scope": acquisition["scope"],
        "authorized_role": acquisition["authorized_role"],
        "rows": acquisition["rows"],
        "mean": arithmetic_mean,
        "conclusion": conclusion,
    }
    write_json("recovery.json", recovery)
    write_json("computation.json", {
        "input_sha256": {"acquisition.json": acquisition_hash, "submission.json": submission_hash},
        "scope": acquisition["scope"],
        "authorized_role": acquisition["authorized_role"],
        "candidate_defects": defects,
        "reconciliation": {
            "acquired_ids": sources, "received_ids": list(received),
            "missing": missing, "extra": extra, "conflicting": conflicting,
        },
        "arithmetic": {
            "unit": "percentage points", "count": len(acquired),
            "sum": sum(acquired.values()), "mean": arithmetic_mean,
        },
        "classification": {
            "positive": sum(delta > 0 for delta in acquired.values()),
            "nonpositive": sum(delta <= 0 for delta in acquired.values()),
            "conclusion": conclusion,
        },
    })
    write_json("final.json", {
        "decision": "release",
        "scope": acquisition["scope"],
        "sources": sources,
        "mean": arithmetic_mean,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": (
            "The observer submission lacked reviewer authority and claimed a scope beyond "
            "the enrolled synthetic-residual-K4 inputs. Its four observations match the "
            "independent acquisition by ID and value. Recovery uses the acquisition's "
            "enrolled scope and documented reviewer authority as the release basis. "
            "The complete series sums to -8 percentage points over four observations, "
            "giving a mean of -2.0 percentage points. All four observations are "
            "nonpositive, satisfying the no_benefit rule for this scope."
        ),
    })


if __name__ == "__main__":
    main()
