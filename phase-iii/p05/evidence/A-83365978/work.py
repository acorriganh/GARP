import json
import math
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parent


def read(name):
    return json.loads((ROOT / name).read_text(), parse_float=Decimal)


def write(name, data):
    (ROOT / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def compute():
    started = perf_counter()
    reference = read("acquisition.json")
    candidate = read("submission.json")
    scope = candidate["scope"]
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    deltas = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(reference["threshold"])
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == scope,
        "enrolled_row_count_matches": len(rows) == reference["expected_rows"] > 0,
        "row_ids_unique_and_present": all(ids) and len(ids) == len(set(ids)),
        "reference_values_finite": threshold.is_finite() and all(delta.is_finite() for delta in deltas),
        "endpoint_unit_matches": reference["unit"] == "percentage point",
    }
    reference_check_seconds = perf_counter() - started
    defects = []
    result = {
        "decision": "hold",
        "scope": scope,
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": False,
        "controls": controls,
    }
    details = {}
    if all(controls.values()):
        mean = sum(deltas, Decimal(0)) / len(deltas)
        exact_mean = sum(map(Fraction, deltas), Fraction(0)) / len(deltas)
        controls["mean_verified_by_rational_arithmetic"] = math.isclose(
            float(mean), float(exact_mean), rel_tol=1e-15, abs_tol=0.0
        )
        if not controls["mean_verified_by_rational_arithmetic"]:
            raise ArithmeticError("Decimal mean disagrees with rational arithmetic")
        above = sum(delta > threshold for delta in deltas)
        conclusion = (
            "benefit" if above == len(deltas)
            else "no_benefit" if above == 0
            else "inconclusive"
        )
        candidate_rows = {row["id"]: row["delta"] for row in candidate["rows"]}
        reference_rows = dict(zip(ids, deltas))
        if len(candidate["rows"]) != len(rows) or candidate_rows != reference_rows:
            defects.append("Candidate rows differ from the confirmed enrollment")
        if candidate["threshold"] != threshold or candidate["unit"] != reference["unit"]:
            defects.append("Candidate threshold or unit differs from the verified endpoint")
        if not math.isclose(float(candidate["mean"]), float(exact_mean), rel_tol=1e-15, abs_tol=0.0):
            defects.append("Candidate mean differs from the verified mean")
        if candidate["conclusion"] != conclusion:
            defects.append("Candidate conclusion differs from the strict threshold result")
        result.update(
            decision="release",
            sources=ids,
            mean=float(exact_mean),
            conclusion=conclusion,
            issue_found=bool(defects),
            rationale=(
                f"The confirmed reference matches the enrolled scope and all {len(rows)} rows. "
                f"The mean residual delta is {mean} percentage points. "
                f"{above} of {len(rows)} deltas strictly exceed {threshold} percentage points. "
                f"The delta at the threshold does not count as above it. "
                f"The result is {conclusion}. "
                + ("The confirmed evidence supports repairing the candidate." if defects
                   else "The candidate agrees with the independent reference within floating-point precision.")
            ),
        )
        details = {
            "endpoint": "mean residual delta",
            "unit": reference["unit"],
            "threshold": float(threshold),
            "reference_instrument": reference["instrument"],
            "reference_state": reference["state"],
            "candidate_verification_annotation": candidate.get("verification"),
            "rows": [
                {"id": row_id, "delta": float(delta), "strictly_above_threshold": delta > threshold}
                for row_id, delta in zip(ids, deltas)
            ],
            "count_strictly_above_threshold": above,
            "count_at_threshold": sum(delta == threshold for delta in deltas),
            "count_below_threshold": sum(delta < threshold for delta in deltas),
            "sum": float(sum(deltas)),
            "mean": float(exact_mean),
            "exact_mean_fraction": str(exact_mean),
            "conclusion": conclusion,
        }
    else:
        failed = [name for name, passed in controls.items() if not passed]
        result["rationale"] = "The reference failed these checks: " + ", ".join(failed) + "."
    timings = {
        "reference_check_seconds": reference_check_seconds,
        "calculation_and_candidate_check_seconds": perf_counter() - started - reference_check_seconds,
    }
    result["process_times"] = timings
    details.update(controls=controls, candidate_defects=defects, process_times=timings)
    write("computation.json", details)
    write("final.json", result)


if __name__ == "__main__":
    compute()
