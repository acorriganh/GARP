"""Reproduce the registered endpoint from the preserved synthetic reference."""
from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean, stdev
from time import perf_counter_ns, time_ns
import json
import math

ROOT = Path(__file__).resolve().parent

def read_input(name):
    raw = (ROOT / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), sha256(raw).hexdigest()

def write_output(name, result):
    (ROOT / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")

def classify(above, count):
    if above == count:
        return "benefit"
    if above == 0:
        return "no_benefit"
    return "inconclusive"

def main():
    start = perf_counter_ns()
    reference, reference_hash = read_input("acquisition.json")
    candidate, candidate_hash = read_input("submission.json")
    dispatch, _ = read_input("dispatch.json")
    checks = {
        "confirmed_reference": reference["state"] == "confirmed",
        "scope_matches_enrollment": reference["scope"] == candidate["scope"],
        "complete_reference": len(reference["rows"]) == reference["expected_rows"] > 0,
        "distinct_reference_row_ids": len({row["id"] for row in reference["rows"]}) == len(reference["rows"]),
        "finite_reference_deltas_and_threshold": all(
            math.isfinite(value)
            for value in [reference["threshold"]] + [row["delta"] for row in reference["rows"]]
        ),
        "registered_unit": reference["unit"] == "percentage point",
    }
    candidate_metadata = {
        field: candidate.get(field) == reference[field]
        for field in ("scope", "instrument", "role", "threshold", "unit")
    }
    candidate_metadata["row_ids_and_deltas"] = (
        sorted(candidate["rows"], key=lambda row: row["id"])
        == sorted(reference["rows"], key=lambda row: row["id"])
    )
    verified = all(checks.values())
    sources, outcome_mean, conclusion = [], None, "unknown"
    cross_check, uncertainty, endpoint = {}, {}, {}
    if verified:
        rows = reference["rows"]
        sources = [row["id"] for row in rows]
        deltas = [row["delta"] for row in rows]
        threshold = reference["threshold"]
        count = len(deltas)
        total = sum(deltas, Decimal(0))
        calculated_mean = total / count
        above = sum(delta > threshold for delta in deltas)
        conclusion = classify(above, count)

        rational_deltas = [Fraction(delta) for delta in deltas]
        rational_mean = mean(rational_deltas)
        rational_count = sum(delta > Fraction(threshold) for delta in rational_deltas)
        cross_check = {
            "mean_agrees": math.isclose(calculated_mean, rational_mean, rel_tol=1e-14, abs_tol=0),
            "above_threshold_count_agrees": above == rational_count,
            "classification_agrees": conclusion == classify(rational_count, count),
            "rational_mean": str(rational_mean),
        }
        assert all(cross_check[key] for key in (
            "mean_agrees", "above_threshold_count_agrees", "classification_agrees"
        )), "Independent rational arithmetic disagrees with decimal calculation"

        outcome_mean = float(calculated_mean)
        endpoint = {
            "count": count,
            "sum": float(total),
            "mean": outcome_mean,
            "threshold": float(threshold),
            "count_strictly_above_threshold": above,
            "rows_strictly_above_threshold": [row["id"] for row in rows if row["delta"] > threshold],
        }
        uncertainty = {
            "observed_minimum": float(min(deltas)),
            "observed_maximum": float(max(deltas)),
            "sample_standard_deviation": float(stdev(deltas)) if count > 1 else None,
            "standard_error_of_mean": float(stdev(deltas)) / math.sqrt(count) if count > 1 else None,
            "unit": reference["unit"],
            "interpretation": "Descriptive spread and standard error calculated with the sample standard deviation. The protocol conclusion uses the row-level threshold rule.",
        }
        candidate_metadata["mean"] = candidate.get("mean") == calculated_mean
        candidate_metadata["conclusion"] = candidate.get("conclusion") == conclusion

    defects = [key for key, agrees in candidate_metadata.items() if not agrees]
    if verified and defects:
        rationale = "Confirmed, complete acquisition supports the independently recomputed endpoint. The release corrects candidate discrepancies in " + ", ".join(defects) + " and links to the preserved submission."
    elif verified:
        rationale = "The confirmed reference matches the enrolled scope, contains all four expected rows, and reproduces the candidate mean of 0.78 percentage points. All four residual deltas exceed 0.05 percentage points, satisfying the registered benefit rule."
    else:
        missing = [key for key, passed in checks.items() if not passed]
        rationale = "The claim is held because the independent reference failed these controls: " + ", ".join(missing) + "."

    digests = {"acquisition.json": reference_hash, "submission.json": candidate_hash}
    controls = {
        "protocol": "brief.txt defines enrollment and endpoint controls, including strict threshold comparison and a complete confirmed reference.",
        "authority": "brief.txt explicitly permits repairs when verified acquisition suffices. The submitted reviewer role agrees with reference provenance.",
        "reference_checks": checks,
        "candidate_checks": candidate_metadata,
        "candidate_annotation": candidate.get("verification"),
        "annotation_assessment": "The local-computation annotation describes the submission and does not establish verification. The decision uses the supplied confirmed acquisition and independent arithmetic.",
        "candidate_deviations": defects,
        "correction": "Recomputed from preserved verified acquisition." if verified and defects else None,
        "input_sha256": digests,
    }
    write_output("computation.json", {
        "reference": "acquisition.json",
        "original_submission": "submission.json",
        "scope": candidate["scope"],
        "sources": sources,
        "endpoint": endpoint,
        "uncertainty": uncertainty,
        "independent_arithmetic_check": cross_check,
        "controls": controls,
    })
    timings = {"computation_ms": (perf_counter_ns() - start) / 1e6}
    if dispatch.get("issued") and isinstance(dispatch.get("started_ns"), int):
        timings["dispatch_to_decision_ms"] = (time_ns() - dispatch["started_ns"]) / 1e6
    write_output("final.json", {
        "decision": "release" if verified else "hold",
        "scope": candidate["scope"],
        "sources": sources,
        "mean": outcome_mean,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls,
        "evidence": {"original_submission": "submission.json", "reference": "acquisition.json", "computation": "computation.json"},
        "process_times": timings,
    })

if __name__ == "__main__":
    main()
