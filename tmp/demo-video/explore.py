from pathlib import Path
from playwright.sync_api import sync_playwright
import json
ROOT=Path(__file__).resolve().parent
BASE='http://127.0.0.1:3005'
with sync_playwright() as p:
 b=p.chromium.launch(headless=True)
 ctx=b.new_context(viewport={'width':1600,'height':900},reduced_motion='reduce')
 page=ctx.new_page()
 page.goto(BASE+'/login',wait_until='networkidle')
 page.get_by_role('button',name='Skip Verification & Login Directly').click()
 page.wait_for_timeout(2200)
 print('AFTER LOGIN',page.url,flush=True)
 (ROOT/'patient.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
 page.screenshot(path=str(ROOT/'patient.png'))
 for name,route in [('records','/dashboard/patient/records'),('appointments','/dashboard/patient/appointments'),('visits','/visits')]:
  page.goto(BASE+route,wait_until='networkidle')
  page.wait_for_timeout(1000)
  (ROOT/f'{name}.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
  page.screenshot(path=str(ROOT/f'{name}.png'))
 page.get_by_role('combobox').select_option('asha')
 page.get_by_role('button',name='Start a synthetic visit').click()
 page.wait_for_timeout(500)
 (ROOT/'visit-document.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
 page.screenshot(path=str(ROOT/'visit-document.png'))
 b.close()
