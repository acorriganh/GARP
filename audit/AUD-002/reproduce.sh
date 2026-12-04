#!/bin/sh
# Run from any directory. All generated evidence is written to a fresh temp directory.
set -eu
audit=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
scratch=$(mktemp -d)
archive=$audit/custody/2026-12-03-imp-001-original.zip
founding=$audit/../AUD-001/verification.json

python3 -B "$audit/verify.py" "$archive" "$founding" > "$scratch/verification.json"
python3 -B "$audit/verify.py" "$archive" "$founding" --fresh-schedule > "$scratch/fresh-schedule.txt"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic "$audit/fresh.cpp" -o "$scratch/fresh"
"$scratch/fresh" < "$scratch/fresh-schedule.txt" > "$scratch/fresh-results.txt"

unzip -q "$archive" -d "$scratch/input"
cd "$scratch/input"
clang++ -O3 -std=c++17 -Wall -Wextra -pedantic experiments/imp-001/coverage.cpp -o "$scratch/coverage"
baseline=evidence/sidon-gaps/pilot-001/results.jsonl
python3 -B experiments/imp-001/run.py "$scratch/coverage" "$baseline" "$scratch/run-001" > "$scratch/run-001-resources.json"
python3 -B experiments/imp-001/run.py "$scratch/coverage" "$baseline" "$scratch/run-002" --optimum-179-only > "$scratch/run-002-resources.json"
for run in run-001 run-002; do
    python3 -B experiments/imp-001/verify.py "$scratch/$run" > "$scratch/$run-verify.json"
done
python3 -B experiments/imp-001/summary.py "$scratch/run-001/decisions.jsonl" "$scratch/run-002/decisions.jsonl" > "$scratch/findings.json"
python3 -B experiments/imp-001/structure.py > "$scratch/structure.json"
python3 -B "$audit/check-replays.py" "$archive" "$scratch" "$scratch/fresh-schedule.txt" "$scratch/fresh-results.txt" > "$scratch/replay.json"
cmp "$scratch/verification.json" "$audit/verification.json"
cmp "$scratch/fresh-results.txt" "$audit/fresh-results.txt"
printf '%s\n' "$scratch"
