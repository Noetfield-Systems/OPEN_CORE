# Noetfield Machines — adoption measurement and distribution

Official brand: Noetfield Machines. Product wordmark: MACHINES. Official host: https://mos.noetfield.com. MOS is a short product address, not a claim to be a new operating system. OPEN_CORE is the existing Apache-2.0 public repository; the available instruments remain free. No paid tier is represented as live.

## Activation measurement

Reuse the existing Noetfield platform analytics service rather than adding a second tracker or database. Browser analytics are off until an explicit opt-in. Declining does not restrict tools. A random browser identifier links consenting events and a return-visit indicator; it is not an account or independently verified human. The user can disable tracking and clear that identifier. Previously accepted events are not deleted by browser reset. Source channel is a fixed category, never a raw URL, referrer or free text.

Events are prefixed mos. and component mos.open_core. Page views, attempts, successful runs, errors, feedback views/starts/handoffs, installation/connect/share/GitHub clicks and repeat visits. No source documents, quotation text, file names, comments, email addresses or form contents are sent as analytics. Operational API calls still use the supplied text for execution; local CLI for confidential inputs. The existing analytics provider processes normal server connection metadata. The optional feedback receipt is a separate explicit user action. A handoff is not a submitted issue or email; a GitHub click is not a star. No CLI telemetry is added.

## Metrics
Measure consenting browsers, first own-source success, run errors, return on another UTC day, feedback handoff, actual feedback received, and voluntary stars/contributors. Report funnel and cohort definitions; consented sample only. Filter by mos.open_core and exclude mos.qa.*. Clicks and copies are intentions, not proof of install, successful sharing, or GitHub stars. Actual users need independent evidence. The existing admin traction route requires authorized access; aggregate cross-product totals must not be passed off as MOS metrics. Do not claim durable readback until the existing owner verifies storage.

## Channel experiment
Use the same public demo with source labels: https://mos.noetfield.com/quote-check?demo=1&utm_source=reddit (reddit, hackernews, github, skills, mcp_registry, linkedin, x, email). Do not attach individual recipient identifiers. Prefer actual workflow contributions, Registry and Skills discovery, legitimate community showcases and one relevant invitation. No solicited HN votes, artificial stars or hidden telemetry.

First milestones: 10 independent own-source users, 5 repeat users, 100 organic GitHub stars; no fabricated counts. Feedback #1, release tracker #2 and FEEDBACK.json remain canonical. Next product releases prioritize page-aware PDF/text evidence, real research workflows and agent reliability; benchmark against proven libraries before expanding. Premium services are separate and optional; keep the public core free.
