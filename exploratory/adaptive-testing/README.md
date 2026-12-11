# Exact adaptive-testing diagnostic

This study compares an exact Bayesian scheduling policy with eight adaptive and fixed-pilot controls on twenty workloads of six to nine jobs. Fourteen cases have no gap between the best initial control and the optimum. The two largest gaps are 2.89% and 2.26%, and three-operation lookahead reaches the optimum in both.

The largest-gap example reveals a delayed benefit from testing. The first two observations within a class leave the next job's chance of being short unchanged, while a third observation determines the last job's duration. A deeper lookahead accounts for this later benefit when choosing the first operation. [Findings](FINDINGS.md) gives the exact costs and the effect of tie-breaking, while [Model](MODEL.md) describes the belief updates.

The [next comparison](../../docs/future-work.md) will test more than two possible durations and unequal caps, measuring the remaining excess completion cost and the computation required by deeper lookahead.

## Reproduce

Only the Python standard library is required. From the repository root, first verify the archive.

```sh
python3 exploratory/adaptive-testing/verify.py
```

The scripts write results beside themselves. Copy the directory to a new location before rerunning. The copy command below fails if the destination exists.

```sh
python3 -c "import shutil; shutil.copytree('exploratory/adaptive-testing', 'runs/adaptive-testing')"
python3 runs/adaptive-testing/study.py
python3 runs/adaptive-testing/diagnostic.py
python3 runs/adaptive-testing/explain.py
```

`study.py` runs the frozen protocol and the initial independent checks. `diagnostic.py` checks deeper lookahead, tie-breaking and independent labelled-world optima on the cases selected by the post hoc protocol. `explain.py` extracts the worked decision. Timing fields vary between runs. The costs stored as rational fractions are the numerical results to compare.

## Files

| File | Contents |
| --- | --- |
| `protocol.json` | Frozen cases, methods, resource limits and screening condition |
| `results.json` | All twenty comparisons, exact costs and action choices |
| `checks.json` | Initial independent validation counts |
| `DIAGNOSTIC_PROTOCOL.md` | Declared follow-up after the primary result |
| `diagnostic-results.json` | All six positive-gap cases, deeper controls and timing checks |
| `worked-decision.json` | Initial action values and the odd-parity example |
| `manifest.json` | Original primary-run hashes and elapsed time |
| `SHA256SUMS.json` | Hashes for the complete study archive |

The exact optimum knows the declared prior, not the realized class multisets. It is different from the manuscript's informed benchmark. The controls are implemented for this model and are not reproductions of published scheduling systems.
