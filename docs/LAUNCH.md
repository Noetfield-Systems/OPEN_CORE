# Launch kit — public Alpha

Audience: research-agent builders, RAG engineers, coding-agent developers, and MCP integration maintainers. Initial wedge: source snapshot and quotation integrity, with complementary entity matching, vector retrieval and economic instruments. These are deterministic primitives, not a truth detector or replacement for Ragas/DeepEval.

## Show HN draft (publish after public smoke passes)

Show HN: MACHINES – catch wrong quotations before publication

Try a report with two real quotations and one altered number. The quote check shows exact source locations and rejects the altered quote; it can run in your CI. I’m building a local-first collection of inspectable tools for agents: document snapshots, quote integrity, entity candidates, vector ranking, commercial signal rules and opportunity-cost scenarios. The same Python implementation is callable through CLI, REST and MCP. The project is in Alpha; I’d like feedback on which evidence workflow actually saves you time. Try the playground or use the MCP endpoint with your existing client.

https://machines-open-core.vercel.app/quote-check?demo=1
https://github.com/Noetfield-Systems/OPEN_CORE

## LinkedIn draft

AI agents should not have to reinvent basic evidence and calculation tools on every run. We are releasing MACHINES Open Core Alpha: six bounded instruments, local SDK/CLI, browser playground, REST and MCP. Try a synthetic workflow and tell us what your agent needs next. Source and limitations are public. https://machines-open-core.vercel.app

## Distribution checklist

- Public GitHub and developer install.
- Official MCP Registry manifest: server.json. Publication requires namespace authentication, e.g. GitHub Actions OIDC. No listing claimed.
- Cursor install link and custom MCP setup for Claude/ChatGPT.
- Publish announcements from the actual founder account. No artificial stars.
- Measure first executions, returning usage, external contributions and qualified inbound demand separately. No covert telemetry.
