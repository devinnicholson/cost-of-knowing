# Bounded scheduling experiment

This directory contains the synthetic scheduling study. The simulator uses Python's standard library. The recorded run used Python 3.14.6 on macOS and completed 17,100 schedules.

Run `python3 study.py` from any directory to regenerate the checks, rows, summary and manifest. It writes beside the script and replaces those outputs. Use the isolated wrapper in the [reproduction guide](../docs/reproduction.md) to preserve the archived run. The source and data hashes of the recorded run are in manifest.json. Pseudorandom sequences are tied to the recorded Python implementation.

Run `python3 figures.py` with ReportLab installed to regenerate the vector PDFs and TeX table rows in ../figures. The plots and table fragments are generated from the same saved summary.

## Contents

- protocol.json fixes the families, sample sizes, controls and measurements before simulation.
- study.py implements the machine, policies, workload generation and paired analysis.
- checks.json records independent accounting checks on 96 small traces and a worked decision.
- rows.csv contains every declared schedule, its seed, test count, completion cost and lower bound.
- summary.json contains per-setting summaries and paired deferred-minus-completed comparisons.
- manifest.json records the environment, execution count and reproducibility hashes.
- figures.py generates plots and tables from the saved summary.

The primary comparison uses identical labels and samples for completed and deferred pilots. The known-proportions control receives initial class distributions and keeps them fixed. It is not the adaptive informed optimum. All plotted costs are normalized by the realized clairvoyant lower bound. The completed-pilot theorem is not asserted for the deferred variant.

The protocol's cap, controls and scaling_methods fields document the choices implemented by study.py. Those three fields are not a generic configuration interface. The implemented choices agree with the saved protocol.

This study measures synthetic machine waiting costs. It does not measure CPU speed, energy, GPU utilization or production-system performance.
