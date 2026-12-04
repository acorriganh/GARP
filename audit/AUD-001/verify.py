"""Recompute AUD-001 scientific evidence from the immutable submission ZIP."""

import argparse
from collections import Counter, defaultdict
from functools import cache
from fractions import Fraction
from itertools import combinations, combinations_with_replacement, product
import json
from pathlib import Path
from zipfile import ZipFile


def require(condition, context):
    if not condition:
        raise ValueError(context)


@cache
def primes(n):
    sieve = set(range(2, n + 1))
    for p in range(2, n + 1):
        if p in sieve:
            sieve.difference_update(range(p * p, n + 1, p))
    return frozenset(sieve)


def gap(n, values):
    augmented = [1, *values, n]
    return max(b - a for a, b in zip(augmented, augmented[1:]))


def sidon(values):
    products = [a * b for a, b in combinations_with_replacement(values, 2)]
    return len(products) == len(set(products))


@cache
def collision_clauses(n):
    by_product = defaultdict(list)
    for a, b in combinations_with_replacement(range(1, n + 1), 2):
        by_product[a * b].append((a, b))
    forbidden = {
        tuple(sorted(set(left + right)))
        for pairs in by_product.values()
        for left, right in combinations(pairs, 2)
    }
    return tuple(tuple(-x for x in edge) for edge in sorted(forbidden))


def assign(clauses, literal):
    return tuple(tuple(x for x in c if x != -literal) for c in clauses if literal not in c)


def satisfiable(clauses):
    # Unit clauses force assignments. Otherwise explore both values of a variable.
    while clauses:
        shortest = min(clauses, key=len)
        if not shortest:
            return False
        literal = shortest[0]
        if len(shortest) > 1:
            return satisfiable(assign(clauses, literal)) or satisfiable(assign(clauses, -literal))
        clauses = assign(clauses, literal)
    return True


@cache
def feasible(n, d, required):
    if d == 0:
        return n == 1
    # Always require a nonempty set. Every d consecutive interior sites must be hit.
    cover = tuple(tuple(range(i, i + d)) for i in range(2, n - d + 1))
    units = tuple((p,) for p in sorted(primes(n))) if required else ()
    return satisfiable((*units, *cover, tuple(range(1, n + 1)), *collision_clauses(n)))


def verify_witness(values, n, bound, required):
    require(values and values == sorted(set(values)), (n, bound, values))
    require(all(type(x) is int and 1 <= x <= n for x in values), (n, values))
    require(not required or primes(n).issubset(values), (n, "missing mandatory prime"))
    require(sidon(values) and gap(n, values) <= bound, (n, bound, values))


def verify_rows(rows):
    require([row["n"] for row in rows] == list(range(1, 61)), "Incorrect sweep domain")
    attempts = Counter()
    baselines_beaten = 0
    optima = []
    successful_witness_checks = 0
    for row in rows:
        n = row["n"]
        baseline = sorted({1} | primes(n))
        require(sidon(baseline) and gap(n, baseline) == row["primes_plus_one_gap"], n)
        best = []
        for field, required in (("unrestricted", False), ("all_primes_required", True)):
            entry = row[field]
            optimum = entry["minimum_gap"]
            verify_witness(entry["witness"], n, optimum, required)
            require(gap(n, entry["witness"]) == optimum, (n, field, "witness gap"))
            require(feasible(n, optimum, required), (n, field, optimum))
            # Gap feasibility is monotone in the supplied bound.
            require(optimum == 0 or not feasible(n, optimum - 1, required), (n, field, "optimum"))
            best.append(optimum)
            for attempt in entry["attempts"]:
                bound, witness = attempt["bound"], attempt["witness"]
                require(feasible(n, bound, required) == (witness is not None), (n, field, bound))
                if witness is not None:
                    verify_witness(witness, n, bound, required)
                    successful_witness_checks += 1
                attempts["positive" if witness is not None else "negative"] += 1
        optima.append([n, *best])
        baselines_beaten += best[0] < row["primes_plus_one_gap"]
    return optima, dict(attempts), successful_witness_checks, baselines_beaten


def check_small(n_max, optima):
    # Direct subset control uses the endpoint-distance objective without Boolean clauses.
    subsets = 0
    for n in range(1, n_max + 1):
        best = [n, n]
        for size in range(1, n + 1):
            for values in combinations(range(1, n + 1), size):
                subsets += 1
                if sidon(values):
                    distance = gap(n, values)
                    best[0] = min(best[0], distance)
                    if primes(n).issubset(values):
                        best[1] = min(best[1], distance)
        require(best == optima[n - 1][1:], (n, best))
    return subsets


def check_thresholds(record):
    first = record["unrestricted_threshold"]
    require((first["n"], first["bound"]) == (23, 2), first)
    # Binary strings on 21 interior sites with no adjacent omissions.
    older, newer = 1, 2
    for _ in range(2, 22):
        older, newer = newer, older + newer
    count = 4 * newer  # Independent choices at 1 and 23.
    require(count == first["subsets_with_gap_at_most_bound"], first)
    require(not feasible(23, 2, False), first)

    second = record["prime_required_threshold"]
    require((second["n"], second["bound"]) == (35, 3), "Certificate domain")
    mandatory = primes(35)
    require(second["mandatory_primes"] == sorted(mandatory), "Certificate primes")
    windows = second["windows"]
    require(windows == [[8, 9, 10], [14, 15, 16], [20, 21, 22], [26, 27, 28], [32, 33, 34]],
            "Certificate windows")
    expected = set(product(*windows))
    remaining = set(expected)
    for case in second["cases"]:
        choices = tuple(case["choices"])
        require(choices in remaining, ("Missing or duplicate choice", choices))
        remaining.remove(choices)
        (a, b), (c, d) = case["equal_product_pairs"]
        require({a, b, c, d} <= (mandatory | set(choices)), case)
        require(a * b == c * d and sorted((a, b)) != sorted((c, d)), case)
    require(not remaining and not feasible(35, 3, True), "Incomplete prime obstruction")
    return {"gap_two_coverage_subsets_at_23": count, "prime_obstruction_cases_at_35": len(expected)}


def witness_detail(row):
    values = row["unrestricted"]["witness"]
    n = row["n"]
    return {
        "unrestricted": values,
        "primes_present": sorted(primes(n) & set(values)),
        "primes_missing": sorted(primes(n) - set(values)),
        "endpoint_gaps": [values[0] - 1, n - values[-1]],
        "internal_gaps": [b - a for a, b in zip(values, values[1:])],
        "distinct_products_with_squares": len({a * b for a, b in combinations_with_replacement(values, 2)}),
        "restricted": row["all_primes_required"]["witness"],
    }


@cache
def possible_outputs(triple, rules, numerator, denominator):
    code = 4 * triple[0] + 2 * triple[1] + triple[2]
    choices = Counter()
    for rule, weight in zip(rules, (denominator - numerator, numerator)):
        if weight:
            choices[(rule // 2**code) % 2] += weight
    return tuple(choices.items())


def independent_density(rules, mix, time):
    # Evaluate conditional expectation back from the target cell.
    # Cache each predecessor row once, then average over uniform initial rows.
    @cache
    def numerator(row):
        if len(row) == 1:
            return row[0]
        options = [possible_outputs(row[i:i + 3], rules, mix.numerator, mix.denominator)
                   for i in range(len(row) - 2)]
        total = 0
        for outcome in product(*options):
            values, weights = zip(*outcome)
            weight = 1
            for factor in weights:
                weight *= factor
            total += weight * numerator(values)
        return total

    width = 2 * time + 1
    total = sum(numerator(row) for row in product((0, 1), repeat=width))
    return Fraction(total, 2**width * mix.denominator**(time * time))


def verify_diploid(rows):
    grid = {(pair, Fraction(mix)) for pair in ((10, 245), (36, 219))
            for mix in ("0", "1/7", "1/2", "6/7", "1")}
    require(len(rows) == len(grid), "Incorrect diploid row count")
    for row in rows:
        rules = tuple(row["rules"])
        mix = Fraction(row["lambda"])
        require((rules, mix) in grid, (rules, mix))
        grid.remove((rules, mix))
        observed = [independent_density(rules, mix, time) for time in range(5)]
        require(observed == list(map(Fraction, row["time_0_through_4"])), (rules, mix, observed))
        require(observed[2] == Fraction(row["independent_time_two_check"]), (rules, mix, "time two"))
    return len(rows) * 5


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    base = "evidence/sidon-gaps/pilot-001/"
    with ZipFile(args.archive) as archive:
        rows = [json.loads(line) for line in archive.read(base + "results.jsonl").splitlines()]
        thresholds = json.loads(archive.read(base + "thresholds.json"))
        verification = json.loads(archive.read(base + "verification.json"))
        diploid = json.loads(archive.read("evidence/diploid-density/pilot-002/results.json"))
    optima, attempts, positives, baselines = verify_rows(rows)
    require(optima == [[n, 0 if n == 1 else 1 if n <= 6 else 2 if n <= 22 else 3,
                        0 if n == 1 else 1 if n <= 6 else 2 if n <= 22 else 3 if n <= 34 else 4]
                       for n in range(1, 61)], "Difference from director table")
    subsets = check_small(18, optima)
    require(verification == {"rows_checked": len(rows), "witness_checks": len(rows) * 2 + positives,
                             "independently_enumerated_rows": 18, "nonempty_subsets_enumerated": subsets},
            "Original verification summary does not reconcile")
    print(json.dumps({
        "optima_n_g_h": optima,
        "decisions_checked": attempts,
        "optimum_witnesses_checked": len(rows) * 2,
        "baselines_beaten": baselines,
        "exhaustive_control_subsets": subsets,
        "threshold_certificates": check_thresholds(thresholds),
        "witness_at_35": witness_detail(rows[34]),
        "diploid_density_values_checked": verify_diploid(diploid),
    }, indent=2))


if __name__ == "__main__":
    main()
