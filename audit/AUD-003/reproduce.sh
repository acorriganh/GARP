#!/bin/sh
# Reproduce the independent checks and the author's two advertised final checks.
set -eu
audit=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
scratch=$(mktemp -d)
archive=$audit/custody/2026-12-03-imp-002-verification.zip
prior=$audit/../AUD-002/custody/2026-12-03-imp-001-original.zip

python3 -B "$audit/verify.py" "$archive" "$prior" > "$scratch/independent.json"
cmp "$scratch/independent.json" "$audit/verification.json"
unzip -q "$archive" -d "$scratch/input"
cd "$scratch/input"
evidence=evidence/imp-002
python3 -B - "$evidence/core-family-179.jsonl" > "$scratch/cores.txt" <<'PY'
import json
import sys

with open(sys.argv[1]) as source:
    for index, line in enumerate(source, 1):
        required = json.loads(line)["required"]
        print(f"obstruction-{index}", 179, 4, 0, len(required), *required)
PY
c++ -O3 -std=c++17 "$audit/../AUD-002/fresh.cpp" -o "$scratch/fresh"
"$scratch/fresh" < "$scratch/cores.txt" > "$scratch/fresh-results.txt"
cmp "$scratch/fresh-results.txt" "$audit/fresh-core-results.txt"
python3 -B experiments/imp-002/verify.py "$evidence" evidence/imp-001/run-002/decisions.jsonl > "$scratch/native.json"
cmp "$scratch/native.json" "$evidence/verification-final.json"
python3 -B experiments/imp-002/ratio.py > "$scratch/native-ratio.json"
cmp "$scratch/native-ratio.json" "$evidence/ratio-126.json"
printf '%s\n' "$scratch"
