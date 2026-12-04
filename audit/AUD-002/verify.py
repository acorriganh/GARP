"""Audit IMP-001 schedules, witnesses, proof trees and structural records."""
import argparse
from collections import Counter
from functools import cache
from gzip import decompress
from itertools import combinations, combinations_with_replacement, product
import json
from math import gcd, isqrt
from pathlib import Path
from zipfile import ZipFile

ROOT = "evidence/imp-001/"
THRESHOLDS = {
    ("g", 3): {72: True, 82: True, 83: False, 96: False, 128: False, 256: False},
    ("h", 4): {96: True, 125: True, 126: False, 128: False, 256: False},
    ("h", 5): {178: True, 179: False, 256: False},
    ("h", 6): {256: True},
    ("g", 4): {128: True, 176: True, 179: True, 192: True, 200: True},
    ("g", 5): {256: True},
}
SINGLE = {(35, 3): {2, 3, 7, 13, 17}, (126, 4): {3, 5, 29, 31},
          (179, 5): {2, 3, 5, 29, 31, 59, 61}}
CORES = {35: [2, 3, 7, 13, 17], 126: [3, 5, 11, 13, 17, 19, 29, 31, 47, 59, 61],
         179: [2, 3, 5, 11, 17, 23, 29, 31, 37, 43, 53, 59, 61, 71, 73, 79, 89]}
PAIR_MINIMA = {(2, 31), (3, 31), (5, 31)}


def require(condition, detail):
    if not condition:
        raise ValueError(detail)


@cache
def primes(n):
    flags = [False, False] + [True] * (n - 1)
    for p in range(2, isqrt(n) + 1):
        if flags[p]:
            for multiple in range(p * p, n + 1, p):
                flags[multiple] = False
    return tuple(i for i, prime in enumerate(flags) if prime)


def gap(n, values):
    return max(b - a for a, b in zip([1, *values], [*values, n]))


@cache
def ratio_table(n):
    # Each ratio above one is represented by its reduced numerator and denominator.
    # An equal ratio for different pairs is equivalent to an equal cross product.
    table = [[0] * (n + 1) for _ in range(n + 1)]
    for a, b in combinations(range(1, n + 1), 2):
        divisor = gcd(a, b)
        table[a][b] = table[b][a] = (b // divisor) * (n + 1) + a // divisor
    return table


def ratio_injective(values, table):
    keys = [table[a][b] for a, b in combinations(values, 2)]
    return len(keys) == len(set(keys))


def witness_check(n, bound, required, values):
    require(values and values == sorted(set(values)), "witness order or multiplicity")
    require(all(type(x) is int and 1 <= x <= n for x in values), "witness domain")
    require(set(required) <= set(values) and gap(n, values) <= bound, "witness constraints")
    require(ratio_injective(values, ratio_table(n)), "witness ratio collision")


def verify_tree(n, width, required, raw):
    table = ratio_table(n)
    ratios = {table[a][b] for a, b in combinations(required, 2)}
    require(len(ratios) == len(required) * (len(required) - 1) // 2, "root collision")
    starts = list(map(int, raw.splitlines()))
    cursor = 0

    def close(selected, selected_mask, excluded, used):
        nonlocal cursor
        require(cursor < len(starts), "missing child")
        i = starts[cursor]
        cursor += 1
        require(2 <= i <= n - width, "window outside interior")
        window = ((1 << width) - 1) << i
        require(not selected_mask & window, "window already hit")
        # Children partition solutions by their least selectable member of this window.
        for x in range(i, i + width):
            bit = 1 << x
            if excluded & bit:
                continue
            row = table[x]
            added = {row[y] for y in selected}
            # Repeated new ratios can arise from x^2 = a*b.
            if len(added) == len(selected) and not added.intersection(used):
                close((*selected, x), selected_mask | bit, excluded, used | added)
                excluded |= bit

    close(tuple(required), sum(1 << x for x in required), 0, ratios)
    require(cursor == len(starts), "surplus proof nodes")
    return cursor


def schedules(founding):
    first = {}
    for n, g_value, h_value in founding:
        for mode, value, mandatory in (("g", g_value, ()), ("h", h_value, primes(n))):
            first[f"pilot-{n:03}-{mode}-upper"] = n, value, mandatory, True
            if value:
                first[f"pilot-{n:03}-{mode}-lower"] = n, value - 1, mandatory, False
    for (mode, d), checks in THRESHOLDS.items():
        for n, feasible in checks.items():
            first[f"threshold-{n:03}-{mode}-{d}"] = n, d, primes(n) if mode == "h" else (), feasible
    for (n, d), successful in SINGLE.items():
        for p in primes(n):
            first[f"omit-{n:03}-{p:03}"] = n, d, tuple(q for q in primes(n) if q != p), p in successful
        first[f"core-{n:03}"] = n, d, tuple(CORES[n]), False

    second = {}
    p179 = primes(179)
    for count in range(3):
        for omitted in combinations(p179, count):
            case = "-".join(map(str, omitted)) or "none"
            second[f"optimum-179-omit-{case}"] = 179, 4, tuple(p for p in p179 if p not in omitted), omitted in PAIR_MINIMA
    return first, second


def check_run(archive, tag, schedule):
    directory = ROOT + tag + "/"
    rows = [json.loads(line) for line in archive.read(directory + "decisions.jsonl").splitlines()]
    names = [row["id"] for row in rows]
    require(len(set(names)) == len(names) and set(names) == schedule.keys(), (tag, "coverage of schedule"))
    proof_files = set()
    totals = Counter()
    witnesses = {}
    for row in rows:
        key = row["id"]
        n, width, required, positive = schedule[key]
        require((row["n"], row["gap"], tuple(row["required"])) == (n, width, required), (tag, key))
        require(row["status"] == ("feasible" if positive else "infeasible"), (tag, key, "status"))
        nodes = 0
        if positive:
            require("certificate" not in row, (key, "unexpected certificate"))
            witness_check(n, width, required, row["witness"])
            witnesses[key] = row["witness"]
            totals["feasible"] += 1
        elif width == 0:
            require(n > 1 and not row["witness"] and row["nodes"] == 0 and "certificate" not in row, key)
            totals["zero_gap_exclusions"] += 1
        else:
            require(not row["witness"] and row["certificate"] == f"certificates/{key}.txt.gz", key)
            path = directory + row["certificate"]
            nodes = verify_tree(n, width, required, decompress(archive.read(path)))
            require(nodes == row["nodes"], (key, "node count"))
            proof_files.add(path)
        totals["negative_tree_nodes"] += nodes
        totals["decisions"] += 1
    require(proof_files == {p for p in archive.namelist() if p.startswith(directory + "certificates/")}, tag)
    totals["proof_files"] = len(proof_files)
    totals["infeasible"] = totals["decisions"] - totals["feasible"]
    previous = json.loads(archive.read(directory + "verification.json"))
    require(previous["decisions"] == {"feasible": totals["feasible"], "infeasible": totals["infeasible"], "timeout": 0}
            and previous["independently_replayed_certificate_nodes"] == totals["negative_tree_nodes"], tag)
    return dict(totals), witnesses


def collision_record(pairs, selected):
    (a, b), (c, d) = pairs
    require({a, b, c, d} <= selected and sorted((a, b)) != sorted((c, d)) and a*b == c*d, pairs)


def check_structure(record):
    proof = record["gap_three_proof"]
    windows = [[8, 9, 10], [14, 15, 16], [20, 21, 22], [26, 27, 28], [32, 33, 34]]
    p35 = set(primes(35))
    require(proof["windows"] == windows, windows)
    cliques = {int(k): set(v) for k, v in proof["common_multiplier_cliques"].items()}
    require(cliques == {2: {10, 14, 22, 26, 34}, 3: {9, 15, 21, 33}, 4: {8, 20, 28},
                        5: {10, 15}, 7: {14, 21}, 11: {22, 33}}, "manuscript cliques")
    for k, values in cliques.items():
        for a, b in combinations(values, 2):
            require(a % k == b % k == 0 and a // k in p35 and b // k in p35, (k, a, b))
            collision_record([(a, b // k), (b, a // k)], p35 | {a, b})
    squares = [(8, 32, 2), (9, 27, 3), (10, 20, 5), (14, 28, 7)]
    require(proof["square_conflicts"] == [[a, b] for a, b, _ in squares], squares)
    for a, b, p in squares:
        collision_record([(a, a), (p, b)], p35 | {a, b})
    survivors = []
    for row in product(*windows):
        selected = set(row)
        if any(len(selected & clique) > 1 for clique in cliques.values()):
            continue
        if any({a, b} <= selected for a, b, _ in squares):
            continue
        survivors.append(list(row))
    printed = [((8, 34), (16, 17)), ((13, 32), (16, 26)), ((11, 32), (16, 22)),
               ((5, 32), (10, 16)), ((5, 32), (10, 16))]
    published_rows = [[8, 16, 21, 27, 34], [9, 16, 20, 26, 32], [9, 16, 22, 28, 32],
                      [10, 16, 21, 27, 32], [10, 16, 21, 28, 32]]
    require(survivors == published_rows == [r["representatives"] for r in proof["survivors_after_pair_checks"]],
            survivors)
    for row, manuscript_pairs, archive_case in zip(survivors, printed, proof["survivors_after_pair_checks"]):
        selected = p35 | set(row)
        collision_record(manuscript_pairs, selected)
        collision_record(archive_case["equal_product_pairs"], selected)
    deletions = proof["window_deletion_controls"]
    require([r["omitted_window"] for r in deletions] == windows, "deletion schedule")
    for i, row in enumerate(deletions):
        chosen = row["representatives"]
        require(len(chosen) == 4 and all(x in w for x, w in zip(chosen, windows[:i] + windows[i+1:])), row)
        require(ratio_injective(p35 | set(chosen), ratio_table(35)), row)
    witness_check(35, 4, p35, sorted(p35 | {26}))

    controls = record["relaxation_controls"]
    require({(r["n"],r["bound"],r["relaxation"]) for r in controls}
            == {(n,d,mode) for n,d in SINGLE for mode in ("multiplier","pair")} and len(controls)==6, controls)
    for row in controls:
        n, width, mode, fillers = (row[k] for k in ("n","bound","relaxation","added_numbers"))
        mandatory = set(primes(n))
        selected = mandatory | set(fillers)
        require(len(set(fillers)) == len(fillers) and all(2 <= x <= n and x not in mandatory for x in fillers), row)
        require(gap(n, sorted(selected)) <= width, row)
        for a, b in combinations(fillers, 2):
            common = gcd(a, b)
            require(not (common > 1 and a // common in mandatory and b // common in mandatory), row)
        if mode == "pair":
            # Use explicit conflict supports, independent of which collision the authors printed.
            seen = {}
            for a,b in combinations_with_replacement(sorted(selected), 2):
                previous = seen.setdefault(a*b, [])
                require(all(len({a,b,c,d} - mandatory) > 2 for c,d in previous), row)
                previous.append((a,b))
        collision_record(row["undetected_equal_product_pairs"], selected)
    possible_125 = [[x for x in window if any(x % p == 0 for p in primes(125) if p*p > 125)]
                    for window in (range(25,29),range(32,36))]
    require(possible_125 == [[26],[34]], possible_125)
    collision_record([(26,17),(34,13)], {26,34,13,17})
    return {"short_proof_transversals": 243, "survivors": survivors, "window_deletion_witnesses": 5,
            "relaxation_counterexamples": 6, "large_factor_choices_at_125": possible_125}


def read_foundation(archive, previous):
    rows = [json.loads(line) for line in archive.read("evidence/sidon-gaps/pilot-001/results.jsonl").splitlines()]
    observed = [[r["n"],r["unrestricted"]["minimum_gap"],r["all_primes_required"]["minimum_gap"]] for r in rows]
    require(observed == previous["optima_n_g_h"], "founding comparison")
    return observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    parser.add_argument("founding_audit_output", type=Path)
    parser.add_argument("--fresh-schedule", action="store_true", help="emit cases for fresh.cpp")
    args = parser.parse_args()
    with ZipFile(args.archive) as archive:
        founding = read_foundation(archive, json.loads(args.founding_audit_output.read_text()))
        first, second = schedules(founding)
        if args.fresh_schedule:
            chosen = {k:v for k,v in first.items() if k.startswith("core-035") or k in {
                "threshold-082-g-3","threshold-083-g-3","threshold-125-h-4","threshold-126-h-4",
                "threshold-178-h-5","threshold-179-h-5","threshold-200-g-4","threshold-256-h-6",
            }}
            for key, (n,d,required,yes) in (chosen | second).items():
                print(key,n,d,int(yes),len(required),*required)
            return
        count1, ground_witnesses = check_run(archive, "run-001", first)
        count2, omission_witnesses = check_run(archive, "run-002", second)
        structure = check_structure(json.loads(archive.read(ROOT+"run-001/structure.json")))
        omission_keys = {k:sorted(set(primes(179))-set(w)) for k,w in omission_witnesses.items()}
        require({tuple(p) for p in omission_keys.values()} == PAIR_MINIMA, omission_keys)
        probe_counts = {}
        for tag in ("probe","right","middle"):
            probe = json.loads(archive.read(f"{ROOT}run-001/g4-at-256-{tag}.json"))
            require(probe["status"] == "timeout" and not probe["witness"] and probe["nodes"] > 0, probe)
            probe_counts[tag] = probe["nodes"]
        # Reconstruct the interval table from the independently checked lower and upper anchors.
        bounds = [[1,1,[0,0],[0,0]], [2,6,[1,1],[1,1]], [7,22,[2,2],[2,2]],
                  [23,34,[3,3],[3,3]], [35,82,[3,3],[4,4]], [83,125,[4,4],[4,4]],
                  [126,178,[4,4],[5,5]], [179,200,[4,4],[6,6]], [201,256,[4,5],[6,6]]]
        findings = json.loads(archive.read("research/imp-001/findings.json"))
        require([[r["from"],r["through"],r["g"],r["h"]] for r in findings["gap_ranges"]] == bounds, "range summary")
        require(findings["single_prime_relaxations"] ==
                [{"n":n,"gap":d,"sufficient_single_omissions":sorted(s)} for (n,d),s in SINGLE.items()], "single summary")
        require(findings["gap_four_at_179"] == {"minimum_number_of_omissions":2,
                "minimizing_omission_sets":sorted(map(list,PAIR_MINIMA)),"prime_subsets_checked":len(second)}, "pair summary")
    print(json.dumps({"run_001":count1,"run_002":count2,"prime_count_at_179":len(primes(179)),
                      "founding_rows_reconciled":len(founding),"ranges_n_g_h":bounds,
                      "optimal_omissions_at_179":omission_keys,"omission_witnesses":omission_witnesses,
                      "boundary_witness_sizes":{k:len(v) for k,v in ground_witnesses.items() if k.startswith("threshold-")},
                      "structure":structure,"capped_256_probes":probe_counts},indent=2))


if __name__ == "__main__":
    main()
