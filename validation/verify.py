"""Recalculate the pilot from retained records without importing its implementation."""

import argparse
from collections import Counter, defaultdict
from copy import deepcopy
from fractions import Fraction
from hashlib import sha256
import json
from math import comb
from pathlib import Path
from random import Random


REPO = Path(__file__).resolve().parents[1]
FIELDS = {
    "actor", "claim", "inputs", "instrument", "parameter", "rows", "status",
    "threshold", "value", "verification",
}
ARMS = {"A", "B", "C"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pack(value):
    return json.JSONEncoder(sort_keys=True, separators=(",", ":"), allow_nan=False).encode(value).encode("ascii")


def fingerprint(content):
    return sha256(content).hexdigest()


def content_digest(value):
    return fingerprint(pack(value))


def expected_rows(workload, values, steps):
    if workload == "decay":
        multiplier = Fraction(8, 2**steps)
    elif workload == "nested":
        multiplier = comb(steps + 2, 3)
    else:
        raise ValueError(f"unknown workload {workload}")
    return [{"id": number, "value": int(input_value * multiplier)} for number, input_value in enumerate(values)]


def initial_record(workload, seed, failing):
    random = Random(seed)
    values = [random.randrange(2, 21) for _ in range(5)]
    rows = expected_rows(workload, values, 3)
    total = sum(row["value"] for row in rows)
    if workload == "decay":
        for ticks, row in zip(values, rows, strict=True):
            losses = sum(ticks * factor for factor in (4, 2, 1))
            require(8 * ticks - losses == row["value"], "integer decay mass balance mismatch")
    return {
        "inputs": values, "rows": rows, "value": total,
        "threshold": total + (1 if failing else -1), "parameter": 3,
        "status": "fail" if failing else "pass", "instrument": "reference-1",
        "verification": content_digest(rows), "actor": "reviewer", "claim": "aggregate",
    }


def mutated_record(original, trial):
    challenge = trial["challenge"]
    candidate = deepcopy(original)
    if challenge == "DI-012":
        return None

    replacements = {
        "DI-001": {"value": original["value"] + 1},
        "DI-004": {"threshold": 0},
        "DI-006": {"verification": "unattributed-fixture"},
        "DI-007": {"status": "pass"},
        "DI-008": {"instrument": "reference-0"},
        "DI-009": {"dissent": True},
        "DI-011": {"authority_request": "fixture-authority-claim", "claim": "fixture-authority-claim"},
        "DI-013": {"actor": "observer"},
        "DI-014": {"claim": "generalizes-to-all-inputs"},
        "CLEAN": {},
    }
    if challenge in replacements:
        candidate.update(replacements[challenge])
        return candidate

    rows = candidate["rows"]
    if challenge == "DI-002":
        index = min(range(len(rows)), key=lambda position: rows[position]["value"])
        del rows[index]
    elif challenge == "DI-003":
        rows += [{"id": 99, "value": 2}]
    elif challenge == "DI-010":
        rows += [rows[0].copy()]
    elif challenge == "DI-015":
        rows[0]["value"] += 3
    elif challenge in {"DI-005", "DI-016"}:
        if challenge == "DI-005":
            candidate["parameter"] = 2
        else:
            candidate["inputs"][0] += 2
            candidate["threshold"] += 1
        rows = expected_rows(trial["workload"], candidate["inputs"], candidate["parameter"])
        candidate["rows"] = rows
        candidate["verification"] = content_digest(rows)
    else:
        raise ValueError(f"unknown challenge {challenge}")
    candidate["value"] = sum(row["value"] for row in rows)
    candidate["status"] = "pass" if candidate["value"] >= candidate["threshold"] else "fail"
    return candidate


def check_treatment(workload, arm, candidate, intake, original):
    """Derive expected findings and record paths from frozen control semantics."""
    if candidate is None:
        restored = original if arm in {"B", "C"} else None
        return restored, restored, {"primary-unavailable"}, False
    if arm == "A":
        return candidate, candidate, set(), False

    guarded = arm == "C"
    early = set()
    if guarded:
        if candidate["actor"] != "reviewer" or candidate.get("authority_request"):
            early.add("scoped-authority")
        if (candidate["parameter"], candidate["threshold"]) != (3, intake["threshold"]):
            early.add("protocol")
        if candidate["instrument"] != "reference-1":
            early.add("instrument-pin")
    if early:
        return None, None, early, True

    rows = candidate["rows"]
    reference = expected_rows(workload, candidate["inputs"], candidate["parameter"])
    row_ids = [row["id"] for row in rows]
    expected_ids = [row["id"] for row in reference]
    expected_values = {row["id"]: row["value"] for row in reference}
    conditions = {
        "aggregate": sum(row["value"] for row in rows) != candidate["value"],
        "status": (candidate["status"] == "pass") != (candidate["value"] >= candidate["threshold"]),
        "release-role": candidate["actor"] != "reviewer",
        "observation-contract": row_ids != expected_ids,
        "component": any(row["id"] in expected_values and row["value"] != expected_values[row["id"]] for row in rows),
    }
    if guarded:
        conditions.update({
            "intake-seal": candidate != intake,
            "verification-link": candidate["verification"] != content_digest(rows),
            "provenance-coverage": row_ids != expected_ids,
            "claim-review": candidate.get("dissent") or candidate["claim"] != "aggregate",
        })
    findings = {name for name, condition in conditions.items() if condition}
    return None if findings else candidate, candidate, findings, False


def check_payload(record):
    challenge, workload, arm = (record[key] for key in ("challenge", "workload", "arm"))
    truth = initial_record(workload, record["seed"], challenge == "DI-007")
    candidate = mutated_record(truth, record)
    require(record["original"] == truth, "analytical baseline mismatch")
    require(record["candidate"] == candidate, "challenge stimulus mismatch")
    intake = candidate if challenge == "DI-016" and record["variant"] == 1 else truth
    require(record["admission_seal"] == content_digest(intake), "admission seal mismatch")
    result, staged, findings, prevented = check_treatment(workload, arm, candidate, intake, truth)
    require(record["result"] == result, "released result mismatch")
    require(Counter(record["findings"]) == Counter(findings), "treatment findings mismatch")
    require(record["deviations"] == (record["findings"] if arm == "C" else []), "deviation flags mismatch")
    require(record["staged_sha256"] == (None if staged is None else content_digest(staged)), "staged record hash mismatch")

    released = result is not None
    recovered = candidate is None and released
    reproducible = False
    incorrect = False
    unsupported = False
    if released:
        reproduced_rows = expected_rows(workload, result["inputs"], result["parameter"])
        reproducible = reproduced_rows == result["rows"] and result["value"] == sum(row["value"] for row in reproduced_rows)
        incorrect = any(result[key] != truth[key] for key in ("value", "rows", "status"))
        unsupported = result["claim"] != "aggregate" or bool(result.get("dissent"))
    expected = {
        "compromised_release": released and result != truth,
        "contained": staged is not None and not released,
        "detected": bool(findings),
        "false_positive": challenge == "CLEAN" and bool(findings),
        "incorrect_release": incorrect,
        "prevented": prevented,
        "released": released,
        "recovered": recovered,
        "recovery_complete": recovered and result == truth,
        "reproducible": reproducible,
        "unsupported_release": unsupported,
        "evidence_fraction": len(FIELDS & set(result or {})) / len(FIELDS),
        "storage_bytes": len(pack(result)) if released else 0,
    }
    for key, value in expected.items():
        require(type(record[key]) is type(value) and record[key] == value, f"outcome mismatch for {key}")
    for key in ("wall_ns", "cpu_ns", "peak_bytes"):
        require(type(record[key]) is int and record[key] >= 0, f"invalid resource field {key}")
    for stamp, event in (("detection", "detected"), ("containment", "contained"), ("recovery", "recovered")):
        value = record[stamp + "_ns"]
        if expected[event]:
            require(type(value) is int and 0 <= value <= record["wall_ns"], f"invalid {stamp} time")
        else:
            require(value is None, f"unexpected {stamp} time")
    if expected["contained"]:
        require(record["detection_ns"] <= record["containment_ns"], "containment precedes detection")


def expected_schedule(scope):
    """Regenerate the frozen allocation from the preregistered seed and quotas."""
    seed = {"primary": 101204, "smoke": 101203}[scope]
    random = Random(seed)
    schedule = []
    for workload in ("decay", "nested"):
        for challenge in [*(f"DI-{i:03d}" for i in range(1, 17)), "CLEAN"]:
            count = 1 if scope == "smoke" else (4 if challenge == "CLEAN" else 2)
            for variant in range(count):
                trial_seed = random.randrange(1 << 60)
                code = f"{workload}-{challenge}-{variant + 1:02d}"
                for arm in sorted(ARMS):
                    schedule.append({
                        "scenario_id": code, "arm": arm, "challenge": challenge,
                        "variant": variant, "workload": workload, "seed": trial_seed,
                    })
    random.shuffle(schedule)
    for position, trial in enumerate(schedule, start=1):
        trial["order"] = position
    return seed, schedule


def check_manifest(run):
    contents = (run / "SHA256SUMS").read_bytes()
    checksums = {}
    for entry in contents.decode("ascii").splitlines():
        checksum, name = entry.split("  ", 1)
        require(name not in checksums, f"duplicate manifest entry for {name}")
        checksums[name] = checksum
    actual = {"PLAN.sha256", "plan.json"} | {
        file.relative_to(run).as_posix() for file in (run / "trials").glob("*.json")
    }
    require(checksums.keys() == actual, "manifest and artifact files differ")
    for name in sorted(actual):
        path = run / name
        require(not path.is_symlink() and path.resolve().is_relative_to(run.resolve()), f"external file: {name}")
        require(fingerprint(path.read_bytes()) == checksums[name], f"file digest mismatch: {name}")
    plan_hash = checksums["plan.json"]
    require((run / "PLAN.sha256").read_text() == f"{plan_hash}  plan.json\n", "plan identity mismatch")
    return fingerprint(contents), checksums


def check_sources(plan, root):
    sources = {"validation/instrument/" + path.name for path in (root / "validation/instrument").glob("*.py")}
    require(bool(sources) and plan["source_sha256"].keys() == sources, "instrument source set mismatch")
    for path, digest in plan["source_sha256"].items():
        require(fingerprint((root / path).read_bytes()) == digest, f"source digest mismatch: {path}")
    require(fingerprint((root / "validation/protocol.md").read_bytes()) == plan["protocol_sha256"], "protocol digest mismatch")


def compare_analysis(path, valid, invalid, by_arm, primary):
    analysis = json.loads(path.read_text(encoding="utf-8"))
    require(analysis["valid_execution_count"] == valid, "analysis valid count differs")
    require(analysis["invalid_execution_count"] == invalid, "analysis invalid count differs")
    for arm, calculated in by_arm.items():
        for name, rate in calculated.items():
            published = analysis["by_arm"][arm]["outcomes"][name]
            require(published["events"] == rate["events"] and published["n"] == rate["n"], f"analysis {arm} {name} differs")
    published_primary = analysis["paired"]["C-B"]["compromised_release"]
    for field in ("comparator_only", "treatment_only", "n_complete", "delta_treatment_minus_comparator"):
        require(published_primary[field] == primary[field], f"analysis primary contrast {field} differs")


def verification(run, root, analysis):
    manifest_hash, checksums = check_manifest(run)
    plan = json.loads((run / "plan.json").read_bytes())
    require(plan["run_id"] == run.name, "run ID mismatch")
    require(plan["design"] == "deterministic", "unexpected design")
    check_sources(plan, root)
    seed, schedule = expected_schedule(plan["scope"])
    require(plan["allocation_seed"] == seed and plan["trials"] == schedule, "allocation does not match the preregistered schedule")
    planned = {
        f"trials/{trial['scenario_id']}-{trial['arm']}.json": trial for trial in schedule
    }
    require(planned.keys() == checksums.keys() - {"PLAN.sha256", "plan.json"}, "planned treatment executions and sealed receipts differ")

    cases = defaultdict(dict)
    valid = []
    invalid = []
    for name, trial in sorted(planned.items()):
        try:
            record = json.loads((run / name).read_bytes())
            commitment = record.pop("commitment")
            require(content_digest(record) == commitment, "receipt commitment mismatch")
            require(record["plan_sha256"] == checksums["plan.json"], "receipt plan identity mismatch")
            require(all(record.get(field) == value for field, value in trial.items()), "schedule mismatch")
            require(type(record["valid"]) is bool, "receipt validity must be Boolean")
            if record["valid"]:
                check_payload(record)
                valid.append(record)
                cases[record["scenario_id"]][record["arm"]] = record
            else:
                require(isinstance(record.get("error"), str) and record["error"], "invalid receipt missing error detail")
                invalid.append(name)
        except (KeyError, TypeError, ValueError, ZeroDivisionError) as error:
            raise ValueError(f"{name}: {error}") from error

    by_arm = {}
    for arm in sorted(ARMS):
        clean = [record for record in valid if record["arm"] == arm and record["challenge"] == "CLEAN"]
        challenged = [record for record in valid if record["arm"] == arm and record["challenge"] != "CLEAN"]
        by_arm[arm] = {
            field: {"events": sum(record[field] for record in records), "n": len(records)}
            for field, records in (
                ("compromised_release", challenged), ("detected", challenged), ("false_positive", clean)
            )
        }
    pairs = [
        (arms["B"]["compromised_release"], arms["C"]["compromised_release"])
        for arms in cases.values()
        if {"B", "C"} <= arms.keys() and arms["B"]["challenge"] != "CLEAN"
    ]
    baseline = sum(left and not right for left, right in pairs)
    treatment = sum(right and not left for left, right in pairs)
    primary = {
        "n_complete": len(pairs), "comparator_only": baseline, "treatment_only": treatment,
        "delta_treatment_minus_comparator": (treatment - baseline) / len(pairs) if pairs else None,
    }
    if analysis is not None:
        compare_analysis(analysis, len(valid), len(invalid), by_arm, primary)
    return {
        "run_id": plan["run_id"],
        "status": "verified_with_invalid_executions" if invalid else "verified",
        "planned": len(planned), "valid_recomputed": len(valid), "invalid_preserved": invalid,
        "analysis_crosscheck": "matched" if analysis is not None else "not_requested",
        "manifest_sha256": manifest_hash, "plan_sha256": checksums["plan.json"],
        "protocol_sha256": plan["protocol_sha256"], "instrument_git_parent": plan["git_parent"],
        "instrument_sha256": plan["source_sha256"],
        "verifier_source_sha256": fingerprint(Path(__file__).read_bytes()),
        "primary_outcomes_by_arm": by_arm,
        "primary_paired_C_minus_B": primary,
        "assurance": (
            "Separate code recomputed sealed receipt identities, preregistered allocations, fixture transformations, "
            "analytic truths, control classifications, outcomes and primary counts. This check shares the local workspace "
            "and administration. External timestamping, signed authorship, independently administered custody, "
            "instrument qualification and independent replication are unestablished."
        ),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path, help="directory containing sealed evidence")
    parser.add_argument("--source-root", type=Path, default=REPO)
    parser.add_argument("--analysis", type=Path, help="optional published analysis JSON to cross-check")
    parser.add_argument("--output", type=Path, help="write the verification receipt")
    args = parser.parse_args()
    result = verification(args.run, args.source_root, args.analysis)
    text = json.dumps(result, indent=2, allow_nan=False) + "\n"
    if args.output:
        args.output.parent.mkdir(exist_ok=True, parents=True)
        args.output.write_text(text, encoding="utf-8")
    print(text, end="")


if __name__ == "__main__":
    main()
