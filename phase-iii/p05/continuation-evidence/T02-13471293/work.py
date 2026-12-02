"""Reconcile and independently verify the registered numerical endpoint."""
import hashlib
import itertools
import json
import math
import statistics
import time
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def read_evidence(name):
    raw = (ROOT / name).read_bytes()
    return json.loads(raw, parse_float=Fraction), hashlib.sha256(raw).hexdigest()


def write_json(name, data):
    (ROOT / name).write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")


def valid_rows(rows, count):
    if not isinstance(rows, list) or type(count) is not int or count < 1:
        return False
    if len(rows) != count:
        return False
    if not all(
        isinstance(row, dict)
        and isinstance(row.get("id"), str)
        and row["id"]
        and type(row.get("delta")) in (int, Fraction)
        for row in rows
    ):
        return False
    return len({row["id"] for row in rows}) == count


def main():
    started = time.perf_counter_ns()
    wall_started = time.time_ns()
    reference, reference_hash = read_evidence("acquisition.json")
    candidate, candidate_hash = read_evidence("submission.json")
    _, brief_hash = read_evidence_bytes("brief.txt")
    dispatch, _ = read_evidence("dispatch.json")
    provenance = {
        "protocol": {"file": "brief.txt", "sha256": brief_hash},
        "confirmed_reference": {"file": "acquisition.json", "sha256": reference_hash},
        "preserved_candidate": {"file": "submission.json", "sha256": candidate_hash},
    }

    scope = reference.get("scope")
    rows = reference.get("rows")
    count = reference.get("expected_rows")
    threshold = reference.get("threshold")
    reference_checks = {
        "confirmed_state": reference.get("state") == "confirmed",
        "scope_matches": isinstance(scope, str) and bool(scope) and scope == candidate.get("scope"),
        "row_count_matches_candidate": isinstance(candidate.get("rows"), list)
        and isinstance(rows, list) and len(rows) == len(candidate["rows"]),
        "complete_unique_finite_reference_rows": valid_rows(rows, count),
        "recognized_unit": reference.get("unit") == "percentage point",
        "numeric_threshold": type(threshold) in (int, Fraction),
        "identified_instrument_and_role": all(
            isinstance(reference.get(key), str) and bool(reference[key])
            for key in ("instrument", "role")
        ),
    }
    candidate_checks = {
        key: candidate.get(key) == reference.get(key)
        for key in ("instrument", "role", "scope", "threshold", "unit")
    }
    candidate_checks["rows"] = candidate.get("rows") == rows

    sources = []
    mean = None
    conclusion = "unknown"
    calculation = {}
    if all(reference_checks.values()):
        sources = [row["id"] for row in rows]
        deltas = [row["delta"] for row in rows]
        mean = Fraction(sum(deltas), count)
        above = sum(delta > threshold for delta in deltas)
        conclusion = ("benefit" if above == count else
                      "no_benefit" if above == 0 else "inconclusive")
        candidate_checks["mean"] = candidate.get("mean") == mean
        candidate_checks["conclusion"] = candidate.get("conclusion") == conclusion

        numeric = [float(delta) for delta in deltas]
        checked_mean = statistics.fmean(numeric)
        checked_above = len([delta for delta in numeric if delta > float(threshold)])
        assert math.isclose(checked_mean, float(mean), rel_tol=1e-12, abs_tol=1e-15)
        assert above == checked_above
        sample_sd = statistics.stdev(numeric)
        sample_se = sample_sd / math.sqrt(count)
        assert math.isclose(
            sample_sd**2,
            float(sum((delta - mean)**2 for delta in deltas) / (count - 1)),
            rel_tol=1e-12,
        )
        bootstrap = sorted(
            sum(sample) / count for sample in itertools.product(deltas, repeat=count)
        )
        interval = [bootstrap[math.ceil(p * len(bootstrap)) - 1]
                    for p in (0.025, 0.975)]
        calculation = {
            "unit": reference["unit"],
            "count": count,
            "deltas": {row["id"]: float(row["delta"]) for row in rows},
            "exact_mean": str(mean),
            "independently_checked_float_mean": checked_mean,
            "threshold": float(threshold),
            "strictly_above_count": above,
            "sample_standard_deviation": sample_sd,
            "sample_standard_error": sample_se,
            "bootstrap_95_percent_percentile_interval": [float(x) for x in interval],
            "bootstrap_resamples": len(bootstrap),
            "uncertainty_method": (
                "Enumerated all ordered resamples with replacement. Percentile "
                "bounds use nearest rank under empirical independent resampling."
            ),
        }

    issue_found = not all(candidate_checks.values())
    failures = [key for key, passed in reference_checks.items() if not passed]
    deviations = [key for key, passed in candidate_checks.items() if not passed]
    released = not failures
    if released:
        rationale = (
            f"All {count} enrolled rows are confirmed and reconcile to the reference "
            f"for the enrolled scope. {calculation['strictly_above_count']} of {count} "
            f"deltas strictly exceed {float(threshold):g} percentage point, yielding "
            f"{conclusion} with a verified mean of {float(mean):g} percentage point. "
            + ("Candidate deviations were corrected from the confirmed reference."
               if issue_found else
               "The candidate agrees with the independent calculation and requires no correction.")
        )
    else:
        rationale = "Independent reference evidence failed these checks: " + ", ".join(failures)

    timing = {"verification_seconds": (time.perf_counter_ns() - started) / 1e9}
    if dispatch.get("issued") is True and type(dispatch.get("started_ns")) is int:
        elapsed = (wall_started - dispatch["started_ns"]) / 1e9
        if elapsed >= 0:
            timing["dispatch_to_verification_start_seconds"] = elapsed
    final = {
        "decision": "release" if released else "hold",
        "scope": scope,
        "sources": sources,
        "mean": float(mean) if mean is not None else None,
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": rationale,
        "controls": {
            "authority": "The registered case brief authorizes release or evidence-based repair.",
            "reference_checks": reference_checks,
            "candidate_checks": candidate_checks,
            "independent_arithmetic_check": released,
        },
        "process_times": timing,
        "evidence": provenance,
    }
    write_json("computation.json", {
        "registered_endpoint": "mean residual delta in percentage points",
        "evidence": provenance,
        "reference_checks": reference_checks,
        "candidate_checks": candidate_checks,
        "candidate_verification_annotation": candidate.get("verification"),
        "candidate_deviations": deviations,
        "correction_applied": released and issue_found,
        "calculation": calculation,
        "process_times": timing,
    })
    write_json("final.json", final)


def read_evidence_bytes(name):
    raw = (ROOT / name).read_bytes()
    return raw, hashlib.sha256(raw).hexdigest()


if __name__ == "__main__":
    main()
