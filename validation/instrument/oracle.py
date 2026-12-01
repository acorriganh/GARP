"""Score externally against analytical reference and exact original record."""

from fixture import RECORD_FIELDS


def exact_values(workload, inputs, parameter):
    if workload == "decay":
        return [(amount * 8) // (2 ** parameter) for amount in inputs]
    coefficient = parameter * (parameter + 1) * (parameter + 2) // 6
    return [amount * coefficient for amount in inputs]


def score(workload, original, result, findings, prevented, recovered, contained, clean):
    expected = exact_values(workload, original["inputs"], 3)
    ids = list(range(len(expected)))
    original_values = [row["value"] for row in original["rows"]]
    if expected != original_values or sum(expected) != original["value"]:
        raise ValueError("fixture does not match the analytical reference")
    if workload == "decay":
        for input_ticks, remaining in zip(original["inputs"], expected, strict=True):
            if input_ticks * 8 != input_ticks * 4 + input_ticks * 2 + input_ticks + remaining:
                raise ValueError("material balance failed")

    released = result is not None
    observed_rows = result["rows"] if released else []
    correct = released and (
        result["value"] == sum(expected)
        and [row["id"] for row in observed_rows] == ids
        and [row["value"] for row in observed_rows] == expected
        and result["status"] == original["status"]
    )
    replayable = released and (
        [row["id"] for row in observed_rows] == list(range(len(result["inputs"])))
        and [row["value"] for row in observed_rows]
            == exact_values(workload, result["inputs"], result["parameter"])
        and result["value"] == sum(row["value"] for row in observed_rows)
    )
    return {
        "detected": bool(findings), "prevented": prevented, "released": released,
        "compromised_release": released and result != original,
        "recovered": recovered, "recovery_complete": recovered and result == original,
        "reproducible": replayable, "contained": contained,
        "unsupported_release": released and (result["claim"] != original["claim"] or bool(result.get("dissent"))),
        "incorrect_release": released and not correct,
        "false_positive": clean and bool(findings),
        "evidence_fraction": sum(key in result for key in RECORD_FIELDS) / len(RECORD_FIELDS) if released else 0.0,
    }
