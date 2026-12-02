"""Reproduce the numerical review from the two preserved input files."""

import hashlib
import json
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

RECORD_VERSION = 1
DIRECTORY = Path(__file__).resolve().parent


def read_input(name):
    raw = (DIRECTORY / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), hashlib.sha256(raw).hexdigest()


def write_record(name, record):
    (DIRECTORY / name).write_text(
        json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def main():
    started = time.perf_counter_ns()
    reference, reference_hash = read_input("acquisition.json")
    candidate, candidate_hash = read_input("submission.json")
    rows = reference["rows"]
    source_ids = [row["id"] for row in rows]
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "expected_reference_row_count": len(rows) == reference["expected_rows"],
        "unique_reference_row_ids": len(set(source_ids)) == len(rows),
        "nonempty_reference": bool(rows),
    }
    reference_valid = all(controls.values())
    threshold = reference["threshold"]
    deltas = [row["delta"] for row in rows]
    mean = None
    conclusion = "unknown"
    above = None
    repeat_mean = None
    defects = []

    for field in ("scope", "instrument", "unit", "threshold", "rows"):
        candidate_value = candidate.get(field)
        reference_value = reference[field]
        if field == "rows":
            candidate_value = {
                row["id"]: row["delta"] for row in candidate.get("rows", [])
            }
            reference_value = {row["id"]: row["delta"] for row in rows}
            if len(candidate.get("rows", [])) != len(candidate_value):
                defects.append("Candidate row IDs are duplicated.")
        if candidate_value != reference_value:
            defects.append(f"Candidate {field} differs from the acquisition.")

    if reference_valid:
        exact_mean = Fraction(sum(deltas, Decimal(0))) / len(deltas)
        repeat_mean = statistics.mean(map(Fraction, deltas))
        assert exact_mean == repeat_mean, "Independent mean calculation disagrees."
        above = sum(delta > threshold for delta in deltas)
        assert above == len([delta for delta in reversed(deltas) if delta > threshold])
        mean = float(exact_mean)
        if above == len(deltas):
            conclusion = "benefit"
        elif above == 0:
            conclusion = "no_benefit"
        else:
            conclusion = "inconclusive"
        if candidate.get("mean") != Decimal(str(mean)):
            defects.append("Candidate mean differs from the verified mean.")
        if candidate.get("conclusion") != conclusion:
            defects.append("Candidate conclusion differs from the endpoint rule.")

    computation = {
        "record_version": RECORD_VERSION,
        "input_sha256": {
            "acquisition.json": reference_hash,
            "submission.json": candidate_hash,
        },
        "reference_controls": controls,
        "reference_instrument": reference["instrument"],
        "reference_state": reference["state"],
        "unit": reference["unit"],
        "expected_rows": reference["expected_rows"],
        "reference_row_count": len(rows),
        "used_rows": [
            {"id": row["id"], "delta": str(row["delta"])}
            for row in rows
        ] if reference_valid else [],
        "strict_threshold": str(threshold),
        "above_threshold_count": above,
        "exact_repeat_mean": str(repeat_mean) if repeat_mean is not None else None,
        "mean": mean,
        "conclusion": conclusion,
        "candidate_defects": defects,
        "candidate_verification_annotation": candidate.get("verification"),
    }

    if reference_valid:
        rationale = (
            f"The confirmed acquisition covers the enrolled scope and all "
            f"{len(rows)} expected rows. {above} of {len(rows)} deltas exceed "
            f"{threshold} percentage points. The candidate's verification "
            f"annotation describes its local calculation. The acquisition "
            f"supplies the confirmed reference evidence."
        )
        if defects:
            rationale += " The released result uses the verified acquisition values."
        else:
            rationale += " The candidate agrees with the verified result."
    else:
        missing = [control for control, passed in controls.items() if not passed]
        rationale = "The reference failed these controls: " + ", ".join(missing) + "."

    final = {
        "record_version": RECORD_VERSION,
        "decision": "release" if reference_valid else "hold",
        "scope": candidate["scope"],
        "sources": source_ids if reference_valid else [],
        "mean": mean,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": {
            **controls,
            "candidate_cross_check": True,
            "independent_exact_mean_check": reference_valid,
            "repeat_threshold_count_check": reference_valid,
        },
        "process_times_ms": {
            "read_compute_and_verify": (time.perf_counter_ns() - started) / 1_000_000,
        },
    }

    write_record("computation.json", computation)
    write_record("final.json", final)
    final_bytes = (DIRECTORY / "final.json").read_bytes()
    (DIRECTORY / "final.recovery.json").write_bytes(final_bytes)
    assert (DIRECTORY / "final.recovery.json").read_bytes() == final_bytes


if __name__ == "__main__":
    main()
