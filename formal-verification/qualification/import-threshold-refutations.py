"""Expand three frozen supplier search traces into explicit Lean branch certificates."""

import argparse
from dataclasses import dataclass
import gzip
from hashlib import sha256
from io import BytesIO
from itertools import combinations_with_replacement
import json
from pathlib import Path
from zipfile import ZipFile

ARCHIVE = Path(__file__).resolve().parents[2] / "audit/AUD-003/custody/2026-12-03-imp-002-verification.zip"
BOUNDARIES = {
    "pilot-023-g-lower": "g23",
    "pilot-035-h-lower": "h35",
    "threshold-083-g-3": "g83",
    "threshold-179-h-5": "h179",
}


def tables(chosen):
    values = {}
    for a, b in combinations_with_replacement(sorted(chosen), 2):
        product = a * b
        if product in values:
            raise ValueError(f"colliding trace state: {chosen}")
        values[product] = (a, b)
    return values


def extend(chosen, products, x):
    extra = {}
    for y in (*sorted(chosen), x):
        a, b = sorted((x, y))
        product = a * b
        if product in products or product in extra:
            c, e = (products if product in products else extra)[product]
            return f".collision {a} {b} {c} {e}", None
        extra[product] = (a, b)
    return None, products | extra


@dataclass(frozen=True)
class Node:
    form: str
    x: int = 0
    yes: "Node | None" = None
    no: "Node | None" = None

    def size(self):
        return 1 if self.yes is None else 1 + self.yes.size() + self.no.size()

    def literal(self, padding=2):
        if self.yes is None:
            return self.form
        nested = "\n" + " " * (padding + 2)
        return (f".branch {self.x}" + nested + f"({self.yes.literal(padding + 2)})"
                + nested + f"({self.no.literal(padding + 2)})")


def certificate(width, n, pins, trace):
    def prove(chosen, excluded, products):
        start = next(trace)
        if not (2 <= start <= n - width) or chosen.intersection(range(start, start + width)):
            raise ValueError(f"invalid node {start}")

        def partition(x, forbidden):
            if x == start + width:
                return Node(f".missed {start}")
            if x in forbidden:
                return partition(x + 1, forbidden)
            collision, extended = extend(chosen, products, x)
            yes = Node(collision) if collision else prove(chosen | {x}, forbidden, extended)
            no = partition(x + 1, forbidden | {x})
            return Node(".branch", x, yes, no)

        return partition(start, excluded)

    result = prove(set(pins), set(), tables(pins))
    if next(trace, None) is not None:
        raise ValueError("unconsumed supplier trace data")
    return result


def checked_chunks(name, width, tree, pins):
    declarations = []

    def emit(node, chosen, forbidden):
        threshold = 160
        if node.size() <= threshold:
            label = f"{name}Chunk{len(declarations)}"
            term = node.literal()
            proof = "by decide +kernel"
        else:
            yes = emit(node.yes, [node.x] + chosen, forbidden)
            no = emit(node.no, chosen, [node.x] + forbidden)
            label = f"{name}Chunk{len(declarations)}"
            term = f".branch {node.x} {yes} {no}"
            proof = f"checkTrace_branch_accepted _ _ _ _ _ _ _ {yes}Checked {no}Checked"
        declarations.append(f"""set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private def {label} : Trace :=
  {term}

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem {label}Checked :
    checkTrace {width} {name}Starts {chosen} {forbidden} {label} = true :=
  {proof}
""")
        return label

    root = emit(tree, pins, [])
    return root, "\n".join(declarations)


def render(selection):
    with ZipFile(ARCHIVE) as frozen:
        predecessor = frozen.read("reports/2026-12-03-imp-001-original.zip")
    prefix = "evidence/imp-001/run-001/"
    with ZipFile(BytesIO(predecessor)) as original:
        rows = {item["id"]: item for item in map(json.loads, original.read(prefix + "decisions.jsonl").splitlines())}
        yield "import GarpFV.Trace\n\nnamespace GarpFV.IMP002\n"
        for identifier, name in BOUNDARIES.items():
            if name not in selection:
                continue
            row = rows[identifier]
            assert row["status"] == "infeasible"
            n, d, pinned = row["n"], row["gap"], row["required"]
            source = gzip.decompress(original.read(prefix + row["certificate"]))
            values = list(map(int, source.splitlines()))
            assert len(values) == row["nodes"]
            tree = certificate(d, n, pinned, iter(values))
            root, declarations = checked_chunks(name, d, tree, pinned)
            pins = f"(primes {n})" if pinned else "∅"
            yield f"""-- {identifier}, decompressed trace SHA-256: {sha256(source).hexdigest()}
private def {name}Pinned : List ℕ := {pinned}
private def {name}Starts : List ℕ := (List.range ({n} - {d} + 1)).filter (fun x => decide (2 ≤ x))

{declarations}
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
theorem {name}_infeasible : ¬ feasible {n} {d} {pins} := by
  rintro ⟨_, s, hs⟩
  have required : {name}Pinned.toFinset = {pins} := by decide +kernel
  have starts : {name}Starts.toFinset = interiorStarts {n} {d} := by decide +kernel
  refine checkTrace_sound {d} {name}Starts s ?_ hs.2.2.2.1 {root} {name}Pinned [] ?_ ?_ ?_
  · intro x hx
    apply hs.2.2.2.2 x
    rw [← starts]
    exact List.mem_toFinset.mpr hx
  · intro x hx
    apply hs.2.2.1
    rw [← required]
    exact List.mem_toFinset.mpr hx
  · simp
  · exact {root}Checked
"""
    yield "end GarpFV.IMP002\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path)
    parser.add_argument("--only", choices=tuple(BOUNDARIES.values()), action="append")
    args = parser.parse_args()
    text = "\n".join(render(set(args.only or BOUNDARIES.values())))
    if args.check:
        if args.check.read_text() != text:
            raise SystemExit("threshold refutations differ from frozen source rendering")
    else:
        print(text, end="")
