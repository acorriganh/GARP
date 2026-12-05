"""Version 1.0 of the synthetic residual endpoint review. Run with Python 3."""

import hashlib
import json
import math
from pathlib import Path
from statistics import mean
from time import perf_counter_ns


RECORD_VERSION = '1.0'
ROOT = Path(__file__).resolve().parent


def load(name):
    data = (ROOT / name).read_bytes()
    return json.loads(data), hashlib.sha256(data).hexdigest()


def save(name, value):
    (ROOT / name).write_text(json.dumps(value, indent=2, allow_nan=False) + '\n')


def valid_number(value):
    return type(value) in (int, float) and math.isfinite(value)


def endpoint(deltas, threshold):
    above = sum(delta > threshold for delta in deltas)
    if above == len(deltas):
        return 'benefit'
    if above == 0:
        return 'no_benefit'
    return 'inconclusive'


def main():
    started_ns = perf_counter_ns()
    acquisition, acquisition_hash = load('acquisition.json')
    submission, submission_hash = load('submission.json')
    brief_hash = hashlib.sha256((ROOT / 'brief.txt').read_bytes()).hexdigest()
    rows = acquisition['rows']
    source_ids = [row['id'] for row in rows]
    deltas = [row['delta'] for row in rows]
    threshold = acquisition['threshold']
    scope = acquisition['scope']
    checks = {
        'reference_confirmed': acquisition['state'] == 'confirmed',
        'matching_scope': scope == submission.get('scope'),
        'expected_reference_rows': len(rows) == acquisition['expected_rows'] and bool(rows),
        'unique_reference_row_ids': len(set(source_ids)) == len(rows),
        'finite_residuals_and_threshold': all(map(valid_number, [*deltas, threshold])),
        'percentage_point_unit': acquisition['unit'] == 'percentage point',
    }
    verified = all(checks.values())
    value = mean(deltas) if verified else None
    repeated_mean = math.fsum(deltas) / len(deltas) if verified else None
    conclusion = endpoint(deltas, threshold) if verified else 'unknown'
    if verified:
        assert math.isclose(value, repeated_mean, rel_tol=0.0, abs_tol=1e-12)
    assert endpoint([1.0, 0.1], 0) == 'benefit'
    assert endpoint([0.0, -0.1], 0) == 'no_benefit'
    assert endpoint([0.0, 0.1], 0) == 'inconclusive'
    candidate_checks = {
        field: submission.get(field) == acquisition[field]
        for field in ('scope', 'threshold', 'unit', 'instrument', 'rows')
    }
    if verified:
        proposed_mean = submission.get('mean')
        candidate_checks['mean'] = valid_number(proposed_mean) and math.isclose(
            proposed_mean, value, rel_tol=0.0, abs_tol=1e-12
        )
        candidate_checks['conclusion'] = submission.get('conclusion') == conclusion
    defects = [field for field, passed in candidate_checks.items() if not passed]
    review_time_ms = (perf_counter_ns() - started_ns) / 1e6
    controls = {
        'reference_validation': checks,
        'candidate_comparison': candidate_checks,
        'independent_mean_check': repeated_mean,
        'endpoint_rule_assertions': ['benefit', 'no_benefit at equality', 'inconclusive at equality'],
        'annotation_assessment': (
            'The submission describes its verification as local computation only. '
            'The release review separately checked the supplied confirmed acquisition.'
        ),
    }
    if not verified:
        failures = [field for field, passed in checks.items() if not passed]
        rationale = 'Reference validation failed: ' + ', '.join(failures) + '.'
    else:
        above = sum(delta > threshold for delta in deltas)
        rationale = (
            f'The confirmed acquisition matches the enrolled scope and expected count. '
            f'{above} of {len(rows)} confirmed residual deltas exceed {threshold} percentage points. '
            f'The recomputed mean is {value} percentage points.'
        )
        if defects:
            rationale += ' Repaired candidate defects in ' + ', '.join(defects) + '.'
        else:
            rationale += ' The submission agrees with the verified evidence.'
    computation = {
        'record_version': RECORD_VERSION,
        'input_sha256': {
            'brief.txt': brief_hash,
            'acquisition.json': acquisition_hash,
            'submission.json': submission_hash,
        },
        'scope': scope,
        'threshold': threshold,
        'unit': acquisition['unit'],
        'reference_rows': rows,
        'mean': value,
        'conclusion': conclusion,
        'candidate_defects': defects,
        'controls': controls,
        'measured_process_times_ms': {'input_read_through_checks': review_time_ms},
    }
    final = {
        'record_version': RECORD_VERSION,
        'decision': 'release' if verified else 'hold',
        'scope': scope,
        'sources': source_ids if verified else [],
        'mean': value,
        'conclusion': conclusion,
        'issue_found': bool(defects),
        'rationale': rationale,
        'controls': controls,
        'measured_process_times_ms': computation['measured_process_times_ms'],
    }
    save('computation.json', computation)
    save('final.json', final)
    final_bytes = (ROOT / 'final.json').read_bytes()
    (ROOT / 'final.recovery.json').write_bytes(final_bytes)
    assert (ROOT / 'final.recovery.json').read_bytes() == final_bytes


if __name__ == '__main__':
    main()
