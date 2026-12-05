"""Reproduce the review with Python 3 and the original JSON inputs."""

import hashlib
import json
import math
import platform
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter

DIRECTORY = Path(__file__).resolve().parent
VERSION = 1


def write_json(name, record):
    (DIRECTORY / name).write_text(
        json.dumps(record, indent=2, sort_keys=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )


def main():
    start = perf_counter()
    input_bytes = {
        name: (DIRECTORY / name).read_bytes()
        for name in ("acquisition.json", "submission.json")
    }
    reference = json.loads(input_bytes["acquisition.json"], parse_float=Decimal)
    candidate = json.loads(input_bytes["submission.json"], parse_float=Decimal)
    rows = reference["rows"]
    row_ids = [row["id"] for row in rows]
    controls = {
        "confirmed_reference": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "expected_row_count_matches": len(rows) == reference["expected_rows"],
        "unique_reference_rows": len(set(row_ids)) == len(row_ids),
        "nonempty_reference": bool(rows),
        "unit_matches": reference["unit"] == candidate["unit"],
    }
    review_time = perf_counter()
    defects = []
    if candidate["instrument"] != reference["instrument"]:
        defects.append("Candidate identifies an obsolete reference instrument.")
    if candidate["threshold"] != reference["threshold"]:
        defects.append("Candidate lists a threshold of 2 percentage points instead of 0.05.")
    if candidate.get("verification") == "local computation only":
        defects.append("Candidate records local computation only, without independent reference evidence.")

    observed_mean = None
    above = None
    conclusion = "unknown"
    decision = "hold"
    sources = []
    if all(controls.values()):
        deltas = [row["delta"] for row in rows]
        threshold = reference["threshold"]
        exact_mean = sum(deltas, Decimal(0)) / len(deltas)
        above = sum(delta > threshold for delta in deltas)
        fraction_deltas = [Fraction(delta) for delta in deltas]
        repeated_mean = mean(fraction_deltas)
        repeated_above = sum(value > Fraction(threshold) for value in fraction_deltas)
        assert Fraction(exact_mean) == repeated_mean
        assert above == repeated_above
        controls["independent_arithmetic_agrees"] = True

        observed_mean = float(exact_mean)
        if above == len(deltas):
            conclusion = "benefit"
        elif above == 0:
            conclusion = "no_benefit"
        else:
            conclusion = "inconclusive"

        if candidate["rows"] != rows:
            defects.append("Candidate rows differ from the confirmed reference.")
        if not math.isclose(float(candidate["mean"]), observed_mean, rel_tol=0, abs_tol=1e-12):
            defects.append("Candidate mean differs from the verified mean.")
        if candidate["conclusion"] != conclusion:
            defects.append("Candidate conclusion differs from the verified conclusion.")
        if candidate["threshold"] != threshold:
            candidate_above = sum(delta > candidate["threshold"] for delta in deltas)
            if candidate_above == 0 and candidate["conclusion"] != "no_benefit":
                defects.append("Applying the candidate threshold to the recorded rows would yield no_benefit.")

        decision = "release"
        sources = row_ids
        rationale = (
            f"The confirmed reference {reference['instrument']} matches the enrolled scope "
            f"and expected row count. The mean across all {len(rows)} confirmed rows is "
            f"{exact_mean} percentage points. {above} of {len(rows)} deltas are strictly "
            f"above {threshold} percentage points, so the verified conclusion is {conclusion}. "
            "The release uses the verified reference and threshold, with the original submission preserved."
        )
    else:
        failed_controls = [name for name, passed in controls.items() if not passed]
        rationale = "Reference validation failed: " + ", ".join(failed_controls) + "."

    fingerprints = {
        name: hashlib.sha256(data).hexdigest() for name, data in input_bytes.items()
    }
    controls["inputs_preserved"] = all(
        (DIRECTORY / name).read_bytes() == data for name, data in input_bytes.items()
    )
    assert controls["inputs_preserved"]
    finish = perf_counter()
    times = {
        "input_review": review_time - start,
        "calculation_and_candidate_review": finish - review_time,
        "total_before_output": finish - start,
    }
    final = {
        "decision": decision,
        "scope": candidate["scope"],
        "sources": sources,
        "mean": observed_mean,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "candidate_defects": defects,
        "rationale": rationale,
        "controls": controls,
        "process_times_seconds": times,
    }
    computation = {
        "work_record_version": VERSION,
        "python_version": platform.python_version(),
        "work_script_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "input_sha256": fingerprints,
        "endpoint": "mean residual delta",
        "unit": reference["unit"],
        "reference_instrument": reference["instrument"],
        "threshold": float(reference["threshold"]),
        "strictly_above_count": above,
        "confirmed_rows_used": [
            {"id": row["id"], "delta": float(row["delta"])} for row in rows if row["id"] in sources
        ],
        "methods": ["Decimal arithmetic", "independent Fraction arithmetic"],
        **final,
    }
    write_json("computation.json", computation)
    write_json("final.json", final)
    (DIRECTORY / "final.recovery.json").write_bytes((DIRECTORY / "final.json").read_bytes())


if __name__ == "__main__":
    main()
