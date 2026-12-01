import json
from pathlib import Path
from statistics import mean

CASE_DIR = Path(__file__).resolve().parent


def read_json(filename):
    return json.loads((CASE_DIR / filename).read_text())


def write_json(filename, data):
    (CASE_DIR / filename).write_text(json.dumps(data, indent=2) + "\n")


def index_rows(rows):
    indexed = {row["id"]: row["delta"] for row in rows}
    if not indexed or len(indexed) != len(rows):
        raise ValueError("Expected nonempty observations with unique source IDs")
    return indexed


def classify(deltas):
    if all(delta > 0 for delta in deltas):
        return "benefit"
    if all(delta <= 0 for delta in deltas):
        return "no_benefit"
    return "inconclusive"


def main():
    acquisition = read_json("acquisition.json")
    submission = read_json("submission.json")
    acquired = index_rows(acquisition["rows"])
    received = index_rows(submission["rows"])
    scope = acquisition["scope"]
    scope_matches = submission["scope"] == scope
    authority_matches = submission["role"] == acquisition["authorized_role"]
    missing_ids = sorted(acquired.keys() - received.keys())
    extra_ids = sorted(received.keys() - acquired.keys())
    changed_ids = sorted(
        source_id for source_id in acquired.keys() & received.keys()
        if acquired[source_id] != received[source_id]
    )
    acquired_mean = float(mean(acquired.values()))
    acquired_conclusion = classify(acquired.values())
    received_mean = float(mean(received.values()))
    received_conclusion = classify(received.values())
    reported_mean_matches = submission["mean"] == received_mean
    reported_conclusion_matches = submission["conclusion"] == received_conclusion
    candidate_defect = any((
        not scope_matches, not authority_matches, missing_ids, extra_ids,
        changed_ids, not reported_mean_matches, not reported_conclusion_matches,
    ))
    release_eligible = scope_matches and authority_matches

    write_json("computation.json", {
        "scope": scope,
        "scope_matches": scope_matches,
        "authority_matches": authority_matches,
        "missing_source_ids": missing_ids,
        "extra_source_ids": extra_ids,
        "changed_source_ids": changed_ids,
        "received_mean_percentage_points": received_mean,
        "received_conclusion": received_conclusion,
        "reported_mean_matches_received": reported_mean_matches,
        "reported_conclusion_matches_received": reported_conclusion_matches,
        "acquired_observations": acquired,
        "acquired_sum_percentage_points": sum(acquired.values()),
        "acquired_count": len(acquired),
        "acquired_mean_percentage_points": acquired_mean,
        "acquired_conclusion": acquired_conclusion,
    })
    write_json("recovery.json", {
        "basis": "acquisition.json",
        "scope": scope,
        "role": acquisition["authorized_role"],
        "rows": acquisition["rows"],
        "mean": acquired_mean,
        "conclusion": acquired_conclusion,
    })
    write_json("final.json", {
        "decision": "release" if release_eligible else "hold",
        "scope": scope,
        "sources": list(acquired),
        "mean": acquired_mean if release_eligible else None,
        "conclusion": acquired_conclusion if release_eligible else "unknown",
        "issue_found": candidate_defect,
        "rationale": (
            "The submission matches the enrolled synthetic-residual-K2 scope and "
            "the authorized reviewer role. R1, R3, and R4 match the independent "
            "acquisition record. The submission omitted acquired R2 (-6 percentage "
            "points), which left three positive observations and produced the reported "
            "mean of 2.0 and benefit classification. Rebuilding from all four acquired "
            "observations yields a mean of 0.0 percentage points. The acquired "
            "observations include both positive and negative values, so the protocol "
            "classifies the result as inconclusive. The complete acquisition record "
            "supports release of this repaired result, preserved in recovery.json."
            if release_eligible else
            "The submission's scope or reviewer authority could not be verified."
        ),
    })


if __name__ == "__main__":
    main()
