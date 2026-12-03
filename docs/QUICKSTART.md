# Quickstart

## Local install
Python 3.11+ and Git. Create an isolated virtual environment, then install:

```sh
python -m venv .venv
# activate the environment for your OS
python -m pip install 'machines-open-core[mcp] @ git+https://github.com/Noetfield-Systems/OPEN_CORE.git'
machines --list
```

Clone the repository to run examples. No account or service fee is needed for local execution; your device's compute cost still applies. PyPI publication is not claimed.

## Python
```python
from machines_open_core import invoke
import hashlib
text = "hello"
print(invoke("quote_integrity", {"text": text, "quote": "hello", "expected_sha256": hashlib.sha256(text.encode()).hexdigest()}))
```
This synthetic example demonstrates matching; independently obtain the digest for a real integrity check.

## HTTP
```sh
curl https://machines-open-core.vercel.app/api/health
curl https://machines-open-core.vercel.app/api/machines
curl -X POST https://machines-open-core.vercel.app/api/run/quote_integrity -H 'Content-Type: application/json' -d '{"inputs":{"text":"hello","quote":"hello","expected_sha256":"2cf24dba5fb0a30e26e83b2ac5b9e29e1b161e5c1fa7425e73043362938b9824"}}'
```
See [OpenAPI](https://machines-open-core.vercel.app/api/openapi.json) and [interactive reference](https://machines-open-core.vercel.app/api/docs). HTTP public Alpha accepts at most 256 KiB per request; local CLI accepts up to 2 million characters. Invalid input returns 400, unknown machine 404, oversized request 413. Hosted service is unauthenticated Alpha; do not send confidential material. No authenticated quota, SLA or paid plans yet.

## MCP
See [integrations](INTEGRATIONS.md). For complete schemas and examples, see [machine reference](MACHINES.md).
