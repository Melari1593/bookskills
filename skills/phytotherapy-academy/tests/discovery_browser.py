"""Optional Playwright check when Chromium available."""
import os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    exe=os.environ.get("CHROMIUM") or (p.chromium.executable_path if Path(p.chromium.executable_path).exists() else shutil.which("chromium"))
    b=p.chromium.launch(executable_path=exe,headless=True,args=["--no-sandbox"])
    page=b.new_page(viewport={"width":1280,"height":900});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"discovery.html").as_uri())
    assert "Kaempferol" in page.locator("#massResult").inner_text()
    page.locator("#feature").select_option("FEAT-05");assert "QC insuficiente" in page.locator("#massResult").inner_text()
    page.locator("#specB").select_option("FEAT-03");assert "No evaluable" in page.locator("#specResult").inner_text()
    page.locator("#hit").select_option("HIT-C");assert "viabilidad reducida" in page.locator("#screenResult").inner_text()
    page.set_viewport_size({"width":390,"height":844});assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors,errors
    b.close()
print("Discovery browser PASS")
