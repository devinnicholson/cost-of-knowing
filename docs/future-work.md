# Next studies

The current results leave two questions to pursue. The theory gives a condition for the relative cost of learning to vanish, while the experiments show that a pilot chosen from a worst-case bound can be expensive on a finite workload. The following work concerns the lower bound's relation to prior results and the cost of making adaptive decisions at finite sizes.

## The learning boundary

The class-aware adaptation already recovers the qualitative upper guarantee when combined with the paper's cap-transfer argument. The remaining comparison will focus on the converse, including the exact $1+3/(5m)$ loss on homogeneous hidden-type classes and the reduction to arbitrary public partitions. For each closest lower bound, the comparison will state what the scheduler observes, which costs it pays and what its benchmark knows, then attempt a derivation under our assumptions. This will identify which parts of the necessity argument require additional reasoning.

## Adaptive scheduling at finite sizes

The [exact comparison](../exploratory/adaptive-testing/FINDINGS.md) covered twenty workloads of six to nine jobs. Fourteen had no gap between the best initial control and the optimum. The two largest gaps, 2.89% and 2.26%, disappeared with three-operation lookahead. In the largest-gap case, a third observation determines the final job in a class even though the first two observations within a class leave the next job's marginal probability unchanged. The scheduling benefit depends on how many future tests the policy considers.

The next experiment will test that behavior with durations drawn from zero, half the class cap and the full cap, allowing different caps across classes. The cases and comparisons will be fixed before evaluation. Small instances will retain exact Bayesian solutions, so each policy's excess completion cost can be measured against an optimum with the same prior information. Completed and deferred pilots will be compared with updated posterior priorities, finite-population optimism and lookahead depths one through four. Repeated timing measurements will report the cost of computing decisions alongside the simulated machine cost of testing and execution.

This comparison will show where deeper planning changes the schedule enough to justify its computation and where a cheaper control already makes the same decisions. Any later policy-selection rule will be developed on one set of class multisets and evaluated on different multisets. All methods will receive the same prior information or training data, and the results will distinguish the cost of training from the cost of making a decision.

[SLearn](https://www.usenix.org/system/files/nsdi22-paper-jajoo_5.pdf) already adjusts sampling ratios using recent completion costs, and [Merlis et al.](https://proceedings.mlr.press/v202/merlis23a.html) study confidence-based learning of job types during scheduling. [Bayesian scheduling](https://doi.org/10.26481/umamet.2010052) also considers how observing one job affects later decisions. These are relevant comparisons for any learned controller, with adaptations needed for our paid tests and finite class populations.

The current upper theorem applies to its specified learner. A policy trained across workloads would use an additional source of information, so its evaluation would need to state that information explicitly and its guarantee would require a separate argument. The proposed experiments have not been run.
