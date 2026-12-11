# Bounded scheduling experiment

This directory contains the synthetic scheduling study. The simulator uses Python's standard library. The recorded run used Python 3.14.6 on macOS and completed 17,100 schedules.

Run `python3 study.py` from any directory to regenerate the checks, rows, summary and manifest. It writes beside the script and replaces those outputs. Use the isolated wrapper in the [reproduction guide](../docs/reproduction.md) to preserve the archived run. The source and data hashes of the recorded run are in [manifest.json](manifest.json). Pseudorandom sequences are tied to the recorded Python implementation.

Run `python3 figures.py` with ReportLab installed to regenerate the vector PDFs and TeX table rows in [`../figures`](../figures). The plots and table fragments are generated from the same saved summary.

## Contents

- [protocol.json](protocol.json) fixes the families, sample sizes, controls and measurements before simulation.
- [study.py](study.py) implements the machine, policies, workload generation and paired analysis.
- [checks.json](checks.json) records independent accounting checks on 96 small traces and a worked decision.
- [rows.csv](rows.csv) contains every declared schedule, its seed, test count, completion cost and lower bound.
- [summary.json](summary.json) contains per-setting summaries and paired deferred-minus-completed comparisons.
- [manifest.json](manifest.json) records the environment, execution count and reproducibility hashes.
- [figures.py](figures.py) generates plots and tables from the saved summary.

The primary comparison uses identical labels and samples for completed and deferred pilots. The known-proportions control receives initial class distributions and keeps them fixed. It is not the adaptive informed optimum. All plotted costs are normalized by the realized clairvoyant lower bound. The completed-pilot theorem is not asserted for the deferred variant.

The protocol's cap, controls and scaling_methods fields document the choices implemented by study.py. Those three fields are not a generic configuration interface. The implemented choices agree with the saved protocol.

With four samples per class, deferral reduces normalized cost from 1.140 to 1.097 on pure classes and from 1.422 to 1.407 on mixed classes. Near the testing threshold, both learned policies cost more than raw execution. Increasing the completed pilot from four samples to eleven raises pure-class cost to 1.340, where a single observation already identifies each class. The [summary](summary.json) includes the paired uncertainty estimates and every tested pilot size. All of these values measure completion costs in the synthetic model.
