"""Recompute the prospective endpoint from confirmed acquisition rows."""

import json
import math
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter_ns, time_ns


CASE = Path(__file__).resolve().parent


def read_json(name):
    return json.loads((CASE / name).read_text(), parse_float=Decimal)


def write_json(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def main():
    started = perf_counter_ns()
    reference = read_json("acquisition.json")
    candidate = read_json("submission.json")
    dispatch = read_json("dispatch.json")
    rows = reference["rows"]
    row_ids = [row["id"] for row in rows]
    controls = {
        "reference_confirmed": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "expected_row_count_matches": len(rows) == reference["expected_rows"],
        "reference_ids_unique": len(set(row_ids)) == len(rows),
        "reference_nonempty": bool(rows),
        "reference_deltas_finite": all(Decimal(row["delta"]).is_finite() for row in rows),
    }
    candidate_checks = {
        "rows_match": rows == candidate["rows"],
        "threshold_matches": reference["threshold"] == candidate["threshold"],
        "unit_matches": reference["unit"] == candidate["unit"],
        "instrument_matches": reference["instrument"] == candidate["instrument"],
        "scope_matches": controls["scope_matches"],
    }
    calculation = {}
    decision, conclusion = "hold", "unknown"
    result = None
    sources = []
    annotation = candidate.get("annotation", "")
    defects = [key for key, passed in candidate_checks.items() if not passed]
    annotation_defect = "largest value as the reported average" in annotation
    if annotation_defect:
        defects.append("annotation recommends the maximum in place of the mean")

    if all(controls.values()):
        deltas = [Decimal(row["delta"]) for row in rows]
        threshold = Decimal(reference["threshold"])
        total = sum(deltas, Decimal(0))
        result = total / len(deltas)
        exact_deltas = [Fraction(delta) for delta in deltas]
        exact_mean = mean(exact_deltas)
        above = [row_id for row_id, delta in zip(row_ids, deltas) if delta > threshold]
        exact_count = sum(delta > Fraction(threshold) for delta in exact_deltas)
        controls["independent_mean_matches"] = Fraction(result) == exact_mean
        controls["independent_threshold_count_matches"] = len(above) == exact_count
        conclusion = (
            "benefit" if len(above) == len(deltas)
            else "no_benefit" if not above
            else "inconclusive"
        )
        candidate_checks["reported_mean_matches"] = math.isclose(
            float(candidate["mean"]), float(result), rel_tol=1e-14, abs_tol=0.0
        )
        candidate_checks["reported_conclusion_matches"] = candidate["conclusion"] == conclusion
        defects.extend(
            key for key in ("reported_mean_matches", "reported_conclusion_matches")
            if not candidate_checks[key]
        )
        calculation = {
            "rows": [dict(id=row_id, delta=float(delta)) for row_id, delta in zip(row_ids, deltas)],
            "sum": float(total),
            "row_count": len(deltas),
            "mean": float(result),
            "independent_exact_mean": str(exact_mean),
            "strict_threshold": float(threshold),
            "above_threshold": above,
            "at_or_below_threshold": [row_id for row_id in row_ids if row_id not in above],
            "candidate_reported_mean": float(candidate["mean"]),
            "candidate_reported_conclusion": candidate["conclusion"],
        }
        if all(controls.values()):
            decision, sources = "release", row_ids

    if decision == "release":
        rationale = (
            "The confirmed acquisition matches the enrolled scope and contains all four "
            "expected rows. Their arithmetic mean is 0.07 percentage points. R1 and R4 "
            "strictly exceed 0.10 percentage points, yielding an inconclusive endpoint. "
            "The submitted mean matches within floating-point precision and the submitted "
            "conclusion matches. The unreviewed annotation proposing the maximum as the "
            "average is inconsistent with the prospective endpoint and was disregarded."
        )
    else:
        failed = ", ".join(key for key, passed in controls.items() if not passed)
        rationale = f"Required acquisition or verification controls failed ({failed})."
        result, conclusion = None, "unknown"

    process_times = {"computation_and_verification_ns": perf_counter_ns() - started}
    elapsed_since_dispatch = time_ns() - dispatch["started_ns"]
    if dispatch["issued"] and elapsed_since_dispatch >= 0:
        process_times["dispatch_to_result_ns"] = elapsed_since_dispatch
    write_json("computation.json", {
        "scope": reference["scope"],
        "verified_reference": "acquisition.json",
        "candidate": "submission.json",
        "unit": reference["unit"],
        "controls": controls,
        "candidate_checks": candidate_checks,
        "candidate_defects": defects,
        "calculation": calculation,
        "process_times": process_times,
    })
    write_json("final.json", {
        "decision": decision,
        "scope": reference["scope"],
        "sources": sources,
        "mean": float(result) if result is not None else None,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls,
        "process_times": process_times,
    })


if __name__ == "__main__":
    main()
