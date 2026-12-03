import unittest,hashlib
from machines_open_core import invoke
class Evidence(unittest.TestCase):
    def test_parse(self):
        r=invoke("parse_document",{"url":"https://example.com","media_type":"text/html","text":"<p>Hello</p><script>hidden</script>"})
        self.assertEqual(r["text"],"Hello");self.assertEqual(r["text_sha256"],hashlib.sha256(b"Hello").hexdigest())
    def test_entity(self):
        r=invoke("entity_candidates",{"records":[{"id":"a","name":"Example","legal_id":"1","jurisdiction":"US"},{"id":"b","name":"Example","legal_id":"2","jurisdiction":"US"}]})
        self.assertEqual(r["pairs"][0]["disposition"],"DISTINCT_OR_CONFLICT_REVIEW");self.assertEqual(r["automatic_merges"],0)
    def test_vector(self):
        r=invoke("vector_retrieval",{"query":[1,0],"vectors":[[0,1],[1,0],[1,0]],"limit":2})
        self.assertEqual([x["index"] for x in r["matches"]],[1,2])
    def test_invalid_vector(self):
        with self.assertRaises(ValueError):invoke("vector_retrieval",{"query":[0,0],"vectors":[[1,0]]})
