# GARP-FV-001 independent statement-equivalence criteria

Status as of 4 December 2026: criteria established before examining Lean declarations. Formal proof credit is pending.

## Frozen source

The source is `reports/imp-002-mathematical-manuscript.md` inside the [AUD-003 custody archive](../../audit/AUD-003/custody/2026-12-03-imp-002-verification.zip). The member SHA-256 is `f5287a4e51f1afdf7aaf10595f52b5075f5289a3b6acc0f11f752e79eea928ce`, independently recomputed from the extracted byte stream and matched to the archive manifest. The independently recomputed ZIP SHA-256 is `9e83c89b32d01145eabf4c47cfbf4dcbd28eb354650a0b4c24acc7f786a16d6b`. The earlier Director accepted the principal results for internal scientific use at the stated scopes. [AUD-003 report](../../audit/AUD-003/director-report.md) · [Director disposition](../../audit/AUD-003/director-disposition.md)

The exact threshold evidence is inherited. The enclosing archive includes `reports/2026-12-03-imp-001-original.zip` with SHA-256 `c9b73112ccad4e3aaf8257799dbe05d8bf87ddb07b3f0648ab39b9afcf578faf`, matching [AUD-002 custody](../../audit/AUD-002/custody/intake.json). The embedded `research/imp-001/findings.json` has SHA-256 `49be90c76a3269bfd6d7b71a877bb7049197750ec4079e661b2c66ea93d9c08f`. The outer `evidence/imp-001/run-002/decisions.jsonl` supports the 179 omission sweep. Source threshold rows are in the embedded archive's `evidence/imp-001/run-001/decisions.jsonl`, including pilot cases at 34 and 35. A new exhaustive proof of a boundary statement and verified replay of these supplier files are separately attributable achievements. [AUD-002 claim dispositions](../../audit/AUD-002/director-report.md)

## Shared definitions and boundaries

- The domain is positive integers in `[1,n]`. Selected sets in the gap problem are finite and nonempty. `P_n` consists of every prime at most `n`.
- Sidon requires injectivity of multiplication on unordered pairs **with repetitions**. For sorted pairs this means `a ≤ b`, `c ≤ e`, and `a*b = c*e` imply `a = c` and `b = e`. A repeated-ratio formulation requires a proved equivalence with this definition.
- For a sorted nonempty selection `a₁ < … < aₖ`, the gap is `max(a₁−1, aᵢ₊₁−aᵢ, n−aₖ)` with all consecutive differences. For `d ≥ 1`, the equivalent windows have starts `2 ≤ s` and `s+d−1 ≤ n−1`, and consist of `s,…,s+d−1`. For width 4, legal starts run through `n−4` inclusive. A window-free constraint remains subject to nonemptiness. The singleton `{1}` shows `g(1)=h(1)=0`, with the pinned condition vacuous at `n=1`.
- For pinned requirements `R ⊆ P_n`, admissibility imposes `R ⊆ A`. Actual omission is `P_n \ A`. A witness for exact `D` must contain `P_n \ D` and exclude all of `D`. At `n=4,d=1`, relaxing the pin on 2 is feasible and explicitly excluding 2 is infeasible, since the width-1 window `{2}` must be hit. [AUD-003 finding F02](../../audit/AUD-003/director-report.md)

## 1. Semiprime matching theorem

Manuscript §5, Theorem 3. For every positive integer `n` and any set `C` of semiprimes in `[1,n]`, including prime squares, `P_n ∪ C` is Sidon if and only if `C` has pairwise disjoint prime supports. Support is the set of prime divisors, so `p²` has support `{p}`. The distinct-members qualifier in pairwise disjointness allows a square and excludes two different selected semiprimes sharing its prime. The necessity uses `(p*q)*r=(p*r)*q` for distinct semiprimes sharing `p`, allowing `q=p` or `r=p`. The converse covers prime–prime, prime–semiprime and semiprime–semiprime products, with total prime-factor multiplicities 2, 3 and 4, respectively. Test the statement against empty `C`, `n<4`, pairs involving a square, and the precise union `P_n ∪ C`. For instance, adding 1 to an otherwise eligible union with a selected `p*q` creates `1*(p*q)=p*q` as an equality of distinct factor pairs.

## 2. Sharp semiprime cardinality bound

Manuscript §5. For every positive `n` and every Sidon selection in `[1,n]` containing `P_n`, the count of selected semiprimes is at most `|{p prime | p² ≤ n}| = π(√n)`. An equivalent formulation uses the integer square root of `n`. The upper bound must apply to selections containing other kinds of integers, via the hereditary property. Attainment is a separate existence statement, witnessed by `P_n ∪ {p² | p prime, p² ≤ n}`. If the formal attainment predicate requires nonemptiness at `n=1`, use `{1}` there. This is a maximum count with no gap constraint. The manuscript's nine-window illustration at 126 uses starts `25,32,55,62,74,85,93,115,122`. Their available semiprimes have smaller prime factor in `{2,3,5,7}`, so at most four of these disjoint windows can be hit by semiprimes in a pinned Sidon set, and a full cover would require at least five representatives with at least three prime factors counted with multiplicity.

## 3. Partial prime-retention bound

Manuscript §5. For every Sidon selection in `[1,n]`, put `D=P_n \ A`, `t=|D|`, and `m=|{p ∈ D | p² ≤ n}|`. The number of selected semiprimes is at most `π(√n) − m + t + choose(t+1,2)`. Count semiprimes with two retained factors by disjoint retained small primes, those with one omitted factor by at most one per omitted prime, and those with two omitted factors by unordered pairs from `D` with repetitions. Subtraction is exact since `m ≤ π(√n)`. The ceiling specializes to Claim 2's bound at `t=0`. At `n=30,D={29}`, the ceiling is 5, while the actual maximum is 3. The commissioned inequality permits slack and quantifies the actual omission set.

## 4. Prime-omission witnesses

Manuscript §4, Theorem 2. For every natural `n` with `179 ≤ n ≤ 185`, the following constructions are nonempty Sidon sets in `[1,n]`, have gap at most 4, and omit exactly the indicated primes. Start with `P₁₇₉ \ D` and the listed composites. Use that set unchanged at 179 and 180. Adjoin the prime 181 at each of 181 through 185. The selected endpoint 179 gives a final distance of 1 at 180. Adjoining 181 is collision-free since 181 is prime and exceeds the earlier elements. The final distance at 185 is 4. All 21 checked set/size pairs in AUD-003 have gap equal to 4.

| Actual omitted primes `D` | Composite additions at 179 |
| --- | --- |
| `{2,31}` | `26,33,50,56,64,76,85,93,117,120,124,135,140,144,147,154,161,169,175` |
| `{3,31}` | `27,33,50,56,64,75,85,93,116,120,124,133,143,147,155,158,162,171,176` |
| `{5,31}` | `25,33,50,56,64,76,85,93,117,120,124,135,140,144,147,155,161,169,176` |

Checking those exact selections proves feasibility for each pair and gives an upper bound of two on minimum omissions. The full theorem also requires that every gap-at-most-4 selection omits at least two primes and that its actual omission set, when of size two, belongs to the displayed family. One proof checks the following seven exact pinned-prime obstructions at `(179,4)` independently, then proves the hitting-set necessity and exhaustive transversal calculation:

1. `{2,11,17,29,31,43}`
2. `{3,5,7,31,61}`
3. `{2,7,13,19,31,53,59,71,73}`
4. `{7,17,19,29,31,53,59,73}`
5. `{3,11,13,17,19,31,41,59,67}`
6. `{2,3,5,47,59}`
7. `{2,3,5,17,23,43}`

The first two reduced sets are disjoint after removing 31. With 31 retained, filtering their cross-pairs by the next three obstructions leaves `{7,11}` and `{7,17}`, each disjoint from the sixth set. With 31 omitted, the final two obstructions force the second missing prime to be in `{2,3,5}`. No transversal has size zero or one. Restricting a later witness to `[1,179]` preserves the old windows and required primes. A later witness with at most two omissions therefore has precisely one of the displayed omission pairs. Sufficiency is established through 185. The shared collision `31*33=11*93` proves reinsertion fails for the displayed witnesses. Its quantifier is over those three witnesses. The seven obstruction traces are in `evidence/imp-002/core-family-179.jsonl` in the frozen archive.

## 5. Exact finite threshold results

Manuscript §2. `g(n)` is the optimum unrestricted gap, and `h(n)` is the optimum with all primes pinned. The consecutive feasible/infeasible boundaries are:

| Objective | Gap bound | Feasible at | Infeasible at |
| --- | ---: | ---: | ---: |
| Unrestricted | 3 | 82 | 83 |
| All primes pinned | 3 | 34 | 35 |
| All primes pinned | 4 | 125 | 126 |
| All primes pinned | 5 | 178 | 179 |

To count these as first thresholds, prove monotonicity on the full positive domain or equivalent propagation results, including the empty restriction case. For a restricted nonempty set, the rightmost distance is bounded by the gap that crossed the new endpoint or by the old right endpoint distance. If restriction leaves the empty set, its pinned set is empty and `{1}` supplies an admissible replacement with gap at most the initial gap of the original set.

The downstream exact pairs `(g,h)` are `(3,4)` on `35–82`, `(4,4)` on `83–125`, `(4,5)` on `126–178` and `(4,6)` on `179–200`, all inclusive. Their differences are respectively `1,0,1,2`. Verify the inherited upper witnesses `g(200) ≤ 4` and `h(256) ≤ 6`, and the tight lower bounds needed for each equality. In particular, `g(n) ≥ 3` on `35–82` needs a lower-gap obstruction or the corresponding inherited pilot result, since the four listed boundary rows give an upper bound on this interval. Inherited results also give `(0,0)` at 1, `(1,1)` on `2–6`, `(2,2)` on `7–22`, `(3,3)` on `23–34`, and `4 ≤ g(n) ≤ 5`, `h(n)=6` on `201–256`. These inherited ancillary ranges need separate attribution if claimed. The four manuscript thresholds and the exact `179–200` separation require true feasibility and infeasibility, with solver timeouts or unknown statuses excluded from mathematical evidence. [AUD-002 claim dispositions](../../audit/AUD-002/director-report.md)

## 6. Globally minimal ten-window obstruction

Manuscript §3, Theorem 1 and AUD-003 finding F01. Let `U={2,…,122}` and let `W_s={s,s+1,s+2,s+3}` for `s ∈ U`. For a query `S ⊆ U`, its infeasibility means there is no nonempty square-inclusive Sidon set in `[1,126]` that contains `P₁₂₆` and hits all windows indexed by `S`. The exact minimum of `|S|` among infeasible systems is ten. The exhibited starts are `25,32,55,62,74,85,93,115,121,122`. Establish their infeasibility and the feasibility of **every** system with at most nine starts. Single-deletion witnesses for this ten-set establish its inclusion-minimality only.

- `U` has 121 starts. Its 27 prime-free starts are the relevant universe after deleting windows hit by pinned primes. The 282 admissible controls have legal domains, retain all 30 primes through 126, and have distinct unordered products including squares. The four singleton missed sets force `32,62,74,122`. Of the 23 residual starts, all `choose(23,5)=33,649` possible five-element completions with the forced four must be shown feasible. Candidates omitting a forced start have the corresponding singleton control. Smaller candidates can be padded to size nine, with a witness for the larger system also witnessing the smaller one. The candidate enumeration may be replaced by an equivalent universal proof.
- The manuscript and prior disposition also establish the exact compulsory set `{32,62,74,122}` across **all** infeasible systems. The exhibited ten-set avoids 17 other prime-free starts. Six bypass refutations omit `25,55,85,93,115,121` in turn. Prime-hit starts are bypassed by the displayed prime-free obstruction. This classification has different quantifiers from global minimum cardinality.
- For equivalence to the supporting binary/ratio analysis, every cover contains a representative from each first-eight window and one minimal tail `{122}`, `{123}`, `{124}`, or `{121,125}`. For two distinct composite representatives `a,b` and `u=gcd(a,b)`, the pinned-prime binary test uses either both quotients `a/u,b/u` prime, or integral prime quotients `a²/b` or `b²/a`. The binary survivor counts by tail are `26,36,38,24` (total 124) and count minimal representative covers. The patterns `(25,75)`, `(32,96)`, `(32,64)` each need a third representative `q*p` where the pattern is `(a,q*a)` and `p` is a retained prime. Their ordered first-hit totals are `9,59,56`, with no survivor outside the union. An alternative formal proof can establish the upper bound without establishing these classifications.
- The minimum varies only the width-4 window clauses with the interval and pinned primes fixed. Counts of binary or ternary collision equalities, widths, pin sets, and alternative encodings are different optimization problems.

## Certificate assurance criteria

| Evidence route | Soundness obligation | Completeness obligation |
| --- | --- | --- |
| Positive witness checker | Acceptance implies the exact selected set has the required domain, pin membership, actual omission when specified, applicable coverage and multiplication injectivity on unordered pairs with repetitions. | Every witness satisfying the specified encoding and mathematical predicate passes. Prove exhaustive pair and window enumeration and a faithful finite-set encoding. |
| Negative trace checker | Acceptance implies the exact stated instance is infeasible. Each branch preserves the encoding, every stated conflicting product uses two distinct unordered pairs actually selected, and branching on an uncovered window covers every admissible extension. Impossible branches and complete terminal cases must be checked. | Specify the certificate grammar and prove completeness for that grammar. A universal existence claim for refutations additionally requires construction of an accepted certificate for every infeasible finite instance, or an equivalent complete search proof. Completeness of partitioning at a trace node alone is a component of soundness. |
| Exhaustive decision or finite reduction | Prove implications from reported values to the mathematical predicates. A negative decision must rule out every valid witness. | Prove both directions of the decision equivalence or justify exhaustive candidate generation, all reductions, and termination within the stated scope. For 126 controls, validate each witness and universal coverage of the lower-bound candidate universe. |
| Supplier certificate replay | Bind declarations or replay receipts to the exact frozen source and query, including membership, windows, certificate identity, format and full input consumption. A parser or decoder, when outside Lean, is part of the evidence-to-declaration correspondence. | Account for every certificate or control required by the claimed supplier replay. Report replay of selected inputs at that scope. A generic certified checker or alternate mathematical proof can establish proposition-level validity independently of supplier replay. |

Review final Lean statements against these quantifiers, check their dependency and axiom closure, and cite the exact declarations and checked source revision. Record witness-only support, full optimality, generic checker guarantees and supplier-certificate replay at their established scopes.
