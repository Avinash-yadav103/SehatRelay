from pathlib import Path
from playwright.sync_api import sync_playwright
import json

ROOT=Path(__file__).resolve().parent
ROOT.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    browser=p.chromium.launch(headless=True)
    context=browser.new_context(viewport={'width':1600,'height':900}, reduced_motion='reduce')
    page=context.new_page()
    for key,route in [('home','/'),('visits','/visits'),('login','/login'),('register','/register')]:
        page.goto('http://127.0.0.1:3005'+route,wait_until='networkidle')
        page.screenshot(path=str(ROOT/f'probe-{key}.png'))
        (ROOT/f'probe-{key}.txt').write_text(page.locator('body').inner_text(),encoding='utf-8')
        print(key, page.title(), page.locator('h1').all_text_contents(),flush=True)
    browser.close()
