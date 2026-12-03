# MACHINES / OPEN_CORE

**Specialized instruments for AI agents and humans.**

Public alpha. Local-first, no account, no API key, no telemetry. Evidence integrity, commercial signal review, and opportunity cost. No independent semantic verification or production claim.

## Install

```sh
python -m pip install 'machines-open-core[mcp] @ git+https://github.com/Noetfield-Systems/OPEN_CORE.git'
machines --list
```

Clone the repo to run `machines quote_integrity examples/quote.json`. Run `machines-mcp` for local stdio MCP. Configure your client with command `machines-mcp` and no args. See [Machine Spec](machines_open_core/spec.json), [integration guide](docs/INTEGRATIONS.md), and [evaluation](docs/EVALUATION.md).

Free local execution. Hosted credits and premium services are planned, not live. PyPI and official marketplace approvals are not claimed.

## Test

```sh
python -m pip install -e '.[mcp]'
python -m unittest discover -s tests -v
python benchmarks/run.py
```
