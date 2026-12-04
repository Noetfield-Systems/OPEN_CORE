"""Content-free hosted invocation accounting; never used by local CLI."""
import json
import time
from contextlib import contextmanager
from . import TOOLS

@contextmanager
def measure(machine, transport):
    name=machine if machine in TOOLS or machine=="quote_check" else "unknown"
    start=time.monotonic()
    status="error"
    try:
        yield
        status="success"
    finally:
        # Fixed vocabulary, no source, query, result, browser ID, IP or exception.
        print("MOS_MACHINE "+json.dumps({"machine":name,"transport":transport,"status":status,
              "elapsed_ms":round((time.monotonic()-start)*1000)},separators=(",",":")),flush=True)
