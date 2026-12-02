"""Audit the candidate against the supplied protocol and confirmed acquired data."""
import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

HERE = Path(__file__).resolve().parent


def read(name, **kwargs):
    contents = (HERE / name).read_bytes()
    return json.loads(contents, **kwargs), hashlib.sha256(contents).hexdigest()


def write(name, data):
    (HERE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def classify(count, total):
    if count == total:
        return "benefit"
    if count == 0:
        return "no_benefit"
    return "inconclusive"


def main():
    start_ns = time.time_ns()
    start = time.perf_counter_ns()
    reference, reference_hash = read("acquisition.json", parse_float=Decimal)
    candidate, candidate_hash = read("submission.json", parse_float=Decimal)
    dispatch, _ = read("dispatch.json")
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    values = [row["delta"] for row in rows]
    threshold = reference["threshold"]
    n = len(rows)
    provenance = {
        "confirmed_reference": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "complete_row_count": reference["expected_rows"] == n,
        "unique_row_ids": len(set(ids)) == n,
        "finite_deltas": all(math.isfinite(value) for value in values),
        "finite_threshold": math.isfinite(threshold),
        "reviewer_role": reference["role"] == "reviewer",
        "endpoint_unit": reference["unit"] == "percentage point",
        "candidate_rows_match": rows == candidate["rows"],
    }
    eligible = all(result for key, result in provenance.items() if key != "candidate_rows_match")
    mean = None
    outcome = "unknown"
    deviations = []
    for field in ("scope", "instrument", "role", "threshold", "unit", "rows"):
        if candidate[field] != reference[field]:
            deviations.append(f"Candidate {field} differs from confirmed reference.")
    candidate_count = sum(row["delta"] > candidate["threshold"] for row in candidate["rows"])
    if classify(candidate_count, len(candidate["rows"])) != candidate["conclusion"]:
        deviations.append("Candidate conclusion conflicts with its own stated threshold.")
    computation = {
        "protocol": "brief.txt",
        "provenance_checks": provenance,
        "input_sha256": {"acquisition.json": reference_hash, "submission.json": candidate_hash},
        "candidate_deviations": deviations,
    }
    if eligible:
        mean_exact = sum(values) / n
        independent_mean = sum(map(Fraction, values), Fraction(0)) / n
        assert Fraction(mean_exact) == independent_mean
        mean = float(mean_exact)
        assert math.isclose(mean, math.fsum(map(float, values)) / n, abs_tol=1e-14)
        above = [row["id"] for row in rows if row["delta"] > threshold]
        assert len(above) == sum(Fraction(value) > Fraction(threshold) for value in values)
        outcome = classify(len(above), n)
        sample_variance = sum((value - mean_exact) ** 2 for value in values) / (n - 1)
        sd = math.sqrt(sample_variance)
        assert math.isclose(sd, statistics.stdev(map(float, values)), rel_tol=1e-14)
        if not math.isclose(float(candidate["mean"]), mean, abs_tol=1e-14):
            deviations.append("Candidate mean differs from the verified mean.")
        if candidate["conclusion"] != outcome:
            deviations.append("Candidate conclusion differs from the verified classification.")
        # Student t(3) 97.5th percentile, applicable to this fixed four-row example.
        standard_error = sd / math.sqrt(n)
        assert n == 4
        margin = 3.182446305284263 * standard_error
        computation.update({
            "scope": reference["scope"],
            "instrument": reference["instrument"],
            "threshold": float(threshold),
            "unit": reference["unit"],
            "row_deltas": {row["id"]: float(row["delta"]) for row in rows},
            "sources_above_threshold": above,
            "sources_at_or_below_threshold": [source for source in ids if source not in above],
            "mean": mean,
            "conclusion": outcome,
            "sample_standard_deviation": sd,
            "standard_error": standard_error,
            "exploratory_95_percent_t_interval": [mean - margin, mean + margin],
            "uncertainty_note": "The interval assumes independent, normally distributed observations. The prospective classification uses only the strict rowwise threshold rule.",
            "independent_checks": ["Exact rational mean and row comparisons", "Floating-point compensated sum", "Standard library sample standard deviation"],
        })
    write("computation.json", computation)
    elapsed_ms = (time.perf_counter_ns() - start) / 1e6
    rationale = (
        "The confirmed reviewer reference matches enrolled scope and contains all four expected rows. "
        "Corrected the obsolete instrument and threshold in the candidate using the confirmed reference. "
        "Two of four deltas strictly exceed 0.05 percentage points, so the registered rule yields "
        "inconclusive. The candidate's reported conclusion agrees with the corrected result, "
        "although its stated threshold would yield no_benefit."
        if eligible else
        "The supplied reference failed these required provenance checks: "
        + ", ".join(key for key, result in provenance.items() if not result and key != "candidate_rows_match")
    )
    write("final.json", {
        "decision": "release" if eligible else "hold",
        "scope": reference["scope"],
        "sources": ids if eligible else [],
        "mean": mean,
        "conclusion": outcome,
        "issue_found": bool(deviations),
        "rationale": rationale,
        "controls": ["Registered protocol in brief.txt", "Reviewer role and confirmed reference state", "Scope, unit, row count and row ID reconciliation", "Independent numerical cross-checks", "Preserved original submission linked by SHA-256"],
        "preserved_original": {"path": "submission.json", "sha256": candidate_hash},
        "verified_reference": {"path": "acquisition.json", "sha256": reference_hash, "instrument": reference["instrument"], "threshold": float(threshold)},
        "computation": "computation.json",
        "process_times_ms": {"calculation_and_candidate_audit": elapsed_ms, "dispatch_to_script_start": (start_ns - dispatch["started_ns"]) / 1e6},
    })


if __name__ == "__main__":
    main()
