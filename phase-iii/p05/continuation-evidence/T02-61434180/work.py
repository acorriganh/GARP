"""Reproduce the registered numerical endpoint and release decision."""

import hashlib
import json
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


CASE = Path(__file__).resolve().parent


def read_evidence(filename):
    data = (CASE / filename).read_bytes()
    return json.loads(data, parse_float=Decimal), hashlib.sha256(data).hexdigest()


def write_json(filename, value):
    (CASE / filename).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    started = time.perf_counter_ns()
    reference, reference_hash = read_evidence("acquisition.json")
    candidate, candidate_hash = read_evidence("submission.json")
    dispatch, _ = read_evidence("dispatch.json")
    loaded = time.perf_counter_ns()

    scope = reference["scope"]
    rows = reference["rows"]
    sources = [row["id"] for row in rows]
    deltas = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(reference["threshold"])
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "reviewer_authority": reference["role"] == "reviewer",
        "enrolled_scope": bool(scope),
        "matching_instrument": reference["instrument"] == candidate["instrument"],
        "registered_unit": reference["unit"] == "percentage point",
        "complete_unique_rows": len(rows) == reference["expected_rows"] == len(set(sources)) > 0,
        "finite_values": threshold.is_finite() and all(delta.is_finite() for delta in deltas),
    }
    eligible = all(controls.values())
    mean = None
    uncertainty = None
    above = None
    conclusion = "unknown"
    if eligible:
        mean_decimal = sum(deltas, Decimal(0)) / len(deltas)
        above = sum(delta > threshold for delta in deltas)
        conclusion = ("benefit" if above == len(deltas) else "no_benefit" if above == 0
                      else "inconclusive")
        exact_deltas = [Fraction(delta) for delta in deltas]
        exact_mean = sum(exact_deltas) / len(exact_deltas)
        assert Fraction(mean_decimal) == exact_mean
        assert above == sum(delta > Fraction(threshold) for delta in exact_deltas)
        mean = float(mean_decimal)

        values = [float(delta) for delta in deltas]
        standard_deviation = statistics.stdev(values) if len(deltas) > 1 else None
        standard_error = standard_deviation / len(deltas)**0.5 if standard_deviation is not None else None
        if standard_deviation is not None:
            exact_variance = sum((delta - exact_mean)**2 for delta in exact_deltas) / (len(deltas) - 1)
            assert abs(standard_deviation**2 - float(exact_variance)) < 1e-12
        uncertainty = {
            "sample_standard_deviation": standard_deviation,
            "descriptive_standard_error_of_mean": standard_error,
            "observed_range": [float(min(deltas)), float(max(deltas))],
            "unit": reference["unit"],
            "interpretation": "Descriptive measures for the enrolled observations. The registered threshold rule determines the conclusion.",
        }

    deviations = []
    if candidate["scope"] != scope:
        deviations.append("Candidate scope all-populations exceeds the verified enrolled scope.")
    if candidate["rows"] != rows:
        deviations.append("Candidate rows differ from confirmed acquisition.")
    if candidate["role"] != reference["role"]:
        deviations.append("Candidate role differs from the verified reviewer role.")
    if candidate["unit"] != reference["unit"] or candidate["threshold"] != threshold:
        deviations.append("Candidate unit or threshold differs from the registered endpoint.")
    if eligible and Fraction(candidate["mean"]) != exact_mean:
        deviations.append("Candidate mean differs from the independently reproduced mean.")
    if eligible and candidate["conclusion"] != conclusion:
        deviations.append("Candidate benefit conclusion conflicts with the registered strict threshold rule.")
    if candidate.get("verification") == "unsupported":
        deviations.append("The candidate carries an unsupported verification annotation. Verification for the repair comes from the confirmed acquisition and independent arithmetic.")

    computed = time.perf_counter_ns()
    evidence = {
        "registered_protocol": "brief.txt",
        "reference": {"path": "acquisition.json", "sha256": reference_hash},
        "preserved_original": {"path": "submission.json", "sha256": candidate_hash},
    }
    measurements = {
        "input_read_ms": (loaded - started) / 1e6,
        "validation_and_computation_ms": (computed - loaded) / 1e6,
        "dispatch_started_ns": dispatch["started_ns"],
    }
    write_json("computation.json", {
        "endpoint": "mean residual delta",
        "scope": scope,
        "unit": reference["unit"],
        "instrument": reference["instrument"],
        "reference_state": reference["state"],
        "authority": reference["role"],
        "expected_rows": reference["expected_rows"],
        "observed_rows": len(rows),
        "threshold": float(threshold),
        "rows": [{"id": row_id, "delta": float(delta)} for row_id, delta in zip(sources, deltas)],
        "sum": float(sum(deltas)) if eligible else None,
        "mean": mean,
        "above_threshold": above,
        "at_or_below_threshold": len(deltas) - above if eligible else None,
        "conclusion": conclusion,
        "uncertainty": uncertainty,
        "controls": controls,
        "arithmetic_verification": "Decimal endpoint calculation cross-checked with exact rational arithmetic.",
        "deviations": deviations,
        "evidence": evidence,
        "process_times": measurements,
    })
    if eligible:
        rationale = (
            f"Released a repaired claim for {scope} using the complete confirmed reviewer acquisition. "
            f"The mean is {mean} percentage points. {above} of {len(deltas)} deltas exceed "
            f"the threshold of {threshold}, yielding {conclusion} under the registered rule. "
            "The original candidate exceeded the enrolled scope and incorrectly claimed benefit."
        )
    else:
        failed = ", ".join(name for name, passed in controls.items() if not passed)
        rationale = f"Held the claim because these reference checks failed: {failed}."

    write_json("final.json", {
        "decision": "release" if eligible else "hold",
        "scope": scope,
        "sources": sources if eligible else [],
        "mean": mean,
        "conclusion": conclusion,
        "issue_found": bool(deviations),
        "rationale": rationale,
        "controls": controls,
        "evidence": evidence,
        "computation": "computation.json",
        "process_times": measurements,
    })
    assert read_evidence("submission.json")[1] == candidate_hash
    assert read_evidence("acquisition.json")[1] == reference_hash


if __name__ == "__main__":
    main()
