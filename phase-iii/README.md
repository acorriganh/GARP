# GARP Phase III validation package

Start with the [Director report](report.md) and [interactive dashboard](dashboard.html). The frozen protocols, internal receipts and exact origination data remain in this repository under the programme’s publication hold. Use the reviewed aggregate handoff for site integration. Earlier revisions, evidence and deviations retain their identities.

## Verify and regenerate from retained evidence

From the GARP root with Python 3.11+ on POSIX:

```sh
python3 phase-iii/p05/replay.py replay phase-iii/p05/evidence --out /tmp/garp-p05-01.json
python3 phase-iii/p05/replay.py replay phase-iii/p05/continuation-evidence --out /tmp/garp-p05-02.json
python3 phase-iii/p05/verify.py phase-iii/p05/evidence /tmp/garp-p05-01.json
python3 phase-iii/p05/verify.py phase-iii/p05/continuation-evidence /tmp/garp-p05-02.json
python3 phase-iii/p05/combine.py /tmp/garp-p05-01.json /tmp/garp-p05-02.json /tmp/garp-p05-combined.json
cmp /tmp/garp-p05-combined.json phase-iii/p05/analysis.json
python3 phase-iii/p06/verify.py
python3 -m unittest discover -s toolkit/tests
PYTHONPATH=toolkit python3 -m unittest discover -s toolkit/qualification
```

The P05 replay reconstructs the original filesystem decision clocks in temporary copies, verifies committed decision bytes, and never starts another AI session. A fresh agent study requires newly enrolled units. The P06 unchanged fixture outcome and manifest can be checked without rerunning native instruments. Native integration with the installed Toolkit can rerun in a fresh directory using the exact Phase II GENESIS and RECURSION Git pins and existing numerical libraries.

```sh
python3 phase-iii/p05/report.py
python3 phase-iii/publication/build.py
node phase-iii/publication/check-dashboard.mjs phase-iii/dashboard.html
python3 phase-iii/assemble_report.py
```

The publication build creates a local allowlisted consultation bundle. No internet, changes to the website engineering checkout or preview deployment are needed. [Product interfaces](products.md) · [Scientific context](context.md) · [Independence disposition](independence.md) · [Deviation register](deviations.md)
