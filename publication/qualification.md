# Qualification tools and pilot replay

The download contains the Python sources, the primary pilot protocol, allocation and synthetic trial receipts. The validation instrument exercises exact integer analytical workloads. The report and dashboard describe the verified coverage and experimental limits. The tools use Python 3.13 and the standard library. The runner requires a POSIX host. Fresh freezes also use Git to record source provenance.

[Download pilot evidence and tools](downloads/garp-val-001-pilot.zip)

## Check the sealed evidence

From the extracted pilot package, check the per-file SHA-256 commitments.

```sh
cd validation/evidence/PILOT-001
shasum -a 256 -c SHA256SUMS
cd ../../..
```

These commitments support fixity checks relative to a retained copy of the manifest. They do not authenticate the manifest's administrator or validate the truth of an experimental record by themselves.

## Reproduce the analysis

From the extracted package root, run the analyzer directly over the retained primary receipts.

```sh
python3 validation/analyze.py validation/evidence/PILOT-001 \
  --ablation validation/evidence/ABLATION-001/result.json --output analysis-reproduced
python3 validation/verify.py validation/evidence/PILOT-001 --analysis analysis-reproduced/analysis.json
```

Recompute the sealed supplemental outcomes from the retained Group C cases.

```sh
python3 validation/ablation.py run validation/evidence/PILOT-001 validation/evidence/ABLATION-001
```

From a Git checkout of the exact source, create a new run identity for a fresh local execution.

```sh
python3 validation/instrument/run.py freeze validation/evidence/LOCAL-REPLAY
python3 validation/instrument/run.py run validation/evidence/LOCAL-REPLAY
python3 validation/analyze.py validation/evidence/LOCAL-REPLAY --output analysis-replay
```

Timing, memory and run identities may vary. Compare the deterministic outcomes and document any environmental or source difference before interpreting a mismatch. A repeat on the shared environment provides local execution evidence. Administrative independence and independent scientific replication require separate evidence.

[Protocol](../validation/protocol.md) · [Results and qualification status](../validation/analysis/report.md) · [Known limitations](limitations.md)
