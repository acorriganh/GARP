"""Reconcile accepted GARP observations and generate the resource table from retained receipts."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RECEIPTS = REPO / "redesign/operational/live/receipts/2026-12-02"
CONTINUATION = RECEIPTS.with_name("2026-12-03")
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


def observed_activity(admissions, returns, file):
    signatures = {
        "read_or_inventory": r"\b(rg|cat|sed|awk|find|ls)\b|read_text\(",
        "library_search_or_source_location": r"library\.py",
        "primary_pdf_read": r"read-page\.py|PdfReader",
        "numerical_computation": r"\b(statistics|math|itertools|numpy|variance|pval)\b|calculator\.py|analyze\.py",
        "integrity_check": r"hashlib|shasum|sha256",
        "mixed_governance_aid_command": r"garp-research-aid\.md",
    }
    return [{
        "stream_source": source(file, line), "tool_call_id": row["id"],
        "command_categories": [label for label, pattern in signatures.items() if re.search(pattern, command)],
        "admitted": row["admitted"], "return_observed": row["id"] in returns,
    } for line, row in admissions if (command := (row.get("input") or {}).get("command"))]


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


def arm_record(assignment, stage, outcome_id, key, decision, report, events, receipts=RECEIPTS):
    session = receipts / key["source_session"]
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
    admission_file = session / "admissions.jsonl"
    admissions = numbered(admission_file)
    returns = dict((item["id"], item) for _, item in numbered(session / "tool-results.jsonl"))
    governor_calls = [row for _, row in admissions if row["admitted"]
                      and "garp-research-aid.md" in (row.get("input") or {}).get("command", "")]
    path_failures = [line for line, row in event_rows if row.get("item", {}).get("type") == "command_execution"
                     and row["type"] == "item.completed" and "command not found:" in row["item"].get("aggregated_output", "")]
    results_in_cli = [row["item"] for _, row in event_rows if row["type"] == "item.completed"
                      and row.get("item", {}).get("type") == "command_execution"]
    receipt = read(session / "receipt.json")
    if decision and "endpoint" in decision:
        assessment = decision["endpoint"]
    elif decision and decision["agreed"]:
        assessment = decision["reviews"][0]["scientific_result"]
    else:
        assessment = None
    return {
        "arm": arm, "session_id": session.name, "outcome_id": outcome_id,
        "endpoint": assessment, "masked_assessment": {
            "reviews": decision["reviews"] if decision else [],
            "adjudication": decision.get("adjudication") if decision else None,
            "rubric": source(REPO / "redesign/reference/score.py")},
        "prompt": source(session / "prompt.txt"),
        "evidence_inputs": read(session / "inputs.json"), "input_manifest": source(session / "inputs.json"),
        "scientific_report": source(session / "scientific-memo.md"), "scientific_activity_review": report,
        "observed_command_activity": observed_activity(admissions, returns, admission_file),
        "model": sorted({row["model"] for _, row in admissions if row.get("model")}),
        "resources": {**usage, "controller_wall_seconds": receipt["wall_seconds"],
                      "tool_invocations_admitted": sum(row["admitted"] for _, row in admissions),
                      "tool_invocations_rejected": sum(not row["admitted"] for _, row in admissions),
                      "mixed_admissions_naming_governance_aid": len(governor_calls),
                      "mixed_admissions_with_return_receipt": sum(row["id"] in returns for row in governor_calls),
                      "recorded_shell_result_bytes": sum(len(row.get("aggregated_output", "").encode())
                                                         for row in results_in_cli),
                      "recorded_shell_result_count": len(results_in_cli),
                      "retained_bytes_at_receipt": receipt.get("retained_bytes_at_receipt"),
                      "path_failure_event_lines": path_failures,
                      "provider_usage_source": source(session / "events.jsonl", usage_line),
                      "wall_time_source": source(session / "receipt.json"),
                      "tool_admission_source": source(session / "admissions.jsonl")},
        "masking": {"explicit_treatment_cue_in_final_packet": key.get("potential_unmasking_cue"),
                    "masked_sha256": key.get("masked_sha256"), "residual_stylistic_inference_possible": True},
    }


def table(assignments):
    lines = ["| Evidence stage | Assignment | Arm | Input | Cached input | Uncached input | Output | Shell calls | Wall s | Valid |",
             "| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | --- |"]
    for assignment in assignments:
        for record in assignment["arms"]:
            r = record["resources"]
            label = assignment["stage"].replace("_", " ").capitalize()
            counts = [f'{r[key]:,}' for key in ("input_tokens", "cached_input_tokens", "uncached_input_tokens",
                                               "output_tokens", "tool_invocations_admitted")]
            endpoint = record["endpoint"]
            validity = None if endpoint is None else endpoint["valid_within_budget"]
            displayed = {True: "Yes", False: "No", None: "Unknown"}[validity]
            fields = [label, assignment["assignment_id"], record["arm"], *counts,
                      f'{r["controller_wall_seconds"]:.3f}', displayed]
            lines.append("| " + " | ".join(fields) + " |")
    return "\n".join(lines) + "\n"


def continued(events):
    assignments, statuses, registered = [], {}, set()
    vault = CONTINUATION / "vault"
    if not (vault / "cases.json").exists():
        return assignments, statuses
    stage = "enrolled_feasibility"
    keypath = vault / "assessment-key.json"
    decisionpath = vault / "assessment-result.json"
    outcome_keys = read(keypath) if keypath.exists() else {}
    assessment_record = read(decisionpath) if decisionpath.exists() else {}
    assessment = assessment_record.get("outcomes", {})
    assessor_sources = [source(CONTINUATION / session / "events.jsonl")
                        for session in assessment_record.get("initial_assessors", [])]
    by_session = {key["session"]: (oid, key) for oid, key in outcome_keys.items()}
    for case in read(vault / "cases.json"):
        folder = vault / case["directory"]
        report = HERE / "continued-results.md"
        report_ref = source(report) if report.exists() else None
        arms = []
        for arm in "AC":
            paths = sorted(CONTINUATION.glob(f'case-{case["ordinal"]:02d}-{arm}-*'))
            for path in paths:
                registered.add(path.name)
                if (path / "events.jsonl").exists() and (path / "receipt.json").exists() and not (
                        folder / f"issued-{arm}.json").exists():
                    collect_session(path, case["case_id"], stage, arm, events)
            receipt = folder / f"issued-{arm}.json"
            if not receipt.exists():
                continue
            session = read(receipt)["session"]
            oid, key = by_session.get(session, (None, {}))
            key = {**key, "source_session": session, "arm": arm}
            arms.append(arm_record(case["case_id"], stage, oid, key, assessment.get(oid), report_ref,
                                   events, receipts=CONTINUATION))
        statuses[case["ordinal"]] = (
            "assessed" if len(arms) == 2 and all(row["endpoint"] is not None for row in arms) else
            "completed_awaiting_assessment" if len(arms) == 2 else "incomplete" if arms else "unissued")
        if not arms:
            continue
        shared = [{k: v for k, v in row["evidence_inputs"].items()
                   if k not in {"assignment.md", "garp-research-aid.md"}} for row in arms]
        assert all(mount == shared[0] for mount in shared)
        assignments.append({"assignment_id": case["case_id"], "ordinal": case["ordinal"], "stage": stage,
                            "family": case["family"], "disposition": statuses[case["ordinal"]], "arms": arms,
                            "common_evidence": shared[0], "case_disposition_source": source(folder / "disposition.json"),
                            "masked_assessor_sources": assessor_sources,
                            "outcome_key_source": source(keypath) if keypath.exists() else None,
                            "decision_source": source(decisionpath) if decisionpath.exists() else None})
    for session in sorted(CONTINUATION.iterdir()):
        if not (session / "events.jsonl").is_file() or session.name in registered:
            continue
        if (session / "receipt.json").is_file():
            role = read(session / "receipt.json")["role"]
            collect_session(session, None, stage, role, events)
    return assignments, statuses


def feasibility_summary(assignments):
    observed = [item for item in assignments if item["stage"] == "enrolled_feasibility"]
    assessed = [{arm["arm"]: arm["endpoint"] for arm in item["arms"]} for item in observed
                if len(item["arms"]) == 2 and all(arm["endpoint"] is not None for arm in item["arms"])]
    groups = {"both_valid": 0, "A_only_valid": 0, "C_only_valid": 0, "neither_valid": 0, "unknown": 0}
    for pair in assessed:
        counts = tuple(pair[arm]["valid_within_budget"] for arm in "AC")
        key = {(True, True): "both_valid", (True, False): "A_only_valid",
               (False, True): "C_only_valid", (False, False): "neither_valid"}.get(counts, "unknown")
        groups[key] += 1
    fields = (*USAGE_FIELDS, "uncached_input_tokens", "tool_invocations_admitted", "controller_wall_seconds",
              "mixed_admissions_naming_governance_aid")
    totals = {}
    for arm in "AC":
        rows = [r["resources"] for item in observed for r in item["arms"] if r["arm"] == arm]
        totals[arm] = {"completed_sessions": len(rows),
                       "totals_on_observed_sessions": {key: round(sum(row[key] for row in rows
                                                                      if row[key] is not None), 3) for key in fields},
                       "uncached_plus_output_over_advisory_count": sum(
                           row["uncached_input_tokens"] + row["output_tokens"] > 12000 for row in rows
                           if row["uncached_input_tokens"] is not None and row["output_tokens"] is not None),
                       "confirmed_critical": sum(pair[arm]["confirmed_critical"] is True for pair in assessed)}
    return {"planned_pairs": 7, "observed_assignments": len(observed), "paired_assessments": len(assessed),
            "scientific_validity_patterns": groups, "arms": totals}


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
    added, statuses = continued(events)
    assignments.extend(added)
    slots = read(RECEIPTS / "enrollment-controller/slot-order.json")
    results = {
        "schema_version": 1, "study_id": "GARP-VAL-001", "first_session_date": "2026-12-02",
        "record_date": "2026-12-03",
        "scope": "Development and enrolled observations are separate evidence and have not been pooled.",
        "assignments": assignments,
        "enrolled_feasibility_summary": feasibility_summary(assignments),
        "enrolled_slots": [{"ordinal": i + 1, "family": family, "first_arm": arm,
                            "status": "accepted" if i == 0 else statuses.get(i + 1, "unissued")}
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
        "first_pair_integrity_review": source(HERE / "README.md"),
        "development_calibration_source": source(RECEIPTS / "calibration-result.json"),
        "continuation_receipt_manifest": source(CONTINUATION / "SHA256SUMS")
        if (CONTINUATION / "SHA256SUMS").is_file() else None,
    }
    (args.out / "results.json").write_text(json.dumps(results, indent=2, ensure_ascii=False) + "\n")
    (args.out / "execution.jsonl").write_text(
        "".join(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n" for event in events))
    (args.out / "resource-table.md").write_text(table(assignments))


if __name__ == "__main__":
    main()
