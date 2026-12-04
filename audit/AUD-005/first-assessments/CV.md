# AUD-005 GARP-CV initial assessment

**Computational Validity | 4 December 2026 | BIO-003 frozen submission**

## Decision

Accept both primary results as computationally verified within their frozen cohorts and specified analysis. A met the +0.30 log₂ point threshold and B met the −0.15 partial-correlation threshold. Both directional primary intervals excluded zero, and B met its two supporting direction checks. The two 97.5% marginal intervals use the stated Bonferroni allocation for familywise 95% coverage conditional on valid marginal bootstrap approximations. The checks establish computation and agreement with the frozen decision rules. Inference beyond the submitted studies, filters and dependence models remains outside this computational decision.

| Primary endpoint | Cohort | Independently reconstructed estimate | 97.5% interval | Decision rule |
|---|---:|---:|---:|---|
| A · Adjusted Blank 40-fL soluble peak area and GO:0044281 | 457, including 124 annotated | +1.339499 log₂ units | [+0.860988, +1.812128] | Met |
| B · Christiano degradation against the frozen Lawless residual | 589 | −0.252490 partial Spearman ρ | [−0.341296, −0.164150] | Met |

## Cohorts and models rebuilt independently

The auditor used an independent agent context and a disposable extraction of the custody archive. The verification script reads the source workbooks, SGD annotation and coordinates, UniProt ordered-locus mapping, curated YGOB pairs, and the frozen BIO-002 eligibility and residual tables. It independently constructs the joins, filters, annotations, covariates, assay summaries and rates. It compares all five sorted ORF lists and each stored prepared field against the submitted tables. Identifier and category comparisons are exact. Numerical field comparisons allow float-level differences. The fixed BIO-002 residuals enter as inputs as specified in BIO-003. The computation that originally produced them is outside this examination. [Independent verification script](../evidence/CV-verify.py) · [Machine-readable results](../evidence/CV-independent.json)

| Source cohort | Retained | Supporting coverage | Ohnolog blocks | Chromosome tiles |
|---|---:|---|---:|---:|
| Blank 40-fL soluble | 457 | 124 metabolic members | 439 | 121 |
| Blank 45-fL soluble | 451 | 126 metabolic members | 435 | 122 |
| Blank 40-fL pellet | 455 | 120 metabolic members | 438 | 122 |
| Christiano | 589 | 520 with Yu residual and covariates | 571 | 123 |
| Martin-Perez/Villén | 332 | 286 with Yu residual and covariates | 327 | 115 |

Starting from the 624 frozen ORFs, Blank 40-fL soluble excluded nine at the protein accession/spectral lookup, zero at the positive RNA screen, 16 at the positive peak-area screen and 142 at the all-pools PSM screen. Christiano excluded 19 at the unique ORF screen and 16 at the group or rate/fit screen. Martin-Perez/Villén excluded 12 at the unique ORF screen and 280 at the two-fit screen. The Christiano rate is the published degradation constant multiplied by 60 to convert min⁻¹ to h⁻¹. The Martin-Perez/Villén workbook reports an across-replicate half-life in hours under `avg`. The converted rate is ln(2) divided by that published value. The workbook average equals the arithmetic mean of the two published replicate values for all 332 included genes.

A was fitted by projecting the group indicator and assay outcome onto the orthogonal complement of the covariates, using a lower-hinge basis that spans the protocol's RNA spline space. The RNA knots were kept fixed across draws within each design. B used average ranks recalculated within every draw and QR projection of the two ranked measurements, with an SVD fallback for rank-deficient designs, followed by direct residual correlation. These calculations used separate code and linear algebra from the submitted joint least-squares estimator and SciPy rank workflow.

## Resampling, sensitivities and negative comparisons

The independent script parsed the two 551-entry character vectors in the frozen YGOB R object and paired them by record position. The primary A and B cohorts each contain 18 complete pairs. A additionally has 421 singleton blocks and B has 553. All group labels match the submitted tables. The chromosome-tile reconstruction uses the chromosome and the lower SGD coordinate divided into 100,000-base intervals, rounded down. No retained gene in the five source cohorts starts at an exact tile boundary.

The verification regenerated 4,000 resamples for each primary with NumPy PCG64 seeds 20261209 and 20261210. It agreed position by position with the saved primary estimates over all 8,000 draws. Maximum absolute differences were 3.03 × 10⁻¹³ for A and 6.11 × 10⁻¹⁶ for B. It recomputed the 1.25th and 98.75th percentile limits from the regenerated draws. It separately regenerated 1,000 draws for each of the 14 A and 11 B secondary calculations from seed 20261211. All secondary point estimates, cohort counts, block counts and descriptive interval limits agreed with the submitted values to the audit tolerance of 10⁻¹⁰ for statistics. [Machine-readable results](../evidence/CV-independent.json)

- A stayed positive across alternate size and fraction cohorts, matched-cohort checks (433 genes for soluble 40 versus 45 fL and 424 for soluble versus pellet), the PSM response, external Lawless protein adjustment, omission of protein SD, removal of the highest Blank protein decile and the three pathway exclusions. The 121-tile descriptive interval was [+0.933180, +1.748673].
- B stayed negative with alternate external protein abundance, the highest Lawless protein decile removed, separate ribosomal and metabolic exclusions, and tile resampling. The 123-tile descriptive interval was [−0.331214, −0.171242]. Christiano–Yu gave −0.122589 (520 genes, 95% interval [−0.211560, −0.034491]) and Martin-Perez/Villén–Lawless gave −0.115849 (332, [−0.236160, −0.002547]). Martin-Perez/Villén–Yu gave +0.009951 (286, [−0.122280, +0.128477]). The latter pairing is a near-zero comparison with uncertainty in both directions. On the 325 common Lawless-linked genes, the respective Christiano and Martin-Perez/Villén estimates were −0.218458 and −0.113648. This gap is descriptive.

## Canonical replay

In a separate run, the frozen `experiments/yeast-replication/replay.sh` verified the pre-analysis hashes, rebuilt the preparation and analysis, ran the submitted checker, and reproduced all nine scientific outputs byte-for-byte. This includes the eligibility report, Castrillo workbook inventory, five prepared cohorts, results and primary bootstrap archive. The independent computation above covers Blank, Christiano and Martin-Perez/Villén. The Castrillo inventory was covered by canonical replay only. The workbook reader issued an unsupported-extension warning in both runs. The selected cell values and output-agreement checks passed. The audit left the original archive and analytical evidence untouched. [Canonical stdout](../evidence/CV-canonical.stdout) · [Canonical stderr and timing](../evidence/CV-canonical.stderr) · [Independent stderr and timing](../evidence/CV-independent.stderr)

## Deficiency candidates and observations

- No material computational deficiency found. Full draw-level agreement and full secondary reconstruction support the two frozen computational decisions.
- The Christiano slope-CV threshold of ≤0.10 excludes zero genes. The selected cohort's maximum is 0.049165. This sensitivity repeats the primary cohort and point estimate, using the secondary seed and coverage level. Its interval offers no new robustness evidence about stricter fit coverage. The submitted report already discloses the unchanged cohort.
- Two minor presentation observations have no effect on cohorts, decisions or retained results. The submitted narrative gives the normalized-PSM contrast as +0.867, whereas +0.866468569 rounds to +0.866 at three decimals. The protocol's “pooled half-life” refers to the published across-replicate average. The workbook label and exact agreement with the replicate mean support wording that identifies the published average.
- Chromosome-tile and YGOB grouping test two dependence structures and the associated coverage remains conditional. Block reconstruction and replay cannot establish the independence of pathways, complexes or laboratories.

## Reproduction and resource record

From the repository root, extract the custody ZIP into a temporary directory. In the following commands, `EXTRACTED` is that directory and `BUNDLED_PYTHON` is a Python executable with NumPy, pandas and openpyxl. Run the independent script without Python's optimization switch so its assertions remain active.

```sh
env OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 \
  "$BUNDLED_PYTHON" audit/AUD-005/evidence/CV-verify.py \
  "$EXTRACTED/evidence/yeast-replication/bio-003-001"
```

The independent run used the bundled Python 3.12.14, NumPy 2.3.5, pandas 2.2.3 and openpyxl 3.1.5. The canonical run was initiated from the extracted archive root with `BIO003_PYTHON=/opt/anaconda3/bin/python` and `PYTHONPATH=/private/tmp/impossible-bio003-xls` to use the existing xlrd 2.0.2 installation. Canonical runtime versions matched the submitted Python 3.13.5, NumPy 2.1.3, SciPy 1.15.3, pandas 2.2.3 and openpyxl 3.1.5. Both ran locally on macOS ARM64 with single-thread numerical-library controls.

| Timed work | Wall seconds | User CPU seconds | System CPU seconds |
|---|---:|---:|---:|
| Submitted replay | 11.28 | 10.72 | 0.27 |
| Independent verification | 8.42 | 8.30 | 0.08 |
| Two initial independent-script attempts combined | 8.13 | 4.84 | 0.24 |
| Total for timed runs | 27.83 | 23.86 | 0.59 |

The two initial script attempts corrected an index label lost during a pandas intersection and handling of nonnumeric workbook cells. Their errors occurred in the audit instrument. The measured total covers timed command invocations. Extraction, environment probes, report drafting, and coordination time were not instrumented separately. No packages were acquired and the calculations used local CPU. Aggregate host resource use, agent token consumption and billed cost are unavailable.

The independent code reused the same custody input bytes, frozen cohort specification and bootstrap seed rules. Its independent extraction and estimation overlap canonical preparation and analysis deliberately, providing a check on the scientific values as well as deterministic packaging. A second canonical replay or separate recomputation of the supplied BIO-002 residuals would add further duplication outside this examination. No other specialist evidence or assessment was used in this first assessment.
