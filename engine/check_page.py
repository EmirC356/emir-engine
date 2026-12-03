"""Headless check of a built page: every view renders, no console errors, no sideways overflow.

Usage: python3 engine/check_page.py docs/<page>.html [--shots DIR]
Needs: pip install playwright && playwright install chromium
Grading by Claude is mocked, so the graded-answer path is exercised too.
"""
import asyncio, json, os, re, sys
from playwright.async_api import async_playwright

MOCK = ("window.claude={use:async n=>n==='sample'?(async()=>({text:JSON.stringify({score:1,max:2,verdict:'partial',"
        "right:'a',broke:'b',error_type:'missing part',fix:'c'})})):null};")

def views(html):
    m = re.search(r'<script type="application/json" id="deck-data">(.*?)</script>', html, re.S)
    d = json.loads(m.group(1).replace('\\u003c', '<'))
    mode = d.get('mode', 'study')
    if mode == 'project': return mode, ['story', 'arch', 'components', 'check', 'defense']
    if mode == 'review': return mode, ['start', 'quiz', 'quick', 'medium', 'detailed']
    return mode, [c['id'] for c in d['chunks']]

async def run(path, shots):
    html = open(path, encoding='utf-8').read(); mode, vs = views(html)
    url = 'file://' + os.path.abspath(path); bad = 0
    async with async_playwright() as p:
        b = await p.chromium.launch(executable_path=os.environ.get('CHROME') or None, args=['--allow-file-access-from-files'])
        for w, theme in [(1280, 'dark'), (390, 'light')]:
            pg = await b.new_page(viewport={'width': w, 'height': 900}, color_scheme=theme); errs = []
            pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
            await pg.add_init_script(MOCK)
            for v in vs:
                await pg.goto(url + '#' + v); await pg.wait_for_timeout(1800)
                if mode == 'review' and v == 'start':
                    sk = await pg.query_selector('[data-a=skip]')
                    if sk: await sk.click(); await pg.wait_for_timeout(300)
                ta = await pg.query_selector('#content textarea')
                if ta:
                    await ta.fill('test answer'); g = await pg.query_selector('#content [data-a=grade]')
                    if g and await g.is_enabled(): await g.click(); await pg.wait_for_timeout(300)
                sw = await pg.evaluate('document.documentElement.scrollWidth')
                failed = await pg.evaluate("[...document.querySelectorAll('.fig')].filter(f=>/failed/i.test(f.textContent)).length")
                ok = sw <= w and not failed
                bad += not ok
                print(f"{'ok ' if ok else 'BAD'} {w}px {theme:5} #{v:12} width={sw} failed_figures={failed}")
                if shots: os.makedirs(shots, exist_ok=True); await pg.screenshot(path=f'{shots}/{w}-{theme}-{v}.png', full_page=True)
            if errs: bad += 1; print('  console errors:', errs[:5])
            await pg.close()
        await b.close()
    print('PASS' if not bad else f'FAIL ({bad})'); return bad

if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    shots = sys.argv[sys.argv.index('--shots') + 1] if '--shots' in sys.argv else None
    sys.exit(1 if asyncio.run(run(sys.argv[1], shots)) else 0)
