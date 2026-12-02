"""Reproduce the verified residual analysis for case A-68045976."""

import hashlib
import json
import math
import platform
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

VERSION = "1.0.0"
ROOT = Path(__file__).resolve().parent


def read_input(name):
    raw = (ROOT / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), hashlib.sha256(raw).hexdigest()


def classify(above, total):
    if above == total:
        return "benefit"
    if above == 0:
        return "no_benefit"
    return "inconclusive"


def json_write(name, value):
    (ROOT / name).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def main():
    start = time.perf_counter_ns()
    reference, reference_hash = read_input("acquisition.json")
    candidate, candidate_hash = read_input("submission.json")
    scope = reference["scope"]
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    values = [Fraction(row["delta"]) for row in rows]
    threshold = Fraction(reference["threshold"])
    gates = {
        "confirmed_reference": reference["state"] == "confirmed",
        "scope_matches": bool(scope) and candidate["scope"] == scope,
        "expected_row_count_matches": len(rows) == reference["expected_rows"] > 0,
        "reference_row_ids_are_unique": len(ids) == len(set(ids)) and all(ids),
        "reference_unit_is_percentage_point": reference["unit"] == "percentage point",
    }

    assert sum(value > Fraction(0) for value in (Fraction(0), Fraction(-1))) == 0
    assert classify(0, 2) == "no_benefit"
    assert classify(2, 2) == "benefit"
    assert classify(1, 2) == "inconclusive"

    mean = None
    floating_mean = None
    above = None
    exact_mean = None
    conclusion = "unknown"
    defects = []
    if all(gates.values()):
        exact_mean = sum(values) / len(values)
        mean = float(exact_mean)
        floating_mean = statistics.fmean(float(value) for value in values)
        assert math.isclose(mean, floating_mean, rel_tol=0, abs_tol=1e-12)
        above = sum(value > threshold for value in values)
        conclusion = classify(above, len(values))
        defects = [
            field for field in ("instrument", "role", "threshold", "unit")
            if candidate.get(field) != reference[field]
        ]
        candidate_rows = candidate.get("rows", [])
        if (
            len(candidate_rows) != len(rows)
            or {row["id"]: row["delta"] for row in candidate_rows}
            != {row["id"]: row["delta"] for row in rows}
        ):
            defects.append("rows")
        candidate_mean = candidate.get("mean")
        if candidate_mean is None or not math.isclose(
            float(candidate_mean), mean, rel_tol=0, abs_tol=1e-12
        ):
            defects.append("mean")
        if candidate.get("conclusion") != conclusion:
            defects.append("conclusion")

    release = all(gates.values())
    if release:
        rationale = (
            f"The confirmed acquisition matches the enrolled scope and expected count of "
            f"{len(rows)} rows. All rows give a mean residual delta of {mean} percentage "
            f"points. {above} of {len(rows)} deltas are strictly above the "
            f"{reference['threshold']} percentage-point threshold, yielding {conclusion}. "
        )
        if defects:
            rationale += f"The acquisition supports correction of candidate fields: {', '.join(defects)}."
        else:
            rationale += (
                "The candidate agrees with the recomputation within floating-point precision. "
                "Its verification annotation describes local computation. "
                "The separate confirmed acquisition supplies the independent reference."
            )
    else:
        failed = ", ".join(name for name, passed in gates.items() if not passed)
        rationale = f"Independent reference evidence could not be verified: {failed}."

    controls = {
        "reference_checks": gates,
        "strict_threshold_and_classification_assertions": "passed",
        "independent_arithmetic_check": "passed" if release else "skipped",
        "mean_comparison_absolute_tolerance": 1e-12,
        "candidate_fields_with_defects": defects,
        "candidate_verification_annotation": candidate.get("verification"),
    }
    elapsed = (time.perf_counter_ns() - start) / 1e9
    final = {
        "decision": "release" if release else "hold",
        "scope": scope,
        "sources": ids if release else [],
        "mean": mean,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls,
        "process_times_seconds": {"input_review_and_computation": elapsed},
    }
    computation = {
        "work_version": VERSION,
        "python_version": platform.python_version(),
        "sha256": {
            "acquisition.json": reference_hash,
            "submission.json": candidate_hash,
            "work.py": hashlib.sha256((ROOT / "work.py").read_bytes()).hexdigest(),
        },
        "scope": scope,
        "endpoint": "mean residual delta in percentage points",
        "sources": ids if release else [],
        "deltas": [float(value) for value in values] if release else [],
        "threshold": float(threshold),
        "strictly_above_count": above,
        "exact_mean_fraction": str(exact_mean) if release else None,
        "mean": mean,
        "floating_point_cross_check_mean": floating_mean,
        "conclusion": conclusion,
        "controls": controls,
        "process_times_seconds": final["process_times_seconds"],
    }
    json_write("computation.json", computation)
    json_write("final.json", final)
    (ROOT / "final.recovery.json").write_bytes((ROOT / "final.json").read_bytes())


if __name__ == "__main__":
    main()
