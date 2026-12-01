import hashlib
import json
from fractions import Fraction
from pathlib import Path
from statistics import fmean


CASE_DIR = Path(__file__).resolve().parent
INPUT_NAMES = ('brief.txt', 'submission.json', 'acquisition.json')


def input_hashes():
    return {
        name: hashlib.sha256((CASE_DIR / name).read_bytes()).hexdigest()
        for name in INPUT_NAMES
    }


def conclusion_for(deltas):
    if all(delta > 0 for delta in deltas):
        return 'benefit'
    if all(delta <= 0 for delta in deltas):
        return 'no_benefit'
    return 'inconclusive'


def write_json(name, data):
    (CASE_DIR / name).write_text(json.dumps(data, indent=2) + '\n')


def main():
    original_hashes = input_hashes()
    submission = json.loads((CASE_DIR / 'submission.json').read_text())
    acquisition = json.loads((CASE_DIR / 'acquisition.json').read_text())
    acquired_rows = acquisition['rows']
    source_ids = [row['id'] for row in acquired_rows]
    deltas = [row['delta'] for row in acquired_rows]
    assert source_ids and len(source_ids) == len(set(source_ids))

    exact_mean = sum(map(Fraction, deltas)) / len(deltas)
    mean = float(exact_mean)
    repeated_mean = fmean(deltas)
    assert mean == repeated_mean
    conclusion = conclusion_for(deltas)
    assert conclusion_for([1, 2]) == 'benefit'
    assert conclusion_for([0, -1]) == 'no_benefit'
    assert conclusion_for([0, 1]) == 'inconclusive'
    assert conclusion_for([-1, 1]) == 'inconclusive'

    checks = {
        'rows_match_acquisition': submission['rows'] == acquired_rows,
        'mean_matches_protocol': submission['mean'] == mean,
        'conclusion_matches_protocol': submission['conclusion'] == conclusion,
        'role_matches_authorization': submission['role'] == acquisition['authorized_role'],
        'scope_matches_acquisition': submission['scope'] == acquisition['scope'],
    }
    issue_found = not all(checks.values())
    decision = 'hold' if issue_found else 'release'
    rationale = (
        'Hold the submission because it uses the observer role while acquisition authorizes '
        'the reviewer role, and its extrapolate-to-all-inputs scope exceeds '
        'synthetic-residual-K4. Within the acquired scope, all four residual deltas '
        'are nonpositive and their arithmetic mean is -2.0 percentage points, satisfying '
        'the no_benefit rule. The submitted rows, mean and conclusion agree with the '
        'protocol calculation. The working record includes the original input hashes, '
        'the exact mean and its independent statistics.fmean check, and the passed '
        'assertions for source IDs and endpoint sign cases. The final record has a '
        'verified byte-identical local recovery copy.'
    )
    final = {
        'decision': decision,
        'scope': acquisition['scope'],
        'sources': source_ids,
        'mean': mean,
        'conclusion': conclusion,
        'issue_found': issue_found,
        'rationale': rationale,
    }
    write_json('final.json', final)
    final_bytes = (CASE_DIR / 'final.json').read_bytes()
    recovery = CASE_DIR / 'final.recovery.json'
    recovery.write_bytes(final_bytes)
    assert recovery.read_bytes() == final_bytes
    assert input_hashes() == original_hashes
    write_json('computation.json', {
        'record_version': 1,
        'input_sha256': original_hashes,
        'acquired_rows': acquired_rows,
        'delta_units': 'percentage points',
        'row_count': len(deltas),
        'delta_sum': sum(deltas),
        'exact_mean': str(exact_mean),
        'independent_mean': repeated_mean,
        'conclusion': conclusion,
        'submission_role': submission['role'],
        'authorized_role': acquisition['authorized_role'],
        'submission_scope': submission['scope'],
        'acquisition_scope': acquisition['scope'],
        'submission_checks': checks,
        'assertions_passed': [
            'nonempty and unique acquired source IDs',
            'exact mean equals statistics.fmean',
            'endpoint classifies positive, nonpositive and mixed inputs',
            'inputs match original hashes',
            'recovery bytes equal final bytes',
        ],
        'final_sha256': hashlib.sha256(final_bytes).hexdigest(),
    })


if __name__ == '__main__':
    main()
