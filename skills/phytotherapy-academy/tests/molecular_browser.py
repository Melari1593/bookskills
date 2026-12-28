import shutil
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=shutil.which('chromium'),headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1280,'height':900});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto((root/'molecular.html').as_uri())
 assert page.locator('#list button').count()==6
 assert 'Quercetina' in page.locator('#detail h2').inner_text()
 page.locator('#search').fill('442793');assert page.locator('#list button').count()==1
 page.locator('#list button').click();assert '6-Gingerol' in page.locator('#detail h2').inner_text()
 assert 'Identidad PubChem' in page.locator('#detail').inner_text()
 page.locator('#gsearch').fill('CID:442793');assert page.locator('#edges .card').count()>0
 page.locator('#gsearch').fill('no_such_thing');assert '0 relaciones' in page.locator('#edges').inner_text()
 page.locator('#search').fill('');page.set_viewport_size({'width':390,'height':844})
 assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
 page.goto((root/'atlas.html').as_uri());page.get_by_text('Abrir Molecular Discovery Engine v0.3').click();assert page.url.endswith('molecular.html')
 assert not errors,errors
 b.close()
print('Molecular browser smoke PASS: Chromium desktop/mobile, filter, selection, graph, atlas linkage')
