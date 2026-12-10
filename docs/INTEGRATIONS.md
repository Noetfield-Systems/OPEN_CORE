# Agent integrations

## Local stdio
Install `machines-open-core[mcp]` from the Git repository. Configure a compatible client's local stdio server:
```json
{"mcpServers":{"machines":{"command":"machines-mcp","args":[]}}}
```
The executable must be on the client's PATH. Local inputs are processed by the local package. Verify discovery and call `quote_integrity` with the documented example.

## Remote Streamable HTTP
Endpoint: `https://mos.noetfield.com/mcp`. The implementation uses the official Python MCP SDK in stateless mode. Transport initialization, tools/list and tools/call have passed CI integration tests. Hosted REST/MCP parity was previously verified; named-client execution remains separate. Use only nonconfidential inputs with the public Alpha.\n\nOrdinary browser, HEAD and search-crawler requests receive a human-readable HTTP 200 endpoint explainer with `X-Robots-Tag: noindex, nofollow`; the endpoint remains crawlable so search engines can read that directive, but it is not included in the human-page sitemap. MCP streaming GET requests must explicitly send `Accept: text/event-stream`. Standard MCP POST requests should send `Accept: application/json, text/event-stream`.

### Claude Code
```sh
claude mcp add --transport http machines https://mos.noetfield.com/mcp
```
### Codex
```sh
codex mcp add machines --url https://mos.noetfield.com/mcp
```
### Cursor (compatible remote config)
```json
{"mcpServers":{"machines":{"url":"https://mos.noetfield.com/mcp"}}}
```
These are setup recipes, not evidence of successful named-client execution or official listing. Check your client version. ChatGPT official app listing and authentication are not implemented. GitHub, Python SDK and CLI are the currently published distribution routes.

## Troubleshooting
Check executable path, client MCP transport support, endpoint URL, HTTP request limits and the machine's exact input schema. For sensitive data prefer local execution. Report reproducible nonconfidential errors in GitHub Issues.
