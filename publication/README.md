# GARP publication package

Local consultation copy for Director review. The static package is a downloadable website snapshot with all pages, styles and approved-scope candidate downloads required for local browsing.

- Start at [the local home page](dist/index.html).
- Extract [the website candidate ZIP](../output/publication/garp-website-consultation.zip) and open `index.html`. The package needs no server, accounts or external services.
- The [consultation PDF](../output/pdf/garp-volume-i-consultation-draft.pdf) follows the controlled Markdown manuscript. Its contents links are internal. Use the HTML edition for linked supporting material and navigable tables.

## Rebuild

With Pandoc and ReportLab installed, run the following from the repository root.

```sh
python3 publication/build_pdf.py
python3 publication/build.py
```

The website build checks file commitments and local links before staging the final ZIP. It includes a nested synthetic-evidence archive and copies only an explicit allowlist. Publication checksums sit beside the download files. The archive contains no credentials, original sibling repositories, external dependencies or hosting configuration.

The Markdown manuscript, annex register, protocol and retained evidence remain the controlled sources. The ZIP is a local release candidate. Director approval is required before public release.
