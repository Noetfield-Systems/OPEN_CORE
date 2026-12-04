# Integrate MACHINES into a research agent

For existing research agents with a source ledger and a draft containing explicit quotations, run the existing exact-quote checker before publication. It is complementary to retrieval, citation resolution and semantic evaluators; many research tools already implement some of these checks, so do not replace a working verifier without measured value.

```sh
pip install 'machines-open-core @ git+https://github.com/Noetfield-Systems/OPEN_CORE.git'
python examples/research_agent_gate.py examples/research-agent-bundle.json
```

Run from the cloned repository. The sample deliberately exits 1: two correct quotes, one quote attributed to the wrong source (even though it occurs in another source), one missing source. Use the existing source ID to look up the supplied snapshot, not the entire corpus. The script is a local integration example, not a new API or a new MCP tool. It does not retrieve documents or judge claims. An independently obtained digest is optional.

## Human and agent acceptance
Use the free [web demo](https://machines-open-core.vercel.app/quote-check?demo=1), then try your own public passage. For private data run locally. For MCP use the existing quote_integrity tool with the cited source text; inspect structuredContent. The example code demonstrates how to enforce source attribution in an agent's publication gate.

## Evidence of relevant existing workflows
- [Hermes grounded citations](https://github.com/NousResearch/hermes-agent/blob/main/skills/research/grounded-citations/SKILL.md): existing literal quote rejection; potential interoperability reference, not an unserved buyer.
- [Research Assistant citation checks](https://adityamhaske.github.io/Multi-Agent-Research-Assistant/docs/user-guide/citations/): snippet and bundle verification; compare rather than duplicate.
- [arxiv-research-agent](https://github.com/pavelgolikov/arxiv-research-agent): validates source chunks and has CI; potential benchmark collaborator.
- [Due diligence agents issue #24](https://github.com/zoharbabin/due-diligence-agents/issues/24): documented misattribution and normalization concern; assess current resolution before outreach.
- [ethos](https://github.com/docushell/ethos), [citefact](https://github.com/hearthresearch/citefact), [VeriQuote](https://github.com/vmnacar/veriquote): direct adjacent citation-verification alternatives. Do not claim superiority without matched tests.

Current focus: first successful external use and repeat execution; no new service or mandatory connector.
