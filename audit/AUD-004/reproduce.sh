#!/bin/sh
# Requires Python with NumPy, SciPy and openpyxl, plus unzip and cmp.
set -eu
audit=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
archive=$audit/custody/2026-12-04-bio-002-original.zip
python=${PYTHON:-python3}
scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT

export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1
unzip -q "$archive" -d "$scratch/input"
"$python" -B "$audit/verify.py" "$scratch/input" "$archive" > "$scratch/independent.json"
cmp "$scratch/independent.json" "$audit/verification.json"

cd "$scratch/input"
run=evidence/yeast-residuals/bio-002-001
scripts=experiments/yeast-residuals
mkdir "$scratch/replay"
"$python" -B "$scripts/prepare.py" "$run/inputs" "$scratch/replay" > "$scratch/prepare.log"
"$python" -B "$scripts/analyze.py" "$scratch/replay" "$scratch/replay" > "$scratch/analysis.log"
"$python" -B "$scripts/transfer_intervals.py" "$scratch/replay" "$scratch/replay/transfer-intervals.json" > "$scratch/transfer.log"
for file in eligible.tsv eligibility.tsv eligibility.json residuals.tsv results.json resampling.json transfer-intervals.json; do
    cmp "$run/$file" "$scratch/replay/$file"
    printf '%s byte-identical\n' "$file"
done
