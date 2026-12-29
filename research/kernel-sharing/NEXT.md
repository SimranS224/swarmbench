# Which problem should an agent team try next?

Start with a failure anyone can reproduce. Here it is the two-call workload, responsible for 93.4% of the transfer rule’s remaining loss. The pilot already revealed its answers, so score future proposals on new measurements.

## Candidate 1 — find the smallest workload that breaks a dispatch rule

Give one worker arithmetic correctness checks, a second the search over sizes, and a third the search over irregular weight-switch traces. Let each post exact counterexamples with the seed, machine, timing uncertainty and workload conditions. Another worker can shrink or retest them. The solo agent gets the same search tools and can reuse all its observations.

Freeze a minimum meaningful slowdown before collection. Retest candidates in randomized order in separate processes. Score distinct reproducible failures per budget and the worst slowdown left after patching on withheld traces. Deduplicate equivalent failures by workload family. Compare with a systematic sweep and random search. Drop the model approach if either cheap baseline wins.

## Candidate 2 — improve a real inference kernel across deployment shapes

Use [KernelBench](https://arxiv.org/abs/2502.10517) as a source of executable workloads. Pick a reduction and a fused operator. One worker proposes layouts, another searches corner cases, and another profiles bottlenecks. Run candidate code only in an isolated disposable environment. Verify against a reference over held-out dimensions, strides, dtypes and boundary values. Use synchronized timings and a tuned reference. A faster incorrect submission earns no credit.

## How to attribute a win

[Google Research’s scaling study](https://research.google/blog/towards-a-science-of-scaling-agent-systems-when-and-why-agent-systems-work/) motivates separating parallel search from sequential refinement. [Scaling Inference-Time Compute with Teams of Coding Agents](https://arxiv.org/abs/2610.17471) motivates varying the stage that gets extra workers.

Randomize assignment within each task family. Compare one iterative agent, independent restarts, workers with a shared board, and the same workers with reusable evidence from earlier families. Include a solo agent with the same evidence. Match total accelerator time including generation, retries, reviews and tests. Also report wall time, prompt and completion tokens, and duplicated runs. Keep held-out results out of memory. Treat workload families as the units of replication. Report all attempts and uncertainty. A board beating isolated workers alone does not establish a swarm advantage.
