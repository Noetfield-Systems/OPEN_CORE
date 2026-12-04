# Case study: a reproducible quotation check for research agents

**Technical demonstration, not a customer testimonial.** The fixtures are synthetic. Free to reproduce locally, in a browser or in a CI runner.

## Problem
A research report can cite a genuine source while changing a quoted number, or attribute a genuine quotation to the wrong document. A reference resolving successfully does not catch either problem.

## Workflow
1. Keep the original supplied source text and its source ID.
2. Check each exact quotation against its own source snapshot.
3. Show the exact location and context if found. Flag missing sources or quotations that are not found.
4. In automated publishing workflows, use a nonzero exit code when a quotation fails.

[Try the browser example](https://machines-open-core.vercel.app/quote-check?demo=1), or run locally with uv and Git:

```sh
uvx --from git+https://github.com/Noetfield-Systems/OPEN_CORE.git@6df7b9020b8c0933332142b5b977c995978e0405 machines-quote-check --demo
```

## Observed results
| Synthetic fixture | Expected | Observed |
|---|---|---|
| Revenue grew 12% year over year. | Found | Found |
| Operating costs fell 4%. | Found | Found |
| Revenue grew 21% year over year. | Not found | Rejected |
| Genuine quotation attributed to a different supplied source | Not found | Rejected |
| Missing cited source | Missing source | Rejected |

Evidence:
- [Fresh public Git install and source-bound gate](https://github.com/Noetfield-Systems/OPEN_CORE/actions/runs/47232414685): both jobs successful; logs show two found and one rejected for the demo, and two valid, one misattributed and one missing source for the separate integration fixture.
- [Public protocol test](https://github.com/Noetfield-Systems/OPEN_CORE/actions/runs/47231581717): six REST/MCP example outputs matched; public batch demo returned two found and one rejected.
- [Runnable source-bound integration](../examples/research_agent_gate.py), [fixture](../examples/research-agent-bundle.json), [CI action](../actions/quote-check/action.yml), [agent skill](../skills/quote-check/SKILL.md).

## Limits
Exact quotation containment is not semantic entailment, source authenticity, plagiarism detection, or financial fact checking. No time-saving or customer adoption claim has been measured. Only use nonconfidential text with the public web/API; local execution is available for private text. Existing citation-verification pipelines may already solve this problem.

## Try your own workflow
1. Use a public/nonconfidential document and check its quotations.
2. If it is useful, use the local command or integrate it in your existing agent or CI.
3. Tell us what worked or failed in [the open usability study](https://github.com/Noetfield-Systems/OPEN_CORE/issues/1). A short comment with the task, interface, outcome and one improvement is enough. Do not include private text. If you use it again, report that separately.

If MACHINES helps you, a GitHub star is welcome but entirely optional. Honest criticism and contributions are equally welcome.
