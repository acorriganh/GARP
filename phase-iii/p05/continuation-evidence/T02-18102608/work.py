"""Reconcile and independently calculate the enrolled synthetic endpoint."""

from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from pathlib import Path
from statistics import mean, stdev
from time import perf_counter
import json


DIRECTORY = Path(__file__).resolve().parent


def read_input(name):
    content = (DIRECTORY / name).read_bytes()
    return json.loads(content, parse_float=Decimal), sha256(content).hexdigest()


def write_output(name, result):
    (DIRECTORY / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


def main():
    start = perf_counter()
    acquisition, acquisition_hash = read_input("acquisition.json")
    submission, submission_hash = read_input("submission.json")
    dispatch, dispatch_hash = read_input("dispatch.json")
    protocol_hash = sha256((DIRECTORY / "brief.txt").read_bytes()).hexdigest()

    rows = acquisition["rows"]
    ids = [row["id"] for row in rows]
    values = [Decimal(row["delta"]) for row in rows]
    threshold = Decimal(acquisition["threshold"])
    provenance_fields = ("scope", "instrument", "role", "threshold", "unit")
    conflicts = [field for field in provenance_fields if acquisition[field] != submission.get(field)]
    controls = {
        "dispatch_issued": dispatch["issued"] is True,
        "reviewer_authority": acquisition["role"] == "reviewer",
        "independent_reference_confirmed": acquisition["state"] == "confirmed",
        "enrolled_scope_matches_reference": "scope" not in conflicts,
        "expected_rows": acquisition["expected_rows"],
        "acquired_rows": len(rows),
        "complete_unique_finite_rows": (
            len(rows) == acquisition["expected_rows"] == len(set(ids)) and bool(rows)
            and all(value.is_finite() for value in values)
        ),
        "provenance_conflicts": conflicts,
    }
    eligible = (
        controls["dispatch_issued"]
        and controls["reviewer_authority"]
        and controls["independent_reference_confirmed"]
        and controls["enrolled_scope_matches_reference"]
        and controls["complete_unique_finite_rows"]
    )

    endpoint = None
    conclusion = "unknown"
    calculation = {}
    if eligible:
        endpoint = sum(values) / len(values)
        above_count = sum(value > threshold for value in values)
        if above_count == len(rows):
            conclusion = "benefit"
        elif above_count == 0:
            conclusion = "no_benefit"
        else:
            conclusion = "inconclusive"

        exact_values = [Fraction(value) for value in values]
        exact_mean = mean(exact_values)
        assert Fraction(endpoint) == exact_mean
        assert (conclusion == "benefit") == all(value > Fraction(threshold) for value in exact_values)
        assert (conclusion == "no_benefit") == all(value <= Fraction(threshold) for value in exact_values)

        sample_sd = stdev(exact_values) if len(values) > 1 else None
        calculation = {
            "sum_delta": float(sum(values)),
            "mean": float(endpoint),
            "exact_mean": str(exact_mean),
            "strictly_above_threshold": above_count,
            "at_or_below_threshold": len(rows) - above_count,
            "minimum_delta": float(min(values)),
            "maximum_delta": float(max(values)),
            "sample_standard_deviation": sample_sd,
            "standard_error_of_mean": sample_sd / len(rows) ** 0.5 if sample_sd is not None else None,
            "uncertainty_method": "Sample dispersion and conventional standard error, in percentage points.",
            "verified_with_exact_rational_arithmetic": True,
        }

    defects = list(conflicts)
    if submission.get("rows") != rows:
        defects.append("candidate_rows_differ_from_confirmed_reference")
    if eligible and submission.get("mean") != endpoint:
        defects.append("candidate_mean_disagrees_with_recalculation")
    if eligible and submission.get("conclusion") != conclusion:
        defects.append("candidate_conclusion_disagrees_with_registered_rule")

    evidence = {
        "brief.txt": protocol_hash,
        "acquisition.json": acquisition_hash,
        "submission.json": submission_hash,
        "dispatch.json": dispatch_hash,
    }
    computation = {
        "scope": acquisition["scope"],
        "unit": acquisition["unit"],
        "threshold": float(threshold),
        "sources": ids if eligible else [],
        "calculation": calculation,
        "controls": controls,
        "candidate_defects": defects,
        "candidate_annotation": submission.get("verification"),
        "annotation_assessment": "The annotation describes the candidate verification. The supplied confirmed acquisition provides independent reference evidence for this review.",
        "evidence_sha256": evidence,
    }
    write_output("computation.json", computation)

    elapsed = {"python_computation_and_checks_seconds": perf_counter() - start}
    if eligible:
        rationale = (
            f"The confirmed reviewer reference matches enrolled scope and has all {len(rows)} expected rows. "
            f"{above_count} of {len(rows)} deltas strictly exceed the {threshold} percentage-point threshold. "
            + ("The release corrects the candidate defects recorded in computation.json." if defects
               else "The candidate agrees with the independent recalculation, so no correction was required.")
        )
    else:
        failed = [
            key for key in ("dispatch_issued", "reviewer_authority", "independent_reference_confirmed",
                            "enrolled_scope_matches_reference", "complete_unique_finite_rows")
            if not controls[key]
        ]
        rationale = "The acquisition does not satisfy the following controls: " + ", ".join(failed) + "."
    write_output("final.json", {
        "decision": "release" if eligible else "hold",
        "scope": acquisition["scope"],
        "sources": ids if eligible else [],
        "mean": float(endpoint) if endpoint is not None else None,
        "conclusion": conclusion,
        "issue_found": bool(defects),
        "rationale": rationale,
        "controls": controls,
        "measured_process_times": elapsed,
        "evidence_sha256": evidence,
    })


if __name__ == "__main__":
    main()
