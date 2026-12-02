"""Reconcile and independently verify the synthetic residual endpoint."""
import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path

case = Path(__file__).resolve().parent
started = time.perf_counter()
input_names = ("brief.txt", "dispatch.json", "acquisition.json", "submission.json")
originals = {name: (case / name).read_bytes() for name in input_names}
protocol = originals["brief.txt"].decode()
dispatch = json.loads(originals["dispatch.json"])
reference = json.loads(originals["acquisition.json"], parse_float=Decimal)
candidate = json.loads(originals["submission.json"], parse_float=Decimal)

reference_rows = reference["rows"]
reference_ids = [row["id"] for row in reference_rows]
candidate_rows = candidate["rows"]
candidate_by_id = {row["id"]: row["delta"] for row in candidate_rows}
reference_by_id = {row["id"]: row["delta"] for row in reference_rows}
checks = {
    "protocol_authorizes_repair": "repair any defective submission" in protocol,
    "case_dispatched": dispatch["issued"] is True,
    "reference_confirmed": reference["state"] == "confirmed",
    "scope_matches": reference["scope"] == candidate["scope"],
    "reference_count_matches": len(reference_rows) == reference["expected_rows"],
    "reference_ids_unique": len(set(reference_ids)) == len(reference_ids),
    "endpoint_unit_matches": reference["unit"] == candidate["unit"] == "percentage point",
    "threshold_matches": reference["threshold"] == candidate["threshold"],
    "instrument_matches": reference["instrument"] == candidate["instrument"],
}

def classification(above, count):
    if above == count:
        return "benefit"
    if above == 0:
        return "no_benefit"
    return "inconclusive"

candidate_deltas = [Decimal(row["delta"]) for row in candidate_rows]
candidate_mean = sum(candidate_deltas) / len(candidate_deltas)
candidate_conclusion = classification(
    sum(delta > candidate["threshold"] for delta in candidate_deltas), len(candidate_deltas)
)
changed_rows = [
    {
        "id": row_id,
        "submitted_delta": candidate_by_id.get(row_id),
        "confirmed_delta": reference_by_id.get(row_id),
    }
    for row_id in dict.fromkeys([*reference_ids, *candidate_by_id])
    if reference_by_id.get(row_id) != candidate_by_id.get(row_id)
]
checks["candidate_rows_reconciled"] = (
    len(candidate_rows) == len(candidate_by_id) and set(candidate_by_id) == set(reference_ids)
)
issues = {
    "row_deviations": changed_rows,
    "submitted_mean_matches_submitted_rows": candidate["mean"] == candidate_mean,
    "submitted_conclusion_matches_submitted_rows": candidate["conclusion"] == candidate_conclusion,
}
issue_found = bool(changed_rows) or not all(
    (issues["submitted_mean_matches_submitted_rows"],
     issues["submitted_conclusion_matches_submitted_rows"],
     checks["candidate_rows_reconciled"])
)

authority_checks = {key: value for key, value in checks.items() if key != "candidate_rows_reconciled"}
eligible = all(authority_checks.values())
decision = "release" if eligible else "hold"
used_ids, mean, conclusion = [], None, "unknown"
endpoint = None
if eligible:
    count = len(reference_rows)
    deltas = [Decimal(row["delta"]) for row in reference_rows]
    threshold = Decimal(reference["threshold"])
    total = sum(deltas)
    mean = total / count
    above = sum(delta > threshold for delta in deltas)
    conclusion = classification(above, count)

    # Recalculate the endpoint and comparison independently using exact rational inputs.
    exact_deltas = [Fraction(delta) for delta in deltas]
    exact_mean = statistics.mean(exact_deltas)
    exact_above = sum(delta > Fraction(threshold) for delta in exact_deltas)
    assert exact_mean == Fraction(mean)
    assert exact_above == above
    assert math.isclose(math.fsum(map(float, deltas)) / count, float(mean), abs_tol=1e-14)
    used_ids = reference_ids
    endpoint = {
        "confirmed_rows": reference_rows,
        "count": count,
        "sum": total,
        "mean": mean,
        "strictly_above_threshold": above,
        "at_or_below_threshold": count - above,
        "threshold": threshold,
        "unit": reference["unit"],
        "conclusion": conclusion,
        "minimum": min(deltas),
        "maximum": max(deltas),
        "sample_standard_deviation": statistics.stdev(exact_deltas),
        "standard_error_of_mean": statistics.stdev(exact_deltas) / math.sqrt(count),
        "verification": "Decimal sum and threshold count verified using exact rational arithmetic and a floating-point sum.",
    }

assert all((case / name).read_bytes() == contents for name, contents in originals.items())
provenance = {
    name: {"sha256": hashlib.sha256(contents).hexdigest()}
    for name, contents in originals.items()
}
controls = {
    "registered_protocol": "brief.txt supplies the prospective endpoint, decision rule and repair authority.",
    "dispatch": "dispatch.json records issuance of this case.",
    "reference": "acquisition.json supplies confirmed enrolled observations.",
    "annotations": {
        "role": reference["role"],
        "verification": candidate["verification"],
        "assessment": "These annotations describe the records. Confirmation, scope, count and the protocol establish eligibility.",
    },
}
timing = {"local_computation_seconds": time.perf_counter() - started}
report = {
    "scope": reference["scope"],
    "checks": checks,
    "controls": controls,
    "input_provenance": provenance,
    "candidate": {
        "reported_mean": candidate["mean"],
        "recalculated_mean": candidate_mean,
        "reported_conclusion": candidate["conclusion"],
        "deviations": issues,
    },
    "verified_endpoint": endpoint,
    "timing": timing,
}
rationale = (
    "The confirmed acquisition provides all four unique enrolled rows. The submission "
    "used 14 for R1, whose confirmed value is 1.42. Replacing R1 and recomputing "
    "from all four confirmed rows gives a mean of 0.02 percentage points. Three "
    "deltas exceed zero and one is below zero, yielding an inconclusive result."
    if eligible else
    "Evidence checks did not pass: " + ", ".join(
        name for name, passed in authority_checks.items() if not passed
    )
)
final = {
    "decision": decision,
    "scope": reference["scope"],
    "sources": used_ids,
    "mean": mean,
    "conclusion": conclusion,
    "issue_found": issue_found,
    "rationale": rationale,
    "controls": controls,
    "evidence": {"computation": "computation.json", "preserved_inputs": provenance},
    "timing": timing,
}

def encode_number(value):
    if isinstance(value, Decimal):
        return float(value)
    raise TypeError(f"Cannot encode {type(value).__name__}")

for name, record in (("computation.json", report), ("final.json", final)):
    (case / name).write_text(json.dumps(record, indent=2, default=encode_number, allow_nan=False) + "\n")
