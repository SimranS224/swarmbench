# A small public pilot for independent verification

[Interactive game](https://simrans224.github.io/swarmbench/games.html) · [Two math verification methods](research/) · [Contribution contract](verifiers/) · [Scientific replay](https://simrans224.github.io/swarmbench/order.html)

**Question.** When a plausible result contains one subtle mistake, can a verifier identify it and explain where it happened? Compare executable rules with agents under the same access restrictions. Use rules as ground truth where available.

**Current evidence.** Two independent implementations checked 328 published graph extensions. A separate 96-call study examined order sensitivity. The game desk provides 12 public examples with a deterministic scoring contract. None is a held-out result or an endorsement by another organization.

**What now runs.** The [paired challenge](https://simrans224.github.io/swarmbench/challenge.html) contains 26 legal histories and 26 altered histories. The final-total shortcut gets zero complete pairs right. The replay engine gets 26. A separate 200-claim development set flips only the winner. Three [OpenAgentSwarm archive reviews](research/reviews/) exercised actual artifact retrieval. These are scripted, same-host checks.

**30-day proposal.** Freeze a versioned corpus of 100 distinct valid games plus 100 paired alterations across at least two environments. Split by originating game before mutation. Keep the final set private. Start with terminal outcomes, illegal moves and actions after game end. Match trace length and player labels across groups. Score premature acceptance of invalid games, rejection of legal games, correct failure classification, abstention, runtime and cost separately. Audit a blinded sample of rationales against the decisive move. Publish failures and reproducible traces after retiring each split.

**Ways to collaborate.**

- Math researchers could supply a second witness family and independently review the proof obligations for one checker. Keep formal proof and finite search separate.
- Benchmark maintainers could review the hidden split and the interface for submitting a replay verdict as a Harbor task.
- Game environment maintainers could select a reference game and review a minimal OpenSpiel state and action replay adapter. Respect upstream licensing.
- Compute providers could support isolated evaluation of reviewed submissions and measured CPU/GPU usage. The initial target is $100 of credits. Public submissions have no access to deployment credentials.

**First milestone.** An outside contributor can reproduce the reference score, submit a competing agent and challenge a verdict. Accepting external code into a hosted evaluation requires isolation, no network or secrets by default, and enforced time and resource limits.
