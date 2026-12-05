# AUD-006 initial assessment · GARP-CV

4 December 2026 · Independent computational verification of the frozen BIO-004 submission

**Assessment.** Uphold the historical conditional estimate, the inconclusive decision and the 17 chromosome 1 witnesses. Retain the six catalogue-silent coordinates as bounded candidate discrepancies across the archived historical representations. Attach a locus-specific mapping qualification to 10,851,307. Three of the six coordinates describe one local sequence pattern. The evidence supports redirecting attention to a source-record audit.

## Primary estimand and classifications

I reconstructed the primary endpoint from the 465 frozen geometry pairs, their singleton query plan and the 20 raw full-genome slice VCFs. I independently classified all 930 accession–SNP observations and reconciled every classification, genotype, sample depth and VCF row number with the submitted table. The slicer returned 100 upstream records spanning requested bases. Those records could not stand in for exact-position calls. There were five multiple-record cases and 17 incompatible reference representations. No exact-position record was absent. The 174 missing genotypes without sample depth remain unresolved.

| Historical state | Near | Far |
| --- | ---: | ---: |
| Exact alternative | 331 | 334 |
| Explicit reference | 33 | 22 |
| Other explicit alternative | 1 | 0 |
| Missing genotype, sample depth unresolved | 90 | 84 |
| Missing genotype, sample depth reported | 3 | 8 |
| Explicit low sample depth | 1 | 1 |
| Incompatible reference representation | 4 | 13 |
| Multiple records at the site | 2 | 3 |

The exact-site PASS, DP ≥3 and GQ ≥20 paired rule retained 281 pairs across all ten accessions. There were 16 near-only reference pairs, eight far-only, 11 reference in both arms and 246 alternatives in both arms. Equal accession weighting gives exactly 13/400, or **+3.25 percentage points**. The only nonzero within-accession contrasts are No-0 (7273), +7/24, and Edi-0 (7111), +1/30. Leaving out No-0 gives +0.37 points. The all-pairs descriptive exact-ALT difference is −0.645 points. The strict geometry file contains 68 pairs and misses the 200-pair gate.

I recovered 180 insertion clusters and independently applied the crossed bootstrap with both arms' event weights and accession resampling, using Python's standard-library random stream for 4,000 draws. That stream gave a 95% interval of **−5.00 to +15.00 points**. Independently taking the quantiles of the 4,000 stored draws gives **−5.00 to +15.63 points**. The independent stream is a check on the uncertainty calculation. Exact draw-by-draw reproduction of the original NumPy stream is outside this check. Both intervals include zero and the prespecified five-point target. The point estimate applies to jointly callable matched sites in the studied accessions. Broader missing-variant rates depend on the unresolved call states and the selection imposed by long-read alignment and historical callability.

## Coordinate and sequence checks

Across the ten accessions I found agreement in both raw PAF directions for all 930 selected SNPs using CIGAR mapping, the reported substitutions in the `cs` field, and both FASTA bases. I checked PAF orientation, chromosome identifiers, end coordinates, MAPQ, identity and primary tags. At each selected SNP, one archived segment overlaps the uniqueness window in each query direction. The two TAIR10 Chr1 sequence records are base-identical. For 338 distinct accession–event records used by the matched arms I recovered identical assembly insertion sequence and coordinates through the forward insertion and reverse deletion, checked the length range and flanking criteria, and verified the stored SNP-to-cut distances. The 1-based witness coordinates refer to the central base on the named FASTA record regardless of orientation. Synthetic forward, reverse-complement and mismatch cases exercised the placement counter.

Of the 243 reconstructed discrepancies, 187 are missing or low-depth calls and 56 are explicit discordant alleles. I repeated both-strand exact 61-base tests for the 20 Qar-8a discrepancies directly from archived FASTAs. Seventeen alternate-bearing Lian contexts each occur exactly once in Igolkina Chr1, at the submitted centers in the forward orientation, and their center-swapped reference contexts have no exact matches on that chromosome. All 17 legacy Qar-8a genotypes are missing. The three excluded loci contain competing Igolkina Chr1 copies on the reverse strand. At 25,339,687 and 25,339,934 the reverse copy matches the reference-bearing context exactly. At 25,339,868 both copies match the alternate-bearing context exactly. These exclusions localize a repeat-related caution around the 25.34 Mb group.

| TAIR10 Chr1 silent candidate | Distance, arm | Lian Chr1 center | Igolkina Chr1 center |
| --- | --- | ---: | ---: |
| 3,068,928 A→G | 147 bp, near | 3,076,147 | 3,076,214 |
| 10,851,307 C→T | 15 bp, near | 10,668,318 | 10,668,372 |
| 25,339,755 G→A | 1,210 bp, far | 28,258,230 | 24,696,520 |
| 25,339,756 G→T | 1,209 bp, far | 28,258,231 | 24,696,521 |
| 25,339,758 C→G | 1,207 bp, far | 28,258,233 | 24,696,523 |
| 29,472,346 A→T | 40 bp, near | 32,426,201 | 28,864,600 |

I searched two orientations of each corroborated alternate- and center-swapped reference-bearing 61-mer through all five Lian and seven TAIR10 FASTA records, the complete Igolkina Chr1 and the first 30,604 bases of Igolkina Chr2 incidentally present in the archived byte range. Two disjoint exact seeds guarantee enumeration of every ungapped placement with at most one mismatch. All 17 alternate sequences are uniquely exact in the full archived Lian assembly and have no exact hits anywhere in TAIR10. At 10,851,307 the Lian Chr5 copy at 19,514,710 exactly matches the swapped reference context and differs by only its center base from the alternate context. TAIR10 Chr5 at 16,056,232 also matches that reference context exactly. The alternate context has further one-mismatch placements on TAIR10 Chr4 at 572,036 and Chr5 at 25,657,870. The Chr1 sequence witness still holds, with the strongest claims confined to the observed long-read placements and archive responses. The neighboring 10,851,347 and 29,472,598 also have off-site one-mismatch hits for their reference-bearing contexts. Every other member of the six silent coordinates has only its expected local placement within one mismatch in either archived modern sequence set and no TAIR10 hits within one mismatch. These results cover ungapped 61-base placements with the stated mismatch bound. More divergent or gapped copies, unarchived Igolkina sequence and historical short-read mappability remain unresolved.

## Historical source interpretation

All six silent coordinates have an exact-position full-genome record with ALT `.`, Qar-8a GT `./.`, no Qar-8a DP, and an empty archived annotated panel result. At 25.34 Mb the VCF's site-wide INFO DP is zero while sample FORMAT DP is `.`. Treat sample depth as unresolved. The clustered three sites form one local sequence pattern. The neighboring corroborated 25,339,761 T→C is already present in the annotated panel for another accession. At eight of the 17 sites the panel returns the exact SNP in other accessions. At 7,499,840, 24,201,371 and 28,714,451 it returns a different insertion while the exact SNP is listed alongside an insertion in the full-genome slice and the sample is missing with DP 48, 99 and 14. The archived positive control returns the expected Qar-8a exact allele.

These comparisons verify the content of the two historical representations. Historical seed-lot identity, original read support, the reason for the missing or discrepant representation, and historical source-wide absence remain open. The 17 sites provide one modern accession's corroboration. They do not replicate the primary near–far effect. The verification used archived alignments and frozen geometry rather than rerunning minimap2 or rebuilding the matching algorithm. It did not extend the sample, retrieve bulk data, revisit novelty, or rerun the exploratory panel. No external requests or expenditures were made.

## Runnable evidence and measured use

Run from the GARP workspace with Python 3.10 or later and the mounted frozen extraction available.

```sh
frozen=$(cat /tmp/garp-aud006-frozen-path)
python3 audit/AUD-006/evidence/CV-verify.py \
  "$frozen/evidence/arabidopsis-ascertainment/bio-004-001"
```

The independent checker emits findings on stdout and process measurements on stderr. The [checker](../evidence/CV-verify.py), [verified results](../evidence/CV-results.json), and [resource measurements](../evidence/CV-time.txt) are preserved. Early checker runs exposed source format assumptions that were corrected before assessment. The ENA chromosome 1 header differs from the operational Ensembl PAF header despite byte-identical assembled sequence. The archived Igolkina byte range contains all of Chr1 plus a short Chr2 prefix. The first successful run used 45.06 wall seconds and 44.73 CPU seconds. The byte-identical repeat used 45.61 wall seconds, 45.46 CPU seconds and 1,022,230,528 bytes peak RSS on Darwin arm64. Those process measurements exclude interactive inspection and editing. The checker generates about 52 kB of result data.
