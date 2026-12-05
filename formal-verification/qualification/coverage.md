# IMP-002 proof coverage and disposition

**GARP-FV-001 · Internal · 4 December 2026**

The source of record is the frozen IMP-002 submission, SHA-256 `9e83c89b32d01145eabf4c47cfbf4dcbd28eb354650a0b4c24acc7f786a16d6b`. The manuscript member SHA-256 is `f5287a4e51f1afdf7aaf10595f52b5075f5289a3b6acc0f11f752e79eea928ce`. The inherited threshold source is the embedded IMP-001 archive, whose hash matches AUD-002 custody. Sources and historical scientific dispositions retain their original scope. [Frozen claim criteria](independent-scope.md) · [Separate equivalence review](independent-equivalence.md)

| Director claim | Lean proof scope | Compiled declaration |
| --- | --- | --- |
| 1. Semiprime matching theorem | Biconditional for the union of all primes through (n) and semiprimes in the domain, including squares and unordered repeated pairs. | [`semiprime_matching`](../GarpFV/Semiprime.lean) |
| 2. Sharp semiprime cardinality bound | Ceiling applies to every prime-retaining Sidon set and is attained by adjoining all eligible prime squares. | [`semiprime_sharp`](../GarpFV/Semiprime.lean) |
| 3. Partial prime-retention bound | Exact ceiling with the actual omitted set, the retained small-prime contribution, a mixed-factor budget and unordered pairs of omitted primes including repetition. | [`semiprime_partial_bound`](../GarpFV/PartialRetention.lean) |
| 4. Prime-omission witnesses | All three manuscript constructions have exact gap 4 and their exact omissions at every (n=179,ldots,185). The seven larger refutation traces and classification of every optimal omission set are separate from witness realisability. | [`exact_omission_witnesses_179_to_185`](../GarpFV/QualifiedClaims.lean) |
| 5. Exact finite threshold results | Four consecutive boundary decisions, all-positive-size cutoff equivalences, and exact unrestricted and pinned optimum ranges from 35 through 200. Endpoint-gap semantics are proved equivalent to the interior-window test. | [Boundary and range proofs](../GarpFV/GapMetric.lean) · [Independent four-cutoff check](IndependentCutoffs.lean) |
| 6. Globally minimal ten-window obstruction | The displayed width-four system at 126 is infeasible, and **every** smaller legal width-four window system is feasible. A kernel-checked subset of 138 frozen controls is sufficient. The precise set of compulsory starts and related binary/ratio decompositions are separate companion claims. | [`globally_minimal_ten_windows`](../GarpFV/Lower126.lean) |

Explicit generator checks bind the boundary witnesses, negative traces and minimal-window controls to the frozen inputs. The boundary traces are expanded into independently checked arithmetic refutations, with exact trace consumption tested on translation. They do not reuse the supplier's C++ arithmetic as a proof axiom. An independently proved gap interpretation applies to the threshold results and omission witnesses. The definition of semiprime includes repeated prime factors throughout.

[Machine-checked statement and axiom checks](Scope.lean) · [Qualification control results](receipts/local-verified.json) · [Clean-build and resource record](resources.md)
