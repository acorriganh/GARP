# AUD-006 · Independent scientific examination of BIO-004

**GARP Institute · Scientific Assurance Division · 4 December 2026 · Private Director report**

## Commission and custody

The GARP Codex lead acted as Chief Scientific Auditor for BIO-004. The commission covers the conditional historical ascertainment comparison and the independent sequence and catalogue evidence for Qar-8a. It gives priority to the six putative omissions and the three cross-endpoint discrepancies. The Founding Director retains final scientific acceptance.

The 639,470,634-byte original archive remains in the IMPOSSIBLE workspace. Its supplier checksum matches the received file. All 575 members passed decompression and matched the loose source bytes at intake. GARP recorded member hashes, used a common read-only extraction and retained exact copies of selected source records. [Custody and verification](custody/README.md)

## Primary scientific decision

The original same-insertion geometry produced 68 pairs and failed its 200-pair design gate. The amended neighbourhood comparison supplied 465 matched pairs. The historical eligibility gate retained 281 jointly callable pairs across ten accessions. Equal accession weighting gives +3.25 percentage points for explicit reference discordance, with the frozen crossed interval spanning approximately −5.00 to +15.63 points. The leave-No-0-out estimate is +0.37 points. The prespecified five-point target therefore remains inconclusive in the selected jointly callable observations. The broad missed-SNP question, including no-calls of unresolved depth, remains open. [Frozen protocol and decision](custody/selected-originals/protocol.md) · [Amendment](custody/selected-originals/protocol-amendment.md) · [Submitted results](custody/selected-originals/results.json)

## Interpretation of the variant evidence

A single sample name matched across independent modern sequencing projects does not establish historical seed-lot identity. Independent assembly agreement supports genuine local variation where uniquely anchored. The historical sample VCF and the annotated endpoint answer distinct representation questions. Eight of the 17 corroborated SNPs already appear as the exact alternate allele in other historical accessions. At three positions, the exact SNP ALT is already present in the full-genome slice alongside an insertion and no Qar-8a genotype. The other six positions have dot ALT in the sample slice and no returned annotated row. The three adjacent sites near 25.34 Mb belong to one local sequence pattern. [Candidate-by-candidate record](candidates.md)

## Statistical verification and scope

GARP-ST reproduced all 4,000 bootstrap draws. The neighbourhood pairing holds accession, distance-to-gene category and local SNP density criteria within each pair, but does not generally hold the individual insertion constant. Only 132 of 465 geometry pairs share a cut. Within the 281 complete neighbourhood pairs, 84 same-cut pairs have equal near-only and far-only discordance (two each). The 197 different-cut pairs contain 14 near-only and six far-only discordances. Both subsets are diagnostic. Neither is the strict-design comparison.

All nine No-0 discordances link different cuts. The eight near-only cases span six near-arm cuts, while the far-only discordance adds a seventh. Across all accessions, 184 pairs are excluded by joint genotype eligibility. There are 174 unresolved sample-depth observations across both arms. These are separate counts, and the selection can condition on the ascertainment failure being studied. Crossed bootstrap diagnostics using larger positional blocks, and an accession-only diagnostic, all leave zero and the five-point target within their intervals. The frozen implementation dropped one zero-weight accession occurrence in one draw. Its effect on the reported interval was negligible. [Statistical assessment](first-assessments/ST.md) · [Runnable diagnostic](evidence/ST-check.py) · [Diagnostic output](evidence/ST-check.json)

## Computational verification

CV independently reclassified 930 historical accession–SNP observations from the 20 VCFs, including sample-depth and genotype states and the 100 overlapping off-position records. It verified the 281 retained pairs, the primary point estimate and the obscured broad call states. An independent random stream for the crossed bootstrap gave −5.00 to +15.00 points. ST's separate exact replication of the saved 4,000 draws establishes the original submitted interval. Both approaches support the same disposition.

The reciprocal audit checked both PAF directions at every selected SNP and rechecked 338 accession–event records and their SNP-to-cut distances. The 17 corroborated alternate contexts each have one exact placement in the captured independent chromosome 1. The archived full Lian assembly also contains one exact alternate placement for each. The 10,851,307 C→T site has exact chromosome 5 copies of the reference-bearing local context and additional near-matches. This matters for short-read attribution, even with reciprocal chromosome 1 support. Three other Qar-8a discrepancies were excluded from the 17 because of competing independent chromosome 1 copies. All alternative-placement claims are bounded by the sequences and search criteria actually inspected. [CV first assessment](first-assessments/CV.md) · [Runnable verification](evidence/CV-verify.py) · [Full result](evidence/CV-results.json)

## Data integrity and chronology

DI independently verified the ten versioned assembly identities and their chromosome 1 files, all 72 source-to-cohort decisions, the input and freeze hashes, and all 930 source site locators. The separate platform record corroborates the exact protocol and amendment and places the target HTTP responses after the 10:13:50 UTC query freeze on 4 December 2026. Hash verification was an executable prerequisite to target retrieval. The original parser stopped on overlapping records before producing results. The preserved correction tallies those off-position records and preserves the exact-site endpoint. Prespecification applies within this observed chronology, after explicitly disjoint controls.

The primary coordinates are TAIR10 Chr1. The source reference sequences agree and the pinned annotation is coordinate-compatible. The archived full-genome slice and annotated endpoint are separately versioned API representations. A disjoint comparison supports the connection to the per-accession historical v3.1 files. The target response headers do not independently certify the backing release-file digest. Legacy conclusions therefore refer to the preserved responses. The Edmond dataset is v3.0 in the retained metadata, while nine chromosome-level GenBank inputs carry partial warnings. The contextual version correction and completeness caveat leave the numerical and local witness results intact. [DI first assessment](first-assessments/DI.md) · [Platform observations](evidence/DI-platform-observations.json) · [Row and accession trace](evidence/DI-trace.json)

## Scientific validity and originality

SV independently found matching 201-base contexts for all nine priority loci in the two modern assemblies. The modern projects use distinct long-read technologies, with residual common-reference and sample attribution limitations. The historical and Igolkina stock label match strengthens lineage. The Lian accession has a different stock identifier. Modern sequence corroboration therefore supports specific locus observations, while historical read support and lot identity remain unresolved. [SV first assessment](first-assessments/SV.md)

OR found no exact or REF-spanning representation of the six substitutions in bounded regions of the official v3.1 group archive, the DartMap + Dutch 1001G nuclear VCF, and Ensembl's 1001 Genomes-derived TAIR10 track. These are dated, versioned nonmatches with controls. The 25.34-Mb cluster needs treatment as one local multi-base pattern. Stronger historical or worldwide novelty claims are unresolved.

The official group VCF records all three mixed SNP/insertion sites. No sample GT carries the SNP ALT at any of their exact rows, while 1, 2 and 17 samples carry the insertion ALT, respectively. These counts match the annotated product. That is a more specific interpretation of the apparent product discrepancy than an annotation loss of called SNPs. Qar-8a's GT remains missing at all three despite reported depth. [OR first assessment](first-assessments/OR.md) · [Nine-locus assessment](candidates.md)

## Consolidated recommendation

1. **Accept for internal use** the conditional reference-discordance estimate and its inconclusive disposition. The archive documents an outcome-blind amendment within the observed workflow. The strict geometry result and broad missed-SNP question remain distinct.
2. **Accept the 17 modern assembly sequence witnesses at their audited scope** and the six bounded catalogue nonmatches. The audit establishes underrepresentation in named products. It leaves historical sample genotype, causal omissions and worldwide novelty unresolved. Retain the three mixed-record observations as documented product differences with the verified carrier partition.
3. **Recommend a separate, bounded follow-up commission** on the four candidate locus packets and three product records, subject to Director authorisation. Prioritise the isolated 3.07-Mb packet, the phase-sensitive 25.34-Mb packet and mapping attribution at the duplicated 10.85-Mb locus. Historical read evidence and broader or version-sensitive searches require a separate decision. The present audit supports no genome-wide expansion.

All five first reports were sealed before consolidation. The original scientific evidence remains preserved. The audit generated no new biological observations and remained internal. [First-assessment seal](first-assessments/SHA256SUMS) · [Claim matrix](claim-matrix.md) · [Deficiency register](findings.md) · [Historical comparison](historical-comparison.md) · [Proposed commission](proposed-follow-up.md)
