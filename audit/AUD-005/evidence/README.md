# AUD-005 independent verification evidence

**Internal.** The preserved [BIO-003 archive](../custody/2026-12-04-bio-003-original.zip) is the authoritative input. Run any replay from a temporary extraction. Keep the original archive and supplier files read-only.

| Record | Purpose |
| --- | --- |
| [Chief receipt check](chief-receipt-check.py) and [result](chief-receipt-check.json) | Rechecks archive and commission identity, all manifested members, resource subtotal and precision of two secondary estimates. |
| [DI source and custody checks](DI-custody.json), [platform chronology](DI-platform-observations.json) and [Castrillo inventory](DI-castrillo.json) | Records source bytes, predecessor continuity and exact protocol and analyzer comparisons from platform commands. Independently inspects cited Castrillo tables. |
| [DI row trace](DI-row-trace.jsonl), [summary](DI-trace-summary.json) and [instrument](DI-row-trace.py) | Reconciles all 3,120 gene-by-cohort decisions with exclusions, source rows and annotation mappings. |
| [CV independent reconstruction](CV-verify.py) and [results](CV-independent.json) | Reconstructs workbook-derived cohorts, models, block definitions, 8,000 primary fitted draws and 25 supporting and sensitivity summaries. This instrument does not import supplier analysis code. |
| [CV canonical replay](CV-canonical.stdout) and [timing](CV-canonical.stderr) | Runs supplier instruments against frozen inputs. Confirms nine byte-identical scientific outputs, including the Castrillo inventory. |
| [ST statistical diagnostic](ST-check.py) and [results](ST-check.json) | Independently checks empirical percentile limits, replication logic, selection diagnostics and overlap across resampling partitions. It reads retained draws and does not refit the models. |
| [Chief opportunity review](chief-opportunity-review.md) | Documents the prior-art boundary and eligibility questions for a possible BIO-O04 feasibility assessment. |

From the repository root, the main independent checks can be rerun with:

```sh
python3 audit/AUD-005/evidence/chief-receipt-check.py
audit_tmp=$(mktemp -d)
unzip -q audit/AUD-005/custody/2026-12-04-bio-003-original.zip -d "$audit_tmp"
python3 audit/AUD-005/evidence/ST-check.py "$audit_tmp/evidence/yeast-replication/bio-003-001"
OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 audit/AUD-005/evidence/CV-verify.py \
    "$audit_tmp/evidence/yeast-replication/bio-003-001"
```

The independent CV check uses NumPy, pandas and openpyxl. Canonical byte equality was confirmed with the supplier-compatible Python and the originally specified XLS reader. A numerically equivalent result can differ in last-place digits across environments. [CV first assessment and tool versions](../first-assessments/CV.md)
