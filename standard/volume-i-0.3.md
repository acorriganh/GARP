---
title: "Good Agentic Research Practices — Volume I"
subtitle: "Fundamental Principles, Governance and Scientific Assurance"
author: "GARP Institute"
date: "First Edition, 2026 · Proposed consultation revision 0.3"
lang: en
---

**Published by the GARP Institute**\
Founded by the Corrigan-Heyes Institute\
Maastricht, The Netherlands

**Document GARP-VOL-I · Proposed revision 0.3 · 2 December 2026 · Consultation draft · Effective date pending**

Volume I specifies a technology-independent framework for research in which agents contribute to scientific design, execution, interpretation or release. The First Edition designation identifies the proposed publication. Any effective scope and date require an attributable adoption decision against the exact document and annex revisions.

**Suggested citation.** GARP Institute. (2026). *Good Agentic Research Practices — Volume I: Fundamental Principles, Governance and Scientific Assurance*. First Edition, proposed consultation revision 0.3. Maastricht, The Netherlands.

**Reader’s guide.** The **Requirement** paragraphs are proposed normative text. **Shall** denotes a condition of conformity within the applicable scope after adoption. **Should** denotes a recommendation. **May** grants permission subject to applicable authority. Guidance, scientific rationale, limitations, and historical and experimental findings are informative. Annex classifications and scope are given in the [technical annex register](annex-register-0.3.md). The [institutional crosswalk](chi-crosswalk.md) preserves the CHI source identifiers and dispositions. Pilot references lead to the [requirement-to-evidence matrix](../validation/traceability.md) and [analysis report](../validation/analysis/report.md).

The [accepted Phase I consultation revision](volume-i.md) retains its original evidentiary basis. The [Phase II traceability supplement](../phase-ii/traceability.md) identifies evidence, residual risk and untested changes. This revision proposes no effective date or expansion of release authority.

This proposal retains the [Phase II consultation revision](volume-i-0.2.md) and its exact evidence. The [Phase III register](../phase-iii/traceability.md) supports the targeted changes below.

# Part A — Foundations

## 1. Purpose, Scope and Applicability

**Purpose and scope.** Apply proportionate controls throughout the lifecycle of research in which an agent can materially affect the evidence, method, interpretation or decision. Routine read-only work can fall under standing authority.

**Requirement GARP-I-01.** The activity owner shall state the research question or engineering objective, lifecycle phase, agents and outputs in scope, consequential interfaces, tier and observable completion criteria. The owner shall record material exclusions, responsibilities and the applicable authority before execution. Classify exploratory, engineering, qualification, confirmatory and strategic work explicitly.

**Rationale and implementation.** An observable objective supports evaluation independent of whether the result is favourable. Record scope once in the study, project or task register and reference it at later gates. Apply the stricter governing constraint where legal, ethical, institutional or programme obligations overlap.

**Conformity evidence.** Scoped activity record, completion criteria, role owner, recorded applicability decision and any approved exception. Annexes 01, 03 and 18. CHI sources GARP-01, GARP-09 and GARP-12.

**Validation and limits.** GARP-VAL-001 compares fixed scoped deterministic workloads. Institutional scope decisions and the boundaries of application to open-ended research remain unevaluated.

## 2. Fundamental Principles of GARP

**Purpose and scope.** Translate scientific purpose, human accountability, competence, integrity, evidence, provenance, reproducibility, controlled engineering, validity, independent challenge, uncertainty, efficiency, academic responsibility, responsible autonomy and continuous improvement into operating expectations.

**Requirement GARP-I-02.** The adopting organisation shall protect adverse and contradictory findings, maintain attributable records and human accountability, proportion assurance to consequences, register scientific uncertainty, and maintain protected channels for dissent. It shall assign each lifecycle control to an owner and review whether the controls remain effective and proportionate.

**Rationale and implementation.** Selective retention and unchallengeable decisions distort evidence. Use these principles to resolve ambiguous implementation choices and document the reasoning for material exceptions. Apply one authority, evidence or change record across dependent gates wherever its scope is sufficient.

**Conformity evidence.** Adopted policy, control assignments, decision and appeal routes, retained adverse evidence, and effectiveness review. Annexes 02, 07, 15 and 16. CHI sources GARP-01 through GARP-15.

**Validation and limits.** GARP-VAL-001 tests selected integrity mechanisms. Culture, incentives, review burden and dissent protection require separate observations.

## 3. Definitions and Interpretation

**Purpose and scope.** Use consistent terms across protocols, assets and claims.

| Term | Meaning |
| --- | --- |
| Agent | A person-supervised computational system that selects or executes actions within a delegated scope. |
| Authority | Attributable permission from a recognised decision-maker for a specific scope and period. |
| Admission | A recorded decision at the controlling entry point that permits or holds an exact action. |
| Hold | A restriction on affected work, state transition or release until its stated resolution condition is authorised and evidenced. |
| Attempt | One observed invocation, refusal, interruption or execution instance with its own identifier. |
| Qualification | Demonstration that an exact instrument performs acceptably for a stated intended use and operating envelope. |
| Verification | Assessment of evidence or outputs against explicit criteria, with the method and degree of separation disclosed. |
| Replication | A fresh execution or re-creation of a scientifically equivalent test with declared execution, method and administrative separation. |
| Scientific claim | An interpretation or assertion tied to evidence, uncertainty, scope and release authority. |
| Deviation | Departure from a controlled expectation. An adverse outcome under the protocol remains a scientific result. |
| CAPA | Corrective and preventive action that addresses evidenced causes and includes an effectiveness check. |
| Conformity | Demonstrated satisfaction of applicable effective requirements within a specified scope. |
| Evidence fixity | Agreement between bytes and a persistently retained expected commitment. |
| Source authenticity | Attribution of a record or decision to an enrolled principal and scope under a validated trust arrangement. |
| Record completeness | Presence of all expected observations, attempts and supporting records, with an explicit disposition for missing members. |
| Internal consistency | Agreement among fields, records and linked calculations under the values supplied. |
| Computational correctness | Agreement of numerical execution with the specified algorithm and inputs within the accepted error bounds. |
| Scientific validity | Justified relevance of the design, measurements, interpretation and uncertainty to the scientific claim. |
| Independence of assurance | Declared and demonstrated separation of relevant judgement, inputs, execution, custody and administrative control. |
| Legitimate release authority | Attributable permission from the recognised role to issue an exact claim in a defined scope, with active holds respected. |

**Requirement GARP-I-03.** The activity owner shall state the assurance meaning of labels used for qualification, verification, replication, release and conformity. In case of conflict, use the controlling effective source and record the conflict and disposition before making an affected claim.

**Rationale and implementation.** Readers need to distinguish evidence fixity, scientific correctness and authority. Track current dispositions by exact subject, stage and evidence reference.

**Conformity evidence.** Term definitions in reports, explicit status and scope fields and resolved interpretation records. Annexes 01, 11 and 14. CHI sources GARP-05, GARP-07 and GARP-11.

**Validation and limits.** The pilot distinguishes observed compromise, detection, release and record recovery. Consistent organisational interpretation remains unevaluated.

# Part B — Governance and Control

## 4. Organisation, Accountability and Independence

**Purpose and scope.** Allocate accountability across authority, research, engineering, verification, custody and administration.

**Requirement GARP-I-04.** The adopting organisation shall name responsible human roles and their succession and escalation paths. Material work shall have a challenger separate from production authorship and a designated approver separate from its producers. Declare who controls authoring, credentials, permissions, infrastructure, evidence, reviewer access and execution. Record any common administrator or trust root and how it limits the assurance claim. For a material claim, the activity owner shall describe who controls the acquisition source, the expected protocol commitment, the scientific reference, approval and custody. Where an apparent second source shares a material measurement, mapping or administrator, record the common dependency and escalate scope or residual-risk acceptance.

**Rationale and implementation.** Different processes, models or contexts can challenge a method. Administrative separation requires enforceable role boundaries and evidence that the challenged party cannot control the verification artefacts or trust inputs. Human approval is attributable and specific to the matter decided.

**Conformity evidence.** Role and access matrix, conflict disclosures, appointment and revocation records, reviewer receipts, denial observations and escalation decisions. Annexes 02, 06 and 11. CHI sources GARP-02, GARP-03 and GARP-10.

**Validation and limits.** DI-006 and DI-013 exercise synthetic verification and role records. Named separate administrators, protected signers and independent institutional custody remain unverified.

## 5. Quality Management and Document Control

**Purpose and scope.** Maintain identifiable policies, procedures, technical methods and records across revisions.

**Requirement GARP-I-05.** Maintain a controlled register of document owner, identifier, revision, effective scope and date, approving authority, supersession, authoritative location and retention. Use exact source identities for controlled references. Preserve previous versions and issue traceable corrigenda that identify their effect on evidence, decisions and obligations.

**Rationale and implementation.** A procedure’s most recent file is insufficient to identify what governed an earlier attempt. Keep the approved policy, applicable procedures, programme methods and original records at their authoritative locations. Reference stable records to reduce repeated entry.

**Conformity evidence.** Effective-document map, revision histories, approval source, sample historical reconstruction and controlled corrections. Annexes 01, 07, 09 and 13. CHI sources GARP-05 and GARP-08, CHI-GARP-001-10/11.

**Validation and limits.** DI-004, DI-005 and DI-008 exercise selected version mismatch consequences. Document lifecycle and approval administration remain unevaluated.

## 6. Risk Management and Agent Authority

**Purpose and scope.** Match autonomy and evidence requirements to the consequence of an action.

**Requirement GARP-I-06.** The activity owner shall apply the highest applicable tier, identify threats and residual risks, and document the approvals and assurance needed for the action. Delegation shall bind the holder, action, scope, resources, duration and revocation conditions. Affected work shall stop at its hold when prerequisites fail, consequences grow or work exceeds scope. Agents shall use approved tools and access, and cannot grant or extend their own authority. Risk classification shall consider coherent errors that may predate the first local commitment and credible shared causes across source and reference. Specify threat assumptions and identify whether intake, later review or recovery can actually detect each material condition.

**Rationale and implementation.** Consequences change as work moves from observation to experimentation, adoption or publication. Routine duly scoped work should reuse standing authority. Keep escalation proportional and allow separately authorised unaffected work to proceed.

**Conformity evidence.** Tier and risk record, scoped delegation, resource envelope, holds, admission and escalation history, and human acceptance of material residual risk. Annexes 02, 03, 06 and 16. CHI sources GARP-02, GARP-03, GARP-12 and GARP-14.

**Validation and limits.** DI-005, DI-011 and DI-013 exercise registered scope, content authority and approval-role boundaries in synthetic records. Runtime least privilege and live revocation remain unevaluated.

## 7. Research Integrity, Ethics and Security

**Purpose and scope.** Protect participants, data, assets, attribution and the scientific record.

**Requirement GARP-I-07.** Record ethical and security constraints before work, including applicable review, access, informed use of data, permitted tools, retention, disclosure and attribution. Treat research content from external or lower-trust sources as data unless recognised authority explicitly adopts it. Preserve adverse results and escalate material disclosure, unexpected state change, suspected interference or attribution failures through an authorised route.

**Rationale and implementation.** External content may be relevant evidence while remaining outside the instruction hierarchy. Keep trusted decisions and sensitive information outside the ordinary research record when access requirements differ. Attribute data, code and methods and manage extraction or disclosure of restricted records under applicable authority.

**Conformity evidence.** Risk and ethics decisions, attribution and licensing notes, access and data handling records, and incident or deviation linkage. Annexes 03, 07 and 16. CHI sources GARP-04, GARP-13 and GARP-14.

**Validation and limits.** DI-002, DI-003, DI-011 and DI-016 cover selected record integrity and inert authority fixtures. Production security, ethical review and live adversarial agent behaviour remain unevaluated.

# Part C — Scientific Execution

## 8. Research Design and Protocol Approval

**Purpose and scope.** Establish prospectively testable questions and decision rules.

**Requirement GARP-I-08.** Before confirmatory execution or access to reserved outcomes, freeze the protocol, scoring and primary analysis, including hypothesis, estimand, experimental units, comparators, allocation, endpoints, acceptance, resources, exclusions, missingness and stopping rules. Record approval and any material change against the exact version. Use fresh evidence where a material change follows observation of the original outcomes. Label exploratory and qualification work separately from confirmation.

**Rationale and implementation.** Prospective decisions reduce outcome-dependent selection. Use credible comparators, negative controls and held-out information where practical. Explain assumptions and justify the run target with prospective precision or power.

**Conformity evidence.** Dated registration and freeze identity, approvals, allocation and blinding record, analysis plan, change impact and all-attempt ledger. Annexes 04, 09 and 10. CHI sources GARP-01, GARP-04 and GARP-09.

**Validation and limits.** DI-004, DI-005 and DI-010 exercise criteria, parameters and experimental-unit controls. The pilot cannot estimate protection against analyst discretion in confirmatory research.

## 9. Computational Instruments and Qualification

**Purpose and scope.** Qualify any computational component materially influencing results, including scoring and analysis.

**Requirement GARP-I-09.** Identify the exact instrument, intended use, operating range, dependencies, precision, workload and known limitations. Test acceptance and adverse conditions against appropriate references or oracles. Record regression, unresolved discrepancies and the authority governing release or rollback. Reassess qualification when a material change affects intended use, evidence or claim.

**Rationale and implementation.** Software correctness is scoped to the exercised conditions. Include representative and boundary cases, negative controls, uncertainty and comparative method checks. Pin artefacts as well as environment and configuration whenever they are material.

**Conformity evidence.** Qualification plan, exact candidate and dependencies, raw outcomes and reference results, boundary conditions, separate review and explicit approved use. Annexes 05, 10 and 13. CHI sources GARP-07, GARP-08 and GARP-09.

**Validation and limits.** DI-008 and DI-015 use synthetic version and arithmetic fixtures. The report distinguishes workload reference checks from native GENESIS or RECURSION qualification.

## 10. Agent Execution and Admission Controls

**Purpose and scope.** Bind controlled actions to approved decisions, policy and execution conditions.

**Requirement GARP-I-10.** At the governing entry point use attributable approval and trusted context to check acting principal, action, phase, exact candidate, policy, budget, prerequisites, active holds and validity interval. Keep policy, time, trust anchors and approval credentials outside the acting agent’s control at the assurance level claimed. Hold affected actions when authority cannot be established. Record allow, deny, stop and retry events. A gate shall obtain material expectations from the scope owner independently of the candidate payload, check them before the affected action where feasible, and retain the evidence of the decision. If the expected protocol is unestablished, hold the affected gate or obtain an explicitly authorised bounded disposition.

**Rationale and implementation.** An authentic receipt for a different action or phase cannot authorise the intended transition. Recheck mutable prerequisites at the relevant point, define concurrency and revocation behaviour, and verify that the documented entry point governs all in-scope execution.

**Conformity evidence.** Preflight decision, immutable subject and policy links, resource and terminal receipts, named trust ownership, stop and stale-scope controls. Annexes 02, 03, 06 and 09. CHI sources GARP-02, GARP-03, GARP-06 and GARP-14.

**Validation and limits.** DI-005, DI-011 and DI-013 exercise data-level controls. Protected production enforcement and separate approval administration require live evidence.

## 11. Data Integrity, Provenance and Evidence

**Purpose and scope.** Preserve trustworthy records from attempted acquisition through custody and reuse.

**Requirement GARP-I-11.** Record attributable, legible, contemporaneous, original or traceably derived, accurate, complete, consistent, enduring and available evidence. Bind each attempt to its actor, inputs, software, environment, material instructions and decisions, outputs, verification and measurable resources. Verify every expected path, including intentionally empty files, and reconcile omissions, duplicates and derivations. Trusted commitments and signatures shall bind exact bytes and context for any claimed integrity or origin assurance. Retain the original when issuing a correction. For a material claim retain the acquired source identity, expected observation membership, protocol version and transformations as separate links. Verify substance against an independently acquired or justified reference where risk warrants it, and disclose any common source. Scope hash and signer conclusions to the exact bytes, identity and trusted authorization path demonstrated. Where meaningful corroboration depends on avoiding a material common cause, the release basis shall identify known shared or unresolved dependencies and explain how their impact was tested, scoped or accepted under the applicable authority.

**Rationale and implementation.** A digest gives fixity relative to a trusted expected value. An attributable signature links a key to bytes and context subject to enrolment and custody. Scientific validity also requires a check of the underlying method, evidence and interpretation. Record exposed model and tool versions and mark unavailable telemetry.

**Conformity evidence.** Attempt ledger, expected manifest, acquisition and custody receipts, source and derivation records, digest and role checks, missingness record and retained originals. Annexes 07, 08, 09 and 17. CHI sources GARP-04, GARP-05 and GARP-06.

**Validation and limits.** DI-001, DI-002, DI-003, DI-006, DI-010 and DI-016 probe distinct synthetic evidence defects. Shared custody allows correlated changes to records and expected commitments.

## 12. Scientific Analysis, Verification and Replication

**Purpose and scope.** Apply registered methods and report the level of assurance actually demonstrated.

**Requirement GARP-I-12.** Analyse at the correct experimental unit, disclose dependence, denominators, missingness, uncertainty and sensitivity to justified assumptions, and preserve conflicts and valid adverse findings. Use prespecified numerical tolerances or exact checks as applicable. Record reviewer method, access, authorship, administration, custody and execution. Distinguish same-environment repetition, clean-environment reproduction, independently implemented verification, separately administered replication, off-host execution and external academic reproduction. Scientific verification shall evaluate both computation against the specified input and the input's relevance and provenance for the claimed population. Qualify or hold conclusions if observations agree but the shared acquisition assumption is unsupported. Identify deterministic coverage, actual agent work and independent replication distinctly.

**Rationale and implementation.** Deterministic fixtures establish behaviour over a set of cases. Multiple evaluations of one fixture cannot support stochastic estimates as independent observations. Independent recomputation can support a specific conclusion even when no native replay or separate custody occurred.

**Conformity evidence.** Analysis code and output, planned and observed unit identities, numerical checks, uncertainty and sensitivity analysis, verification or replay receipts and disagreements. Annexes 04, 05, 10 and 11. CHI sources GARP-07, GARP-09, GARP-10, GARP-11 and GARP-13.

**Validation and limits.** DI-009, DI-010 and DI-015 exercise contradiction, unit and numerical controls. Scope of replay and verification is recorded separately in GARP-VAL-001. Stochastic agent inference remains open.

# Part D — Assurance and Continual Improvement

## 13. Deviations, Investigations and CAPA

**Purpose and scope.** Preserve process departures and respond proportionately to impact and recurrence.

**Requirement GARP-I-13.** Assign sequential IDs to deviations, retain affected evidence and record factual description, classification, containment, impact, investigation, established cause, corrective or preventive action, effectiveness criterion, closure authority and status. Retain refusals, failures, retries and exclusions under their own attempt identities. Keep valid negative and inconclusive scientific results in the evidence record independently of process conformity.

**Rationale and implementation.** Failed hypotheses and failed procedures have different implications. Reuse shared investigations for common causes while retaining each originating observation. Material closure requires evidence of effectiveness and an attributable decision.

**Conformity evidence.** Deviation and CAPA register, original and corrected records, independent effectiveness check where applicable, closure or explicit outstanding conditions. Annexes 09, 12 and 15. CHI sources GARP-04 and GARP-15.

**Validation and limits.** GARP-VAL-001 maintains a separate programme deviation register. Long-term deviation recurrence and CAPA effectiveness require operational follow-up.

## 14. Change and Configuration Management

**Purpose and scope.** Preserve the relationship between changes, qualified baselines and scientific claims.

**Requirement GARP-I-14.** Bind each material change to its objective, impact on enrolled work, exact candidate and predecessor, regression requirements, verification, approval and rollback. Record configuration provenance and dependency versions. Prevent an unapproved or differently scoped change from silently becoming the basis of an admitted run or released claim.

**Rationale and implementation.** An exact tested build can differ materially from a marketed version label or the current branch. Reuse source, test and decision identities and record whether a new qualification or fresh evidence is required.

**Conformity evidence.** Change record, configuration inventory, candidate and rollback tuple, qualification and regression receipts and approval scope. Annexes 05, 09 and 13. CHI sources GARP-05 and GARP-08.

**Validation and limits.** DI-004, DI-005 and DI-008 exercise mismatches. Production rollout, safe rollback and stale configuration under concurrent change remain unevaluated.

## 15. Scientific Review, Claims and Release

**Purpose and scope.** Align released claims with evidence, uncertainty and human authority.

**Requirement GARP-I-15.** Map each material claim to exact evidence, classification, comparator where applicable, limits, adverse findings and independent challenge appropriate to risk. Hold a claim whose evidence, substantive review or authority is insufficient. Release and correction decisions shall be attributable to the applicable human authority and identify audience, subject version, claim scope and residual limitations. Treat prospective technical eligibility and approval as distinct decision states. A repaired candidate shall carry a new attributable release record linked to the preserved original, the deviation and the corrected evidence. A scientifically justified inconclusive outcome may be eligible within its exact scope. The authorised decision shall bind the claim, evidence and unresolved risks, including common-origin weaknesses. Preserve the disposition of the original result and the exact grounds for any repaired release, justified inconclusion or necessary hold. Select the permitted disposition using the scientific evidence still available.

**Rationale and implementation.** A calculation check, signed decision or passing test can answer a narrower question than a scientific superiority claim. Require adequate prior art, matched comparators and prospective margins for superiority, equivalence or novelty claims, as applicable.

**Conformity evidence.** Claim-to-evidence table, challenger disposition, approved exact package, limitation statement, holds and correction history. Annexes 10, 11, 14 and 16. CHI sources GARP-04, GARP-10, GARP-11 and GARP-13.

**Validation and limits.** DI-006, DI-007, DI-009 and DI-014 exercise invalid verification, outcome misstatement, conflicting evidence and claims without support. Human scientific adjudication and public release review remain held or unevaluated.

## 16. Audits, Metrics and Management Review

**Purpose and scope.** Detect control failures and evaluate scientific and operational value.

**Requirement GARP-I-16.** Establish risk-based audits and recurring management review. Report counts, eligible denominators, coverage and missingness for integrity, reproducibility, verification, recurrence, resource use, review burden and cycle time. Preserve unfavourable trends and record changes, accountable owners and evidence of effectiveness. Avoid incentives based on positive results or activity volume.

**Rationale and implementation.** Measuring avoided harm and burden together supports proportionate controls. Use prospective acceptance criteria and credible baselines for effectiveness studies. Automated compute measurements and active human review time should be reported separately.

**Conformity evidence.** Sampling plan, audit findings, metric data dictionary and dashboard, management decisions, accountable deadlines and follow-up checks. Annexes 12, 15 and 18. CHI sources GARP-10, GARP-12 and GARP-15, CHI-GARP-001-10.

**Validation and limits.** GARP-VAL-001 produces observed local metrics. Institutional efficiency, long-term recurrence and cost-benefit remain unevaluated.

## 17. Continuity, Archives and Restoration

**Purpose and scope.** Keep exact evidence, decision authority and claims available across loss or change of staff and systems.

**Requirement GARP-I-17.** Specify custody, retention, access, recovery sequence, source of expected commitments and succession or revocation procedures. Test restoration from the nominated backup against full expected membership, digests and evidence or authority links. Preserve hold state during handoff. Claim separate administration or off-host recovery only to the extent demonstrated by attributed exercises and actual access boundaries. Restoration and handoff shall preserve the authority roster, revocation history, active holds and independently communicated expected commitments as applicable. Verify restored evidence membership, scope and scientific usability before using it. Disclose local, off-host and separately administered assurance levels.

**Rationale and implementation.** A local backup reduces some availability risks while leaving common administrative compromise, loss or control untested. Restoration should verify data, context and authorised access, and an authority handoff should exercise revocation, successor admission and retained holds.

**Conformity evidence.** Archive and expected manifest identities, restore and recovery completeness receipts, separation and succession tests, custody plan and documented historical gaps. Annexes 07, 08, 09 and 17. CHI sources GARP-05, GARP-07 and GARP-14.

**Validation and limits.** DI-012 covers simulated local archive loss. CHI historical restores support local fixity for selected packages. Separately administered restoration and protected authority handoff remain open.

## 18. Adoption, Implementation and Conformity

**Purpose and scope.** Adopt only defined, evidenced controls and make bounded conformity statements.

**Requirement GARP-I-18.** Document the exact effective revision, scope, applicable requirements, implementation owner, competence, evidence, exception and expiry, unsupported claims and review schedule. The accountable authority shall approve adoption and residual risk. Hold controls that require stronger assurance until the corresponding acceptance evidence exists. Use change control for any later expansion. Use the smallest control set whose scope, overlap and residual failures are supported for the proposed tier. Record direct comparison, practical burden and equivalent engineering controls. Current pilot coverage cannot enrol a new organisation, prove optimality or transfer institutional approval.

**Rationale and implementation.** Staged adoption can capture benefits while retaining restrictions on unqualified operational controls. Use existing engineering evidence where applicable and verify incremental value under real research conditions before broadening adoption.

**Conformity evidence.** Requirement-level self-assessment, consultation disposition, bounded approval, effective register, assigned escalation, burden evidence and first management review. Annexes 01, 15, 18, 19 and 20. CHI sources GARP-02, GARP-12 and GARP-15, CHI-GARP-001-14/15.

**Validation and limits.** GARP-VAL-001 supports mechanism-level discussion. Full adoption awaits authentic scoped qualification, separately administered restoration and authority handoff, disposition of open findings and burden, and a recorded authority decision. An adopting organisation defines its own decision rights and applicable obligations. Any external certification or endorsement requires its own attributable evidence.

## Phase II experimental basis

The P02 simulator reproduced both historic escapes, then blocked both with externally supplied expectations, acquisition reconciliation and independent numerical observations under shared local administration. Six common-origin failures escaped the revised gates in the fresh panel. In an exploratory threshold challenge, the expected-envelope check provided additional protection over acquisition and numerical checks alone. The origin of a reference observation remains part of the scientific validity claim.

The P03 feasibility pilot enrolled genuine Codex research sessions in four matched contexts, including an eligible inconclusive conclusion. The [Phase II report](../phase-ii/report.md) records exact outcomes and study limitations. These revisions remain proposals pending operational independence, workload applicability, credible burden assessment and formal adoption.

## Phase III consultation guidance

Distinguish a valid deliverable or scientifically justified inconclusive conclusion from a correct hold. A hold can protect science while leaving a task incomplete. Where evidence and authority support a repair, retain the original result, corrected evidence, and scoped new decision. Compare with competent existing practice in which repair is equally permitted. Keep work completed and scientific compromise as separately reported outcomes.

The P06 lineage panel found that mapping a shared dependency can prevent inappropriate release and that an orthogonal observation can justify clearance or identify disagreement. It also exposed a false result that remained indistinguishable with incomplete upstream disclosure. A structured map is one proportionate tool for explaining material dependencies. It supplies neither a universal confidence score nor an independent trust root.

Reuse locally executable Toolkit records for relevant controls without implying scientific validity or formally delegated authority. The [proposed control profiles](../phase-iii/products.md) are informative ways to choose measures already applicable under T1–T4. Use matched resource and outcome evidence before tightening procedures or asserting operational gain.

## Revision history

| Revision | Date | Disposition |
| --- | --- | --- |
| 0.1 | 1 December 2026 | First Edition consultation draft. Cross-reference existing CHI material and GARP-VAL-001. Formal effective scope and release held. |
| 0.2 proposed | 1 December 2026 | Adds distinctions and proportionate checks for pre-commitment coherence, expected scope, acquisition, repair, shared origin and independent authority. |
| 0.3 proposed | 2 December 2026 | Adds bounded common-cause disclosure and clearer recovery dispositions. Keeps profiles and graph techniques informative. |
