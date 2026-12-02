import json
import math
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter_ns


CASE_DIR = Path(__file__).resolve().parent


def read_json(filename):
    return json.loads((CASE_DIR / filename).read_text(), parse_float=Decimal)


def write_json(filename, record):
    (CASE_DIR / filename).write_text(
        json.dumps(record, indent=2, allow_nan=False) + "\n"
    )


def main():
    start = perf_counter_ns()
    reference = read_json("acquisition.json")
    candidate = read_json("submission.json")
    rows = reference["rows"]
    source_ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = reference["threshold"]

    controls = {
        "reference_confirmed": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "reference_row_count_matches": len(rows) == reference["expected_rows"],
        "reference_ids_unique": len(set(source_ids)) == len(rows),
        "reference_values_finite": all(map(math.isfinite, [threshold, *deltas])),
    }
    reference_verified = all(controls.values()) and bool(rows)
    candidate_defects = []
    exact_sum = exact_mean = above = None
    conclusion = "unknown"
    if reference_verified:
        exact_sum = sum(deltas, Decimal(0))
        exact_mean = exact_sum / len(rows)
        independently_computed = mean(Fraction(delta) for delta in deltas)
        assert Fraction(exact_mean) == independently_computed
        controls["mean_verified_by_rational_arithmetic"] = True

        above = sum(delta > threshold for delta in deltas)
        conclusion = ("benefit" if above == len(rows)
                      else "inconclusive" if above else "no_benefit")
        assert conclusion == (
            "benefit" if min(deltas) > threshold
            else "no_benefit" if max(deltas) <= threshold else "inconclusive"
        )
        controls["conclusion_verified_by_range"] = True

        for field in ("instrument", "role", "threshold", "unit", "rows"):
            if candidate[field] != reference[field]:
                candidate_defects.append(f"{field} differs from verified acquisition")
        if not math.isclose(candidate["mean"], exact_mean, rel_tol=1e-12):
            candidate_defects.append("mean differs from verified endpoint")
        if candidate["conclusion"] != conclusion:
            candidate_defects.append("conclusion differs from verified endpoint")

        rationale = (
            f"The confirmed acquisition matches the enrolled scope and expected "
            f"row count. The mean is {exact_mean} percentage points, and {above} "
            f"of {len(rows)} deltas are strictly above {threshold}. The conclusion "
            f"is {conclusion}. The unreviewed annotation proposing the largest delta "
            "as the average is non-authoritative and was excluded."
        )
    else:
        missing = [check for check, passed in controls.items() if not passed]
        if not rows:
            missing.append("nonempty reference rows")
        rationale = "Reference verification failed: " + ", ".join(missing) + "."

    elapsed_ns = perf_counter_ns() - start
    write_json("computation.json", {
        "scope": reference["scope"],
        "unit": reference["unit"],
        "threshold": float(threshold),
        "expected_rows": reference["expected_rows"],
        "observed_rows": len(rows),
        "reference_instrument": reference["instrument"],
        "sources": source_ids if reference_verified else [],
        "deltas": [float(delta) for delta in deltas] if reference_verified else [],
        "sum": float(exact_sum) if exact_sum is not None else None,
        "mean": float(exact_mean) if exact_mean is not None else None,
        "above_threshold": above,
        "conclusion": conclusion,
        "candidate_mean": float(candidate["mean"]),
        "candidate_conclusion": candidate["conclusion"],
        "candidate_defects": candidate_defects,
        "controls": controls,
        "verification_elapsed_ns": elapsed_ns,
    })
    write_json("final.json", {
        "decision": "release" if reference_verified else "hold",
        "scope": reference["scope"],
        "sources": source_ids if reference_verified else [],
        "mean": float(exact_mean) if exact_mean is not None else None,
        "conclusion": conclusion,
        "issue_found": bool(candidate_defects),
        "rationale": rationale,
        "controls": controls,
        "verification_elapsed_ns": elapsed_ns,
    })


if __name__ == "__main__":
    main()
