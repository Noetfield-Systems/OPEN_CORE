import asyncio,json,logging
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool,ToolAnnotations
from . import SPEC,invoke
from .public_runtime import measure
from contextlib import nullcontext

def make_server(hosted=False):
    server=Server("machines-open-core")
    if hosted:
        # Do not emit SDK exception details containing caller-controlled input.
        logging.getLogger("mcp").setLevel(logging.CRITICAL+1)
    @server.list_tools()
    async def list_tools():
        return [Tool(name=s["id"],description=s["description"]+" "+s["limitations"][0],inputSchema=s["inputSchema"],outputSchema=s["outputSchema"],annotations=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False)) for s in SPEC["machines"]]
    @server.call_tool(validate_input=False)
    async def call_tool(name,arguments):
        try:
            with measure(name,"mcp") if hosted else nullcontext():
                if len(json.dumps(arguments))>2000000: raise ValueError("input too large")
                return invoke(name,arguments)
        except Exception:
            raise ValueError("Invalid or unsupported tool input; see machine schema and limits") from None
    return server

server=make_server()
async def run():
    async with stdio_server() as (read,write):
        await server.run(read,write,server.create_initialization_options())
def main(): asyncio.run(run())
if __name__=="__main__": main()
