# The Cost of Knowing

### Learning to Schedule from a Single Workload

Devin Nicholson

[Paper](project/cost-of-knowing-research-paper/main.pdf) · [Source](project/cost-of-knowing-research-paper/main.tex) · [Experiments](project/cost-of-knowing-research-paper/experiments) · [Reproduction guide](docs/reproduction.md)

Testing a job reveals its duration but delays the jobs waiting behind it. This project studies when a scheduler can learn from repeated job types while paying for every test. The workload is finite, its class labels are public, and the durations within each class are fixed but assigned randomly to job labels.

The theory compares a learner with a benchmark that knows each class's multiset of durations but not their label assignments. The draft characterizes the learning boundary in terms of the number of classes relative to the number of jobs, uniformly over admissible caps and hidden duration multisets. Its upper method builds on prior scheduling work. The lower obstruction and cap reduction are discussed in the [contribution notes](docs/contribution.md).

This repository contains an unpublished research draft and the code behind its finite-workload illustrations. The experiments cover 17,100 synthetic schedules. They measure testing and completion costs, not CPU throughput or production scheduler performance.

## Reproduce the scheduling study

The simulator uses only the Python standard library. The recorded run used CPython 3.14.6.

```sh
python3 scripts/verify.py
python3 -m unittest discover -s tests -v
python3 scripts/reproduce.py scheduling --output runs/scheduling
```

The last command reruns the frozen protocol in a new directory and compares its rows, summaries and accounting checks with the archived run. It leaves the paper and original results untouched. Figure regeneration needs ReportLab and is described in the [reproduction guide](docs/reproduction.md).

## Bounded workload results

Mean total completion cost divided by the realized clairvoyant lower bound, with lower values better. Each setting has 16 classes of 32 jobs and 100 seeded permutations. The learned policies sample four jobs per class. These finite examples illustrate sampling costs, rather than estimate the asymptotic theorem's rate.

| Workload | Run without testing | Complete sampled jobs | Defer sampled jobs |
| --- | --- | --- | --- |
| Pure classes | 1.599 | 1.140 | 1.097 |
| Mixed classes | 1.599 | 1.422 | 1.407 |
| Near threshold | 1.599 | 1.619 | 1.621 |
| Balanced | 1.599 | 1.627 | 1.630 |
| All long | 1.000 | 1.117 | 1.125 |
| All short | 2.000 | 1.000 | 1.000 |

The [saved summary](project/cost-of-knowing-research-paper/experiments/summary.json) includes all controls, pilot sizes and paired uncertainty estimates. Deferring samples reduces cost on some workloads and increases it on others.

## Repository contents

| Path | Contents |
| --- | --- |
| `project/cost-of-knowing-research-paper/` | Theory manuscript, PDF and figures |
| `project/cost-of-knowing-research-paper/experiments/` | Scheduler, workload generator, frozen protocol and per-run results |
| `research/cost_of_knowing/rl-computation-pilot-20261209/` | Separate learned-stopping pilot, including its negative result |
| `scripts/` | Artifact verification and isolated reproduction commands |
| `tests/` | Scheduling accounting and empirical-priority checks |
| `docs/` | Experimental scope, contribution, provenance and reproduction details |

The learned-stopping pilot is supplementary work and does not support the scheduling theorems. The 95 percent confidence interval for its utility gain included zero, and an exact planning control performed better on those small tasks. The [pilot assessment](research/cost_of_knowing/rl-computation-pilot-20261209/ASSESSMENT.md) records the result and limitations.

## Research record

The [research notes](docs/provenance.md) describe artifact preservation and repository scope. The manuscript contains the mathematical arguments. Passing software checks does not prove those arguments or establish novelty.

Citation metadata is in [CITATION.cff](CITATION.cff). There is no publication DOI or selected reuse license for this draft.
