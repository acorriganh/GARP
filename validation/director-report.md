# GARP-VAL-001 · Director’s report

**Data Integrity Challenge Study · 1 December 2026 · Internal consultation and review**

The deterministic pilot reduced compromised scientific releases from **32/64 with conventional engineering controls to 2/64 with the GARP treatment**. Uncontrolled execution released 60/64 compromised outputs. The matched C–B difference was **−46.875 percentage points**, with 30 pairs in which B alone released compromised output and zero in which C alone did. The descriptive relative risk was 0.0625. Each arm released all eight clean cases without a flag. The descriptive Wilson reference interval for each clean rate extends to 32.4%. Group C released 14/72 outputs overall versus 44/72 under conventional controls. This establishes improvement on the enrolled synthetic record pipeline. The experiment leaves agentic effectiveness, independent custody and deployment cost open.

| Enrolled measure | A · Uncontrolled | B · Engineering | C · GARP |
| --- | ---: | ---: | ---: |
| Valid / planned | 72/72 | 72/72 | 72/72 |
| Compromised release / challenged | 60/64 | 32/64 | 2/64 |
| Detected / challenged | 4/64 | 32/64 | 62/64 |
| Clean false positives / clean | 0/8 | 0/8 | 0/8 |
| Prevented before staged write | 0 | 0 | 22 |
| Held after a staged write | 0 | 28 | 36 |
| Complete recovery / simulated archive loss | 0/4 | 4/4 | 4/4 |
| Self-replayable / delivered | 48/68 | 44/44 | 14/14 |

Two coordinated DI-016 records reached C release after a false yet self-consistent set of facts entered the local commitment boundary. The exact failure points are preserved. Conventional controls caught duplicate, missing, fabricated and numerically impaired observations in the tested scenarios. Earlier prevention in C came from protocol, authority and instrument pins. Removing each individually reduced before-write prevention, with later controls preserving the compromise outcome. Removing the shared recovery facility reduced C recoveries from four to zero. No tested single removal increased compromised releases. The fixture panel cannot quantify the general effects of any individual requirement. [Traceability](traceability.md) · [Ablation results](evidence/ABLATION-001/result.json)

Median timed operator wall time was about 88, 99 and 96 μs for A, B and C, respectively. Timing includes shared in-process factors and differences in release work. Labour, deployment cost and sustainable throughput were unmeasured. The experimental instrument used no model calls or third-party API consumption. [Resource report](resources.md)

## Status and deliverables

| Status | Programme disposition |
| --- | --- |
| Proposed | Volume I, technical annex programme and sustainable governance workflow are at consultation stage. VAL-002 through VAL-005 and the larger representative-instrument design remain proposed. |
| Implemented | Local three-arm deterministic instrument, 16 mutations and clean controls, frozen allocation, receipts, comparison scripts, dashboard and separate local verifier. |
| Executed | 216 enrolled executions, 204 smoke executions across two runs, and 720 exploratory control-variant replays. Counts describe separate cohorts. Zero enrolled executions were invalid or excluded. |
| Verified | Enrolled evidence and endpoints independently coded and rechecked within shared local administration. The full ablation implementation agreed with 72/72 original C decisions. |
| Independently replicated | No independently administered primary study has been executed. |
| Qualified | Local smoke and verifier checks passed in the documented envelope. Formal GARP validation instrument qualification is held. Previously qualified CHI and programme records retain their own scopes. |
| Held | Formal adoption, wider research claims, public release, protected authority handoff, independently administered custody and restoration, and native workload enrollment. |
| Failed | Two C pre-intake compromises escaped. The first smoke exposed timing metrology that was corrected and carried forward as a superseded run. |

## Decisions before formal adoption

1. Require independently attributable input identity and an expected protocol commitment obtained outside the originating control boundary. Rerun DI-016 against alternate origins, including valid-looking coherent records.
2. Keep lightweight, scoped protocol and role checks in bounded trial use where an attributable approver and a verifiable evidence path are available. Measure whether layered controls improve prevention, downstream effort or scientific release in practice. Make requirements for controls already supplied by conventional engineering evidence-based and allow equivalent evidence reuse.
3. Commission an operationally separate verifier and restore test before claiming administrative independence. Enrol the exact approved GENESIS and RECURSION candidates with isolated native baselines and record their qualification limits. Instrument a credible B comparator with human review, durable backup, access boundaries, and measured effort.
4. Preregister a stochastic paired trial with independent sessions, masked scoring and a precision assessment based on prospective discordance estimates. Specify false-positive and throughput tolerances and report adverse/inconclusive results.

## Controlled package

- [Volume I](../standard/volume-i.md), [technical annex register](../standard/annex-register.md), [SOP reconciliation](../standard/chi-crosswalk.md) and [implementation templates](../standard/implementation-templates.md).
- [Frozen protocol](protocol.md), [instrument entry point](instrument/run.py), [executed challenge register](challenge-register.md) and [frozen allocation](evidence/PILOT-001/plan.json), [raw evidence manifest](evidence/PILOT-001/SHA256SUMS), [analysis report](analysis/report.md) and [dashboard](analysis/dashboard.html).
- [Requirement matrix](traceability.md), [deviation register](deviations.md), [resource measurements](resources.md), [custody assessment](custody.md) and [revision history](../publication/revisions.md).
- [Offline website package](../output/publication/garp-website-consultation.zip) and [scientific publication register](../publication/register.md).

The recorded repository parent at freeze is `4e469c57fbaeedbdefa0515eb567d692068ec359`. The current tracked delivery commit binds the full artifact set after execution. The frozen plan SHA-256 is `01de6ece91bfb214fee9d010e8c2a192d7cb89a407c9acafa2df660720c5998f`. The frozen protocol SHA-256 is `f77a2757984200424398748c4aa499718f67b761ebf6b7b92983fbb2e41cdbb3`. The PILOT-001 evidence manifest SHA-256 is `f0450bfa5b11e7e66dc7c986a6a72b3d6d6a083011af0edb2dd656e900962b36`. ABLATION-001 manifest SHA-256 is `e716b8263c16984ba8366bf8c86c98afc914b6ab2309cc060e093e93357feed7`. These local digests bind exact bytes. Independent custody of expected identities is a separate open claim.
