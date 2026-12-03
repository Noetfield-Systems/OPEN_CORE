# Evaluation and benchmark evidence

## Recorded checks — release 0.1.0a2, 2026-12-03
- [CI run 47206722773](https://github.com/Noetfield-Systems/OPEN_CORE/actions/runs/47206722773): 13/13 Python unit and integration tests passed; desktop and mobile browser journeys passed; package distribution built. Quote containment microbenchmark: 100/100 synthetic cases, median 0.0342845 ms in the recorded runner. This is synthetic correctness, not semantic accuracy or remote latency.
- [Latest release CI](https://github.com/Noetfield-Systems/OPEN_CORE/actions/runs/47206830596): successful test job including browser journeys.

## Reproduce
```sh
python -m pip install -e '.[web,mcp]'
python -m unittest discover -s tests -v
python benchmarks/run.py
```

## Comparative evaluation protocol
Use identical inputs, versions, gold labels and declared tolerances for each candidate. Compare quote integrity against a standard-library SHA-256 plus exact substring baseline; use labelled supported, contradicted and unrelated claims for semantic evaluation tools (Ragas, DeepEval and Guardrails). These tasks must not be pooled as one accuracy score. Include missing evidence, tampered text, valid but misleading quotes, stale evidence and unknown economics inputs. Report sample count, precision, recall, false positives, false negatives, p50/p95 latency, cost per accepted outcome, environment, and reproducible artifacts. No independently measured competitive percentages exist yet. No parity score or superiority claim.

Product maturity comparisons (docs, installation, API, auth, billing) are a separate assessment, not benchmark accuracy. References: https://docs.firecrawl.dev/introduction, https://docs.crawl4ai.com/core/self-hosting/, https://docs.arcade.dev/en/references, https://docs.composio.dev/, https://docs.ragas.io/en/latest/concepts/metrics/available_metrics/, https://deepeval.com/docs/metrics-faithfulness.
