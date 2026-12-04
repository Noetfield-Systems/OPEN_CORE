"""Independent live browser check using only public demo content; no analytics required."""
import os
from playwright.sync_api import sync_playwright
base=os.environ.get("MACHINES_PUBLIC_BASE","https://mos.noetfield.com")
assert base in ("https://mos.noetfield.com","https://machines-open-core.vercel.app","https://mos-open-core-edge.sina-kazemnezhad-ca.workers.dev")
with sync_playwright() as p:
    browser=p.chromium.launch()
    for width,height in [(1440,900),(390,844)]:
        page=browser.new_page(viewport={"width":width,"height":height},accept_downloads=True)
        page.goto(base+"/")
        assert page.locator("#qc-hero").is_visible()
        page.goto(base+"/quote-check")
        decline=page.locator("#mos-analytics-decline")
        if decline.is_visible():decline.click()
        page.locator("#qc-public-sample").click()
        assert "reasonable suspicion" in page.locator("#qc-quotes").input_value()
        page.locator("#qc-run").click()
        page.wait_for_function("document.getElementById('qc-status').textContent.includes('0 of 1 found')")
        assert "probable cause" in page.locator("#qc-results").inner_text()
        with page.expect_download() as dl:page.locator("#qc-export-html").click()
        report=dl.value.path().read_text(encoding="utf-8")
        assert "Quote mismatch" in report and "probable cause" in report and "<script" not in report
        with page.expect_download() as dl:page.locator("#qc-export").click()
        import json
        assert json.loads(dl.value.path().read_text())["found"]==0
        page.locator("#qc-quotes").fill("no Warrants shall issue, but upon probable cause, supported by Oath or affirmation")
        page.locator("#qc-run").click()
        page.wait_for_function("document.getElementById('qc-status').textContent.includes('1 of 1 found')")
        assert page.evaluate("document.documentElement.scrollWidth")<=width+1
        print("LIVE_BROWSER_EVIDENCE_PASS",base,width)
        page.close()
    browser.close()
