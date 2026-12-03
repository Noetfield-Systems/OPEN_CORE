from importlib.resources import files
import json
from jsonschema import Draft202012Validator,FormatChecker
from .core import quote_integrity,review_outreach_signals,opportunity_cost
from .evidence import parse_document,entity_candidates,vector_retrieval
SPEC=json.loads(files(__package__).joinpath("spec.json").read_text(encoding="utf-8"))
TOOLS={"quote_integrity":quote_integrity,"outreach_signal_review":review_outreach_signals,"opportunity_cost":opportunity_cost,"parse_document":parse_document,"entity_candidates":entity_candidates,"vector_retrieval":vector_retrieval}
def invoke(machine,inputs):
    if machine not in TOOLS: raise ValueError("Unknown machine")
    spec=next(s for s in SPEC["machines"] if s["id"]==machine)
    Draft202012Validator(spec["inputSchema"],format_checker=FormatChecker()).validate(inputs)
    return TOOLS[machine](**inputs)
