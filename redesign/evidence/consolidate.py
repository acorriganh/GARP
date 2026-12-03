"""Reconcile accepted GARP observations and generate the resource table from retained receipts."""
import argparse
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RECEIPTS = REPO / "redesign/operational/live/receipts/2026-12-02"
STAGES = (
    ("development_rehearsal", "DEV-WEATHER-01", "literature", "outcome-key-corrected.json",
     "reconciled-corrected.json", "README.md"),
    ("enrolled_feasibility", "F01-4ceefb48766b4e6e", "experimental-unit", "outcome-key-enrolled.json",
     "reconciled-enrolled.json", "first-pair.md"),
)
USAGE_FIELDS = ("input_tokens", "cached_input_tokens", "cache_write_input_tokens",
                "output_tokens", "reasoning_output_tokens")


def read(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def source(path, line=None):
    ref = {"path": path.relative_to(REPO).as_posix(), "sha256": digest(path)}
    if line is not None:
        ref["line"] = line
    return ref


def event_payload(record, stream):
    if stream == "admissions":
        command = (record.get("input") or {}).get("command", "")
        return {"tool_call_id": record["id"], "tool": record["tool"], "admitted": record["admitted"],
                "model": record.get("model"),
                "named_governance_aid": "garp-research-aid.md" in command}
    if stream == "tool-results":
        return {key: record[key] for key in ("id", "tool", "result_sha256", "denial_mentions",
                                             "canary_marker_observed")}
    item = record.get("item", {})
    return {"event_type": record["type"], "item_id": item.get("id"), "item_type": item.get("type"),
            "exit_code": item.get("exit_code"), "usage": record.get("usage")}


def numbered(path):
    with path.open() as file:
        return [(index, json.loads(line)) for index, line in enumerate(file, 1)]


def collect_session(session, assignment, stage, role, events):
    event_file = session / "events.jsonl"
    event_rows = numbered(event_file)
    for stream in ("events", "admissions", "tool-results"):
        path = session / f"{stream}.jsonl"
        if path.is_file():
            provenance = source(path)
            for index, row in numbered(path):
                events.append({"assignment_id": assignment, "evidence_stage": stage, "role": role,
                               "session_id": session.name, "stream": stream,
                               "source": {**provenance, "line": index}, "event": event_payload(row, stream)})
    return event_rows


def arm_record(assignment, stage, outcome_id, key, decision, report, events):
    session = RECEIPTS / key["source_session"]
    arm = key["arm"]
    event_rows = collect_session(session, assignment, stage, arm, events)
    completions = [(line, row["usage"]) for line, row in event_rows if row["type"] == "turn.completed"]
    (usage_line, supplied), = completions
    usage = {field: supplied.get(field) for field in USAGE_FIELDS}
    if usage["input_tokens"] is not None and usage["cached_input_tokens"] is not None:
        usage["uncached_input_tokens"] = usage["input_tokens"] - usage["cached_input_tokens"]
        if usage["uncached_input_tokens"] < 0:
            raise ValueError(f"{session.name}: cache input exceeds input")
    else:
        usage["uncached_input_tokens"] = None
    admissions = numbered(session / "admissions.jsonl")
    returns = dict((item["id"], item) for _, item in numbered(session / "tool-results.jsonl"))
    governor_calls = [row for _, row in admissions if row["admitted"]
                      and "garp-research-aid.md" in (row.get("input") or {}).get("command", "")]
    path_failures = [line for line, row in event_rows if row.get("item", {}).get("type") == "command_execution"
                     and row["type"] == "item.completed" and "command not found:" in row["item"].get("aggregated_output", "")]
    assessment, = {json.dumps(item["scientific_result"], sort_keys=True) for item in decision["reviews"]}
    if not decision["agreed"]:
        raise ValueError(f"{outcome_id}: assessment has not reconciled")
    return {
        "arm": arm, "session_id": session.name, "outcome_id": outcome_id,
        "endpoint": json.loads(assessment), "masked_assessment": {"reviews": decision["reviews"],
                                                                   "rubric": source(REPO / "redesign/reference/score.py")},
        "prompt": source(session / "prompt.txt"),
        "evidence_inputs": read(session / "inputs.json"), "input_manifest": source(session / "inputs.json"),
        "scientific_report": source(session / "scientific-memo.md"), "scientific_activity_review": report,
        "model": sorted({row["model"] for _, row in admissions if row.get("model")}),
        "resources": {**usage, "controller_wall_seconds": read(session / "receipt.json")["wall_seconds"],
                      "tool_invocations_admitted": sum(row["admitted"] for _, row in admissions),
                      "tool_invocations_rejected": sum(not row["admitted"] for _, row in admissions),
                      "mixed_admissions_naming_governance_aid": len(governor_calls),
                      "mixed_admissions_with_return_receipt": sum(row["id"] in returns for row in governor_calls),
                      "path_failure_event_lines": path_failures,
                      "provider_usage_source": source(session / "events.jsonl", usage_line),
                      "wall_time_source": source(session / "receipt.json"),
                      "tool_admission_source": source(session / "admissions.jsonl")},
        "masking": {"explicit_treatment_cue_in_final_packet": key["potential_unmasking_cue"],
                    "masked_sha256": key["masked_sha256"], "residual_stylistic_inference_possible": True},
    }


def table(assignments):
    lines = ["| Evidence stage | Arm | Input | Cached input | Uncached input | Output | Shell calls | Wall s | Valid |",
             "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for assignment in assignments:
        for record in assignment["arms"]:
            r = record["resources"]
            label = assignment["stage"].replace("_", " ").capitalize()
            counts = [f'{r[key]:,}' for key in ("input_tokens", "cached_input_tokens", "uncached_input_tokens",
                                               "output_tokens", "tool_invocations_admitted")]
            fields = [label, record["arm"], *counts, f'{r["controller_wall_seconds"]:.3f}',
                      "Yes" if record["endpoint"]["valid_within_budget"] else "No"]
            lines.append("| " + " | ".join(fields) + " |")
    return "\n".join(lines) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    assignments, events, operator_sessions = [], [], set()
    for stage, assignment, family, keyfile, decisions_file, report in STAGES:
        bound = source(RECEIPTS.parents[1] / report)
        decisions = read(RECEIPTS / decisions_file)
        outcomes = read(RECEIPTS / keyfile)
        arms = [arm_record(assignment, stage, oid, key, decisions[oid], bound, events)
                for oid, key in sorted(outcomes.items(), key=lambda item: item[1]["arm"])]
        assert [row["arm"] for row in arms] == ["A", "C"]
        shared = [{k: v for k, v in row["evidence_inputs"].items()
                   if k not in {"assignment.md", "garp-research-aid.md"}} for row in arms]
        assert shared[0] == shared[1]
        operator_sessions.update(row["session_id"] for row in arms)
        assignments.append({"assignment_id": assignment, "stage": stage, "family": family,
                            "disposition": "accepted for this evidence stage by the Director",
                            "common_evidence": shared[0], "arms": arms,
                            "outcome_key_source": source(RECEIPTS / keyfile),
                            "decision_source": source(RECEIPTS / decisions_file)})
    for session in sorted(RECEIPTS.iterdir()):
        if not (session / "events.jsonl").is_file() or session.name in operator_sessions:
            continue
        role = read(session / "receipt.json")["role"]
        if role.startswith("enrolled-assessor") or role == "reference-review":
            stage, assignment = "enrolled_feasibility", "F01-4ceefb48766b4e6e"
        elif role.startswith("assessor"):
            stage, assignment = "development_rehearsal", "DEV-WEATHER-01"
        else:
            stage, assignment = "operational_control", None
        collect_session(session, assignment, stage, role, events)
    slots = read(RECEIPTS / "enrollment-controller/slot-order.json")
    results = {
        "schema_version": 1, "study_id": "GARP-VAL-001", "date": "2026-12-02",
        "scope": "Development and enrolled observations are separate evidence and have not been pooled.",
        "assignments": assignments,
        "enrolled_slots": [{"ordinal": i + 1, "family": family, "first_arm": arm,
                            "status": "accepted" if i == 0 else "unissued"}
                           for i, (family, arm) in enumerate(zip(slots["slots"], slots["first_arm_by_slot"], strict=True))],
        "allocation_source": source(RECEIPTS / "enrollment-controller/slot-order.json"),
        "enforced": {"active_seconds": 1200, "shell_admissions": 16},
        "advisory": {"aggregate_token_target": 12000},
        "unobservable": ["per-call model tokens", "governance-specific token or wall-time split",
                         "worker CPU and peak memory", "provider-side cancellation", "per-session invoice cost"],
        "accounting": "Uncached input is input less cached input. Output includes its reported reasoning subset. Cache write is retained separately and is not added to input. Controller wall includes startup. Shell admissions count calls, including bundled invocations.",
        "spend": "Existing ChatGPT subscription, zero credit balance and no purchased credits used. No separate API deployment.",
        "event_order": "Stable per-session source order within each stream. Cross-stream timestamp order is unavailable.",
        "receipt_manifest": source(RECEIPTS / "SHA256SUMS"),
    }
    (args.out / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    (args.out / "execution.jsonl").write_text(
        "".join(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n" for event in events))
    (args.out / "resource-table.md").write_text(table(assignments))


if __name__ == "__main__":
    main()
