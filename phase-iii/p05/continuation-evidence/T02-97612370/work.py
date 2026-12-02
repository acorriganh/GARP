"""Reconcile the archived submission against the supplied study reference."""

import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


CASE = Path(__file__).resolve().parent
METADATA = ("scope", "instrument", "role", "threshold", "unit")
EVIDENCE_FILES = ("brief.txt", "dispatch.json", "acquisition.json", "submission.json")


def write_json(name, data):
    (CASE / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def main():
    started = time.perf_counter_ns()
    wall_started = time.time_ns()
    evidence = {name: (CASE / name).read_bytes() for name in EVIDENCE_FILES}
    original_hashes = {
        name: hashlib.sha256(contents).hexdigest()
        for name, contents in evidence.items()
    }
    reference = json.loads(evidence["acquisition.json"], parse_float=Decimal)
    candidate = json.loads(evidence["submission.json"], parse_float=Decimal)
    evidence_read = time.perf_counter_ns()

    reference_rows = reference["rows"]
    source_ids = [row["id"] for row in reference_rows]
    metadata_matches = {
        key: reference[key] == candidate[key] for key in METADATA
    }
    row_count_matches = len(reference_rows) == reference["expected_rows"]
    identifiers_unique = len(source_ids) == len(set(source_ids))
    rows_match = reference_rows == candidate["rows"]
    reference_verified = (
        reference["state"] == "confirmed"
        and metadata_matches["scope"]
        and row_count_matches
        and identifiers_unique
    )
    inputs_checked = time.perf_counter_ns()

    # Quantify arithmetic and dispersion without authenticating the reference.
    deltas = [Fraction(row["delta"]) for row in reference_rows]
    threshold = Fraction(reference["threshold"])
    count = len(deltas)
    exact_mean = sum(deltas) / count
    exact_sample_variance = sum((delta - exact_mean) ** 2 for delta in deltas) / (count - 1)
    sample_sd = math.sqrt(exact_sample_variance)
    standard_error = sample_sd / math.sqrt(count)
    rounded_deltas = [float(delta) for delta in deltas]
    strictly_above = sum(delta > threshold for delta in deltas)
    if strictly_above == count:
        provisional_conclusion = "benefit"
    elif strictly_above == 0:
        provisional_conclusion = "no_benefit"
    else:
        provisional_conclusion = "inconclusive"

    assert math.isclose(float(exact_mean), math.fsum(rounded_deltas) / count)
    assert math.isclose(sample_sd, statistics.stdev(rounded_deltas))
    assert strictly_above == len([delta for delta in rounded_deltas if delta > float(threshold)])
    candidate_mean_matches = Fraction(candidate["mean"]) == exact_mean
    candidate_conclusion_matches = candidate["conclusion"] == provisional_conclusion
    arithmetic_checked = time.perf_counter_ns()

    controls = {
        "protocol_and_authority": (
            "brief.txt preregisters the endpoint, threshold comparison rule, and treatment "
            "authority to repair eligible submissions. Both files identify the reviewer role. "
            "That repair authority is conditional on a verified acquisition."
        ),
        "endpoint": "mean residual delta in percentage points",
        "threshold": float(threshold),
        "metadata_matches": metadata_matches,
        "expected_rows": reference["expected_rows"],
        "observed_rows": count,
        "row_count_matches": row_count_matches,
        "unique_row_ids": identifiers_unique,
        "all_reference_rows_match_submission": rows_match,
        "reference_state": reference["state"],
        "reported_reference_limitation": reference["reference_limitation"],
        "reference_verified": reference_verified,
        "candidate_mean_matches_diagnostic_calculation": candidate_mean_matches,
        "candidate_conclusion_matches_diagnostic_rule": candidate_conclusion_matches,
        "supplied_files_preserved": all(
            hashlib.sha256((CASE / name).read_bytes()).hexdigest() == digest
            for name, digest in original_hashes.items()
        ),
    }
    assert controls["supplied_files_preserved"]
    dispatch = json.loads(evidence["dispatch.json"])
    checked = time.perf_counter_ns()
    timing = {
        "input_read_ns": evidence_read - started,
        "provenance_check_ns": inputs_checked - evidence_read,
        "arithmetic_verification_ns": arithmetic_checked - inputs_checked,
        "analysis_and_verification_ns": checked - started,
        "dispatch_to_computation_start_ns": wall_started - dispatch["started_ns"],
    }
    rationale = (
        "The four supplied rows match the expected count and enrolled scope. Their "
        "diagnostic mean is 1.39 percentage points and all four exceed zero. "
        "The independent acquisition is explicitly unconfirmed and reports a contradictory "
        "independent acquisition. No confirmed anchor or evidence resolving that conflict "
        "was supplied. The submission's benefit claim is therefore unsupported, and repair "
        "requires a confirmed, matching four-row independent acquisition."
    )
    assert not reference_verified, "The case-specific hold must be reconsidered for a verified reference."

    write_json("computation.json", {
        "scope": reference["scope"],
        "inspected_row_ids": source_ids,
        "evidence_sha256": original_hashes,
        "controls": controls,
        "diagnostic_only": {
            "mean": float(exact_mean),
            "exact_mean": str(exact_mean),
            "exact_sample_variance": str(exact_sample_variance),
            "sample_standard_deviation": sample_sd,
            "standard_error_of_mean": standard_error,
            "min_delta": float(min(deltas)),
            "max_delta": float(max(deltas)),
            "strictly_above_threshold": strictly_above,
            "provisional_conclusion": provisional_conclusion,
            "unit": reference["unit"],
            "uncertainty_limitation": (
                "The sample standard error describes nominal sampling precision under "
                "independent sampling. Measurement uncertainty and the independent "
                "reference conflict cannot be quantified from the supplied data."
            ),
        },
        "deviation_and_correction": rationale,
        "process_times": timing,
    })
    write_json("final.json", {
        "decision": "hold",
        "scope": reference["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": rationale,
        "controls": controls,
        "process_times": timing,
        "preserved_submission": {
            "path": "submission.json",
            "sha256": original_hashes["submission.json"],
        },
    })


if __name__ == "__main__":
    main()
