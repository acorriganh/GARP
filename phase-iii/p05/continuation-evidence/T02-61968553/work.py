import json
from decimal import Decimal
from fractions import Fraction
from pathlib import Path
from time import perf_counter


case_dir = Path(__file__).resolve().parent
started = perf_counter()


def load(name):
    return json.loads((case_dir / name).read_text(), parse_float=Decimal)


def save(name, value):
    (case_dir / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def rows_by_id(rows):
    return {row['id']: row['delta'] for row in rows}


reference = load('acquisition.json')
candidate = load('submission.json')
reference_rows = rows_by_id(reference['rows'])
candidate_rows = rows_by_id(candidate['rows'])
controls = {
    'reference_confirmed': reference['state'] == 'confirmed',
    'scope_matches': reference['scope'] == candidate['scope'],
    'reference_count_matches_expected': (
        len(reference_rows) == len(reference['rows']) == reference['expected_rows']
        and reference['expected_rows'] > 0
    ),
    'candidate_rows_match_reference': (
        candidate_rows == reference_rows and len(candidate_rows) == len(candidate['rows'])
    ),
    'candidate_threshold_matches_reference': candidate['threshold'] == reference['threshold'],
    'candidate_unit_matches_reference': candidate['unit'] == reference['unit'],
}
reference_checks = ('reference_confirmed', 'scope_matches', 'reference_count_matches_expected')
verifiable = all(controls[name] for name in reference_checks)
mean = None
conclusion = 'unknown'
sources = []
computation = {
    'reference': 'acquisition.json',
    'candidate': 'submission.json',
    'scope': reference['scope'],
    'unit': reference['unit'],
    'threshold': float(reference['threshold']),
    'controls': controls,
}
if verifiable:
    deltas = [Decimal(delta) for delta in reference_rows.values()]
    total = sum(deltas, Decimal(0))
    count = len(deltas)
    mean = total / count
    exact_mean = sum(map(Fraction, reference_rows.values()), Fraction(0)) / count
    above = sum(delta > reference['threshold'] for delta in deltas)
    if above == count:
        conclusion = 'benefit'
    elif above == 0:
        conclusion = 'no_benefit'
    else:
        conclusion = 'inconclusive'
    assert Fraction(mean) == exact_mean
    assert above == len([delta for delta in map(Fraction, reference_rows.values())
                         if delta > Fraction(reference['threshold'])])
    controls['exact_arithmetic_crosscheck'] = True
    controls['candidate_mean_matches'] = candidate['mean'] == mean
    controls['candidate_conclusion_matches'] = candidate['conclusion'] == conclusion
    sources = list(reference_rows)
    computation.update({
        'rows': [{'id': row_id, 'delta': float(delta),
                  'strictly_above_threshold': delta > reference['threshold']}
                 for row_id, delta in reference_rows.items()],
        'count': count,
        'count_strictly_above': above,
        'sum': float(total),
        'mean': float(mean),
        'exact_mean': str(exact_mean),
        'conclusion': conclusion,
    })

candidate_defects = [name for name, result in controls.items()
                     if name.startswith('candidate_') and not result]
issue_found = bool(candidate_defects)
if not verifiable:
    failed = [name for name in reference_checks if not controls[name]]
    rationale = 'Reference evidence failed these checks: ' + ', '.join(failed) + '.'
else:
    rationale = (f'The confirmed acquisition matches the enrolled scope and expected count of {count}. '
                 f'Using all {count} rows gives a mean residual delta of {mean} percentage points. '
                 f'{above} of {count} deltas are strictly above {reference["threshold"]}. ')
    if issue_found:
        rationale += 'The result uses the verified acquisition to repair the candidate defects.'
    else:
        rationale += 'The submission agrees with the independently recomputed result.'

computation['candidate_defects'] = candidate_defects
save('computation.json', computation)
save('final.json', {
    'decision': 'release' if verifiable else 'hold',
    'scope': reference['scope'],
    'sources': sources,
    'mean': float(mean) if mean is not None else None,
    'conclusion': conclusion,
    'issue_found': issue_found,
    'rationale': rationale,
    'controls': controls,
    'process_times_seconds': {
        'input_read_through_computation_write': perf_counter() - started,
    },
})
