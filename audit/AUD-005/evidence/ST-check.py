"""Verify archived decision rules and describe the selected design."""

import csv
import json
import math
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def quantile(sorted_sample, probability):
    position = (len(sorted_sample) - 1) * probability
    left = math.floor(position)
    return sorted_sample[left] + (position - left) * (
        sorted_sample[math.ceil(position)] - sorted_sample[left]
    )


def summarize_selection(parent, observed, annotation):
    observed_set = {row["gene"] for row in observed}
    included = [row for row in parent if row["gene"] in observed_set]
    excluded = [row for row in parent if row["gene"] not in observed_set]
    counts = Counter(annotation[row["gene"]] for row in parent)
    retained = Counter(annotation[row["gene"]] for row in included)
    return {
        "included_metabolic": retained[True],
        "parent_metabolic": counts[True],
        "included_other": retained[False],
        "parent_other": counts[False],
        "median_log2_lawless_protein_included": statistics.median(
            math.log2(float(row["law_protein"])) for row in included
        ),
        "median_log2_lawless_protein_excluded": statistics.median(
            math.log2(float(row["law_protein"])) for row in excluded
        ),
    }


def summarize_blocks(observed):
    blocks = defaultdict(set)
    sizes = Counter()
    for row in observed:
        blocks[row["block"]].add(row["tile"])
        sizes[row["block"]] += 1
    return {
        "block_sizes": dict(sorted(Counter(sizes.values()).items())),
        "tiles": len({row["tile"] for row in observed}),
        "two_gene_blocks_split_across_tiles": sum(len(tiles) == 2 for tiles in blocks.values()),
    }


def main(path):
    results = json.loads((path / "results.json").read_text())
    draws = json.loads((path / "primary-bootstrap.json").read_text())
    parent = rows(path / "inputs/bio002-eligible.tsv")
    annotations = {
        row["gene"]: "small molecule metabolic process" in row["go_process"].split(";")
        for row in parent
    }
    cohorts = {key: rows(path / filename) for key, filename in
               (("A", "blank.tsv"), ("B", "christiano.tsv"), ("Martin", "martin.tsv"))}
    audit = {}
    for key, sign, target, min_size in (("A", 1, .30, 60), ("B", -1, .15, 200)):
        endpoint = results[key]
        primary = endpoint["primary"]
        cohort = cohorts[key]
        assert len(draws[key]) == primary["draws"] == 4000
        assert all(math.isfinite(value) for value in draws[key])
        assert len(cohort) == primary["n"] >= min_size
        assert all(annotations[row["gene"]] == bool(int(row["metabolic"])) for row in cohort)
        assert sign * target == endpoint["target"]
        interval = [quantile(sorted(draws[key]), alpha) for alpha in (.0125, .9875)]
        assert all(abs(a - b) < 1e-14 for a, b in zip(interval, primary["interval"]))
        supporting = {}
        if key == "A":
            annotated = sum(int(row["metabolic"]) for row in cohort)
            assert annotated == primary["annotated_n"]
            assert min(annotated, len(cohort) - annotated) >= 30
        else:
            for name in ("christiano_yu", "martin_lawless"):
                check = endpoint["sensitivity"][name]
                supporting[name] = check["n"] >= 200 and check["estimate"] < 0
        assert min(sign * value for value in interval) > 0
        assert sign * primary["estimate"] >= target
        assert all(supporting.values())
        audit[key] = {
            "interval": interval,
            "primary_gate_passed": True,
            "near_zero_draws_at_or_inside_target": sum(sign * value <= target for value in draws[key]),
            "supporting_direction_gates": supporting,
            "selection": summarize_selection(parent, cohort, annotations),
            "blocks": summarize_blocks(cohort),
        }
    audit["Martin_selection"] = summarize_selection(parent, cohorts["Martin"], annotations)
    audit["A_B_gene_overlap"] = len(
        {row["gene"] for row in cohorts["A"]} & {row["gene"] for row in cohorts["B"]}
    )
    audit["B_strict_slope_cv_retained"] = sum(
        bool(row["slope_cv"]) and float(row["slope_cv"]) <= .10 for row in cohorts["B"]
    )
    print(json.dumps(audit, indent=2))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
