# SwarmBench
[Discoveries](https://simrans224.github.io/swarmbench/) · [Propose a study](https://github.com/SimranS224/swarmbench/issues/new/choose)

## Math and health

[Read the methods](docs/method.md) and [inspect the aggregate results](docs/findings.json). The checksum demonstration and ClinVar cohorts are earlier studies.

## Reproduce the order study scoring
Run `python3 replay.py` with Python 3.10+ from this checkout. This recomputes the score from recorded model choices and archived pass flags. It does not run the original simulations or regenerate model answers.

The first study uses the six BioModels pilot panels with multiple legacy recipes. [Pinned Xu collection](https://github.com/sys-bio/Developing-a-workflow-for-creating-OMEX-files/tree/72e4c0693c2d5945587d58c4087a6faba1dc6c77) (MIT collection, original publication rights vary). Frozen pilot inputs from December 2, 2026. Local [Qwen2.5 1.5B Instruct Q4_K_M](https://huggingface.co/Qwen/Qwen2.5-1.5B-Instruct-GGUF) with greedy constrained decoding. Each strategy tries every recipe order. A robust success requires passing every order for a case. Two cases have no passing native recipe. Consistency measures choosing the same file across orders, even if wrong.

This exploratory search used known cases and adapted to intermediate scores. Treat the apparent winner as a lead for a new holdout. Some papers can recur. Never treat permutations as independent studies. Stable letters encode original positions. Agreement under that intervention can reflect a label preference.

## Contribute
Start with an independent recount of one case. File a review with the selected filenames, source version, calculation and any discrepancies. Proposals go to human review for importance, feasibility and independent verification. Public text cannot trigger compute. The Modal worker only recomputes scores on approved data. The live inference study ran on exe.dev. No clinical use.

## Private compute
A maintainer with Modal credentials can deploy with `modal deploy modal_worker.py` and invoke `python dispatch.py` for digest approval instructions. Only run the dispatcher on one designated coordinator. It reserves $1 per unique approved archive per UTC month with a $100 local ceiling. Failures retain the reservation. Private Modal calls made outside the dispatcher are outside that ledger. No GPU or user-provided code is enabled.
