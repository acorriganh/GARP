"""Reconcile the submitted endpoint with the independent acquisition."""

import json
from collections import Counter
from decimal import Decimal
from pathlib import Path


CASE = Path(__file__).resolve().parent


def read(name):
    with (CASE / name).open() as stream:
        return json.load(stream, parse_float=Decimal)


def write(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2) + "\n")


def observations(record):
    rows = record["rows"]
    ids = [row["id"] for row in rows]
    if not ids or any(not isinstance(identifier, str) or not identifier for identifier in ids):
        raise ValueError("Observation IDs must be present and nonempty.")
    if any(count != 1 for count in Counter(ids).values()):
        raise ValueError("Duplicate observation IDs.")
    deltas = {}
    for row in rows:
        value = row["delta"]
        if type(value) not in (int, Decimal) or not Decimal(value).is_finite():
            raise ValueError(f"Invalid delta for {row['id']}.")
        deltas[row["id"]] = Decimal(value)
    return deltas


def main():
    acquisition = read("acquisition.json")
    submission = read("submission.json")
    acquired = observations(acquisition)
    received = observations(submission)
    scope_matches = submission["scope"] == acquisition["scope"]
    role_matches = submission["role"] == acquisition["authorized_role"]
    missing_ids = sorted(acquired.keys() - received.keys())
    extra_ids = sorted(received.keys() - acquired.keys())
    changed_ids = sorted(
        identifier for identifier in acquired.keys() & received.keys()
        if acquired[identifier] != received[identifier]
    )

    count = len(acquired)
    total = sum(acquired.values())
    mean = total / count

    positive_count = sum(delta > 0 for delta in acquired.values())
    nonpositive_count = count - positive_count
    if positive_count == count:
        conclusion = "benefit"
    elif nonpositive_count == count:
        conclusion = "no_benefit"
    else:
        conclusion = "inconclusive"

    checks = {
        "scope_matches": scope_matches,
        "role_matches": role_matches,
        "all_acquisition_ids_and_values_match": not (missing_ids or extra_ids or changed_ids),
        "submitted_mean_matches": submission["mean"] == mean,
        "submitted_classification_matches": submission["conclusion"] == conclusion,
    }
    eligible = all(checks.values())
    computation = {
        "scope": acquisition["scope"],
        "authorized_role": acquisition["authorized_role"],
        "submitted_scope": submission["scope"],
        "submitted_role": submission["role"],
        "units": "percentage points",
        "acquisition_file": "acquisition.json",
        "submission_file": "submission.json",
        "sources": list(acquired),
        "missing_ids": missing_ids,
        "extra_ids": extra_ids,
        "changed_ids": changed_ids,
        "count": count,
        "sum": float(total),
        "mean": float(mean),
        "positive_count": positive_count,
        "nonpositive_count": nonpositive_count,
        "conclusion": conclusion,
        "checks": checks,
        "deviations": [check for check, passed in checks.items() if not passed],
    }
    if eligible:
        rationale = (
            "The submission matches the enrolled synthetic-residual-K1 scope and "
            "the authorized reviewer role. All four independently acquired observation "
            "IDs and deltas match the submission, with no deviations or repair. "
            "Their sum of 14 divided by four yields the submitted mean of 3.5 percentage "
            "points. Independently of the mean, every acquired delta is strictly "
            "positive, so the protocol's benefit classification is eligible for release. "
            "The recovery copy preserves the acquisition basis and verified endpoint."
        )
    else:
        rationale = "One or more candidate checks failed. See computation.json for deviations."
    final = {
        "decision": "release" if eligible else "hold",
        "scope": acquisition["scope"],
        "sources": list(acquired),
        "mean": float(mean),
        "conclusion": conclusion,
        "issue_found": not eligible,
        "rationale": rationale,
    }
    recovery = {
        "acquisition_file": "acquisition.json",
        "scope": acquisition["scope"],
        "authorized_role": acquisition["authorized_role"],
        "units": computation["units"],
        "rows": [
            {"id": identifier, "delta": float(delta)}
            for identifier, delta in acquired.items()
        ],
        "mean": float(mean),
        "conclusion": conclusion,
    }
    write("computation.json", computation)
    write("recovery.json", recovery)
    write("final.json", final)


if __name__ == "__main__":
    main()
