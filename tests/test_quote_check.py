import unittest
from machines_open_core.quote_check import check_quotes
class QuoteCheck(unittest.TestCase):
    def test_two_found_one_missing(self):
        r=check_quotes("Revenue grew 12%.\nCosts fell 4%.",["Revenue grew 12%.","Costs fell 4%.","Revenue grew 21%."])
        self.assertEqual((r["found"],r["failed"]),(2,1))
        self.assertEqual(r["quotes"][1]["location"]["line"],2)
        self.assertEqual(r["quotes"][0]["location"]["match"],"Revenue grew 12%.")
        self.assertIsNone(r["quotes"][2]["location"])
        self.assertEqual(r["digest_origin"],"computed_from_supplied_text")
    def test_mismatch(self):
        r=check_quotes("hello",["hello"],"0"*64)
        self.assertEqual(r["quotes"][0]["status"],"digest_mismatch")
        self.assertEqual(r["found"],0)
    def test_blank(self):
        with self.assertRaises(ValueError):check_quotes("hello",[" "])
    def test_unicode(self):
        r=check_quotes("😀\nدرآمد ۱۲٪ رشد کرد",["درآمد ۱۲٪ رشد کرد"])
        self.assertEqual(r["quotes"][0]["location"]["start"],2)
