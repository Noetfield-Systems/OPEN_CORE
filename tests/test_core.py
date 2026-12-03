import json,unittest
from pathlib import Path
from machines_open_core import invoke,SPEC
ROOT=Path(__file__).resolve().parents[1]
def example(n): return json.loads((ROOT/"examples"/n).read_text())
class Instruments(unittest.TestCase):
    def test_quote(self): self.assertTrue(invoke("quote_integrity",example("quote.json"))["local_integrity"])
    def test_tamper(self):
        d=example("quote.json");d["text"]="hello!";self.assertFalse(invoke("quote_integrity",d)["local_integrity"])
    def test_missing_quote(self):
        d=example("quote.json");d["quote"]="missing";self.assertFalse(invoke("quote_integrity",d)["local_integrity"])
    def test_signal(self):
        r=invoke("outreach_signal_review",example("signals.json"))["rows"][0];self.assertEqual(r["signal_level"],"SPECIFIC_PURCHASE_SIGNAL");self.assertFalse(r["buyer_confirmed"])
    def test_weak(self):
        d=example("signals.json");d["rows"][0]["signals"][0]["kind"]="hiring";self.assertEqual(invoke("outreach_signal_review",d)["rows"][0]["signal_level"],"INSUFFICIENT_SIGNAL")
    def test_counter(self):
        d=example("signals.json");d["rows"][0]["signals"][0]["kind"]="opt_out";self.assertEqual(invoke("outreach_signal_review",d)["rows"][0]["signal_level"],"COUNTEREVIDENCE")
    def test_economics(self): self.assertEqual(invoke("opportunity_cost",example("economics.json"))["rows"][0]["scenario_net_value_usd"],"390")
    def test_unknown(self):
        d=example("economics.json");d["rows"][0]["scenario_probability"]=None;self.assertIsNone(invoke("opportunity_cost",d)["rows"][0]["scenario_net_value_usd"])
    def test_inventory(self): self.assertEqual(len(SPEC["machines"]),3)
