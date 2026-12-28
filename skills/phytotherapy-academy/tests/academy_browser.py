"""Optional browser smoke test once a real Chromium is installed."""
import os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    exe=os.environ.get("CHROMIUM") or (p.chromium.executable_path if Path(p.chromium.executable_path).exists() else shutil.which("chromium"))
    b=p.chromium.launch(executable_path=exe,headless=True,args=["--no-sandbox"])
    page=b.new_page(viewport={"width":1280,"height":900});errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"academy.html").as_uri())
    assert "W01" in page.locator("#nextStep").inner_text()
    assert page.locator("#monographExamples details.mono-example").count()==3
    page.locator("#EX-MON01 summary").click()
    assert page.locator("#EX-MON01").get_attribute("open") is not None
    assert "Grøntved" in page.locator("#EX-MON01").inner_text()
    page.locator("#exportState").click();assert __import__("json").loads(page.locator("#backupText").input_value())["monographs"]=={}
    page.locator("#practiceScore").fill("90");page.locator("#practiceSafety").check();page.locator("#savePractice").click()
    assert "1/24" in page.locator("#stats").inner_text()
    page.locator("#exportState").click();assert "W01" in page.locator("#backupText").input_value()
    page.set_viewport_size({"width":390,"height":844})
    overflow=page.evaluate("""() => ({width: innerWidth, scroll: document.documentElement.scrollWidth, offenders: Array.from(document.querySelectorAll('body *')).filter(e=>e.getBoundingClientRect().right>innerWidth+1).slice(0,12).map(e=>[e.tagName,e.id,e.className.toString(),Math.round(e.getBoundingClientRect().right)])})""")
    assert overflow["scroll"] <= overflow["width"], overflow
    assert not errors,errors
    b.close()
print("Academy browser PASS")
