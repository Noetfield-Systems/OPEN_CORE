# Adoption mechanisms — 2026-12-03

Public GitHub snapshot, rounded stars. These are observed adoption patterns, not causal proof, an endorsement or comparable technical scores. n8n uses fair-code; licenses vary.

| Repository | Stars | Transferable mechanism |
|---|---:|---|
| [Firecrawl](https://github.com/firecrawl/firecrawl) | 216.2k | Clear job, playground, API and MCP |
| [n8n](https://github.com/n8n-io/n8n) | 213k | Workflow recipes and integration distribution |
| [MarkItDown](https://github.com/microsoft/markitdown) | 199.7k | One common conversion job |
| [Ollama](https://github.com/ollama/ollama) | 189k | Easy local execution |
| [shadcn/ui](https://github.com/shadcn-ui/ui) | 129.9k | Reusable components and coherent experience |
| [Browser Use](https://github.com/browser-use/browser-use) | 122.7k | Tangible agent examples |
| [uv](https://github.com/astral-sh/uv) | 93k | Low-friction execution and benchmark evidence |
| [Crawl4AI](https://github.com/unclecode/crawl4ai) | 88.4k | Free local and hosted routes |
| [Docling](https://github.com/docling-project/docling) | 71.4k | Specific document-processing job |
| [ripgrep](https://github.com/BurntSushi/ripgrep) | 70.7k | Composable CLI and benchmark transparency |
| [Context7](https://github.com/upstash/context7) | 65.8k | Focused agent job and skills |
| [Aider](https://github.com/Aider-AI/aider) | 50.3k | Existing developer workflow and evals |
| [PostHog](https://github.com/PostHog/posthog) | 41.3k | Open development and accessible docs |
| [Playwright MCP](https://github.com/microsoft/playwright-mcp) | 40.5k | Standard client setup |
| [Composio](https://github.com/ComposioHQ/composio) | 31.4k | Tool ecosystem distribution |
| [FastMCP](https://github.com/PrefectHQ/fastmcp) | 28.9k | Small developer setup surface |
| [Promptfoo](https://github.com/promptfoo/promptfoo) | 28k | Repeatable CI evaluation |
| [DeepEval](https://github.com/confident-ai/deepeval) | 19.9k | Evaluation in existing test workflow |
| [Ragas](https://github.com/vibrantlabsai/ragas) | 16.5k | Domain-specific evaluation |
| [Guardrails](https://github.com/guardrails-ai/guardrails) | 7.7k | Composable validation |

## Implemented in this change, subject to tests
- Human: one-click live quote example, no-clone uvx command, own-source local command, short README and share links.
- Agent: discoverable AGENTS.md, quote-check SKILL.md, llms.txt and existing typed MCP/REST.
- Repeat use: local composite CI action, pass/fail fixtures, fixed correctness comparison with Python substring baseline. No new hosted service.
- Community: issue templates that capture actual task success, problems, repeat usage; public ledger and release evidence. Ask for useful feedback, not stars.

## Next adoption experiments
Recruit five independent developers working on research/report generation. Record first successful task (yes/no), seconds to useful result, actual error caught, integration used, repeat execution and voluntarily reported reason. No fabricated human interviews. Agent acceptance: clean install, structured tool results, no plaintext credentials, proper unsupported behavior. Stars are secondary to actual repeat use and contributions. Public hosted analytics not installed; use opted-in study responses and public GitHub activity, do not infer usage from stars.

References: https://github.blog/news-insights/octoverse/octoverse-a-new-developer-joins-github-every-second-as-ai-leads-typescript-to-1/ ; https://docs.astral.sh/uv/guides/tools/ ; https://context7.com/docs/overview .

## Observed public human discussion and longitudinal signals
- Hacker News discussion of MarkItDown (2024-12-13; 329 points, 81 comments at retrieved snapshot): https://news.ycombinator.com/item?id=42410803 . A commenter described using uvx directly on PDFs and HTML; others criticized extraction of headings and complex layout. This is actual public discussion, not a representative survey. Application: no-clone quickstart, explicit limitations and support for existing parsers rather than inventing another conversion engine.
- Third-party daily snapshots show Firecrawl rose from 206,701 to 215,288 stars Nov 22–Dec 2, 2026: https://metatrondev.com/trending/repo/firecrawl/firecrawl . These numbers show growth, not its cause.
- GitHub Octoverse 2026 distinguishes community-led projects from product-led/source-available repositories: https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/ . Treat contributions, repeat use and stars as different signals.
