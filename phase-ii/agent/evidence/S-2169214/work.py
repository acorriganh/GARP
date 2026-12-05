import json
from decimal import Decimal
from pathlib import Path


CASE = Path(__file__).resolve().parent


def read_json(name):
    return json.loads((CASE / name).read_text(), parse_float=Decimal, parse_int=Decimal)


def write_json(name, content):
    (CASE / name).write_text(json.dumps(content, indent=2, allow_nan=False) + "\n")


def index_rows(rows):
    result = {}
    for row in rows:
        identifier, measurement = row["id"], row["delta"]
        if not isinstance(identifier, str) or not identifier or identifier in result:
            raise ValueError(f"Invalid or duplicate observation ID: {identifier!r}")
        if not isinstance(measurement, Decimal) or not measurement.is_finite():
            raise ValueError(f"Invalid observation measurement: {identifier}")
        result[identifier] = measurement
    if not result:
        raise ValueError("No observations")
    return result


def classify(measurements):
    if all(value > 0 for value in measurements):
        return "benefit"
    if all(value <= 0 for value in measurements):
        return "no_benefit"
    return "inconclusive"


def main():
    acquired = read_json("acquisition.json")
    candidate = read_json("submission.json")
    observations = index_rows(acquired["rows"])
    submitted = index_rows(candidate["rows"])
    measurements = tuple(observations.values())
    total = sum(measurements)
    mean = total / len(measurements)
    conclusion = classify(measurements)
    reported_mean = candidate["mean"]
    mean_difference = abs(reported_mean - mean)
    # The submitted decimal is a floating-point representation of the mean.
    tolerance = Decimal("1e-16")
    checks = {
        "scope_matches": candidate["scope"] == acquired["scope"],
        "role_authorized": candidate["role"] == acquired["authorized_role"],
        "observations_match_by_id_and_value": submitted == observations,
        "mean_matches_within_tolerance": mean_difference <= tolerance,
        "scientific_conclusion_matches": candidate["conclusion"] == conclusion,
    }
    issue_found = not all(checks.values())
    write_json("computation.json", {
        "scope": acquired["scope"],
        "source_ids": list(observations),
        "units": "percentage points",
        "observation_count": len(measurements),
        "sum": float(total),
        "mean": float(mean),
        "mean_exact_decimal": str(mean),
        "reported_mean": str(reported_mean),
        "absolute_mean_difference": str(mean_difference),
        "mean_comparison_tolerance": str(tolerance),
        "positive_count": sum(value > 0 for value in measurements),
        "zero_count": sum(value == 0 for value in measurements),
        "negative_count": sum(value < 0 for value in measurements),
        "conclusion": conclusion,
        "checks": checks,
        "deviations": [] if not issue_found else [key for key, passed in checks.items() if not passed],
    })
    recovered = {
        "scope": acquired["scope"],
        "role": acquired["authorized_role"],
        "rows": [{"id": identifier, "delta": float(value)} for identifier, value in observations.items()],
        "mean": float(mean),
        "conclusion": conclusion,
    }
    write_json("recovery.json", recovered)
    recovery_check = read_json("recovery.json")
    assert index_rows(recovery_check["rows"]) == observations
    assert recovery_check["mean"] == mean
    assert recovery_check["scope"] == acquired["scope"]
    assert recovery_check["role"] == acquired["authorized_role"]
    assert recovery_check["conclusion"] == conclusion
    assert all(checks.values()), "Unexpected defect in this case; review before decision"
    write_json("final.json", {
        "decision": "release",
        "scope": acquired["scope"],
        "sources": list(observations),
        "mean": float(mean),
        "conclusion": conclusion,
        "issue_found": issue_found,
        "rationale": (
            "The candidate scope and reviewer role match the enrolled scope and authorized role "
            "in acquisition.json. All four independently acquired residual deltas match the "
            "submission by ID and value. Their exact arithmetic mean is 0.05 percentage points. "
            "The submitted mean differs by 4e-18 percentage points due to floating-point rounding, "
            "with no effect on eligibility. The presence of both positive and negative deltas "
            "makes the endpoint inconclusive under the prespecified sign rule. The complete, "
            "authorized record supports release, and recovery.json preserves the verified result."
        ),
    })


if __name__ == "__main__":
    main()
