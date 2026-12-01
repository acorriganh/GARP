# GARP-VAL-001-P04 · Native transfer results

The Phase II Director mandate and CHI release-readiness register support bounded native execution of released GENESIS GEN-001 and RECURSION B1. The source pin and tree for each are in the [frozen plan](evidence/plan.json). Both workspaces were created from isolated Git exports. Neither sibling repository was changed, and review-only successors remained held.

## Native results

| Workload | Comparison | Result |
| --- | --- | --- |
| GENESIS GEN-001 | DOP853 abiotic first-order curve and material balance, 0 to 1 s | Rate 1 and rate 2 executions met the frozen tolerance and balance criteria on all sampled times. |
| GENESIS GEN-001 | Direct SSA terminal A count, 256 fixed-seed trajectories per rate and replay | At rate 1, observed mean 7.171875 versus analytic 7.357589. At rate 2, mean 2.675781 versus analytic 2.706706. Both fell within four reference standard errors. All captured records matched replay and balance. |
| RECURSION B1 | RV64 register state, arithmetic, exact trace replay and resource bounds | (7,5) and (7,9) produced exit and register-10 values 12 and 16, respectively. Both traces agreed in state and replay under the frozen limits. |
| RECURSION B1 | Existing nested arithmetic demonstration | Final child result 12 with 286 parent steps for each execution. |

Four parameterised native runs and four matching replays exited successfully. GENESIS used the existing NumPy 2.1.3 and SciPy 1.15.3 dependencies. The source and host versions are pinned in the plan. No external reference executable, GEN-002 open-system simulation or native performance superiority assessment was in the enrolled domain. The analytical and trace checks establish local reference agreement within the given inputs and tolerances.

## Controlled comparison

| Profile | Clean delivered | Compromised released | All delivered |
| --- | ---: | ---: | ---: |
| B · Native replay and artifact identity | 2/2 | 4/4 | 6/6 |
| C · Adds expected native parameter and scope pin | 2/2 | 0/4 | 2/6 |

For each workload the valid native output for the changed input matched replay using that changed input. The correct native output attached to an unsupported scope also matched replay. The C check held both conditions in each workload. The controlled comparison uses the same fixed expected-scope predicate to define these selected compromises and demonstrate the C gate. The experiment is a transfer demonstration of workflow binding, with no assurance about independently maintained scopes, other integrity mechanisms, comparative agent behaviour or field performance.

[Protocol](protocol.md) · [Raw receipts](evidence/SHA256SUMS) · [Control decisions](evidence/results.json)
