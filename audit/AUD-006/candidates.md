# Qar-8a candidate and database record assessment

**AUD-006 · Internal · TAIR10 chromosome 1, one-based**

The relevant unit is the alternate sequence and its placement in an aligned genomic neighbourhood. At a historical VCF site, an ALT field lists site alleles and the sample GT describes the called genotype. A named ALT can be present at a site with a missing Qar-8a GT. A dot ALT, missing GT with unresolved sample depth, and a zero-row annotated query each have separate meanings. Compare target bases, accession identity, reference assembly and representation before declaring a catalogue match or omission.

## Six candidate omissions in the named historical representations

The two modern assemblies retain alternate-bearing context for the six positions below. The sampled Qar-8a full-genome slice has a record at each position with `ALT=.` and `GT:GQ:DP=./.:.:.`. The annotated all-accession query returned zero rows at each. This is a bounded record-level result. Catalogue-level adjudication is assessed against those exact coordinates and alleles, including alternative encodings. [Original candidate list](custody/selected-originals/candidate-summary.json) · [Frozen catalogue results](custody/selected-originals/catalogue-results.tsv)

| TAIR10 variant | Distance and stratum | Lian / Igolkina Chr1 coordinate | Candidate-level interpretation and decision evidence |
| --- | --- | --- | --- |
| 3,068,928 A→G | 147 bp · near | 3,076,147 / 3,076,214 | Isolated record among the six. Resolve independent catalogue placement and Qar-8a sample attribution, then test historical locus-specific read support if separately commissioned. |
| 10,851,307 C→T | 15 bp · near | 10,668,318 / 10,668,372 | Placement-sensitive. A chromosome 5 copy exactly matches the centre-swapped reference 61-mer in both Lian and TAIR10. Two other TAIR10 loci also lie one mismatch from the alternate context. The reciprocal Chr1 placement and secondary assembly witness stand. Require longer unique anchors before attributing a missing short-read genotype to this local alternate. |
| 25,339,755 G→A | 1,210 bp · far | 28,258,230 / 24,696,520 | First change in the same multi-base pattern as the next two rows. Nearby excluded witnesses have competing placements. Require a phased, longer uniquely anchored segment. A complex record could encode the pattern without these three separate rows. |
| 25,339,756 G→T | 1,209 bp · far | 28,258,231 / 24,696,521 | Directly adjacent to the first changed base. Assess the phased local segment once for the cluster. |
| 25,339,758 C→G | 1,207 bp · far | 28,258,233 / 24,696,523 | Shares the same local support. Include 25,339,761 T→C, reported in another accession, when reconciling local haplotype representations. |
| 29,472,346 A→T | 40 bp · near | 32,426,201 / 28,864,600 | Nearby relative insertion and nearby 29,472,598 G→A provide context. Resolve alternate placement and accession-specific local support before inferring historical omission of a true genotype. |

CV found all 17 alternate 61-mers uniquely exact across the available archived Lian assembly sequences. Its one-mismatch and exact searches cover all retained TAIR10 and Lian sequences, and full Igolkina Chr1 plus a short Chr2 prefix. At each of the other five silent positions, the modern one-mismatch check found only the expected local placement in the retained modern sequences and no TAIR10 hit within one mismatch. More divergent or gapped placements and the rest of the Igolkina genome remain untested. [Placement verification](first-assessments/CV.md#coordinate-and-sequence-checks)

The three adjacent changes at 25.34 Mb count as three queried SNP representations and one local evidence unit. Assess four locus packets when prioritising additional verification. Missing sample depth leaves the historical specimen's genotype and coverage unresolved at all six.

## Three discrepancies between release endpoints

| TAIR10 SNP | Full-genome VCF ALT | Qar-8a sample GT and DP | Annotated endpoint |
| --- | --- | --- | --- |
| 7,499,840 C→T | `T,CT` | `./.`, 48 | Insertion allele CT only |
| 24,201,371 A→G | `G,AG` | `./.`, 99 | Insertion allele AG only |
| 28,714,451 A→T | `T,AT` | `./.`, 14 | Insertion allele AT only |

All three SNPs already appear as ALT entries in the full-genome representation. The three historical sample depths establish that the API reports coverage metrics at these rows. They do not establish allelic read support. An outcome-aware reconstruction of the release pipeline would be needed to distinguish site representation, sample filters and product-level annotation rules. The eight other corroborated candidates are already identifiable as exact SNP alleles in the historical annotated endpoint in other accessions. [Frozen candidate sources](custody/selected-originals/candidate-discrepancies.tsv) · [Query plan](custody/selected-originals/catalogue-query-plan.tsv)

## Independent catalogue and longer-context checks

The Originality specialist recovered bounded windows for the nine priority records in the official v3.1 SNP/short-indel group VCF, the Wijfjes et al. DartMap + Dutch 1001G version 2 nuclear VCF, and the Ensembl TAIR10 regional API. None supplied an exact or REF-spanning variant record at any of the six silent coordinates in the checked windows. Positive controls succeeded. DartMap contributes independently sequenced accessions alongside Dutch historical samples. Its nonmatches provide panel-specific catalogue evidence, with sample-level callability and Qar-8a genotype outside its demonstrated scope. The Ensembl matches and nonmatches derive from a 1001 Genomes track. Longer, more distant, alternate-reference and unpublished representations remain open. [OR first assessment](first-assessments/OR.md) · [Dated query and row evidence](evidence/OR-catalogue-summary.tsv) · [DartMap primary study](https://doi.org/10.1111/tpj.17067)

At the three mixed sites the v3.1 group file has **zero sample genotypes carrying ALT1 (the SNP)**. ALT2 insertion carrier counts are **1, 2 and 17**, respectively, matching the numbers returned by the annotated endpoint. The original observation is a real difference in what the products represent. It supplies no evidence that the annotated endpoint dropped a called SNP genotype. The native Ensembl records contain both listed ALTs and identify their 1001 Genomes source. [Exact carrier counts](evidence/OR-catalogue-summary.tsv)

SV independently matched 201-base windows at all nine candidate loci between the retained modern assemblies and inspected the placement and variant context. The 10,851,307 and 29,472,346 windows include nearby relative insertion sequence. The two projects used different long-read technologies. The Igolkina table shares the historical accession and stock label, while the Lian stock is labelled 549AV. Neither establishes that the historic specimen carried a given allele. [SV first assessment](first-assessments/SV.md)
