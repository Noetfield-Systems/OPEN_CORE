# Public alpha acceptance — scoped engineering evidence

Noetfield Machines remains a free public alpha. This is not a certification, independent legal review, or promise of production readiness.

| Concern | Implementation / evidence |
|---|---|
| Public abuse | Vercel project WAF: 60 POST requests per IP per 60 seconds, matching MCP, run, quote-check and adoption routes, across both project hostnames. Active configuration read back. Actual enforcement requires live rate-limit acceptance. Normal provider costs still apply; rate limiting itself has usage-based pricing on some plans. |
| Work bounds | Existing 256 KiB execution body, 2 KiB adoption body; bounded numeric magnitudes and pairwise string work. The hosted function timeout is configured at the provider; do not claim enforcement without readback. |
| Content-free counts | Hosted REST/MCP emits fixed machine/transport/status/elapsed-ms events; no source, quote, result or exception in these explicit events. Provider connection and runtime metadata still exist. Local CLI has no telemetry. Runtime log retention depends on hosting plan; durable counters and weekly user cohorts require authorized readback. |
| Privacy and terms | Public routes /privacy and /terms. No claim of absolute zero retention; explain optional analytics and external handoffs. Legal review pending. |
| Public source | Apache-2.0 LICENSE present. Full-history scanner in CI, redacted output. Scanner coverage is not a complete legal or security audit. |
| MCP | Preserve six tool IDs and output contracts; descriptions state limitations. No command-like instructions or automatic external side effects. |
| Benchmarks | Synthetic 100-case fixture and historical runner latency; direct evidence and reproducible command. No semantic accuracy or comparative superiority claim. |
| Adoption | Official Registry, skill installation and public MCP tests previously passed. PyPI publication remains pending; no artificial stars. |

Reproduce:
```sh
python -m pip install -e '.[web,mcp]'
python -m unittest discover -s tests -v
python benchmarks/run.py
python benchmarks/quote_workflow.py
```
Inspect the [public CI](https://github.com/Noetfield-Systems/OPEN_CORE/actions), [release tracker](https://github.com/Noetfield-Systems/OPEN_CORE/issues/2), and [adoption policy](ADOPTION.md). Do not turn this checklist into an unrelated launch gate.
