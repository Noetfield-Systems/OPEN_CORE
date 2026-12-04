# MACHINES — release completion program

2026-12-03 | [Canonical tracker #2](https://github.com/Noetfield-Systems/OPEN_CORE/issues/2)

## Outcome and baseline
Premium, useful open-core instruments for people and agents. Evidence-first entry, broader research/economic/commercial/engineering vision preserved. Reuse existing machines, licensed libraries, official SDKs and authorized infrastructure. No duplicate OS, CRM, credential vault or engine. Preserve free local execution and no-signup public demo.
[Live automated audit](https://github.com/Noetfield-Systems/OPEN_CORE/actions/runs/47215647218): 4 PASS, 4 PARTIAL, 2 BLOCKED, 0 errors across ten synthetic roles. [External human study #1](https://github.com/Noetfield-Systems/OPEN_CORE/issues/1) has zero responses at baseline. Automated results and Founder criticism are not human testimonials.

## Current activation work
[Adoption and distribution](ADOPTION.md) defines the stable Noetfield Machines identity, MOS host, optional funnel events, free-core commitment and 100-star organic target. Preserve R1–R4; release useful increments without waiting for every future capability.

## Proposed incremental releases
### R1 — 0.1.0a4: first-use and premium UX
- Task-first homepage, above-fold demo action, six guided forms with optional advanced JSON, readable results and export. Economics scenario table, explicit unknowns and assumptions.
- Fix input races, loading/error/empty states, retry, navigation, keyboard and responsive UX. Reference-led visual system using real product imagery, typography, consistent spacing, restrained motion and reduced motion. Compare actual screenshots with Linear/Raycast/Firecrawl/Arcade; no copied branding.
- Regenerate machine docs from spec; quickstarts, cookbook and error reference; update inaccurate counts. Publish ledger and changelog.
- Acceptance: all six guided forms invoke real tools; above-fold first demo at 390x844; 360/390/768/1440/1920 layouts without overflow; keyboard/axe checks; screenshot critique; green regressions.

### R2 — 0.2.0a1: evidence, research and decision workflows
- One ingest-to-quote workflow using existing parse and quote operations. Show source spans, context, digest provenance and page/section references; distinguish containment from authenticity and semantic support.
- Adopt PDF.js for browser text-layer PDF where practical; evaluate Docling for structured PDF/EPUB and optional OCR. Check licenses, dependency cost and bounded resource usage. Explicitly report scanned, encrypted, DRM or unsupported files; no silent fake extraction or upload of private content.
- Evaluate Ragas/DeepEval for semantic verification rather than reinventing. Supported/contradicted/unknown, source evidence, model identity and limitations. Compare held-out labeled cases, including misleading valid quotes; optional local/BYOK model.
- CSV mapping/export and entity candidate table, preserve conflicts and no automatic merge. Existing embedding adapters with model identity/dimensions. Reviewable commercial signal extraction from permitted text with source spans and editable labels; no invented buyer/budget confirmation.
- Acceptance: digital PDF/EPUB fixtures yield traceable text, unsupported fixtures explicit errors; complete quote/CSV/decision/retrieval journeys; matched evaluation with n, precision/recall/F1, false positives/negatives, latency and cost. No superiority claim without evidence.

### R3 — 0.2.0b1: real agent connectivity and workspace
- Preserve REST, CLI, stdio and remote MCP. Verify current official SDK/spec and backward compatibility. Actual client discovery and invocation receipts for ChatGPT, Claude, Cursor, Codex, Gemini CLI where eligible. Separate unavailable accounts from passes.
- Reuse existing authorized connector/auth runtime. Gmail/Drive then Salesforce; least scopes, consent, revoke, token lifecycle, isolation, no secrets in URLs/logs/browser storage. One authorized read-to-machine result per provider. If access/review missing record exact dependency; continue other work. No mock counts as live.
- Opt-in local saved workflows/history, export/delete; authenticated hosted workspace only using existing resources, tenant isolation, scoped keys and restore tests. No sensitive data persisted by default.
- Hosted usage receipts, bounded payload/concurrency/time, rate limits, retry/idempotency and real incremental cost. Free local execution remains.
- Acceptance: named-client receipts, authorization/revocation and isolation tests, workspace reload/replay/export/delete, no leaked secrets.

### R4 — 0.2.0 RC -> public release: final polish and distribution
- Rerun same ten goals unchanged plus regression/adversarial cases. Actual external human sessions with agreed tasks, unassisted completion, time to first useful result, confusion, ratings and return intent; retain negative feedback.
- Desktop/mobile screenshots, independent design review, docs search, accessibility, performance. Target applicable WCAG 2.2 AA, field p75 LCP <=2.5s, INP <=200ms, CLS <=0.1 where sufficient data; report lab separately.
- Matched benchmark against appropriate baselines (hashlib/substring, chosen document parser, entity library, cosine, semantic evaluator), fixed inputs/versions/gold labels; publish sample count, metrics, failure cases, p50/p95, cost per correct outcome and reproducible commands. Separate product maturity and algorithm accuracy.
- PyPI release and actual install, versioned GitHub release, MCP registry update/readback, client guides, accurate demo and release notes. Invite developers through GitHub, HN and LinkedIn. No bought stars, fake adoption or testimonials.
- Enable deliverable paid hosted packs/workspaces using existing authorized payment rails, transparent usage/pricing and verified payment when authorized. No artificial adoption prerequisite for legitimate payment. Continue incremental Alpha distribution.

## Acceptance targets (not measured)
10/10 defined supported automated goals, no unresolved critical correctness/privacy/reliability defects, regression green across all interfaces. Ten independent human sessions with at least 8/10 completing agreed supported task unassisted, median usability >=4/5, critical friction fixed or explicitly disclosed; repeat affected tasks. Quality targets do not block incremental releases. Do not silently narrow goals or guarantee all feedback positive.

## Community traceability
Finding ID, actual origin, reproduction, issue, patch, version, deployment, rerun and residual limitations. Open -> in progress -> implemented -> verified -> released; external confirmation separately. What we heard / What changed / How verified / Still open. Attribute real contributors only with consent. Keep automated audit and Founder feedback distinct from actual community feedback. No covert telemetry.

## Proven foundations
https://mozilla.github.io/pdf.js/getting_started/
https://docling-project.github.io/docling/usage/supported_formats/
https://deepeval.com/docs/metrics-faithfulness
https://docs.ragas.io/
https://modelcontextprotocol.io/
https://web.dev/articles/vitals
https://www.w3.org/TR/WCAG22/
