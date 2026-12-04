"""Bounded, opt-in adoption events for the existing Noetfield analytics service."""
import json
import urllib.request
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field

EVENTS = Literal["qa_probe","page_view","run_start","run_success","run_error","feedback_open","feedback_start","feedback_handoff","connect_click","install_copy","share_click","github_click","return_visit"]
PAGES = Literal["/","/quote-check","/catalog","/playground","/docs","/integrations","/benchmarks","/connect","/community","/connections","/privacy","/terms"]
CHANNELS = Literal["direct","reddit","hackernews","github","skills","mcp_registry","linkedin","x","email","other"]
MACHINES = Literal["none","quote_check","quote_integrity","parse_document","entity_candidates","vector_retrieval","outreach_signal_review","opportunity_cost"]
class AdoptionEvent(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)
    event: EVENTS
    page: PAGES
    channel: CHANNELS
    browser_id: str = Field(pattern=r"^[0-9a-f]{32}$")
    machine: MACHINES = "none"
    mode: Literal["none","sample","own_source","unknown"] = "none"
    action: Literal["none","github","email","mcp","skill","cli","demo","docs"] = "none"
    latency: Literal["none","under_1s","1_to_5s","over_5s"] = "none"

def forward(event: AdoptionEvent):
    body = {
        "event_name": "mos.qa.probe" if event.event=="qa_probe" else "mos."+event.event,
        "session_id": "mos-"+event.browser_id,
        "page_path": "/mos"+event.page,
        "page_url": "https://mos.noetfield.com"+event.page,
        "utm_source": event.channel,
        "component": "mos.open_core",
        "metadata": {"machine":event.machine,"mode":event.mode,"action":event.action,"latency":event.latency,"schema":"mos.adoption.v1"}
    }
    req=urllib.request.Request("https://platform.noetfield.com/api/analytics/event",data=json.dumps(body).encode(),headers={"Content-Type":"application/json","Accept":"application/json","User-Agent":"MOS-adoption-proxy/1"},method="POST")
    with urllib.request.urlopen(req,timeout=4) as response:
        result=json.loads(response.read(4096))
    if result.get("ok") is not True or not isinstance(result.get("event_id"),str):
        raise RuntimeError("Analytics did not acknowledge event")
    return {"ok":True,"event_id":result["event_id"]}
