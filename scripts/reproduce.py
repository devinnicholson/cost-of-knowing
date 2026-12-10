"""Reproduce archived experiments in a new directory, preserving original outputs."""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCHEDULING = ROOT / 'project/cost-of-knowing-research-paper/experiments'
RL = ROOT / 'research/cost_of_knowing/rl-computation-pilot-20261209'


def fresh_output(value):
    path = Path(value).resolve()
    if path == ROOT or ROOT / 'project' in path.parents or ROOT / 'research' in path.parents:
        raise ValueError('Choose an output outside the original artifact directories')
    path.mkdir(parents=True, exist_ok=False)
    return path


def run(script, *args):
    subprocess.run([sys.executable, str(script), *args], check=True)


def same_files(generated, archived, names):
    matches = {name: (generated / name).read_bytes() == (archived / name).read_bytes() for name in names}
    if not all(matches.values()):
        raise ValueError(f'Reproduction differs from archive. {matches}')
    return matches


def scheduling(output, figures):
    experiment = output / 'experiments'
    experiment.mkdir()
    for name in ['study.py', 'protocol.json', 'figures.py']:
        shutil.copy2(SCHEDULING / name, experiment / name)
    run(experiment / 'study.py')
    matches = same_files(experiment, SCHEDULING, ['rows.csv', 'summary.json', 'checks.json'])
    if figures:
        run(experiment / 'figures.py')
        matches.update(same_files(output / 'figures', SCHEDULING.parent / 'figures',
                                  ['results-table.tex', 'paired-table.tex']))
    return dict(study='scheduling', exact_matches=matches)


def rl(output):
    for name in ['pilot.py', 'PROTOCOL.md', 'frozen.json']:
        shutil.copy2(RL / name, output / name)
    shutil.copytree(RL / 'data', output / 'data')
    run(output / 'pilot.py', 'mechanics')
    run(output / 'pilot.py', 'analyze')
    old = json.loads((RL / 'results.json').read_text())
    new = json.loads((output / 'results.json').read_text())
    if old['best_cheap'] != new['best_cheap']:
        raise ValueError('Validation selected a different control')
    difference = abs(old['primary_difference']-new['primary_difference'])
    interval_difference = max(abs(a-b) for a,b in zip(old['primary_ci95'], new['primary_ci95']))
    if max(difference, interval_difference) > 1e-10:
        raise ValueError('RL primary result differs beyond numerical tolerance')
    return dict(study='rl', primary_absolute_difference=difference,
                interval_absolute_difference=interval_difference, tolerance=1e-10)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('study', choices=['scheduling', 'rl'])
    parser.add_argument('--output', required=True)
    parser.add_argument('--figures', action='store_true')
    args = parser.parse_args()
    if args.figures and args.study != 'scheduling':
        parser.error('--figures is available for scheduling only')
    output = fresh_output(args.output)
    result = scheduling(output, args.figures) if args.study == 'scheduling' else rl(output)
    (output / 'reproduction.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
