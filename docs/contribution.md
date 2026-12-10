# Contribution and experimental scope

The manuscript studies a finite workload with public classes and hidden duration multisets. It compares a learner with an informed benchmark that knows those multisets but not their random assignment to job labels. Both pay testing and execution costs.

The upper construction uses established scheduling priorities and empirical class laws. The closest upper-bound source is Rozhoň’s [Test or Run? Scheduling Jobs of Unknown Length](https://arxiv.org/abs/2608.30911v1). The completed source comparison found that extending its bounded construction to public classes is routine in method. Section 3 of the manuscript gives the prior-work context. The cap reduction adds a coupling argument, and the draft's rate is a quantitative refinement without a matching rate lower bound.

The remaining theoretical claim centers on the necessary and sufficient class-count boundary and the completion-cost obstruction used to prove necessity. The draft includes a persistent-loss family without singleton classes. These are incremental theorem-level claims. The repository does not claim a fundamentally new scheduling policy or settled publication priority.

The experimental study illustrates the cost of sampling in bounded synthetic workloads. Completed pilots finish sampled jobs immediately. Deferred pilots retain observed jobs for later scheduling. Both use the same sampled labels in paired comparisons. The known-proportions control receives initial class laws and keeps them fixed, which makes it different from the adaptive informed benchmark in the theorem.

The plots normalize completion costs by a realized clairvoyant lower bound. They do not measure the theorem's asymptotic ratio to the informed benchmark. They also do not test the cap-uniform exponent, the arbitrary-partition necessity theorem or a production scheduler. The completed-pilot guarantee is not asserted for the deferred variant.

The separate RL pilot investigates learned stopping in a small planning problem. It did not establish a utility improvement over its selected cheap control. Its results support neither the scheduling theorems nor a new RL algorithm claim.
