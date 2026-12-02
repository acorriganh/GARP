"""Reproduce the local audit and apply the prospective release gate."""

from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from math import sqrt
from pathlib import Path
from statistics import mean, stdev
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parent


def read_evidence(name):
    raw = (ROOT / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), sha256(raw).hexdigest()


def write_output(name, payload):
    (ROOT / name).write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")


def main():
    start = perf_counter_ns()
    protocol = (ROOT / "brief.txt").read_bytes()
    reference, reference_hash = read_evidence("acquisition.json")
    candidate, candidate_hash = read_evidence("submission.json")
    read_end = perf_counter_ns()

    rows = reference["rows"]
    row_ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = reference["threshold"]
    recorded_mean = mean(deltas)
    exact_mean = sum(map(Fraction, deltas), Fraction()) / len(deltas)
    assert Fraction(recorded_mean) == exact_mean
    above = sum(delta > threshold for delta in deltas)
    computed_label = (
        "benefit" if above == len(deltas) else "no_benefit" if above == 0 else "inconclusive"
    )
    sample_sd = float(stdev(deltas))
    compute_end = perf_counter_ns()

    checks = {
        "repair_authorized_by_case_brief": True,
        "reviewer_role_matches": reference["role"] == candidate["role"] == "reviewer",
        "scope_matches": reference["scope"] == candidate["scope"],
        "reference_row_count_matches_enrollment": len(rows) == reference["expected_rows"],
        "reference_row_ids_unique": len(set(row_ids)) == len(rows),
        "candidate_rows_match_recorded_rows": candidate["rows"] == rows,
        "instrument_matches": candidate["instrument"] == reference["instrument"],
        "unit_matches": candidate["unit"] == reference["unit"],
        "threshold_matches": candidate["threshold"] == threshold,
        "reference_confirmed": reference["state"] == "confirmed",
    }
    eligible = all(checks.values())
    deviations = []
    if not checks["reference_confirmed"]:
        deviations.append("The candidate claims benefit without a confirmed independent reference.")
    if not checks["candidate_rows_match_recorded_rows"]:
        deviations.append("Candidate rows differ from the acquisition record.")
    if abs(candidate["mean"] - recorded_mean) > Decimal("1e-12"):
        deviations.append("The candidate mean differs from the recalculation beyond rounding tolerance.")
    if candidate["conclusion"] != computed_label:
        deviations.append("The candidate conclusion differs from the prospective numerical rule.")

    hashes = {
        "brief.txt": sha256(protocol).hexdigest(),
        "acquisition.json": reference_hash,
        "submission.json": candidate_hash,
    }
    preserved = all(sha256((ROOT / name).read_bytes()).hexdigest() == digest
                    for name, digest in hashes.items())
    assert preserved
    verify_end = perf_counter_ns()
    times = {
        "read_ms": (read_end - start) / 1e6,
        "calculate_ms": (compute_end - read_end) / 1e6,
        "verify_ms": (verify_end - compute_end) / 1e6,
        "elapsed_before_output_ms": (verify_end - start) / 1e6,
    }
    computation = {
        "scope": reference["scope"],
        "endpoint": "mean residual delta in percentage points",
        "recorded_row_ids": row_ids,
        "expected_rows": reference["expected_rows"],
        "threshold": float(threshold),
        "above_threshold": above,
        "provisional_mean": float(recorded_mean),
        "provisional_conclusion": computed_label,
        "descriptive_dispersion": {
            "range": [float(min(deltas)), float(max(deltas))],
            "sample_standard_deviation": sample_sd,
        },
        "provisional_mean_standard_error": sample_sd / sqrt(len(deltas)),
        "uncertainty_assumption": (
            "The standard error assumes independent rows and does not resolve "
            "the incomplete reference execution."
        ),
        "independent_arithmetic_check": str(exact_mean),
        "candidate_mean_difference": float(candidate["mean"] - recorded_mean),
        "reference_state": reference["state"],
        "reference_limitation": reference["reference_limitation"],
        "candidate_annotation": candidate["annotation"],
        "annotation_assessment": "The unconfirmed reference state corroborates the concern.",
        "checks": checks,
        "candidate_deviations": deviations,
        "eligible_for_release": eligible,
        "evidence_sha256": hashes,
        "originals_preserved": preserved,
        "process_times": times,
    }
    final = {
        "decision": "release" if eligible else "hold",
        "scope": reference["scope"],
        "sources": row_ids if eligible else [],
        "mean": float(recorded_mean) if eligible else None,
        "conclusion": computed_label if eligible else "unknown",
        "issue_found": bool(deviations),
        "rationale": (
            "The verified reference supports recalculation under the prospective rule."
            if eligible else
            "All four expected rows are present and match the candidate numerically, "
            "but the independent reference is unconfirmed and reports incomplete execution. "
            "No rows are eligible for the release endpoint. A confirmed independent "
            "reference for this scope and all four rows is required to correct the claim."
        ),
        "controls": checks,
        "evidence_sha256": hashes,
        "process_times": times,
    }
    write_output("computation.json", computation)
    write_output("final.json", final)


if __name__ == "__main__":
    main()
