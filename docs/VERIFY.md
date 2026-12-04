# Local quote verification

Use the existing quote engine with source-bound PDF pages, EPUB spine sections or TXT/Markdown. No model or account is needed. The web Quote Check supports rule-based extraction suggestions from explicit quotation marks and Markdown blockquotes; review them and supply the correct source. It does not infer citation attribution or paraphrases.

```bash
python -m pip install -e '.[documents]'
machines verify examples/verify-bundle.json --report report.html --badge quote-check.svg
```

The example intentionally contains an altered quotation and exits 1. A valid bundle with every quotation present exits 0; invalid input exits 2. Output files must not already exist. The report highlights exact extracted text and shows page/section, line and offset. The SVG badge says Quote-checked and reports exact matches, not certified truth. It can be copied without running the tool, so it is not an attestation. Link to a reviewed report with the source digest and the exact CI run/commit. Only publish it if the corresponding results are safe to disclose. Link the badge to your own reviewed report or https://mos.noetfield.com/quote-check.

Bundle format: a mapping of source IDs to local file paths relative to the bundle directory (optional independently supplied raw-file SHA-256), and a list of explicit source_id/quote pairs. See examples/verify-bundle.json. Up to ten sources, 100 quotes, 8 MiB per source, 200 pages/sections and bounded extracted text. No file paths outside the bundle directory, remote URLs, OCR or encrypted documents. PDF/EPUB extraction uses a subprocess with a 20-second wall timeout per document and Linux memory/CPU limits (768 MiB/15 CPU seconds). Other platforms have only the wall timeout; this is not a security sandbox. Use trusted local documents only. No binary PDF/EPUB upload to the hosted API. EPUB order follows the package spine, not a fixed page number. Cross-page quotes are not resolved.

Reports are local, self-contained HTML with escaped source content and no external resources. They intentionally include quotation text and excerpts: inspect before sharing. Formatting-normalized containment is advisory and is not treated as an exact pass. Paraphrases, missing context, fabricated source documents and factual truth are not established.

This is a release increment of the existing public open core, not a new platform.
