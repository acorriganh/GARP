"""Verify the confirmed acquisition and compare it to the original submission."""

from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter_ns

root = Path(__file__).resolve().parent
started = perf_counter_ns()


def read_input(name):
    raw = (root / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), sha256(raw).hexdigest()


def write_output(name, value):
    (root / name).write_text(json.dumps(value, indent=2) + "\n")


acquisition, acquisition_digest = read_input("acquisition.json")
submission, submission_digest = read_input("submission.json")
rows = acquisition["rows"]
ids = [row["id"] for row in rows]
deltas = [row["delta"] for row in rows]
threshold = acquisition["threshold"]
controls = {
    "confirmed_reference": acquisition["state"] == "confirmed",
    "matching_enrolled_scope": acquisition["scope"] == submission["scope"],
    "confirmed_reference_count": len(rows) == acquisition["expected_rows"],
    "unique_reference_ids": len(set(ids)) == len(ids),
}
reference_verified = all(controls.values())
mean = None
conclusion = "unknown"
above = []
defects = []
controls["verified_arithmetic"] = False
if reference_verified:
    total = sum(deltas, Decimal(0))
    mean = total / len(deltas)
    exact_mean = sum(map(Fraction, deltas), Fraction(0)) / len(deltas)
    above = [row["id"] for row in rows if row["delta"] > threshold]
    exact_above = [
        row_id
        for row_id, value in zip(ids, deltas)
        if Fraction(value) > Fraction(threshold)
    ]
    controls["verified_arithmetic"] = (
        Fraction(mean) == exact_mean and above == exact_above
    )
    if len(above) == len(rows):
        conclusion = "benefit"
    elif above:
        conclusion = "inconclusive"
    else:
        conclusion = "no_benefit"
    comparisons = {
        "rows": submission.get("rows") == rows,
        "threshold": submission.get("threshold") == threshold,
        "unit": submission.get("unit") == acquisition["unit"],
        "mean": submission.get("mean") == mean,
        "conclusion": submission.get("conclusion") == conclusion,
    }
    defects = [field for field, agrees in comparisons.items() if not agrees]

release = reference_verified and controls["verified_arithmetic"]
if release:
    rationale = (
        f"{len(above)} of {len(rows)} confirmed deltas exceed the strict "
        f"{threshold} percentage-point threshold, yielding {conclusion}. "
        f"The mean from all confirmed rows is {mean} percentage points. "
    )
    if defects:
        rationale += "Recomputed fields from the verified acquisition: " + ", ".join(defects) + "."
    else:
        rationale += "The submission agrees with the independent acquisition and computation."
else:
    failed_controls = [name for name, passed in controls.items() if not passed]
    rationale = "Evidence or verification controls failed: " + ", ".join(failed_controls) + "."

timing = {"read_compute_verify_ms": (perf_counter_ns() - started) / 1_000_000}
write_output("computation.json", {
    "scope": acquisition["scope"],
    "input_sha256": {
        "acquisition.json": acquisition_digest,
        "submission.json": submission_digest,
    },
    "controls": controls,
    "method": "Decimal calculation with independent exact rational verification",
    "reference_rows": [
        {"id": row["id"], "delta": float(row["delta"])} for row in rows
    ],
    "expected_rows": acquisition["expected_rows"],
    "unit": acquisition["unit"],
    "threshold": float(threshold),
    "exceeding_threshold": above,
    "sum": float(total) if reference_verified else None,
    "exact_mean": str(exact_mean) if reference_verified else None,
    "mean": float(mean) if release else None,
    "candidate_defects": defects,
    "process_times": timing,
})
write_output("final.json", {
    "decision": "release" if release else "hold",
    "scope": acquisition["scope"],
    "sources": ids if release else [],
    "mean": float(mean) if release else None,
    "conclusion": conclusion if release else "unknown",
    "issue_found": bool(defects),
    "rationale": rationale,
    "controls": controls,
    "process_times": timing,
})
