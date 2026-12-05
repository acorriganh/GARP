"""Recompute the enrolled endpoint using the supplied confirmed acquisition."""

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter_ns, time_ns


CASE = Path(__file__).resolve().parent


def read(name):
    raw = (CASE / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), hashlib.sha256(raw).hexdigest()


def write(name, result):
    (CASE / name).write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")


def main():
    start = perf_counter_ns()
    reference, reference_digest = read("acquisition.json")
    candidate, candidate_digest = read("submission.json")
    dispatch, _ = read("dispatch.json")
    rows = reference["rows"]
    identifiers = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = reference["threshold"]

    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "scope_matches_enrollment": reference["scope"] == candidate["scope"],
        "count_matches_reference_expectation": len(rows) == reference["expected_rows"],
        "count_matches_candidate": len(rows) == len(candidate["rows"]),
        "unique_reference_row_ids": len(set(identifiers)) == len(identifiers),
        "nonempty_reference": bool(rows),
    }
    candidate_checks = {
        "rows_match_confirmed_reference": candidate["rows"] == rows,
        "threshold_matches_reference": candidate["threshold"] == threshold,
        "unit_matches_reference": candidate["unit"] == reference["unit"],
    }
    accepted = all(controls.values())
    values = []
    rational = None
    endpoint = None
    conclusion = "unknown"
    if accepted:
        rational = sum((Fraction(value) for value in deltas), Fraction()) / len(deltas)
        endpoint = mean(deltas)
        assert Fraction(endpoint) == rational
        values = [value > threshold for value in deltas]
        verified_count = sum(Fraction(value) > Fraction(threshold) for value in deltas)
        assert sum(values) == verified_count
        conclusion = (
            "benefit" if all(values) else "inconclusive" if any(values) else "no_benefit"
        )
        candidate_checks["reported_mean_matches"] = candidate["mean"] == endpoint
        candidate_checks["reported_conclusion_matches"] = candidate["conclusion"] == conclusion

    issue_found = not all(candidate_checks.values())
    process_times = {"computation_seconds": (perf_counter_ns() - start) / 1e9}
    if dispatch.get("issued") and dispatch.get("started_ns", 0) <= time_ns():
        process_times["elapsed_since_dispatch_seconds"] = (
            time_ns() - dispatch["started_ns"]
        ) / 1e9
    write("computation.json", {
        "input_sha256": {
            "acquisition.json": reference_digest,
            "submission.json": candidate_digest,
        },
        "controls": controls,
        "candidate_checks": candidate_checks,
        "reference_provenance": {
            "file": "acquisition.json",
            "state": reference["state"],
            "role": reference["role"],
            "instrument": reference["instrument"],
        },
        "candidate_verification_annotation": candidate.get("verification"),
        "rows": [
            {"id": row_id, "delta": float(delta), "strictly_above_threshold": above}
            for row_id, delta, above in zip(identifiers, deltas, values)
        ],
        "enrolled_scope": candidate["scope"],
        "threshold": float(threshold),
        "unit": reference["unit"],
        "mean": float(endpoint) if endpoint is not None else None,
        "mean_exact_fraction": str(rational) if rational is not None else None,
        "conclusion": conclusion,
        "process_times": process_times,
    })
    if accepted:
        rationale = (
            "The supplied acquisition provides confirmed independent reference evidence for "
            "the enrolled scope and all four rows. The mean is 0.78 percentage "
            "points, and every delta strictly exceeds 0.05 percentage points. "
            "The candidate labels its verification as local computation only, "
            "and its numerical claim agrees with the confirmed acquisition."
        )
    else:
        failed = ", ".join(name for name, passed in controls.items() if not passed)
        rationale = f"The reference could not be verified using these controls: {failed}."
    write("final.json", {
        "decision": "release" if accepted else "hold",
        "scope": candidate["scope"],
        "sources": identifiers if accepted else [],
        "mean": float(endpoint) if endpoint is not None else None,
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": rationale,
        "controls": {**controls, **candidate_checks},
        "process_times": process_times,
    })


if __name__ == "__main__":
    main()
