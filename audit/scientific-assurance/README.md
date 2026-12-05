# GARP Scientific Assurance Division

**Division charter · Founding Director instruction · 4 December 2026 · Internal**

The Division examines whether scientific claims deserve acceptance at their stated scope. It establishes five specialist teams and a coordinating Chief Scientific Auditor function. Its remit includes the evidence, computations, inference, interpretation and scientific contribution of each submission. Work is commissioned by claim and scientific risk. Teams use existing records and the smallest examination that can change a decision. The Founding Director retains final scientific acceptance and authority over circulation and additional research.

## Specialist team charters

| Team | Mandate and decision |
| --- | --- |
| **GARP-DI · Data Integrity** | Apply ALCOA+ to authenticity, attribution, contemporaneity, legibility, accuracy, originality of records, completeness, consistency, retention and availability. Examine source provenance, evidence custody, transformations, software and execution lineage, failures and scoped resource reporting. Decide whether the records are trustworthy and sufficient for their intended use. Record historical authenticity separately from what independent reconstruction establishes. |
| **GARP-CV · Computational Validity** | Qualify computational instruments. Examine algorithms, mathematical calculations, analytical code, numerical accuracy, test coverage, proofs, certificates, reproducibility and failure handling. Decide whether results follow correctly from the specified inputs and rules. Use alternative implementations or independent proof checks where they can catch errors shared by a replay. Record domains, tolerances and what the checks cover. |
| **GARP-ST · Statistical Validity** | Examine design, sampling units, estimands, power, testing, effects and intervals, multiplicity, selection, dependence, confounding, information leakage, predictive validation and statistical generalisability. Decide whether observations and methods support the inference. Distinguish exploratory from confirmatory status and mark deterministic claims without statistical inference as not applicable. |
| **GARP-SV · Scientific Validity** | Examine discipline-specific methodology, assumptions, measurement validity, biological or physical plausibility, independent experimental replication, causal interpretation, scientific generalisation and study limitations. Decide what conclusion the evidence supports, including when calculations are correct. In mathematics, check the alignment of the question, definitions, theorem scope and interpretation. |
| **GARP-OR · Originality and Scientific Contribution** | Verify primary literature, source versions, corrections and withdrawals. Examine precedence, equivalent formulations, priority, significance, manuscript suitability, external specialist review and publication and AI disclosure requirements. Distinguish new contributions, reproductions, elementary derivations, quantitative refinements and established mechanisms. A bounded search can establish its coverage and results. Priority requires affirmative evidence. |

### Formal Verification Unit

GARP-CV houses the permanent Formal Verification Unit under GARP-FV-001. It maintains the Lean instrument, proof and certificate workflows and declaration-level qualification records. [Unit and workflow](../../formal-verification/README.md)

## Chief Scientific Auditor

The Chief commissions the audit, approves claim identifiers and evidence scope, routes decisions, and assigns one lead for each overlapping check. The Chief protects independent first assessments, coordinates proportionate follow-up, and reports claim-level acceptance recommendations, limitations, open issues and resource use to the Founding Director. Scientific disagreement is resolved by identifying the disputed assumption or evidence and, where useful, commissioning a focused check within scope. The report retains each position and its evidential basis even if the Chief recommends one disposition. The Chief preserves adverse findings and records the rationale for any decision to defer, narrow or end examination. The Director records final decisions separately.

## Assurance responsibility and applicability

One team owns each finding. A claim can have several independent domain dispositions. DI authenticates an input, CV checks what runs on it, ST checks the inference, SV checks what the inference means, and OR checks what is already known and what the work contributes. For example, DI documents assay or software lineage, ST examines how shared lineage affects dependence, and SV decides what counts as replication. One authenticated record can support all three judgments. CV owns a proof check while SV owns the mapping from theorem to research question. OR owns a source's withdrawal and priority status while DI owns the identity and custody of the copy examined.

**Lead** means normally decision-critical. **Targeted** means examine when material to the claim. **N/A** is claim-specific and requires a reason. The matrix guides routing for typical submissions.

| Discipline | DI | CV | ST | SV | OR |
| --- | --- | --- | --- | --- | --- |
| Pure mathematics | Targeted · proof source and versions | Lead · proof, counterexamples | N/A for deduction. Targeted for inferential experiments | Lead · definitions and theorem scope | Targeted · equivalent theorem and priority |
| Computational mathematics | Lead · run and certificate identity | Lead · witness, exhaustion and numerical bounds | N/A for exact deterministic claims. Lead for sampled inference | Lead · model and finite versus general scope | Targeted · exact and equivalent prior results |
| Computational biology | Lead · datasets, identifiers and transformations | Lead · pipeline and validation code | Lead · estimand, leakage and dependence | Lead · measurement, biological meaning and transport | Targeted · methods and exact empirical contribution |
| Empirical biology | Lead · sample and assay lineage | Targeted · instruments and analytical code | Lead · design, selection and uncertainty | Lead · biological validity, causality and replication | Targeted · intervention or result precedent and significance |
| Chemistry | Lead · sample identity and instrument records | Targeted · calculations and simulations | Lead when claims depend on sampled measurements or calibration | Lead · analytical specificity, method and scope | Targeted · compound, reaction and method precedent |
| Physics | Lead for measured inputs and run records | Lead for theory or simulations with material computation | Lead for measured or stochastic inference | Lead · physical assumptions, calibration and scope | Targeted · equivalent models and priority |
| Computational engineering | Lead · requirements, inputs and execution versions | Lead · verification, convergence and failure modes | Targeted · reliability, uncertainty and sampled tests | Lead · boundary conditions and validation against use | Targeted · precedent and claimed improvements |
| Statistical research | Lead for empirical and simulation evidence | Lead · derivations and simulation checks | Lead · estimand, design and calibration | Targeted · theoretical assumptions and application scope | Targeted · equivalent estimators or results |

## Director records

- [Director acceptance and authorisation](director-disposition.md)
- [Retrospective register of 25 findings and cross-disciplinary analysis](historical-findings.md)
- [Claim-level acceptance and specialist assessment templates](assessment.md)
- [Operating model, resource assessment and next-audit readiness](operations.md)
- [Academic research position and evidential status](../../publication/academic/supplements/scientific-assurance-division.md)
