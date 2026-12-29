# When should a worker trust another worker’s kernel timings?

[Follow-up investigation with two local swarms and four matrices](repair/README.md) · [Interactive timings](repair/report.html)

On one Apple M4, **the same matrix shape needed opposite kernel choices**. Take 40 rows and 2,560 columns. When switching weights every call, the expanded kernel took 16–18% longer than packed across four seeds. When switching every 32 calls, expanded took 13–17% less time than packed. Both use the same signed 4-bit weights and 8-bit input. Only the storage and computation differ between kernels. We checked each output against the same integer reference.

## A small, reusable result

We learned two thresholds from an initial sweep and froze them before measuring a new grid. A worker only needs the matrix size and whether the workload switches weights every call.

```python
threshold = 79872 if switches_every_call else 135168
kernel = "dot" if rows * columns > threshold else "tiled"
```

On the follow-up grid this rule beat **every lookup table limited to one decision per matrix shape and seed** under our equal-weight metric. This includes a table filled in after seeing the answers.

| Policy | Mean excess time | Worst excess | Slower choices out of 1,008 |
|---|---:|---:|---:|
| Best size-only table in hindsight | 0.723% | 18.77% | 86 |
| Two frozen thresholds | **0.088%** | 7.02% | 34 |
| Earlier footprint rule | 1.079% | 17.31% | 130 |

For each cell, divide the chosen kernel’s median time by the faster kernel’s median time, subtract one and report a percentage. For each shape and seed, sum those losses over seven reuse lengths separately for each kernel. Take the smaller sum. No fixed choice for that shape and seed can score lower. Recompute the minimum when changing the workload mix.

The new rule won in all eight row-count and seed combinations. **Two consecutive calls account for 93.4% of its remaining excess.** Without that length the rule averaged 0.007% versus 0.778% for the refitted table. The newer rule also changed thresholds, so the comparison with the old footprint rule cannot isolate the effect of adding a bit. Both use the bit.

[Follow-up plan](TRANSFER.md) · [Raw timings and portable finding](transfer/) · [Scorer](transfer.py)

## Did sharing help the models?

We ran Qwen3-4B-Instruct-2507 locally via Superfluid and BaseRT. Three simulated workers each chose a threshold for a different reuse length. Each got four measured winners. With a shared board they could see the other workers’ labeled winners too. The serial model saw the same board and its previous decisions. All arms made three calls per trial. Inputs did not include timing margins. These were simulated roles using one model and a script.

| Initial grid, 288 unmeasured decisions per policy | Mean excess time | Total model tokens |
|---|---:|---:|
| Isolated workers | 9.85% | 3,388 |
| Workers with shared measurements | 9.14% | 4,242 |
| Serial model with previous decisions | 8.28% | 4,484 |
| Nearest width, ignoring reuse | 2.64% | 0 |
| Nearest width, matching reuse | 1.03% | 0 |
| Fit one boundary per reuse using timing margins | 0.65% | 0 |
| Earlier footprint rule, no probes | **0.48%** | 0 |

These are the exploratory numeric-prompt results. The [first run](responses.jsonl) produced 72 truncated nonanswers. Its apparent 1.03% score came entirely from the fallback. A [second run](numeric.jsonl) with an explicit numeric system instruction returned 72 valid integers, but isolated workers chose “never packed” 24 times out of 24. The board improved on isolation in only two trials and tied in six. The serial arm did best among the model arms. Token usage and caching varied. Identical call counts do not establish equal compute. Repeated prompts and shared measurements make individual decisions dependent.

**Decision for SwarmBench:** use deterministic selection here. Preserve workload conditions when storing findings. Reserve model comparisons for proposing new kernels or finding counterexamples that a cheap rule misses. This experiment supports no claim that a swarm outperforms a solo model.

## Replay

From this directory, Python 3.9+ and the standard library suffice. No model or network is needed.

```sh
python3 -B score.py
python3 -B transfer.py
python3 -B -m unittest
```

To import the local evidence with a build of the proposed research-memory CLI, run
`oas memory add transfer/finding.json`, then `oas memory verify ID` with the returned ID.
This checks file integrity. The scoring commands above check the numbers.

For fresh timings on an Apple Silicon Mac with clang, use
`bash collect.sh "$PWD/kernels" new-pilot` and
`bash collect.sh "$PWD/kernels" new-transfer transfer`. To score replacements, use a disposable copy with the new directories in place of raw and transfer. Answers are pinned to the original probes. A changed pilot may invalidate the frozen thresholds or saved prompts. For fresh model decisions, use a disposable copy without the two JSONL files, start the named model on 127.0.0.1 port 8453, then run `python3 run.py --collect` and `python3 run.py --numeric --collect`. Existing logs are validated and resumed. [Initial design and amendment](PLAN.md).

The kernel sources are unchanged from the local OpenAgentSwarm research branch, commit 308c2d2c, experiments/q4, with its [Apache 2.0 license](kernels/LICENSE). The C harness adaptation is in collect.sh. Raw directories contain source digests and hardware details. Measurements use two distinct weight arrays, one thread, fixed inputs, and known periodic reuse. Packing, dispatch overhead, model inference and the cost of learning the workload pattern are excluded. These are two grids on one CPU. No GPU, production traffic or token throughput was measured.
