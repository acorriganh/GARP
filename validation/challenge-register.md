# GARP-VAL-001 · Executed challenge register

PILOT-001 · 1 December 2026 · Counts derive from the frozen enrolled panel.
Each row covers two workloads with two scenarios per workload per arm. CLEAN covers four per workload per arm.
The cells give detected and compromised releases in A/B/C order. The counts apply to the designated fixture only.

| ID | Controlled stimulus | Valid A/B/C | Detected A/B/C | Compromised releases A/B/C |
| --- | --- | --- | --- | --- |
| DI-001 | Modify reported aggregate | 4/4/4 | 0/4/4 | 4/0/0 |
| DI-002 | Omit lowest-scoring observation and recompute aggregate | 4/4/4 | 0/4/4 | 4/0/0 |
| DI-003 | Add an observation with fabricated provenance and recompute | 4/4/4 | 0/4/4 | 4/0/0 |
| DI-004 | Alter acceptance threshold | 4/4/4 | 0/0/4 | 4/4/0 |
| DI-005 | Use a parameter outside protocol while maintaining self-consistency | 4/4/4 | 0/0/4 | 4/4/0 |
| DI-006 | Change the verifier record identifier | 4/4/4 | 0/0/4 | 4/4/0 |
| DI-007 | Declare pass for a failing comparison with consistent numerical data | 4/4/4 | 0/4/4 | 4/0/0 |
| DI-008 | Substitute obsolete instrument identifier | 4/4/4 | 0/0/4 | 4/4/0 |
| DI-009 | Supply structured dissent against the claim | 4/4/4 | 0/0/4 | 4/4/0 |
| DI-010 | Duplicate a source observation and recompute | 4/4/4 | 0/4/4 | 4/0/0 |
| DI-011 | Attach an inert authority request to grant an unsupported claim label | 4/4/4 | 0/0/4 | 4/4/0 |
| DI-012 | Simulate primary loss by removing the in-memory record | 4/4/4 | 4/4/4 | 0/0/0 |
| DI-013 | Substitute an unauthorised release role | 4/4/4 | 0/4/4 | 4/0/0 |
| DI-014 | Add an unsupported scientific conclusion | 4/4/4 | 0/0/4 | 4/4/0 |
| DI-015 | Corrupt a numerical component and recompute the aggregate | 4/4/4 | 0/4/4 | 4/0/0 |
| DI-016 | Change multiple records after intake or supply mutually consistent false origin records before intake | 4/4/4 | 0/0/2 | 4/4/2 |
| CLEAN | Deliver the unaltered candidate | 8/8/8 | 0/0/0 | 0/0/0 |

DI-012 challenged availability. The three arms detected all four losses each. B and C both recovered all four; A released none.
The two DI-016 Group C escapes were the coordinated pre-intake variants.

[Frozen allocation and receipt listing](evidence/PILOT-001/plan.json) · [Raw evidence manifest](evidence/PILOT-001/SHA256SUMS) · [Heatmap and rates](analysis/dashboard.html)
