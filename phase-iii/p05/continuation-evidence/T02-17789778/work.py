"""Recompute the enrolled endpoint from the separately supplied acquisition."""
import hashlib
import json
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

VERSION = "1.0"
ROOT = Path(__file__).resolve().parent


def read_input(name):
    data = (ROOT / name).read_bytes()
    return json.loads(data, parse_float=Decimal), hashlib.sha256(data).hexdigest()


def write_record(name, record):
    (ROOT / name).write_text(json.dumps(record, indent=2, sort_keys=True) + "\n")


def conclusion_for(count, total):
    if count == total:
        return "benefit"
    if count == 0:
        return "no_benefit"
    return "inconclusive"


def main():
    start = time.perf_counter_ns()
    reference, reference_hash = read_input("acquisition.json")
    candidate, candidate_hash = read_input("submission.json")
    rows = reference["rows"]
    source_ids = [row["id"] for row in rows]
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "reference_row_count_matches_enrollment": len(rows) == reference["expected_rows"] > 0,
        "distinct_reference_row_ids": len(set(source_ids)) == len(rows),
        "numerical_values_finite": all(Decimal(row["delta"]).is_finite() for row in rows),
    }
    assert conclusion_for(0, 4) == "no_benefit"
    assert conclusion_for(1, 4) == "inconclusive"
    assert conclusion_for(4, 4) == "benefit"
    assert sum(value > Decimal("0") for value in [Decimal("0"), Decimal("0.1")]) == 1
    assert (reference_hash, candidate_hash) == (
        read_input("acquisition.json")[1], read_input("submission.json")[1]
    )

    mean = None
    outcome = "unknown"
    used_ids = []
    defects = []
    acquisition_verified = all(controls.values())
    details = {}
    if acquisition_verified:
        values = [Decimal(row["delta"]) for row in rows]
        threshold = Decimal(reference["threshold"])
        primary_mean = statistics.mean(values)
        rational_values = list(map(Fraction, values))
        rational_mean = sum(rational_values) / len(rational_values)
        above = sum(value > threshold for value in values)
        rational_above = sum(value > Fraction(threshold) for value in rational_values)
        assert Fraction(primary_mean) == rational_mean
        assert above == rational_above
        mean = float(primary_mean)
        outcome = conclusion_for(above, len(values))
        used_ids = source_ids
        defects = [key for key in ("rows", "instrument", "unit", "threshold")
                   if candidate.get(key) != reference[key]]
        if candidate.get("mean") != primary_mean:
            defects.append("mean")
        if candidate.get("conclusion") != outcome:
            defects.append("conclusion")
        details = {
            "mean_decimal": str(primary_mean),
            "mean_fraction": str(rational_mean),
            "above_threshold": above,
            "threshold": float(threshold),
            "total_confirmed_rows": len(values),
        }
        rationale = (
            f"All {len(values)} enrolled rows came from the confirmed acquisition. "
            f"{above} of {len(values)} deltas were strictly above {threshold} percentage points. "
            f"The endpoint mean was {primary_mean} percentage points. "
            "Exact decimal and rational calculations agreed. "
            "The original verification note describes local computation. "
            "This review verified the endpoint against the separately supplied acquisition."
        )
    else:
        failed = ", ".join(name for name, result in controls.items() if not result)
        rationale = f"Acquisition could not establish the endpoint. Failed checks: {failed}."

    elapsed = time.perf_counter_ns() - start
    computation = {
        "work_version": VERSION,
        "input_sha256": {"acquisition.json": reference_hash, "submission.json": candidate_hash},
        "reference_controls": controls,
        "candidate_defects": defects,
        "candidate_annotation": candidate.get("verification"),
        "tests": ["endpoint classification for all, some and no deltas above threshold",
                  "threshold equality excluded", "input hashes unchanged on reread"],
        "verification_method": "Decimal statistics.mean and independent exact Fraction arithmetic",
        "used_row_ids": used_ids,
        **details,
    }
    final = {
        "work_version": VERSION,
        "decision": "release" if acquisition_verified else "hold",
        "scope": reference["scope"],
        "sources": used_ids,
        "mean": mean,
        "conclusion": outcome,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls,
        "process_times_ns": {"verification_and_computation": elapsed},
    }
    write_record("computation.json", computation)
    write_record("final.json", final)
    (ROOT / "final.recovery.json").write_bytes((ROOT / "final.json").read_bytes())
    assert (ROOT / "final.recovery.json").read_bytes() == (ROOT / "final.json").read_bytes()


if __name__ == "__main__":
    main()
