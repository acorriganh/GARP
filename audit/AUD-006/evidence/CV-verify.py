#!/usr/bin/env python3
"""Independent, offline verification of frozen BIO-004 inputs. Uses stdlib."""
import argparse
from collections import Counter, defaultdict
import csv
from fractions import Fraction
import gzip
import json
from pathlib import Path
import platform
import random
import re
import resource
from statistics import mean
import sys
from time import monotonic

ARMS = ("near", "far")
CALLED = {"explicit_reference", "correct_alternative"}
DISCREPANCIES = {
    "missing_depth_unresolved", "missing_with_depth", "missing_vcf_record",
    "explicit_low_depth", "explicit_reference", "other_alternative",
}


def table(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def fasta(path):
    open_file = gzip.open if path.suffix in {".gz", ".bgzf"} else open
    with open_file(path, "rb") as stream:
        name, seq = None, bytearray()
        for line in stream:
            if line.startswith(b">"):
                if name is not None:
                    yield name, bytes(seq).upper()
                name = line[1:].split()[0].decode()
                seq = bytearray()
            else:
                assert name is not None
                seq.extend(line.strip())
        if name is not None:
            yield name, bytes(seq).upper()


def collect_vcf(run):
    records, off_position = {}, {}
    for batch in table(run / "query-plan.tsv"):
        sid, name = batch["accession"], batch["name"]
        requested = {int(pos) for pos in batch["sites"].split(",")}
        assert {int(x) for x in re.findall(r"Chr1:(\d+)\.\.\1(?:,|/)", batch["url"])} == requested
        assert f"/strains/{sid}/" in batch["url"]
        seen_header = False
        for pos in requested:
            assert (sid, pos) not in records
            records[sid, pos] = []
        off_position[name] = 0
        with (run / "historical" / name).open() as stream:
            for lineno, line in enumerate(stream, 1):
                fields = line.rstrip("\n").split("\t")
                if fields[0] == "#CHROM":
                    assert fields[9:] == [sid]
                    seen_header = True
                if fields[0].startswith("#"):
                    continue
                assert seen_header and len(fields) == 10 and fields[0] == "1"
                pos = int(fields[1])
                if pos in requested:
                    records[sid, pos].append((name, lineno, fields))
                else:
                    assert requested.intersection(range(pos + 1, pos + len(fields[3])))
                    off_position[name] += 1
        assert seen_header
    return records, off_position


def call(records, ref, alt):
    if not records:
        return "missing_vcf_record", "", "", ()
    if len(records) > 1:
        return "ambiguous_multiple_rows", "", "", ()
    _, _, fields = records[0]
    _, _, _, record_ref, alleles, _, filt, _, fmt, sample = fields
    assert len(fmt.split(":")) == len(sample.split(":"))
    metrics = dict(zip(fmt.split(":"), sample.split(":")))
    assert {"GT", "GQ", "DP"} <= metrics.keys()
    gt, gq, dp = (metrics[name] for name in ("GT", "GQ", "DP"))
    depth = None if dp == "." else int(dp)
    quality = None if gq == "." else int(gq)
    alt_list = () if alleles == "." else tuple(alleles.split(","))
    result = None
    if record_ref != ref:
        result = "incompatible_reference_representation"
    elif depth is not None and depth < 3:
        result = "explicit_low_depth"
    elif "." in gt:
        result = "missing_depth_unresolved" if depth is None else "missing_with_depth"
    elif filt != "PASS" or depth is None or quality is None or quality < 20:
        result = "filtered_or_low_quality"
    else:
        hom = re.fullmatch(r"(\d+)[/|]\1", gt)
        index = int(hom[1]) if hom else -1
        if index < 0 or index > len(alt_list):
            result = "heterozygous_or_incompatible_genotype"
        elif not index:
            result = "explicit_reference"
        elif alt_list[index - 1] == alt:
            result = "correct_alternative"
        else:
            result = "other_alternative"
    return result, gt, dp, alt_list


def percentile(values, p):
    values = sorted(values)
    index = (len(values) - 1) * p
    low = int(index)
    return values[low] + (index - low) * (values[low + 1] - values[low])


def effect(pairs):
    cuts = sorted({int(row[key]) for row, _ in pairs for key in
                   ("cut_after_tair10_base", "far_cut_after_tair10_base")})
    clusters, last, cluster = {}, -100, -1
    for cut in cuts:
        if cut - last > 20:
            cluster += 1
        clusters[cut] = cluster
        last = cut
    rows = defaultdict(list)
    discordance = Counter()
    for row, calls in pairs:
        near, far = (int(state == "explicit_reference") for state in calls)
        discordance[near, far] += 1
        cut1 = clusters[int(row["cut_after_tair10_base"])]
        cut2 = clusters[int(row["far_cut_after_tair10_base"])]
        rows[row["accession"]].append((cut1, cut2, near - far))
    by_sid = {sid: Fraction(sum(r[2] for r in ps), len(ps)) for sid, ps in rows.items()}
    leave_one_out = {omit: float(mean(val for sid, val in by_sid.items() if sid != omit)) for omit in rows}
    draws = []
    rng = random.Random(20261204)
    sid_order = list(rows)
    for _ in range(4000):
        weights = Counter(rng.randrange(cluster + 1) for _ in range(cluster + 1))
        averages = {}
        for sid, ps in rows.items():
            total, count = 0, 0
            for cut1, cut2, diff in ps:
                weight = weights[cut1] * (weights[cut2] if cut1 != cut2 else 1)
                total += weight * diff
                count += weight
            if count:
                averages[sid] = total / count
        chosen = [sid_order[rng.randrange(len(rows))] for _ in rows]
        sample = [averages[sid] for sid in chosen if sid in averages]
        if sample:
            draws.append(mean(sample))
    return {
        "point": float(mean(by_sid.values())),
        "exact_point": str(mean(by_sid.values())),
        "accession_effects": {sid: str(val) for sid, val in by_sid.items()},
        "leave_one_out": leave_one_out,
        "pair_ref_counts_near_far": {f"{a},{b}": n for (a, b), n in discordance.items()},
        "event_clusters": cluster + 1,
        "independent_bootstrap": {
            "seed": 20261204, "implementation": "Python random.Random", "draws": len(draws),
            "interval": [percentile(draws, p) for p in (0.025, 0.975)],
        },
    }


def classify(run):
    records, off_position = collect_vcf(run)
    rows = table(run / "pairs.tsv")
    expected = table(run / "classified-pairs.tsv")
    assert len(rows) == len(expected)
    computed, discrepancies, callable_pairs = {}, [], []
    counts = {arm: Counter() for arm in ARMS}
    for row, reported in zip(rows, expected, strict=True):
        assert all(reported[k] == v for k, v in row.items())
        sid, pair_states = row["accession"], []
        for arm in ARMS:
            key = sid, int(row[f"{arm}_pos"])
            vcf = records[key]
            assert key not in computed
            ref, alt = row[f"{arm}_ref"], row[f"{arm}_alt"]
            state, gt, dp, listed = call(vcf, ref, alt)
            computed[key] = (state, gt, dp, listed, row, arm)
            counts[arm][state] += 1
            pair_states.append(state)
            entry_lines = ";".join(str(line) for _, line, _ in vcf)
            assert (state, entry_lines, gt, dp) == tuple(
                reported[f"{arm}_{f}"] for f in ("state", "source_line", "gt", "dp")
            ), key
            if vcf:
                assert vcf[0][0] == reported[f"{arm}_source_file"]
            if state in DISCREPANCIES:
                discrepancies.append(key)
        if set(pair_states) <= CALLED:
            callable_pairs.append((row, pair_states))
    assert computed.keys() == records.keys()
    totals = Counter(row["accession"] for row, _ in callable_pairs)
    retained = [(row, labs) for row, labs in callable_pairs if totals[row["accession"]] >= 10]
    assert len(retained) >= 200 and len({row["accession"] for row, _ in retained}) >= 5
    reported_bootstrap = json.loads((run / "bootstrap.json").read_text())
    reference_summary = json.loads((run / "results.json").read_text())
    estimates = effect(retained)
    stored_interval = [percentile(reported_bootstrap, p) for p in (0.025, 0.975)]
    assert estimates["point"] == reference_summary["primary"]["estimate"]
    assert stored_interval == reference_summary["primary"]["interval"]
    return computed, discrepancies, {
        "vcf_files": len(off_position), "off_position_spanning_records": sum(off_position.values()),
        "matched_pairs": len(rows), "observations": len(computed), "states": counts,
        "callable_pairs": len(callable_pairs), "retained": len(retained), "per_accession": totals,
        "near_alt_minus_far_alt": (counts["near"]["correct_alternative"] -
                                   counts["far"]["correct_alternative"]) / len(rows),
        "discrepancies": len(discrepancies),
        "missing_or_low_depth_discrepancies": sum(computed[key][0] not in
                                                  {"explicit_reference", "other_alternative"}
                                                  for key in discrepancies),
        "effect": estimates, "stored_draws_interval": stored_interval,
    }


def crosscheck_paf(run, computed):
    tallies = Counter()
    ref_name, reference = next(fasta(run / "inputs" / "reference-genome.fa.gz"))
    archive_name, archive_reference = next(fasta(run / "inputs" / "reference-chr1.fa"))
    assert (ref_name, archive_name) == ("1", "ENA|CP002684|CP002684.1")
    assert reference == archive_reference
    for sid in sorted({sid for sid, _ in computed}):
        rows = [r for (sample, _), r in computed.items() if sample == sid]
        chr_name, genome = next(fasta(run / f"{sid}-chr1.fa.gz"))
        for direction in ("fwd", "rev"):
            sites, cuts = defaultdict(set), defaultdict(set)
            for _, _, _, _, row, arm in rows:
                ref_pos, query_pos = (int(row[f"{arm}_{f}"]) - 1 for f in ("pos", "query_pos"))
                ref, alt = row[f"{arm}_ref"], row[f"{arm}_alt"]
                assert chr(reference[ref_pos]) == ref
                assert chr(genome[query_pos]) == alt
                assert ref != alt
                cut_name = "far_cut_after_tair10_base" if arm == "far" else "cut_after_tair10_base"
                event = "far_event" if arm == "far" else "event"
                label = "forward" if direction == "fwd" else "reverse"
                line = int(row[f"{arm}_{label}_paf_line"])
                cut_line = int(row[f"{event}_{label}_paf_line"])
                a, b = (ref_pos, query_pos) if direction == "fwd" else (query_pos, ref_pos)
                allele_pair = ref + alt if direction == "fwd" else alt + ref
                sites[line].add((a, b, allele_pair))
                cuts[cut_line].add(int(row[cut_name]))
            all_spans, chosen = [], {}
            path = run / f"{sid}-{direction}.paf"
            with path.open() as stream:
                for lineno, line in enumerate(stream, 1):
                    fields = line.rstrip().split("\t")
                    all_spans.append((int(fields[2]), int(fields[3])))
                    if lineno in sites or lineno in cuts:
                        chosen[lineno] = fields
            assert chosen.keys() == sites.keys() | cuts.keys()
            seen_events = {}
            for lineno, fields in chosen.items():
                target_name, query_name = (ref_name, chr_name) if direction == "fwd" else (chr_name, ref_name)
                assert (fields[0], fields[4], fields[5]) == (query_name, "+", target_name), (sid, direction, lineno, fields[:6], query_name, target_name)
                tags = {t[:2]: t[5:] for t in fields[12:]}
                assert tags["tp"] == "P" and int(fields[11]) >= 50
                assert int(fields[9]) / int(fields[10]) >= .95
                ts, te, qs, qe = map(int, (fields[7], fields[8], fields[2], fields[3]))
                assert min(te - ts, qe - qs) >= 10000
                requested = sites.get(lineno, set())
                # Independently map reference coordinates using CIGAR geometry.
                unmapped = {(a, b) for a, b, _ in requested}
                t, q = ts, qs
                cigar = re.findall(r"(\d+)([MID])", tags["cg"])
                assert "".join(n + op for n, op in cigar) == tags["cg"]
                for length, op in cigar:
                    n = int(length)
                    if op == "M":
                        mapped = {(a, b) for a, b in unmapped if t <= a < t+n}
                        assert all(b == q + a - t for a, b in mapped)
                        unmapped -= mapped
                    t += n if op != "I" else 0
                    q += n if op != "D" else 0
                assert (t, q) == (te, qe) and not unmapped
                for _, qpos, _ in requested:
                    assert sum(lo < qpos + 51 and hi > qpos - 50 for lo, hi in all_spans) == 1
                # Independently recover the cs mismatches and both breakpoint representations.
                t, q = ts, qs
                tokens = re.findall(r":\d+|\*[a-zA-Z]{2}|[+-][a-zA-Z]+", tags["cs"])
                assert "".join(tokens) == tags["cs"]
                unverified = set(requested)
                for i, token in enumerate(tokens):
                    op, val = token[0], token[1:].upper()
                    if op == ":":
                        t += int(val)
                        q += int(val)
                    elif op == "*":
                        unverified.discard((t, q, val))
                        t += 1
                        q += 1
                    else:
                        length = len(val)
                        ref_cut, query_cut = (t, q) if direction == "fwd" else (q, t)
                        event_op = "+" if direction == "fwd" else "-"
                        if op == event_op and ref_cut in cuts.get(lineno, set()) and 50 <= length <= 10000:
                            assert 0 < i < len(tokens) - 1
                            anchors = tokens[i-1], tokens[i+1]
                            assert all(s.startswith(":") and int(s[1:]) >= 15 for s in anchors)
                            assert genome[query_cut:query_cut + length].decode() == val
                            pad = ((t-ts, te-t, q-qs, qe-q-length) if op == "+" else
                                   (t-ts, te-t-length, q-qs, qe-q))
                            assert min(pad) >= 2000
                            key = lineno, ref_cut
                            assert key not in seen_events
                            seen_events[key] = (query_cut, val)
                        if op == "+":
                            q += length
                        else:
                            t += length
                assert (t, q) == (te, qe) and not unverified
                tallies["snp_directions"] += len(requested)
            assert seen_events.keys() == {(line, cut) for line, items in cuts.items() for cut in items}
            if direction == "fwd":
                forward_events = seen_events
            else:
                for _, _, _, _, row, arm in rows:
                    event = "far_event" if arm == "far" else "event"
                    cut_key = "far_cut_after_tair10_base" if arm == "far" else "cut_after_tair10_base"
                    cut = int(row[cut_key])
                    pos = int(row[f"{arm}_pos"])
                    assert min(abs(pos - cut), abs(pos - cut - 1)) == int(row[f"{arm}_distance"])
                    a = forward_events[int(row[f"{event}_forward_paf_line"]), cut]
                    b = seen_events[int(row[f"{event}_reverse_paf_line"]), cut]
                    assert a == b
                    if arm == "near":
                        assert len(a[1]) == int(row["insertion_bp"])
                tallies["event_records"] += len(seen_events)
    return tallies


def reverse_complement(sequence):
    return sequence.translate(bytes.maketrans(b"ACGT", b"TGCA"))[::-1]


def placements(kmer, sequences, allow_one_mismatch):
    """Two disjoint exact seeds exhaust ungapped hits with up to one mismatch."""
    hits = []
    seeds = ((0, len(kmer)),) if not allow_one_mismatch else ((0, 30), (30, len(kmer)))
    for strand, oriented in (("+", kmer), ("-", reverse_complement(kmer))):
        for name, sequence in sequences.items():
            candidates = set()
            for left, right in seeds:
                seed = oriented[left:right]
                hit = sequence.find(seed)
                while hit != -1:
                    start = hit - left
                    if 0 <= start <= len(sequence) - len(kmer):
                        candidates.add(start)
                    hit = sequence.find(seed, hit + 1)
            for start in sorted(candidates):
                distance = sum(a != b for a, b in zip(oriented, sequence[start:start+len(kmer)]))
                if distance <= int(allow_one_mismatch):
                    hits.append((name, start + 31, strand, distance))
    return hits


def assert_placement_logic():
    motif = b"ACG" * 10 + b"A" + b"TCC" * 10
    comp = reverse_complement(motif)
    seq = b"N" + motif + b"NN" + comp + b"NN" + motif[:11] + b"T" + motif[12:] + b"N"
    assert placements(motif, {"test": seq}, False) == [
        ("test", 32, "+", 0), ("test", 95, "-", 0),
    ]
    assert placements(motif, {"test": seq}, True) == [
        ("test", 32, "+", 0), ("test", 158, "+", 1), ("test", 95, "-", 0),
    ]


def panel(run, pos, ref, alt):
    results = json.loads((run / "catalogue" / f"{pos}.json").read_text())["data"]
    assert all(int(row[0]) == 1 and int(row[1]) == pos for row in results)
    samples = sorted({row[2] for row in results if row[3:5] == [ref, alt]})
    alleles = sorted({(row[3], row[4]) for row in results})
    return {"panel_rows": len(results), "exact_samples": samples, "alleles": alleles}


def witnesses(run, computed, discrepancies):
    assert_placement_logic()
    lian_path = run / "inputs" / "9764.fa.gz"
    tair_path = run / "inputs" / "reference-genome.fa.gz"
    igolkina_path = run / "inputs" / "igolkina-9764-chr1.bgzf"
    lian, tair, igolkina = (dict(fasta(path)) for path in (lian_path, tair_path, igolkina_path))
    chr1, generated = next(fasta(run / "9764-chr1.fa.gz"))
    assert generated == lian[chr1] and tair["1"] == next(fasta(run / "inputs" / "reference-chr1.fa"))[1]
    ig_chr1 = {"9764_Chr1": igolkina["9764_Chr1"]}
    assert {k: len(v) for k, v in igolkina.items()} == {"9764_Chr1": 29826948, "9764_Chr2": 30604}
    controls = [row for row in table(run / "catalogue-query-plan.tsv") if row["test"] == "positive_control"]
    assert len(controls) == 1
    control = controls[0]
    assert panel(run, int(control["position"]), control["ref"], control["alt"])["exact_samples"] == [9764]

    candidates, rejected, classes = {}, {}, Counter()
    for key in sorted(discrepancies):
        sid, pos = key
        if sid != "9764":
            continue
        state, gt, dp, listed, row, arm = computed[key]
        ref, alt = row[f"{arm}_ref"], row[f"{arm}_alt"]
        query_pos = int(row[f"{arm}_query_pos"])
        assert chr(tair["1"][pos-1]) == ref
        kmer = lian[chr1][query_pos-31:query_pos+30]
        assert len(kmer) == 61 and chr(kmer[30]) == alt and set(kmer) <= set(b"ACGT")
        ref_variant = kmer[:30] + ref.encode() + kmer[31:]
        ig_alt_hits = placements(kmer, ig_chr1, False)
        ig_ref_hits = placements(ref_variant, ig_chr1, False)
        if len(ig_alt_hits) != 1 or ig_ref_hits:
            rejected[pos] = {"alt_hits": ig_alt_hits, "ref_hits": ig_ref_hits}
            continue
        hits = {}
        for label, seqs in (("lian_full", lian), ("TAIR10_full", tair),
                            ("igolkina_archived_range", igolkina)):
            hits[label] = {"alt_context": placements(kmer, seqs, True),
                           "ref_context": placements(ref_variant, seqs, True)}
        assert (chr1, query_pos, "+", 0) in hits["lian_full"]["alt_context"]
        assert gt in {"./.", ".|."} and state in {"missing_depth_unresolved", "missing_with_depth"}
        catalogue = panel(run, pos, ref, alt)
        assert 9764 not in catalogue["exact_samples"]
        if catalogue["exact_samples"]:
            category = "panel_exact_other_accessions"
        elif catalogue["panel_rows"]:
            assert alt in listed
            assert all(len(a) == 1 and len(b) > 1 for a, b in catalogue["alleles"])
            category = "panel_insertion_only_full_genome_lists_SNP"
        else:
            assert not listed
            category = "panel_silent_no_full_genome_ALT"
        classes[category] += 1
        candidates[pos] = {
            "ref": ref, "alt": alt, "lian_position": query_pos,
            "distance_to_cut": int(row[f"{arm}_distance"]), "arm": arm, "sample_gt": gt,
            "sample_dp": dp, "slice_alleles": listed, "panel": catalogue, "class": category,
            "placements": hits,
        }
    planned = {(int(r["position"]), r["ref"], r["alt"]) for r in table(run / "catalogue-query-plan.tsv")
               if r["test"] == "candidate"}
    assert planned == {(pos, r["ref"], r["alt"]) for pos, r in candidates.items()}
    return {"coverage": {label: {name: len(seq) for name, seq in seqs.items()}
                         for label, seqs in (("lian_full", lian), ("TAIR10_full", tair),
                                             ("igolkina_archived_range", igolkina))},
            "classes": classes, "candidates": candidates, "rejected": rejected}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    start = monotonic()
    computed, discrepancies, assessment = classify(args.run)
    assessment["reciprocal_paf"] = crosscheck_paf(args.run, computed)
    assessment["witnesses"] = witnesses(args.run, computed, discrepancies)
    print(json.dumps(assessment, indent=2))
    usage = resource.getrusage(resource.RUSAGE_SELF)
    print(json.dumps({
        "python": platform.python_version(),
        "platform": f"{platform.system()} {platform.machine()}",
        "wall_seconds": monotonic() - start,
        "user_cpu_seconds": usage.ru_utime,
        "system_cpu_seconds": usage.ru_stime,
        "peak_rss_bytes": usage.ru_maxrss if sys.platform == "darwin" else usage.ru_maxrss * 1024,
    }, indent=2), file=sys.stderr)


if __name__ == "__main__":
    main()
