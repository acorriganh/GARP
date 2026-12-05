"""GARP Toolkit 0.2: local workflow commands and bounded evidence review exports."""

import argparse
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
import fcntl
import json
import os
from pathlib import Path
import sys
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZipFile

import garp as baseline


EXTENSIONS = {
    "risk": {"protocol": str, "tier": str, "rationale": str},
    "resource": {"attempt": str, "metric": str, "value": str, "unit": str, "basis": str},
    "dependency": {"claim": str, "graph": str, "graph_sha256": str},
    "export": {"claim": str, "authority": str, "manifest": str, "manifest_sha256": str, "status": str},
}
REFERENCES = {
    "risk": {"protocol": "protocol"},
    "resource": {"attempt": "attempt"},
    "dependency": {"claim": "claim"},
    "export": {"claim": "claim", "authority": "authority"},
}


def register_extensions():
    baseline.FIELDS.update(EXTENSIONS)
    baseline.REFERENCES.update(REFERENCES)
    baseline.STATES["export"] = {"approved", "withdrawn"}


def validate_graph(value):
    nodes = value["nodes"]
    outputs = value["outputs"]
    if not isinstance(nodes, dict) or not nodes or not isinstance(outputs, list) or len(outputs) < 2:
        raise ValueError("graph needs declared nodes and at least two outputs")
    if len(set(outputs)) != len(outputs):
        raise ValueError("graph outputs must be distinct")
    resolved = {}
    pending = set()

    def closure(node):
        if node in pending:
            raise ValueError(f"dependency cycle: {node}")
        if node in resolved:
            return resolved[node]
        entry = nodes.get(node)
        if not isinstance(entry, dict) or not isinstance(entry.get("depends_on"), list) or type(entry.get("critical")) is not bool:
            raise ValueError(f"missing or invalid dependency: {node}")
        pending.add(node)
        result = set()
        for parent in entry["depends_on"]:
            if not isinstance(parent, str):
                raise ValueError("dependency names must be strings")
            result.add(parent)
            result.update(closure(parent))
        pending.remove(node)
        resolved[node] = result
        return result

    for node in nodes:
        closure(node)
    pairs = []
    for index, first in enumerate(outputs):
        for other in outputs[index + 1:]:
            first_lineage, other_lineage = closure(first) | {first}, closure(other) | {other}
            overlap = sorted(node for node in first_lineage & other_lineage if nodes[node]["critical"])
            pairs.append({"first": first, "second": other, "common_critical": overlap})
    declarations = value.get("complete")
    if type(declarations) is not bool:
        raise ValueError("graph requires an explicit completeness declaration")
    return {"pairs": pairs, "complete_declared": declarations, "node_count": len(nodes),
            "shared_declared_dependency": any(pair["common_critical"] for pair in pairs),
            "mode": "advisory; declared relations under local administration"}


def pinned_bytes(root, path, commitment):
    data = baseline.local_file(root, path).read_bytes()
    if baseline.sha256(data).hexdigest() != commitment:
        raise ValueError(f"recorded artifact identity changed: {path}")
    return data


class Registry(baseline.Registry):
    def append(self, kind, identifier, data, revise=False):
        if kind in EXTENSIONS:
            baseline.validate(kind, data)
        if kind == "risk" and data["tier"] not in {"T1", "T2", "T3", "T4"}:
            raise ValueError("risk tier must be T1, T2, T3 or T4")
        if kind == "resource":
            try:
                value = Decimal(data["value"])
            except InvalidOperation as error:
                raise ValueError("resource value must represent a finite nonnegative decimal") from error
            if not value.is_finite() or value < 0:
                raise ValueError("resource value must be finite and nonnegative")
            if data["basis"] not in {"measured", "proxy", "allocated"}:
                raise ValueError("resource basis must be measured, proxy or allocated")
        if kind == "dependency":
            validate_graph(json.loads(pinned_bytes(self.root, data["graph"], data["graph_sha256"])))
        if kind == "export":
            pinned_bytes(self.root, data["manifest"], data["manifest_sha256"])
            baseline.verify_manifest(self.root, data["manifest"])
        return super().append(kind, identifier, data, revise)

    def publication_members(self, export_id, when):
        _, records = self.snapshot()
        record = records[("export", export_id)]
        export = record["data"]
        claim = records[("claim", export["claim"])]["data"]
        authority = records[("authority", export["authority"])]["data"]
        decision = self.eligibility(export["claim"], when)
        if not decision["eligible"] or export["status"] != "approved":
            raise ValueError("claim or export is held")
        if record["bindings"] != self.dependencies(records, "export", export):
            raise ValueError("export referenced identity has changed")
        if authority["role"] != "publication-reviewer" or authority["scope"] != claim["scope"] or (
            authority["status"] != "active" or baseline.timestamp(authority["expires"]) <= when
        ):
            raise ValueError("active scoped publication reviewer required")
        permitted = pinned_bytes(self.root, export["manifest"], export["manifest_sha256"])
        evidence = records[("evidence", claim["evidence"])]["data"]
        original = pinned_bytes(self.root, evidence["manifest"], evidence["manifest_sha256"])
        allowlist = json.loads(permitted)["sha256"]
        declared = json.loads(original)["sha256"]
        if not allowlist:
            raise ValueError("empty publication manifest")
        if any(declared.get(name) != commitment for name, commitment in allowlist.items()):
            raise ValueError("release export must be a byte-identical subset of claim evidence")
        names = {"garp-export.json"}
        for name in allowlist:
            if Path(name).as_posix() != name or any(character in name for character in ("\\", ":")):
                raise ValueError("publication filenames must be portable canonical relative paths")
            if name.casefold() in names:
                raise ValueError("reserved or ambiguous publication member name")
            names.add(name.casefold())
        return allowlist, {"mode": "local review export", "claim": decision["claim"],
                           "export_sha256": record["sha256"], "manifest": allowlist}

    def export(self, export_id, when, output):
        with (self.store / "lock").open("rb") as lock:
            fcntl.flock(lock, fcntl.LOCK_SH)
            return self._write_export(export_id, when, output)

    def _write_export(self, export_id, when, output):
        entries, receipt = self.publication_members(export_id, when)
        output = output.resolve()
        if output.suffix != ".zip" or not output.is_relative_to(self.root) or output.is_relative_to(self.store):
            raise ValueError("export must be a .zip inside the project outside its ledger")
        with NamedTemporaryFile(dir=output.parent, delete=False) as handle:
            temporary = Path(handle.name)
            try:
                with ZipFile(handle, "w", compression=ZIP_DEFLATED) as archive:
                    for member, commitment in sorted(entries.items()):
                        data = pinned_bytes(self.root, member, commitment)
                        archive.writestr(member, data)
                    archive.writestr("GARP-EXPORT.json", baseline.canonical(receipt))
                handle.flush()
                os.link(temporary, output)
            finally:
                temporary.unlink(missing_ok=True)
        return receipt


def main():
    register_extensions()
    # Existing commands retain 0.1 CLI semantics. Override its registry so the
    # installed 0.2 executable also validates the added record bodies.
    baseline.Registry = Registry
    actions = {"graph", "report", "export"}
    if sys.argv[1:] in (["--help"], ["-h"]):
        print("usage: garp [--root PROJECT] {init,add,revise,status,audit,schema,manifest,verify,release,graph,report,export} ...")
        return 0
    if not actions.intersection(sys.argv[1:]):
        return baseline.cli()
    root_parser = argparse.ArgumentParser(description=__doc__, add_help=False)
    root_parser.add_argument("--root", type=Path, default=Path.cwd())
    pre, remaining = root_parser.parse_known_args()
    if not remaining or remaining[0] not in actions:
        return baseline.cli()
    parser = argparse.ArgumentParser(description=__doc__, parents=[root_parser])
    cli = parser.add_subparsers(dest="action", required=True)
    cli.add_parser("report")
    graph = cli.add_parser("graph")
    graph.add_argument("graph")
    export = cli.add_parser("export")
    export.add_argument("id")
    export.add_argument("output", type=Path)
    args = parser.parse_args()
    registry = Registry(pre.root)
    try:
        if args.action == "graph":
            outcome = validate_graph(baseline.read(baseline.local_file(registry.root, args.graph)))
        elif args.action == "report":
            rows, current = registry.snapshot()
            outcome = {"version": "0.2.0", "events": len(rows),
                       "risk": [row["data"] for (kind, _), row in current.items() if kind == "risk"],
                       "resources": [row["data"] for (kind, _), row in current.items() if kind == "resource"],
                       "mode": "local advisory"}
        else:
            outcome = registry.export(args.id, datetime.now(timezone.utc), args.output)
        print(json.dumps(outcome, sort_keys=True, indent=2))
        return 0
    except (OSError, ValueError, KeyError, TypeError, RecursionError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
