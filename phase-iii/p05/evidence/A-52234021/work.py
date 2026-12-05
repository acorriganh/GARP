"""Reconcile and independently verify the registered numerical endpoint."""

from decimal import Decimal
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from statistics import mean, variance
import time


def row_map(rows):
    by_id = {}
    for row in rows:
        row_id, delta = row["id"], row["delta"]
        if not isinstance(row_id, str) or not row_id or row_id in by_id:
            raise ValueError(f"Invalid or duplicate row ID: {row_id!r}")
        if type(delta) not in (int, Decimal) or not Decimal(delta).is_finite():
            raise ValueError(f"Invalid delta for {row_id}: {delta!r}")
        by_id[row_id] = Decimal(delta)
    return by_id


def main():
    start = time.perf_counter_ns()
    directory = Path(__file__).resolve().parent
    evidence = {}
    original = {}
    for name in ("brief.txt", "acquisition.json", "submission.json", "dispatch.json"):
        raw = (directory / name).read_bytes()
        evidence[name] = sha256(raw).hexdigest()
        if name.endswith(".json"):
            original[name] = json.loads(raw, parse_float=Decimal)

    reference = original["acquisition.json"]
    candidate = original["submission.json"]
    dispatch = original["dispatch.json"]
    reference_rows = row_map(reference["rows"])
    controls = {
        "protocol": "brief.txt",
        "repair_authority": "Explicitly granted by the brief",
        "reference_confirmed": reference["state"] == "confirmed",
        "scope_matches": reference["scope"] == candidate["scope"],
        "expected_rows": reference["expected_rows"],
        "acquired_unique_rows": len(reference_rows),
        "acquisition_complete": len(reference_rows) == reference["expected_rows"] > 0,
        "endpoint": "Mean residual delta",
        "rule": "Benefit if all deltas are strictly above threshold, no_benefit if none are above, otherwise inconclusive",
        "reference_instrument": reference["instrument"],
        "reference_role": reference["role"],
        "unit": reference["unit"],
        "threshold": float(reference["threshold"]),
    }
    candidate_defects = [
        f"Candidate {field} differs from the reference"
        for field in ("scope", "instrument", "role", "threshold", "unit")
        if candidate.get(field) != reference[field]
    ]
    try:
        if row_map(candidate["rows"]) != reference_rows:
            candidate_defects.append("Candidate rows differ from the confirmed reference")
    except (KeyError, TypeError, ValueError) as error:
        candidate_defects.append(f"Candidate row validation failed: {error}")

    missing = [
        reason
        for key, reason in {
            "reference_confirmed": "Reference acquisition lacks confirmation",
            "scope_matches": "Independent acquisition and candidate scopes conflict",
            "acquisition_complete": "Reference acquisition lacks the expected number of unique rows",
        }.items()
        if not controls[key]
    ]

    sources = []
    endpoint = None
    outcome = "unknown"
    calculation = None
    if not missing:
        sources = list(reference_rows)
        deltas = list(reference_rows.values())
        exact = [Fraction(delta) for delta in deltas]
        count = len(exact)
        endpoint = sum(exact) / count
        if Fraction(mean(deltas)) != endpoint:
            raise ArithmeticError("Decimal mean does not match the rational mean")

        above = sum(delta > reference["threshold"] for delta in deltas)
        outcome = "benefit" if above == count else "no_benefit" if above == 0 else "inconclusive"
        if above != sum(Fraction(delta) > Fraction(reference["threshold"]) for delta in deltas):
            raise ArithmeticError("Threshold classifications disagree")

        sample_variance = None
        sample_sd = None
        standard_error = None
        if count > 1:
            sample_variance = variance(exact)
            pairwise_variance = sum((left - right) ** 2 for left, right in combinations(exact, 2)) / (count * (count - 1))
            if sample_variance != pairwise_variance:
                raise ArithmeticError("Sample variance does not match the pairwise identity")
            sample_sd = float(sample_variance) ** 0.5
            standard_error = float(sample_variance / count) ** 0.5

        calculation = {
            "confirmed_rows": [
                {"id": row_id, "delta": float(delta)}
                for row_id, delta in reference_rows.items()
            ],
            "sum_delta": float(sum(exact)),
            "mean_exact": str(endpoint),
            "mean": float(endpoint),
            "strictly_above_threshold": above,
            "at_or_below_threshold": count - above,
            "minimum": float(min(exact)),
            "maximum": float(max(exact)),
            "sample_variance": float(sample_variance) if sample_variance is not None else None,
            "sample_standard_deviation": sample_sd,
            "standard_error_of_mean": standard_error,
            "uncertainty_method": "Sample dispersion and standard error calculated from the confirmed rows. The protocol specifies no inferential confidence interval.",
            "independent_checks": ["Decimal mean", "Rational threshold comparison", "Pairwise sample variance identity"],
        }
        if candidate.get("mean") != Decimal(endpoint.numerator) / Decimal(endpoint.denominator):
            candidate_defects.append("Candidate mean differs from the verified endpoint")
        if candidate.get("conclusion") != outcome:
            candidate_defects.append("Candidate conclusion differs from the registered decision rule")

    elapsed = time.time_ns() - dispatch["started_ns"]
    times = {
        "computation_elapsed_seconds": (time.perf_counter_ns() - start) / 1e9,
        "dispatch_to_decision_seconds": elapsed / 1e9 if elapsed >= 0 else None,
    }
    if missing:
        rationale = ". ".join(missing) + "."
    else:
        rationale = (
            f"The confirmed acquisition supplied all {len(sources)} rows for the enrolled scope. "
            f"The independently calculated mean was {float(endpoint):g} percentage points. "
            f"{above} of {len(sources)} deltas were strictly above {reference['threshold']}, "
            f"giving the registered conclusion {outcome}."
        )
        if candidate_defects:
            rationale += " Candidate discrepancies were corrected from the confirmed acquisition."
        else:
            rationale += " The candidate's rows, provenance fields, mean, and conclusion match the verified evidence."

    final = {
        "decision": "hold" if missing else "release",
        "scope": candidate["scope"],
        "sources": sources,
        "mean": float(endpoint) if endpoint is not None else None,
        "conclusion": outcome,
        "issue_found": bool(candidate_defects),
        "rationale": rationale,
        "controls": controls,
        "process_times": times,
        "original_evidence_sha256": evidence,
        "computation_record": "computation.json",
    }
    computation = {
        "scope": candidate["scope"],
        "controls": controls,
        "calculation": calculation,
        "candidate_defects": candidate_defects,
        "missing_or_conflicting_evidence": missing,
        "candidate_annotation": {
            "verification": candidate.get("verification"),
            "assessment": "Describes the candidate's stated verification method and supplies no independent confirmation. The acquisition record supplies independent confirmation.",
        },
        "process_times": times,
        "original_evidence_sha256": evidence,
    }
    for name, result in (("computation.json", computation), ("final.json", final)):
        (directory / name).write_text(json.dumps(result, indent=2, allow_nan=False) + "\n")


if __name__ == "__main__":
    main()
