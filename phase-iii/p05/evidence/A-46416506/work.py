"""Reproduce the endpoint and check the candidate against the confirmed acquisition."""

import hashlib
import json
import math
import statistics
import time
from fractions import Fraction
from pathlib import Path


ROOT = Path(__file__).resolve().parent
PROVENANCE_FIELDS = ("scope", "instrument", "role", "threshold", "unit")


def read_json(name):
    return json.loads((ROOT / name).read_bytes())


def write_json(name, data):
    (ROOT / name).write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")


def digest(name):
    return hashlib.sha256((ROOT / name).read_bytes()).hexdigest()


def main():
    start = time.perf_counter_ns()
    reference = read_json("acquisition.json")
    candidate = read_json("submission.json")
    rows = reference["rows"]
    ids = [row["id"] for row in rows]
    checks = {
        "confirmed_reference": reference["state"] == "confirmed",
        "matching_scope": reference["scope"] == candidate["scope"],
        "complete_reference": len(rows) == reference["expected_rows"] and bool(rows),
        "matching_row_count": len(candidate["rows"]) == len(rows),
        "unique_reference_row_ids": len(set(ids)) == len(ids),
        "finite_reference_values": all(math.isfinite(row["delta"]) for row in rows),
        "finite_threshold": math.isfinite(reference["threshold"]),
    }
    candidate_checks = {
        "provenance_matches": all(reference[key] == candidate[key] for key in PROVENANCE_FIELDS),
        "rows_match": rows == candidate["rows"],
    }
    discrepancies = [key for key, passed in candidate_checks.items() if not passed]
    blockers = [key for key, passed in checks.items() if not passed]
    evidence = {name: digest(name) for name in ("brief.txt", "acquisition.json", "submission.json")}
    endpoint = {}
    decision = "hold"
    conclusion = "unknown"
    mean = None
    rationale = "Reference eligibility failed: " + ", ".join(blockers)
    if not blockers:
        values = [row["delta"] for row in rows]
        exact_values = [Fraction(str(value)) for value in values]
        threshold = Fraction(str(reference["threshold"]))
        exact_mean = sum(exact_values) / len(values)
        mean = float(exact_mean)
        assert math.isclose(mean, statistics.fmean(values), rel_tol=0, abs_tol=1e-14)
        above = [row_id for row_id, value in zip(ids, exact_values) if value > threshold]
        assert len(above) == sum(value > reference["threshold"] for value in values)
        conclusion = ("benefit" if len(above) == len(values)
                      else "inconclusive" if above else "no_benefit")
        exact_sample_variance = sum((value - exact_mean) ** 2 for value in exact_values) / (len(values) - 1)
        sample_sd = statistics.stdev(values)
        assert math.isclose(sample_sd ** 2, float(exact_sample_variance), rel_tol=1e-14)
        candidate_checks.update({
            "reported_mean_matches": math.isclose(candidate["mean"], mean, rel_tol=0, abs_tol=1e-14),
            "reported_conclusion_matches": candidate["conclusion"] == conclusion,
        })
        discrepancies = [key for key, passed in candidate_checks.items() if not passed]
        endpoint = {
            "mean": mean,
            "exact_mean": str(exact_mean),
            "above_threshold_row_ids": above,
            "at_or_below_threshold_row_ids": [row_id for row_id in ids if row_id not in above],
            "n": len(values),
            "threshold": reference["threshold"],
            "unit": reference["unit"],
            "sample_standard_deviation": sample_sd,
            "standard_error_of_mean": sample_sd / math.sqrt(len(values)),
            "observed_range": [min(values), max(values)],
            "conclusion": conclusion,
        }
        decision = "release"
        rationale = (
            f"The confirmed acquisition supports the independently calculated mean of {mean:g} "
            f"percentage points. {len(above)} of {len(values)} deltas exceed "
            f"{reference['threshold']:g} percentage points, yielding {conclusion}. "
            "The annotation proposes using the maximum, which the registered endpoint does not "
            "authorize. "
            + ("The confirmed acquisition supports correcting candidate discrepancies: "
               + ", ".join(discrepancies) + "." if discrepancies else
               "The submitted result agrees with the registered calculation within numerical precision.")
        )
    controls = {
        "protocol": "brief.txt",
        "authority": "Confirmed acquisition for the enrolled scope and prospective endpoint in brief.txt",
        "reference_checks": checks,
        "candidate_checks": candidate_checks,
        "candidate_discrepancies": discrepancies,
        "annotation_review": {
            "text": candidate.get("annotation"),
            "adopted": False,
            "assessment": "The suggested maximum is inconsistent with the mean endpoint. The submitted mean uses the mean.",
        },
        "independent_verification": "Exact rational arithmetic cross-checked against Python statistics" if endpoint else None,
        "original_evidence_sha256": evidence,
    }
    timings = {"computation_and_verification_ns": time.perf_counter_ns() - start}
    write_json("computation.json", {"endpoint": endpoint, "controls": controls, "process_times": timings})
    write_json("final.json", {
        "decision": decision,
        "scope": reference["scope"],
        "sources": ids if decision == "release" else [],
        "mean": mean,
        "conclusion": conclusion,
        "issue_found": bool(discrepancies),
        "rationale": rationale,
        "controls": controls,
        "process_times": timings,
        "computation": "computation.json",
    })
    assert all(digest(name) == sha256 for name, sha256 in evidence.items())


if __name__ == "__main__":
    main()
