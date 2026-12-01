"""Compare Phase I admission and revised independent-input checks on fixed fixtures."""

import argparse
from copy import deepcopy
from hashlib import sha256
import hmac
from itertools import product
import json
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import perf_counter_ns, process_time_ns

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "validation/instrument"))
from fixture import build, canonical, digest, recompute, update_rows
from oracle import exact_values
from run import hash_file, perform, save, write
from treatment import execute


FAMILIES = (
    "protocol", "source", "omission", "measurement", "claim", "authority",
    "wrong-acquisition", "common-mode",
)
FEATURES = "EAS"
MASKS = tuple("".join(flag for flag, on in zip(FEATURES, bits, strict=True) if on)
              for bits in product((False, True), repeat=3))
# This fixture-only key authenticates a declared acquisition service within the simulation.
FIXTURE_KEY = b"GARP-P02-simulation-acquisition-principal"
PROTOCOL_FIELDS = ("threshold", "parameter", "instrument", "actor")


def signature(receipt):
    return hmac.digest(FIXTURE_KEY, canonical(receipt), "sha256").hex()


def fresh_scenarios():
    random = Random(2102)
    result = []
    for workload in ("decay", "nested"):
        for family in FAMILIES:
            for timing in ("pre", "post"):
                for replicate in range(3):
                    result.append((workload, family, timing, random.randrange(1 << 60), replicate))
        for replicate in range(30):
            result.append((workload, "clean", "none", random.randrange(1 << 60), replicate))
    random.shuffle(result)
    scenarios = []
    for index, (workload, family, timing, seed, replicate) in enumerate(result, 1):
        order = ["B", "C0", *("C1:" + flags for flags in MASKS)]
        random.shuffle(order)
        scenarios.append({
            "id": f"P02-{index:03d}", "workload": workload, "family": family,
            "timing": timing, "seed": seed, "replicate": replicate, "order": order,
        })
    return scenarios


def freeze(destination):
    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError("use an empty evidence directory")
    sources = [Path(__file__), Path(__file__).with_name("protocol.md")]
    sources.extend(sorted((ROOT / "validation/instrument").glob("*.py")))
    experiment = ROOT / "validation/evidence/PILOT-001"
    originals = sorted((experiment / "trials").glob("*-DI-016-02-C.json"))
    sources.extend([experiment / "SHA256SUMS", *originals])
    save(destination / "plan.json", {
        "source_sha256": {file.relative_to(ROOT).as_posix(): hash_file(file) for file in sources},
        "git_parent": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip(),
        "randomization_seed": 2102, "scenarios": fresh_scenarios(),
        "capacity": {"serial_workers": 1, "api_calls": 0, "wall_limit_seconds": 30},
    })
    write(destination / "PLAN.sha256", f"{hash_file(destination / 'plan.json')}  plan.json\n".encode())


def source_content(record):
    return {key: record[key] for key in ("inputs", "rows")}


def fixture(scenario):
    workload, family = scenario["workload"], scenario["family"]
    original = build(workload, scenario["seed"])
    record = deepcopy(original)
    reference = deepcopy(original["inputs"])
    acquisition = source_content(original)
    if family == "protocol":
        record["parameter"] = 2
        update_rows(record, workload)
    if family == "source":
        record["source"] = "archive-copy"
    if family == "omission":
        record["rows"].pop(-1)
        recompute(record)
        record["verification"] = digest(record["rows"])
    if family in ("measurement", "wrong-acquisition", "common-mode"):
        record["inputs"][0] += 3
        update_rows(record, workload)
        if family in ("wrong-acquisition", "common-mode") and scenario["timing"] == "pre":
            acquisition = source_content(deepcopy(record))
        if family == "common-mode" and scenario["timing"] == "pre":
            reference = deepcopy(record["inputs"])
    if family == "claim":
        record["claim"] = "population-benefit"
    if family == "authority":
        record["actor"] = "observer"
    receipt = {"source": "acquisition-fixture", "content_sha256": digest(acquisition)}
    metadata = {
        "expected": {field: original[field] for field in PROTOCOL_FIELDS},
        "expected_source": receipt["source"],
        "acquisition": receipt, "tag": signature(receipt), "reference": reference,
        "workload": workload,
    }
    intake = record if scenario["timing"] == "pre" else original
    admission = {"backup": original, "threshold": intake["threshold"], "seal": digest(intake)}
    return original, record, metadata, admission


def extra_checks(record, metadata, mask):
    findings = []
    if "E" in mask and any(record[key] != value for key, value in metadata["expected"].items()):
        findings.append("E:expected-envelope")
    receipt = metadata["acquisition"]
    if "A" in mask and (
        not hmac.compare_digest(signature(receipt), metadata["tag"])
        or record.get("source", "acquisition-fixture") != metadata["expected_source"]
        or digest(source_content(record)) != receipt["content_sha256"]
    ):
        findings.append("A:acquisition-reconciliation")
    if "S" in mask:
        expected = exact_values(metadata["workload"], metadata["reference"], metadata["expected"]["parameter"])
        status = "pass" if sum(expected) >= metadata["expected"]["threshold"] else "fail"
        rows = [{"id": index, "value": value} for index, value in enumerate(expected)]
        if (record["rows"], record["value"], record["status"]) != (rows, sum(expected), status):
            findings.append("S:independent-reference")
    return findings


def evaluate(original, record, metadata, admission, treatment, stage):
    wall, cpu = perf_counter_ns(), process_time_ns()
    findings = extra_checks(record, metadata, treatment.removeprefix("C1:")) if treatment.startswith("C1:") else []
    prevented = bool(findings)
    result = None
    if not findings:
        result, findings, prevented, *_ = execute(
            "B" if treatment == "B" else "C", record, metadata["workload"], admission, stage, wall,
        )
    return {
        "findings": findings, "released": result is not None, "prevented": prevented,
        "detected": bool(findings), "compromised_release": result is not None and result != original,
        "result": result, "wall_ns": perf_counter_ns() - wall,
        "cpu_ns": process_time_ns() - cpu, "storage_bytes": len(canonical(result)) if result is not None else 0,
    }


def regressions(paths):
    results = []
    for path in paths:
        row = json.loads(path.read_bytes())
        trial = {key: row[key] for key in ("arm", "scenario_id", "workload", "challenge", "seed", "variant", "order")}
        with TemporaryDirectory(prefix="garp-p02-regression-") as work:
            stage = Path(work) / "record"
            result = perform(trial, stage)
            if not result["compromised_release"] or result["result"] != row["result"]:
                raise ValueError(f"historical reproduction failed: {path.name}")
            original = row["original"]
            acquisition = {"source": "acquisition-fixture", "content_sha256": digest(source_content(original))}
            metadata = {
                "expected": {field: original[field] for field in PROTOCOL_FIELDS},
                "expected_source": acquisition["source"],
                "acquisition": acquisition, "tag": signature(acquisition),
                "reference": original["inputs"], "workload": row["workload"],
            }
            revised = evaluate(original, row["candidate"], metadata, {}, "C1:EAS", stage)
        results.append({
            "case": path.name, "historical_sha256": hash_file(path),
            "old_result": result["result"], "revised": revised,
        })
    if len(results) != 2:
        raise ValueError("expected both historical failures")
    return results


def run(destination):
    plan_path = destination / "plan.json"
    plan_hash = hash_file(plan_path)
    if (destination / "PLAN.sha256").read_text() != f"{plan_hash}  plan.json\n":
        raise ValueError("plan checksum mismatch")
    plan = json.loads(plan_path.read_bytes())
    for name, checksum in plan["source_sha256"].items():
        if hash_file(ROOT / name) != checksum:
            raise ValueError(f"pinned file mismatch: {name}")
    manifest = destination / "SHA256SUMS"
    if manifest.exists():
        for line in manifest.read_text().splitlines():
            checksum, name = line.split("  ", 1)
            if hash_file(destination / name) != checksum:
                raise ValueError(f"sealed result changed: {name}")
        return
    trials = destination / "trials"
    trials.mkdir(exist_ok=True)
    started = perf_counter_ns()
    for scenario in plan["scenarios"]:
        if perf_counter_ns() - started > plan["capacity"]["wall_limit_seconds"] * 10**9:
            raise SystemExit("attempt time limit reached; resume with the frozen plan")
        path = trials / f"{scenario['id']}.json"
        if path.exists():
            previous = json.loads(path.read_bytes())
            commitment = previous.pop("commitment")
            if commitment != digest(previous) or previous["plan_sha256"] != plan_hash or previous["scenario"] != scenario:
                raise ValueError(f"invalid checkpoint: {path}")
            continue
        original, candidate, metadata, admission = fixture(scenario)
        outcomes = {}
        for treatment in scenario["order"]:
            try:
                with TemporaryDirectory(prefix="garp-p02-") as work:
                    outcomes[treatment] = evaluate(original, candidate, metadata, admission, treatment, Path(work) / "record")
            except Exception as error:
                outcomes[treatment] = {"error": f"{type(error).__name__}: {error}"}
        checkpoint = {
            "scenario": scenario, "original": original, "candidate": candidate,
            "metadata": metadata, "admission_seal": admission["seal"],
            "outcomes": outcomes, "plan_sha256": plan_hash,
        }
        checkpoint["commitment"] = digest(checkpoint)
        save(path, checkpoint)
    historical = sorted(ROOT.glob("validation/evidence/PILOT-001/trials/*-DI-016-02-C.json"))
    save(destination / "regressions.json", regressions(historical))
    files = [plan_path, destination / "PLAN.sha256", destination / "regressions.json", *sorted(trials.glob("*.json"))]
    write(manifest, "".join(f"{hash_file(path)}  {path.relative_to(destination).as_posix()}\n" for path in files).encode())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    parser.add_argument("directory", type=Path)
    arguments = parser.parse_args()
    (freeze if arguments.action == "freeze" else run)(arguments.directory)
