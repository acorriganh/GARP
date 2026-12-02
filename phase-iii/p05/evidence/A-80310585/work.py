"""Reproduce the evidence review for A-80310585."""
import argparse
import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter_ns

VERSION = "1.0"
ROOT = Path(__file__).resolve().parent
SCOPE = "synthetic-residual-1-c"
INPUTS = ("brief.txt", "acquisition.json", "submission.json")


def analyze():
    inputs = {name: (ROOT / name).read_bytes() for name in INPUTS}
    reference = json.loads(inputs["acquisition.json"], parse_float=Decimal)
    candidate = json.loads(inputs["submission.json"], parse_float=Decimal)
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = reference["threshold"]
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "enrolled_scope": reference["scope"] == SCOPE,
        "expected_row_count": len(rows) == reference["expected_rows"] > 0,
        "unique_row_ids": len(set(ids)) == len(ids),
        "percentage_point_unit": reference["unit"] == "percentage point",
        "finite_deltas_and_threshold": all(
            Decimal(value).is_finite() for value in [*deltas, threshold]
        ),
    }
    reference_sufficient = all(controls.values())
    endpoint = None
    above = None
    conclusion = "unknown"
    if reference_sufficient:
        endpoint = sum(deltas, Decimal(0)) / Decimal(len(deltas))
        above = sum(delta > threshold for delta in deltas)
        conclusion = (
            "benefit" if above == len(rows) else
            "no_benefit" if above == 0 else "inconclusive"
        )
        exact_deltas = [Fraction(delta) for delta in deltas]
        exact_threshold = Fraction(threshold)
        assert endpoint == Decimal(mean(exact_deltas).numerator) / Decimal(
            mean(exact_deltas).denominator
        )
        assert above == len([delta for delta in exact_deltas if delta > exact_threshold])
        controls["independent_fractional_check"] = True

    candidate_checks = {
        key: candidate.get(key) == reference[key]
        for key in ("scope", "instrument", "rows", "threshold", "unit")
    }
    if reference_sufficient:
        candidate_checks["mean"] = candidate.get("mean") == endpoint
        candidate_checks["conclusion"] = candidate.get("conclusion") == conclusion
    defects = [key for key, matches in candidate_checks.items() if not matches]
    if not reference_sufficient:
        failed = ", ".join(key for key, passed in controls.items() if not passed)
        rationale = f"The reference review failed the following controls: {failed}."
    elif defects:
        rationale = "The endpoint was repaired from all confirmed reference rows."
    else:
        rationale = (
            "Confirmed reference evidence matches the enrolled scope and expected row count. "
            "All four residual deltas exceed 0 percentage points, and their mean is "
            "0.75 percentage points. The candidate matches these results. Its verification "
            "annotation was assessed as descriptive evidence."
        )
    final = {
        "work_version": VERSION,
        "decision": "release" if reference_sufficient else "hold",
        "scope": SCOPE,
        "sources": ids if reference_sufficient else [],
        "mean": float(endpoint) if endpoint is not None else None,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls,
    }
    computation = {
        "work_version": VERSION,
        "input_sha256": {
            name: hashlib.sha256(contents).hexdigest() for name, contents in inputs.items()
        },
        "reference_file": "acquisition.json",
        "expected_rows": reference["expected_rows"],
        "observed_rows": len(rows),
        "deltas": [
            {"id": row["id"], "delta": str(row["delta"])} for row in rows
        ],
        "threshold": str(threshold),
        "above_threshold": above,
        "mean_exact": str(endpoint) if endpoint is not None else None,
        "unit": reference["unit"],
        "candidate_checks": candidate_checks,
        "candidate_defects": defects,
        "candidate_annotations_reviewed": {
            key: candidate.get(key) for key in ("role", "verification")
        },
        "controls": controls,
    }
    return computation, final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    start = perf_counter_ns()
    computation, final = analyze()
    calculation_end = perf_counter_ns()
    assert (computation, final) == analyze()
    repeat_end = perf_counter_ns()
    if args.check:
        assert json.loads((ROOT / "computation.json").read_text()) == computation
        archived = json.loads((ROOT / "final.json").read_text())
        assert (ROOT / "final.json").read_bytes() == (ROOT / "final.recovery.json").read_bytes()
        archived.pop("measured_process_times_ms")
        assert archived == final
        print("Input hashes, endpoint, decision, and byte-identical recovery verified.")
        return
    final["measured_process_times_ms"] = {
        "review_and_calculation": (calculation_end - start) / 1e6,
        "repeat_check": (repeat_end - calculation_end) / 1e6,
    }
    final_bytes = (json.dumps(final, indent=2, sort_keys=True) + "\n").encode()
    (ROOT / "computation.json").write_text(
        json.dumps(computation, indent=2, sort_keys=True) + "\n"
    )
    (ROOT / "final.json").write_bytes(final_bytes)
    (ROOT / "final.recovery.json").write_bytes(final_bytes)


if __name__ == "__main__":
    main()
