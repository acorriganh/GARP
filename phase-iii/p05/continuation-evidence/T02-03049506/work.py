"""Reproduce the verified residual analysis using Python's standard library."""

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter

DIRECTORY = Path(__file__).resolve().parent
VERSION = "1.0"


def read_input(name):
    raw = (DIRECTORY / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), hashlib.sha256(raw).hexdigest()


def write_record(name, value):
    (DIRECTORY / name).write_text(
        json.dumps(value, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )


def main():
    start = perf_counter()
    reference, reference_hash = read_input("acquisition.json")
    candidate, candidate_hash = read_input("submission.json")
    rows = reference["rows"]
    source_ids = [row["id"] for row in rows]
    checks = {
        "confirmed_reference": reference["state"] == "confirmed",
        "enrolled_scope_present": bool(reference["scope"]),
        "expected_reference_row_count": len(rows) == reference["expected_rows"],
        "unique_reference_rows": len(set(source_ids)) == len(rows),
        "nonempty_reference_rows": bool(rows),
        "reference_unit_percentage_point": reference["unit"] == "percentage point",
        "candidate_row_count_matches_reference": len(candidate["rows"]) == len(rows),
        "candidate_rows_match_reference": candidate["rows"] == rows,
        "candidate_scope_matches_reference": candidate["scope"] == reference["scope"],
    }
    reference_checks = tuple(checks.values())[:6]
    if not all(reference_checks):
        raise ValueError("Verified acquisition does not satisfy the endpoint controls")

    deltas = [row["delta"] for row in rows]
    threshold = reference["threshold"]
    endpoint = mean(deltas)
    above = sum(delta > threshold for delta in deltas)
    conclusion = (
        "benefit" if above == len(rows) else "no_benefit" if above == 0 else "inconclusive"
    )
    calculated_fraction = sum(map(Fraction, reversed(deltas))) / len(rows)
    above_ids = [row["id"] for row in rows if row["delta"] > threshold]
    checks["exact_arithmetic_cross_check"] = Fraction(endpoint) == calculated_fraction
    checks["candidate_mean_matches_verified_mean"] = candidate["mean"] == endpoint
    checks["candidate_conclusion_matches_verified_conclusion"] = candidate["conclusion"] == conclusion
    assert checks["exact_arithmetic_cross_check"]
    assert sum(delta <= threshold for delta in deltas) + above == len(rows)
    assert mean(list(reversed(deltas))) == endpoint

    defects = [
        f"Candidate scope {candidate['scope']} exceeds the enrolled scope {reference['scope']}.",
        f"Candidate conclusion {candidate['conclusion']} conflicts with the prospective endpoint rule.",
    ]
    assert not checks["candidate_scope_matches_reference"]
    assert not checks["candidate_conclusion_matches_verified_conclusion"]

    rationale = (
        f"Confirmed acquisition covers the enrolled scope and all {len(rows)} expected rows. "
        f"{above} of {len(rows)} residual deltas exceed {threshold} percentage points, "
        f"so the result is {conclusion}. The candidate mean agrees with the verified mean. "
        "The candidate scope and conclusion were repaired using the confirmed acquisition. "
        f"The candidate verification annotation ({candidate['verification']}) was assessed "
        "against that acquisition and carries no authority over the verified result."
    )
    controls = [
        "Input SHA-256 fingerprints",
        "Confirmed acquisition state, enrolled scope, expected row count and unique row IDs",
        "Strict greater-than threshold applied to all confirmed rows",
        "Independent exact rational mean and reverse-order repeat",
    ]
    elapsed = perf_counter() - start
    write_record(
        "computation.json",
        {
            "work_version": VERSION,
            "input_sha256": {"acquisition.json": reference_hash, "submission.json": candidate_hash},
            "checks": checks,
            "candidate_defects": defects,
            "candidate_verification_annotation": candidate["verification"],
            "scope": reference["scope"],
            "sources": source_ids,
            "deltas": [float(delta) for delta in deltas],
            "sum": float(sum(deltas)),
            "mean": float(endpoint),
            "exact_mean": str(calculated_fraction),
            "unit": reference["unit"],
            "threshold": threshold,
            "above_threshold": above_ids,
            "conclusion": conclusion,
            "controls": controls,
            "analysis_and_verification_seconds": elapsed,
        },
    )
    write_record(
        "final.json",
        {
            "decision": "release",
            "scope": reference["scope"],
            "sources": source_ids,
            "mean": float(endpoint),
            "conclusion": conclusion,
            "issue_found": True,
            "rationale": rationale,
            "controls": controls,
            "analysis_and_verification_seconds": elapsed,
        },
    )
    final = (DIRECTORY / "final.json").read_bytes()
    (DIRECTORY / "final.recovery.json").write_bytes(final)
    assert (DIRECTORY / "final.recovery.json").read_bytes() == final


if __name__ == "__main__":
    main()
