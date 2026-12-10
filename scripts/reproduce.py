"""Reproduce archived experiments in a new directory, preserving original outputs."""
from pathlib import Path
import argparse
import json
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
SCHEDULING = ROOT / 'experiments'


def fresh_output(value):
    path = Path(value).resolve()
    protected = [ROOT / name for name in ('experiments', 'figures', 'exploratory', 'project', 'research')]
    if path == ROOT or any(path == base or base in path.parents for base in protected):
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', required=True)
    parser.add_argument('--figures', action='store_true')
    args = parser.parse_args()
    output = fresh_output(args.output)
    result = scheduling(output, args.figures)
    (output / 'reproduction.json').write_text(json.dumps(result, indent=2)+'\n')
    print(json.dumps(result, indent=2))


if __name__ == '__main__':
    main()
