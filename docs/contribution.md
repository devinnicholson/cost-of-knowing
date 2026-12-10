# Contribution and relation to prior work

The paper studies a finite workload whose class labels are known but whose duration multisets are hidden. Within each class, durations are assigned uniformly to job labels. Testing occupies the machine, so learning delays unfinished jobs and contributes to total completion time.

## Learning boundary

For every sequence of public partitions, a learner can approach the informed benchmark uniformly over admissible caps and hidden multisets if and only if $K=o(n)$, where $K$ is the number of classes and $n$ is the number of jobs. The benchmark knows the multisets but not their assignment to labels. Both policies pay for tests and execution.

The upper bound is $1+C(K/n)^{1/9}$ times the benchmark's expected cost, with an absolute constant independent of the caps, durations and class sizes. The proof compares sampling from a finite population with independent empirical laws, then clips long durations while preserving the benchmark's information. The exponent is not known to be optimal.

The converse constructs costly instances for any partition sequence with a linear number of classes along a subsequence. A separate explicit family shows that the loss can persist even without singleton classes. Each class contains $m$ jobs, all of duration zero or all of duration two, with independent fair choices across classes and cap two. As the number of classes grows, the ratio of optimal learner expected cost to expected benchmark cost tends to $1+3/(5m)$. For two jobs per class, this is $13/10$.

## What comes from prior work

Rozhoň's [Test or Run? Scheduling Jobs of Unknown Length](https://arxiv.org/abs/2608.30911v1), Theorems 3.14 and 3.15, gives additive instance-optimality results in fixed bounded settings, using learners with unknown duration multisets and an informed benchmark that knows those multisets. Its threshold and sampling arguments provide the starting point for the upper construction. Extending the bounded argument to public classes uses the same method. The cap reduction requires an additional coupling argument, and the rate is a quantitative refinement without a matching rate lower bound.

The stop-loss priority also comes from prior scheduling work. Levi, Magnanti and Shaposhnik derive it for heterogeneous jobs with mandatory testing in [Scheduling with Testing of Heterogeneous Jobs](https://doi.org/10.1287/mnsc.2023.4833). Their optional-testing model executes an untested job for its realized duration, while this paper charges the public cap. The manuscript derives the value formula for that capped model.

The paper's contribution centers on the necessary and sufficient class-count boundary and its completion-cost lower bound. It adapts established scheduling methods to prove the upper guarantee. These are theorem-level extensions, rather than a new scheduling principle. Section 3 of the [manuscript](../project/cost-of-knowing-research-paper/main.pdf) gives the detailed comparison. The novelty of the complete result remains subject to external review.

## What the experiments establish

The synthetic study compares two ways to use a paid pilot sample. Completed pilots finish sampled jobs immediately. Deferred pilots keep those jobs for later scheduling. Paired runs use the same sampled labels, isolating the cost of the different execution orders.

The known-proportions control receives the initial class laws and keeps them fixed. The theorem's informed benchmark can update its decisions as the finite population is depleted. The experimental control therefore differs from that benchmark.

Plots divide completion costs by a realized clairvoyant lower bound, which uses all job durations before scheduling. They illustrate finite sampling costs and do not establish the theorem's asymptotic rate. These experiments do not establish the completed-pilot guarantee for the deferred variant. CPU throughput, energy use and production scheduling performance are outside this study.
