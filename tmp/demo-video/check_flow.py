from playwright.sync_api import sync_playwright
from pathlib import Path
R=Path(__file__).resolve().parent
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 page=b.new_page(viewport={'width':1600,'height':900})
 page.set_default_timeout(10000)
 page.on('response',lambda r:print(r.status,r.url,flush=True) if '/api/relay' in r.url else None)
 page.goto('http://localhost:3005/visits',wait_until='domcontentloaded')
 page.wait_for_timeout(1500)
 print('BEFORE SELECT',flush=True)
 page.get_by_role('combobox').select_option('asha')
 page.wait_for_timeout(1500)
 print('AFTER SELECT',page.get_by_role('combobox').input_value(),flush=True)
 print(page.locator('body').inner_text()[:1000],flush=True)
 page.get_by_role('button',name='Start a synthetic visit',exact=True).click()
 page.wait_for_timeout(1000)
 page.screenshot(path=str(R/'visit-document.png'))
 (R/'visit-document.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
 print('DONE',flush=True)
 b.close()
