import asyncio,json
from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool,TextContent,ToolAnnotations
from . import SPEC,invoke
server=Server("machines-open-core")
@server.list_tools()
async def list_tools():
    return [Tool(name=s["id"],description=s["description"]+" "+s["limitations"][0],inputSchema=s["inputSchema"],annotations=ToolAnnotations(readOnlyHint=True,destructiveHint=False,idempotentHint=True,openWorldHint=False)) for s in SPEC["machines"]]
@server.call_tool()
async def call_tool(name,arguments):
    if len(json.dumps(arguments))>2000000: raise ValueError("input too large")
    return [TextContent(type="text",text=json.dumps(invoke(name,arguments)))]
async def run():
    async with stdio_server() as (read,write):
        await server.run(read,write,server.create_initialization_options())
def main(): asyncio.run(run())
if __name__=="__main__": main()
