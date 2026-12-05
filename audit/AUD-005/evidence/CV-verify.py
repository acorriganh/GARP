"""Reconstruct BIO-003 results from frozen workbook cells.

Run on the extracted BIO-003 evidence/yeast-replication/bio-003-001 directory
with Python, NumPy, pandas and openpyxl. The audit never imports submitted code.
"""
import argparse
from collections import Counter
import gzip
import hashlib
import itertools
import json
from math import log, log2
from pathlib import Path
import re
import struct
import time

import numpy as np
import pandas as pd
from openpyxl import load_workbook


GO = dict(cytosol='GO:0005829', nucleus='GO:0005634', mitochondrion='GO:0005739',
          membrane='GO:0016020', ribosome='GO:0005840', metabolic='GO:0044281',
          amino='GO:0006520', carbohydrate='GO:0005975', lipid='GO:0006629',
          rRNA='GO:0006364', translation='GO:0006412')
COMPARTMENTS = list(GO)[:5]
ORF = re.compile(r'Y[A-P][LR][0-9]{3}[WC](?:-[A-Z])?')


def table(path):
    return pd.read_csv(path, sep='\t', keep_default_na=False, float_precision='round_trip')


def records(path):
    return table(path).set_index('gene', verify_integrity=True).sort_index()


def unique_index(frame, key):
    return frame.loc[~frame[key].duplicated(keep=False)].set_index(key, verify_integrity=True)


def ygob(path):
    # Read the first two character vectors in the frozen R XDR data.frame.
    data = gzip.decompress(path.read_bytes())
    marker = b'YEASTOHNOLOG'
    start = data.index(marker) + len(marker)
    structure, columns = struct.unpack_from('>2I', data, start)
    assert (structure, columns) == (0x313, 5)
    cursor = start + 8
    vectors = []
    for _ in range(2):
        tag, length = struct.unpack_from('>2I', data, cursor)
        assert (tag, length) == (16, 551)
        cursor += 8
        vector = []
        for _ in range(length):
            tag, width = struct.unpack_from('>2I', data, cursor)
            assert tag & 255 == 9
            cursor += 8
            gene = data[cursor:cursor + width].decode()
            assert ORF.fullmatch(gene)
            vector.append(gene)
            cursor += width
        vectors.append(vector)
    assert len(set(itertools.chain(*vectors))) == 1102
    return {gene: min(pair) for pair in zip(*vectors, strict=True) for gene in pair}


def gene_metadata(source):
    sgd = pd.read_csv(source / 'sgd.tab', sep='\t', header=None, usecols=[1, 2, 3, 4, 9, 10],
                      dtype=str, keep_default_na=False, quoting=3)
    sgd = sgd[(sgd[1] == 'ORF') & (sgd[2] != 'Dubious') & sgd[3].str.fullmatch(ORF)]
    sgd = sgd.set_index(3, verify_integrity=True)
    sgd.index.name = 'gene'
    group = ygob(source / 'ygob.rda')
    meta = pd.DataFrame({'name': sgd[4], 'block': [group.get(g, g) for g in sgd.index]})
    meta['chromosome'] = sgd.index.str[1]
    left = sgd[[9, 10]].astype(int).min(axis=1)
    meta['tile'] = meta.chromosome + '-' + (left // 100_000).astype(str)
    annotations = pd.read_csv(source / 'sgd-go-slim.tab', sep='\t', header=None,
                              usecols=[0, 5], dtype=str, keep_default_na=False, quoting=3)
    for name, term in GO.items():
        meta[name] = meta.index.isin(annotations.loc[annotations[5] == term, 0]).astype(int)
    return meta, left


def blank_cohorts(source, prior, meta):
    accession = table(source / 'uniprot-locus.tsv')
    nuclear_orfs = set(meta.index)
    loci = accession['Gene Names (ordered locus)'].map(lambda row: set(row.split()) & nuclear_orfs)
    accession = accession.loc[loci.str.len() == 1, ['Entry']].assign(
        gene=loci[loci.str.len() == 1].map(lambda row: next(iter(row))))
    accession = unique_index(accession, 'Entry')

    def measurements(sheet, size, prefix):
        header, *rows = sheets[sheet]
        assert header[0] == 'Size'
        chosen = [r[1:] for r in rows if r[0] == size]
        assert len(chosen) == 3
        frame = pd.DataFrame(np.array(chosen, dtype=float).T, index=header[1:],
                             columns=[prefix + str(i) for i in range(1, 4)])
        return frame.loc[~frame.index.duplicated(keep=False)]

    configs = {'blank': ('fL40', 'sol'), 'blank_45': ('fL45', 'sol'), 'blank_pellet': ('fL40', 'pel')}
    book = load_workbook(source / 'mbc-31-1069-s003.xlsx', read_only=True, data_only=True)
    sheets = {name: list(book[name].values) for name in ['rna_anova_i', 'sol_pa_anova_i',
              'sol_psm_anova_i', 'pel_pa_anova_i', 'pel_psm_anova_i']}
    book.close()
    tables, flow = {}, {}
    for name, (size, fraction) in configs.items():
        area = measurements(f'{fraction}_pa_anova_i', size, 'area')
        spectra = measurements(f'{fraction}_psm_anova_i', size, 'psm')
        rna = measurements('rna_anova_i', size, 'rna').reindex(prior.index)
        mapped = accession.loc[accession.index.intersection(area.index)].rename_axis('Entry').reset_index()
        mapped = unique_index(mapped, 'gene').reindex(prior.index)
        mapped['accession'] = mapped.pop('Entry')
        predicates = [
            ('protein_accession_missing_or_ambiguous', mapped.accession.isin(spectra.index)),
            ('rna_missing_nonpositive', (np.isfinite(rna) & rna.gt(0)).all(axis=1))]
        for raw in (area, spectra):
            frame = raw.reindex(mapped.accession).set_axis(prior.index)
            mapped = mapped.join(frame)
        pa = mapped.filter(regex=r'^area\d$')
        psm = mapped.filter(regex=r'^psm\d$')
        predicates.extend([('peak_area_missing_nonpositive', (np.isfinite(pa) & pa.gt(0)).all(axis=1)),
                           ('psm_lt_2', (np.isfinite(psm) & psm.ge(2)).all(axis=1))])
        keep = pd.Series(True, index=prior.index)
        flow[name] = {}
        for label, good in predicates:
            flow[name][label] = int((keep & ~good).sum())
            keep &= good
        joined = mapped.join(rna).loc[keep].join(meta)
        for label, prefix in [('rna', 'rna'), ('protein', 'area'), ('psm', 'psm')]:
            values = np.log2(joined.filter(regex=rf'^{prefix}\d$'))
            joined[f'{label}_log2'] = values.mean(axis=1)
            if label != 'psm':
                joined[f'{label}_sd'] = values.std(axis=1, ddof=1)
        joined['length_log2'] = prior.length.map(log2)
        joined['external_protein_log2'] = prior.law_protein.map(log2)
        tables[name] = joined
        flow[name]['eligible'] = len(joined)
    return tables, flow


def degradation_cohorts(source, prior, meta, residuals):
    configs = {'christiano': 'Sheet1', 'martin': 'DataS1A_protein half-life'}
    tables, flow = {}, {}
    for study, sheet in configs.items():
        book = load_workbook(source / f'{study}.xlsx', read_only=True, data_only=True)
        rows = list(book[sheet].values)
        book.close()
        if study == 'christiano':
            assert rows[0][:7] == ('UNIPROT', 'ENSG', 'Degradation rates (min-1)',
                                   'R2 (quality of curve fitting)', 't1/2 (min)', 't1/2 (hours)',
                                   'Cv of slope')
            frame = pd.DataFrame([r[:7] for r in rows[1:]], columns=[
                'accession', 'gene', 'source_rate_per_min', 'fit_quality', 'source_half_life_min',
                'published_half_life_hours', 'slope_cv'])
            frame = unique_index(frame[frame.gene.isin(prior.index)], 'gene')
            for col in ('source_rate_per_min', 'fit_quality', 'source_half_life_min', 'slope_cv'):
                frame[col] = frame[col].map(lambda value: value if isinstance(value, (int, float)) else np.nan)
            valid = (frame.accession.astype(str).str.fullmatch(r'[^;]+') & frame.accession.notna()
                     & np.isfinite(frame.source_rate_per_min) & frame.source_rate_per_min.gt(0)
                     & np.isfinite(frame.fit_quality) & frame.fit_quality.ge(.9)
                     & np.isfinite(frame.source_half_life_min) & frame.source_half_life_min.gt(0)
                     & (frame.source_rate_per_min * frame.source_half_life_min - log(2)).abs().lt(.001))
            frame['rate_per_h'] = frame.source_rate_per_min * 60
            invalid_label = 'invalid_group_or_fit'
        else:
            assert rows[2][0] == 'Protein IDs' and rows[3][4] == 'avg'
            assert [rows[3][i] for i in (7, 8, 10, 12, 13, 15)] == [
                'half-life (h)', 'method', 'adj. R2', 'half-life (h)', 'method', 'adj. R2']
            columns = {0: 'gene', 4: 'source_half_life_h', 7: 'source_half_life_h_rep1', 8: 'method1',
                       10: 'r2_1', 12: 'source_half_life_h_rep2', 13: 'method2', 15: 'r2_2'}
            frame = pd.DataFrame(rows[4:]).loc[:, list(columns)].rename(columns=columns)
            frame = unique_index(frame[frame.gene.isin(prior.index)], 'gene')
            seconds = list(columns.values())[1:]
            numeric = [col for col in seconds if not col.startswith('method')]
            frame[numeric] = frame[numeric].apply(pd.to_numeric, errors='coerce')
            halves = frame.filter(regex='^source_half_life')
            fits = frame[['r2_1', 'r2_2']]
            valid = ((np.isfinite(halves) & halves.gt(0)).all(axis=1)
                     & frame[['method1', 'method2']].eq('exp').all(axis=1)
                     & (np.isfinite(fits) & fits.ge(.5)).all(axis=1))
            frame['rate_per_h'] = log(2) / frame.source_half_life_h
            frame['fit_quality'] = fits.min(axis=1)
            frame['slope_cv'] = np.nan
            invalid_label = 'missing_or_nonexponential_two_replicate_fit'
        selected = frame.loc[valid].sort_index().join(meta)
        selected['length_log2'] = prior.length.map(log2)
        selected['external_protein_log2'] = prior.lah_protein.map(log2)
        selected['lawless_rna_log2'] = prior.law_rna.map(log2)
        selected['rna_log2'] = selected.lawless_rna_log2
        selected['lawless_protein_log2'] = prior.law_protein.map(log2)
        selected['lawless_rcv'] = prior.law_rcv
        selected['lawless_aa'] = prior.law_class.eq('AA').astype(int)
        selected['lawless_residual'] = residuals.lawless_log2
        selected['yu_residual'] = residuals.yu_log2.astype(float)
        for col in ('yu_rna', 'yu_protein'):
            selected[col + '_log2'] = pd.to_numeric(prior[col], errors='coerce').map(log2)
        selected['yu_protein_sd'] = pd.to_numeric(prior.yu_protein_sd, errors='coerce')
        tables[study] = selected
        flow[study] = {'rate_orf_missing_or_ambiguous': len(prior) - len(frame),
                       invalid_label: int((~valid).sum()), 'eligible': len(selected)}
    return tables, flow


def audit_table(name, frame, run, flow):
    stored = records(run / f'{name}.tsv')
    assert frame.index.equals(stored.index)
    extra = {'accession': 'text'} if name.startswith('blank') else {}
    for col in ['block', 'name', 'chromosome', 'tile', *extra]:
        assert frame[col].tolist() == stored[col].tolist(), (name, col)
    identification = hashlib.sha256(('\n'.join(frame.index) + '\n').encode()).hexdigest()
    for col in stored.columns.difference(['block', 'name', 'chromosome', 'tile', *extra]):
        read = pd.to_numeric(stored[col], errors='coerce').to_numpy()
        np.testing.assert_allclose(frame[col].astype(float), read, rtol=2e-14, atol=1e-14,
                                   equal_nan=True, err_msg=f'{name}.{col}')
    groups = Counter(Counter(frame.block).values())
    summary = dict(n=len(frame), gene_id_sha256=identification, block_sizes=dict(groups),
                   blocks=frame.block.nunique(), tiles=frame.tile.nunique(), exclusion_flow=flow)
    if name.startswith('blank'):
        summary['annotated_n'] = int(frame.metabolic.sum())
    else:
        summary['yu_n'] = int(np.isfinite(frame.yu_residual).sum())
    return summary


def orthogonal_residual(design, values):
    q, r = np.linalg.qr(design, mode='reduced')
    if min(abs(r.diagonal())) < 1e-10:
        u, s, _ = np.linalg.svd(design, full_matrices=False)
        q = u[:, s > s.max() * max(design.shape) * np.finfo(float).eps]
    return values - q @ (q.T @ values)


def estimator(frame, endpoint, target='lawless', response='protein_log2', extras=(), no_sd=False):
    if endpoint == 'A':
        x = frame.rna_log2.to_numpy()
        # A lower-hinge basis spans the same spline space as the upper hinges.
        knots = np.percentile(x, [25, 50, 75])
        fields = ['length_log2', 'rna_sd', *COMPARTMENTS, *extras]
        if not no_sd:
            fields.append('protein_sd')
        design = np.column_stack((np.ones(len(x)), x, np.minimum(x[:, None], knots), frame[fields]))
        values = frame[['metabolic', response]].to_numpy()

        def fit(indices):
            group, assay = orthogonal_residual(design[indices], values[indices]).T
            return float(np.dot(group, assay) / np.dot(group, group))
    else:
        assay = ['lawless_rcv', 'lawless_aa'] if target == 'lawless' else ['yu_protein_sd']
        fields = ['rate_per_h', f'{target}_residual', f'{target}_rna_log2', 'length_log2',
                  'fit_quality', *assay, *COMPARTMENTS, 'metabolic', *extras]
        values = frame[fields].to_numpy()
        assert np.isfinite(values).all()

        def fit(indices):
            ranked = pd.DataFrame(values[indices]).rank(method='average').to_numpy()
            centered = ranked - ranked.mean(axis=0)
            design = np.column_stack((np.ones(len(indices)), centered[:, 2:]))
            left, right = orthogonal_residual(design, centered[:, :2]).T
            return float(np.dot(left, right) / (np.linalg.norm(left) * np.linalg.norm(right)))
    return fit


def estimate(frame, endpoint, group='block', draws=1000, seed=20261211, **options):
    calc = estimator(frame, endpoint, **options)
    groups = frame.groupby(group, sort=False).indices
    blocks = list(groups.values())
    rng = np.random.Generator(np.random.PCG64(seed))
    point = calc(np.arange(len(frame)))
    draws_array = np.array([calc(np.concatenate([blocks[b] for b in elements]))
                            for elements in rng.integers(len(blocks), size=(draws, len(blocks)))])
    assert np.isfinite(draws_array).all() and np.isfinite(point)
    bounds = [1.25, 98.75] if draws == 4000 else [2.5, 97.5]
    summary = dict(n=len(frame), blocks=len(blocks), grouping=group, estimate=point,
                   draws=draws, seed=seed, level=.975 if draws == 4000 else .95,
                   interval=np.percentile(draws_array, bounds).tolist())
    if endpoint == 'A':
        summary.update(annotated_n=int(frame.metabolic.sum()), peak_area_or_psm_fold_ratio=2 ** point)
    return summary, draws_array


def sensitivities(tables):
    a, a45, pellet, b, m = [tables[name] for name in ('blank', 'blank_45', 'blank_pellet',
                                                         'christiano', 'martin')]
    results = {'A': {}, 'B': {}}

    def add(endpoint, name, frame, **options):
        results[endpoint][name] = estimate(frame, endpoint, **options)[0]

    for label, frame in [('blank_45_soluble', a45), ('blank_40_pellet', pellet)]:
        add('A', label, frame)
    add('A', 'normalized_psm_response', a, response='psm_log2')
    add('A', 'adjust_external_protein_abundance', a, extras=['external_protein_log2'])
    add('A', 'omit_protein_sd', a, no_sd=True)
    add('A', 'omit_upper_blank_protein_decile', a.loc[a.protein_log2 < a.protein_log2.quantile(.9)])
    for pathway in ('amino', 'carbohydrate', 'lipid'):
        add('A', f'omit_{pathway}_metabolism', a.loc[a[pathway].eq(0)])
    add('A', 'chromosome_tiles', a, group='tile')
    for label, frame in [('blank_45', a45), ('blank_pellet', pellet)]:
        shared = a.index.intersection(frame.index)
        add('A', f'common_{label}_blank', a.loc[shared])
        add('A', f'common_{label}_{label}', frame.loc[shared])

    add('B', 'christiano_yu', b.loc[np.isfinite(b.yu_residual)], target='yu')
    add('B', 'martin_lawless', m)
    add('B', 'martin_yu', m.loc[np.isfinite(m.yu_residual)], target='yu')
    add('B', 'adjust_external_protein_abundance', b, extras=['external_protein_log2'])
    add('B', 'omit_upper_lawless_protein_decile',
        b.loc[b.lawless_protein_log2 < b.lawless_protein_log2.quantile(.9)])
    ribosomal = b.ribosome.eq(1) | b.name.str.match(r'^RP[LS]\d')
    add('B', 'omit_ribosomal_genes', b.loc[~ribosomal])
    add('B', 'omit_small_molecule_metabolism', b.loc[b.metabolic.eq(0)])
    add('B', 'strict_slope_cv', b.loc[b.slope_cv.le(.10)])
    add('B', 'chromosome_tiles', b, group='tile')
    shared = b.index.intersection(m.index)
    add('B', 'common_christiano_lawless', b.loc[shared])
    add('B', 'common_martin_lawless', m.loc[shared])
    return results


def compare_summary(observed, expected):
    assert observed.keys() == expected.keys()
    for key in ('estimate', 'interval', 'peak_area_or_psm_fold_ratio'):
        if key in observed:
            np.testing.assert_allclose(observed[key], expected[key], rtol=0, atol=1e-10)
    for key in ('n', 'blocks', 'grouping', 'draws', 'seed', 'level', 'annotated_n'):
        if key in observed:
            assert observed[key] == expected[key], (key, observed[key], expected[key])


def run_audit(run):
    started = time.monotonic(), time.process_time()
    source = run / 'inputs'
    prior = records(source / 'bio002-eligible.tsv')
    residuals = records(source / 'bio002-residuals.tsv')
    meta, left = gene_metadata(source)
    assert len(prior) == 624 and prior.index.equals(residuals.index)
    assert prior.block.equals(meta.loc[prior.index, 'block'])
    assert residuals.block.equals(prior.block)
    original_metabolic = prior.go_process.str.split(';').map(lambda row: 'small molecule metabolic process' in row)
    assert np.array_equal(original_metabolic, meta.loc[prior.index, 'metabolic'])
    blank, blank_flow = blank_cohorts(source, prior, meta)
    turnover, turnover_flow = degradation_cohorts(source, prior, meta, residuals)
    tables, flow = blank | turnover, blank_flow | turnover_flow
    evidence = {'cohorts': {name: audit_table(name, data, run, flow[name])
                            for name, data in tables.items()}}
    for name, summary in evidence['cohorts'].items():
        summary['exact_tile_boundary_genes'] = left.loc[tables[name].index][
            left.loc[tables[name].index].mod(100_000) == 0].index.tolist()
        saved = json.loads((run / 'eligibility.json').read_text())[name]
        for label, number in flow[name].items():
            assert number == saved.get(label, 0), (name, label, number)
        assert summary['n'] == saved['n'] and summary['blocks'] == saved['blocks']
        if name.startswith('blank'):
            assert summary['annotated_n'] == saved['metabolic']
        else:
            assert summary['yu_n'] == saved['yu_n']
    evidence['primary'] = {}
    primary_saved = json.loads((run / 'primary-bootstrap.json').read_text())
    reference = json.loads((run / 'results.json').read_text())
    for name, endpoint, seed in [('blank', 'A', 20261209), ('christiano', 'B', 20261210)]:
        summary, draws = estimate(tables[name], endpoint, draws=4000, seed=seed)
        compare_summary(summary, reference[endpoint]['primary'])
        np.testing.assert_allclose(draws, primary_saved[endpoint], rtol=0, atol=1e-10)
        summary['maximum_saved_draw_absolute_difference'] = float(abs(draws - primary_saved[endpoint]).max())
        evidence['primary'][endpoint] = summary
    evidence['sensitivity'] = sensitivities(tables)
    for endpoint, comparisons in evidence['sensitivity'].items():
        assert comparisons.keys() == reference[endpoint]['sensitivity'].keys()
        for label, summary in comparisons.items():
            compare_summary(summary, reference[endpoint]['sensitivity'][label])
    b = tables['christiano']
    m = tables['martin']
    arithmetic = m[['source_half_life_h_rep1', 'source_half_life_h_rep2']].mean(axis=1)
    evidence['diagnostics'] = {
        'strict_slope_cv_maximum': float(b.slope_cv.max()),
        'strict_slope_cv_excluded': int((~b.slope_cv.le(.10)).sum()),
        'martin_workbook_avg_differs_from_arithmetic_mean_n': int(
            (~np.isclose(m.source_half_life_h, arithmetic, rtol=1e-10, atol=1e-12)).sum()),
        'martin_workbook_avg_max_absolute_arithmetic_mean_difference_h': float(
            abs(m.source_half_life_h - arithmetic).max()),
        'martin_yu_common_christiano_gene_count': int(m.index.intersection(
            b.index).isin(m.index[np.isfinite(m.yu_residual)]).sum()),
    }
    a, b = evidence['primary'].values()
    evidence['replication_rules'] = {
        'A': bool(a['estimate'] >= .30 and a['interval'][0] > 0),
        'B': bool(b['estimate'] <= -.15 and b['interval'][1] < 0 and
                  all(evidence['sensitivity']['B'][label]['estimate'] < 0
                      for label in ('christiano_yu', 'martin_lawless'))),
    }
    evidence['runtime_seconds'] = {'wall': time.monotonic() - started[0],
                                   'process_cpu': time.process_time() - started[1]}
    return evidence


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run', type=Path)
    args = parser.parse_args()
    print(json.dumps(run_audit(args.run), indent=2, allow_nan=False))
