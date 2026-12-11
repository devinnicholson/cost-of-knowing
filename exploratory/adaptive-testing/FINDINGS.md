# Exact adaptive-testing diagnostic

9 December 2026

## Main finding

Across twenty small workloads, fourteen had no gap between the best initial control and the exact optimum. The two largest gaps were 2.89% and 2.26%, and three-operation lookahead reached the optimum in both. In the largest-gap example, the first two observations within a class leave the next job's chance of being short unchanged, while a third determines the last job's duration. Looking far enough ahead captures the benefit of that final deduction when choosing whether to test.

These results cover the declared binary workloads and priors. Exact optimization took about 65 milliseconds from a fresh model on the two eight-job cases, making it a practical reference for this comparison. The calculation includes policy construction and expected-value evaluation. No learned controller was evaluated.

## Frozen comparison

The protocol fixed twenty cases before computing their results. Five combinations of class sizes and caps were crossed with four priors over the number of zero-duration jobs in each class. There were six to nine jobs and two or three classes. Durations were either zero or the class cap. Class multisets were drawn independently from the declared priors and assigned uniformly to labels.

All methods knew the same prior, class sizes and caps. None received the realized multiset. Testing took one unit, raw execution took the cap and revealed nothing, and a tested long job could wait for later execution. The objective was the sum of completion times, including delays caused by every test.

The eight controls were updated posterior indices, finite-population optimism, completed and deferred fixed pilots of one or two observations per class, and one- and two-operation lookahead. Both lookahead policies used the posterior-index policy for their continuation and replanned after each operation. Their expected scores were calculated exactly. These are diagnostic adaptations, not reproductions of published algorithms with inherited guarantees.

The primary gap was the fractional reduction in expected cost from the best initial control to the exact optimum. Selecting that best control separately for each case is an evaluation reference, not a learned selection rule. Fourteen of twenty cases had zero gap. Two exceeded the predeclared two percent threshold, both with four jobs per class and caps two and four. No three-class case exceeded it, so the full screening condition was not met.

| Prior family for the two eight-job cases | Exact optimum | Best initial control | Available reduction | Three-operation lookahead |
| --- | --- | --- | --- | --- |
| Interior | 73.5 | 75.6875 | 2.8902% | 73.5 |
| Threshold | 86.333333 | 88.333333 | 2.2642% | 86.333333 |

The best initial control in both rows was finite-population optimism. The exact fractions are saved in `results.json` and `diagnostic-results.json`. No uncertainty interval is needed for these exact expectations over finite priors. This does not make the cases representative of a deployment distribution.

## What caused the largest gap

In the interior case, each class has four jobs and an equal chance of containing one zero or three zeros. The resulting distribution is uniform over the eight binary assignments with an odd number of zeros. Every configuration of the first three observed durations has probability one eighth. Those three observations are independent fair bits, while together they determine the fourth duration.

This creates a delayed benefit from testing. The posterior probability that the next job is zero stays one half after one or two observations. A rule that values only the immediate outcome can therefore miss the later benefit of resolving the final job. This example is an information-complementarity construction, not evidence of a new scheduling principle.

At the initial state, the one- and two-operation lookahead controls assign the same estimated cost, 77.75, to raw execution from the cap-two class and to testing from either class. Their declared tie rule chooses raw execution. With optimal continuation, that raw action costs 76.25 in expectation, while either initial test permits cost 73.5. Three-operation lookahead prefers testing the cap-two class and, when replanned throughout the episode, attains 73.5.

Favoring tests on ties changes the result substantially. In the interior case, the posterior-index policy falls from 77.75 to 74.75 and two-operation lookahead falls to 74.25. Those results are still above 73.5, so tie-breaking explains part of the loss but not all of it.

## Post hoc checks

The follow-up protocol was written after the primary results and before the diagnostic run. It retained all six cases with positive primary gaps and tested lookahead depths three and four, together with a test-favoring tie variant. It introduced no new workload family or fitted parameters.

Three-operation lookahead with the original tie rule matched the optimum in five of these six cases. The remaining three-class threshold case retained a gap of about 0.0464% for that control. Four-operation lookahead with test-favoring ties reached the optimum there. These are post hoc findings, not a claim that one selected policy is optimal on all twenty cases or on larger workloads.

The deeper score calculation was not always better when deployed with replanning. For example, in the six-job cap-two threshold case, one-operation lookahead costs 94/3 and two-operation lookahead costs 569/18. Both use the same fixed continuation rule. This observation illustrates the difference between a planning score and the policy that repeatedly recomputes it. The comparison measures the deployed policy's total cost, which accounts for the decisions made after each new observation.

## Correctness and computation

All value calculations used rational arithmetic. The implementation passed 45 initial checks, including four comparisons with a separately implemented labelled-world Bellman solver and 36 policy replays that calculated completion timestamps instead of using the area-under-unfinished-jobs recurrence. Both cases above the threshold then passed independent labelled-world optimality checks and timestamp replays for ten diagnostic variants each.

The compressed solver tracks raw completions, observed zeros, observed long durations and pending long jobs in each class. A raw completion supplies no observation. The labelled-world solver independently enforces this by retaining worlds with either hidden duration for raw-completed labels. This matters because treating a raw completion as a revealed sample would give the controller extra information.

All twenty cases finished within the frozen limits. The largest compressed state count was 42,875. The complete primary comparison took about four seconds on the local machine. The separate labelled-world checks for the two larger-gap cases took about nine and ten seconds each.

Fresh-model expected-value calculations on those two cases took about 64 to 65 milliseconds for the optimum and 24 to 31 milliseconds for three-operation lookahead. These timings include policy construction and expected-value evaluation, not just one deployed decision. They are descriptive single-run measurements, not a throughput benchmark. They do show that exact solutions to these examples are inexpensive to obtain.

## Next comparison

The remaining question is how much planning is useful when classes have more than two possible durations and different execution caps. The next study will retain exact solutions on small cases and compare pilot policies with posterior priorities, finite-population optimism and lookahead depths one through four. Cases and comparisons will be fixed before evaluation, with the same prior information available to every method.

Both completion cost and repeated measurements of policy computation time will be reported. The comparison will measure how much excess completion cost remains after short lookahead and what deeper search costs to remove it. A learned controller would need to improve that tradeoff on new class multisets, accounting for any training information it uses. The detailed [research plan](../../docs/future-work.md) describes this proposed follow-up. The saved results above are from the completed binary study.
