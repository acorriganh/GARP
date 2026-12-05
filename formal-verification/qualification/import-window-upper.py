"""Build explicit Lean collision certificates for the frozen ten-window system."""

import argparse
from functools import cache
from hashlib import sha256
from itertools import combinations_with_replacement
import json
from pathlib import Path
from zipfile import ZipFile

ARCHIVE = Path(__file__).resolve().parents[2] / "audit/AUD-003/custody/2026-12-03-imp-002-verification.zip"


def render():
    with ZipFile(ARCHIVE) as frozen:
        source = frozen.read("evidence/imp-002/windows-126.json")
    record = json.loads(source)
    windows = record["windows"]
    pinned = record["required"]

    @cache
    def collision(chosen):
        products = {}
        for a, b in combinations_with_replacement(chosen, 2):
            product = a * b
            if product in products:
                c, d = products[product]
                return f".collision {a} {b} {c} {d}"
            products[product] = (a, b)
        return None

    def prove(chosen, depth=0):
        conflict = collision(chosen)
        if conflict:
            return conflict
        uncovered = [start for start in windows
                     if not any(start <= value < start + 4 for value in chosen)]
        if not uncovered:
            raise ValueError(f"unrefuted branch: {chosen}")
        branches = {
            start: [tuple(sorted(set(chosen) | {value})) for value in range(start, start + 4)]
            for start in uncovered
        }
        start = min(uncovered, key=lambda window: sum(collision(branch) is None for branch in branches[window]))
        parts = [" " * (4 + 2 * depth) + "(" + prove(branch, depth + 1) + ")"
                 for branch in branches[start]]
        return "\n".join([f".split {start}", *parts])

    certificate = prove(tuple(pinned))
    return f"""import GarpFV.WindowRefutation

namespace GarpFV.IMP002

-- Source member SHA-256: {sha256(source).hexdigest()}
private def pinned126 : List ℕ := {pinned}
private def starts126 : List ℕ := {windows}
private def upper126 : WindowRefutation :=
  {certificate}

set_option maxRecDepth 20000 in
set_option maxHeartbeats 0 in
theorem ten_windows_infeasible : ¬ ∃ s, admissible 126 4 (primes 126) tenStarts s := by
  rintro ⟨s, hs⟩
  have pins : pinned126.toFinset = primes 126 := by decide +kernel
  have starts : starts126.toFinset = tenStarts := by decide +kernel
  refine windowRefutation_sound starts126 s ?_ hs.2.2.2.1 upper126 pinned126 ?_ ?_
  · intro x hx
    apply hs.2.2.2.2 x
    rw [← starts]
    exact List.mem_toFinset.mpr hx
  · intro x hx
    apply hs.2.2.1
    rw [← pins]
    exact List.mem_toFinset.mpr hx
  · decide +kernel

end GarpFV.IMP002

namespace GarpFV.IMP002

theorem h126_infeasible : ¬ feasible 126 4 (primes 126) := by
  rintro ⟨_, s, hs⟩
  apply ten_windows_infeasible
  have subset : tenStarts ⊆ interiorStarts 126 4 := by decide +kernel
  exact ⟨s, hs.1, hs.2.1, hs.2.2.1, hs.2.2.2.1, fun start hit => hs.2.2.2.2 start (subset hit)⟩

end GarpFV.IMP002
"""


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", type=Path)
    args = parser.parse_args()
    text = render()
    if args.check:
        if args.check.read_text() != text:
            raise SystemExit("window certificate module differs from frozen source rendering")
    else:
        print(text, end="")
