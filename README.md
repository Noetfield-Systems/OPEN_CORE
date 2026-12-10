# MACHINES by Noetfield Systems

**MACHINES — the evidence and instrument layer for AI agents.** Catch altered quotations, structure supplied evidence and inspect bounded commercial and economic signals with free, open-source tools for AI agents and humans.

**Published and operated by Noetfield Systems Inc.** [Company profile](https://www.noetfield.com/applications/#portfolio-machines) · [Official MACHINES site](https://mos.noetfield.com) · [Open-source source](https://github.com/Noetfield-Systems/OPEN_CORE)

[Public source demo](https://mos.noetfield.com/quote-check?demo=public) · [Synthetic quick demo](https://mos.noetfield.com/quote-check?demo=1) · [Connect MCP](https://mos.noetfield.com/connect) · [CI action](actions/quote-check/action.yml) · [Agent skill](skills/quote-check/SKILL.md) · [Feedback](https://github.com/Noetfield-Systems/OPEN_CORE/issues/new/choose)

[Reproducible case study](docs/CASE-STUDY-QUOTE-INTEGRITY.md) · [Try your own workflow and share honest feedback](https://github.com/Noetfield-Systems/OPEN_CORE/issues/1)

## See a wrong quote get caught

Run without cloning the repository (requires uv and Git):

```sh
uvx --from git+https://github.com/Noetfield-Systems/OPEN_CORE.git machines-quote-check --demo
```

Expected synthetic demo: 2 quotations found, 1 altered quotation rejected. The demo exits 0 if those expected results are observed.

Use your own local text and JSON list of quotations:

```sh
uvx --from git+https://github.com/Noetfield-Systems/OPEN_CORE.git machines-quote-check report.txt quotes.json
```

Exit 0: all quotations found; 1: at least one failed; 2: invalid input. No source upload for local execution. For CI use a reviewed immutable commit of the [quote-check action](actions/quote-check/action.yml). See [examples and usage](docs/QUOTE-CHECK.md).

Public alpha. [Website](https://mos.noetfield.com) · [Playground](https://mos.noetfield.com/playground) · [API docs](https://mos.noetfield.com/api/docs). Local-first, no account or API key; optional browser usage analytics, off by default. No CLI telemetry. Six instruments: document snapshots, quote integrity, entity candidates, vector retrieval, commercial signal review, and opportunity cost. No independent semantic verification or production claim.

## Reproducible public-source demonstration

See [the National Archives fixture](examples/public-evidence/README.md). Release artifacts include the actual browser recording (GIF/MP4) and downloadable evidence reports when the release has been published. The alteration is intentional and is not a recorded AI model output.

## Professional integration and assessment

The free core remains free. For AI citation integrity assessments, RAG evidence integration, batch verification implementation, or private deployment engineering, [request a scoped proposal](mailto:operations@noetfield.com?subject=Machines%20evidence%20engineering%20inquiry). Deliverables, acceptance, price and payment terms are agreed in writing before paid work. A managed hosted SLA or unlimited processing is not offered as a live product.

## Install

```sh
python -m pip install 'machines-open-core[mcp] @ git+https://github.com/Noetfield-Systems/OPEN_CORE.git'
machines --list
```

Clone the repo to run `machines quote_integrity examples/quote.json`. Run `machines-mcp` for local stdio MCP. Configure your client with command `machines-mcp` and no args. See [Machine Spec](machines_open_core/spec.json), [integration guide](docs/INTEGRATIONS.md), and [evaluation](docs/EVALUATION.md).

Free local execution and free public alpha for nonconfidential examples. No account or payment required to try the available instruments. PyPI and official marketplace approvals are not claimed.

## Test

```sh
python -m pip install -e '.[mcp]'
python -m unittest discover -s tests -v
python benchmarks/run.py
```

## Hosted alpha

The shared FastAPI app exposes `/api/machines`, `/api/run/{machine}`, `/api/openapi.json`, `/mcp` (stateless Streamable HTTP), and `/llms.txt`. The public alpha accepts bounded nonconfidential inputs; use the local SDK for sensitive material. To run locally: `pip install -e '.[web]'` then `uvicorn app:app`. No marketplace approvals, paid plans, external benchmark parity or production verification are claimed.

## Documentation
- [Product & use cases](docs/PRODUCT.md)
- [Quickstart](docs/QUICKSTART.md)
- [Machine reference and schemas](docs/MACHINES.md)
- [MCP integration guide](docs/INTEGRATIONS.md)
- [Benchmark evidence and evaluation methodology](docs/EVALUATION.md)

## Verify a cited document locally

```sh
python -m pip install 'machines-open-core[documents] @ git+https://github.com/Noetfield-Systems/OPEN_CORE.git'
machines verify bundle.json --report report.html --badge quote-check.svg
```

Use explicit quotations with local TXT/MD, text-layer PDF or EPUB sources. Reports highlight matching extracted text and include page or section locations. Exact containment is not factual verification. See [bundle format and limits](docs/VERIFY.md). Reports may contain sensitive excerpts; review before sharing.

## Install the agent skill

```sh
npx skills add Noetfield-Systems/OPEN_CORE --skill quote-check
```

Select your agent in the installer. The skill contains instructions for local CLI or public MCP execution; it does not install or authorize an MCP server automatically. Review the [skill source](skills/quote-check/SKILL.md). Set `DISABLE_TELEMETRY=1` to opt out of the upstream installer’s telemetry. Directory indexing and named-client runtime use are separate from installation.

## Connect your agent

[Add to Cursor](https://cursor.com/install-mcp?name=MACHINES&config=eyJ1cmwiOiJodHRwczovL21vcy5ub2V0ZmllbGQuY29tL21jcCJ9) · [Claude, ChatGPT, Codex setup](https://mos.noetfield.com/connect) · [Community](https://mos.noetfield.com/community)

Official website: https://mos.noetfield.com. Remote MCP: `https://mos.noetfield.com/mcp`. Existing installations using the previous endpoint remain compatible. Public Alpha. See [launch kit](docs/LAUNCH.md) and [registry manifest](server.json). The registry listing was previously verified; named-client testing is separate from configuration recipes.

[Provider connections](https://mos.noetfield.com/connections) · [Provider setup and privacy](docs/PROVIDER-CONNECTIONS.md)

## Public alpha acceptance
[Resource bounds, privacy, terms, and reproducible release checks](docs/PUBLIC-ALPHA-ACCEPTANCE.md). [Privacy](https://mos.noetfield.com/privacy) · [Terms](https://mos.noetfield.com/terms). Hosted invocation counts are content-free; normal infrastructure metadata may exist. Local CLI has no telemetry.

## Adoption and privacy
[Optional usage measurement, free-core commitment and distribution](docs/ADOPTION.md). Public source and quote content are not included in analytics. No payment is needed for any available public instrument.

## Build in public
[Release plan](docs/RELEASE-PLAN.md) · [Feedback ledger](docs/FEEDBACK.json) · [Changelog](CHANGELOG.md) · [Release tracker](https://github.com/Noetfield-Systems/OPEN_CORE/issues/2) · [Human usability study](https://github.com/Noetfield-Systems/OPEN_CORE/issues/1). Automated scenarios are not human reviews.

[Growth benchmark research and adoption experiments](docs/GROWTH-BENCHMARKS.md).

## Research-agent integration
[Source-bound quotation gate](docs/RESEARCH-AGENT-INTEGRATION.md) · [Runnable bundle example](examples/research_agent_gate.py). Check a quotation against its own cited source, including wrong-source and missing-source cases, before publication. Uses the existing local engine.
