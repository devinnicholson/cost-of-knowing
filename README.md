# The Cost of Knowing

### Learning to Schedule from a Single Workload

Devin Nicholson

[Paper](project/cost-of-knowing-research-paper/main.pdf) · [Source](project/cost-of-knowing-research-paper/main.tex) · [Experiments](project/cost-of-knowing-research-paper/experiments) · [Reproduction guide](docs/reproduction.md)

Testing a job reveals its duration, but every unfinished job waits while the test runs. When jobs share a type, testing a few can help schedule the rest. This paper asks how much repetition is needed for that information to repay its cost.

## Main result

Consider $n$ jobs in $K$ known classes on one machine. Each class has a known execution cap and a fixed, unknown multiset of durations, assigned uniformly at random to its job labels. A job can run for its cap or take a unit-time test followed by execution for its revealed duration. The objective is total completion time, including time spent testing.

The informed benchmark knows each class's multiset but not which duration belongs to which job. It pays for tests and execution under the same rules as the learner.

**The learner can approach this benchmark uniformly over all permitted caps and duration multisets if and only if $K=o(n)$.** The number of classes must grow more slowly than the number of jobs. Individual classes can stay small, and caps can grow without a fixed bound.

The manuscript gives a randomized learner with expected cost at most $1+C(K/n)^{1/9}$ times the benchmark, for an absolute constant $C$. For a contrasting family with two jobs per class, the ratio of optimal learner expected cost to benchmark expected cost tends to $13/10$. This is a worst-case learning boundary, so particular workloads can still be easy when $K$ is large.

The contribution is the class-count characterization, the lower-bound construction and the analysis that makes the guarantee uniform over execution caps. The scheduling priorities and the sample-then-schedule approach build on prior work. The [contribution notes](docs/contribution.md) identify those dependencies and the limits of the result.

This repository contains the unpublished manuscript and 17,100 synthetic schedules illustrating the cost of sampling.

## Reproduce the scheduling study

The simulator uses only the Python standard library. The recorded run used CPython 3.14.6.

```sh
python3 scripts/verify.py
python3 -m unittest discover -s tests -v
python3 scripts/reproduce.py --output runs/scheduling
```

The last command reruns the frozen protocol in a new directory and compares its rows, summaries and accounting checks with the archived run. It leaves the paper and original results untouched. Figure regeneration needs ReportLab and is described in the [reproduction guide](docs/reproduction.md).

## Bounded workload results

Mean total completion cost divided by the realized clairvoyant lower bound, with lower values better. This lower bound uses every job's duration before scheduling and is different from the informed benchmark in the theorem. Each setting has 16 classes of 32 jobs and 100 seeded permutations. The learned policies sample four jobs per class. These finite examples illustrate sampling costs, rather than estimate the asymptotic theorem's rate.

| Workload | Run without testing | Complete sampled jobs | Defer sampled jobs |
| --- | --- | --- | --- |
| Pure classes | 1.599 | 1.140 | 1.097 |
| Mixed classes | 1.599 | 1.422 | 1.407 |
| Near threshold | 1.599 | 1.619 | 1.621 |
| Balanced | 1.599 | 1.627 | 1.630 |
| All long | 1.000 | 1.117 | 1.125 |
| All short | 2.000 | 1.000 | 1.000 |

The [saved summary](project/cost-of-knowing-research-paper/experiments/summary.json) includes all controls, pilot sizes and paired uncertainty estimates. Deferring samples reduces cost on some workloads and increases it on others.

## Further questions

A possible follow-up is to learn when another test is worth its delay to the remaining workload. The [adaptive-testing research note](docs/future-work.md) compares this idea with existing methods and describes the evidence needed before a training experiment. It is an open direction, with no demonstrated improvement over strong adaptive controls yet.

## Repository contents

| Path | Contents |
| --- | --- |
| `project/cost-of-knowing-research-paper/` | Theory manuscript, PDF and figures |
| `project/cost-of-knowing-research-paper/experiments/` | Scheduler, workload generator, frozen protocol and per-run results |
| `scripts/` | Artifact verification and isolated reproduction commands |
| `tests/` | Scheduling accounting and empirical-priority checks |
| `docs/` | Experimental scope, contribution and reproduction details |

Citation metadata for the unpublished draft is in [CITATION.cff](CITATION.cff).
