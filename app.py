"""One serverless application using the existing SDK, not a second engine."""
import json
import os
import re
from decimal import DecimalException
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, PlainTextResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ValidationError as PydanticValidationError
from starlette.concurrency import run_in_threadpool
from machines_open_core.adoption import AdoptionEvent, forward as forward_adoption
from jsonschema.exceptions import ValidationError
from mcp.server.streamable_http_manager import StreamableHTTPSessionManager
from mcp.server.transport_security import TransportSecuritySettings
from starlette.routing import Route
from machines_open_core import SPEC, invoke, TOOLS
from machines_open_core.mcp_server import make_server
from machines_open_core.public_runtime import measure
server=make_server(hosted=True)
from machines_open_core.quote_check import check_quotes

ROOT=Path(__file__).resolve().parent
LIMIT=262144
def new_manager():
    return StreamableHTTPSessionManager(app=server, json_response=True, stateless=True, security_settings=TransportSecuritySettings(enable_dns_rebinding_protection=True,allowed_hosts=["mos.noetfield.com","machines-open-core.vercel.app","localhost:*","127.0.0.1:*","testserver"],allowed_origins=["https://mos.noetfield.com","https://machines-open-core.vercel.app","http://localhost:*","http://127.0.0.1:*"]))
@asynccontextmanager
async def lifespan(app):
    manager=new_manager()
    app.state.mcp_manager=manager
    async with manager.run():
        yield
app=FastAPI(title="Noetfield Machines Open Core API",version="0.1.0a5",lifespan=lifespan,docs_url="/api/docs",redoc_url="/api/redoc",openapi_url="/api/openapi.json")
def accepts_mcp_event_stream(value:str)->bool:
    """Return true only when the client explicitly accepts the MCP SSE media type."""
    for media_range in value.split(","):
        media_type,*parameters=media_range.split(";")
        if media_type.strip().lower()!="text/event-stream":
            continue
        quality=next((part.split("=",1)[1].strip() for part in parameters if part.strip().lower().startswith("q=")),"1")
        try:
            return float(quality)>0
        except ValueError:
            return False
    return False

class BoundedMCP:
    async def __call__(self,scope,receive,send):
        manager=scope["app"].state.mcp_manager
        async def noindex_send(message):
            if message["type"]=="http.response.start":
                headers=list(message.get("headers",[]))
                if not any(key.lower()==b"x-robots-tag" for key,_ in headers):
                    headers.append((b"x-robots-tag",b"noindex, nofollow"))
                message={**message,"headers":headers}
            await send(message)

        # Googlebot, browsers and link-preview crawlers issue ordinary GET/HEAD
        # requests, not MCP's required text/event-stream negotiation. Return a
        # successful, explicitly non-indexable endpoint explainer for those
        # requests; valid MCP streaming GETs continue to the official SDK.
        request_headers={key.lower():value for key,value in scope.get("headers",[])}
        accept=request_headers.get(b"accept",b"").decode("latin-1")
        if scope["method"] in ("GET","HEAD") and not accepts_mcp_event_stream(accept):
            page=("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
                  "<meta name='robots' content='noindex, nofollow'>"
                  "<meta name='viewport' content='width=device-width,initial-scale=1'>"
                  "<title>MACHINES remote MCP endpoint</title></head><body><main>"
                  "<h1>MACHINES remote MCP endpoint</h1>"
                  "<p>This URL is a remote Model Context Protocol (MCP) transport endpoint, "
                  "not a browsable product page.</p>"
                  "<p>Connect with an MCP-compatible client using "
                  "<code>https://mos.noetfield.com/mcp</code>. MCP streaming GET requests "
                  "must explicitly accept <code>text/event-stream</code>.</p>"
                  "</main></body></html>")
            response=HTMLResponse(page,status_code=200,headers={"Cache-Control":"no-store","Vary":"Accept"})
            await response(scope,receive,noindex_send)
            return

        if scope["method"]=="POST":
            chunks=[];size=0
            while True:
                event=await receive()
                if event["type"]=="http.disconnect":return
                chunk=event.get("body",b"");size+=len(chunk)
                if size>LIMIT:
                    await JSONResponse({"error":"payload too large"},status_code=413)(scope,receive,noindex_send);return
                chunks.append(chunk)
                if not event.get("more_body"):break
            body=b"".join(chunks);done=False
            async def replay():
                nonlocal done
                if not done:
                    done=True
                    return {"type":"http.request","body":body,"more_body":False}
                return await receive()
            await manager.handle_request(scope,replay,noindex_send)
        else: await manager.handle_request(scope,receive,noindex_send)
app.router.routes.append(Route("/mcp",BoundedMCP(),methods=["POST","GET","DELETE"]))
class Invocation(BaseModel):
    inputs:dict

@app.get("/api/health")
def health():return {"status":"ok","version":"0.1.0a5","machines":len(TOOLS),"quote_check":True,"adoption_schema":"mos.adoption.v1","public_controls":"bounded-v1","source_sha":os.environ.get("VERCEL_GIT_COMMIT_SHA"),"production_verified":False}
@app.get("/api/machines")
def catalog():return SPEC
@app.get("/api/examples/{machine}")
def example(machine:str):
    names={"quote_integrity":"quote","outreach_signal_review":"signals","opportunity_cost":"economics","parse_document":"parse_document","entity_candidates":"entity_candidates","vector_retrieval":"vector_retrieval"}
    if machine not in names:raise HTTPException(404,"Unknown machine")
    return json.loads((ROOT/"examples"/(names[machine]+".json")).read_text())
@app.post("/api/run/{machine}",openapi_extra={"requestBody":{"required":True,"content":{"application/json":{"schema":{"type":"object","required":["inputs"],"properties":{"inputs":{"type":"object"}}}}}}},responses={400:{"description":"Invalid input"},404:{"description":"Unknown machine"},413:{"description":"Payload too large"}})
async def run(machine:str,request:Request):
    if machine not in TOOLS:raise HTTPException(404,"Unknown machine")
    parts=[];size=0
    async for part in request.stream():
        size+=len(part)
        if size>LIMIT:raise HTTPException(413,"Payload too large")
        parts.append(part)
    try:
        payload=json.loads(b"".join(parts))
        if not isinstance(payload,dict) or set(payload)!={"inputs"}:raise ValueError("Expected inputs object")
        with measure(machine,"rest"):
            result=await run_in_threadpool(invoke,machine,payload["inputs"])
        return JSONResponse({"machine":machine,"result":result,"status":"public-alpha"},headers={"Cache-Control":"no-store"})
    except (ValueError,KeyError,TypeError,ValidationError,DecimalException,OverflowError,RecursionError):
        raise HTTPException(400,"Invalid input; see machine schema") from None
@app.post("/api/quote-check")
async def quote_check(request:Request):
    parts=[];size=0
    async for part in request.stream():
        size+=len(part)
        if size>LIMIT:raise HTTPException(413,"Payload too large")
        parts.append(part)
    try:
        data=json.loads(b"".join(parts))
        if not isinstance(data,dict) or not {"text","quotes"}<=set(data) or set(data)-{"text","quotes","expected_sha256","suggestions"}:
            raise ValueError("Provide source text and quotations")
        if "suggestions" in data and type(data["suggestions"]) is not bool:raise ValueError("Invalid suggestions flag")
        with measure("quote_check","rest"):
            result=await run_in_threadpool(check_quotes,**data)
        return JSONResponse(result,headers={"Cache-Control":"no-store"})
    except (ValueError,TypeError,UnicodeError,RecursionError):
        raise HTTPException(400,"Invalid source or quotation input; see documented limits") from None
@app.post("/api/adoption/event",include_in_schema=False)
async def adoption_event(request:Request):
    if request.headers.get("origin") not in ("https://mos.noetfield.com","https://machines-open-core.vercel.app"):
        raise HTTPException(403,"Origin not allowed")
    size=0; parts=[]
    async for part in request.stream():
        size+=len(part)
        if size>2048:raise HTTPException(413,"Event too large")
        parts.append(part)
    try:
        event=AdoptionEvent.model_validate_json(b"".join(parts))
    except (PydanticValidationError,ValueError):
        raise HTTPException(400,"Invalid analytics event") from None
    try:
        return JSONResponse(await run_in_threadpool(forward_adoption,event),headers={"Cache-Control":"no-store"})
    except Exception:
        raise HTTPException(503,"Analytics temporarily unavailable") from None

@app.get("/robots.txt",response_class=PlainTextResponse,include_in_schema=False)
def robots():
    # Let crawlers fetch the MCP endpoint so they can observe its X-Robots-Tag noindex header.
    # Blocking it here would hide the noindex directive and can leave a 4xx crawl report.
    body="User-agent: *\nAllow: /\n\nSitemap: https://mos.noetfield.com/sitemap.xml\n"
    return PlainTextResponse(body,headers={"Cache-Control":"public, max-age=3600"})

@app.get("/sitemap.xml",response_class=PlainTextResponse,include_in_schema=False)
def sitemap():
    # Only canonical, human-readable HTML pages belong in the search sitemap.
    routes=("/", "/catalog", "/playground", "/quote-check", "/docs", "/integrations", "/benchmarks", "/connect", "/community", "/connections", "/privacy", "/terms")
    entries="".join(f"<url><loc>https://mos.noetfield.com{path}</loc></url>" for path in routes)
    xml='<?xml version="1.0" encoding="UTF-8"?>' + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + entries + '</urlset>'
    return PlainTextResponse(xml,media_type="application/xml",headers={"Cache-Control":"public, max-age=3600"})

@app.get("/llms.txt",response_class=PlainTextResponse)
def llms():return (ROOT/"web"/"llms.txt").read_text()
@app.get("/.well-known/machines.json")
def discovery():return {"name":"Noetfield Machines","version":"0.1.0a5","status":"public-alpha","catalog":"/api/machines","openapi":"/api/openapi.json","mcp":"/mcp","authentication":"none for bounded public alpha","limits":{"request_bytes":LIMIT,"entity_name_pair_work":8000000,"decimal_digits":28,"decimal_exponent_min":-18,"decimal_exponent_max":18},"production_verified":False}
@app.get("/",include_in_schema=False)
@app.get("/catalog",include_in_schema=False)
@app.get("/playground",include_in_schema=False)
@app.get("/quote-check",include_in_schema=False)
@app.get("/docs",include_in_schema=False)
@app.get("/integrations",include_in_schema=False)
@app.get("/benchmarks",include_in_schema=False)
@app.get("/connect",include_in_schema=False)
@app.get("/community",include_in_schema=False)
@app.get("/connections",include_in_schema=False)
@app.get("/privacy",include_in_schema=False)
@app.get("/terms",include_in_schema=False)
def page(request:Request):
    # Render the selected route in HTML even before JS, for crawlers and no-JS readers.
    route=request.url.path.strip("/") or "home"
    html=(ROOT/"web"/"index.html").read_text()
    html=re.sub(r'<section id="([a-z-]+)"(?: hidden)?>',lambda m:'<section id="'+m[1]+'"'+('' if m[1]==route else ' hidden')+'>',html)
    canonical="https://mos.noetfield.com"+request.url.path
    html=html.replace('rel="canonical" href="https://mos.noetfield.com/"','rel="canonical" href="'+canonical+'"').replace('property="og:url" content="https://mos.noetfield.com/"','property="og:url" content="'+canonical+'"')
    if route!="home":
        title=route.replace("-"," ").title()+" | Noetfield Machines"
        html=re.sub(r"<title>[^<]*</title>","<title>"+title+"</title>",html,count=1)
    return HTMLResponse(html)
app.mount("/assets",StaticFiles(directory=ROOT/"web"/"assets"),name="assets")
