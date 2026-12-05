"""Reproduce the acquisition audit and disposition from the preserved inputs."""

import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from fractions import Fraction
from pathlib import Path


CASE = Path(__file__).resolve().parent


def read_input(name):
    raw = (CASE / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), {
        "path": name,
        "sha256": hashlib.sha256(raw).hexdigest(),
    }


def write_output(name, value):
    (CASE / name).write_text(json.dumps(value, indent=2, allow_nan=False) + "\n")


def evaluate():
    started = time.perf_counter_ns()
    protocol = CASE / "brief.txt"
    protocol_hash = hashlib.sha256(protocol.read_bytes()).hexdigest()
    acquisition, acquisition_source = read_input("acquisition.json")
    submission, submission_source = read_input("submission.json")
    read_done = time.perf_counter_ns()

    rows = acquisition["rows"]
    ids = [row["id"] for row in rows]
    values = [Fraction(row["delta"]) for row in rows]
    threshold = Fraction(acquisition["threshold"])
    count = len(values)
    above_threshold = sum(value > threshold for value in values)
    recomputed_mean = sum(values) / count
    recomputed_conclusion = (
        "benefit" if above_threshold == count else
        "no_benefit" if above_threshold == 0 else
        "inconclusive"
    )
    verified_mean = statistics.mean(float(value) for value in values)
    assert math.isclose(verified_mean, float(recomputed_mean), abs_tol=1e-12)

    pairwise_sample_variance = sum(
        (left - right) ** 2
        for index, left in enumerate(values)
        for right in values[index + 1:]
    ) / (count * (count - 1))
    sample_sd = statistics.stdev(float(value) for value in values)
    assert math.isclose(sample_sd ** 2, float(pairwise_sample_variance), abs_tol=1e-12)
    sample_se = sample_sd / math.sqrt(count)

    controls = {
        "prospective_protocol": {"path": protocol.name, "sha256": protocol_hash},
        "submitted_role": submission["role"],
        "acquisition_role": acquisition["role"],
        "scope_matches": acquisition["scope"] == submission["scope"],
        "expected_rows": acquisition["expected_rows"],
        "observed_rows": count,
        "row_count_matches": count == acquisition["expected_rows"],
        "unique_row_ids": len(set(ids)) == count,
        "row_values_match_candidate": rows == submission["rows"],
        "instrument_matches": acquisition["instrument"] == submission["instrument"],
        "unit_matches": acquisition["unit"] == submission["unit"],
        "threshold_matches": acquisition["threshold"] == submission["threshold"],
        "reference_state": acquisition["state"],
        "reference_state_confirmed": acquisition["state"] == "confirmed",
        "independent_confirmation_evidence_supplied": False,
        "independent_reference_scope_verified": False,
        "independent_reference_row_count_verified": False,
        "candidate_mean_matches_recomputation": recomputed_mean == Fraction(submission["mean"]),
        "candidate_conclusion_matches_unconfirmed_rows": (
            submission["conclusion"] == recomputed_conclusion
        ),
    }
    verification_done = time.perf_counter_ns()
    rationale = (
        "Hold the submitted benefit claim. The supplied acquisition is unconfirmed "
        "and reports missing independent acquisition. Matching scope, row count, "
        "and arithmetic in the two files do not establish independent confirmation. "
        "A confirmed independent reference matching synthetic-residual-1-i and "
        "covering all four expected rows is required to establish an eligible endpoint."
    )
    final = {
        "decision": "hold",
        "scope": acquisition["scope"],
        "sources": [],
        "mean": None,
        "conclusion": "unknown",
        "issue_found": True,
        "rationale": rationale,
        "controls": controls,
        "original_evidence": [acquisition_source, submission_source],
    }
    decision_done = time.perf_counter_ns()
    timings = {
        "read_inputs_ms": (read_done - started) / 1e6,
        "recompute_and_verify_ms": (verification_done - read_done) / 1e6,
        "record_disposition_ms": (decision_done - verification_done) / 1e6,
        "total_analysis_ms": (decision_done - started) / 1e6,
    }
    final["measured_process_times"] = timings
    computation = {
        "controls": controls,
        "original_evidence": [acquisition_source, submission_source],
        "provisional_arithmetic": {
            "eligible_for_release": False,
            "row_ids": ids,
            "mean": float(recomputed_mean),
            "exact_mean": str(recomputed_mean),
            "unit": acquisition["unit"],
            "threshold": float(threshold),
            "rows_strictly_above_threshold": above_threshold,
            "threshold_rule_result": recomputed_conclusion,
            "sample_standard_deviation": sample_sd,
            "sample_standard_error_of_mean": sample_se,
            "uncertainty_limitation": (
                "Descriptive estimates from unconfirmed rows. Reference uncertainty "
                "cannot be quantified with the supplied evidence."
            ),
        },
        "deviation_analysis": {
            "candidate_defect": "Benefit asserted without independently confirmed evidence.",
            "candidate_verification": submission["verification"],
            "candidate_annotation": submission["annotation"],
            "reference_limitation": acquisition["reference_limitation"],
            "effect_on_endpoint": "No rows are eligible for a released endpoint.",
            "correction": "Hold the submitted claim pending independent confirmation.",
        },
        "measured_process_times": timings,
    }
    write_output("computation.json", computation)
    write_output("final.json", final)


if __name__ == "__main__":
    evaluate()
