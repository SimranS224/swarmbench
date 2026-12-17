# Two different tasks

## 1. Can the checker catch a game that kept going?

[Interactive challenge](https://simrans224.github.io/swarmbench/challenge.html) · [Inputs](../../docs/challenge.json) · [Results](../../docs/challenge-results.json)

Players alternate adding 1–3 to a shared total, starting from zero with A. Whoever first reaches or exceeds the target wins immediately. Accept only a complete legal trace with the correct claimed winner.

In the shortest example the target is nine and B claims victory. With moves 3,3,2,3 the total reaches eleven on move four, played by B. With moves 3,3,3,2 the game ended on move three. A won. The fourth move is illegal. Final sum and number of moves are unchanged.

We rotated moves in 50 legal Race games, keeping the first rotation per game that continued after reaching the target. This produced 26 distinct alterations. Each is paired with the original. A checker using only total and parity accepted both members of every pair. Sequential replay got both right on all 26, confirmed by an independent prefix-sum calculation. These adversarial examples were selected to expose this shortcut, so the observed error rate is not a population estimate or an LLM result.

From the repository root with Python 3.10 or newer:

    python3 verifiers/pilot/generate.py
    python3 verifiers/pilot/adversarial.py > verifiers/pilot/early-end.json
    python3 verifiers/pilot/challenge.py

Submit your own mapping from every ID to a Boolean with the [local browser scorer](https://simrans224.github.io/swarmbench/challenge.html) or run:

    python3 verifiers/pilot/challenge.py my-verdicts.json

The pair metadata and labels are public. This is a development exercise. No private ranking or generalization claim.

## 2. Can the judge distinguish opposite winner claims?

[Protocol](PROTOCOL.md) · [200 inputs](games.json). Each of 100 legal trails appears twice with opposite claims. A local model run is separate from task 1. This ablation intentionally allows turn counting. It does not measure illegal-move detection. The two tasks overlap. Never treat one as a held-out evaluation of a system tuned on the other.

For reproducibility, judge.py uses llama-cpp-python and the Qwen2.5 1.5B Instruct Q4_K_M file at ~/.cache/biomodels-pilot/qwen.gguf. It checks the model hash before running. The scorer uses only Python's standard library.

    python3 verifiers/pilot/judge.py
    python3 verifiers/pilot/score.py verifiers/pilot/predictions.json

Each decision is saved atomically. Restart only with matching inputs, prompt, weights and runtime. Use a new directory for a different configuration.
