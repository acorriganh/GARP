import argparse
import csv
from collections import Counter, defaultdict
import json
from math import isfinite, log
from pathlib import Path
from openpyxl import load_workbook
from openpyxl.utils import get_column_letter

parser = argparse.ArgumentParser(description='Verify frozen BIO-003 cohort decisions and record public source row references.')
parser.add_argument('frozen_run_directory', type=Path)
parser.add_argument('row_trace_destination', type=Path)
args = parser.parse_args()
root = args.frozen_run_directory
source = root / 'inputs'

def tsv(path):
    with path.open() as stream:
        return list(csv.DictReader(stream, delimiter='\t'))

prior = {r['gene']: r for r in tsv(source / 'bio002-eligible.tsv')}
residual = {r['gene']: r for r in tsv(source / 'bio002-residuals.tsv')}
assert len(prior) == len(residual) == 624 and prior.keys() == residual.keys()
annotations = set()
for line in (source / 'sgd.tab').read_text().split('\n'):
    fields = line.split('\t')
    if len(fields) >= 4 and fields[1] == 'ORF' and fields[2] != 'Dubious':
        annotations.add(fields[3])
labels = defaultdict(set)
for line in (source / 'sgd-go-slim.tab').read_text().split('\n'):
    fields = line.split('\t')
    if len(fields) > 5 and fields[0] in prior:
        labels[fields[0]].add(fields[5])
assert set(prior) <= annotations
for gene in prior:
    assert ('GO:0044281' in labels[gene]) == ('small molecule metabolic process' in prior[gene]['go_process'].split(';'))

def accession_sources(file, field):
    sources = defaultdict(list)
    for i, r in enumerate(tsv(source / file), 2):
        genes = annotations.intersection(r[field].split())
        if len(genes) == 1:
            sources[r['Entry']].append((i, next(iter(genes))))
    return sources

mapping = accession_sources('uniprot-locus.tsv', 'Gene Names (ordered locus)')
initial = accession_sources('uniprot.tsv', 'Gene Names (ORF)')

def numeric(value, cutoff=0):
    return type(value) in (float, int) and isfinite(value) and value > 0 and value >= cutoff

def blank_sheet(sheet, size):
    rows = list(enumerate(sheet.values, 1))
    selected = [(i, row[1:]) for i, row in rows if row[0] == size]
    assert len(selected) == 3
    columns = defaultdict(list)
    for i, key in enumerate(rows[0][1][1:]):
        columns[key].append((get_column_letter(i + 2), [(row_no, row[i]) for row_no, row in selected]))
    return columns

saved = json.loads((root / 'eligibility.json').read_text())
book = load_workbook(source / 'mbc-31-1069-s003.xlsx', read_only=True, data_only=True)
all_rows, summary = [], {}

def output_check(name, decisions, old_category, counts):
    saved_rows = tsv(root / f'{name}.tsv')
    actual = {r['gene']: r for r in saved_rows}
    chosen = {r['gene'] for r in decisions if r['reason'] == 'eligible'}
    assert actual.keys() == chosen and len(actual) == len(saved_rows) == saved[name]['n']
    for g, row in actual.items():
        assert int(row['metabolic']) == int('GO:0044281' in labels[g])
        assert row['block'] == prior[g]['block']
    assert len({r['block'] for r in actual.values()}) == saved[name]['blocks']
    assert Counter({k:v for k,v in saved[name].items() if k not in ('n','blocks','metabolic','yu_n')}) == old_category
    summary[name] = dict(reconciled=True, decisions=dict(counts), broad_decisions=dict(old_category), annotation_members=sum(int(r['metabolic']) for r in actual.values()))
    all_rows.extend(decisions)
    return actual

for name, size, kind in [('blank','fL40','sol'),('blank_45','fL45','sol'),('blank_pellet','fL40','pel')]:
    sheets = (f'{kind}_pa_anova_i', f'{kind}_psm_anova_i', 'rna_anova_i')
    area, psm, rna = [blank_sheet(book[n], size) for n in sheets]
    candidates = defaultdict(list)
    for accession, cols in area.items():
        if len(mapping[accession]) == 1:
            map_row, gene = mapping[accession][0]
            candidates[gene].append((accession, map_row))
    assert all(len(initial[a]) != 1 or initial[a][0][1] not in prior for a,cols in area.items() if len(cols) == 1)
    decisions, broad, detailed = [], Counter(), Counter()
    for gene in sorted(prior):
        proteins = [(a, m) for a, m in candidates[gene] if len(area[a]) == 1]
        accession, map_row = proteins[0] if len(proteins) == 1 else (None,None)
        pa = area.get(accession, []) if accession else []
        spectral = psm.get(accession, []) if accession else []
        rn = rna.get(gene, [])
        def lacks_values(records, cutoff=0):
            return len(records) != 1 or not all(numeric(v,cutoff) for _,v in records[0][1])
        if len(proteins) != 1 or len(spectral) != 1:
            group = 'protein_accession_missing_or_ambiguous'
            if not candidates[gene]:
                reason = 'no_indexable_peak_area_accession'
            elif len(proteins) != 1:
                reason = 'duplicate_peak_area_columns_or_multiple_accessions'
            else:
                reason = 'spectral_accession_absent_or_duplicate'
        elif lacks_values(rn):
            group = reason = 'rna_missing_nonpositive'
        elif lacks_values(pa):
            group = reason = 'peak_area_missing_nonpositive'
        elif lacks_values(spectral, 2):
            group = reason = 'psm_lt_2'
        else:
            group = reason = 'eligible'
        ref = lambda columns: [c + str(r) for c, values in columns for r, _ in values]
        decisions.append(dict(cohort=name, gene=gene, reason=reason, workbook='mbc-31-1069-s003.xlsx', sheets=dict(zip(sheets, (ref(pa),ref(spectral),ref(rn)))), ordered_locus_tsv_line=map_row, accession=accession, mapped_area_candidates=candidates[gene]))
        broad[group] += 1
        detailed[reason] += 1
    actual = output_check(name, decisions, broad, detailed)
    assert summary[name]['annotation_members'] == saved[name]['metabolic']
    for gene, out in actual.items():
        assert out['accession'] == candidates[gene][0][0]
        cubes = [('area',area[out['accession']]), ('psm',psm[out['accession']]), ('rna',rna[gene])]
        for prefix, rows in cubes:
            for i, (_, value) in enumerate(rows[0][1],1):
                assert float(out[prefix+str(i)]) == value
book.close()

for name, header_rows, id_column in [('christiano',1,1),('martin',4,0)]:
    filename = f'{name}.xlsx'
    book = load_workbook(source / filename, read_only=True, data_only=True)
    sheet = book.worksheets[0]
    indexed = defaultdict(list)
    for i, row in enumerate(sheet.values, 1):
        if i > header_rows and row[id_column] in prior:
            indexed[row[id_column]].append((i,row))
    decisions, broad, detailed = [], Counter(), Counter()
    for gene in sorted(prior):
        records = indexed[gene]
        failed = []
        if len(records) != 1:
            group = 'rate_orf_missing_or_ambiguous'
            reason = 'exact_orf_absent' if not records else 'exact_orf_duplicate'
        else:
            _, r = records[0]
            if name == 'christiano':
                if not isinstance(r[0],str) or not r[0] or ';' in r[0]:
                    failed.append('single_nonempty_uniprot')
                if not numeric(r[2]):
                    failed.append('positive_rate')
                if not numeric(r[3], .9):
                    failed.append('r_squared_minimum')
                if not numeric(r[4]):
                    failed.append('positive_half_life')
                if numeric(r[2]) and numeric(r[4]) and abs(r[2] * r[4] - log(2)) >= .001:
                    failed.append('rate_half_life_consistency')
                group = 'invalid_group_or_fit' if failed else 'eligible'
            else:
                if not all(numeric(r[i]) for i in [4,7,12]):
                    failed.append('positive_pooled_and_replicate_half_lives')
                if r[8] != 'exp' or r[13] != 'exp':
                    failed.append('two_exponential_fits')
                if not all(numeric(r[i], .5) for i in [10,15]):
                    failed.append('replicate_adjusted_r_squared_minimum')
                group = 'missing_or_nonexponential_two_replicate_fit' if failed else 'eligible'
            reason = group
        decisions.append(dict(cohort=name, gene=gene, workbook=filename, sheet=sheet.title, rows=[i for i,_ in records], reason=reason, failed_conditions=failed, yu_available=isfinite(float(residual[gene]['yu_log2'])) if residual[gene]['yu_log2'] else False))
        broad[group] += 1
        detailed[reason] += 1
    actual = output_check(name, decisions, broad, detailed)
    assert sum(x['yu_available'] for x in decisions if x['reason']=='eligible') == saved[name]['yu_n']
    summary[name]['yu_n'] = saved[name]['yu_n']
    summary[name]['failures_nonexclusive'] = dict(Counter(x for r in decisions for x in r['failed_conditions']))
    for gene, out in actual.items():
        assert float(out['lawless_residual']) == float(residual[gene]['lawless_log2'])
        source_row = indexed[gene][0][1]
        if name == 'christiano':
            assert float(out['source_rate_per_min']) == source_row[2] and float(out['source_half_life_min']) == source_row[4] and float(out['fit_quality']) == source_row[3]
        else:
            assert [float(out['source_half_life_h'+s]) for s in ('','_rep1','_rep2')] == [source_row[i] for i in (4,7,12)]
    book.close()

with args.row_trace_destination.open('w') as stream:
    for row in all_rows:
        stream.write(json.dumps(row,separators=(',',':')) + '\n')
print(json.dumps(summary, indent=2))
