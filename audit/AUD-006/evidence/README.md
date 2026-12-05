# AUD-006 independent verification evidence

**Internal.** The authoritative input is the checksum-identified [original BIO-004 archive](../custody/README.md). Extract into a temporary directory to rerun checks. Do not edit the supplier files.

| Verification | Runnable or machine-readable record |
| --- | --- |
| Archive and selected records | [Intake verifier](verify-intake.py) · [Verification result](intake-verification.json) · [Timing](intake-verification.time) |
| Project, accession, source-row and freeze identity | [DI trace instrument](DI-trace.py) · [Trace result](DI-trace.json) · [Independent platform observations](DI-platform-observations.json) · [Timing](DI-trace.stderr) |
| Historical call-state, reciprocal PAF and assembly-placement reconstruction | [CV verification instrument](CV-verify.py) · [Full result](CV-results.json) · [Timing](CV-time.txt) |
| Statistical reproduction and dependence diagnostics | [ST reconstruction instrument](ST-check.py) · [Draw audit and results](ST-check.json) · [Timing](ST-check.time) |
| Exact allele and product comparison | [OR catalogue summary](OR-catalogue-summary.tsv) · [Dated query evidence](OR-queries.json) · [Bounded lookup instrument](OR-lookup.py) |
| Supplier resources and scope | [Ledger reconciliation](supplier-resource-reconciliation.json) |

The DI, CV and ST reports give the relevant Python environments and instrument arguments. For an independent custody check from the GARP root, run `python3 audit/AUD-006/evidence/verify-intake.py`. The archive-extraction path used in first-assessment scripts during the case was temporary. For a replay, pass the newly extracted run directory and any output arguments given by each script. No broad supplier alignment or external bulk retrieval is needed for these independent checks.
