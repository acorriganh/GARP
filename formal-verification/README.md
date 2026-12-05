# GARP-FV-001 · Formal Verification Unit

**Permanent GARP-CV function · Internal**

The Formal Verification Unit translates frozen mathematical claims into scoped Lean declarations, develops certificates, checks proofs locally and records which declarations can receive formal verification status. Mathematical validity, originality and scientific significance remain separate judgments. The Founding Director retains institutional scientific acceptance. [Division charter](../audit/scientific-assurance/README.md)

## Local instrument

- Elan installed on the institutional arm64 Mac. The observed installed manager is 4.5.0. Shell startup files were left untouched.
- Lean 4.24.0 is pinned to release commit `797c613eb9b6d4ec95db23e3e00af9ac6657f24b`. This toolchain bundles Lake 5.0.0.
- Mathlib is pinned to `f897ebcf72cd16f89ab4577d0c826cd14afaafc7`, the matching 4.24.0 release. The Lake manifest pins all transitive packages.
- The GitHub workflow records immutable action revisions, read-only repository permissions and the same qualification entry point. It is prepared in the repository. A hosted run requires the approved private repository. [Workflow](../.github/workflows/formal-verification.yml)

```sh
cd formal-verification
export PATH="$HOME/.elan/bin:$PATH"
lake exe cache get
python3 qualification/run.py --receipt qualification/receipts/local.json
```

Mathlib cache files speed construction of the pinned environment. The deposited lockfile, release version, source hashes and local positive and adverse qualification receipts identify the checked instrument. Keep generated build directories and execution credentials out of evidence exports.

## Repeatable assessment workflow

1. Hash the frozen submission and locate the exact claim, quantifiers and dependencies. Separate theorem, concrete witness, search outcome and priority.
2. Write the target declaration and obtain a separate assessment of equivalence to the submitted claim. Preserve exact inputs and an independently reviewable statement check.
3. Prove the result. For computational claims, state and prove what the checker accepts and rejects. Verify provenance of certificates, distinguish imported traces from independently generated proof data, and retain errors and incomplete coverage.
4. Build and exercise positive and deliberately adverse controls. Inspect the transitive axioms of each proposed accepted declaration. Bind the report to the checked source and record resources by scope.
5. Conclude at declaration level. A checked feasible witness cannot establish optimality or global minimality. Record gaps alongside the coverage matrix and return the evidence for Director review.

[Instrument qualification](qualification/README.md) · [Proof coverage matrix](qualification/coverage.md) · [Aristotle capability assessment](integrations/README.md)
