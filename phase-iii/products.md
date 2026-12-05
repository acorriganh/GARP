# GARP · Product streams and proposed assurance profiles

| Product | Responsibilities | Interface and output |
| --- | --- | --- |
| GARP Standard | Volume I, technical annexes, risk classification and historical revisions | Defines eligible decisions, acceptable evidence, roles and release obligations. References a qualified validation method or equivalent evidence. |
| GARP Validate | Fixed protocols, agent and deterministic studies, fixtures, allocation, analysis, receipts and scoped qualification evidence | Takes exact Standard and Toolkit identities, input definitions, comparator and decision rules. Emits reproducible results, failures, measured limits and evidence linked to requirements. |
| GARP Toolkit | Model-independent CLI, schema, local controls and export | Registers scope, attempts, roles, evidence, changes and release eligibility. Emits machine-readable records and exit codes. Does not determine scientific validity or independent authority. |

The repositories keep their existing layouts and record identifiers. [Standard](../standard/volume-i-0.2.md) · [Validate](../validation/README.md) · [Toolkit](../toolkit/README.md)

## Suggested profiles for consultation

| Informative profile | Existing tiers | Proportionate evidence and controls |
| --- | --- | --- |
| Core | T1, and justified T2 tasks without serious downstream consequences | Competent peer checks, preserved inputs and exact versions, recorded scope, complete attempts, recoverable artifacts, and explicit correction or hold on material mismatch. Reuse an existing engineering control where it meets the evidence requirement. |
| Controlled | T2 consequential or reversible and ordinary T3 material activities | Frozen protocol, attributed source and expected scope, documented recovery and verified rerun, substantive independent method where warranted, scoped claim release, and mapping of assumptions that can invalidate both paths. Evidence for applicability and burden precedes adoption. |
| High Assurance | T4, or T3 where external impact, irreversibility or a known common mode warrants it | Independent acquired reference that addresses known common causes, evaluated dependencies, protected authenticated authority, separate custody and restore, explicit revocation and active-hold tests, and exact attributable external release. Holds govern any unproved capability. |

These mappings propose escalation according to risk. They neither replace the existing T1–T4 scheme nor establish a minimum set for real research. P05 compares process bundles, not factorial combinations of their prompts. P06 isolates information and lineage mechanisms within a fixed panel. It justifies a targeted dependency assessment at consequential release. The evidence does not justify adding a mandatory graph to routine research.
