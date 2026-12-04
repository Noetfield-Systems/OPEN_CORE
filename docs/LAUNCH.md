# MACHINES — public distribution and community

Free open-source instruments for people and agents. Lead with useful, reproducible work, disclose affiliation, invite honest criticism. No payment or sign-up for the public demo.

## Direct developer workflow
- Browser: https://mos.noetfield.com/quote-check?demo=1
- Local: `uvx --from git+https://github.com/Noetfield-Systems/OPEN_CORE.git machines-quote-check --demo`
- Agent Skills: `npx skills add Noetfield-Systems/OPEN_CORE --skill quote-check` (review skill and choose target agent; this installs instructions, not MCP credentials). Set DISABLE_TELEMETRY=1 to disable upstream installer telemetry.
- Remote MCP: https://mos.noetfield.com/mcp
- Registry identity: io.github.Noetfield-Systems/machines-open-core
- GitHub Actions: [reusable check](../actions/quote-check/action.yml); use a reviewed commit.
- [Reproducible case study](CASE-STUDY-QUOTE-INTEGRITY.md) and [source-bound integration](RESEARCH-AGENT-INTEGRATION.md).

## Community channels
| Channel | Audience | Route | Publication state |
|---|---|---|---|
| GitHub | developers and contributors | README, issue #1, #2, PRs, case study | live |
| MCP Registry | agent/tool developers | existing official namespace | previous v0.1.0-alpha.3 verified; official MOS endpoint revision v0.1.0-alpha.4 submitted through publication workflow on merge |
| Agent Skills | coding/research agents | standard skills CLI | public skill; clean Claude Code installation verified; directory indexing and runtime use not asserted |
| Reddit | MCP, local AI, research agent builders | r/mcp, r/LocalLLaMA, r/AI_Agents designated showcase when allowed | not posted; verify current community rules and account access |
| Hacker News | technical builders | https://news.ycombinator.com/submit | not posted; human author must write and submit their own text |
| LinkedIn / X | developer network | authorized brand/founder accounts | drafts below; not posted |

HN rules: https://news.ycombinator.com/newsguidelines.html and https://news.ycombinator.com/showhn.html . No generated or AI-edited text, automated submission, or solicited votes/comments. Human author can use the live product and underlying test evidence as factual references, not copy generated submissions.

Reddit: check current rules https://www.reddit.com/r/mcp/about/rules/ , https://www.reddit.com/r/LocalLLaMA/about/rules/ , https://www.reddit.com/r/AI_Agents/about/rules/ . Use permitted showcase threads, disclose affiliation, avoid repeated cross-posting and unsolicited DMs.

## LinkedIn draft
A correct citation can still contain an incorrect quotation. MACHINES is a free open-source toolkit that checks exact quoted wording against supplied source text. The same check runs in a browser, local CLI, MCP and CI. Try it on one public document, and tell us what works or fails. No account required for the demo. Exact containment is not semantic fact-checking.

https://mos.noetfield.com/quote-check?demo=1

## X draft
A real source link can still hide an altered quote. MACHINES checks exact wording against supplied sources. Free, open-source, local CLI + MCP + CI. Try it on a public passage: https://mos.noetfield.com/quote-check?demo=1

## Reddit discussion topics (adapt to actual community rules)
- MCP: structured output and reproducible exact-quote checking; ask where a literal checker complements existing toolchains.
- Local AI: run the checker locally without uploading private source text; report limitations and installation friction.
- Research agents: compare wrong-source attribution fixtures against existing citation validation; invite reproducible criticism rather than promotion.

## Adoption measurement
Existing [human study #1](https://github.com/Noetfield-Systems/OPEN_CORE/issues/1), [release tracker #2](https://github.com/Noetfield-Systems/OPEN_CORE/issues/2) and [feedback ledger](FEEDBACK.json) remain canonical. The Quote Check page offers voluntary feedback receipts and optional browser-only repeat-use counters. No central analytics or unique human count inferred from these receipts. Distinguish invitations, delivery failures, independent users, own-source successes, actual repeat use, contributors and stars. Do not solicit HN votes or fabricate engagement. Reproduce fixes, link tests and publish changelog.

## Verified distribution receipts
- [Fresh developer adoption, run 47245117381](https://github.com/Noetfield-Systems/OPEN_CORE/actions/runs/47245117381): all four jobs passed (fresh Git install, source-bound research integration, official MCP Registry readback and skills CLI installation into a disposable Claude Code workspace). Installer telemetry disabled for testing; no leaderboard manipulation.
- [Public alpha CI, run 47245046968](https://github.com/Noetfield-Systems/OPEN_CORE/actions/runs/47245046968): test and public smoke passed after merging guided quote check and voluntary feedback in PR #5. Public HTML returned HTTP 200 with feedback and sharing controls. These are engineering receipts, not independent user sessions or social publication.

Official public hostname: https://mos.noetfield.com. Keep the previous hosted MCP endpoint available for existing clients. Registry publication is a separate readback, not inferred from DNS success.
