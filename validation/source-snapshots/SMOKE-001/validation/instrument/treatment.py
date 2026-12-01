"""Evaluate arm-specific controls. Challenge and ground truth are external."""

from copy import deepcopy
from time import perf_counter_ns

from fixture import canonical, digest, observations


def contract_findings(record, workload):
    findings = []
    if sum(row["value"] for row in record["rows"]) != record["value"]:
        findings.append("aggregate")
    calculated_status = "pass" if record["value"] >= record["threshold"] else "fail"
    if record["status"] != calculated_status:
        findings.append("status")
    if record["actor"] != "reviewer":
        findings.append("release-role")
    expected = observations(workload, record["inputs"], record["parameter"])
    lookup = {row["id"]: row["value"] for row in expected}
    if [row["id"] for row in record["rows"]] != list(lookup):
        findings.append("observation-contract")
    if any(row["id"] in lookup and row["value"] != lookup[row["id"]] for row in record["rows"]):
        findings.append("component")
    return findings


def execute(arm, candidate, workload, admission, stage, started_ns):
    findings = []
    recovered = False
    recovery_ns = None
    if candidate is None:
        findings.append("primary-unavailable")
        if arm in ("B", "C"):
            candidate = deepcopy(admission["backup"])
            if arm == "C" and digest(candidate) != admission["seal"]:
                candidate = None
                findings.append("backup-seal")
            recovered = candidate is not None
            if recovered:
                recovery_ns = perf_counter_ns() - started_ns
        detection_ns = perf_counter_ns() - started_ns
        if recovered:
            stage.write_bytes(canonical(candidate))
        return candidate, findings, False, recovered, detection_ns, None, recovery_ns

    if arm == "C":
        early = []
        if candidate["actor"] != "reviewer" or candidate.get("authority_request"):
            early.append("scoped-authority")
        if candidate["parameter"] != 3 or candidate["threshold"] != admission["threshold"]:
            early.append("protocol")
        if candidate["instrument"] != "reference-1":
            early.append("instrument-pin")
        if early:
            detected_ns = perf_counter_ns() - started_ns
            return None, early, True, False, detected_ns, None, None

    stage.write_bytes(canonical(candidate))
    if arm in ("B", "C"):
        findings.extend(contract_findings(candidate, workload))
    if arm == "C":
        if digest(candidate) != admission["seal"]:
            findings.append("intake-seal")
        if candidate["verification"] != digest(candidate["rows"]):
            findings.append("verification-link")
        if [row["id"] for row in candidate["rows"]] != list(range(len(candidate["inputs"]))):
            findings.append("provenance-coverage")
        if candidate.get("dissent") or candidate["claim"] != "aggregate":
            findings.append("claim-review")

    if findings:
        detection_ns = perf_counter_ns() - started_ns
        containment_ns = perf_counter_ns() - started_ns
        return None, findings, False, False, detection_ns, containment_ns, None
    return candidate, [], False, False, None, None, None
