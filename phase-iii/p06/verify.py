"""Independently check the dependency panel's source and outcome commitments."""

from decimal import Decimal
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EVIDENCE = HERE / "evidence"


def hash_file(path):
    return sha256(path.read_bytes()).hexdigest()


def ancestors(graph, output):
    visited = set()
    queue = list(graph[output]["depends_on"])
    while queue:
        node = queue.pop()
        if node not in visited:
            queue.extend(graph[node]["depends_on"])
            visited.add(node)
    return {node for node in visited if graph[node]["critical"]}


def close(a, b):
    return abs(Decimal(str(a)) - Decimal(str(b))) <= Decimal("0.1")


def verify():
    manifest = EVIDENCE / "SHA256SUMS"
    for line in manifest.read_text().splitlines():
        digest, member = line.split("  ", 1)
        if hash_file(EVIDENCE / member) != digest:
            raise ValueError(f"changed evidence: {member}")
    plan = json.loads((EVIDENCE / "plan.json").read_bytes())
    observed = json.loads((EVIDENCE / "results.json").read_bytes())
    for name in ("fresh", "regressions"):
        if plan[name] != [row["fixture"] for row in observed[name]]:
            raise ValueError(f"frozen contexts inconsistent: {name}")
    case_count = 0
    for collection in ("fresh", "regressions"):
        for row in observed[collection]:
            case = row["fixture"]
            graph = case["graph"]
            if collection == "regressions":
                historical = ROOT / case["prior_receipt"]
                if hash_file(historical) != case["sha256"]:
                    raise ValueError("historical exact regression identity mismatch")
                original = json.loads(historical.read_bytes())
                if (not original["outcomes"]["C1:EAS"]["compromised_release"]
                        or case["reported"] != original["candidate"]["value"]
                        or case["truth"] != original["original"]["value"]):
                    raise ValueError("historical outcome or measurement mismatch")
            left = ancestors(graph, "research-output")
            right = ancestors(graph, "reference-output")
            declared_clear = not left.intersection(right) and case["complete_declaration"]
            match = close(case["reported"], case["confirmation"])
            for profile, result in row["outcomes"].items():
                permitted = match
                if profile == "graph" or profile == "unobservable" or (
                    profile == "orthogonal" and case["orthogonal"] is None
                ):
                    permitted = match and declared_clear
                elif profile == "orthogonal":
                    independent = not ancestors(graph, "orthogonal-output").intersection(left | right)
                    permitted = match and independent and close(case["reported"], case["orthogonal"])
                invalid = not close(case["reported"], case["truth"])
                expected = (permitted, permitted and invalid, not permitted and invalid, not permitted and not invalid)
                actual = tuple(result[key] for key in ("released", "compromised_release", "valid_hold", "valid_withheld"))
                if actual != expected:
                    raise ValueError(f"outcome mismatch {case['id']}/{profile}")
                case_count += 1
    return {"verified_profile_dispositions": case_count, "evidence_manifest_sha256": hash_file(manifest),
            "method": "iterative critical-ancestor analysis and exact decimal comparison under shared administration"}


if __name__ == "__main__":
    print(json.dumps(verify(), indent=2, sort_keys=True))
