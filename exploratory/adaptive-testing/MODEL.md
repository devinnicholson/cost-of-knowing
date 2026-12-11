# Exact finite-population calculation

Class $c$ contains $m$ jobs with cap $u$ and an unknown zero count $Z$. Its prior assigns rational weight $w(z)$ to each possible count $z$. Conditional on $Z$, its labels receive a uniformly random permutation of $z$ zeros and $m-z$ durations equal to $u$. Class priors and permutations are independent.

The state of a class is $(r,s,l,d)$, where $r$ counts raw completions, $s$ counts observed zeros, $l$ counts observed long jobs and $d$ counts observed long jobs still unfinished. There are $m-r-s-l$ untested jobs. After the unit test, a zero-duration job can finish immediately without additional machine time, so deferring its completion cannot improve the schedule.

For $t=s+l$ observations, the posterior mass on $Z=z$ is proportional to

$$
w(z)(z)_s(m-z)_l,
$$

where the subscripts denote falling factorials. The common denominator $(m)_t$ cancels in normalization. The next tested job is zero with probability

$$
q=\mathbb E[(Z-s)/(m-s-l)\mid s,l].
$$

Raw execution reveals no duration, so conditional on the test history, all labels that have not been tested are exchangeable, including those removed by raw execution. Marginalizing the unobserved removals therefore leaves the denominator $m-s-l$. Replacing it with the number of untested unfinished jobs would be incorrect. The predictive probability is queried only when at least one such job remains.

Let $N$ be the total number of unfinished jobs. A raw execution from class $c$ adds $Nu$ to the remaining completion cost and increments $r$. A revealed long execution adds $Nu$ and decrements $d$. A test adds $N$, then increments $s$ with probability $q$ or increments both $l$ and $d$ with probability $1-q$. The value is the minimum over these legal actions of the immediate cost plus expected successor value. The terminal value is zero. Every action decreases twice the untested count plus the pending long count, so the recursion is acyclic.

The posterior-index control compares revealed durations and raw caps with the binary stop-loss test index. When $q>0$ and $1/q$ is below the cap, it may test with index $1/q$. Otherwise it prefers the raw cap. The original tie order favors revealed execution, raw execution and then testing, followed by class index. The diagnostic variant favors testing over raw execution on equal indices and action values. These are explicit conventions, not optimality claims for the finite-population posterior.

The optimism control intersects the positive posterior support with a sampling-without-replacement Hoeffding interval for the original zero fraction. At $t>0$ observations, its radius is

$$
\sqrt{\log(2Kn/\delta)/(2t)},\qquad\delta=0.05.
$$

A union bound over at most $n$ class-prefix observations gives simultaneous coverage at least $1-\delta$, using the conservative factor $K$ in the logarithm. This remains valid at adaptive stopping times under the uniform label model. The upper feasible zero count is converted to a predictive fraction using $(z-s)/(m-t)$. The interval is for the original zero count, not a certificate that the realized fraction among remaining untested jobs equals that prediction. An empty confidence intersection falls back to the posterior mean. Index arithmetic uses rational probabilities, while the confidence-radius computation uses floating point.

For depth $h$ lookahead, the terminal value after $h$ operations is the exact expected cost of the posterior-index policy. The selected first action is executed and the score is recomputed at the next state. The evaluated policy thus differs from committing to $h$ operations followed permanently by that continuation. All controls have the same prior information. None of these quantities is the manuscript's informed benchmark, which knows the realized multiset.
