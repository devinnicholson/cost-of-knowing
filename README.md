# The Cost of Knowing

### Learning to Schedule from a Single Workload

Devin Nicholson

[Project page](https://www.devinnicholson.com/writeups/cost-of-knowing/index.html) · [Presentation](docs/presentation.md) · [Experiments](experiments) · [Reproduction](docs/reproduction.md) · [Research context](docs/contribution.md)

Testing a job reveals its duration while every unfinished job waits, and when jobs share a type, a few tests can help order the remaining workload. The experiments measure how the number of samples and the order of their execution affect total completion cost, with 17,100 schedules generated under a fixed protocol.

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

On pure classes, deferring positive sampled jobs reduces normalized cost from 1.140 to 1.097 while using exactly the same observations. Near the testing threshold, both learned policies cost more than running every job without testing, because the benefit of their estimated priorities doesn't cover the delay from collecting samples.

The [saved summary](experiments/summary.json) includes all pilot sizes, controls and paired uncertainty estimates. These finite synthetic experiments measure sampling costs in the model, with the asymptotic guarantee established separately by the proof. The clairvoyant lower bound used here knows each job's duration, making it stronger than the theory's informed benchmark, which knows only the class multisets.

## What adaptive decisions added

An [exact comparison](exploratory/adaptive-testing/FINDINGS.md) evaluated twenty small workloads against eight controls. Fourteen had no gap between the best initial control and the optimum. The two largest gaps were 2.89% and 2.26%, and looking ahead three operations reached the optimum in both. In the largest-gap example, the first two tests within a class leave the probability of the next job being short unchanged, while a third test determines the last job's duration. Planning far enough ahead lets the scheduler account for that later benefit.

## Repository contents

| Path | Contents |
| --- | --- |
| `experiments/` | Simulator, workload generator, frozen protocol and recorded results |
| `figures/` | Plots and table fragments generated from the saved summary |
| `scripts/` | Artifact verification and isolated reproduction commands |
| `tests/` | Machine accounting and scheduling priority checks |
| `docs/` | Research context, presentation and reproduction instructions |
| `exploratory/adaptive-testing/` | Separate exact diagnostic of adaptive testing controls |

[CITATION.cff](CITATION.cff) provides citation metadata for the research code. Please record the commit used when reproducing results.

## How the project developed

The Cost of Knowing began as an implementation project on randomized planning, asking when more simulation improves an agent's decision enough to justify the computation. The original experiments used small diagnosis and RockSample problems, where exact calculations could check the actions chosen by simulation. They compared independent simulations with simulations that share random draws, along with a stopping rule for deciding whether to keep sampling a proposed action.

Those experiments exposed a limitation of estimating action values more accurately when the agent replans after receiving evidence. An action can score well under the policy used in simulation and have lower value under the policy followed during execution, so reducing sampling noise can make the planner more likely to choose it. This distinction was already known in rollout planning, and the implementation study examined how it appeared in these models. In the complete-episode comparisons, inexpensive controls remained competitive and the results didn't establish an expected reward gain from the shared simulations.

The later theory work focused on paid sampling, which led to scheduling as a setting where the cost of learning enters the objective directly. Testing a job reveals information about its class while every unfinished job waits, and the same finite workload supplies both the observations and the jobs that must be completed. The resulting question was how much repetition across classes is needed for a learner to approach a scheduler that already knows the durations present in each class. The current theory and scheduling experiments developed around that question, with their relation to earlier methods described in the [contribution notes](docs/contribution.md).

## Continuing the research

The next study will examine how much planning is useful when jobs have more than two possible durations and different execution caps. Small instances will have exact solutions, letting us measure how much completion cost remains above the optimum after short lookahead and how much computation deeper search needs to close that gap. The comparison will include completed and deferred pilots, updated posterior priorities and finite-population optimism, with the same prior information available to every method.

If a meaningful gap remains after these controls, we'll investigate whether a learned policy can choose when to test or how far to plan at lower computational cost. That comparison would use held-out workloads and account for training as well as decision time, so any improvement would need to persist beyond the examples used to develop the policy. The completed binary study already shows that short lookahead can remove the largest observed gaps, which sets the standard a learned method would need to improve on.

On the theory side, the [class-aware adaptation](docs/class-aware-adaptation.md) now makes the weaker upper guarantee explicit. The next comparison concerns whether the necessity argument and its extension to arbitrary public partitions follow from existing lower bounds. The [research plan](docs/future-work.md) gives the proposed experiments and comparison criteria, with new protocols and results to be recorded separately from the completed study.
