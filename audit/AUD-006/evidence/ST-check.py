"""Audit saved BIO-004 geometry and uncertainty without running its pipeline."""
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from csv import DictReader
import gzip
from itertools import pairwise
import json
from pathlib import Path
import resource
from statistics import median
import sys
from time import perf_counter

import numpy as np


ACC = 'accession'
CUT = ('cut_after_tair10_base', 'far_cut_after_tair10_base')
ARMS = ('near', 'far')
NUMBER = (*CUT, *(f'{side}_{name}' for side in ARMS for name in
                  ('pos', 'distance', 'gene_distance', 'snp_density')))
ALT, REF = 'correct_alternative', 'explicit_reference'


def read_tsv(path):
    with path.open() as stream:
        return list(DictReader(stream, delimiter='\t'))


def effect(row):
    return int(row['near_state'] == REF) - int(row['far_state'] == REF)


def gene_bin(distance):
    return bisect_right((250, 500, 1000), distance)


def cut_distance(pos, cut):
    return max(0, pos - cut - 1, cut - pos)


def no0_geometry(run, observed):
    with gzip.open(run/'7273-truth-audit.tsv.gz', 'rt') as stream:
        truth = defaultdict(list)
        for row in DictReader(stream, delimiter='\t'):
            if row['decision'] == 'eligible':
                truth[row['kind']].append(int(row['reference_zero_based']))
    cuts = sorted(truth['INS'])
    sites = sorted(p + 1 for p in truth['SNP'])
    genes = []
    with gzip.open(run/'inputs/tair10.gff3.gz', 'rt') as stream:
        for line in stream:
            if line.startswith('1\t'):
                fields = line.rstrip().split('\t')
                if fields[2] == 'gene' and 'biotype=protein_coding' in fields[8].split(';'):
                    genes.append(tuple(map(int, fields[3:5])))
    union = []
    for left, right in sorted(genes):
        if union and left <= union[-1][1] + 1:
            union[-1] = (union[-1][0], max(union[-1][1], right))
        else:
            union.append((left, right))
    starts = [start for start, _ in union]
    windows = ([], [])
    for pos in sites:
        near_cuts = sorted((cut_distance(pos, cut), cut) for cut in cuts)
        distance, cut = near_cuts[0]
        if distance == near_cuts[1][0] or not (10 <= distance < 250 or 1000 <= distance < 2000):
            continue
        i = bisect_right(starts, pos)
        if i and pos <= union[i-1][1]:
            continue
        gd = min(pos - union[i-1][1] - 1 if i else float('inf'),
                 starts[i] - pos - 1 if i < len(starts) else float('inf'))
        if gd < 2000:
            den = bisect_right(sites, pos+500) - bisect_left(sites, pos-500)
            windows[distance >= 1000].append((pos, cut, distance, gd, den))
    near, far = windows
    neighbors = {p: [q for q, _, _, gq, dq in far
                     if abs(p-q) <= 250000 and gene_bin(gp) == gene_bin(gq) and abs(dp-dq) <= 4]
                 for p, _, _, gp, dp in near}
    assigned = {}

    def augment(p, seen):
        for q in neighbors[p]:
            if q in seen:
                continue
            seen.add(q)
            if q not in assigned or augment(assigned[q], seen):
                assigned[q] = p
                return True
        return False

    for p in neighbors:
        augment(p, set())
    for row in observed:
        assert row['far_pos'] in neighbors[row['near_pos']]
        for side, window, key in zip(ARMS, windows, CUT):
            assert (row[f'{side}_pos'], row[key], row[f'{side}_distance'],
                    row[f'{side}_gene_distance'], row[f'{side}_snp_density']) in window
    assert len(assigned) == len(observed)
    return dict(near_candidates=len(near), far_candidates=len(far), edges=sum(map(len, neighbors.values())),
                independently_computed_max=len(assigned))


def summarize(rows):
    if not rows:
        return dict(n=0)
    by_accession = defaultdict(list)
    for row in rows:
        by_accession[row[ACC]].append(effect(row))
    return dict(n=len(rows), near_only=sum(effect(row) == 1 for row in rows),
                far_only=sum(effect(row) == -1 for row in rows),
                both_ref=sum(all(row[f'{side}_state'] == REF for side in ARMS) for row in rows),
                estimate=float(np.mean([np.mean(vals) for vals in by_accession.values()])))


def clusters(rows):
    cuts = sorted({row[key] for row in rows for key in CUT})
    group = dict()
    index = 0
    group[cuts[0]] = index
    for previous, cut in pairwise(cuts):
        index += cut - previous > 20
        group[cut] = index
    return group


def resample(rows, labels, archived=None):
    accession = list(dict.fromkeys(row[ACC] for row in rows))
    levels = sorted({label for pair in labels for label in pair})
    indices = {label: i for i, label in enumerate(levels)}
    first, second = np.asarray([[indices[label] for label in pair] for pair in labels]).T
    ids = np.asarray([accession.index(row[ACC]) for row in rows])
    effects = np.asarray([effect(row) for row in rows])
    rng = np.random.default_rng(20261204)
    zero_weight_draws = Counter()
    zero_weight_selected = Counter()
    zero_copies = Counter()
    estimates, retained_draws = [], []
    for _ in range(4000):
        group = np.bincount(rng.integers(len(levels), size=len(levels)), minlength=len(levels))
        picks = rng.integers(len(accession), size=len(accession))
        weight = group[first] * np.where(first != second, group[second], 1)
        numer = np.bincount(ids, weights=weight*effects, minlength=len(accession))
        denom = np.bincount(ids, weights=weight, minlength=len(accession))
        missing = denom == 0
        for idx in np.flatnonzero(missing):
            zero_weight_draws[accession[idx]] += 1
        usable = ~missing[picks]
        if not usable.any():
            continue
        if not usable.all():
            for idx in set(picks[~usable]):
                zero_weight_selected[accession[idx]] += 1
        zero_copies[int((~usable).sum())] += 1
        value = float(np.mean(numer[picks[usable]] / denom[picks[usable]]))
        estimates.append(value)
        if usable.all():
            retained_draws.append(value)
    output = dict(group_count=len(levels), same_group_pairs=int(np.sum(first == second)),
                  interval=np.percentile(estimates, [2.5, 97.5]).tolist(),
                  zero_weight_draws=dict(zero_weight_draws), zero_weight_selected=dict(zero_weight_selected),
                  omitted_selected_copies_per_draw=dict(zero_copies),
                  interval_for_draws_without_omissions=np.percentile(retained_draws, [2.5, 97.5]).tolist())
    if archived is not None:
        assert len(archived) == len(estimates)
        output['max_absolute_delta_vs_archived'] = max(abs(a - b) for a, b in zip(archived, estimates))
        output['archived_interval'] = np.percentile(archived, [2.5, 97.5]).tolist()
        assert output['max_absolute_delta_vs_archived'] < 1e-14
    return output


def main(run):
    all_rows = read_tsv(run/'classified-pairs.tsv')
    frozen = read_tsv(run/'pairs.tsv')
    assert all(all(row[k] == v for k, v in expected.items()) for row, expected in
               zip(all_rows, frozen, strict=True))
    for row in all_rows:
        row.update({name: int(row[name]) for name in NUMBER})
    distances, positions = [], set()
    for row in all_rows:
        span = abs(row['near_pos']-row['far_pos'])
        assert span <= 250000
        distances.append(span)
        assert abs(row['near_snp_density']-row['far_snp_density']) <= 4
        assert gene_bin(row['near_gene_distance']) == gene_bin(row['far_gene_distance'])
        for side, key, lo, hi in zip(ARMS, CUT, (10, 1000), (250, 2000)):
            position = (row[ACC], row[f'{side}_pos'])
            assert position not in positions
            positions.add(position)
            assert lo <= row[f'{side}_distance'] == cut_distance(position[1], row[key]) < hi
    complete = [row for row in all_rows if all(row[f'{side}_state'] in (ALT, REF) for side in ARMS)]
    totals = Counter(row[ACC] for row in all_rows)
    included = Counter(row[ACC] for row in complete)
    assert len(complete) >= 200 and len(included) >= 5 and min(included.values()) >= 10
    same_cut = [row for row in complete if row[CUT[0]] == row[CUT[1]]]
    cut_labels = clusters(complete)
    frozen_labels = [tuple(cut_labels[row[key]] for key in CUT) for row in complete]
    all_cut_labels = clusters(all_rows)
    shared_cluster_accessions = defaultdict(set)
    for row, pair in zip(complete, frozen_labels):
        for cluster in pair:
            shared_cluster_accessions[cluster].add(row[ACC])
    by_snp = defaultdict(list)
    for row, pair in zip(complete, frozen_labels):
        for side, label in zip(ARMS, pair):
            by_snp[row[f'{side}_pos']].append((row[ACC], side, label))
    repeated_snps = [items for items in by_snp.values() if len({item[0] for item in items}) > 1]
    archived = json.loads((run/'bootstrap.json').read_text())
    no0_discordant = [row for row in complete if row[ACC] == '7273' and effect(row)]
    output = {
        'strict_geometry_pairs': len(read_tsv(run/'strict_pairs.tsv')),
        'neighborhood_geometry': dict(pairs=len(all_rows), same_cut=sum(r[CUT[0]] == r[CUT[1]] for r in all_rows),
                                      min_separation=min(distances), median_separation=median(distances),
                                      max_separation=max(distances)),
        'no0_matching_check': no0_geometry(run, [r for r in all_rows if r[ACC] == '7273']),
        'arm_callability_status': Counter(''.join('Y' if row[f'{side}_state'] in (ALT, REF) else 'N' for side in ARMS)
                                          for row in all_rows),
        'primary': summarize(complete),
        'point_by_accession': {sid: summarize([row for row in complete if row[ACC] == sid]) |
                               {'matched': totals[sid]} for sid in totals},
        'no0_leave_out': summarize([row for row in complete if row[ACC] != '7273']),
        'no0_discordant': dict(near_cuts_for_near_only=sorted({row[CUT[0]] for row in no0_discordant
                                                             if effect(row) == 1}),
                               near_cuts_for_all_discordances=sorted({row[CUT[0]] for row in no0_discordant}),
                               far_cuts=sorted({row[CUT[1]] for row in no0_discordant}),
                               same_cut_pairs=sum(row[CUT[0]] == row[CUT[1]] for row in no0_discordant)),
        'same_exact_cut': summarize(same_cut),
        'different_exact_cut': summarize([row for row in complete if row[CUT[0]] != row[CUT[1]]]),
        'all_geometry_descriptive_calls': {
            side: Counter(row[f'{side}_state'] for row in all_rows) for side in ARMS},
        'shared_clusters_across_accessions': sum(len(sids) > 1 for sids in shared_cluster_accessions.values()),
        'shared_snp_coordinates': dict(total=len(repeated_snps),
                                       different_arm=sum(len({item[1] for item in items}) > 1
                                                         for items in repeated_snps),
                                       different_cut_cluster=sum(len({item[2] for item in items}) > 1
                                                                 for items in repeated_snps)),
        'candidate_cuts_vs_complete_cuts': dict(candidate=len(all_cut_labels), complete=len(cut_labels)),
        'candidate_cut_nonempty_groups': len({all_cut_labels[cut] for cut in cut_labels}),
        'frozen_bootstrap': resample(complete, frozen_labels, archived),
        'sensitivities': {},
    }
    for width, shift in ((250000, 0), (250000, 125000), (500000, 0)):
        blocks = [tuple((row[f'{side}_pos'] + shift - 1)//width for side in ARMS) for row in complete]
        output['sensitivities'][f'crossed_snp_tiles_{width}_shift_{shift}'] = resample(complete, blocks)
    output['sensitivities']['accession_only'] = resample(complete, [(0, 0)] * len(complete))
    print(json.dumps(output, indent=2))


if __name__ == '__main__':
    started = perf_counter()
    main(Path(sys.argv[1]))
    usage = resource.getrusage(resource.RUSAGE_SELF)
    print(json.dumps(dict(python=sys.version.split()[0], numpy=np.__version__, platform=sys.platform,
                          elapsed_main_seconds=perf_counter()-started, user_cpu_seconds=usage.ru_utime,
                          system_cpu_seconds=usage.ru_stime, peak_rss=usage.ru_maxrss,
                          peak_rss_unit='bytes' if sys.platform == 'darwin' else 'KiB')), file=sys.stderr)
