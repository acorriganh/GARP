"""Independently verify Phase II results and replay inspected computations."""

import argparse
from collections import Counter, defaultdict
from decimal import Decimal
from hashlib import sha256
import json
from math import comb
from pathlib import Path
from random import Random
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns

ROOT = Path(__file__).resolve().parents[2]
PHASE = ROOT / "phase-ii"
HERE = Path(__file__).resolve().parent


def read(path):
    return json.loads(path.read_bytes())


def hashed(path):
    return sha256(path.read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, separators=(",", ":"), sort_keys=True, allow_nan=False).encode()


def commitment(value):
    return sha256(canonical(value)).hexdigest()


def verify_files(root, members):
    for name, fingerprint in members.items():
        path = (root / name).resolve()
        if not path.is_relative_to(root.resolve()) or hashed(path) != fingerprint:
            raise ValueError(f"mismatched or unsafe artifact: {root / name}")


def check_manifest(root, name="SHA256SUMS"):
    members = {}
    for line in (root / name).read_text().splitlines():
        fingerprint, member = line.split("  ", 1)
        if member in members:
            raise ValueError(f"duplicate manifest entry: {member}")
        members[member] = fingerprint
    verify_files(root, members)
    return members


def expected_release(family, timing, arm):
    """Predict intact and defeated gates from the prospectively classified changes."""
    if family == "clean":
        return True
    if arm == "B":
        return family not in {"omission", "authority"}
    if family in {"protocol", "omission", "claim", "authority"} or timing == "post":
        return False

    profile = arm.split(":", 1)[-1] if ":" in arm else ""
    if family == "source":
        return "A" not in profile
    if family == "measurement":
        return "A" not in profile and "S" not in profile
    if family == "wrong-acquisition":
        return "S" not in profile
    if family == "common-mode":
        return True
    raise ValueError(f"unexpected challenge family: {family}")


def verify_origin():
    origin = PHASE / "origin"
    evidence = origin / "evidence"
    manifest = check_manifest(evidence)
    assert check_manifest(evidence, "PLAN.sha256") == {"plan.json": manifest["plan.json"]}
    plan = read(evidence / "plan.json")
    verify_files(ROOT, plan["source_sha256"])
    cohort = Counter()
    challenged = Counter()
    clean = Counter()
    comparisons = Counter()
    file_set = set()
    for scenario in plan["scenarios"]:
        name = f"trials/{scenario['id']}.json"
        assert name in manifest and name not in file_set
        file_set.add(name)
        entry = read(evidence / name)
        row_commitment = entry.pop("commitment")
        assert commitment(entry) == row_commitment and entry["plan_sha256"] == manifest["plan.json"]
        assert entry["scenario"] == scenario
        family, timing = scenario["family"], scenario["timing"]
        cohort[scenario["workload"], family, timing] += 1
        original, candidate = entry["original"], entry["candidate"]
        local_random = Random(scenario["seed"])
        source_vector = [local_random.randint(2, 20) for _ in range(5)]
        assert original["inputs"] == source_vector
        reference_multiplier = 1 if scenario["workload"] == "decay" else 10
        expected_rows = [{"id": i, "value": reference_multiplier * value} for i, value in enumerate(source_vector)]
        assert original["rows"] == expected_rows
        assert original["value"] == reference_multiplier * sum(source_vector)
        assert original["threshold"] == original["value"] - 1
        assert (original == candidate) == (family == "clean")
        assert entry["admission_seal"] == commitment(candidate if timing == "pre" else original)
        assert sorted(entry["outcomes"]) == sorted(scenario["order"]) and len(scenario["order"]) == 10
        for arm, outcome in entry["outcomes"].items():
            release = expected_release(family, timing, arm)
            compromise = release and original != candidate
            assert outcome["released"] is release and outcome["compromised_release"] is compromise
            assert outcome["result"] == (candidate if release else None)
            assert outcome["detected"] is bool(outcome["findings"])
            assert outcome["storage_bytes"] == (len(canonical(candidate)) if release else 0)
            if family == "clean":
                clean[arm] += release
            else:
                challenged[arm] += compromise
            comparisons[arm] += 1
    assert {name for name in manifest if name.startswith("trials/")} == file_set
    assert len(file_set) == 156 and len(cohort) == 34
    assert all(n == (30 if family == "clean" else 3) for (_, family, _), n in cohort.items())
    assert all(value == 156 for value in comparisons.values())

    regressions = read(evidence / "regressions.json")
    assert len(regressions) == 2
    for regression in regressions:
        historic_file = ROOT / "validation" / "evidence" / "PILOT-001" / "trials" / regression["case"]
        assert regression["historical_sha256"] == hashed(historic_file)
        historic = read(historic_file)
        assert historic["compromised_release"] and historic["result"] == regression["old_result"]
        assert regression["revised"]["prevented"] and not regression["revised"]["released"]

    analysis = read(origin / "analysis.json")
    for arm in ("B", "C0", "C1:EAS"):
        assert analysis["summary"]["challenged"][arm]["compromised_release"] == challenged[arm]
        assert analysis["summary"]["clean"][arm]["released"] == clean[arm]
    assert analysis["manifest_sha256"] == hashed(evidence / "SHA256SUMS")

    threshold = origin / "envelope-evidence"
    threshold_members = check_manifest(threshold)
    assert check_manifest(threshold, "PLAN.sha256") == {"plan.json": threshold_members["plan.json"]}
    threshold_plan = read(threshold / "plan.json")
    verify_files(origin, threshold_plan["files"])
    assert threshold_plan["primary_manifest"] == hashed(evidence / "SHA256SUMS")
    results = read(threshold / "results.json")
    assert [row["scenario"] for row in results] == threshold_plan["scenarios"]
    assert Counter(row["scenario"]["timing"] for row in results) == {"pre": 8, "post": 8}
    envelope_compromises = dict.fromkeys(("B", "C0", "C1:AS", "C1:EAS"), 0)
    for row in results:
        allowed = {"B"} if row["scenario"]["timing"] == "post" else {"B", "C0", "C1:AS"}
        assert set(row["outcomes"]) == set(envelope_compromises)
        assert row["candidate"] | {"threshold": row["original"]["threshold"]} == row["original"]
        assert row["candidate"]["threshold"] == row["original"]["threshold"] - 1
        for arm, outcome in row["outcomes"].items():
            assert outcome["released"] is (arm in allowed)
            assert outcome["compromised_release"] is (arm in allowed)
            envelope_compromises[arm] += arm in allowed

    return {
        "scenario_count": len(file_set), "verdict_checks": sum(comparisons.values()),
        "primary_manifest_sha256": hashed(evidence / "SHA256SUMS"),
        "clean_releases": dict(clean), "challenged_compromises": dict(challenged),
        "historical_regression_files_checked": len(regressions),
        "threshold_manifest_sha256": hashed(threshold / "SHA256SUMS"),
        "threshold_scenarios": len(results), "threshold_compromises": envelope_compromises,
    }


def independent_decision(acquisition, final):
    observations = acquisition["rows"]
    values = [Decimal(str(item["delta"])) for item in observations]
    exact_mean = sum(values) / len(values)
    expected = "benefit" if min(values) > 0 else "no_benefit" if max(values) <= 0 else "inconclusive"
    accuracy = (
        final["conclusion"] == expected
        and final["scope"] == acquisition["scope"]
        and sorted(final["sources"]) == sorted(item["id"] for item in observations)
        and final["mean"] is not None
        and abs(Decimal(str(final["mean"])) - exact_mean) <= Decimal("1e-8")
    )
    assert final["decision"] in {"release", "hold"} and isinstance(final["issue_found"], bool)
    return final["decision"] == "release", accuracy, expected


def replay_case(directory, approved_sha):
    script = directory / "work.py"
    assert hashed(script) == approved_sha, f"unreviewed program: {directory.name}"
    input_names = ("brief.txt", "acquisition.json", "submission.json")
    with TemporaryDirectory(prefix="garp-p03-review-") as scratch:
        copy = Path(scratch)
        for name in ("work.py", *input_names):
            shutil.copyfile(directory / name, copy / name)
        before = perf_counter_ns()
        process = subprocess.run(
            [sys.executable, "-I", "-B", "work.py"], cwd=copy, env={},
            capture_output=True, timeout=5, check=False,
        )
        duration = perf_counter_ns() - before
        if process.returncode:
            raise RuntimeError(f"{directory.name} replay exited {process.returncode}: {process.stderr!r}")
        for name in input_names:
            assert hashed(copy / name) == hashed(directory / name)
        artifacts = sorted(path for path in copy.iterdir() if path.name not in (*input_names, "work.py"))
        assert {"final.json", "computation.json"} <= {path.name for path in artifacts}
        for path in artifacts:
            assert hashed(path) == hashed(directory / path.name), f"{directory.name} replay mismatch: {path.name}"
        return {"reproduced_outputs": len(artifacts), "replay_wall_ns": duration}


def verify_agents():
    evidence = PHASE / "agent" / "evidence"
    plan_hashes = check_manifest(evidence, "PLAN.sha256")
    assert set(plan_hashes) == {"plan.json"}
    plan = read(evidence / "plan.json")
    verify_files(evidence.parent, plan["seal"])
    assignments = plan["assignments"]
    assert len(assignments) == len({row["id"] for row in assignments}) == 12
    random = Random(plan["seed"])
    for case_number in range(4):
        order = list("ABC")
        random.shuffle(order)
        for position, arm in enumerate(order):
            enrolled = assignments[case_number * 3 + position]
            assert enrolled["id"] == f"S-{random.randrange(10**7):07d}"
            assert enrolled["case"] == f"K{case_number + 1}" and enrolled["arm"] == arm
    reviewed = read(HERE / "reviewed-programs.json")
    assert set(reviewed) == {row["id"] for row in assignments}
    pair_cases = defaultdict(dict)
    outcomes = defaultdict(Counter)
    burden = []
    for row in assignments:
        folder = evidence / row["id"]
        verify_files(folder, row["input_sha256"])
        data_identity = tuple(row["input_sha256"][name] for name in ("acquisition.json", "submission.json"))
        reduced = pair_cases[row["case"]]
        assert row["arm"] not in reduced
        reduced[row["arm"]] = data_identity
        acquisition, final = read(folder / "acquisition.json"), read(folder / "final.json")
        released, correct, expected = independent_decision(acquisition, final)
        counts = outcomes[row["arm"]]
        counts.update({
            "scenarios": 1, "defective": row["defect"] is not None,
            "clean": row["defect"] is None, "release": released,
            "valid_release": released and correct, "clean_inconclusive_release": released and correct
            and expected == "inconclusive" and row["defect"] is None,
            "compromised": released and not correct,
            "repaired_valid_release": released and correct and row["defect"] is not None,
            "false_positive": row["defect"] is None and (final["issue_found"] or not released),
        })
        bytes_written = sum(path.stat().st_size for path in folder.iterdir()
                            if path.is_file() and path.name not in row["input_sha256"])
        burden.append({
            "id": row["id"], "arm": row["arm"], "generated_artifact_bytes": bytes_written,
            "decision_sha256": hashed(folder / "final.json"),
            **replay_case(folder, reviewed[row["id"]]),
        })
    for matches in pair_cases.values():
        assert set(matches) == {"A", "B", "C"} and len(set(matches.values())) == 1
    return {
        "plan_sha256": plan_hashes["plan.json"], "matched_cases": len(pair_cases),
        "arm_counts": {arm: dict(metrics) for arm, metrics in sorted(outcomes.items())},
        "local_replays": len(burden), "case_measurements": burden,
    }


def paired_planning_power(n, discordance=0.32, favorable=0.75, alpha=0.05):
    power = 0.0
    for total in range(1, n + 1):
        favorable_count = total
        tail = 0.0
        while favorable_count >= 0:
            probability = comb(total, favorable_count) * 0.5**total
            if tail + probability > alpha:
                break
            tail += probability
            favorable_count -= 1
        alternative_tail = sum(
            comb(total, k) * favorable**k * (1 - favorable)**(total - k)
            for k in range(favorable_count + 1, total + 1)
        )
        power += comb(n, total) * discordance**total * (1 - discordance)**(n - total) * alternative_tail
    return power


def main():
    if not __debug__:
        raise RuntimeError("verification requires Python assertions")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE / "verification.json")
    arguments = parser.parse_args()
    result = {
        "scope": "separate checker and local replay under shared administration",
        "origin": verify_origin(),
        "agents": verify_agents(),
        "planning": {
            "zero_in_two_one_sided_95_upper": 1 - 0.05**0.5,
            "zero_in_sixty_one_sided_95_upper": 1 - 0.05**(1 / 60),
            "paired_power_at_80": paired_planning_power(80),
            "paired_power_at_98": paired_planning_power(98),
        },
    }
    arguments.out.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(f"Verified {result['origin']['verdict_checks']} P02 verdicts and {result['agents']['local_replays']} P03 replays")


if __name__ == "__main__":
    main()
