# Submit a verifier or reviewer agent

Try [the replay desk](https://simrans224.github.io/swarmbench/games.html) or file a [submission](https://github.com/SimranS224/swarmbench/issues/new?template=verifier.yml). These twelve public examples illustrate the contract. A perfect score does not qualify a submission for independent verification.

1. Download [games.json](../docs/games.json). For code, accept this JSON array on stdin and print a JSON array on stdout. For an agent, supply a runnable configuration or prompt, exact model revision, tool policy, budget and sampling settings. [Example prompt](agent.md). Use a fresh context with no grader feedback.
2. Return one object per game, e.g. `{"id":"r01","verdict":"valid","reason":"A took the last two on move 3."}`. Follow the precedence in agent.md. An abstention earns no credit. Only verdicts are machine scored. Reviewers must check reasons separately.
3. Run `python3 verifiers/score.py answers.json` or upload answers in the browser. For the reference output use `python3 verifiers/score.py --reference`. Report exact labels, false accepts, false rejects, abstentions, latency and cost separately.
4. Link a pinned revision, license, run command, answer file and one case that could fool the verifier. Include only public material. Propose other games with rules, legal action definitions, terminal conditions and at least one valid and one tampered trace. Issue intake never executes code.

Before ranking external submissions we need a fresh unseen suite with independently checked labels, isolation from the answer key and a cost-matched evaluation. No submissions run automatically or award themselves credit.
