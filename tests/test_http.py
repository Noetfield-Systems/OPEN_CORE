import unittest,json
from pathlib import Path
from fastapi.testclient import TestClient
from app import app
ROOT=Path(__file__).resolve().parents[1]
class HTTP(unittest.TestCase):
    def test_site_and_catalog(self):
        with TestClient(app) as c:
            for path in ["/","/quote-check","/catalog","/playground","/docs","/integrations","/benchmarks","/connect","/community","/assets/site.css","/assets/site.js","/llms.txt","/robots.txt","/sitemap.xml","/.well-known/machines.json","/api/openapi.json","/api/health"]:
                self.assertEqual(c.get(path).status_code,200,path)
            self.assertEqual(len(c.get("/api/machines").json()["machines"]),6)
            robots=c.get("/robots.txt")
            self.assertIn("Allow: /",robots.text)
            self.assertNotIn("Disallow: /mcp",robots.text)
            self.assertIn("Sitemap: https://mos.noetfield.com/sitemap.xml",robots.text)
            sitemap=c.get("/sitemap.xml")
            self.assertIn("application/xml",sitemap.headers.get("content-type",""))
            self.assertIn("<loc>https://mos.noetfield.com/</loc>",sitemap.text)
            self.assertIn("<loc>https://mos.noetfield.com/connect</loc>",sitemap.text)
            self.assertNotIn("https://mos.noetfield.com/mcp</loc>",sitemap.text)
    def test_all_machines(self):
        with TestClient(app) as c:
            for name in ["quote_integrity","outreach_signal_review","opportunity_cost","parse_document","entity_candidates","vector_retrieval"]:
                d=c.get("/api/examples/"+name).json()
                r=c.post("/api/run/"+name,json={"inputs":d})
                self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(c.post("/api/run/unknown",json={"inputs":{}}).status_code,404)
            self.assertEqual(c.post("/api/run/quote_integrity",json={"inputs":{}}).status_code,400)
            self.assertEqual(c.post("/api/run/quote_integrity",content=b"x"*262145).status_code,413)
    def test_mcp_http(self):
        with TestClient(app) as c:
            h={"Accept":"application/json, text/event-stream","Content-Type":"application/json"}
            r=c.post("/mcp",headers=h,json={"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-03-26","capabilities":{},"clientInfo":{"name":"integration-test","version":"1"}}})
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(r.headers.get("x-robots-tag"),"noindex, nofollow")
            h["MCP-Protocol-Version"]=r.json()["result"]["protocolVersion"]
            r=c.post("/mcp",headers=h,json={"jsonrpc":"2.0","id":2,"method":"tools/list"})
            self.assertEqual(r.status_code,200,r.text);self.assertEqual(len(r.json()["result"]["tools"]),6)
            self.assertEqual(r.headers.get("x-robots-tag"),"noindex, nofollow")
            sample=c.get("/api/examples/quote_integrity").json()
            r=c.post("/mcp",headers=h,json={"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"quote_integrity","arguments":sample}})
            self.assertEqual(r.status_code,200,r.text);self.assertTrue(json.loads(r.json()["result"]["content"][0]["text"])["local_integrity"]);self.assertEqual(r.json()["result"]["structuredContent"],json.loads(r.json()["result"]["content"][0]["text"]))

    def test_quote_check(self):
        with TestClient(app) as c:
            r=c.post("/api/quote-check",json={"text":"A. B.","quotes":["A.","B.","C."]})
            self.assertEqual(r.status_code,200,r.text);self.assertEqual(r.json()["found"],2);self.assertEqual(r.json()["failed"],1)
            self.assertEqual(c.post("/api/quote-check",json={"text":"A","quotes":[]}).status_code,400)

    def test_mcp_endpoint_browser_and_crawler_requests_are_non_indexable_successes(self):
        with TestClient(app) as c:
            for headers in ({}, {"Accept":"text/html,application/xhtml+xml"}):
                r=c.get("/mcp",headers=headers)
                self.assertEqual(r.status_code,200,r.text)
                self.assertIn("text/html",r.headers.get("content-type",""))
                self.assertIn("not a browsable product page",r.text)
                self.assertIn('name="robots" content="noindex, nofollow"',r.text)
                self.assertEqual(r.headers.get("x-robots-tag"),"noindex, nofollow")
                self.assertEqual(r.headers.get("cache-control"),"no-store")
                self.assertEqual(r.headers.get("vary"),"Accept")
            head=c.head("/mcp")
            self.assertEqual(head.status_code,200)
            self.assertEqual(head.headers.get("x-robots-tag"),"noindex, nofollow")
            # The endpoint is crawlable so Google can read the noindex directive,
            # but it remains deliberately absent from the human-page sitemap.
            robots=c.get("/robots.txt")
            self.assertNotIn("Disallow: /mcp",robots.text)
            sitemap=c.get("/sitemap.xml").text
            self.assertNotIn("<loc>https://mos.noetfield.com/mcp</loc>",sitemap)
