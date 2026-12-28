"""Optional real-browser test once Chromium is available."""
from pathlib import Path
import os,shutil
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    exe=os.environ.get("CHROMIUM") or (p.chromium.executable_path if Path(p.chromium.executable_path).exists() else shutil.which("chromium"))
    b=p.chromium.launch(executable_path=exe,headless=True,args=["--no-sandbox"])
    page=b.new_page(viewport={"width":1280,"height":900});errors=[]
    page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"lab.html").as_uri())
    assert "25 g" in page.locator("#massResult").inner_text()
    page.locator("#excipient_g").fill("10");assert "Datos modificados" in page.locator("#massResult").inner_text()
    page.locator("#calculate").click();assert "30 g" in page.locator("#massResult").inner_text()
    page.locator("#area").fill("1200");page.locator("#hRun").click();assert "fuera de intervalo" in page.locator("#hResult").inner_text()
    page.locator("#cert").select_option("COA-C");assert "sin decisión" in page.locator("#qResult").inner_text()
    page.set_viewport_size({"width":390,"height":844});assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    assert not errors,errors
    b.close()
print("Lab browser PASS")
