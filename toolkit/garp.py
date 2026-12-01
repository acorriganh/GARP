#!/usr/bin/env python3
"""Model-independent local research records and release eligibility checks."""

import argparse
from datetime import datetime, timezone
import fcntl
from hashlib import file_digest as stream_digest, sha256
import json
from pathlib import Path
import re
import sys
from tempfile import NamedTemporaryFile


FIELDS = {
    "protocol": {"scope": str, "revision": str, "status": str},
    "authority": {"principal": str, "role": str, "scope": str, "status": str, "expires": str},
    "attempt": {"protocol": str, "authority": str, "status": str},
    "evidence": {"attempt": str, "manifest": str, "manifest_sha256": str, "origin": str},
    "deviation": {"scope": str, "description": str, "status": str, "severity": str},
    "capa": {"deviation": str, "action": str, "status": str, "verification": str},
    "change": {"protocol": str, "predecessor": str, "impact": str, "status": str},
    "qualification": {"scope": str, "instrument": str, "evidence": str, "status": str},
    "claim": {
        "scope": str, "protocol": str, "evidence": str, "qualification": str, "authority": str,
        "instrument": str, "text": str,
    },
    "hold": {"scope": str, "status": str, "reason": str},
}
STATES = {
    "protocol": {"draft", "approved", "withdrawn"},
    "authority": {"active", "revoked"},
    "attempt": {"passed", "failed", "partial", "refused"},
    "deviation": {"open", "investigating", "closed"},
    "capa": {"open", "verified", "closed"},
    "change": {"proposed", "approved", "rejected"},
    "qualification": {"qualified", "held", "failed"},
    "hold": {"active", "lifted"},
}
REFERENCES = {
    "attempt": {"protocol": "protocol", "authority": "authority"},
    "evidence": {"attempt": "attempt"},
    "capa": {"deviation": "deviation"},
    "change": {"protocol": "protocol"},
    "qualification": {"evidence": "evidence"},
    "claim": {"protocol": "protocol", "evidence": "evidence", "qualification": "qualification", "authority": "authority"},
}
IDENTIFIER = re.compile(r"[A-Z0-9][A-Z0-9._-]{0,79}\Z")
SHA256 = re.compile(r"[0-9a-f]{64}\Z")
ZERO = "0" * 64


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(value):
    return sha256(canonical(value)).hexdigest()


def file_digest(path):
    with path.open("rb") as stream:
        return stream_digest(stream, 'sha256').hexdigest()


def read(path):
    return json.loads(path.read_bytes())


def timestamp(value):
    instant = datetime.fromisoformat(value)
    if instant.tzinfo is None:
        raise ValueError("use a timestamp with an explicit UTC offset")
    return instant.astimezone(timezone.utc)


def validate(kind, data):
    if not isinstance(data, dict):
        raise ValueError("record must be a JSON object")
    for field, expected in FIELDS[kind].items():
        value = data.get(field)
        if type(value) is not expected or not value.strip():
            raise ValueError(f"{kind}.{field} requires a nonempty string")
    if kind in STATES and data["status"] not in STATES[kind]:
        raise ValueError(f"{kind}.status is outside the schema")
    if kind == "authority":
        timestamp(data["expires"])
    if kind == "evidence" and not SHA256.fullmatch(data["manifest_sha256"]):
        raise ValueError("evidence.manifest_sha256 requires the exact SHA-256 digest")
    if kind == "deviation" and data["severity"] not in {"minor", "material", "critical"}:
        raise ValueError("deviation severity must be minor, material or critical")


def local_file(root, name):
    root = root.resolve()
    if not name or Path(name).is_absolute():
        raise ValueError(f"expected a project-relative path: {name}")
    relative = Path(name)
    if ".." in relative.parts or relative.parts[:1] == (".garp",):
        raise ValueError(f"unsupported artifact path: {name}")
    path = root / relative
    if not path.resolve().is_relative_to(root) or not path.is_file():
        raise ValueError(f"file absent or outside project: {name}")
    return path


def verify_manifest(root, name):
    manifest = local_file(root, name)
    value = read(manifest)
    if not isinstance(value, dict) or set(value) != {"sha256"} or not isinstance(value["sha256"], dict) or not value["sha256"]:
        raise ValueError("invalid or empty manifest")
    for member, checksum in value["sha256"].items():
        if not isinstance(checksum, str) or not SHA256.fullmatch(checksum):
            raise ValueError(f"invalid digest for {member}")
        if file_digest(local_file(root, member)) != checksum:
            raise ValueError(f"manifest mismatch: {member}")
    return {"verified": len(value["sha256"]), "manifest_sha256": file_digest(manifest)}


def atomic_write(path, data):
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temporary = Path(stream.name)
        try:
            stream.write(data)
            stream.flush()
            temporary.replace(path)
        finally:
            temporary.unlink(missing_ok=True)


class Registry:
    def __init__(self, root):
        self.root = root.resolve()
        self.store = self.root / ".garp"
        self.journal = self.store / "records.json"

    def initialize(self):
        self.store.mkdir()
        (self.store / "lock").touch()
        atomic_write(self.journal, b"[]\n")

    def snapshot(self):
        rows = read(self.journal)
        if not isinstance(rows, list):
            raise ValueError("registry must contain a list of events")
        previous = ZERO
        current = {}
        for row in rows:
            event = dict(row)
            recorded = event.pop("sha256")
            if event["previous"] != previous or digest(event) != recorded:
                raise ValueError("registry history commitment mismatch")
            kind, identifier = event["kind"], event["id"]
            prior = current.get((kind, identifier))
            if not IDENTIFIER.fullmatch(identifier) or event["revision"] != (prior["revision"] + 1 if prior else 1):
                raise ValueError("registry identifier or revision mismatch")
            timestamp(event["recorded_at"])
            validate(kind, event["data"])
            expected = self.dependencies(current, kind, event["data"])
            if event["bindings"] != expected:
                raise ValueError(f"{kind} {identifier} has invalid record bindings")
            current[(kind, identifier)] = row
            previous = recorded
        return rows, current

    @staticmethod
    def dependencies(current, kind, data):
        bound = {}
        for field, category in REFERENCES.get(kind, {}).items():
            related = current.get((category, data[field]))
            if related is None:
                raise ValueError(f"missing referenced {category}: {data[field]}")
            bound[field] = related["sha256"]
        return bound

    def append(self, kind, identifier, data, revise=False):
        validate(kind, data)
        with (self.store / "lock").open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            rows, current = self.snapshot()
            if kind == "deviation" and not revise:
                number = 1 + sum(key[0] == "deviation" for key in current)
                identifier = f"DEV-{number:06d}"
            if not IDENTIFIER.fullmatch(identifier or ""):
                raise ValueError("use a valid record ID")
            prior = current.get((kind, identifier))
            if bool(prior) != revise:
                raise ValueError("use explicit revision for an existing record; use add for a new ID")
            event = {
                "kind": kind, "id": identifier, "revision": prior["revision"] + 1 if prior else 1,
                "previous": rows[-1]["sha256"] if rows else ZERO,
                "recorded_at": datetime.now(timezone.utc).isoformat(), "data": data,
                "bindings": self.dependencies(current, kind, data),
            }
            event["sha256"] = digest(event)
            atomic_write(self.journal, canonical([*rows, event]) + b"\n")
        return event

    def eligibility(self, identifier, when):
        _, records = self.snapshot()
        claim_record = records.get(("claim", identifier))
        if claim_record is None:
            raise ValueError(f"claim not found: {identifier}")
        claim = claim_record["data"]
        protocol = records[("protocol", claim["protocol"])]["data"]
        evidence = records[("evidence", claim["evidence"])]["data"]
        qualification = records[("qualification", claim["qualification"])]["data"]
        authority = records[("authority", claim["authority"])]["data"]
        attempt = records[("attempt", evidence["attempt"])]["data"]
        scope = claim["scope"]
        reasons = []
        dependencies = (
            records[("evidence", claim["evidence"])], records[("qualification", claim["qualification"])],
            records[("attempt", evidence["attempt"])], claim_record,
        )
        for entry in dependencies:
            if entry["bindings"] != self.dependencies(records, entry["kind"], entry["data"]):
                reasons.append(f"stale referenced identity in {entry['kind']} {entry['id']}")
        attempt_authority = records[("authority", attempt["authority"])]["data"]
        execution_time = timestamp(records[("attempt", evidence["attempt"])]["recorded_at"])
        if attempt_authority["status"] != "active" or attempt_authority["scope"] != scope or (
            timestamp(attempt_authority["expires"]) <= execution_time
        ):
            reasons.append("execution authority is inactive, expired, or out of scope")
        if protocol["status"] != "approved" or protocol["scope"] != scope:
            reasons.append("protocol is inactive or mismatched")
        if (authority["status"] != "active" or authority["role"] != "release-reviewer"
                or authority["scope"] != scope or timestamp(authority["expires"]) <= when):
            reasons.append("release authority is absent, inactive, expired, or out of scope")
        if (
            qualification["status"] != "qualified" or qualification["scope"] != scope
            or qualification["instrument"] != claim["instrument"] or qualification["evidence"] != claim["evidence"]
        ):
            reasons.append("qualification commitment or scope is mismatched")
        if attempt["status"] != "passed" or attempt["protocol"] != claim["protocol"]:
            reasons.append("evidence attempt is incomplete or bound to another protocol")
        try:
            receipt = verify_manifest(self.root, evidence["manifest"])
            if receipt["manifest_sha256"] != evidence["manifest_sha256"]:
                reasons.append("evidence manifest identity changed")
        except (ValueError, KeyError, OSError) as error:
            reasons.append(str(error))
        for (kind, record_id), entry in records.items():
            body = entry["data"]
            if body.get("scope") not in {scope, "*"}:
                continue
            if kind == "hold" and body["status"] == "active":
                reasons.append(f"active hold {record_id}")
            if kind == "deviation" and body["status"] != "closed" and body["severity"] in {"material", "critical"}:
                reasons.append(f"open material deviation {record_id}")
        return {"claim": identifier, "claim_record_sha256": claim_record["sha256"], "eligible": not reasons,
                "reasons": reasons, "evaluated_at": when.isoformat(), "mode": "local advisory"}


def cli():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path.cwd())
    commands = parser.add_subparsers(dest="action", required=True)
    for action in ("init", "status", "audit", "schema"):
        commands.add_parser(action)
    for action in ("add", "revise"):
        command = commands.add_parser(action)
        command.add_argument("kind", choices=FIELDS)
        command.add_argument("data", type=Path, help="JSON object")
        command.add_argument("--id")
    command = commands.add_parser("manifest")
    command.add_argument("files", nargs="+")
    command = commands.add_parser("verify")
    command.add_argument("path")
    command = commands.add_parser("release")
    command.add_argument("claim")
    command.add_argument("--at", help="offset-aware expiry comparison against the current registry")
    args = parser.parse_args()
    registry = Registry(args.root)
    try:
        if args.action == "init":
            registry.initialize()
            result = {"initialized": True}
        elif args.action in {"add", "revise"}:
            result = registry.append(args.kind, args.id, read(args.data), args.action == "revise")
        elif args.action == "manifest":
            result = {"sha256": {name: file_digest(local_file(registry.root, name)) for name in sorted(set(args.files))}}
        elif args.action == "verify":
            result = verify_manifest(registry.root, args.path)
        elif args.action == "release":
            result = registry.eligibility(args.claim, timestamp(args.at) if args.at else datetime.now(timezone.utc))
        elif args.action == "schema":
            result = {kind: {"required": sorted(fields), "states": sorted(STATES.get(kind, ())),
                             "references": REFERENCES.get(kind, {})} for kind, fields in FIELDS.items()}
        else:
            rows, current = registry.snapshot()
            result = {"events": len(rows), "tip_sha256": rows[-1]["sha256"] if rows else ZERO,
                      "records": {kind: sum(key[0] == kind for key in current) for kind in FIELDS},
                      "open_deviations": sum(k == "deviation" and row["data"]["status"] != "closed"
                                             for (k, _), row in current.items())}
            if args.action == "audit":
                result["issues"] = []
                for (kind, identifier), row in current.items():
                    data = row["data"]
                    if kind == "evidence":
                        try:
                            matched = verify_manifest(registry.root, data["manifest"])["manifest_sha256"]
                            if matched != data["manifest_sha256"]:
                                raise ValueError("evidence manifest identity changed")
                        except (ValueError, OSError) as error:
                            result["issues"].append({"id": identifier, "issue": str(error)})
        print(json.dumps(result, indent=2, sort_keys=True, allow_nan=False))
        return 2 if (args.action == "release" and not result["eligible"]) or result.get("issues") else 0
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(cli())
