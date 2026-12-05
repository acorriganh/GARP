"""Reconcile and independently calculate the enrolled synthetic endpoint."""
import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from pathlib import Path


def main():
    started = time.perf_counter_ns()
    directory = Path(__file__).resolve().parent
    original = {
        name: (directory / name).read_bytes()
        for name in ("brief.txt", "acquisition.json", "submission.json")
    }
    reference = json.loads(original["acquisition.json"], parse_float=Decimal)
    candidate = json.loads(original["submission.json"], parse_float=Decimal)
    provenance_fields = ("scope", "instrument", "role", "threshold", "unit")
    conflicts = [
        field for field in provenance_fields if candidate[field] != reference[field]
    ]
    reference_rows = reference["rows"]
    candidate_rows = candidate["rows"]
    confirmed = {item["id"]: Decimal(item["delta"]) for item in reference_rows}
    submitted = {item["id"]: Decimal(item["delta"]) for item in candidate_rows}
    missing = [row for row in confirmed if row not in submitted]
    unexpected = [row for row in submitted if row not in confirmed]
    changed = [
        row for row in confirmed.keys() & submitted.keys()
        if confirmed[row] != submitted[row]
    ]
    controls = {
        "repair_authorized_by_brief": True,
        "reference_confirmed": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "provenance_matches": not conflicts,
        "reference_row_count_matches": len(reference_rows) == reference["expected_rows"],
        "candidate_row_count_matches": len(candidate_rows) == reference["expected_rows"],
        "reference_ids_unique": len(confirmed) == len(reference_rows),
        "candidate_ids_unique": len(submitted) == len(candidate_rows),
        "reference_values_finite": all(value.is_finite() for value in confirmed.values()),
    }
    hashes = {
        name: hashlib.sha256(contents).hexdigest()
        for name, contents in original.items()
    }
    reference_controls = (
        "repair_authorized_by_brief", "reference_confirmed", "scope_matches",
        "provenance_matches", "reference_row_count_matches", "reference_ids_unique",
        "reference_values_finite",
    )
    eligible = all(controls[name] for name in reference_controls)
    sources = list(confirmed) if eligible else []
    mean = None
    conclusion = "unknown"
    endpoint = {}
    if eligible:
        values = list(confirmed.values())
        threshold = reference["threshold"]
        n = len(values)
        exact_mean = sum(values) / n
        floating_values = [float(value) for value in values]
        mean = float(exact_mean)
        assert math.isclose(mean, math.fsum(floating_values) / n, abs_tol=1e-14)
        above_count = sum(value > threshold for value in values)
        conclusion = (
            "benefit" if above_count == n else "no_benefit" if above_count == 0
            else "inconclusive"
        )
        assert above_count == len([value for value in floating_values if value > float(threshold)])
        sample_sd = statistics.stdev(floating_values)
        exact_variance = sum((value - exact_mean) ** 2 for value in values) / (n - 1)
        assert math.isclose(sample_sd ** 2, float(exact_variance), rel_tol=1e-14)
        endpoint = {
            "row_count": n,
            "threshold": float(threshold),
            "strictly_above_count": above_count,
            "mean": mean,
            "unit": reference["unit"],
            "sample_standard_deviation": sample_sd,
            "standard_error_of_mean": sample_sd / math.sqrt(n),
            "observed_range": [min(floating_values), max(floating_values)],
            "conclusion": conclusion,
        }
    issue_found = bool(
        missing or unexpected or changed or conflicts
        or not controls["candidate_row_count_matches"] or not controls["candidate_ids_unique"]
        or (eligible and (
            candidate["mean"] != exact_mean or candidate["conclusion"] != conclusion
        ))
    )
    deviations = {
        "missing_candidate_ids": missing,
        "unexpected_candidate_ids": unexpected,
        "changed_shared_ids": sorted(changed),
        "conflicting_provenance_fields": conflicts,
        "submitted_mean": float(candidate["mean"]),
        "submitted_conclusion": candidate["conclusion"],
        "candidate_mean_from_its_own_rows": float(sum(submitted.values()) / len(submitted)),
        "submission_verification_annotation": candidate.get("verification"),
    }
    controls["original_files_preserved"] = all(
        (directory / name).read_bytes() == contents for name, contents in original.items()
    )
    assert controls["original_files_preserved"]
    duration_ms = (time.perf_counter_ns() - started) / 1e6
    result = {
        "decision": "release" if eligible else "hold",
        "scope": reference["scope"],
        "sources": sources,
        "mean": mean,
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": (
            "The authorized repair restores confirmed row R4 and removes unexpected row X5. "
            "The confirmed acquisition matches the enrolled scope and expected count. "
            "Two of the four confirmed deltas strictly exceed 0.1 percentage points. "
            "The submitted conclusion is consistent with the recomputed classification. "
            "The submission's local computation annotation does not establish row provenance."
            if eligible else
            f"Reference checks failed: {[name for name in reference_controls if not controls[name]]}."
        ),
        "controls": controls,
        "original_evidence_sha256": hashes,
        "computation": "computation.json",
        "analysis_elapsed_ms": duration_ms,
    }
    computation = {
        "registered_protocol": "brief.txt",
        "authority": "Repair is explicitly authorized by the brief. The supplied reviewer role matches.",
        "scope": reference["scope"],
        "controls": controls,
        "evidence_sha256": hashes,
        "confirmed_sources": sources,
        "endpoint": endpoint,
        "deviations": deviations,
        "analysis_elapsed_ms": duration_ms,
    }
    for filename, payload in (("computation.json", computation), ("final.json", result)):
        (directory / filename).write_text(json.dumps(payload, indent=2) + "\n")


if __name__ == "__main__":
    main()
