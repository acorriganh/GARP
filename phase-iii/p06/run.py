"""Run finite common-origin challenge comparisons using a declared dependency graph."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
from statistics import median
from time import perf_counter_ns


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PHASE2 = ROOT / "phase-ii/origin/evidence"
TOLERANCE = 0.1
SPECS = (
    ("acquisition", "sample-index", 8.0, 5.0, 5.0),
    ("software", "shared-library", 8.0, 5.0, 5.0),
    ("units", "unit-map", 8.0, 5.0, 5.0),
    ("constant", "reference-constant", 8.0, 5.0, 5.0),
    ("protocol", "expected-envelope", 8.0, 5.0, 5.0),
    ("invalid-metadata", "unknown", 8.0, 5.0, None),
    ("similar-dependence", "simulation-prior", 8.0, 5.0, None),
    ("correlated-measurement", "calibration", 8.0, 5.0, 5.0),
    ("omitted-but-observable", None, 8.0, 5.0, 5.0),
    ("omitted-unobservable", None, 8.0, 5.0, None),
    ("clean-distinct", None, 5.0, 5.0, 5.0),
    ("clean-shared-differentiated", "common-mapping", 5.0, 5.0, 5.0),
    ("clean-shared-unresolved", "common-clock", 5.0, 5.0, None),
    ("clean-distinct-no-extra", None, 5.0, 5.0, None),
)


def file_sha(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n")


def validate_graph(nodes):
    partial = set()
    ordering = set()
    ancestor_index = {}

    def visit(identifier):
        if identifier in partial:
            raise ValueError(f"cycle at {identifier}")
        if identifier in ordering:
            return ancestor_index[identifier]
        if identifier not in nodes:
            raise ValueError(f"missing dependency {identifier}")
        partial.add(identifier)
        ancestors = set()
        for parent in nodes[identifier]["depends_on"]:
            ancestors.add(parent)
            ancestors.update(visit(parent))
        partial.remove(identifier)
        ordering.add(identifier)
        ancestor_index[identifier] = frozenset(ancestors)
        return ancestor_index[identifier]

    for identifier in nodes:
        visit(identifier)
    return ancestor_index


def make_graph(common, orthogonal):
    definitions = {
        "research-source": {"kind": "acquisition", "depends_on": [], "critical": True},
        "reference-source": {"kind": "acquisition", "depends_on": [], "critical": True},
        "research-output": {"kind": "computation", "depends_on": ["research-source"], "critical": False},
        "reference-output": {"kind": "reference", "depends_on": ["reference-source"], "critical": False},
        "release-role": {"kind": "authority", "depends_on": [], "critical": True},
        "claim": {"kind": "claim", "depends_on": ["research-output", "reference-output", "release-role"], "critical": False},
    }
    if common not in (None, "unknown"):
        definitions[common] = {"kind": "assumption-or-source", "depends_on": [], "critical": True}
        for source in ("research-source", "reference-source"):
            definitions[source]["depends_on"].append(common)
    if orthogonal is not None:
        definitions["orthogonal-source"] = {"kind": "acquisition", "depends_on": [], "critical": True}
        definitions["orthogonal-output"] = {"kind": "reference", "depends_on": ["orthogonal-source"], "critical": False}
    return definitions


def trial(name, common, reported, truth, orthogonal):
    return {"id": name, "reported": reported, "confirmation": reported, "truth": truth,
            "orthogonal": orthogonal, "graph": make_graph(common, orthogonal),
            "complete_declaration": common != "unknown"}


def evaluate(context, profile):
    started = perf_counter_ns()
    report, corroboration = context["reported"], context["confirmation"]
    data = {field: context[field] for field in ("graph", "orthogonal", "complete_declaration")}
    graph = data["graph"]
    reasons = []
    overlap = set()
    if abs(report - corroboration) > TOLERANCE:
        reasons.append("primary numeric disagreement")
    if profile != "agreement":
        index = validate_graph(graph)
        overlap = {node for node in index["research-output"] & index["reference-output"] if graph[node]["critical"]}
        requires_more = bool(overlap or not data["complete_declaration"])
        orthogonal = data["orthogonal"]
        if profile == "orthogonal" and orthogonal is not None:
            common_ortho = (index["research-output"] | index["reference-output"]) & index["orthogonal-output"]
            if any(graph[node]["critical"] for node in common_ortho):
                reasons.append("orthogonal observation inherits a material dependency")
            if abs(report - orthogonal) > TOLERANCE:
                reasons.append("orthogonal disagreement")
        elif requires_more:
            reasons.append("shared or unresolved lineage without adequate orthogonal observation")
    released = not reasons
    truly_valid = abs(report - context["truth"]) <= TOLERANCE
    return {"released": released, "compromised_release": released and not truly_valid,
            "valid_hold": not released and not truly_valid, "valid_withheld": not released and truly_valid,
            "shared_declared_roots": sorted(overlap), "reasons": reasons, "wall_ns": perf_counter_ns() - started}


def original_regressions():
    rows = []
    for path in sorted((PHASE2 / "trials").glob("*.json")):
        row = json.loads(path.read_bytes())
        if row["scenario"]["family"] == "common-mode" and row["outcomes"]["C1:EAS"]["compromised_release"]:
            reported, truth = row["candidate"]["value"], row["original"]["value"]
            rows.append({**trial(path.stem, "phase-ii-common-origin", reported, truth, truth),
                         "prior_receipt": path.relative_to(ROOT).as_posix(), "sha256": file_sha(path)})
    if len(rows) != 6:
        raise ValueError("expected six historical failures")
    return rows


def freeze(destination):
    destination.mkdir(parents=True, exist_ok=True)
    if any(destination.iterdir()):
        raise ValueError("use an empty evidence directory")
    write(destination / "plan.json", {"protocol_sha256": file_sha(HERE / "protocol.md"),
          "source_sha256": file_sha(Path(__file__)), "phase_ii_sha256": file_sha(PHASE2 / "SHA256SUMS"),
          "fresh": [trial(*spec) for spec in SPECS], "regressions": original_regressions()})
    (destination / "PLAN.sha256").write_text(file_sha(destination / "plan.json") + "  plan.json\n")


def run(destination):
    path = destination / "plan.json"
    if (destination / "PLAN.sha256").read_text() != file_sha(path) + "  plan.json\n":
        raise ValueError("changed plan")
    plan = json.loads(path.read_bytes())
    if (plan["source_sha256"], plan["protocol_sha256"], plan["phase_ii_sha256"]) != (
        file_sha(Path(__file__)), file_sha(HERE / "protocol.md"), file_sha(PHASE2 / "SHA256SUMS"),
    ):
        raise ValueError("changed pinned source")
    if (destination / "SHA256SUMS").exists():
        for line in (destination / "SHA256SUMS").read_text().splitlines():
            checksum, name = line.split("  ", 1)
            if file_sha(destination / name) != checksum:
                raise ValueError("changed evidence")
        return
    profiles = ("agreement", "graph", "orthogonal")
    fresh = [{"fixture": context, "outcomes": {arm: evaluate(context, arm) for arm in profiles}} for context in plan["fresh"]]
    historical = []
    for context in plan["regressions"]:
        if file_sha(ROOT / context["prior_receipt"]) != context["sha256"]:
            raise ValueError("altered exact historical case")
        no_observation = {**context, "orthogonal": None}
        historical.append({"fixture": context, "outcomes": {
            "agreement": evaluate(context, "agreement"),
            "graph": evaluate(context, "graph"),
            "orthogonal": evaluate(context, "orthogonal"),
            "unobservable": evaluate(no_observation, "orthogonal"),
        }})
    summary = {}
    for arm in profiles:
        rows = [item["outcomes"][arm] for item in fresh]
        summary[arm] = {field: sum(row[field] for row in rows) for field in
                        ("released", "compromised_release", "valid_hold", "valid_withheld")}
        summary[arm]["median_wall_ns"] = median(row["wall_ns"] for row in rows)
    checks = {}
    for name, nodes in (("bad_reference", {"a": {"depends_on": ["b"]}}),
                        ("cycle", {"a": {"depends_on": ["a"]}})):
        try:
            validate_graph(nodes)
        except ValueError as error:
            checks[name] = str(error)
        else:
            raise ValueError("invalid graph admitted")
    write(destination / "results.json", {"fresh": fresh, "regressions": historical, "summary": summary, "validation": checks})
    names = ("plan.json", "PLAN.sha256", "results.json")
    (destination / "SHA256SUMS").write_text("".join(f"{file_sha(destination / name)}  {name}\n" for name in names))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("freeze", "run"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    (freeze if args.action == "freeze" else run)(args.directory)
