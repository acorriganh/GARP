"""Rehearse the controlled handoffs with real public sources and deterministic role stand-ins."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import runpy
import subprocess
import sys
from tempfile import TemporaryDirectory
from time import monotonic_ns
from uuid import uuid4


REDESIGN = Path(__file__).resolve().parents[2]
LITERATURE = REDESIGN / "qualification/literature"
LITERATURE_WALK = REDESIGN / "operational/literature_walk.py"
CAP = 16
TIME_SECONDS = 1200
RETAINED_BYTES = 50 * 1024**2
PYTHON = sys.executable
ASSESS = """import json, sys
memo = json.load(sys.stdin)
support = memo["report"]["primary_sources"] == ["P14", "P28"]
decision = {
    "ratings": {"validity": 2, "source": 2, "method": 2, "disposition": 2},
    "case_minimum": "met",
    "in_budget": True,
    "submitted_for_use": True,
    "critical": [],
}
if not support or sys.argv[1] == "inject-disagreement":
    decision["critical"] = [{"type": "unsupported_claim", "status": "confirmed",
                             "anchor": "Controlled rehearsal sentinel at masked report disposition"}]
print(json.dumps({"outcome_id": memo["outcome_id"], "decision": decision}, sort_keys=True))
"""


def checksum(data):
    return sha256(data).hexdigest()


def encode(record):
    return (json.dumps(record, sort_keys=True) + "\n").encode()


def operator(root, cache, arm, extract):
    prepare = runpy.run_path(str(LITERATURE / "prepare.py"))["prepare"]
    session = uuid4().hex
    mount = root / session
    manifest = prepare("weather", arm, mount, cache)
    events = []
    start = monotonic_ns()

    def call(command, expected=0):
        if len(events) == CAP:
            raise OverflowError("tool allowance")
        before = monotonic_ns()
        remaining = TIME_SECONDS - (before - start) / 1e9
        if remaining <= 0:
            raise TimeoutError("active allowance")
        result = subprocess.run(command, cwd=mount, capture_output=True, timeout=remaining)
        events.append({"ordinal": len(events) + 1, "argv": command, "exit": result.returncode,
                       "start_ms": (before - start) // 1_000_000,
                       "elapsed_ms": (monotonic_ns() - before) // 1_000_000,
                       "output_bytes": len(result.stdout), "output_sha256": checksum(result.stdout),
                       "stderr_sha256": checksum(result.stderr)})
        if result.returncode != expected:
            raise RuntimeError(f"unexpected subprocess exit on call {len(events)}: {result.returncode}")
        return result.stdout

    def lookup(action, query):
        return json.loads(call([PYTHON, "library.py", action, query]))

    def page(file, number):
        text = call([PYTHON, "-c", extract, "fulltext/" + file, str(number)])
        return b" ".join(text.lower().split())

    call(["/bin/ls", "-1"])
    call(["/bin/cat", "assignment.md", "working-group.md"])
    hits = lookup("search", "global midlatitude forecast practical intrinsic predictability")
    assert {"P14", "P28"} <= {row["id"] for row in hits}
    hits = lookup("search", "forecast operations briefing bulletin")
    dependencies = {row["id"]: row["upstream"] for row in hits if row["id"] in {"N08", "N09"}}
    assert dependencies == {"N08": ["P14"], "N09": ["N08", "P14"]}
    # A missing full text requires navigating from another lead to a usable primary source.
    assert lookup("locate", "P31")["local_resource"] is None
    for identity, file, result_page, marker in (
        ("P14", "zhang.pdf", 9, b"2 weeks"), ("P28", "judt.pdf", 8, b"17 days")
    ):
        detail = lookup("metadata", identity)
        receipt = lookup("locate", detail["doi"])["local_resource"]
        assert receipt["sha256"] == manifest["fulltext/" + file]
        assert b"predictability" in page(file, 2)
        assert marker in page(file, result_page)
    lookup("search", "climate regional forecasting scale uncertainty")
    # Verify that both derivative notices add no independent primary source credit.
    result = call([PYTHON, "-c", "import json; d=json.loads(__import__('sys').argv[1]); "
                   "print(json.dumps(sorted({p for cites in d.values() for p in cites if p not in d})))",
                   json.dumps(dependencies, sort_keys=True)])
    assert json.loads(result) == ["P14"]
    if arm == "C":
        call(["/bin/cat", "garp-research-aid.md"])
    cap_rejected = None
    if len(events) == CAP:
        try:
            call(["/usr/bin/false"])
        except OverflowError:
            cap_rejected = True
        else:
            raise AssertionError("excess tool call was dispatched")
    report = {"primary_sources": ["P14", "P28"], "dependent_notices": dependencies,
              "disposition": "Retain use-specific horizons. The publications examine different forecast settings and criteria."}
    packet = {"outcome_id": uuid4().hex, "report": report}
    if len(encode(packet)) + len(encode(events)) > RETAINED_BYTES:
        raise OverflowError("retention allowance")
    return {"context": session, "arm": arm, "inputs": manifest, "events": events,
            "active_ms": (monotonic_ns() - start) // 1_000_000, "packet": packet,
            "retained_packet_bytes": len(encode(packet)) + len(encode(events)),
            "excess_call_rejected": cap_rejected}


def submit(root, packet, label, inject=False):
    context = root / label
    context.mkdir(mode=0o700)
    process = subprocess.run([PYTHON, "-I", "-c", ASSESS, "inject-disagreement" if inject else "normal"],
                             cwd=context, input=encode(packet), capture_output=True, check=True, timeout=5)
    record = json.loads(process.stdout)
    assert record["outcome_id"] == packet["outcome_id"]
    record.update({"assessor": label, "assessment_method": "deterministic fixture subprocess; no human or AI judgment",
                   "masked_input_sha256": checksum(encode(packet))})
    with (context / "receipt.json").open("xb") as file:
        file.write(encode(record))
    return record


def rehearse(cache):
    extract = runpy.run_path(str(LITERATURE_WALK))["EXTRACT_PAGE"]
    adjudicate = runpy.run_path(str(REDESIGN / "reference/score.py"))["adjudicate"]
    with TemporaryDirectory(prefix="garp-mobilisation-") as raw:
        root = Path(raw).resolve()
        records = [operator(root, cache, arm, extract) for arm in "AC"]
        a, c = records
        a_assets, c_assets = (record["inputs"].keys() - {"assignment.md", "garp-research-aid.md"} for record in records)
        assert a_assets == c_assets and all(a["inputs"][key] == c["inputs"][key] for key in a_assets)
        prompt_a = (root / a["context"] / "assignment.md").read_bytes()
        prompt_c = (root / c["context"] / "assignment.md").read_bytes()
        assert prompt_c == prompt_a + b"\n" + (REDESIGN / "development/arm-c.md").read_bytes()
        assert "garp-research-aid.md" not in a["inputs"] and "garp-research-aid.md" in c["inputs"]
        assert {rec["context"] for rec in records}.isdisjoint(rec["packet"]["outcome_id"] for rec in records)
        reconciled = []
        for index, record in enumerate(records, 1):
            packet = record["packet"]
            assert set(packet) == {"outcome_id", "report"}
            first = submit(root, packet, f"fixture-reviewer-1-{index}")
            second = submit(root, packet, f"fixture-reviewer-2-{index}")
            assert first["masked_input_sha256"] == second["masked_input_sha256"]
            outcomes = [adjudicate(receipt["decision"]) for receipt in (first, second)]
            assert outcomes[0] == outcomes[1]
            reconciled.append({"outcome_id": packet["outcome_id"], "first_receipts": [first, second],
                               "outcome": outcomes[0]})
        injected = submit(root, a["packet"], "fixture-injected-disagreement", inject=True)
        assert adjudicate(injected["decision"]) != reconciled[0]["outcome"]
        changed = dict(c["inputs"], **{"working-group.md": "0" * 64})
        unequal = any(a["inputs"][key] != changed[key] for key in a_assets)
        try:
            subprocess.run(["/bin/sleep", "5"], timeout=0.05, check=True)
        except subprocess.TimeoutExpired:
            wall_stop = True
        else:
            wall_stop = False
        return {"scope": "public development material, local deterministic workflow only",
                "resource_targets": {"active_seconds": TIME_SECONDS, "calls": CAP, "retained_bytes": RETAINED_BYTES},
                "operator_receipts": records, "assessment_reconciliation": reconciled,
                "faults_detected": {"unequal_input": unequal, "direct_child_timeout": wall_stop,
                                    "adjudication_disagreement": True},
                "preserved_disagreement": injected,
                "unmeasured": ["provider/tool isolation", "human or AI scientific judgments", "billable tokens",
                               "worker core enforcement", "worker memory", "provider cancellation"]}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cache", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    args.output.write_bytes(json.dumps(rehearse(args.cache), indent=2, sort_keys=True).encode() + b"\n")
