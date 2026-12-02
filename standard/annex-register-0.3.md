# GARP technical annex register

**Document GARP-REG-ANX · Proposed revision 0.3 · 2 December 2026 · Consultation draft**

This register classifies the proposed technical annex series for [Volume I](volume-i-0.3.md). Normative entries give the proposed minimum technical provisions for the linked chapters, subject to applicability, final drafting and adoption. Informative entries provide reusable methods or examples. The provisions below form the consultation scope for each annex. Existing CHI procedures are identified in the [institutional crosswalk](chi-crosswalk.md).

| Annex | Title | Classification | Volume I chapters | Consultation scope and operating provisions |
| --- | --- | --- | --- | --- |
| GARP-ANX-01 | Document Hierarchy and Numbering | Normative | 01, 03, 05, 18 | Maintain the hierarchy of governing policy, applicable standard and procedure, approved technical method, and authoritative record. Assign an identifier once. Link revisions, effective status, approver, predecessor and corrigenda. Register exact versions of adopted normative references. |
| GARP-ANX-02 | Governance Roles and Authority | Normative | 02, 04, 06, 10 | Assign human accountable authority and define research, engineering, verification, custody and administrative functions. Record delegations, competence, conflicting roles, revocation, successor and escalation route. |
| GARP-ANX-03 | Risk Classification and Control Tiers | Normative | 01, 06, 07, 10 | Classify at the highest triggered tier. Record scope, consequence, likelihood or uncertainty, assurance dependencies, resource ceilings and escalation triggers. Define and maintain affected holds. |
| GARP-ANX-04 | Research Protocols and Preregistration | Normative | 08, 12 | Bind the frozen protocol to scope, workload and exact instrument, unit and allocation, protected outcomes, parameters, endpoints, analytical method, missingness and stopping rules. Give material changes a distinct revision and prospective approval. |
| GARP-ANX-05 | Instrument Qualification | Normative | 09, 12, 14 | Specify intended use, exact candidate and dependencies, anticipated failure modes, reference observations, negative cases, acceptance limits, separate review and requalification conditions. Keep registration, passing evidence and release decision distinct. |
| GARP-ANX-06 | Agent Admission and Hold Controls | Normative | 04, 06, 10 | Check principal, action, candidate, phase, authority scope, policy, budget, prerequisite and hold status at the authorised entry point. Preserve allowed, denied and interrupted attempts. Demonstrate trust ownership and revocation when claiming enforced authority. |
| GARP-ANX-07 | Evidence and Provenance | Normative | 02, 05, 07, 11, 17 | Enrol expected sources and records, link to original acquisition and all transformations, verify membership and preserve adverse, missing and contradictory evidence. Record retention, accessibility and material custody changes. |
| GARP-ANX-08 | Cryptographic Integrity and Authenticity | Normative | 11, 17 | Define the byte representation, root, algorithm and trusted expected digest source. Verify path existence, including zero-length members, and compare bytes. Where approval authenticity is required, validate signer enrolment, role, bound subject, expiry and revocation under separately owned trust at the claimed assurance level. |
| GARP-ANX-09 | Data and Execution Records | Normative | 05, 08, 10, 11, 13, 14, 17 | Preserve a dated ledger of planned and observed attempts, including refusals, partial runs, caps and retries. Relate each to inputs, tool and actor identities, output membership, status, runtime and measured resources. Identify unavailable fields and reasons. |
| GARP-ANX-10 | Statistical and Numerical Assurance | Normative | 08, 09, 12, 15 | Define estimands, units and dependence, denominators, precision, multiplicity, valid exclusions and numerical error criteria. Preserve deterministic case coverage separately from stochastic inference. Specify exact or tolerance-based comparison and rerun checks. |
| GARP-ANX-11 | Independence and Replication | Normative | 03, 04, 12, 15 | Declare separation of author, reviewer, implementation, operator, credentials, admin, custody, expected evidence and host. Bind verification to scope and exact subject and preserve discrepancies. Make each reproducibility claim only at its demonstrated level. |
| GARP-ANX-12 | Deviations, Investigations and CAPA | Normative | 13, 16 | Assign sequential identifiers to process departures and link original evidence. Record impact, containment, established causes, action ownership and verification criteria. Make closure attributable and retain adverse records and unresolved status. |
| GARP-ANX-13 | Change and Configuration Control | Normative | 05, 09, 14 | Register predecessor and candidate, effective environment, interface and impact, qualification prerequisites, regressions, rollback and authorisation. Trace scope changes to protocol and affected claim decisions. |
| GARP-ANX-14 | Review and Scientific Claim Release | Normative | 03, 15 | Link claims to exact supporting and conflicting evidence, uncertainty, limitations and verification. Identify release authority, disclosure conditions and correction path. Hold unsupported or unauthorised claims. |
| GARP-ANX-15 | Metrics and Management Review | Normative | 02, 13, 16, 18 | Define cohort, unit, numerator, denominator, missingness and measurement route for each metric. Review burden and effectiveness with named owners and closure criteria and preserve adverse trends. |
| GARP-ANX-16 | Security, Ethics and Responsible Conduct | Normative | 02, 06, 07, 15 | Apply authorised handling and access, approved ethical and attribution rules, oversight of autonomy, controls for untrusted input and proportionate incident escalation. Record actual authority and evidence for sharing. |
| GARP-ANX-17 | Archive, Recovery and Authority Handoff | Normative | 11, 17 | Specify inventory, protected commitments, custody, retention and restore procedures. Rehearse exact recovery, valid successor and revoked-authority denial, including persistence of active holds. Describe administrative and host separation actually exercised. |
| GARP-ANX-18 | Adoption and Self-Assessment | Informative | 01, 16, 18 | Use a scoped gap assessment and evidence-based plan for pilot, adoption, exceptions and recurring review. The binding decision and conformity requirements are in Volume I Chapter 18. |
| GARP-ANX-19 | Public Implementation Templates | Informative | 18 | Reuse the [implementation templates](implementation-templates.md) or an equivalent system carrying the same applicable data and approved references. |
| GARP-ANX-20 | Reference Implementation and Test Cases | Informative | 18 | Use the [GARP-VAL-001 protocol](../validation/protocol.md), analysis and controlled evidence as a deterministic implementation example. Extend tests prospectively and qualify for each intended use. Production deployment and stochastic inference require additional evidence. |

## Phase II consultation provisions

| Annex | Proposed addition | Supporting basis |
| --- | --- | --- |
| 02, 03, 06 | Identify the owner of the expected scope independently of the submitted artifact. Record shared administrators and acquisition dependencies. Check approval scope and unresolved holds before acting. | P02 threshold supplement and common-mode failures |
| 04, 07, 08 | Bind a protected expected protocol commitment and expected observation membership. Distinguish byte agreement, provenance completeness and source authority. Enumerate shared-origin dependencies and their risk. | P02 acquisition factorial and shared-origin escapes |
| 05, 10, 11 | Prefer independent substantive reference observations at material risk. Describe shared data, mapping and model dependencies. Distinguish an independent method from separate observation and administration. | P02 reference contribution and P03 feasibility boundaries |
| 12, 14 | Preserve superseded evidence and link repairs to their new decision. Distinguish an eligible inconclusive result from an unresolved release hold. | P03 matched submissions and acquisition challenge |
| 15, 18 | Measure successful equivalent work, holds, effort and relevant incremental engineering controls. Record panel adequacy and uncertainty before adoption. | P02 clean-path cost and P03 feasibility |
| 17 | Verify handoff, revocation, open holds and expected manifest provenance separately from archive copy equality. | Phase II independence assessment |
| 19, 20 | Add toolkit records and Phase II methods as informative scoped examples. Keep reserved challenge material within internal custody. | GARP-TOOL-001 and Phase II methods |

[Phase II traceability](../phase-ii/traceability.md) · [Revision 0.1](annex-register.md)

## Phase III consultation addendum

| Annex | Proposed addition | Supporting basis |
| --- | --- | --- |
| 03, 07, 10, 11 | At material risk document whether data acquisition, calibration, software, protocol or a numerical constant controls multiple observations. Identify what an independently issued reference would change. A directed dependency map is an informative implementation option. | P06 lineage coverage and residual common-origin failure |
| 12, 14 | Record detection, recovery, release and scientifically necessary hold separately. Link a repaired claim to the preserved original attempt, adjudicated evidence and allowed conclusion. Distinguish the validity of a claim from the exact eligibility decision. | P05 matched recovery and abstention protocol |
| 15, 18 | Classify equal-budget delivery, challenged release, review time and rework separately, and identify unmeasured labour or credit. Consider Core, Controlled and High Assurance profiles as informative interpretations of current risk tiers. | P05 and GARP-VAL-004 proxy measurements |
| 19, 20 | Reference reproducible exact Toolkit test identities, authority scope, record types, native suitability and export limits. Use equivalent existing controls where demonstrated. | GARP-TOOL-001-Q02 and native isolated integration |

[Phase III traceability](../phase-iii/traceability.md) · [Revision 0.2](annex-register-0.2.md)

## Risk tier decision table

This table is the consultation provision for Annex 03. An adopter maintains a threshold and prohibited-action register within its scope.

| Tier | Trigger and typical activity | Minimum authority and evidence |
| --- | --- | --- |
| T1 Routine | Read-only review, documentation or existing approved checks inside established data and permissions. | Standing role and scope, existing task metadata or repository history, ordinary mandated review where applicable. |
| T2 Controlled development | Bounded code changes, exploratory studies or performance work with known reversible effects. | Named delegation, objective, isolated or reversible scope, verification and resource envelope, plus review proportionate to impact. |
| T3 Material | Confirmation, production release, architecture or qualified baseline change. | Prospective exact-subject decision from the accountable authority or permitted named delegate, freeze, independent challenge, prerequisites, rollback and holds. |
| T4 Critical | External findings, strong novelty or superiority claims, substantial permission or autonomy expansion, or material evidence custody transfer. | Explicit accountable human approval, signed or equivalently attributable release and assurance appropriate to claimed separation and consequence. |

Scope drift, unmet prerequisites, stale approvals, unauthorised inputs, excessive spend, changes in instrument or protocol, or stronger proposed claims trigger reassessment and an affected-action hold until resolved.

## Record dispositions

A register should assign each state to the exact subject and decision type. Proposed identifies a controlled design awaiting decision. Implemented identifies present functionality. Executed identifies observed attempts. Verified states which objects, scientific outcomes or checks were assessed. Independently replicated identifies an explicitly declared independent execution and its result. Qualified specifies intended use and operating envelope. Held records a controlling restriction and exit criteria. Failed preserves the precise failed criterion and evidence. An effective register can hold different states for one subject across qualification, operational approval and claim release.

## Revision history

| Revision | Date | Disposition |
| --- | --- | --- |
| 0.1 | 1 December 2026 | Registered all 20 proposed annexes, their classification and consultation scope. |
| 0.2 proposed | 1 December 2026 | Adds Phase II consultation provisions and retains all 20 annex identities and classifications. |
| 0.3 proposed | 2 December 2026 | Adds Phase III recovery, lineage, outcomes, profiles and Toolkit guidance. Historic identities retained. |
