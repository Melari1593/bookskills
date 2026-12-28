"""Optional real-browser smoke check after a Chromium installation."""
import os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    exe=os.environ.get("CHROMIUM") or (p.chromium.executable_path if Path(p.chromium.executable_path).exists() else shutil.which("chromium"))
    b=p.chromium.launch(executable_path=exe,headless=True,args=["--no-sandbox"])
    page=b.new_page(viewport={"width":1280,"height":900});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"network.html").as_uri())
    assert "2 rutas compartidas" in page.locator("#comparison").inner_text()
    page.locator("#mode").select_option("unflagged");assert "no evaluable" in page.locator("#comparison").inner_text()
    page.locator("#compound").select_option("5281675");assert "no hay ensayos" in page.locator("#profile").inner_text()
    page.locator("#tradFilter").fill("MTC");assert page.locator("#tradCards article").count()==2
    page.set_viewport_size({"width":390,"height":844});assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors,errors
    b.close()
print("Network browser PASS")
