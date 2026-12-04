import hashlib,io,json,tempfile,unittest,zipfile
from pathlib import Path
from machines_open_core.verify import verify,render_report,badge,load_source,main

class VerifyReport(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.base=Path(self.tmp.name)
    def bundle(self,file,quotes):
        return {"sources":{"a":{"file":file}},"citations":[{"source_id":"a","quote":q} for q in quotes]}
    def test_text_report_and_wrong_source(self):
        (self.base/"a.txt").write_text("Evidence\n<script>alert(1)</script>\nA public fact.",encoding="utf-8")
        (self.base/"b.txt").write_text("Other fact.",encoding="utf-8")
        b=self.bundle("a.txt",["A public fact.","<script>alert(1)</script>","Other fact."])
        b["sources"]["b"]={"file":"b.txt"}
        b["citations"].append({"source_id":"unknown","quote":"A public fact."})
        r=verify(b,self.base)
        self.assertEqual([c["status"] for c in r["citations"]],["found","found","not_found","missing_source"])
        self.assertEqual(r["citations"][0]["location"]["line"],3)
        report=render_report(r)
        self.assertIn("<mark>A public fact.</mark>",report)
        self.assertNotIn("<script>",report)
        self.assertIn("Quote-checked: 2/4",badge(r))
    def test_path_and_digest(self):
        (self.base/"a.txt").write_text("Evidence.")
        b=self.bundle("a.txt",["Evidence."])
        b["sources"]["a"]["expected_sha256"]="0"*64
        self.assertEqual(verify(b,self.base)["citations"][0]["status"],"digest_mismatch")
        b["sources"]["a"]["file"]="../outside.txt"
        with self.assertRaises(ValueError):verify(b,self.base)
    def test_pdf_page_and_blank(self):
        from pypdf import PdfWriter
        from pypdf.generic import DictionaryObject,NameObject,DecodedStreamObject
        w=PdfWriter()
        w.add_blank_page(width=612,height=792)
        page=w.add_blank_page(width=612,height=792)
        font=DictionaryObject({NameObject("/Type"):NameObject("/Font"),NameObject("/Subtype"):NameObject("/Type1"),NameObject("/BaseFont"):NameObject("/Helvetica")})
        page[NameObject("/Resources")]=DictionaryObject({NameObject("/Font"):DictionaryObject({NameObject("/F1"):w._add_object(font)})})
        stream=DecodedStreamObject()
        stream.set_data(b"BT /F1 12 Tf 100 700 Td (Verified page two.) Tj ET")
        page[NameObject("/Contents")]=w._add_object(stream)
        with (self.base/"a.pdf").open("wb") as out:w.write(out)
        r=verify(self.bundle("a.pdf",["Verified page two.","Verified page three."]),self.base)
        self.assertEqual(r["found"],1)
        self.assertEqual(r["citations"][0]["location"]["index"],2)
        self.assertEqual(r["citations"][0]["empty_units"],1)
        self.assertEqual(r["citations"][0]["location"]["kind"],"page")
    def test_epub_spine_and_no_script(self):
        with zipfile.ZipFile(self.base/"a.epub","w") as z:
            z.writestr("META-INF/container.xml",'<container xmlns="urn:oasis:names:tc:opendocument:xmlns:container"><rootfiles><rootfile full-path="OPS/content.opf"/></rootfiles></container>')
            z.writestr("OPS/content.opf",'<package xmlns="http://www.idpf.org/2007/opf"><manifest><item id="one" href="one.xhtml" media-type="application/xhtml+xml"/><item id="two" href="two.xhtml" media-type="application/xhtml+xml"/></manifest><spine><itemref idref="two"/><itemref idref="one"/></spine></package>')
            z.writestr("OPS/one.xhtml",'<html xmlns="http://www.w3.org/1999/xhtml"><body><p>First filename.</p><script>Hidden code.</script></body></html>')
            z.writestr("OPS/two.xhtml",'<html xmlns="http://www.w3.org/1999/xhtml"><body><p>First reading section.</p></body></html>')
        r=verify(self.bundle("a.epub",["First reading section.","First filename.","Hidden code."]),self.base)
        self.assertEqual(r["found"],2)
        self.assertEqual([x["location"]["index"] for x in r["citations"][:2]],[1,2])
        self.assertEqual(r["citations"][0]["location"]["kind"],"section")
    def test_normalization_advisory(self):
        (self.base/"a.txt").write_text("A\npublic fact.")
        r=verify(self.bundle("a.txt",["A public fact."]),self.base)
        self.assertEqual(r["found"],0)
        self.assertTrue(r["citations"][0]["normalized_match"])
    def test_reject_blank_pdf(self):
        from pypdf import PdfWriter
        w=PdfWriter();w.add_blank_page(width=612,height=792)
        with (self.base/"empty.pdf").open("wb") as out:w.write(out)
        with self.assertRaises(ValueError):load_source(self.base/"empty.pdf")

    def test_lexical_diff_is_not_pass(self):
        from machines_open_core.quote_check import check_quotes
        text="A public source says warrants issue upon probable cause, supported by Oath or affirmation."
        q="warrants issue upon reasonable suspicion, supported by Oath or affirmation."
        r=check_quotes(text,[q],suggestions=True)
        self.assertEqual(r["failed"],1)
        row=r["quotes"][0]
        self.assertEqual(row["status"],"not_found")
        self.assertIn("probable cause",row["nearby_passage"]["passage"])
        self.assertTrue(any("reasonable suspicion" in d["quote"] and "probable cause" in d["source"] for d in row["nearby_passage"]["changes"]))
    def test_local_comparison_is_advisory_and_escaped(self):
        (self.base/"a.txt").write_text("Title\nThe public source requires probable cause before issuance.",encoding="utf-8")
        q="The public source requires reasonable suspicion before issuance."
        result=verify(self.bundle("a.txt",[q]),self.base)
        row=result["citations"][0]
        self.assertEqual(result["found"],0)
        self.assertEqual(row["status"],"not_found")
        self.assertEqual(row["nearby_passage"]["kind"],"text")
        self.assertEqual(row["nearby_passage"]["line"],2)
        self.assertIn("probable cause",row["nearby_passage"]["passage"])
        report=render_report(result)
        self.assertIn("Possible nearby wording (not verified)",report)
        self.assertIn("<del>reasonable suspicion</del>",report)
        self.assertIn("<ins>probable cause</ins>",report)
    def test_parser_timeout(self):
        from unittest.mock import patch
        import subprocess
        with patch("machines_open_core.verify.subprocess.run",side_effect=subprocess.TimeoutExpired("parse",20)):
            with self.assertRaisesRegex(ValueError,"timed out"):load_source(self.base/"a.pdf")
    def test_reject_remote_and_symlink_escape(self):
        b=self.bundle("https://example.org/file.pdf",["Test."])
        with self.assertRaises(ValueError):verify(b,self.base)
        with tempfile.TemporaryDirectory() as other:
            outside=Path(other)/"secret.txt";outside.write_text("Private fixture.")
            (self.base/"escape.txt").symlink_to(outside)
            with self.assertRaises(ValueError):verify(self.bundle("escape.txt",["Private fixture."]),self.base)
