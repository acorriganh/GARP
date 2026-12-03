# GARP-VAL-001 · Director redesign submission

**2 December 2026 · Internal design review**

The Phase IV execution programme is suspended. The primary comparison is now GARP-assisted versus otherwise equivalent unassisted autonomous researchers. This package preserves prior outcomes and establishes a local development and scoring basis. It creates no agentic trial result.

| Director deliverable | Material |
| --- | --- |
| Retrospective comparator, prompts and actual controls | [Applicability review](historical/retrospective.md) · [Verbatim archival instructions](historical/briefs.md) |
| Research question, hypotheses, A–D architecture, fairness, resources and staged gates | [Consolidated design](design.md) |
| Ten challenge families and two clean controls | [Development catalogue and evidence environments](development/cases.json) · [Full operator assignment examples for all arms](review/operator-examples.zip) |
| Exact common and treatment text | [Common instruction](development/operator.md) · [General guidance](development/arm-b.md) · [GARP instruction](development/arm-c.md) · [GARP operator aid](development/garp-research-aid.md) |
| Hidden references and alternative approaches | [Curator-only reference cards](reference/cases.md) |
| Scientific scoring, critical failure and actual process evidence | [Adjudication plan](review/adjudication.md) · [Decision rubric source](reference/score.py) · [Calibration memo examples](review/calibration.md) |
| Local qualification | [Executed results](review/qualification.json) · [Local qualification disposition](review/qualification.md) · [Precision analysis](review/precision.json) |

The complete example ZIP is a **Director review artifact**. For a qualified test, construct and mount only one assessment case, one arm and the current stage with an opaque run ID. The raw development catalogue, curator references, adjudication rubric and other arms stay outside the operator workspace. The committed examples are for development and are visible to the team. Reserve entirely separate curated scenarios for confirmation.

```sh
python3 redesign/historical/recover.py
python3 redesign/review/qualify.py
python3 redesign/review/precision.py
python3 redesign/development/build.py R02 A /tmp/garp-opaque-example-id
```

Qualification tests use local deterministic fixtures. Genuine-agent feasibility and confirmation require separate decisions. Operational isolation, real provider telemetry and blinded adjudicator agreement remain held.

Director instruction attachment SHA-256 `2dce71ea1305a530d54b6ad3d69df3dfbb2e011d1a8e159fb41147fa0469fdb0`. Historical Git baseline `a59b39cc3440fa1545dcbc2af9021d8de3fa2956`. [Submission file identities](SHA256SUMS)
