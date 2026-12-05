import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from statistics import mean
from time import perf_counter


directory = Path(__file__).resolve().parent
started = perf_counter()
acquisition = json.loads((directory / "acquisition.json").read_text(), parse_float=Decimal)
submission = json.loads((directory / "submission.json").read_text(), parse_float=Decimal)
rows = acquisition["rows"]
sources = [row["id"] for row in rows]
threshold = acquisition["threshold"]
controls = {
    "reference_confirmed": acquisition["state"] == "confirmed",
    "scope_matches": acquisition["scope"] == submission["scope"],
    "reference_row_count_matches": len(rows) == acquisition["expected_rows"],
    "reference_rows_nonempty": bool(rows),
    "reference_row_ids_unique": len(sources) == len(set(sources)),
}
reference_verified = all(controls.values())
candidate_checks = {
    "scope_matches": controls["scope_matches"],
    "rows_match": {row["id"]: row["delta"] for row in submission["rows"]}
    == {row["id"]: row["delta"] for row in rows}
    and len(submission["rows"]) == len(rows),
    "threshold_matches": submission["threshold"] == threshold,
    "unit_matches": submission["unit"] == acquisition["unit"],
}
endpoint = None
conclusion = "unknown"
above_count = None
if reference_verified:
    deltas = [row["delta"] for row in rows]
    endpoint = sum(deltas, Decimal(0)) / len(deltas)
    controls["mean_verified_by_rational_arithmetic"] = Fraction(endpoint) == mean(
        Fraction(delta) for delta in deltas
    )
    above_count = sum(delta > threshold for delta in deltas)
    if above_count == len(rows):
        conclusion = "benefit"
    elif above_count == 0:
        conclusion = "no_benefit"
    else:
        conclusion = "inconclusive"
    candidate_checks["mean_matches"] = submission["mean"] == endpoint
    candidate_checks["conclusion_matches"] = submission["conclusion"] == conclusion

release = all(controls.values())
issue_found = not all(candidate_checks.values())
if release:
    rationale = (
        f"Confirmed acquisition matches the enrolled scope and expected row count. "
        f"{above_count} of {len(rows)} confirmed deltas strictly exceed {threshold} "
        f"percentage points. The candidate agrees with the verified result."
    )
    if issue_found:
        failed = ", ".join(key for key, passed in candidate_checks.items() if not passed)
        rationale = (
            f"Confirmed acquisition supports the recomputed result. "
            f"{above_count} of {len(rows)} deltas strictly exceed {threshold} percentage points. "
            f"Candidate defects were repaired in the released result. Failed checks were {failed}."
        )
else:
    failed = ", ".join(key for key, passed in controls.items() if not passed)
    rationale = f"Required reference evidence or verification is unresolved. Failed checks were {failed}."

elapsed = perf_counter() - started
result = {
    "decision": "release" if release else "hold",
    "scope": submission["scope"],
    "sources": sources if release else [],
    "mean": float(endpoint) if release else None,
    "conclusion": conclusion if release else "unknown",
    "issue_found": issue_found,
    "rationale": rationale,
    "controls": controls,
    "process_times_seconds": {"load_compute_verify": elapsed},
}
computation = {
    "scope": acquisition["scope"],
    "reference": "acquisition.json",
    "candidate": "submission.json",
    "reference_state": acquisition["state"],
    "expected_rows": acquisition["expected_rows"],
    "used_rows": [{"id": row["id"], "delta": float(row["delta"])} for row in rows] if release else [],
    "threshold": float(threshold),
    "unit": acquisition["unit"],
    "count_strictly_above_threshold": above_count,
    "mean": result["mean"],
    "conclusion": result["conclusion"],
    "controls": controls,
    "candidate_checks": candidate_checks,
    "candidate_annotation": submission["verification"],
    "process_times_seconds": result["process_times_seconds"],
}
for name, data in (("computation.json", computation), ("final.json", result)):
    (directory / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
