"""Optional browser smoke test and README screenshot (Playwright + Chrome)."""
import json
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread

from playwright.sync_api import sync_playwright


class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass


with ThreadingHTTPServer(('127.0.0.1', 0), partial(QuietHandler, directory='site')) as server, sync_playwright() as p:
    Thread(target=server.serve_forever, daemon=True).start()
    browser = p.chromium.launch(channel='chrome')
    page = browser.new_page(viewport={'width': 1440, 'height': 920})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('response', lambda r: errors.append(r.url) if r.status >= 400 else None)
    page.goto(f'http://127.0.0.1:{server.server_port}/', wait_until='networkidle')
    items = json.loads(Path('site/resources.json').read_text(encoding='utf-8'))['items']
    assert page.locator('article').count() == len(items), errors
    page.screenshot(path='preview.png')
    page.keyboard.press('/')
    page.keyboard.type(items[0]['name'])
    page.locator('article .save').first.click()
    page.locator('article .title').first.click()
    assert page.locator('dialog .primary').get_attribute('href') == items[0]['url']
    page.keyboard.press('Escape')
    page.reload(wait_until='networkidle')
    page.locator('#saved').click()
    assert page.locator('article').count() == 1
    page.locator('#explore').click()
    for mode in ('offline', 'bringModel', 'freeApi'):
        page.locator(f'#quick button[value={mode}]').click()
        assert page.locator('article').count() == sum(r[mode] for r in items) > 0
    page.reload(wait_until='networkidle')
    assert page.locator('article').count() == sum(r['freeApi'] for r in items)
    page.locator('#explore').click()
    page.locator('#filters').click()
    page.locator('#options input').first.check()
    assert page.locator('article').count() == sum(r['card'] == 'No' for r in items)
    page.locator('#query').fill('zzzzmissing')
    page.locator('#reset').click()
    for width in (360, 390, 768, 1024, 1280):
        page.set_viewport_size({'width': width, 'height': 844})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    page.locator('#categories button').nth(1).click()
    assert page.locator('article').count() == sum(r['category'] == items[0]['category'] for r in items)
    page.locator('.models-nav').click()
    page.wait_for_selector('.route')
    models = json.loads(Path('site/models.json').read_text(encoding='utf-8'))['models']
    assert int(page.locator('#count').text_content()) == sum(m['tier'] == 'free' for m in models)
    assert not page.locator('.route small:not(.free)').count()
    page.locator('#more').click()
    assert page.locator('.route').count() == 40
    page.locator('#tiers button[value=monthly]').click()
    assert int(page.locator('#count').text_content()) == sum(m['tier'] == 'monthly' for m in models)
    page.locator('#providers button[value=zai-free]').click()
    assert 'Custom Chat' in page.locator('#providerInfo').inner_text()
    page.locator('#providers button[value=ollama-local]').click()
    assert page.locator('#tiers button[value=local]').get_attribute('aria-pressed') == 'true'
    assert page.locator('.route .actions a').first.text_content() == 'Install ↗'
    page.locator('#tiers button[value=free]').click()
    page.context.grant_permissions(['clipboard-read', 'clipboard-write'])
    page.locator('#providers button[value=groq]').click()
    page.locator('#find').fill('gpt-oss-120b')
    assert page.locator('.route').count() == 1
    for i, expected in enumerate(['openai/gpt-oss-120b', 'groq/openai/gpt-oss-120b']):
        page.locator('.route .actions button').nth(i).click()
        assert page.evaluate('navigator.clipboard.readText()') == expected
    page.reload(wait_until='networkidle')
    assert page.locator('.route code').first.inner_text() == 'groq/openai/gpt-oss-120b'
    page.locator('.configure').first.click()
    assert 'Client model: groq/openai/gpt-oss-120b' in page.locator('pre').inner_text()
    client = page.get_by_label('Client',exact=True)
    client.select_option('OpenCode')
    config = json.loads(page.locator('pre').inner_text())
    assert config['providers']['aihub']['models']['selected']['modelID'] == 'groq/openai/gpt-oss-120b'
    page.get_by_label('Connection',exact=True).select_option('direct')
    client.select_option('Continue')
    assert 'secrets.GROQ_API_KEY' in page.locator('pre').inner_text()
    for name in ['Cline', 'Roo Code']:
        client.select_option(name)
        assert 'Model ID: openai/gpt-oss-120b' in page.locator('pre').inner_text()
    page.keyboard.press('Escape')
    page.locator('.selectRoute').first.click()
    page.locator('#providers button[value=openrouter]').click()
    assert page.locator('.route').count() == sum(m['provider'] == 'openrouter' for m in models)
    page.locator('.selectRoute').first.click()
    page.locator('#compareNow').click()
    assert page.locator('#workContent tr').first.locator('td').count() == 2
    page.keyboard.press('Escape')
    page.locator('#clearCompare').click()
    page.locator('#tiers button[value=free]').click()
    page.locator('#cardless').check()
    page.locator('#task').select_option('vision')
    assert int(page.locator('#count').text_content()) == sum(m['tier']=='free' and m['provider'] in ('openrouter','gemini','kilo-gateway') and bool(m.get('vision')) for m in models)
    page.locator('#task').select_option('')
    page.locator('#cardless').uncheck()
    page.locator('#providers button[value=cloudflare-ai]').click()
    page.locator('#feature').select_option('vision')
    assert page.locator('.route').count() == sum(m['provider'] == 'cloudflare-ai' and bool(m.get('vision')) for m in models)
    for width in (320, 390, 768, 1280):
        page.set_viewport_size({'width': width, 'height': 844})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    page.locator('#latest').click()
    page.wait_for_selector('#leaders tr')
    assert page.locator('#checks a').count() == 12
    page.locator('#rank').select_option('quota')
    page.locator('#calcRoute').select_option('groq/openai/gpt-oss-120b')
    assert '100 requests / day' in page.locator('#estimate').inner_text()
    page.locator('#inputTokens').fill('4500')
    assert '40 requests / day' in page.locator('#estimate').inner_text()
    page.locator('#inputTokens').fill('9000')
    assert '0 requests' in page.locator('#estimate').inner_text()
    page.locator('#inputTokens').fill('1000')
    page.locator('#calcRoute').select_option('cloudflare-ai/@cf/qwen/qwen2.5-coder-32b-instruct')
    assert '94 requests / day' in page.locator('#estimate').inner_text()
    assert page.locator('#newList .event').count() > 0
    for width in (320, 390, 768, 1280):
        page.set_viewport_size({'width': width, 'height': 844})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'), width
    assert not errors, errors
    browser.close()
    server.shutdown()
    print('Browser checks passed')
