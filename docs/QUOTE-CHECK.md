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
