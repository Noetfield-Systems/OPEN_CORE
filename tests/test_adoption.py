import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from app import app

class Adoption(unittest.TestCase):
    def setUp(self):
        self.data={"event":"run_success","page":"/quote-check","channel":"reddit","browser_id":"a"*32,"machine":"quote_check","mode":"own_source","latency":"under_1s"}
        self.headers={"Origin":"https://mos.noetfield.com"}
    def test_valid(self):
        with TestClient(app) as c, patch("app.forward_adoption",return_value={"ok":True,"event_id":"AE-test"}) as send:
            r=c.post("/api/adoption/event",json=self.data,headers=self.headers)
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(send.call_args.args[0].channel,"reddit")
    def test_reject_private_text_and_bad_origin(self):
        with TestClient(app) as c, patch("app.forward_adoption") as send:
            self.assertEqual(c.post("/api/adoption/event",json={**self.data,"text":"private"},headers=self.headers).status_code,400)
            self.assertEqual(c.post("/api/adoption/event",json={**self.data,"channel":"private@email.example"},headers=self.headers).status_code,400)
            self.assertEqual(c.post("/api/adoption/event",json=self.data,headers={"Origin":"https://unrelated.example"}).status_code,403)
            self.assertEqual(c.post("/api/adoption/event",content=b"x"*2049,headers=self.headers).status_code,413)
            send.assert_not_called()
    def test_unavailable_is_explicit(self):
        with TestClient(app) as c, patch("app.forward_adoption",side_effect=RuntimeError):
            self.assertEqual(c.post("/api/adoption/event",json=self.data,headers=self.headers).status_code,503)
