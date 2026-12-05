# GARP-TOOL-001-Q02 · Separate implementation review

**2 December 2026 · Shared local administration · Prototype 0.2.0**

The review checked all six entries in `FROZEN.sha256`. The manifest SHA-256 was `1147186dc22e3768e4d096e18d15e8087997f960ec18f8263f28b4ec32a7fc0b`. The historical `garp.py` and baseline tests matched the Phase II delivery. Python 3.13.3 passed all ten baseline tests and eight 0.2 qualification tests. A separately built offline installation in a temporary environment reported version 0.2.0, exposed the `garp` entry point from outside the source checkout, and returned 14 record schemas.

| Review area | Disposition |
| --- | --- |
| Eligibility and holds | The baseline rechecks revision bindings, recorded authority status and scope, qualification, successful attempt, manifest identity and current scoped or global holds. An open material or critical deviation also blocks eligibility. The result is a point-in-time local decision. Enforcement depends on the consuming workflow checking the result at the action boundary. |
| Evidence and approval | The export checks current, scoped publication-reviewer records, the approved export state and exact claim/authority bindings. It pins two manifest identities and checks every archived member against its digest. Digests demonstrate byte agreement with the local records. The registry does not authenticate the actor who made an approval, validate scientific substance or create independent trust. |
| Archive and locking | Export takes a shared ledger lock through ZIP creation, while normal ledger revisions use the exclusive lock. The temporary ZIP is flushed and linked to a new path in the same directory. The output cannot replace a pre-existing destination through that operation. This supports cooperating POSIX processes. Power-loss durability, non-cooperating file writers, other filesystems and archive extraction on other platforms remain outside the observed scope. |
| Added advisory records | Risk and resource records validate their declared fields, and dependency checks detect cycles, missing nodes and common declared ancestors. These records do not become release prerequisites. The graph CLI assesses the supplied graph file, so an auditor must bind its result to a registered identity before using it as qualification evidence. |

The evidence supports local prototype behaviour under the documented scope. Formal qualification, custody, separately administered authority and production release still require their own decisions. This review left the candidate and original evidence unchanged.

[Qualification protocol](protocol.md) · [Qualification rehearsal](report.md) · [Frozen candidate manifest](FROZEN.sha256)
