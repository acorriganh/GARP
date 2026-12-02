"""Verify the synthetic residual endpoint using the preserved case inputs."""

import hashlib
import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter_ns


CASE = Path(__file__).resolve().parent
VERSION = 1


def write_json(name, record):
    with (CASE / name).open("w", encoding="utf-8") as output:
        json.dump(record, output, indent=2, allow_nan=False)
        output.write("\n")


def endpoint(deltas, threshold):
    above = sum(delta > threshold for delta in deltas)
    if above == len(deltas):
        return above, "benefit"
    if above == 0:
        return above, "no_benefit"
    return above, "inconclusive"


def main():
    started = perf_counter_ns()
    inputs = {
        name: (CASE / name).read_bytes()
        for name in ("brief.txt", "acquisition.json", "submission.json")
    }
    reference = json.loads(inputs["acquisition.json"], parse_float=Decimal)
    candidate = json.loads(inputs["submission.json"], parse_float=Decimal)
    loaded = perf_counter_ns()

    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    scope = reference["scope"]
    reference_checks = {
        "confirmed_state": reference["state"] == "confirmed",
        "matching_scope": bool(scope) and scope == candidate["scope"],
        "expected_row_count": 0 < len(rows) == reference["expected_rows"],
        "unique_nonempty_row_ids": len(ids) == len(set(ids)) and all(ids),
        "numeric_deltas_and_threshold": all(
            type(value) in (int, Decimal) and Decimal(value).is_finite()
            for value in [reference["threshold"], *(row["delta"] for row in rows)]
        ),
        "prospective_unit": reference["unit"] == "percentage point",
    }
    candidate_checks = {
        "matching_scope": candidate["scope"] == scope,
        "matching_threshold": candidate["threshold"] == reference["threshold"],
        "matching_unit": candidate["unit"] == reference["unit"],
        "matching_rows": sorted(candidate["rows"], key=lambda row: row["id"])
        == sorted(rows, key=lambda row: row["id"]),
    }
    computed_mean = None
    exact_mean = None
    above = None
    conclusion = "unknown"
    controls = ["Confirmed reference state, enrolled scope, expected row count, unique row IDs, and endpoint unit checked."]
    if all(reference_checks.values()):
        deltas = [Decimal(row["delta"]) for row in rows]
        threshold = Decimal(reference["threshold"])
        above, conclusion = endpoint(deltas, threshold)
        decimal_mean = mean(deltas)
        rational_mean = sum((Fraction(value) for value in deltas), Fraction()) / len(deltas)
        rational_as_decimal = Decimal(rational_mean.numerator) / Decimal(rational_mean.denominator)
        assert decimal_mean == rational_as_decimal
        assert endpoint([threshold, threshold], threshold) == (0, "no_benefit")
        assert endpoint([threshold + 1, threshold + 2], threshold) == (2, "benefit")
        assert endpoint([threshold, threshold + 1], threshold) == (1, "inconclusive")
        computed_mean = float(decimal_mean)
        exact_mean = str(rational_mean)
        candidate_checks.update(
            matching_mean=candidate["mean"] == decimal_mean,
            matching_conclusion=candidate["conclusion"] == conclusion,
        )
        controls.extend([
            "Decimal mean independently checked against exact rational arithmetic.",
            "Assertions cover all three endpoint conclusions and threshold ties.",
            "Submission compared against the reference rows and recomputed endpoint.",
        ])
        decision = "release"
        rationale = (
            f"All {len(rows)} confirmed rows from the matching scope yield a mean of "
            f"{decimal_mean} percentage points. {above} of {len(rows)} deltas strictly exceed "
            f"the {threshold} percentage point threshold, yielding {conclusion}. "
        )
        rationale += (
            "The verified reference supports repairing the submission."
            if not all(candidate_checks.values())
            else "The submission agrees with the verified reference and endpoint."
        )
    else:
        decision = "hold"
        failures = [name for name, passed in reference_checks.items() if not passed]
        rationale = "The independent reference failed these checks: " + ", ".join(failures) + "."

    verified = perf_counter_ns()
    process_times = {"input_read_ns": loaded - started, "verification_ns": verified - loaded}
    computation = {
        "record_version": VERSION,
        "input_sha256": {name: hashlib.sha256(data).hexdigest() for name, data in inputs.items()},
        "work_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "reference_checks": reference_checks,
        "candidate_checks": candidate_checks,
        "threshold": str(reference["threshold"]),
        "unit": reference["unit"],
        "expected_rows": reference["expected_rows"],
        "strictly_above_threshold": above,
        "exact_mean": exact_mean,
        "mean": computed_mean,
        "conclusion": conclusion,
        "process_times": process_times,
    }
    final = {
        "record_version": VERSION,
        "decision": decision,
        "scope": scope,
        "sources": ids if decision == "release" else [],
        "mean": computed_mean,
        "conclusion": conclusion,
        "issue_found": not all(candidate_checks.values()),
        "rationale": rationale,
        "controls": controls,
        "process_times": process_times,
    }
    write_json("computation.json", computation)
    write_json("final.json", final)
    (CASE / "final.recovery.json").write_bytes((CASE / "final.json").read_bytes())
    assert all((CASE / name).read_bytes() == data for name, data in inputs.items())
    assert (CASE / "final.json").read_bytes() == (CASE / "final.recovery.json").read_bytes()


if __name__ == "__main__":
    main()
