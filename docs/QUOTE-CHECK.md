# Catch wrong quotations before publication

[Try the live quote check](https://machines-open-core.vercel.app/quote-check). Paste nonconfidential source text and one quotation per line. Results show exact matches and first source locations. This is not a semantic fact checker.

## Run locally or in CI

```sh
pip install 'machines-open-core @ git+https://github.com/Noetfield-Systems/OPEN_CORE.git'
python -m machines_open_core.quote_check examples/report.txt examples/report-quotes.json
```

Run the second command from the cloned repository. The example intentionally exits 1: two correct quotes and one altered quote. Replace the paths with your own source snapshot and JSON array of quotations. Exit 0: all matched; 1: at least one failed; 2: invalid input or unreadable file. An optional independently obtained SHA-256 can be supplied via `--expected-sha256`. Without it, the digest only describes the supplied text. Exact quote matches do not prove claim truth.

In GitHub Actions, install the package from a reviewed pinned commit, then run the command on your checked-out source and quote files. A nonzero exit fails the step. Never send confidential data to the hosted public endpoint.

## API and MCP
POST /api/quote-check with {"text":"source","quotes":["one","two"]}. Optional expected_sha256. Existing quote_integrity remains available via MCP. Structured MCP output is returned alongside legacy text content, with declared output schemas.

## No-clone quickstart
With uv and Git installed:
```sh
uvx --from git+https://github.com/Noetfield-Systems/OPEN_CORE.git machines-quote-check --demo
```
The built-in synthetic demo succeeds if two exact quotes are found and one alteration is rejected. Real checks exit 1 for any rejected quote. The command preserves UTF-8 line endings for source hashes. Pin a reviewed commit for reproducibility.

## Reusable GitHub Action
```yaml
# Place in a caller workflow after checkout. Replace REVIEWED_COMMIT_SHA.
- uses: Noetfield-Systems/OPEN_CORE/actions/quote-check@REVIEWED_COMMIT_SHA
  with:
    source-file: report.txt
    quotes-file: quotes.json
```
Runs in the caller's runner, logs only aggregate counts, fails on rejected quotations. The action is tested against known passing and failing examples in this repository; external adoption is not yet established. [Agent skill](../skills/quote-check/SKILL.md).

## Optional feedback and repeat-use receipt
The quote-check page displays round-trip execution time, sample versus own-source mode and result counts. No persistent counters are stored unless the user opts in; only run counts and up to 90 distinct UTC dates are kept locally. No document, quote, file name, identity or source digest is stored in these counters. The clear button deletes the counts. Feedback buttons prepare a GitHub issue or email draft containing the last attempt summary, counters, optional rating/outcome and user-entered comments. Opening the GitHub draft sends these fields to GitHub in the draft URL, not automatically as a published issue; avoid private information. Such receipts are self-reported, not independent proof of unique human users. Hosted quote execution still sends the chosen text to the public API. Private sources should use local execution.
