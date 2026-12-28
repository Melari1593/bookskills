"""Optional UI integration test. Requires Playwright and a local Chromium installation."""
import os,shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    executable=os.environ.get("CHROMIUM") or (p.chromium.executable_path if Path(p.chromium.executable_path).exists() else shutil.which("chromium"))
    browser=p.chromium.launch(executable_path=executable,headless=True,args=["--no-sandbox"])
    page=browser.new_page(viewport={"width":1280,"height":900})
    errors=[];page.on("pageerror",lambda e:errors.append(str(e)))
    page.goto((root/"atlas.html").as_uri())
    assert page.locator("#plants button").count()==10
    assert "Guayaba" in page.locator("#detail h2").inner_text()
    page.locator("#search").fill("Hibiscus sabdariffa");assert page.locator("#plants button").count()==1
    assert "Jamaica" in page.locator("#detail h2").inner_text()
    page.locator("#search").fill("nohayresultados");assert "Sin resultados" in page.locator("#detail").inner_text()
    page.locator("#search").fill("");page.locator("#level").select_option("C");assert page.locator("#plants button").count()==1
    page.locator("#level").select_option("");page.locator("#plants button").first.click()
    page.locator("#detail button.action").click();assert page.locator("#graph").is_visible()
    assert page.locator("#edges tr").count()>0
    page.locator("#graphPlant").select_option("PL10");assert "Ciclosporina" in page.locator("#edges").inner_text()
    page.locator("[data-tab=course]").click();page.locator("input[name=q0][value='1']").check();page.locator("#quizArea button").first.click();assert "Correcto" in page.locator("#quizArea .feedback").first.inner_text()
    page.locator("[data-tab=sources]").click();assert page.locator(".source-item").count()==37
    page.locator("[data-tab=atlas]").click()
    page.screenshot(path="/tmp/phytotherapy-desktop.png")
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    page.screenshot(path="/tmp/phytotherapy-mobile.png")
    assert not errors,errors
    browser.close()
print("UI smoke test: PASS (desktop/mobile, filters, graph, quiz, sources, no JS errors)")
