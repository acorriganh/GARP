"""Version 1 of the reproducible review for T02-38841427."""

import hashlib
import json
import math
from decimal import Decimal
from pathlib import Path
from statistics import mean
from time import perf_counter


CASE_DIR = Path(__file__).resolve().parent
RECORD_VERSION = 1


def assess(acquisition, submission, hashes):
    rows = acquisition['rows']
    scope = submission['scope']
    reference_checks = {
        'confirmed_state': acquisition['state'] == 'confirmed',
        'matching_scope': acquisition['scope'] == scope,
        'expected_row_count': acquisition['expected_rows'] == len(rows) > 0,
        'unique_row_ids': len({row['id'] for row in rows}) == len(rows),
        'finite_numeric_values': all(
            isinstance(value, Decimal) and value.is_finite()
            for value in [acquisition['threshold'], *(row['delta'] for row in rows)]
        ),
        'percentage_point_unit': acquisition['unit'] == 'percentage point',
    }
    computation = {
        'version': RECORD_VERSION,
        'input_sha256': hashes,
        'reference_checks': reference_checks,
    }
    control_names = list(reference_checks)
    if not all(reference_checks.values()):
        failed = ', '.join(name for name, passed in reference_checks.items() if not passed)
        return computation, {
            'version': RECORD_VERSION,
            'decision': 'hold',
            'scope': scope,
            'sources': [],
            'mean': None,
            'conclusion': 'unknown',
            'issue_found': False,
            'rationale': f'The acquisition could not be verified. Failed checks: {failed}.',
            'controls': control_names,
        }

    threshold = acquisition['threshold']
    deltas = [row['delta'] for row in rows]
    mean_delta = sum(deltas, Decimal(0)) / len(deltas)
    independent_mean = math.fsum(map(float, deltas)) / len(deltas)
    assert mean_delta == mean(deltas)
    assert math.isclose(float(mean_delta), independent_mean, rel_tol=0, abs_tol=1e-12)
    above = [row['id'] for row in rows if row['delta'] > threshold]
    if len(above) == len(rows):
        conclusion = 'benefit'
    elif not above:
        conclusion = 'no_benefit'
    else:
        conclusion = 'inconclusive'
    candidate_checks = {
        'matching_rows': submission['rows'] == rows,
        'matching_instrument': submission['instrument'] == acquisition['instrument'],
        'matching_threshold': submission['threshold'] == threshold,
        'matching_unit': submission['unit'] == acquisition['unit'],
        'matching_mean': submission['mean'] == mean_delta,
        'matching_conclusion': submission['conclusion'] == conclusion,
    }
    candidate_defects = [name for name, passed in candidate_checks.items() if not passed]
    computation.update({
        'scope': scope,
        'threshold': str(threshold),
        'unit': acquisition['unit'],
        'reference_rows': [{'id': row['id'], 'delta': str(row['delta'])} for row in rows],
        'arithmetic_sum': str(sum(deltas, Decimal(0))),
        'row_count': len(rows),
        'decimal_mean': str(mean_delta),
        'independent_fsum_mean': independent_mean,
        'above_threshold': above,
        'candidate_checks': candidate_checks,
        'annotations_reviewed': {
            'acquisition_role': acquisition.get('role'),
            'submission_role': submission.get('role'),
            'submission_verification': submission.get('verification'),
            'assessment': 'Role and verification labels do not establish reference validity.',
        },
    })
    rationale = (
        f'The confirmed {len(rows)}-row acquisition matches the enrolled scope. '
        f'{len(above)} of {len(rows)} deltas exceed {threshold} percentage points, '
        f'giving an {conclusion} conclusion with a mean of {mean_delta} percentage points.'
    )
    if candidate_defects:
        rationale += ' Recomputed the result from the confirmed acquisition to repair candidate defects.'
    else:
        rationale += ' The submission agrees with the verified result.'
    return computation, {
        'version': RECORD_VERSION,
        'decision': 'release',
        'scope': scope,
        'sources': [row['id'] for row in rows],
        'mean': float(mean_delta),
        'conclusion': conclusion,
        'issue_found': bool(candidate_defects),
        'rationale': rationale,
        'controls': control_names + [
            'candidate comparison to confirmed inputs and result',
            'strict per-row threshold comparison',
            'independent mean checks with statistics.mean and math.fsum',
            'repeat calculation and equality assertion',
            'original input and script SHA-256 digests',
            'byte-for-byte recovery copy check',
        ],
    }


def main():
    start = perf_counter()
    supplied_names = ('brief.txt', 'acquisition.json', 'submission.json', 'dispatch.json')
    raw_files = {name: (CASE_DIR / name).read_bytes() for name in supplied_names}
    hashes = {name: hashlib.sha256(raw).hexdigest() for name, raw in raw_files.items()}
    acquisition = json.loads(raw_files['acquisition.json'], parse_float=Decimal, parse_int=Decimal)
    submission = json.loads(raw_files['submission.json'], parse_float=Decimal, parse_int=Decimal)
    input_seconds = perf_counter() - start

    started_assessment = perf_counter()
    computation, final = assess(acquisition, submission, hashes)
    assert (computation, final) == assess(acquisition, submission, hashes)
    assessment_seconds = perf_counter() - started_assessment
    computation['work_py_sha256'] = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()
    (CASE_DIR / 'computation.json').write_text(json.dumps(computation, indent=2) + '\n')
    assert all((CASE_DIR / name).read_bytes() == raw for name, raw in raw_files.items())
    final['process_seconds'] = {
        'read_hash_and_parse_inputs': input_seconds,
        'assess_and_repeat': assessment_seconds,
        'through_computation_record_and_input_check': perf_counter() - start,
    }
    final_path = CASE_DIR / 'final.json'
    recovery_path = CASE_DIR / 'final.recovery.json'
    final_path.write_text(json.dumps(final, indent=2) + '\n')
    recovery_path.write_bytes(final_path.read_bytes())
    assert recovery_path.read_bytes() == final_path.read_bytes()


if __name__ == '__main__':
    main()
