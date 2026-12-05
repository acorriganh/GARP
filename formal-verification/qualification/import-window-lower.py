"""Render a covering subset of the frozen minimum-126 admissible controls."""

import argparse
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path
from zipfile import ZipFile

ARCHIVE = Path(__file__).resolve().parents[2] / "audit/AUD-003/custody/2026-12-03-imp-002-verification.zip"
BATCH_SIZE = 8


def select(record):
    controls = record["lower_bound_controls"]
    forced = {control["missed_windows"][0] for control in controls if len(control["missed_windows"]) == 1}
    optional = sorted(set(record["coverage_window_pool"]) - forced)
    choices = list(map(set, combinations(optional, 5)))
    pending = (1 << len(choices)) - 1
    masks = []
    chosen = []
    for index, control in enumerate(controls):
        missed = set(control["missed_windows"])
        if len(missed) == 1:
            chosen.append(index)
        elif not (missed & forced):
            covered = bytearray((len(choices) + 7) // 8)
            for i, choice in enumerate(choices):
                if not (choice & missed):
                    covered[i // 8] |= 1 << (i % 8)
            masks.append((index, int.from_bytes(covered, "little")))
    while pending:
        index, mask = max(masks, key=lambda row: (row[1] & pending).bit_count())
        if not (mask & pending):
            raise ValueError("nine-window case without a retained control")
        chosen.append(index)
        pending &= ~mask
    return sorted(forced) + optional, [(index, controls[index]) for index in chosen]


def render():
    with ZipFile(ARCHIVE) as frozen:
        source = frozen.read("evidence/imp-002/minimum-126.json")
    record = json.loads(source)
    pool, selection = select(record)
    yield "ControlData", f"""import GarpFV.WindowCoverage

namespace GarpFV.IMP002

-- Source member SHA-256: {sha256(source).hexdigest()}
def pool126 : List ℕ := {pool}

end GarpFV.IMP002
"""
    batches = [selection[i:i+BATCH_SIZE] for i in range(0, len(selection), BATCH_SIZE)]
    for batch_id, batch in enumerate(batches):
        blocks = ["import GarpFV.ControlData\n\nnamespace GarpFV.IMP002\n"]
        for index, control in batch:
            mask, values = control["missed_windows"], control["witness"]
            blocks.append(f"""-- Frozen control row {index}
set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem control{index} : Control 126 pool126 {mask} := by
  refine control_of_witness 126 pool126 {mask} {values} ?_ ?_ ?_ <;> decide +kernel
""")
        masks = [row["missed_windows"] for _, row in batch]
        cases = " | ".join("rfl" for _ in batch)
        proof = "\n".join(f"  · exact control{index}" for index, _ in batch)
        blocks.append(f"""def masks{batch_id} : List (List ℕ) := {masks}

theorem controls{batch_id} : ∀ mask ∈ masks{batch_id}, Control 126 pool126 mask := by
  intro mask h
  simp only [masks{batch_id}, List.mem_cons, List.not_mem_nil, or_false] at h
  rcases h with {cases}
{proof}

end GarpFV.IMP002
""")
        yield f"Controls{batch_id:02}", "\n".join(blocks)
    imports = "\n".join(f"import GarpFV.Controls{i:02}" for i in range(len(batches)))
    merge = f"masks{len(batches) - 1}"
    for i in reversed(range(len(batches) - 1)):
        merge = f"masks{i} ++ ({merge})"
    names = " | ".join("h" for _ in batches)
    proof = "\n".join(f"  · exact controls{i} mask h" for i in range(len(batches)))
    supports = []
    for window in pool:
        value = sum(1 << i for i, (_, row) in enumerate(selection) if window not in row["missed_windows"])
        supports.append(f"  | {window} => {value}")
    support_lines = "\n".join(supports)
    initial = (1 << len(selection)) - 1
    yield "Lower126", f"""{imports}
import GarpFV.Upper126
import GarpFV.WindowBits

namespace GarpFV.IMP002

def masks126 : List (List ℕ) := {merge}

theorem controls126 : ∀ mask ∈ masks126, Control 126 pool126 mask := by
  intro mask h
  simp only [masks126, List.mem_append] at h
  rcases h with {names}
{proof}

def support126 : ℕ → ℕ
{support_lines}
  | _ => 0

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem support126_correct :
    ∀ x ∈ pool126, support126 x = encodeMask (fun mask => decide (x ∉ mask)) masks126 := by
  decide +kernel

set_option maxHeartbeats 0 in
set_option maxRecDepth 10000 in
private theorem all_masks_cover :
    fastCover support126 (encodeMask (fun _ => true) masks126) 9 pool126 = true := by
  have active : encodeMask (fun _ => true) masks126 = {initial} := by decide +kernel
  rw [active]
  decide +kernel

set_option maxRecDepth 10000 in
theorem smaller_window_systems_feasible (W : Finset ℕ)
    (hSub : W ⊆ interiorStarts 126 4) (hCard : W.card < 10) :
    ∃ s, admissible 126 4 (primes 126) W s := by
  refine cover_all_windows_bits 126 pool126 masks126 support126 W hSub (by omega) ?_
    support126_correct all_masks_cover controls126
  decide +kernel

theorem globally_minimal_ten_windows : claimedGlobalMinimum := by
  exact ⟨by decide +kernel, by decide +kernel, ten_windows_infeasible, smaller_window_systems_feasible⟩

end GarpFV.IMP002
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    for name, text in render():
        output = args.destination / f"{name}.lean"
        if args.check:
            if output.read_text() != text:
                raise SystemExit(f"{name} differs from frozen source rendering")
        else:
            output.write_text(text)
