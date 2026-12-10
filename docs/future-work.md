# Adaptive testing as a possible extension

The current paper gives a learning boundary for a single workload. A possible follow-up concerns the finite cost of learning within that boundary. Can a scheduler use each test result to decide whether another test is worth delaying the remaining jobs?

This question has substantial precedent. [SLearn](https://www.usenix.org/system/files/nsdi22-paper-jajoo_5.pdf) adjusts sampling ratios using recent completion costs. [Merlis et al.](https://proceedings.mlr.press/v202/merlis23a.html) learn job-type distributions during scheduling with confidence-based algorithms. [Bayesian scheduling](https://doi.org/10.26481/umamet.2010052) also accounts for how observing one job affects later decisions. Adaptive sampling alone would not be a new contribution.

The narrower possibility is a learned policy that chooses between testing an unobserved job, completing a revealed job and executing an untested job for its cap. It would use the remaining class sizes and observed durations to estimate the effect of a test on the whole schedule. Testing can both reveal information and enable shorter execution, so those benefits would need separate controls.

The first comparison should be small enough to solve exactly under a declared prior over hidden class multisets. That calculation would establish how much improvement is possible over adaptive confidence rules, updated empirical priorities and short lookahead. Any later learned policy would receive the same training data or prior information as these controls. Evaluation would use new multisets, not merely new permutations of training workloads.

There is no demonstrated advantage for a learned testing policy in this repository. The literature audit did not establish a novelty gap strong enough to justify training one yet. A pilot would require a concrete failure of the stronger controls and a reason that learning could address it efficiently. A gain only over a fixed sample count would be insufficient.

The current theorem would not automatically certify a learned policy. Its lower bounds apply under the stated information restrictions, while its upper bound applies to the analyzed learner. Cross-workload training introduces an additional source of information that a follow-up study would have to specify.

This extension is separate from the manuscript and its archived experiments.
