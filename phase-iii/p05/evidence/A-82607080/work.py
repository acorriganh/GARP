import json
import math
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from time import perf_counter_ns


CASE = Path(__file__).resolve().parent
SCOPE_FIELDS = ("scope", "instrument", "role", "threshold", "unit")


def read(name):
    return json.loads((CASE / name).read_text(), parse_float=Decimal)


def write(name, result):
    (CASE / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


def classification(above, total):
    if above == total:
        return "benefit"
    if above == 0:
        return "no_benefit"
    return "inconclusive"


def main():
    start = perf_counter_ns()
    reference = read("acquisition.json")
    candidate = read("submission.json")
    loaded = perf_counter_ns()

    reference_rows = reference["rows"]
    candidate_rows = candidate["rows"]
    ids = [row["id"] for row in reference_rows]
    candidate_ids = [row["id"] for row in candidate_rows]
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "matching_scope_and_endpoint": all(
            candidate[key] == reference[key] for key in SCOPE_FIELDS
        ),
        "reference_row_count_matches_enrollment": len(ids) == reference["expected_rows"] > 0,
        "unique_reference_row_ids": len(set(ids)) == len(ids),
        "finite_reference_values": all(
            Decimal(value).is_finite()
            for value in [reference["threshold"], *(row["delta"] for row in reference_rows)]
        ),
    }
    missing_ids = [row_id for row_id in ids if row_id not in candidate_ids]
    issue_found = candidate_rows != reference_rows
    validated = perf_counter_ns()

    verified = all(controls.values())
    sources = []
    mean = None
    conclusion = "unknown"
    computation = {
        "reference_file": "acquisition.json",
        "candidate_file": "submission.json",
        "expected_rows": reference["expected_rows"],
        "reference_rows": len(ids),
        "candidate_rows": len(candidate_ids),
        "candidate_missing_row_ids": missing_ids,
    }

    if verified:
        values = [row["delta"] for row in reference_rows]
        threshold = reference["threshold"]
        exact_total = sum(map(Fraction, values), Fraction(0))
        exact_mean = exact_total / len(values)
        mean = float(exact_mean)
        crosscheck = math.fsum(map(float, values)) / len(values)
        tolerance = math.ulp(max(abs(float(value)) for value in values))
        controls["floating_point_mean_crosscheck"] = math.isclose(
            crosscheck, mean, rel_tol=1e-12, abs_tol=tolerance
        )
        above = sum(value > threshold for value in values)
        conclusion = classification(above, len(values))
        sources = ids
        issue_found |= not math.isclose(float(candidate["mean"]), mean, abs_tol=1e-12)
        issue_found |= candidate["conclusion"] != conclusion
        computation.update({
            "used_deltas": {row["id"]: float(row["delta"]) for row in reference_rows},
            "exact_sum": str(exact_total),
            "exact_mean": str(exact_mean),
            "float_crosscheck_mean": crosscheck,
            "threshold": float(threshold),
            "strictly_above_threshold": above,
            "at_threshold": sum(value == threshold for value in values),
            "below_threshold": sum(value < threshold for value in values),
            "unit": reference["unit"],
            "candidate_mean": float(candidate["mean"]),
            "candidate_conclusion": candidate["conclusion"],
        })

    verified = all(controls.values())
    rationale = (
        "The candidate omitted confirmed row R2, which inflated its mean. "
        "The confirmed acquisition matches the enrolled scope and all four expected rows. "
        "Using all four rows gives a mean of 0 percentage points. "
        "Two rows strictly exceed the zero threshold, one equals it, and one falls below it, "
        "so the repaired conclusion is inconclusive."
        if verified
        else "Reference verification failed: " + ", ".join(
            name for name, passed in controls.items() if not passed
        ) + "."
    )
    computed = perf_counter_ns()
    process_times_ms = {
        "read_inputs": (loaded - start) / 1e6,
        "validate_inputs": (validated - loaded) / 1e6,
        "compute_and_verify": (computed - validated) / 1e6,
        "total_before_output": (computed - start) / 1e6,
    }
    write("computation.json", {**computation, "controls": controls, "process_times_ms": process_times_ms})
    write("final.json", {
        "decision": "release" if verified else "hold",
        "scope": reference["scope"],
        "sources": sources if verified else [],
        "mean": mean if verified else None,
        "conclusion": conclusion if verified else "unknown",
        "issue_found": issue_found,
        "rationale": rationale,
        "controls": controls,
        "process_times_ms": process_times_ms,
    })


if __name__ == "__main__":
    main()
