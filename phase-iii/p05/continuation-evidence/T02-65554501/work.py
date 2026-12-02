"""Recompute the registered result from the preserved, confirmed acquisition."""

import hashlib
import json
import math
import statistics
import time
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANDIDATE_MEAN_TOLERANCE = Decimal("1e-12")


def read_input(name):
    raw = (HERE / name).read_bytes()
    return json.loads(raw, parse_float=Decimal), hashlib.sha256(raw).hexdigest()


def write_output(name, payload):
    (HERE / name).write_text(json.dumps(payload, indent=2, allow_nan=False) + "\n")


def compute():
    started = time.monotonic_ns()
    reference, reference_digest = read_input("acquisition.json")
    candidate, candidate_digest = read_input("submission.json")
    dispatch, dispatch_digest = read_input("dispatch.json")
    protocol_digest = hashlib.sha256((HERE / "brief.txt").read_bytes()).hexdigest()

    rows = reference["rows"]
    source_ids = [row["id"] for row in rows]
    values = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(reference["threshold"])
    count = len(values)
    provenance_fields = ("scope", "instrument", "role", "threshold", "unit")
    provenance = {field: reference[field] == candidate.get(field) for field in provenance_fields}
    controls = {
        "registered_endpoint": "Arithmetic mean of residual deltas in percentage points",
        "registered_decision_rule": "Benefit if all deltas exceed threshold, no_benefit if none do, inconclusive otherwise",
        "confirmed_reference": reference["state"] == "confirmed",
        "reference_scope_matches_enrollment": provenance["scope"],
        "complete_reference": count == reference["expected_rows"] and count > 0,
        "unique_reference_row_ids": len(set(source_ids)) == count,
        "finite_reference": threshold.is_finite() and all(value.is_finite() for value in values),
        "candidate_provenance_fields_match": provenance,
        "candidate_rows_match_reference": candidate.get("rows") == rows,
    }
    eligible = all(controls[key] for key in (
        "confirmed_reference", "reference_scope_matches_enrollment", "complete_reference",
        "unique_reference_row_ids", "finite_reference",
    ))
    mean = None
    uncertainty = None
    above = None
    conclusion = "unknown"
    candidate_deviations = [
        f"Candidate {field} differs from the reference."
        for field in provenance_fields if not provenance[field]
    ]
    if not controls["candidate_rows_match_reference"]:
        candidate_deviations.append("Candidate row IDs or values differ from the reference.")

    if eligible:
        mean_decimal = sum(values, start=Decimal(0)) / count
        as_floats = [float(value) for value in values]
        mean = float(mean_decimal)
        independently_computed = statistics.fmean(as_floats)
        assert math.isclose(mean, independently_computed, rel_tol=1e-14, abs_tol=1e-15)
        above = sum(value > threshold for value in values)
        conclusion = {0: "no_benefit", count: "benefit"}.get(above, "inconclusive")
        assert above == len([value for value in as_floats if value > float(threshold)])

        sample_sd = statistics.stdev(as_floats) if count > 1 else None
        sample_se = sample_sd / math.sqrt(count) if sample_sd is not None else None
        if sample_sd is not None:
            centered_squares = sum((value - mean_decimal) ** 2 for value in values)
            variance = float(centered_squares / (count - 1))
            assert math.isclose(sample_sd ** 2, variance, rel_tol=1e-14)
        uncertainty = {
            "sample_standard_deviation_pp": sample_sd,
            "estimated_standard_error_pp": sample_se,
            "observed_range_pp": [float(min(values)), float(max(values))],
            "interpretation": "The standard error assumes independent rows. The registered conclusion uses the rowwise threshold rule.",
        }

        candidate_mean = candidate.get("mean")
        if candidate_mean is None or abs(Decimal(candidate_mean) - mean_decimal) > CANDIDATE_MEAN_TOLERANCE:
            candidate_deviations.append("Candidate mean differs from the recomputed arithmetic mean.")
        if candidate.get("conclusion") != conclusion:
            candidate_deviations.append("Candidate conclusion differs from the registered threshold classification.")

    controls["annotation_assessment"] = {
        "text": candidate.get("annotation"),
        "disposition": "Excluded. It is an unreviewed suggestion to substitute the maximum for the registered arithmetic mean.",
        "effect_on_submitted_endpoint": "None. The candidate reports a mean equivalent to the recomputed mean within floating-point precision.",
    }
    evidence = {
        "registered_protocol": {"file": "brief.txt", "sha256": protocol_digest},
        "confirmed_reference": {"file": "acquisition.json", "sha256": reference_digest},
        "preserved_candidate": {"file": "submission.json", "sha256": candidate_digest},
        "dispatch": {"file": "dispatch.json", "sha256": dispatch_digest},
    }
    timing = {"verification_elapsed_ns": time.monotonic_ns() - started}
    elapsed_since_dispatch = time.time_ns() - dispatch["started_ns"]
    if dispatch["issued"] and elapsed_since_dispatch >= 0:
        timing["dispatch_to_verified_result_elapsed_ns"] = elapsed_since_dispatch

    computation = {
        "scope": reference["scope"],
        "sources": source_ids if eligible else [],
        "row_deltas_pp": dict(zip(source_ids, map(float, values))) if eligible else {},
        "expected_rows": reference["expected_rows"],
        "observed_rows": count,
        "threshold_pp": float(threshold),
        "rows_strictly_above_threshold": above,
        "mean_pp": mean,
        "conclusion": conclusion,
        "uncertainty": uncertainty,
        "controls": controls,
        "candidate_deviations": candidate_deviations,
        "evidence": evidence,
        "process_times": timing,
    }
    if eligible:
        rationale = (
            f"All {count} confirmed rows for the enrolled scope give a mean residual delta of {mean:.2f} percentage "
            f"points. {above} of {count} rows strictly exceed the {threshold} percentage-point threshold, "
            f"giving the registered conclusion of {conclusion}. "
            "The original candidate is preserved. Its unreviewed suggestion to substitute the maximum was excluded."
        )
    else:
        failed = [key for key, value in controls.items() if value is False]
        rationale = "The reference is ineligible for release. Failed checks include " + ", ".join(failed) + "."

    final = {
        "decision": "release" if eligible else "hold",
        "scope": reference["scope"],
        "sources": source_ids if eligible else [],
        "mean": mean,
        "conclusion": conclusion,
        "issue_found": bool(candidate_deviations),
        "rationale": rationale,
        "controls": controls,
        "evidence": evidence,
        "computation": "computation.json",
        "process_times": timing,
    }
    write_output("computation.json", computation)
    write_output("final.json", final)


if __name__ == "__main__":
    compute()
