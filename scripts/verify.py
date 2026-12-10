"""Check imported artifacts and scheduling accounting without rewriting results."""
from pathlib import Path
import csv
import hashlib
import importlib.util
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
SCHEDULING = ROOT / 'project/cost-of-knowing-research-paper/experiments'
RL = ROOT / 'research/cost_of_knowing/rl-computation-pilot-20261209'


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def load_study():
    spec = importlib.util.spec_from_file_location('scheduling_study', SCHEDULING / 'study.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def verify():
    manifest = json.loads((ROOT / 'artifact-manifest.json').read_text())
    failures = []
    for relative, expected in manifest['sha256'].items():
        path = ROOT / relative
        if not path.is_file() or digest(path) != expected:
            failures.append(relative)
    if failures:
        raise ValueError('Artifact mismatch\n' + '\n'.join(failures))
    recorded = json.loads((SCHEDULING / 'manifest.json').read_text())
    for name, expected in recorded['hashes'].items():
        if digest(SCHEDULING / name) != expected:
            raise ValueError(f'Scheduling manifest mismatch in {name}')
    with (SCHEDULING / 'rows.csv').open(newline='') as handle:
        rows = sum(1 for _ in csv.DictReader(handle))
    if rows != recorded['episodes']:
        raise ValueError('Archived schedule count does not match manifest')
    checks = load_study().check()
    if checks != json.loads((SCHEDULING / 'checks.json').read_text()):
        raise ValueError('Accounting checks differ from archive')
    frozen = json.loads((RL / 'frozen.json').read_text())
    for name, expected in frozen['files'].items():
        if digest(RL / name) != expected:
            raise ValueError(f'Frozen RL source mismatch in {name}')
    diagnostics = json.loads((RL / 'diagnostics.json').read_text())
    for name, expected in diagnostics['data_sha256'].items():
        if digest(RL / 'data' / name) != expected:
            raise ValueError(f'Frozen RL data mismatch in {name}')
    print(f"Verified {len(manifest['sha256'])} artifact hashes, {rows} schedules and {checks['exhaustive_trace_cases']} accounting cases.")


if __name__ == '__main__':
    try:
        verify()
    except (ValueError, OSError, KeyError) as exc:
        sys.exit(str(exc))
