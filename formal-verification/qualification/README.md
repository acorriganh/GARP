# Formal verification instrument qualification

**GARP-FV-001 · Internal · 4 December 2026**

## Trusted computing boundary

The local result trusts Lean's kernel and the pinned release binary and platform it executes on. The imported standard library and pinned Mathlib modules are dependencies. Warm and clean project rebuilds can reuse upstream Mathlib cache artifacts. Such rebuilds provide evidence about reproducibility of the GARP target, with no independent audit of upstream binary production. Record archived binary and dependency identity in the local receipt where available.

Exactly three foundational names are permitted in the transitive axiom footprint of an accepted declaration.

| Axiom | Role |
| --- | --- |
| `propext` | Propositional extensionality |
| `Classical.choice` | Classical choice |
| `Quot.sound` | Quotient equality |

Axiom inspection applies to the actual compiled declarations, and additional source-policy checks reject proof placeholders, custom axioms, native reduction and kernel-bypass markers in production sources. Declarative witness and enumeration checks are grounded in proofs using kernel reduction. A compiler-backed speedup requiring an extra proof axiom is outside this instrument's admitted proof boundary. Python generators transcribe or expand frozen source evidence. Their manipulation of data is outside the logical soundness argument because Lean rechecks the generated witness or refutation before a theorem can be used. The generators remain material to provenance and tested equivalence.

The trace checker is sound for every accepted certificate under the stated selected and excluded invariants. Its completeness theorem constructs a trace for every finite exhausted partition satisfying the window-coverage and no-solution premises. The powerset reference checker has a separate soundness-and-completeness equivalence. The generator expands each inherited finite-boundary trace into explicit Lean branches with checked collision or missed-window leaves. The concrete ten-window upper proof uses a separate explicit width-four tree. [Trace soundness](../GarpFV/Trace.lean) · [Trace completeness](../GarpFV/TraceCompleteness.lean) · [Exhaustion semantics](../GarpFV/Certificate.lean)

## Controls

| Control | Expected evidence |
| --- | --- |
| Valid theorem, valid witness and complete tiny exhaustion certificate | Successful Lean check |
| Incomplete proof | Lean reports unsolved goals |
| Placeholder with warning downgraded | The compiler can elaborate it. Transitive inspection rejects `sorryAx`. |
| Unauthorised axiom | The compiler can elaborate it. Transitive inspection rejects the specific fixture axiom. |
| Altered but otherwise true theorem statement | The fixed expected statement rejects a proof with a different type |
| Incorrect certificate and omitted branch | The claimed successful checker result is false |

The control runner retains diagnostics, tool versions, elapsed command times and copied input hashes. CPU and machine resource figures have the scope stated in the accompanying receipt. These deliberate mathematical qualification challenges are confined to the instrument fixtures. They do not modify any original scientific archive.

[Scope and axiom checks](Scope.lean) · [Control runner](run.py) · [Independent frozen-claim criteria](independent-scope.md)
