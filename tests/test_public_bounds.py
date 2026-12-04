import unittest,io,json,contextlib
from fastapi.testclient import TestClient
from machines_open_core.core import amount
from machines_open_core import invoke
from app import app

class PublicBounds(unittest.TestCase):
    def test_decimal_bounds(self):
        for x in ["1e100000000","1e-100000000","9"*200,"NaN","Infinity"]:
            with self.assertRaises(ValueError):amount(x)
        self.assertEqual(str(amount("123.45")),"123.45")
    def test_entity_work_budget(self):
        records=[{"id":str(i),"name":"a"*160,"aliases":["b"*160,"c"*160,"d"*160,"e"*160]} for i in range(80)]
        with self.assertRaises(ValueError):invoke("entity_candidates",{"records":records})
    def test_content_free_execution_log(self):
        marker="MOS_PRIVATE_FIXTURE_DO_NOT_LOG"
        with TestClient(app) as c, contextlib.redirect_stdout(io.StringIO()) as captured:
            r=c.post("/api/quote-check",json={"text":marker,"quotes":[marker]})
            self.assertEqual(r.status_code,200)
            self.assertEqual(c.post("/api/quote-check",json={"text":marker,"quotes":[]}).status_code,400)
            log=captured.getvalue()
        self.assertNotIn(marker,log)
        entries=[json.loads(x.removeprefix("MOS_MACHINE ")) for x in log.splitlines() if x.startswith("MOS_MACHINE ")]
        self.assertEqual([x["status"] for x in entries],["success","error"])
        self.assertTrue(all(x["machine"]=="quote_check" and x["transport"]=="rest" for x in entries))
    def test_hosted_decimal_rejected(self):
        with TestClient(app) as c:
            data=c.get("/api/examples/opportunity_cost").json()
            data["founder_hour_value_usd"]="1e100000000"
            self.assertEqual(c.post("/api/run/opportunity_cost",json={"inputs":data}).status_code,400)
    def test_policy_pages(self):
        with TestClient(app) as c:
            for path in ["/privacy","/terms"]:
                r=c.get(path);self.assertEqual(r.status_code,200);self.assertIn('id="'+path[1:]+'"',r.text)
