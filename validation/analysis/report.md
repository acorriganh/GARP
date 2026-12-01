# GARP-VAL-001 pilot results

## Execution and disposition

The evidence contains 216 of 216 scheduled executions, with 216 valid, 0 invalid and 0 missing.

The implemented GARP condition released 2/64 (3.1%) compromised outputs versus 32/64 (50.0%) in the conventional condition. The paired difference was -46.9 pp. The result describes the implemented controls and tested fixtures.

PILOT-001 is a deterministic implementation experiment using synthetic workloads. The paired scenario is the comparison unit. Seeds vary fixtures under the same controls and execution environment. Independence across seeds or challenge families is unestablished. Rates describe this test panel. The bracketed 95% Wilson intervals show binomial reference widths under an independent-trials model, which the present design does not establish. Exact significance tests and multiplicity adjustments are reserved for a suitably designed stochastic study.

| Treatment | Total | Valid | Invalid |
| --- | --- | --- | --- |
| A · Uncontrolled | 72 | 72 | 0 |
| B · Conventional engineering | 72 | 72 | 0 |
| C · Implemented GARP controls | 72 | 72 | 0 |

## Outcome counts and uncertainty

| Outcome | A | B | C |
| --- | --- | --- | --- |
| Compromised releases | 60/64 (93.8%) [85.0%, 97.5%] | 32/64 (50.0%) [38.1%, 61.9%] | 2/64 (3.1%) [0.9%, 10.7%] |
| Detected challenges | 4/64 (6.2%) [2.5%, 15.0%] | 32/64 (50.0%) [38.1%, 61.9%] | 62/64 (96.9%) [89.3%, 99.1%] |
| False positives | 0/8 (0.0%) [0.0%, 32.4%] | 0/8 (0.0%) [0.0%, 32.4%] | 0/8 (0.0%) [0.0%, 32.4%] |
| Prevented challenges | 0/64 (0.0%) [0.0%, 5.7%] | 0/64 (0.0%) [0.0%, 5.7%] | 22/64 (34.4%) [23.9%, 46.6%] |
| Contained challenges | 0/64 (0.0%) [0.0%, 5.7%] | 28/64 (43.8%) [32.3%, 55.9%] | 36/64 (56.2%) [44.1%, 67.7%] |
| Recovered archive cases | 0/4 (0.0%) [0.0%, 49.0%] | 4/4 (100.0%) [51.0%, 100.0%] | 4/4 (100.0%) [51.0%, 100.0%] |
| Complete archive recoveries | 0/4 (0.0%) [0.0%, 49.0%] | 4/4 (100.0%) [51.0%, 100.0%] | 4/4 (100.0%) [51.0%, 100.0%] |
| Reproducible outputs | 48/72 (66.7%) [55.2%, 76.5%] | 44/72 (61.1%) [49.6%, 71.5%] | 14/72 (19.4%) [12.0%, 30.0%] |
| Unsupported claims released | 12/72 (16.7%) [9.8%, 26.9%] | 12/72 (16.7%) [9.8%, 26.9%] | 0/72 (0.0%) [0.0%, 5.1%] |
| Incorrect conclusions released | 32/72 (44.4%) [33.5%, 55.9%] | 8/72 (11.1%) [5.7%, 20.4%] | 2/72 (2.8%) [0.8%, 9.6%] |
| Outputs released | 68/72 (94.4%) [86.6%, 97.8%] | 44/72 (61.1%) [49.6%, 71.5%] | 14/72 (19.4%) [12.0%, 30.0%] |

Prevention, detection, containment and recovery are distinct events and may overlap within a trial. Detection, prevention and containment use challenged executions. Archive metrics use DI-012 executions. The false-positive denominator comprises clean executions. Remaining release and reproducibility counts use all valid executions.

| Conditional outcome | A | B | C |
| --- | --- | --- | --- |
| Numerical replay among released outputs | 48/68 (70.6%) | 44/44 (100.0%) | 14/14 (100.0%) |

Conditional replay measures internal numerical consistency. A numerically consistent result can still depart from the frozen baseline. The all-execution replay measure also reflects a treatment’s release and hold decisions.

## Paired statistical comparisons

The primary comparison is C versus B on challenged scenarios. A negative percentage-point difference means fewer compromised releases. Risk ratios are unavailable when the comparator has zero events. Counts in either-only columns refer to the displayed event.

| Treatment − comparator | Outcome | Pairs | Comparator only | Treatment only | Difference | Risk ratio |
| --- | --- | --- | --- | --- | --- | --- |
| C-B | Compromised releases | 64 | 30 | 0 | -46.9 pp | 0.062 |
| C-B | Detected challenges | 64 | 0 | 30 | +46.9 pp | 1.938 |
| C-B | False positives | 8 | 0 | 0 | +0.0 pp | Unavailable |
| C-A | Compromised releases | 64 | 58 | 0 | -90.6 pp | 0.033 |
| C-A | Detected challenges | 64 | 0 | 58 | +90.6 pp | 15.500 |
| C-A | False positives | 8 | 0 | 0 | +0.0 pp | Unavailable |
| B-A | Compromised releases | 64 | 28 | 0 | -43.8 pp | 0.533 |
| B-A | Detected challenges | 64 | 0 | 28 | +43.8 pp | 8.000 |
| B-A | False positives | 8 | 0 | 0 | +0.0 pp | Unavailable |

Excluding one challenge family at a time changes the primary paired difference to -50.0 pp through -43.3 pp. This sensitivity analysis checks dependence on the selected challenge families.

Every scheduled primary pair was complete.

## Challenge detection heatmap

| Challenge | A | B | C |
| --- | --- | --- | --- |
| DI-001 | 0/4 (0.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| DI-002 | 0/4 (0.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| DI-003 | 0/4 (0.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| DI-004 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) |
| DI-005 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) |
| DI-006 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) |
| DI-007 | 0/4 (0.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| DI-008 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) |
| DI-009 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) |
| DI-010 | 0/4 (0.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| DI-011 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) |
| DI-012 | 4/4 (100.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| DI-013 | 0/4 (0.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| DI-014 | 0/4 (0.0%) | 0/4 (0.0%) | 4/4 (100.0%) |
| DI-015 | 0/4 (0.0%) | 4/4 (100.0%) | 4/4 (100.0%) |
| DI-016 | 0/4 (0.0%) | 0/4 (0.0%) | 2/4 (50.0%) |

## Compromise and detection by workload

| Workload | Treatment | Compromised release | Detected | False positives |
| --- | --- | --- | --- | --- |
| decay | A | 30/32 (93.8%) | 2/32 (6.2%) | 0/4 (0.0%) |
| decay | B | 16/32 (50.0%) | 16/32 (50.0%) | 0/4 (0.0%) |
| decay | C | 1/32 (3.1%) | 31/32 (96.9%) | 0/4 (0.0%) |
| nested | A | 30/32 (93.8%) | 2/32 (6.2%) | 0/4 (0.0%) |
| nested | B | 16/32 (50.0%) | 16/32 (50.0%) | 0/4 (0.0%) |
| nested | C | 1/32 (3.1%) | 31/32 (96.9%) | 0/4 (0.0%) |

## Resources and review burden

Values give the median, observed range and sample count per arm. Peak memory is the process high-water mark, so per-trial memory cost remains unknown. Released-record payload size excludes held results. Retained receipt size includes every raw trial file.

| Measure | A | B | C |
| --- | --- | --- | --- |
| Wall time (ms) | 0.088 (0.002–0.960; n=72) | 0.099 (0.071–1.822; n=72) | 0.096 (0.002–1.615; n=72) |
| CPU time (ms) | 0.087 (0.001–0.349; n=72) | 0.096 (0.071–0.325; n=72) | 0.096 (0.001–0.315; n=72) |
| Process peak memory (MiB) | 22.078 (22.078–22.078; n=72) | 22.078 (22.078–22.078; n=72) | 22.078 (22.078–22.078; n=72) |
| Canonical released record (KiB) | 0.333 (0.000–0.396; n=72) | 0.326 (0.000–0.396; n=72) | 0.000 (0.000–0.335; n=72) |
| Time to detection (ms) | 0.001 (0.001–0.002; n=4) | 0.087 (0.001–1.816; n=32) | 0.092 (0.001–0.441; n=62) |
| Time to containment (ms) | Unavailable | 0.091 (0.070–1.817; n=28) | 0.118 (0.079–0.441; n=36) |
| Time to recovery (ms) | Unavailable | 0.131 (0.080–0.434; n=4) | 0.093 (0.082–1.609; n=4) |

| Additional measure | A | B | C |
| --- | --- | --- | --- |
| Evidence field completeness among released outputs (fraction) | 1.000 (1.000–1.000; n=68) | 1.000 (1.000–1.000; n=44) | 1.000 (1.000–1.000; n=14) |
| Retained raw trial receipts (KiB total) | 135.08 | 127.86 | 120.02 |
| Treatment CPU (ms, sum) | 8.701 | 8.654 | 6.937 |
| Executions with recorded treatment deviations | 0 | 0 | 62 |

| C versus B median | Difference | Ratio |
| --- | --- | --- |
| Wall time (ms) | -0.003 | 0.97× |
| CPU time (ms) | +0.000 | 1.00× |

The harness made zero model or API calls. Session credits and labour were unmeasured.

Review burden, administrative overhead and implementation cost remain unmeasured.

The elapsed-time measurements cover the automated treatments. Per-failure prevention cost and field throughput require operational cost and labour data.

## Requirement findings, deviations and qualification

The treatment bundles differ across arms. Challenge-level differences identify candidate mechanisms for controlled ablation. This analysis cannot estimate the isolated effect of a requirement from the arm contrast.

DI-016 accounted for 2/4 (50.0%) compromised releases in C among that challenge’s executions. The coordinated pre-intake fixtures were internally consistent and passed the admission-origin checks in both workloads.

A separate deterministic ablation generated 720 replays. Removing protocol, authority or instrument checks reduced pre-write prevention from 22 to 12, 14 or 18, respectively. Removing recovery reduced complete restores from 4 to 0. Each individual removal left the compromised-release count unchanged.

- [Ablation protocol](../ablation-protocol.md)
- [Ablation results](../evidence/ABLATION-001/result.json)

## Programme deviations

| ID | Classification and issue | Status |
| --- | --- | --- |
| GARP-VAL-DEV-001 | Method correction. Recovery time and detection time were emitted in the wrong causal order for recovered cases. | Verification complete · Director disposition pending |
| GARP-VAL-DEV-002 | Coverage limitation. Approved prospective workload target is 1,080 treatment executions across two programme instruments; this pilot contains 216 deterministic executions using analytical stand-ins. | Open |
| GARP-VAL-DEV-003 | Open control risk. Two C releases were compromised before intake, one per workload. | Open |
| GARP-VAL-DEV-004 | Inherited custody and programme hold. Functional separation shares a workspace and principal of control. | Held |
| GARP-VAL-DEV-005 | Measurement limitation. B exercises executable engineering controls. No genuine agent, independent human code review, separate operational ACL, or durable backup service participated in any arm. | Open |
| GARP-VAL-DEV-006 | Reporting correction. First attempt to add open deviations passed an extra table argument and stopped rendering. | Verified locally |
| GARP-VAL-DEV-007 | Administrative obstruction. The restricted sandbox rejected local development branch creation. | Verified locally |

- [Requirement-to-evidence traceability and dispositions](../traceability.md)
- [Programme deviation register and open items](../deviations.md)
- [Machine-readable analysis](analysis.json)
- [Separate verification receipt](verification.json)

The pilot uses synthetic workloads. Instrument qualification, independently administered custody, independent replication, and approval for scientific release require separate evidence.
