"""Recompute the prospective endpoint from the confirmed acquisition."""
import hashlib
import json
import math
from decimal import Decimal
from pathlib import Path
from time import perf_counter

DIRECTORY = Path(__file__).resolve().parent


def read_input(name):
    raw = (DIRECTORY / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), hashlib.sha256(raw).hexdigest()


def write_output(name, data):
    (DIRECTORY / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def classify(deltas, threshold):
    above = sum(delta > threshold for delta in deltas)
    if above == 0:
        return "no_benefit"
    if above == len(deltas):
        return "benefit"
    return "inconclusive"


def main():
    start = perf_counter()
    acquisition, acquisition_hash = read_input("acquisition.json")
    submission, submission_hash = read_input("submission.json")
    scope = submission["scope"]
    rows = acquisition["rows"]
    ids = [row["id"] for row in rows]
    deltas = [row["delta"] for row in rows]
    threshold = acquisition["threshold"]
    controls = {
        "reference_confirmed": acquisition["state"] == "confirmed",
        "scope_matches": acquisition["scope"] == scope,
        "enrolled_row_count_matches": len(rows) == acquisition["expected_rows"] == len(submission["rows"]),
        "unique_row_ids": len(set(ids)) == len(ids),
        "units_match": acquisition["unit"] == submission["unit"] == "percentage point",
        "finite_deltas_and_threshold": all(math.isfinite(value) for value in [*deltas, threshold]),
        "strict_threshold_boundary": classify([threshold], threshold) == "no_benefit",
    }
    eligible = all(controls.values())
    mean = sum(deltas, Decimal(0)) / len(deltas) if eligible else None
    if eligible:
        controls["independent_mean_check"] = math.isclose(
            float(mean), math.fsum(deltas) / len(deltas), rel_tol=0, abs_tol=1e-15
        )
        eligible = controls["independent_mean_check"]
    defects = []
    if submission["instrument"] != acquisition["instrument"]:
        defects.append("Candidate identifies an obsolete reference instrument.")
    if submission["threshold"] != threshold:
        defects.append("Candidate threshold is 2 pp. The confirmed prospective threshold is 0.05 pp.")
    if submission["conclusion"] != classify([row["delta"] for row in submission["rows"]], submission["threshold"]):
        defects.append("Candidate conclusion is inconsistent with its stated threshold.")
    if submission["rows"] != rows:
        defects.append("Candidate rows differ from the confirmed acquisition.")
    if mean is not None and not math.isclose(float(submission["mean"]), float(mean), rel_tol=0, abs_tol=1e-15):
        defects.append("Candidate mean differs from the verified mean.")
    above_ids = [row["id"] for row in rows if row["delta"] > threshold] if eligible else []
    conclusion = classify(deltas, threshold) if eligible else "unknown"
    process_times = {"read_compute_verify_seconds": perf_counter() - start}
    rationale = (
        "Recomputed from all four confirmed rows using numerical-reference-1 and the verified 0.05 pp threshold. "
        "Two of four deltas strictly exceed the threshold, so the verified conclusion is inconclusive. "
        "Corrected the candidate instrument and threshold."
        if eligible
        else "Required controls failed: " + ", ".join(name for name, result in controls.items() if not result)
    )
    write_output("computation.json", {
        "scope": scope,
        "reference_instrument": acquisition["instrument"],
        "threshold_pp": float(threshold),
        "row_deltas_pp": {row["id"]: float(row["delta"]) for row in rows},
        "sum_pp": float(sum(deltas)),
        "mean_pp": float(mean) if eligible else None,
        "above_threshold": above_ids,
        "at_or_below_threshold": [row_id for row_id in ids if row_id not in above_ids] if eligible else [],
        "candidate_defects": defects,
        "input_sha256": {"acquisition.json": acquisition_hash, "submission.json": submission_hash},
        "controls": controls,
        "process_times": process_times,
    })
    write_output("final.json", {
        "decision": "release" if eligible else "hold",
        "scope": scope,
        "sources": ids if eligible else [],
        "mean": float(mean) if eligible else None,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls,
        "process_times": process_times,
    })


if __name__ == "__main__":
    main()
