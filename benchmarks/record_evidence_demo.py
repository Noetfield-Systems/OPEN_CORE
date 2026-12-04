"""Record the real local browser journey, not a simulated UI."""
import subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright

out=Path("dist")
with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={"width":1280,"height":720},record_video_dir=str(out/"video-temp"),record_video_size={"width":1280,"height":720},accept_downloads=True)
    page=context.new_page()
    page.goto("http://127.0.0.1:8001/quote-check")
    page.locator("#mos-analytics-decline").click()
    page.locator("#qc-public-sample").click()
    page.wait_for_timeout(5000)
    page.locator("#qc-run").click()
    page.wait_for_function("document.getElementById('qc-status').textContent.includes('0 of 1 found')")
    page.locator("#qc-results").scroll_into_view_if_needed()
    page.wait_for_timeout(9000)
    with page.expect_download() as download:
        page.locator("#qc-export-html").click()
    download.value.save_as(str(out/"browser-evidence.html"))
    page.wait_for_timeout(6000)
    page.locator("#qc-quotes").fill("no Warrants shall issue, but upon probable cause, supported by Oath or affirmation")
    page.wait_for_timeout(3000)
    page.locator("#qc-run").click()
    page.wait_for_function("document.getElementById('qc-status').textContent.includes('1 of 1 found')")
    page.locator("#qc-results").scroll_into_view_if_needed()
    page.wait_for_timeout(10000)
    video=page.video
    context.close()
    path=video.path()
    browser.close()
subprocess.run(["ffmpeg","-y","-i",str(path),"-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(out/"machines-demo.mp4")],check=True,stdout=subprocess.DEVNULL)
subprocess.run(["ffmpeg","-y","-i",str(out/"machines-demo.mp4"),"-vf","fps=5,scale=720:-1:flags=lanczos","-loop","0",str(out/"machines-demo.gif")],check=True,stdout=subprocess.DEVNULL)
path.unlink()
(out/"video-temp").rmdir()
print("MOS_REAL_BROWSER_DEMO_RECORDED")
