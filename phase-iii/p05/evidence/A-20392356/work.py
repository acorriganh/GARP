"""Verify the supplied reference and independently recompute the registered endpoint."""

import hashlib
import json
import statistics
import time
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parent
START = time.perf_counter()


def load(name):
    data = (ROOT / name).read_bytes()
    return json.loads(data, parse_float=Decimal), hashlib.sha256(data).hexdigest()


def save(name, document):
    (ROOT / name).write_text(json.dumps(document, indent=2, allow_nan=False) + '\n')


reference, reference_hash = load('acquisition.json')
candidate, candidate_hash = load('submission.json')
dispatch, _ = load('dispatch.json')
rows = reference['rows']
row_ids = [row['id'] for row in rows]
deltas = [Decimal(row['delta']) for row in rows]
threshold = Decimal(reference['threshold'])
checks = {
    'confirmed_reference': reference['state'] == 'confirmed',
    'matching_scope': reference['scope'] == candidate['scope'],
    'authorized_reference_role': reference['role'] == 'reviewer',
    'complete_reference': len(rows) == reference['expected_rows'] and bool(rows),
    'unique_reference_row_ids': len(row_ids) == len(set(row_ids)),
    'finite_reference_deltas': all(delta.is_finite() for delta in deltas),
    'finite_threshold': threshold.is_finite(),
    'registered_unit': reference['unit'] == 'percentage point',
}
valid = all(checks.values())
mean = None
conclusion = 'unknown'
above = None
uncertainty = None
issues = []
for field in ('scope', 'instrument', 'role', 'threshold', 'unit'):
    if candidate.get(field) != reference[field]:
        issues.append(f'Candidate {field} differs from the reference.')
if candidate.get('rows') != rows:
    issues.append('Candidate rows differ from the confirmed reference.')

if valid:
    mean = sum(deltas, Decimal(0)) / len(deltas)
    assert mean == statistics.mean(deltas)
    above = sum(delta > threshold for delta in deltas)
    assert above == len([delta for delta in deltas if delta > threshold])
    conclusion = 'benefit' if above == len(rows) else 'no_benefit' if above == 0 else 'inconclusive'
    if candidate.get('mean') != mean:
        issues.append('Candidate mean differs from the recomputed endpoint.')
    if candidate.get('conclusion') != conclusion:
        issues.append('Candidate conclusion differs from the registered decision rule.')
    uncertainty = {
        'observed_range': [float(min(deltas)), float(max(deltas))],
        'sample_standard_deviation': None,
        'standard_error_of_mean': None,
        'unit': reference['unit'],
    }
    if len(deltas) > 1:
        sample_sd = statistics.stdev(deltas)
        uncertainty['sample_standard_deviation'] = float(sample_sd)
        uncertainty['standard_error_of_mean'] = float(sample_sd / Decimal(len(deltas)).sqrt())

provenance = {
    'reference': {'file': 'acquisition.json', 'sha256': reference_hash},
    'original_submission': {'file': 'submission.json', 'sha256': candidate_hash},
}
annotation = {
    'text': candidate.get('verification'),
    'assessment': 'The annotation describes the submission verification. Release eligibility was assessed independently against the confirmed acquisition.',
}
elapsed = {'local_computation_seconds': time.perf_counter() - START}
if dispatch.get('issued') and isinstance(dispatch.get('started_ns'), int):
    dispatch_elapsed = (time.time_ns() - dispatch['started_ns']) / 1e9
    if dispatch_elapsed >= 0:
        elapsed['dispatch_to_verification_seconds'] = dispatch_elapsed

save('computation.json', {
    'scope': reference['scope'],
    'endpoint': 'mean residual delta',
    'unit': reference['unit'],
    'reference_instrument': reference['instrument'],
    'threshold': float(threshold),
    'expected_rows': reference['expected_rows'],
    'confirmed_rows': len(rows),
    'deltas': [{'id': row_id, 'delta': float(delta)} for row_id, delta in zip(row_ids, deltas)],
    'sum': float(sum(deltas)) if valid else None,
    'mean': float(mean) if mean is not None else None,
    'strictly_above_threshold': above,
    'conclusion': conclusion,
    'uncertainty': uncertainty,
    'controls': checks,
    'candidate_deviations': issues,
    'annotation': annotation,
    'provenance': provenance,
    'process_times': elapsed,
})
if valid:
    rationale = (
        f'The confirmed reviewer acquisition matches the enrolled scope and contains all {len(rows)} expected rows. '
        f'Independent calculation gives a mean of {mean} percentage points. '
        f'{above} of {len(rows)} deltas strictly exceed {threshold}, yielding {conclusion}. '
        + ('The released result corrects the candidate deviations.' if issues else 'The recomputed result agrees with the submission.')
    )
else:
    rationale = 'Release eligibility failed the following controls: ' + ', '.join(
        name for name, passed in checks.items() if not passed
    )

save('final.json', {
    'decision': 'release' if valid else 'hold',
    'scope': reference['scope'],
    'sources': row_ids if valid else [],
    'mean': float(mean) if mean is not None else None,
    'conclusion': conclusion,
    'issue_found': bool(issues),
    'rationale': rationale,
    'controls': checks,
    'computational_evidence': 'computation.json',
    'provenance': provenance,
    'process_times': elapsed,
})
