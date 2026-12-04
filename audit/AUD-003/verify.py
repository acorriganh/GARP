"""Independently verify the frozen IMP-002 finite claims and auxiliary evidence."""
from collections import Counter
from functools import cache
from hashlib import sha256
from io import BytesIO
from itertools import combinations, combinations_with_replacement, product
from math import comb, gcd, isqrt
from pathlib import Path
import argparse
import json
import subprocess
import tempfile
from zipfile import ZipFile

E = "evidence/imp-002/"
BASELINE = "evidence/imp-001/run-002/decisions.jsonl"
STARTS = (25, 32, 55, 62, 74, 85, 93, 115, 121, 122)
FORCED = {32, 62, 74, 122}
PAIRS = {(2, 31), (3, 31), (5, 31)}
CORES = {(2,3,5,47,59), (2,3,5,17,23,43),
         (2,11,17,29,31,43), (3,5,7,31,61), (2,7,13,19,31,53,59,71,73),
         (7,17,19,29,31,53,59,73), (3,11,13,17,19,31,41,59,67)}
FILLERS = [
    [26,33,50,56,64,76,85,93,117,120,124,135,140,144,147,154,161,169,175],
    [27,33,50,56,64,75,85,93,116,120,124,133,143,147,155,158,162,171,176],
    [25,33,50,56,64,76,85,93,117,120,124,135,140,144,147,155,161,169,176],
]


def check(value, problem):
    if not value:
        raise ValueError(problem)


@cache
def primes(n):
    live = set(range(2, n + 1))
    for p in range(2, isqrt(n) + 1):
        if p in live:
            live.difference_update(range(p*p, n+1, p))
    return frozenset(live)


def unique_products(values):
    outputs = [a*b for a,b in combinations_with_replacement(values, 2)]
    return len(outputs) == len(set(outputs))


def plain_set(row, n):
    check(row == sorted(set(row)) and all(type(x) is int and 1 <= x <= n for x in row), row)
    return frozenset(row)


def sidon(row, n):
    values = plain_set(row, n)
    check(unique_products(values), row)
    return values


def missed(values, starts):
    return {start for start in starts if all(x not in values for x in range(start, start+4))}


def gap(n, values):
    ordered = [1, *sorted(values), n]
    return max(b-a for a,b in zip(ordered, ordered[1:]))


class Archive:
    def __init__(self, path):
        self.zip = ZipFile(path)

    def json(self, name):
        return json.loads(self.zip.read(E+name+".json"))

    def rows(self, name):
        return [json.loads(line) for line in self.zip.read(E+name+".jsonl").splitlines()]


def check_windows(archive):
    n = 126
    required = primes(n)
    bound = archive.json("minimum-126")
    upper = archive.json("windows-126")
    pool = sorted(missed(required, range(2, n-3)))
    check(len(pool) == 27 and pool == bound["coverage_window_pool"], "window universe")
    check(bound["n"] == upper["n"] == n and tuple(bound["minimum_windows"]) == tuple(upper["windows"]) == STARTS,
          "minimum metadata")
    check(sidon(bound["required"], n) == sidon(upper["required"], n) == required
          and bound["trace"] == upper["trace"] and len(upper["trace"]) == upper["nodes"], "upper metadata")
    controls = bound["lower_bound_controls"]
    check(len(controls) == 282, "control count")
    one = set()
    support = {s: 0 for s in pool}
    unique = set()
    for i, row in enumerate(controls):
        values = sidon(row["witness"], n)
        absent = missed(values, pool)
        check(required <= values and absent and sorted(absent) == row["missed_windows"], (i,absent))
        unique.add(tuple(row["witness"]))
        if len(absent) == 1:
            one.update(absent)
        for start in set(pool) - absent:
            support[start] |= 1 << i
    check(one == FORCED, one)
    eligible = (1 << len(controls)) - 1
    for start in FORCED:
        eligible &= support[start]
    count = 0
    for candidate in combinations(sorted(set(pool)-FORCED), 5):
        common = eligible
        for start in candidate:
            common &= support[start]
        check(common != 0, ("nine-window candidate with no control", candidate))
        count += 1
    check(count == comb(23,5) == 33649, count)
    deleted = upper["window_deletion_witnesses"]
    check({int(k) for k in deleted} == set(STARTS), "window-deletion schedule")
    for start, row in deleted.items():
        w = sidon(row, n)
        check(required <= w and missed(w, STARTS) == {int(start)}, start)
    bypass = archive.json("compulsory-126")
    check(set(bypass["compulsory_starts"]) == FORCED, "compulsory metadata")
    traces = bypass["bypass_certificates"]
    check({r["omitted_start"] for r in traces} == set(STARTS)-FORCED and len(traces)==6, "bypass schedule")
    for row in traces:
        check(row["n"] == n and sidon(row["required"],n)==required
              and set(row["windows"]) <= set(pool)-{row["omitted_start"]}, "bypass window set")
    return {"minimum":10,"prime_free_starts":pool,"compulsory":sorted(one),
            "controls":len(controls),"distinct_control_sets":len(unique),
            "nine_window_candidates_covered":count,"upper_tree_nodes":upper["nodes"],
            "bypass_tree_nodes":[len(x["trace"]) for x in traces]}, [upper,*traces]


def check_representatives(archive):
    row = archive.json("ratio-126")
    required = primes(126)
    leads = STARTS[:8]
    patterns = [(25,75),(32,96),(32,64),(28,56)]
    tails = [(122,), (123,), (124,), (121,125)]
    check(row["window_starts_before_tail"]==list(leads) and row["ratio_patterns"]==[list(x) for x in patterns],
          "pattern metadata")
    last_two = set(range(121,126))
    minimal = set()
    for k in range(1,3):
        for chosen in combinations(sorted(last_two),k):
            if not missed(chosen,STARTS[8:]) and not any(set(x) < set(chosen) for x in minimal):
                minimal.add(chosen)
    check(minimal==set(tails),minimal)

    @cache
    def allowed_pair(a,b):
        if a>b:
            return allowed_pair(b,a)
        u = gcd(a,b)
        algebraic = ((a//u in required and b//u in required) or
                     (a*a % b == 0 and a*a//b in required) or (b*b % a == 0 and b*b//a in required))
        direct = not unique_products(required | {a,b})
        check(algebraic == direct, (a,b,"binary classification"))
        return not direct

    output = []
    total = 0
    for tail, report in zip(tails,row["table"],strict=True):
        check(list(tail) == report["tail"], tail)
        partial = [tail]
        counts = []
        for s in leads:
            partial = [(*prefix,x) for x in range(s,s+4) for prefix in partial
                       if all(allowed_pair(y,x) for y in prefix)]
            counts.append(len(partial))
        counts_by_pattern = [0]*len(patterns)
        for cover in map(set,partial):
            matched = []
            for j,(a,b) in enumerate(patterns):
                if not {a,b} <= cover:
                    continue
                q = b//a
                if any(c % q == 0 and c//q in required for c in cover-{a,b}):
                    matched.append(j)
            check(matched and min(matched)<3 and not unique_products(required|cover), cover)
            counts_by_pattern[min(matched)]+=1
        check(counts==report["partial_cover_counts"] and counts_by_pattern==report["ratio_obstruction_counts"], tail)
        output.append({"tail":list(tail),"prefix_counts":counts,"elimination_counts":counts_by_pattern[:3]})
        total += len(partial)
    check(total==124,total)
    options = {s: [(p,x//p) for x in range(s,s+4) for p in required
                  if p*p<=x and x%p==0 and x//p in required] for s in STARTS[:8]+(122,)}
    check({p for values in options.values() for p,_ in values}=={2,3,5,7},options)
    return {"binary_compatible_covers":total,"tail_rows":output,
            "first_pattern_totals":[sum(r["elimination_counts"][j] for r in output) for j in range(3)],
            "semiprime_small_factors":[2,3,5,7]}


def check_equalities(archive):
    row = archive.json("collisions-126")
    required = primes(126)
    check(tuple(row["windows"])==STARTS and row["n"]==126 and sidon(row["required"],126)==required,
          "edge metadata")
    optional = set().union(*(set(range(s,s+4)) for s in STARTS))
    forbidden = {}
    for edge in row["retained_edges"]:
        a,b = map(tuple,edge["equal_pairs"])
        actual = frozenset(a+b)-required
        check(a==tuple(sorted(a)) and b==tuple(sorted(b)) and a!=b and a[0]*a[1]==b[0]*b[1]
              and set(a+b)<=required|optional, edge)
        check(actual<=optional and sorted(actual)==edge["projected_edge"] and actual not in forbidden,edge)
        forbidden[actual] = plain_set(edge["deletion_witness"],126)
    for edge, witness in forbidden.items():
        check(witness<=optional and not missed(witness,STARTS) and [e for e in forbidden if e<=witness]==[edge],
              ("deletion control",edge))
    trace = iter(row["trace"])

    def prove(chosen, prohibited):
        start = next(trace,None)
        check(start in STARTS and start in missed(chosen,(start,)), "reduced system invalid node")
        for x in range(start,start+4):
            candidate = chosen|{x}
            if x not in prohibited and all(not edge<=candidate for edge in forbidden):
                prove(candidate,prohibited.copy())
                prohibited.add(x)
    prove(set(),set())
    check(next(trace,None) is None, "reduced system surplus nodes")
    sizes = Counter(map(len,forbidden))
    check(sizes=={2:75,3:10},sizes)
    return {"binary":sizes[2],"ternary":sizes[3],"deletion_witnesses":len(forbidden),"nodes":len(row["trace"])}


def check_omissions(archive):
    rows = archive.rows("core-family-179")
    domain = primes(179)
    check(len(rows)==7 and {tuple(r["required"]) for r in rows}==CORES, "manuscript seven requirements")
    check(all(r["n"]==179 for r in rows), "prime obstruction domain")
    subsets = [x for count in range(3) for x in combinations(sorted(domain),count)]
    transversals = {x for x in subsets if all(not set(x).isdisjoint(r) for r in CORES)}
    check(len(subsets)==862 and transversals==PAIRS,"two-element transversals")
    five = [set(r)-{31} for r in CORES if 31 in r]
    check({x for x in combinations(sorted(domain-{31}),2) if all(not set(x).isdisjoint(r) for r in five)}
          == {(7,11),(7,17)}, "logical deduction")
    witnesses = {}
    for record in map(json.loads,archive.zip.read(BASELINE).splitlines()):
        if record["status"]!="feasible":
            continue
        selected = sidon(record["witness"],179)
        omitted = tuple(sorted(domain-selected))
        check(omitted in transversals and omitted not in witnesses,omitted)
        check(179 in selected and 11 in selected and 33 in selected and 93 in selected
              and 31 not in selected and 31*33==11*93, "31 reinsertion")
        witnesses[omitted] = selected
    check(set(witnesses)==PAIRS,"witness schedule")
    verified = {}
    for omitted, fill in zip(sorted(PAIRS),FILLERS,strict=True):
        at179 = witnesses[omitted]
        check(set(fill)==at179-domain,omitted)
        gaps = []
        for n in range(179,186):
            chosen = at179 | ({181} if n>=181 else set())
            check(sidon(sorted(chosen),n)==chosen and primes(n)-chosen==set(omitted), (omitted,n))
            gaps.append(gap(n,chosen))
            check(gaps[-1]==4, (omitted,n,gaps[-1]))
        verified["-".join(map(str,omitted))] = gaps

    ancillary = archive.rows("prime-systems-179")
    still = set(combinations(sorted(domain),2))-PAIRS
    deletions = 0
    check(len(ancillary)==174,len(ancillary))
    for row in ancillary:
        mandatory = sidon(row["required"],179)
        target = tuple(row["target_omission"])
        check(row["n"]==179 and target in still and set(target).isdisjoint(mandatory),target)
        still = {p for p in still if not set(p).isdisjoint(mandatory)}
        check(len(still)==row["pairs_still_uncovered"],target)
        deletion_rows = row["prime_deletion_witnesses"]
        check({int(k) for k in deletion_rows}==mandatory, target)
        for key, selected in deletion_rows.items():
            w = sidon(selected,179)
            p = int(key)
            check(mandatory-{p}<=w and p not in w and not missed(w,row["windows"]), (target,p))
            deletions+=1
    check(not still,"ancillary coverage")
    removal_pairs = []
    for dropped, row in enumerate(rows):
        extra = [pair for pair in combinations(sorted(domain),2)
                 if set(pair).isdisjoint(row["required"]) and
                 all(set(pair).intersection(other["required"]) for i,other in enumerate(rows) if i!=dropped)]
        check(extra, ("redundant member of the seven-system family", dropped))
        removal_pairs.append(list(extra[0]))
    return {"prime_count":len(domain),"tested_omissions":len(subsets),"transversals":sorted(transversals),
            "extra_transversal_on_each_single_core_removal":removal_pairs,
            "gap_179_to_185":verified,"seven_trace_nodes":[len(r["trace"]) for r in rows],
            "localized_systems":len(ancillary),"localized_deletion_witnesses":deletions,
            "localized_nodes":sum(len(r["trace"]) for r in ancillary)}, rows, ancillary


def run_proofs(records,binary):
    from tempfile import TemporaryFile
    with TemporaryFile(mode="w+") as stream:
        counts = []
        for r in records:
            n,required,windows,trace = (r[key] for key in ("n","required","windows","trace"))
            check(sidon(required,n)<=primes(n) and not set(windows)-missed(required,range(2,n-3)),
                  "refutation metadata")
            counts.append(len(trace))
            print(n,len(required),len(windows),len(trace),file=stream)
            for values in (required,windows,trace):
                print(" ".join(map(str,values)),file=stream)
        stream.seek(0)
        observed = subprocess.run([binary],stdin=stream,capture_output=True,text=True,check=True)
    check(list(map(int,observed.stdout.split()))==counts,"incomplete arithmetic replay")
    return sum(counts)


def semiprime_controls():
    full=partial=0
    for n in range(1,31):
        p = primes(n)
        supports = {a*b:{a,b} for a,b in combinations_with_replacement(sorted(p),2) if a*b<=n}
        for size in range(len(supports)+1):
            for c in combinations(supports,size):
                matching = all(supports[a].isdisjoint(supports[b]) for a,b in combinations(c,2))
                check(unique_products(p|set(c))==matching,(n,c))
                full+=1
                if n>18:
                    continue
                for t in range(len(p)+1):
                    for omitted in combinations(p,t):
                        if unique_products((p-set(omitted))|set(c)):
                            budget=len(primes(isqrt(n)))-sum(q*q<=n for q in omitted)+t+comb(t+1,2)
                            check(len(c)<=budget,(n,omitted,c))
                        partial+=1
        sharp={q*q for q in p if q*q<=n}
        check(unique_products(p|sharp) and len(sharp)==len(primes(isqrt(n))), n)
    return {"full_retention_small_cases":full,"partial_retention_small_cases":partial,
            "sharp_counts_checked_through":30}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive",type=Path)
    parser.add_argument("prior_archive",type=Path)
    args = parser.parse_args()
    submission = Archive(args.archive)
    with ZipFile(args.prior_archive) as accepted:
        embedded = submission.zip.read("reports/" + args.prior_archive.name)
        check(embedded==args.prior_archive.read_bytes() and
              submission.zip.read(BASELINE)==accepted.read(BASELINE) and
              submission.zip.read("research/imp-001/findings.json")==accepted.read("research/imp-001/findings.json"),
              "inherited evidence mismatch")
    minimum, width_records = check_windows(submission)
    representatives = check_representatives(submission)
    equalities = check_equalities(submission)
    omissions, decisive, ancillary = check_omissions(submission)
    with tempfile.TemporaryDirectory() as work:
        binary = str(Path(work)/"trace")
        subprocess.run(["c++","-O3","-std=c++17","-Wall","-Wextra","-pedantic",
                        str(Path(__file__).with_name("trace-check.cpp")),"-o",binary],check=True)
        proof_nodes = run_proofs(width_records+decisive+ancillary,binary)
    print(json.dumps({"frozen_sha256":sha256(args.archive.read_bytes()).hexdigest(),
                      "accepted_prior_sha256":sha256(embedded).hexdigest(),
                      "structural_126":minimum,"representatives_126":representatives,
                      "reduced_equalities_126":equalities,"omissions":omissions,
                      "ratio_replayed_trace_nodes":proof_nodes,
                      "semiprime_cross_checks":semiprime_controls()},indent=2))


if __name__=="__main__":
    main()
