# GARP-VAL-001 · Computational and credit consumption

The enrolled workload ran serially on an arm64 macOS host with Python 3.13.3. The cap was 10 seconds per attempt with a checkpoint between trials. No third-party model, API calls or external infrastructure were used by the experimental instrument. Codex credits consumed in developing the programme and its publication materials are unavailable from the per-trial instrumentation. Experimental treatment budget did not include human review.

| Primary panel resource | A | B | C |
| --- | ---: | ---: | ---: |
| Sum of timed operator wall time | 10.879 ms | 12.004 ms | 8.980 ms |
| Median operator wall time | 87.6 μs | 99.5 μs | 96.2 μs |
| Sum of timed operator CPU | 8.701 ms | 8.654 ms | 6.937 ms |
| Released canonical payload size | 23,327 B | 15,089 B | 4,749 B |
| All released experimental outputs | 68/72 | 44/72 | 14/72 |
| Model calls / experimental tokens | 0 / 0 | 0 / 0 | 0 / 0 |

Peak process RSS was 23,150,592 bytes. It is shared process high water across sequential arms. The sealed primary panel occupies 443,101 file bytes, including allocations, raw receipts, and manifests. Timed sections exclude fixture allocation, analysis, I/O for evidence receipts, publication and agent effort. Early holds avoid staging successful files, and expensive release workloads are absent. These timings do not establish lower operational cost or quantify human burden, credible research throughput or cost per integrity failure prevented. The ablation uses the archived contexts and measures deterministic outcomes. Its computational and human costs were not instrumented separately.

[Raw receipts and checksums](evidence/PILOT-001/SHA256SUMS) · [Resource comparisons](analysis/report.md)
