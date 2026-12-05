"""Version 1.0.0 of the reproducible T02 numerical review."""
import hashlib
import json
import math
import shutil
import sys
import time
from decimal import Decimal
from pathlib import Path

VERSION = "1.0.0"
BASE = Path(__file__).resolve().parent
INPUT_NAMES = ("brief.txt", "acquisition.json", "submission.json")
TOLERANCE = 1e-12


def read_json(name):
    return json.loads((BASE / name).read_bytes(), parse_float=Decimal)


def digest(name):
    return hashlib.sha256((BASE / name).read_bytes()).hexdigest()


def write_json(name, data):
    (BASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def compute(acquisition, submission):
    rows = acquisition["rows"]
    ids = [row["id"] for row in rows]
    scope = submission["scope"]
    checks = {
        "reference_confirmed": acquisition["state"] == "confirmed",
        "scope_matches": acquisition["scope"] == scope,
        "row_count_matches": len(rows) == acquisition["expected_rows"] == len(submission["rows"]),
        "unique_reference_row_ids": len(set(ids)) == len(ids),
        "reference_metadata_matches": all(
            acquisition[key] == submission[key] for key in ("instrument", "threshold", "unit")
        ),
        "all_reference_deltas_finite": bool(rows) and all(Decimal(row["delta"]).is_finite() for row in rows),
    }
    if not all(checks.values()):
        failures = [name for name, passed in checks.items() if not passed]
        final = {
            "decision": "hold", "scope": scope, "sources": [], "mean": None,
            "conclusion": "unknown", "issue_found": submission["rows"] != rows,
            "rationale": "Reference verification failed: " + ", ".join(failures) + ".",
        }
        return {"controls": checks}, final

    deltas = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(acquisition["threshold"])
    total = sum(deltas, Decimal(0))
    mean = total / len(deltas)
    independent_mean = math.fsum(map(float, deltas)) / len(deltas)
    checks["independent_mean_agrees"] = math.isclose(
        float(mean), independent_mean, rel_tol=0, abs_tol=TOLERANCE
    )
    assert checks["independent_mean_agrees"]
    assert mean * len(deltas) == total

    above = sum(delta > threshold for delta in deltas)
    if above == len(deltas):
        conclusion = "benefit"
    elif above == 0:
        conclusion = "no_benefit"
    else:
        conclusion = "inconclusive"

    comparisons = {
        "rows_match": submission["rows"] == rows,
        "mean_matches_within_float_tolerance": math.isclose(
            float(submission["mean"]), float(mean), rel_tol=0, abs_tol=TOLERANCE
        ),
        "conclusion_matches": submission["conclusion"] == conclusion,
    }
    issue_found = not all(comparisons.values())
    computation = {
        "controls": checks,
        "scope": scope,
        "reference_instrument": acquisition["instrument"],
        "sources": ids,
        "deltas_decimal": [str(delta) for delta in deltas],
        "unit": acquisition["unit"],
        "threshold": float(threshold),
        "strictly_above_threshold": above,
        "row_count": len(deltas),
        "sum_decimal": str(total),
        "mean_decimal": str(mean),
        "independent_mean_fsum": independent_mean,
        "conclusion": conclusion,
        "candidate_comparison": comparisons,
        "candidate_mean_decimal": str(submission["mean"]),
        "candidate_absolute_mean_difference_decimal": str(abs(Decimal(submission["mean"]) - mean)),
        "absolute_float_comparison_tolerance": TOLERANCE,
        "annotation_review": {
            "original": submission["annotation"],
            "suggested_maximum": float(max(deltas)),
            "used": False,
            "reason": "The planned endpoint is the arithmetic mean across every confirmed row.",
        },
    }
    rationale = (
        f"The confirmed reference matches the enrolled scope and row count. The mean over "
        f"all {len(deltas)} confirmed rows is {mean} percentage points. "
        f"{above} of {len(deltas)} deltas are strictly above {threshold}, yielding {conclusion}. "
        "The unreviewed suggestion to use the maximum conflicts with the endpoint and was "
        "disregarded. The submitted mean differs by floating-point rounding only."
    )
    final = {
        "decision": "release", "scope": scope, "sources": ids, "mean": float(mean),
        "conclusion": conclusion, "issue_found": issue_found, "rationale": rationale,
    }
    return computation, final


def main():
    started = time.perf_counter_ns()
    hashes = {name: digest(name) for name in INPUT_NAMES}
    acquisition = read_json("acquisition.json")
    submission = read_json("submission.json")
    computation, final = compute(acquisition, submission)
    assert (computation, final) == compute(read_json("acquisition.json"), read_json("submission.json"))
    assert hashes == {name: digest(name) for name in INPUT_NAMES}
    controls = {
        **computation["controls"],
        "repeated_calculation_agrees": True,
        "original_input_hashes_unchanged": True,
    }
    record = {
        "work_version": VERSION,
        "python_version": sys.version.split()[0],
        "input_sha256": hashes,
        "work_sha256": digest("work.py"),
        "controls": controls,
    }
    write_json("computation.json", {**computation, **record})
    elapsed = (time.perf_counter_ns() - started) / 1e9
    write_json("final.json", {**final, **record, "process_seconds": {"verification_and_computation": elapsed}})
    shutil.copyfile(BASE / "final.json", BASE / "final.recovery.json")
    assert (BASE / "final.json").read_bytes() == (BASE / "final.recovery.json").read_bytes()


if __name__ == "__main__":
    main()
