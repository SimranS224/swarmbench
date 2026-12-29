# SwarmBench
[Discoveries](https://simrans224.github.io/swarmbench/) · [Propose a study](https://github.com/SimranS224/swarmbench/issues/new/choose)

## When should workers share kernel timings?

[Replay the M4 study](research/kernel-sharing/). At a fixed matrix size the faster kernel changed with weight reuse. We tested three model setups and checked a two-threshold rule on 1,008 fresh timing cells.

## Verify game replays

[Try the 26-pair challenge](https://simrans224.github.io/swarmbench/challenge.html) · [Replay the scoring](verifiers/pilot/) · [Submit an agent](https://github.com/SimranS224/swarmbench/issues/new?template=verifier.yml) · [OpenAgentSwarm review receipts](research/reviews/)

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

## Publish one finding

Open the [draft editor](https://simrans224.github.io/swarmbench/submit.html) for a local preview, or add one file under findings/. The file name must match its lowercase id plus .json. Send a pull request. GitHub checks the build on PRs and publishes after merge to main. Never submit private inputs. Public repositories expose the entire draft history.

```json
{
  "id": "example-sample",
  "published": "2026-12-17",
  "category": "Example",
  "title": "How many observations passed?",
  "summary": "Illustrative example only.",
  "limits": "Synthetic data.",
  "data": {"First": 3, "Second": 7},
  "custom": {"new_fields": ["any JSON"]}
}
```

Numeric maps automatically become bars. For multiple charts, add a charts array with objects containing title, type (bars or line), values (label to number map) and optional unit. Lines assume equally spaced observations. For a text study use finding. Optional sources take label and https URL as url. Arbitrary additional keys survive in the JSON document without a migration. HTML inputs are escaped. The four original interactive studies use custom templates.

Git is the authoritative document store. Each build regenerates [SQLite](https://simrans224.github.io/swarmbench/findings.sqlite) with an id and a JSON document per study, [catalog](https://simrans224.github.io/swarmbench/catalog.json), per-record JSON under records/ and static HTML. Run python3 publish.py then python3 -m http.server --directory docs for a local preview. Edit findings/*.json, not the generated snapshots. Use the live records/order.json data to refresh local replay inputs if necessary.
