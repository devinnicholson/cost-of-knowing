# The Cost of Knowing

### Learning to Schedule from a Single Workload

Devin Nicholson

[Project page](https://www.devinnicholson.com/writeups/cost-of-knowing/index.html) · [Presentation](docs/presentation.md) · [Experiments](experiments) · [Reproduction](docs/reproduction.md) · [Research context](docs/contribution.md)

Testing a job reveals its duration and delays every unfinished job. When jobs share a type, a few tests can help order the remaining workload. This repository studies that tradeoff through a scheduling simulator, a frozen experimental protocol and 17,100 recorded schedules.

## Research question

How much repetition across job types is needed to learn a useful schedule from the workload being scheduled?

The model has one machine and jobs divided into known classes. Each class has a public execution cap and an unknown multiset of durations assigned uniformly at random to job labels. A scheduler can execute a job for its cap, or pay for a unit-time test and then execute it for its revealed duration. The objective is the sum of job completion times, including time spent testing.

The associated theory studies when a learner can approach an informed benchmark that knows each class's duration multiset while still paying for tests and execution. The [contribution notes](docs/contribution.md) describe the class-count boundary, its assumptions and the methods inherited from prior work. The manuscript is maintained separately from this code repository.

## Reproduce the study

The simulator uses Python's standard library. The archived run used CPython 3.14.6.

```sh
python3 scripts/verify.py
python3 -m unittest discover -s tests -v
python3 scripts/reproduce.py --output runs/scheduling
```

The reproduction command runs the frozen protocol in a new directory and checks its rows, summaries and accounting results against the archive. Figure generation requires ReportLab. See the [reproduction guide](docs/reproduction.md) for setup and output details.

## Results on bounded workloads

Each row below uses 16 classes of 32 jobs and 100 seeded permutations. The learned policies sample four jobs per class. Values are mean total completion cost divided by a realized clairvoyant lower bound, which knows every duration before scheduling. Lower values are better.

| Workload | Run without testing | Complete sampled jobs | Defer sampled jobs |
| --- | --- | --- | --- |
| Pure classes | 1.599 | 1.140 | 1.097 |
| Mixed classes | 1.599 | 1.422 | 1.407 |
| Near threshold | 1.599 | 1.619 | 1.621 |
| Balanced | 1.599 | 1.627 | 1.630 |
| All long | 1.000 | 1.117 | 1.125 |
| All short | 2.000 | 1.000 | 1.000 |

Paid sampling reduces cost on some workloads and increases it on others. Completing sampled jobs immediately also changes the waiting cost of the remaining jobs, which the paired comparison with deferred execution isolates.

The [saved summary](experiments/summary.json) includes all pilot sizes, controls and paired uncertainty estimates. These finite synthetic experiments illustrate sampling costs. They do not establish an asymptotic convergence rate or measure production throughput. The clairvoyant lower bound used here differs from the informed benchmark in the theory.

## Repository contents

| Path | Contents |
| --- | --- |
| `experiments/` | Simulator, workload generator, frozen protocol and recorded results |
| `figures/` | Plots and table fragments generated from the saved summary |
| `scripts/` | Artifact verification and isolated reproduction commands |
| `tests/` | Machine accounting and scheduling priority checks |
| `docs/` | Research context, presentation and reproduction instructions |
| `exploratory/adaptive-testing/` | Separate exact diagnostic of adaptive testing controls |

The [adaptive testing diagnostic](exploratory/adaptive-testing/FINDINGS.md) found no remaining improvement that justified an RL pilot after stronger controls were included. Its protocol and negative results are retained separately from the main experiment.

[CITATION.cff](CITATION.cff) provides citation metadata for the research code. Please record the commit used when reproducing results.
