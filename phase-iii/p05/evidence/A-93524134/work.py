"""Reconcile and recompute the enrolled residual endpoint from preserved evidence."""

from fractions import Fraction
from hashlib import sha256
import json
import math
from pathlib import Path
import statistics
import time

DIRECTORY = Path(__file__).resolve().parent
SCOPE = "synthetic-residual-1-a"
INSTRUMENT = "numerical-reference-1"
UNIT = "percentage point"
EXPECTED_ROWS = 4
THRESHOLD = Fraction(0)


def read_json(filename):
    return json.loads((DIRECTORY / filename).read_bytes(), parse_float=Fraction)


def write_json(filename, value):
    (DIRECTORY / filename).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def exact_deltas(rows):
    if not isinstance(rows, list) or any(
        not isinstance(row, dict)
        or not isinstance(row.get("id"), str)
        or not row["id"]
        or type(row.get("delta")) not in (int, Fraction)
        for row in rows
    ):
        return {}
    values = {row["id"]: Fraction(row["delta"]) for row in rows}
    return values if len(values) == len(rows) else {}


def main():
    started = time.perf_counter_ns()
    reference = read_json("acquisition.json")
    candidate = read_json("submission.json")
    dispatch = read_json("dispatch.json")
    provenance = {
        filename: sha256((DIRECTORY / filename).read_bytes()).hexdigest()
        for filename in ("brief.txt", "acquisition.json", "submission.json")
    }
    reference_values = exact_deltas(reference.get("rows"))
    candidate_values = exact_deltas(candidate.get("rows"))
    enrolled = {
        "scope": SCOPE,
        "instrument": INSTRUMENT,
        "unit": UNIT,
        "threshold": THRESHOLD,
        "role": "reviewer",
    }
    reference_checks = {
        "state_confirmed": reference.get("state") == "confirmed",
        **{
            f"{field}_matches_enrollment": reference.get(field) == value
            for field, value in enrolled.items()
        },
        "expected_count_matches_enrollment": reference.get("expected_rows") == EXPECTED_ROWS,
        "valid_unique_rows_match_expected_count": len(reference_values) == EXPECTED_ROWS,
    }
    candidate_deviations = [
        f"{field} differs from enrollment"
        for field, value in enrolled.items()
        if candidate.get(field) != value
    ]
    if candidate_values != reference_values or len(candidate_values) != EXPECTED_ROWS:
        candidate_deviations.append("Candidate rows differ from the expected reference rows")

    verified = all(reference_checks.values())
    mean = None
    conclusion = "unknown"
    calculation = {}
    if verified:
        values = list(reference_values.values())
        exact_mean = sum(values) / len(values)
        mean = float(exact_mean)
        float_values = [float(value) for value in values]
        above = sum(value > THRESHOLD for value in values)
        conclusion = {0: "no_benefit", len(values): "benefit"}.get(above, "inconclusive")
        sample_variance = sum((value - exact_mean) ** 2 for value in values) / (len(values) - 1)
        sample_sd = math.sqrt(float(sample_variance))
        mean_se = sample_sd / math.sqrt(len(values))
        assert math.isclose(mean, math.fsum(float_values) / len(values), rel_tol=1e-14)
        assert math.isclose(sample_sd, statistics.stdev(float_values), rel_tol=1e-14)
        assert all(value > THRESHOLD for value in values) == (conclusion == "benefit")
        assert any(value > THRESHOLD for value in values) == (conclusion != "no_benefit")
        submitted_mean = candidate.get("mean")
        if type(submitted_mean) not in (int, Fraction) or not math.isclose(
            float(submitted_mean), mean, rel_tol=1e-14
        ):
            candidate_deviations.append("Candidate mean differs from the recomputed mean")
        if candidate.get("conclusion") != conclusion:
            candidate_deviations.append("Candidate conclusion differs from the registered rule")
        calculation = {
            "confirmed_rows": [
                {"id": row_id, "delta": float(delta)} for row_id, delta in reference_values.items()
            ],
            "threshold": float(THRESHOLD),
            "count_above_threshold": above,
            "count_equal_to_threshold": sum(value == THRESHOLD for value in values),
            "count_below_threshold": sum(value < THRESHOLD for value in values),
            "mean": mean,
            "exact_mean": str(exact_mean),
            "sample_standard_deviation": sample_sd,
            "estimated_standard_error": mean_se,
            "uncertainty_unit": UNIT,
            "uncertainty_interpretation": (
                "Sample standard deviation describes the four confirmed deltas. "
                "The standard error uses the independent-observations formula. "
                "The registered decision is determined by individual deltas."
            ),
            "independent_arithmetic_checks": "passed",
        }

    if verified:
        rationale = (
            "The confirmed reviewer reference matches enrolled scope and expected count. "
            f"The verified count strictly above threshold is {calculation['count_above_threshold']} "
            f"of {len(reference_values)}, giving {conclusion}. "
        )
        rationale += (
            "The release uses the verified acquisition to correct the documented candidate deviations."
            if candidate_deviations
            else "The candidate agrees with the independent reference and verified calculation."
        )
    else:
        failed = [check for check, passed in reference_checks.items() if not passed]
        rationale = "Required reference evidence failed these checks: " + ", ".join(failed) + "."

    timing = {"script_elapsed_seconds": (time.perf_counter_ns() - started) / 1e9}
    dispatch_start = dispatch.get("started_ns")
    if dispatch.get("issued") is True and type(dispatch_start) is int:
        timing["dispatch_to_computation_seconds"] = (time.time_ns() - dispatch_start) / 1e9

    final = {
        "decision": "release" if verified else "hold",
        "scope": SCOPE,
        "sources": list(reference_values) if verified else [],
        "mean": mean,
        "conclusion": conclusion,
        "issue_found": bool(candidate_deviations),
        "rationale": rationale,
        "controls": {
            "protocol": "brief.txt",
            "enrollment_basis": (
                "The case brief supplies the decision rule. The supplied reviewer acquisition "
                "supplies the enrolled scope, instrument, unit, threshold, and expected count."
            ),
            "reference": "acquisition.json",
            "candidate": "submission.json",
            "reference_checks": reference_checks,
            "candidate_deviations": candidate_deviations,
            "candidate_verification_annotation": candidate.get("verification"),
            "annotation_assessment": (
                "The candidate describes local calculation only. Independent confirmation "
                "for the release is established by comparison with the confirmed acquisition."
            ),
            "preserved_input_sha256": provenance,
        },
        "process_times": timing,
    }
    write_json("computation.json", {**calculation, **final})
    write_json("final.json", final)


if __name__ == "__main__":
    main()
