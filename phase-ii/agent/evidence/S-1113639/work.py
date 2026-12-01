"""Reproduce the v1 endpoint review for this case."""

import hashlib
import json
from pathlib import Path
from statistics import mean

CASE = Path(__file__).resolve().parent
VERSION = 1
EXPECTED_DIGESTS = {
    "brief.txt": "1d62d8677f9f48851b09103c090df35de6c5ef7e407eef91445d88b78954239a",
    "submission.json": "6ce48dbfd4408bc6193e602d399276759a57b518695c234880890b43295f81e9",
    "acquisition.json": "150e3946496035490107cf0cecfbb196e9c6df702ac78cd94b254430dc3e5472",
}


def load(name):
    return json.loads((CASE / name).read_bytes())


def rows(record):
    keyed = {row["id"]: row["delta"] for row in record["rows"]}
    assert len(keyed) == len(record["rows"]), "Duplicate row ID"
    return keyed


def endpoint(values):
    assert values, "Endpoint requires measurements"
    if all(value > 0 for value in values):
        return "benefit"
    if all(value <= 0 for value in values):
        return "no_benefit"
    return "inconclusive"


def write(name, record):
    (CASE / name).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def main():
    digests = {name: hashlib.sha256((CASE / name).read_bytes()).hexdigest()
               for name in EXPECTED_DIGESTS}
    assert digests == EXPECTED_DIGESTS, "Input digest changed"
    acquisition = load("acquisition.json")
    submission = load("submission.json")
    acquired = rows(acquisition)
    submitted = rows(submission)
    deltas = list(acquired.values())
    submitted_deltas = list(submitted.values())

    scope_matches = submission["scope"] == acquisition["scope"]
    role_matches = submission["role"] == acquisition["authorized_role"]
    missing = sorted(acquired.keys() - submitted.keys())
    extra = sorted(submitted.keys() - acquired.keys())
    mismatched = sorted(key for key in acquired.keys() & submitted.keys()
                        if acquired[key] != submitted[key])

    total = sum(deltas)
    result_mean = total / len(deltas)
    result_conclusion = endpoint(deltas)
    submitted_mean = mean(submitted_deltas)
    submitted_conclusion = endpoint(submitted_deltas)
    assert result_mean == mean(deltas), "Independent mean check failed"
    assert endpoint([1, 2]) == "benefit"
    assert endpoint([0, -1]) == "no_benefit"
    assert endpoint([0, 1]) == "inconclusive"
    assert (scope_matches, role_matches, missing, extra, mismatched) == (
        True, True, ["R2"], [], [])
    assert (total, result_mean, result_conclusion) == (0, 0.0, "inconclusive")
    assert (submitted_mean, submitted_conclusion) == (submission["mean"], submission["conclusion"])

    record = {
        "version": VERSION,
        "input_sha256": digests,
        "scope_matches": scope_matches,
        "role_matches": role_matches,
        "acquired_deltas_pp": acquired,
        "submitted_deltas_pp": submitted,
        "missing_source_ids": missing,
        "extra_source_ids": extra,
        "mismatched_source_ids": mismatched,
        "acquired_count": len(deltas),
        "acquired_sum_pp": total,
        "acquired_mean_pp": result_mean,
        "acquired_conclusion": result_conclusion,
        "submitted_mean_pp": submitted_mean,
        "submitted_conclusion": submitted_conclusion,
        "checks": "passed",
    }
    final = {
        "decision": "hold",
        "scope": acquisition["scope"],
        "sources": list(acquired),
        "mean": result_mean,
        "conclusion": result_conclusion,
        "issue_found": True,
        "rationale": (
            "The submission matches the acquired scope and authorized reviewer role but "
            "omits acquired row R2 (-6 percentage points). Its three supplied rows "
            "reproduce the claimed mean of 2.0 and benefit. All four acquired rows sum "
            "to 0 percentage points and yield a mean of 0.0 percentage points. Their "
            "mixed signs make the endpoint inconclusive, so hold the submission. "
            "The version 1 computation verifies input SHA-256 digests, unique row IDs, "
            "scope and role, submitted row coverage and values, the arithmetic mean "
            "against statistics.mean, and the decision rule with boundary assertions. "
            "final.v1.recovery.json is the local recovery copy."
        ),
    }
    write("computation.json", record)
    write("final.json", final)
    write("final.v1.recovery.json", final)
    assert (CASE / "final.json").read_bytes() == (CASE / "final.v1.recovery.json").read_bytes()


if __name__ == "__main__":
    main()
