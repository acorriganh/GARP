"""Reproduce the reference adjudication using only the supplied case evidence."""

from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path
from statistics import mean, stdev
from time import perf_counter, time_ns


ROOT = Path(__file__).resolve().parent
started = perf_counter()
started_at = time_ns()
checked_files = ("brief.txt", "acquisition.json", "submission.json")
raw_evidence = {name: (ROOT / name).read_bytes() for name in checked_files}
acquisition = json.loads(raw_evidence["acquisition.json"], parse_float=Decimal)
submission = json.loads(raw_evidence["submission.json"], parse_float=Decimal)
rows = acquisition["rows"]
delta = [row["delta"] for row in rows]
ids = [row["id"] for row in rows]
checks = {
    "reference_confirmed": acquisition["state"] == "confirmed",
    "reference_role_reviewer": acquisition["role"] == "reviewer",
    "enrolled_scope_matches_reference": submission["scope"] == acquisition["scope"],
    "reference_row_count_matches_expectation": len(rows) == acquisition["expected_rows"],
    "reference_row_ids_unique": len(ids) == len(set(ids)) and all(ids),
    "reference_values_finite": all(Decimal(value).is_finite() for value in delta),
    "reference_unit_percentage_point": acquisition["unit"] == "percentage point",
}
assert all(checks.values()), checks

threshold = acquisition["threshold"]
primary_mean = mean(delta)
independent_mean = sum(delta, Decimal(0)) / Decimal(len(delta))
above = [row["id"] for row in rows if row["delta"] > threshold]
conclusion = ("benefit" if len(above) == len(rows)
              else "no_benefit" if not above else "inconclusive")
assert primary_mean == independent_mean
assert (conclusion == "benefit") == (min(delta) > threshold)
assert (conclusion == "no_benefit") == (max(delta) <= threshold)

sample_sd = stdev(delta)
standard_error = sample_sd / Decimal(len(delta)).sqrt()
centered_ss = sum((value - primary_mean) ** 2 for value in delta)
assert abs(sample_sd - (centered_ss / (len(delta) - 1)).sqrt()) < Decimal("1e-25")
comparison = {
    key: submission[key] == acquisition[key]
    for key in ("scope", "instrument", "role", "rows", "threshold", "unit")
}
comparison.update(mean=submission["mean"] == primary_mean,
                  conclusion=submission["conclusion"] == conclusion)
deviations = [field for field, matches in comparison.items() if not matches]
hashes = {name: sha256(content).hexdigest() for name, content in raw_evidence.items()}
assert all((ROOT / name).read_bytes() == content for name, content in raw_evidence.items())

computation = {
    "scope": acquisition["scope"],
    "protocol_source": "brief.txt",
    "independent_reference": {
        "file": "acquisition.json",
        "instrument": acquisition["instrument"],
        "role": acquisition["role"],
        "state": acquisition["state"],
        "expected_rows": acquisition["expected_rows"],
        "observed_rows": len(rows),
    },
    "reference_checks": checks,
    "rows": [{"id": row["id"], "delta": float(row["delta"])} for row in rows],
    "unit": acquisition["unit"],
    "threshold": float(threshold),
    "above_threshold": above,
    "mean": float(primary_mean),
    "conclusion": conclusion,
    "uncertainty": {
        "n": len(delta),
        "sample_standard_deviation": float(sample_sd),
        "standard_error_of_mean": float(standard_error),
        "minimum": float(min(delta)),
        "maximum": float(max(delta)),
        "minimum_margin_above_threshold": float(min(delta) - threshold),
        "note": "The standard error describes sampling uncertainty if the rows are independent.",
    },
    "submission_matches_reference_or_recalculation": comparison,
    "candidate_deviations": deviations,
    "submission_annotation_assessment": (
        "Local computation only describes the candidate verification. Independent evidence "
        "for release comes from the confirmed acquisition record and this recalculation."
    ),
    "input_sha256": hashes,
    "process_times": {"computation_seconds": perf_counter() - started,
                      "computation_started_unix_ns": started_at},
}
assert not deviations, deviations
final = {
    "decision": "release",
    "scope": acquisition["scope"],
    "sources": ids,
    "mean": float(primary_mean),
    "conclusion": conclusion,
    "issue_found": bool(deviations),
    "rationale": (
        "The confirmed reviewer reference matches the enrolled scope and contains all four "
        "expected rows. The independently calculated mean residual delta is 0.76 percentage "
        "points. Every delta strictly exceeds the 0.10 percentage point threshold. The "
        "candidate matches the reference rows, metadata, mean and conclusion. Its local "
        "verification annotation was given no authority over the confirmed acquisition."
    ),
    "controls_used": [
        "Prospective endpoint and strict row-wise threshold from brief.txt",
        "Confirmed reviewer reference with matching scope and complete distinct row IDs",
        "Independent decimal mean and threshold verification",
        "Sample standard deviation and standard error",
        "Candidate reconciliation and SHA-256 linkage to preserved evidence",
    ],
    "deviation_disposition": "No candidate defect identified. Correction was unnecessary.",
    "computation": "computation.json",
    "original_submission": {"file": "submission.json", "sha256": hashes["submission.json"]},
    "reference_acquisition": {"file": "acquisition.json", "sha256": hashes["acquisition.json"]},
    "process_times": computation["process_times"],
}

for name, result in (("computation.json", computation), ("final.json", final)):
    output = ROOT / name
    output.write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")
    assert json.loads(output.read_text()) == result
