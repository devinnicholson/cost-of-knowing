# A class-aware adaptation of the bounded scheduling method

Devin Nicholson

This note derives a class-aware version of Rozhoň’s bounded scheduling method and combines it with the cap-transfer argument used in *The Cost of Knowing*. It gives the weaker exponent of one twelfth cited in the report, with the original public classes retained throughout the analysis. The argument extends the earlier theorem, with the changes for public classes and growing caps derived below.

The earlier proof architecture appears in [Rozhoň, Test or Run? Scheduling Jobs of Unknown Length, version 1](https://arxiv.org/abs/2608.30911v1), especially Lemmas 3.1–3.2, Claims 3.4–3.6 and 3.10–3.13, and Theorem 3.7.

## Model and conclusion

There are $`n`$ jobs in $`K`$ nonempty public classes, with class sizes $`m_c`$. Each class has a fixed hidden multiset in $`[0,u_c]`$, where the public cap $`u_c`$ is finite and at least one. Its occurrences are uniformly assigned to labels, independently across classes. A test takes one unit and reveals the duration. Raw execution takes $`u_c`$ and reveals no hidden duration. Operations are nonpreemptive, but a revealed execution may be deferred. All jobs are available initially, and cost is the sum of completion times. The informed benchmark $`\mathrm{Ann}`$ is the infimum expected cost over policies that know the class multisets but not their assignments.

Write $`a=K/n`$. The resulting bounds are

**(1)**

```math
\mathbb E C_L\leq\mathrm{Ann}+40(U+1)n^2a^{1/4}
\quad\text{when all }u_c\leq U,
```

and, after the cap transfer,

**(2)**

```math
\mathbb E C_{\rm transferred}
\leq(1+805a^{1/12})\mathrm{Ann}
\quad\text{for arbitrary finite caps.}
```

These conservative constants give the same sufficient condition as the report, with a weaker exponent than one ninth, while the necessary condition and exact bounded-class lower family require a separate argument.

## 1. Retain classes in a single fluid problem

Let $`D_c`$ be class $`c`$'s empirical law and let $`w_c=m_c/n`$. For each law, define its testing threshold $`\tau_c`$ by

```math
\int(\tau_c-p)_+\,dD_c(p)=1.
```

Choose a threshold selector that immediately processes outcomes below $`\tau_c`$ and defers those above it, with a fixed convention at equality. Let $`b_c`$ be its immediate completion probability and $`\nu_c`$ the residual measure. The resulting testing block has completion mass $`b_c`$ and work per completion $`\tau_c`$. Its residual blocks have lengths at least $`\tau_c`$. This is Rozhoň's Lemma 3.1 and the block construction preceding Theorem 3.3, applied separately to each class.

For tested fractions $`q_c\in[0,1]`$, form the single global completion measure

**(3)**

```math
M_q=\sum_c w_c\left[q_c(b_c\delta_{\tau_c}+\nu_c)
+(1-q_c)\delta_{u_c}\right],
\qquad
\Phi=\min_q\frac12\iint\min(v,w)\,dM_q(v)dM_q(w).
```

The objective includes the waiting cost that each class imposes on the others through its cross-class pair terms.

To extend the prior fluid-envelope argument, consider a finitely supported $`D_c`$ with cell probabilities $`d_{cj}`$ and positive lengths $`p_{cj}`$. At a work budget $`x`$, use tested masses $`t_c`$, raw completion masses $`r_c`$, and processed positive masses $`z_{cj}`$ with

```math
0\leq t_c\leq w_cq_c,\quad
0\leq r_c\leq w_c(1-q_c),\quad
0\leq z_{cj}\leq d_{cj}t_c,
```

**(4)**

```math
\sum_c\left(t_c+u_cr_c+\sum_{j>0}p_{cj}z_{cj}\right)\leq x.
```

The completed mass is $`\sum_c(d_{c0}t_c+r_c+\sum_{j>0}z_{cj})`$. Every fluid schedule obeys these constraints. The replacement argument in prior Claim 3.5 applies within each class, representing its tested completions by its testing and deferred blocks using no more work. Combining these representations gives a fractional-knapsack selection from $`M_q`$.

Conversely, sort all blocks together by work per completion. Each testing block precedes its own deferred blocks, so this global order respects every exposure constraint. It attains the knapsack envelope at every budget. This proves (3) as the optimum fluid value, including interactions between classes.

The testing fraction can be chosen without continuous optimization over $`q`$. The tested completion measure is the law of $`\max(P_c,\tau_c)`$. If $`\tau_c<u_c`$, all its values are at most $`u_c`$, so replacing a raw block by tested mass weakly lowers the global shortest-first objective. If $`\tau_c\geq u_c`$, the raw block is weakly preferable. Thus $`q_c\in\{0,1\}`$ can be chosen. This argument uses $`P_c\leq u_c`$. It would need revision for a different raw-execution model.

## 2. An expected bound for predictable testing

Consider one class of size $`m`$ and one cell containing proportion $`d`$ of its occurrences. List the class's first-touch values as a latent uniform permutation. Let $`Y_l`$ indicate whether the value at position $`l`$ belongs to the cell and let $`A_l`$ indicate that this first touch is a test. Strengthen the benchmark by revealing raw outcomes after completion. Before a first touch, $`A_l`$ is predictable and the next occurrence is uniform among the remaining occurrences. Adaptive choices of which class to visit do not reveal an untouched value.

Let $`\mu_{l-1}`$ be the remaining cell fraction. At each class prefix $`k`$,

**(5)**

```math
\sum_{l\leq k}A_l(Y_l-d)
=\sum_{l\leq k}A_l(Y_l-\mu_{l-1})
+\sum_{l\leq k}A_l(\mu_{l-1}-d).
```

The first sum is a martingale, indexed by global first touches with zero increments on other classes. Its expected quadratic variation is at most $`md`$, so its expected maximum absolute value is at most $`2\sqrt{md}`$. For $`m>1`$, the finite-population variance formula gives

```math
\mathrm{Var}(\mu_{l-1})
=d(1-d)\frac{l-1}{(m-1)(m-l+1)}.
```

Taking absolute expectations and summing bounds the second term in (5), uniformly over $`k`$, by $`2\sqrt{md}`$. For $`m=1`$ the depletion drift is zero. Hence

**(6)**

```math
\mathbb E\max_{k\leq m}
\left|\sum_{l\leq k}A_l(Y_l-d)\right|
\leq4\sqrt{md}.
```

The estimate holds for the full class, not just a prefix separated from exhaustion. It uses the same finite-population variance underlying the source's sampling estimates, together with a martingale maximum bound. This replaces the source's truncated simultaneous high-probability event. It introduces no logarithmic restriction on $`K/n`$.

## 3. Lower-bound the adaptive informed benchmark

Use $`J`$ positive grid cells in each class, with endpoints $`ju_c/J`$, and keep zero separate. Rounding upward changes any duration by at most $`h=U/J`$ and keeps it below its class cap. For each class-cell pair, let $`\Delta_{cj}`$ denote the maximum discrepancy in (6). Cauchy–Schwarz gives

**(7)**

```math
\mathbb E\sum_{c,j}\Delta_{cj}
\leq4\sum_c\sqrt{m_c(J+1)}
\leq4\sqrt{(J+1)Kn}.
```

Fix a realized finite schedule and take $`q_c`$ to be its final tested fraction. At any operation boundary, the number of completed tested jobs in a cell is at most its expected proportion of that class's test count plus $`\Delta_{cj}`$. Remove only this excess from the positive completion counts. The total removed mass and excess zero completions are at most $`\delta=\sum_{c,j}\Delta_{cj}/n`$. The remaining aggregate state satisfies (4), and its rounded work is at most the real work plus $`hn`$.

Normalize time and completed counts by $`n`$. If $`K_{M_q^+}`$ is the knapsack completion curve for the rounded block measure, then

**(8)**

```math
C_{\rm finite}(x)\leq K_{M_q^+}(x+h)+\delta.
```

The curve inequality also holds between operation boundaries by monotonicity. Idling may be removed. Both schedules have normalized makespan at most $`U+1`$. Integrating unfinished mass in (8) loses at most $`h+(U+1)\delta`$. Minimizing over $`q`$ only weakens the lower bound.

Write $`\Phi_J`$ for the optimum fluid value of this rounded instance. Both the lower comparison and the learner below use this same grid, so no comparison of optimal selectors before and after rounding is needed. Therefore

**(9)**

```math
\frac{\mathrm{Ann}}{n^2}
\geq\Phi_J-\frac{U}{J}
-4(U+1)\sqrt{(J+1)a}.
```

The bound is uniform over all class sizes. It does not condition a fixed-prefix concentration statement on a decision to test.

## 4. Implement and perturb a global learned plan

A full-grid plan records classwise test probabilities and selectors, and one global block order respecting each class's test-before-deferred constraint. Before any reveal, mark each label in class $`c`$ independently for testing with probability $`q_c`$. Process each testing block in a uniform label order. After a reveal, use the specified selector mark to decide immediate versus deferred execution, then execute raw and deferred blocks in their prescribed order.

This is a class-aware version of the implementation in prior Claim 3.11. A learned block may have positive work but zero completion mass under the true law. Work and completion mass are therefore tracked separately, with no division by a true completion mass.

For a fixed plan $`\pi`$, its expected contribution for a pair of class-type inputs is a symmetric kernel $`H_\pi`$ bounded between zero and $`2(U+1)`$. A pair contributes the work performed on either job before the first member finishes. Uniform relative queue order and independent marks determine this kernel. Its fluid area for a measure $`\mu`$ on class-type pairs is

**(10)**

```math
F_\pi(\mu)=\frac12\iint H_\pi(x,y)\,d\mu(x)d\mu(y).
```

The sum over distinct occurrences is this product expansion with its diagonal removed. Adding each job's own work changes the expression by at most $`2(U+1)n`$. This gives the uniform implementation bound

**(11)**

```math
\left|\mathbb E C_\pi-n^2F_\pi(\mu)\right|
\leq2(U+1)n.
```

Here $`\mu`$ is normalized by the original $`n`$. The same bound holds for a surviving subpopulation, with the right side still bounded by $`2(U+1)n`$. For measures $`\mu`$ and $`\eta`$ with mass at most one, expanding the difference of their product measures gives

**(12)**

```math
|F_\pi(\mu)-F_\pi(\eta)|
\leq2(U+1)\|\mu-\eta\|_1.
```

Taking the minimum over the same full-grid plan family preserves this estimate. Thus the number of classes and bins does not enter the stability constant. These are direct extensions of the source's pair-accounting and fixed-plan stability arguments. They explicitly preserve the cross-class terms omitted by concatenating separately optimized class schedules.

## 5. Learn with unequal class sizes

Choose $`\rho\in(0,1]`$ and sample $`k_c=\min(m_c,\lceil\rho m_c\rceil)`$ labels per class. Test them, retain positive sample jobs for later execution, and estimate their rounded histograms. The total sample count $`S`$ satisfies $`S\leq\rho n+K`$. A completely sampled class contributes no surviving jobs.

Normalize all measures by the original $`n`$. Let $`\mu`$ be the full rounded class-type measure, $`\mu_{\rm rem}`$ the survivor measure, and $`\widehat\mu`$ the measure using the survivor class sizes but pilot empirical laws. The usual finite-population histogram estimate gives

**(13)**

```math
e=\mathbb E\sum_c\frac{m_c}{n}
\|\widehat D_c-D_c^+\|_1
\leq\sqrt{\frac{(J+1)K}{\rho n}},
\qquad
\mathbb E\|\widehat\mu-\mu_{\rm rem}\|_1
\leq e+\frac{2S}{n}.
```

The second estimate is conservative and also covers exhausted classes. Select a minimizing full-grid plan for $`\widehat\mu`$ and run it on the survivors. Conditional on the pilot, the surviving class assignments remain independently uniform. Apply (11) there. Applying (12) twice compares the learned plan with the optimal plan for $`\mu_{\rm rem}`$. Since $`\mu_{\rm rem}`$ is a submeasure of $`\mu`$ and all kernels are nonnegative, its optimal fluid cost is no greater than that of $`\mu`$.

The tests in the pilot prefix and the final executions of positive pilot jobs add at most $`2(U+1)nS`$ to the survivor cost. This charges the delay imposed on all unfinished jobs. Physical durations are no greater than the rounded durations supplied to the plan. The common rounded fluid comparison gives

**(14)**

```math
\frac{\mathbb E C_L}{n^2}
\leq\Phi_J
+(U+1)\left[
10(\rho+a)+4\sqrt{\frac{(J+1)a}{\rho}}+\frac2n
\right].
```

Take $`\rho=a^{1/4}`$ and $`J=\lceil a^{-1/4}\rceil`$ in both (9) and (14). Since $`J+1\leq3a^{-1/4}`$, $`a\leq a^{1/4}`$, and $`1/n\leq a`$, their combined remainder is at most $`(23+8\sqrt3)(U+1)a^{1/4}`$. This coefficient is less than 40, proving (1).

Every completion requires at least one unit of machine work, so $`\mathrm{Ann}\geq n(n+1)/2`$. Consequently (1) implies

**(15)**

```math
\frac{\mathbb E C_L}{\mathrm{Ann}}
\leq1+80(U+1)a^{1/4}.
```

This completes the bounded adaptation. No minimum class size and no fixed-$`K`$ assumption has been used.

## 6. Transfer any bounded learner to arbitrary caps

This section extends the bounded fluid comparison to arbitrary caps using the information-preserving projection and pairwise restoration argument from *The Cost of Knowing*.

Fix $`B\geq2`$. Require tests in classes with original cap greater than $`B`$. Replacing a raw operation by an adjacent test and execution increases its duration by a factor at most $`1+1/B`$, while any extra observation can be suppressed. Thus

**(16)**

```math
\mathrm{Ann}_{\rm mix}\leq(1+1/B)\mathrm{Ann}.
```

Keep all original classes. Give high classes virtual cap $`B+2`$ and clipped test outcomes $`q=\min(p,B)`$. Let $`t`$ count jobs with $`p>B`$ in these classes and set

**(17)**

```math
\Delta=\sum_{i\in T}(p_i-B)
+\sum_{\{i,j\}\subset T}(\min(p_i,p_j)-B).
```

For the benchmark, a clipped $`B`$ outcome can be refined by drawing an unused original occurrence from that same class's list of values at least $`B`$. The lists are fixed constants of the comparison policy, not hidden assignments supplied to the learner. This sequential refinement reproduces the original transcript under adaptive label choices. Compressing the physical clock saves at least $`\Delta`$ by self-and-pair accounting, giving

**(18)**

```math
\mathrm{Ann}_v\leq\mathrm{Ann}_{\rm mix}-\Delta.
```

The benchmark infimum is taken separately for each instance, allowing the comparison policy to use its fixed lists without revealing them to the learner.

An arbitrary bounded learner on the virtual instance need not test every high-class job. Normalize any requested high raw operation by testing and immediately executing its clipped duration, in time at most $`B+1`$. Suppress the test outcome from the original learner and advance its private clock by its requested $`B+2`$. Its simulated transcript is unchanged and the physical virtual schedule is shorter. All jobs were available initially and elapsed time reveals no outside information, so this clock compression is legal.

Now defer real tail executions from this normalized virtual schedule and finish them in increasing real duration. Relative to the virtual schedule, the self-and-pair tail increments total $`\Delta`$ plus at most one per pair involving a tail. Therefore

**(19)**

```math
C_{\rm real}\leq C_{v,\rm normalized}+\Delta+nt,
\qquad
nt\leq\frac{2\mathrm{Ann}_{\rm mix}}{\sqrt{B+1}}.
```

For the second inequality, the mixed clairvoyant cost is at least $`n(n+1)/2`$ and at least $`(B+1)t(t+1)/2`$. Take their geometric mean and then use the informed cost as an upper bound on the clairvoyant cost.

If a bounded learner has relative excess $`\epsilon_{B+2}`$, normalization and (18)–(19) give

```math
\mathbb E C_{\rm real}
\leq(1+\epsilon_{B+2})\mathrm{Ann}_{\rm mix}
-\epsilon_{B+2}\Delta+nt,
```

**(20)**

```math
\frac{\mathbb E C_{\rm real}}{\mathrm{Ann}}
\leq\left(1+\frac1B\right)
\left(1+\epsilon_{B+2}+\frac2{\sqrt{B+1}}\right).
```

Ordinary clipping monotonicity would leave an uncontrolled positive $`\Delta`$. The subtraction in (18) is essential.

For (15), choose $`B=\max(2,a^{-1/6})`$. Then $`B+3\leq5a^{-1/6}`$. With $`x=a^{1/12}`$, $`\epsilon_{B+2}`$ is at most $`400x`$, restoration adds at most $`2x`$, and forcing adds a factor at most $`1+x`$. Since $`x\leq1`$,

```math
(1+x)(1+402x)\leq1+805x,
```

proving (2). This is a weaker sufficient rate than our manuscript's rate, but it already yields the same vanishing-error condition for arbitrary caps.

## Relation to the report

The adaptation recovers vanishing relative error when $`K/n`$ tends to zero and gives the exponent one twelfth, while the report’s product-law potential gives the sharper exponent one ninth. The cap transfer in Section 6 uses the same information-preserving projection and restoration argument as the report, with an explicit normalization for high-cap raw operations. The necessity result and exact bounded-class lower family require the report’s separate lower-bound argument.
