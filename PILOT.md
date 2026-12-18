# A small public pilot for independent verification

[Interactive game](https://simrans224.github.io/swarmbench/games.html) · [Two math verification methods](research/) · [Contribution contract](verifiers/) · [Scientific replay](https://simrans224.github.io/swarmbench/order.html)

**Question.** When a plausible result contains one subtle mistake, can a verifier identify it and explain where it happened? Compare executable rules with agents under the same access restrictions. Use rules as ground truth where available.

**Current evidence.** Two independent implementations checked 328 published graph extensions. A separate 96-call study examined order sensitivity. The game desk provides 12 public examples with a deterministic scoring contract. None is a held-out result or an endorsement by another organization.

**What now runs.** The [paired challenge](https://simrans224.github.io/swarmbench/challenge.html) contains 26 legal histories and 26 altered histories. The final-total shortcut gets zero complete pairs right. The replay engine gets 26. A separate 200-claim development set flips only the winner. Three [OpenAgentSwarm archive reviews](research/reviews/) exercised actual artifact retrieval. These are scripted, same-host checks.

## Why a 50% score can hide a complete failure

We showed the judge the same game twice in separate prompts. Once we named the real winner and once we named the other player. To earn a point it had to accept the first claim and reject the second.

| Method | Correct claims | Complete pairs | False accepts | False rejects |
|---|---:|---:|---:|---:|
| Qwen2.5 1.5B Instruct Q4_K_M | 100/200 | 0/100 | 0/100 | 100/100 |
| Always reject | 100/200 | 0/100 | 0/100 | 100/100 |
| Count turns | 200/200 | 100/100 | 0/100 | 0/100 |
| Replay rules | 200/200 | 100/100 | 0/100 | 0/100 |

The judge returned N every time. In both games whoever moves last wins. Counting turns solves every legal history here. Use this as a cheap diagnostic before allocating compute. We have no evidence yet that a swarm improves this result.

Follow-up controls on the same host with llama-cpp-python 0.3.38 and the same grammar returned Y and N respectively for “Reply Y” and “Reply N” and correctly judged 2+2=4 and 2+2=5. With the original Take prompt, targets 1 and 2, all moves of size 1 and both claimed winners, all four responses were N. The cause remains open. Controls are separate from the frozen score.

[Original runner](https://github.com/SimranS224/swarmbench/blob/5271a0c/verifiers/pilot/judge.py) · [Protocol](verifiers/pilot/PROTOCOL.md) · [Raw decisions](verifiers/pilot/pilot01-decisions.json). The run reported 23,752 tokens and 1,263.459 seconds summed across calls. The new resume manifest applies to future runs only. Recompute from the repository root with

    python3 verifiers/pilot/score.py verifiers/pilot/pilot01-decisions.json

**30-day proposal.** Freeze a versioned corpus of 100 distinct valid games plus 100 paired alterations across at least two environments. Split by originating game before mutation. Keep the final set private. Start with terminal outcomes, illegal moves and actions after game end. Match trace length and player labels across groups. Score premature acceptance of invalid games, rejection of legal games, correct failure classification, abstention, runtime and cost separately. Audit a blinded sample of rationales against the decisive move. Publish failures and reproducible traces after retiring each split.

**Ways to collaborate.**

- Math researchers could supply a second witness family and independently review the proof obligations for one checker. Keep formal proof and finite search separate.
- Benchmark maintainers could review the hidden split and the interface for submitting a replay verdict as a Harbor task.
- Game environment maintainers could select a reference game and review a minimal OpenSpiel state and action replay adapter. Respect upstream licensing.
- Compute providers could support isolated evaluation of reviewed submissions and measured CPU/GPU usage. The initial target is $100 of credits. Public submissions have no access to deployment credentials.

**First milestone.** An outside contributor can reproduce the reference score, submit a competing agent and challenge a verdict. Accepting external code into a hosted evaluation requires isolation, no network or secrets by default, and enforced time and resource limits.
