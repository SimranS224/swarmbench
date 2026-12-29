# Same requests, opposite kernel winners

[Explore the recorded timings](report.html) in a browser. The page works offline. [Full confirmation log](requests.csv) · [Scorer](queue_score.py)

Four equally popular matrices A, B, C and D. Compare ABCD repeated with 16 AB pairs followed by 16 CD pairs. Neither repeats a matrix on consecutive calls. One schedule revisits recent matrices sooner. A dispatch key that only stores shape, frequencies and immediate repetition treats the two workloads as identical.

## Confirmation with independent inputs

With 57,344 weights per matrix, packed won in arrival order and expanded won in pairs on both shapes, across all six seeds. The strongest baseline grouped all sixteen requests for each matrix within each 64-request window. It beat pairing in every trial. Each policy computed the same 2,048 integer results with different input vectors, writing outputs back to the original positions.

| Matrix | Paired, expanded | Grouped, expanded |
|---|---:|---:|
| 32 × 1,792 | 11.9% less time | 17.5% less time |
| 64 × 896 | 15.4% less time | 19.0% less time |

Entries are the median of six paired percentage reductions versus the faster arrival-order kernel per seed. Each time is the median of rounds 3–9. One M4, fixed input queues, single thread. Times include indexed input and output access but exclude packing, forming the schedule and waiting for requests. No claim about production latency, GPU inference or the novelty of batching. The two nonrepeating schedules isolate the failure of a simple dispatch key. Grouping is a separate performance baseline.

## How we got here

1. [Two-call pilot](PLAN.md). Two local OpenAgentSwarm swarms, each with one lead and three worker memberships, tested thresholds for two new row counts. The lead fetched and byte-compared each submitted answer. The shared judge saw both earlier proposals. The independent arm used a median. The serial comparison saw its earlier answers. All Qwen3-4B calls used local Superfluid and BaseRT with scripted prompts, one operator, six calls per arm. The groups used 1,221, 1,191 and 1,241 tokens respectively. Reviews checked the format only. The saved task IDs and root summaries are run logs, not standalone signed proofs.
2. On 64 cells excluding calibration probes, both swarms averaged 0.078% excess time versus 0.303% solo. A fixed threshold tied both. The difference came entirely from 56 rows. On all 88 cells the fixed rule beat both swarms, 0.084% versus 0.135%. The planned two-shape win failed. Three two-matrix traces gave no stable winner reversal.
3. [Four-matrix prediction](LOCALITY.md). A separate research agent proposed two active-set thresholds and a second proposed order and pairing controls. We froze these before measurement. At 57,344 weights the winner flipped in 12/12 comparisons. Across the full endpoint sweep the frozen rule averaged 0.493% excess versus 2.760% for the best hindsight table restricted to one choice per shape and seed across both traces. The rule failed on long blocks at 73,728 weights. This sweep reused a single input vector.
4. [New request test](REQUESTS.md). We froze the confirmation and added distinct input vectors plus the stronger grouped baseline. These experiments test scheduling. The result does not establish that swarms are better than a single agent.

## Replay from this directory

Use Python 3.9+ with the standard library. All archived results are local.

    python3 -B evaluate.py
    python3 -B locality.py
    python3 -B queue_score.py
    python3 -B -m unittest -q
    python3 -B report.py

On an Apple Silicon Mac with clang, collect fresh records to new destinations with
`python3 measure.py new-timings`, `python3 locality.py new-locality`, and `bash requests.sh new-requests.csv`.
Use a disposable copy to replace the archived inputs. Tests pin the published numbers.
To repeat the worker runs use a local Qwen3-4B-Instruct-2507 endpoint on 127.0.0.1 port 8453 and oas on PATH.
Run `bash swarm.sh fresh-independent independent` and `bash swarm.sh fresh-shared shared`.
For solo use `mkdir fresh-solo`, then run `python3 workers.py run solo ROLE fresh-solo fresh-solo/ROLE.json` replacing ROLE with crossing, scaling and judge in that order. Collection creates temporary local memberships. Only summaries and fixed prompts and answers are archived.

With the optional research-memory CLI, import `../transfer/finding.json` before `finding.json`. The new record limits generalization of the previous two-matrix result. It does not invalidate that earlier experiment.
