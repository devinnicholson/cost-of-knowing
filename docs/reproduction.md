# Reproducing the results

Run commands from the repository root. The scheduling simulator has no third party dependencies. The archived run used CPython 3.14.6 on macOS. The same Python version is used in the continuous integration configuration. Other versions may change pseudorandom sequences or floating point serialization, so the reproduction command checks the outputs rather than assuming they match.

## Scheduling

```sh
python3 scripts/verify.py
python3 -m unittest discover -s tests -v
python3 scripts/reproduce.py scheduling --output runs/scheduling
```

Verification checks the artifact hashes, the archived row count and the simulator's independent accounting fixtures. The full run copies the frozen source and protocol into `runs/scheduling/experiments`, executes all 17,100 schedules, and compares `rows.csv`, `summary.json` and `checks.json` with the archive. A mismatch makes the command fail. Timing and host metadata are expected to differ and are excluded from the numerical comparison.

The output directory must not exist. Choose a new path to repeat a run. Invoking the original `study.py` directly replaces the archived outputs beside it, so use the wrapper for ordinary reproduction.

## Figures

Install the plotting dependency in a virtual environment, then generate the study and figures in an isolated directory.

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements-figures.txt
.venv/bin/python scripts/reproduce.py scheduling --output runs/scheduling-figures --figures
```

Generated plots and table fragments appear in `runs/scheduling-figures/figures`. The wrapper checks the table fragments against their archived versions. PDF metadata and font rendering can vary with the ReportLab version, so PDF byte equality is not required. The checked-in manuscript and its figures remain unchanged.

The paper source is self-contained apart from its adjacent `figures` directory. The repository includes the PDF. This preparation does not rebuild or alter the manuscript.

## Supplementary learned-stopping pilot

The pilot has a separate Python 3.12 environment and pinned numerical dependencies. Its data, training seeds and protocol are independent of the scheduling study.

```sh
python3.12 -m venv .venv-rl
.venv-rl/bin/python -m pip install -r research/cost_of_knowing/rl-computation-pilot-20261209/requirements.txt
.venv-rl/bin/python scripts/reproduce.py rl --output runs/rl
```

This command copies the frozen training, validation and test arrays into a new directory, reruns the mechanics fixtures, retrains the six stopping policies and compares the primary result with the archive. It does not generate new tasks or change the post hoc diagnostic. The original `diagnostics.py` also checks documents from the larger private course workspace. The portable `scripts/verify.py` checks the tracked pilot artifacts without requiring those private files.

Elapsed timings vary with the host. The pilot's primary endpoint charges planning backups, not seconds. See its [assessment](../research/cost_of_knowing/rl-computation-pilot-20261209/ASSESSMENT.md) for the distinction and the failed expansion criterion.
