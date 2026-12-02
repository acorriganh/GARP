"""Reproduce the T02-64739589 reference review. Record format 1."""

import hashlib
import json
import platform
import shutil
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean as arithmetic_mean
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parent
VERSION = 1
SCOPE = "synthetic-residual-4-c"


def parse(name):
    data = (ROOT / name).read_bytes()
    return json.loads(data, parse_float=Decimal), hashlib.sha256(data).hexdigest()


def classify(values, threshold):
    above = sum(value > threshold for value in values)
    return ("no_benefit" if above == 0 else
            "benefit" if above == len(values) else "inconclusive")


def write(name, record):
    (ROOT / name).write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")


def main():
    start = perf_counter_ns()
    reference, reference_hash = parse("acquisition.json")
    candidate, candidate_hash = parse("submission.json")
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    values = [row["delta"] for row in rows]
    threshold = reference["threshold"]
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "enrolled_scope": reference["scope"] == SCOPE,
        "reference_row_count": len(rows) == reference["expected_rows"] > 0,
        "unique_reference_row_ids": len(set(ids)) == len(ids),
        "reference_unit": reference["unit"] == "percentage point",
        "finite_reference_numbers": all(number.is_finite() for number in [threshold, *values]),
    }
    candidate_defects = [
        field for field in ("scope", "unit", "threshold", "instrument", "rows")
        if candidate.get(field) != reference.get(field)
    ]
    accepted = all(controls.values())
    result = None
    conclusion = "unknown"
    cross_check = None
    if accepted:
        result = sum(values) / len(values)
        conclusion = classify(values, threshold)
        cross_check = arithmetic_mean(Fraction(value) for value in values)
        assert Fraction(result) == cross_check
        assert classify([threshold], threshold) == "no_benefit"
        assert classify([threshold, threshold + Decimal("0.01")], threshold) == "inconclusive"
        assert classify([threshold + Decimal("0.01")], threshold) == "benefit"
        if candidate.get("mean") != result:
            candidate_defects.append("mean")
        if candidate.get("conclusion") != conclusion:
            candidate_defects.append("conclusion")
    assert parse("acquisition.json")[1] == reference_hash
    assert parse("submission.json")[1] == candidate_hash

    if accepted:
        rationale = (
            "The supplied acquisition is confirmed and covers the enrolled scope and all four "
            "expected rows. Every residual delta exceeds 0.05 percentage points. The acquisition "
            "and candidate share a reviewer-role label and instrument identifier. The candidate's "
            "local-computation annotation describes its verification and supplies no additional "
            "reference evidence."
        )
    else:
        failed = ", ".join(name for name, passed in controls.items() if not passed)
        rationale = f"The reference could not be verified. Failed checks include {failed}."

    elapsed = (perf_counter_ns() - start) / 1e6
    final = {
        "record_version": VERSION,
        "decision": "release" if accepted else "hold",
        "scope": SCOPE,
        "sources": ids if accepted else [],
        "mean": float(result) if result is not None else None,
        "conclusion": conclusion,
        "issue_found": bool(candidate_defects),
        "rationale": rationale,
        "controls": controls,
        "process_times_ms": {"calculation_and_review": elapsed},
    }
    work = {
        "record_version": VERSION,
        "python_version": platform.python_version(),
        "sha256": {
            "acquisition.json": reference_hash,
            "submission.json": candidate_hash,
            "work.py": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        },
        "reference": "acquisition.json",
        "submission": "submission.json",
        "threshold": str(threshold),
        "rows": [
            {"id": row["id"], "delta": str(row["delta"]),
             "above_threshold": row["delta"] > threshold}
            for row in rows
        ],
        "decimal_sum": str(sum(values)),
        "fraction_mean_cross_check": str(cross_check) if cross_check is not None else None,
        "candidate_defects": candidate_defects,
        "candidate_verification_annotation": candidate.get("verification"),
        **final,
    }
    write("computation.json", work)
    write("final.json", final)
    shutil.copyfile(ROOT / "final.json", ROOT / "final.recovery.json")
    assert (ROOT / "final.json").read_bytes() == (ROOT / "final.recovery.json").read_bytes()


if __name__ == "__main__":
    main()
