import unittest,os
from pathlib import Path
from playwright.sync_api import sync_playwright
BASE=os.getenv('MACHINES_BROWSER_BASE','http://127.0.0.1:8000')
OUT=Path('browser-evidence');OUT.mkdir(exist_ok=True)
class Browser(unittest.TestCase):
    def test_public_journeys(self):
        with sync_playwright() as p:
            browser=p.chromium.launch()
            try:
                for viewport in [{"width":1440,"height":900},{"width":390,"height":844}]:
                    page=browser.new_page(viewport=viewport)
                    page.goto(BASE+"/")
                    page.get_by_text("Give agents",exact=False).first.wait_for()
                    page.locator("#demo-run").click()
                    page.wait_for_function("document.getElementById('demo-state').textContent.startsWith('Completed')")
                    self.assertIn("local_integrity",page.locator("#demo-output").inner_text())
                    page.locator("[data-demo=vector_retrieval]").click()
                    page.wait_for_function("document.getElementById('demo-state').textContent.startsWith('Ready')")
                    page.locator("#demo-run").click()
                    page.wait_for_function("document.getElementById('demo-state').textContent.startsWith('Completed')")
                    self.assertIn("matches",page.locator("#demo-output").inner_text())
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"),viewport["width"]+1)
                    page.screenshot(path=str(OUT/f"home-{viewport['width']}.png"),full_page=True,animations="disabled")
                    page.locator("#homecards .card").first.wait_for()
                    self.assertEqual(page.locator("#homecards .card").count(),6)
                    page.goto(BASE+"/catalog")
                    page.locator("#cards .card").first.wait_for()
                    page.locator("#search").fill("economics")
                    self.assertEqual(page.locator("#cards .card").count(),1)
                    for name in ["quote_integrity","outreach_signal_review","opportunity_cost","parse_document","entity_candidates","vector_retrieval"]:
                        page.goto(BASE+"/playground?machine="+name)
                        page.wait_for_function("document.getElementById('input').value.length > 20")
                        page.locator("#run").click()
                        page.wait_for_function("document.getElementById('runstatus').textContent.startsWith('Completed')")
                        self.assertIn(name,page.locator("#output").inner_text())
                    page.goto(BASE+"/playground")
                    page.wait_for_function("document.getElementById('input').value.length > 20")
                    page.locator("#local-file").set_input_files({"name":"sample.txt","mimeType":"text/plain","buffer":b"Sample document"})
                    page.wait_for_function("document.getElementById('file-status').textContent.includes('Loaded locally')")
                    self.assertIn("Sample document",page.locator("#input").input_value())
                    page.locator("#run").click()
                    page.wait_for_function("document.getElementById('runstatus').textContent.startsWith('Completed')")
                    self.assertIn("Sample document",page.locator("#output").inner_text())
                    for path in ["docs","integrations","benchmarks","connect","community","connections"]:
                        page.goto(BASE+"/"+path)
                        self.assertTrue(page.locator("#"+path).is_visible())
                        self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"),viewport["width"]+1)
                        if path in ("connect","connections"):page.screenshot(path=str(OUT/f"{path}-{viewport['width']}.png"),full_page=True,animations="disabled")
                    self.assertLessEqual(page.evaluate("document.documentElement.scrollWidth"),viewport["width"]+1)
                    page.close()
            finally:browser.close()
if __name__=="__main__":unittest.main()
