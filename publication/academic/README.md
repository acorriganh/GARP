# Corrigan-Heyes Institute academic publication package

**Internal preparation · CHI-GARP-RA-001 · Revision 0.3.** The appended Director instruction establishes the flagship study as the intended first GARP academic paper. Controlled instruction bytes are identified below. This is the manuscript architecture and template, with the Results and Conclusions sections explicitly pending. Neither historic deterministic findings nor bounded agent comparators are pooled with the prospective study.

| Material | Path |
| --- | --- |
| Common manuscript source and machine-readable edition | [Editable structured JSON](manuscript.json) · [Generated edition](../../output/publication/academic/manuscript.json) |
| Accessible, local website edition | [Academic article preview](../../output/publication/academic/index.html) |
| Print edition | [Academic paper preview](../../output/pdf/chi-garp-ra-001-methods-draft.pdf) |
| Reproducibility preparation | [Internal allowlisted archive](../../output/publication/academic/reproducibility-review.zip) |
| Permanent research register | [Machine-readable institutional register](register.json) |

The GARP mark is the official artwork from GARP-Website commit `d13df482eafb5f8cee22d8a27810ec5d433615bf`, path `src/assets/garp-seal.png`, SHA-256 `abc9cd0bdda6d42eef206262125f698df30138712cad19fa2c5e9c1cb13f5d91`. The available CHI checkout had no verified CHI seal file. The template uses the institutional wordmark in typeset text until the authorized mark is supplied. Put the approved mark in `assets/` and set `marks.institution` when available. Affiliations, authors, ORCID records, contribution statements, dates and permanent URLs stay unset until confirmed.

The Director-accepted [revision 0.1 source](revisions/0.1.json) remains available. [Revision 0.2](revisions/0.2.json) extends the scientific background and describes the feasibility cohort. Revision 0.3 adds the [uncontrolled case reconstruction and future research question](supplements/governance-burden.md).

## Reuse and review

Provide a new structured manuscript with the same fields using `--source`, assign the programme, identity, revision and references and choose new output paths. Embedded workflow figures are supplied through the section's `figures` references and the figure's `rows`. Select the exact review supplements in `review_archive`. The academic HTML is standalone and can be adapted to a protected Starlight route following the website repository's clearance procedure. The PDF uses serif typography, report numbering and restrained institutional colour. The workflow figure is prospective. Comparative graphics and tables require exact released-data identities, script provenance, denominators, comparator labels and uncertainty. Series entries must distinguish internal, institutionally published and externally peer-reviewed statuses. Do not assign a DOI, final citation or publication date until recorded.

```sh
python3 publication/academic/build.py
```

This renderer uses ReportLab for PDF generation. The review ZIP intentionally excludes reserved prompts, detailed curator answers, case binaries, private outputs and unapproved source copies. After study completion, independently review actual claims and statistical interpretation, reproduce all figures, reconcile author disclosures, approve the disclosure and reproducibility manifest and obtain Director approval for the exact release. No website hosting or public distribution has occurred.

Director instruction SHA-256 `e214fc1b884a77e0c75e8a4a8d9262a5544c9a3dc60c46c6b31855b2844a2822`.
