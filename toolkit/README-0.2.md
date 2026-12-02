# GARP Toolkit 0.2.0

Prototype 0.2 installs an offline, standard Python console entry point. It reuses the 0.1 ledger and keeps the [0.1 source and documentation](README.md) as the historical baseline. Use a recent Python 3.11+ POSIX environment. Record any toolkit or trust changes in the consuming research project.

```sh
python -m pip install ./toolkit
garp --root /path/to/project init
garp schema
garp --root /path/to/project report
garp --root /path/to/project graph dependency-graph.json
```

All original 0.1 commands remain available. Existing 0.1 projects can be read by 0.2. Once new record types are appended, read those ledgers with 0.2 or a later compatible implementation. Store each JSON body supplied to `add` under the controlled project records. Normalise decimal resource values as strings where required by the ledger schema.

| Added record | Required fields | Scope |
| --- | --- | --- |
| risk | protocol, tier, rationale | T1–T4 classification tied to the exact protocol revision |
| resource | attempt, metric, value, unit, basis | finite nonnegative decimal with measured, proxy or allocated basis |
| dependency | claim, graph, graph_sha256 | exact graph artifact and claim identity; lineage report is advisory |
| export | claim, authority, manifest, manifest_sha256, status | exact allowlist, active local publication-reviewer role, locally eligible claim and approved record |

A graph is a JSON object with `nodes`, a map from ID to `depends_on` and Boolean `critical`, `outputs`, a list of IDs, and `complete`, a Boolean declaration. The command reports shared named dependencies, rejects malformed references and cycles, and cannot discover undisclosed origins. Treat lack of reported overlap as a statement about supplied relations.

`garp export EXPORT_ID /path/to/project/review.zip` writes a local allowlisted review archive. Scoped current publication-reviewer authority, eligible claims, absence of active holds and exact file identities determine eligibility. The output must be a new .zip file contained within the project. Archive names use canonical portable relative paths. The local ledger lock keeps decisions and evidence registration consistent during archive creation. It includes a review receipt. The CLI has no network or publication workflow. Public release and authority require human and institutional approval. A project administrator can still change its own ledger and trust configuration.

[Exact qualification protocol](qualification/protocol.md) · [Executed test and native integration evidence](qualification/report.md)
