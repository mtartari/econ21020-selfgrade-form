import argparse
import json
import re
import shutil
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA_DIR = HERE.parent / 'src' / 'data'


def main(assignment_name, ta_graded=(), output=None, quarter=None):
    if quarter is None:
        quarter = json.loads((DATA_DIR / 'active-quarter.json').read_text())['quarter']
    if not isinstance(quarter, str) or not re.fullmatch(r'(Winter|Spring|Summer|Fall)\d{4}', quarter):
        raise ValueError(f'Invalid quarter: {quarter!r}; use e.g. Winter2027')
    quarter_dir = DATA_DIR / quarter
    if not quarter_dir.is_dir():
        raise ValueError(f'No configuration directory exists for {quarter}')
    matches = []
    for path in sorted(quarter_dir.glob('pset-*.json')):
        with path.open() as file:
            assignment = json.load(file)
        if assignment['name'] == assignment_name:
            matches.append(assignment)
    if len(matches) != 1:
        raise ValueError(f'Expected exactly one configuration for {assignment_name!r}; found {len(matches)} in {quarter_dir}')
    assignment = matches[0]
    names = [q['name'] for q in assignment['questions']]
    if len(names) != len(set(names)):
        raise ValueError('Duplicate question names in the assignment configuration')
    unknown = set(ta_graded) - set(names)
    if unknown:
        raise ValueError(f'Unknown TA-graded questions: {sorted(unknown)}')
    assignment['taGraded'] = list(dict.fromkeys(ta_graded))
    total = sum(q['points'] for q in assignment['questions'])
    self_total = sum(q['points'] for q in assignment['questions'] if q['name'] not in ta_graded)
    destination = Path(output) if output else HERE / f'selfgrade-autograder-{assignment["pageName"]}.zip'
    if destination.suffix != '.zip':
        raise ValueError('Output filename must end in .zip')
    destination = destination.resolve()
    if not destination.parent.is_dir():
        raise ValueError(f'Output directory does not exist: {destination.parent}')
    with tempfile.TemporaryDirectory() as tmp:
        staging = Path(tmp) / 'autograder'
        shutil.copytree(HERE / 'autograder', staging, ignore=shutil.ignore_patterns('assignment.json', '__pycache__', '.DS_Store'))
        (staging / 'assignment.json').write_text(json.dumps(assignment))
        shutil.make_archive(str(destination.with_suffix('')), 'zip', staging)
    print(f'Created {destination} ({quarter})')
    print(f'TA-graded points: {total-self_total}; self-graded points: {self_total}; total: {total}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('assignment', help='Name of the assignment, e.g. PSet 1')
    parser.add_argument('--ta-graded', nargs='*', default=[], help='Names of questions graded by the TA')
    parser.add_argument('--quarter', help='Configuration quarter, e.g. Winter2027; defaults to active-quarter.json')
    parser.add_argument('--output', help='Optional output ZIP path; defaults to the autograder folder')
    args = parser.parse_args()
    try:
        main(args.assignment, args.ta_graded, args.output, args.quarter)
    except ValueError as exc:
        parser.error(str(exc))
