import unittest,json,sys
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
class MCP(unittest.IsolatedAsyncioTestCase):
    async def test_protocol(self):
        async with stdio_client(StdioServerParameters(command=sys.executable,args=["-m","machines_open_core.mcp_server"])) as (read,write):
            async with ClientSession(read,write) as session:
                await session.initialize();self.assertEqual(len((await session.list_tools()).tools),6)
                data=json.loads((Path(__file__).resolve().parents[1]/"examples"/"quote.json").read_text())
                result=await session.call_tool("quote_integrity",data);self.assertFalse(result.isError);self.assertTrue(json.loads(result.content[0].text)["local_integrity"]);self.assertEqual(result.structuredContent,json.loads(result.content[0].text))
