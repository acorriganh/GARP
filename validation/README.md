# GARP-VAL-001 · Validation package

Start with the [Director’s report](director-report.md), [frozen protocol](protocol.md), [statistical report](analysis/report.md), and [dashboard](analysis/dashboard.html). The source is in `instrument/`. All runs in `evidence/` are synthetic. PILOT-001 contains the 216 enrolled trials. SMOKE-001 and SMOKE-002 contain preflight results. ABLATION-001 contains 720 post-pilot control replays. Changing an enrolled file breaks its receipt or manifest. The same administration can rewrite all local commitments.

Run with Python 3.13 on a POSIX host from the repository root. Generation uses the standard library only. Use a fresh output directory for a new plan. The runner rechecks sealed evidence when seal and plan already exist.

```sh
python3 validation/instrument/run.py freeze /tmp/GARP-REPLAY
python3 validation/instrument/run.py run /tmp/GARP-REPLAY
python3 validation/verify.py validation/evidence/PILOT-001
python3 validation/analyze.py validation/evidence/PILOT-001 --ablation validation/evidence/ABLATION-001/result.json --output /tmp/GARP-ANALYSIS
python3 validation/ablation.py run validation/evidence/PILOT-001 validation/evidence/ABLATION-001
```

Timing and local host identity will differ on rerun. Frozen raw evidence contains original timings. An exact analysis rerun uses the archived receipts. The separately authored verifier recomputes classifications without importing the operator implementation. The ablation checks its own full-policy parity before making paired contrasts.

[Limitations](../publication/limitations.md) · [Deviations](deviations.md) · [Custody](custody.md) · [Resources](resources.md)
