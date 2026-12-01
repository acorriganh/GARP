# GARP-TOOL-001 · Local implementation toolkit

**Prototype 0.1 · 1 December 2026 · Internal consultation**

Use Python 3.11 or later on POSIX. The CLI uses the standard library and returns JSON. It can coexist with Git, existing CI, issue tracking and external object storage. Run it from a research checkout or pass `--root`. The two JSON fixtures are demonstration configuration.

```sh
python3 toolkit/garp.py --root /path/to/research init
python3 toolkit/garp.py --root /path/to/research add protocol toolkit/examples/protocol.json --id PROTO-001
python3 toolkit/garp.py --root /path/to/research add deviation toolkit/examples/deviation.json
python3 toolkit/garp.py --root /path/to/research status
python3 toolkit/garp.py schema
python3 -m unittest discover -s toolkit/tests -v
```

Generate a manifest by redirecting `garp.py --root PROJECT manifest result.json run.log` into a separate file inside the project. Verify it by passing the project-relative manifest path to `verify`. Preserve the exact manifest SHA-256 independently of its associated payload when the authority model requires it. Include zero-byte files when required. For archive verification expose the content as a project directory and verify the same relative-path manifest. The CLI reads existing files and never extracts archives.

## JSON record schemas

All listed fields are nonempty strings. Identifier characters are uppercase ASCII letters, digits, dot, underscore and hyphen, up to 80 characters. Prefixes below are conventional; sequential deviations are issued as `DEV-000001` onwards. Additive fields can carry risk, custody or institutional references. Use `revise KIND FILE --id ID` to append a full successor revision and retain predecessor history.

| Kind | Required fields | State and reference constraints |
| --- | --- | --- |
| protocol | scope, revision, status | draft, approved, withdrawn |
| authority | principal, role, scope, status, expires | active or revoked; offset-aware ISO 8601 expiry |
| attempt | protocol, authority, status | referenced protocol/authority; passed, failed, partial or refused |
| evidence | attempt, manifest, manifest_sha256, origin | exact attempt, project-relative manifest and 64 lowercase hex digits |
| deviation | scope, description, status, severity | open, investigating or closed; minor, material or critical |
| capa | deviation, action, status, verification | referenced deviation; open, verified or closed |
| change | protocol, predecessor, impact, status | referenced protocol; proposed, approved or rejected |
| qualification | scope, instrument, evidence, status | referenced evidence; qualified, held or failed |
| claim | scope, protocol, evidence, qualification, authority, instrument, text | exact references; an eligible release role is release-reviewer |
| hold | scope, status, reason | active or lifted; a scope of `*` applies project-wide |

Each event contains kind, ID, sequential revision, recorded time, prior event digest, exact referenced record digests, body and event digest. The ledger is written atomically under a POSIX advisory lock. If the record chain or a dependency is altered, verification fails or eligibility blocks as appropriate. Record review and archive integrity checks remain distinct from scientific adjudication.

## Automation boundary

`release CLAIM` evaluates local eligibility and emits reasons and exact claim record identity. Exit status 0 means the check can proceed to authorised review, 2 means held, and 1 means invalid input or tool error. `audit` checks record-chain and evidence manifest integrity and gives a count of unresolved deviations. Neither command issues an approval, publishes a claim or blocks an unrelated tool. CI may use the exit code as an executable local gate. The host administrator can rewrite the ledger, expected hashes and roles. Independent enforcement, authenticated signers, external custody and evaluation of scientific validity require separately operated mechanisms. A time supplied with `--at` is compared against current records and is not a historical snapshot. Archive inventory completeness depends on the registered expected manifest.

[Test disposition](tests/README.md)
