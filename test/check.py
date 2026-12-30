"""python test/check.py [live] [frame] [hands] [same] [all]   Parts run side by side. Pictures in test/out."""
import sys, os, json, threading, http.server, functools, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
R = Path(__file__).parent.parent; O = R / 'test/out'; V = Path((lambda f: f.read_text().strip() if f.exists() else R.parent / 'gods-remix-viewer')(R / 'viewer.local.txt')); T = json.loads((V / 'data/tokens.json').read_text())
K = ('frame', 'hands', 'same', 'all'); ONLY = [a for a in sys.argv[1:] if a in K]
if len(ONLY) != 1: sys.exit(max(p.wait() for p in [subprocess.Popen([sys.executable, __file__, *[a for a in sys.argv[1:] if a not in K], k]) for k in ONLY or K]))
class Q(http.server.SimpleHTTPRequestHandler):
    def log_message(*a): pass
    def end_headers(s): s.send_header('Access-Control-Allow-Origin', '*'); super().end_headers()
    def copyfile(s, a, b):
        try: super().copyfile(a, b)
        except ConnectionError: pass
sv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(R / 'docs'))); threading.Thread(target=sv.serve_forever, daemon=True).start()
U = 'https://radgoul.github.io/gods-remix-post/' if 'live' in sys.argv else f'http://127.0.0.1:{sv.server_port}/'
fail = 0
def ok(c, m):
    global fail; print('ok  ' if c else 'FAIL', m, flush=True); fail |= not c
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    def post(w, h, q='?n=333', **k):
        g = b.new_context(viewport=dict(width=w, height=h), **k).new_page(); g.bad = []; g.kb = 0
        g.on('console', lambda m: g.bad.append(m.text[:200]) if m.type == 'error' else None); g.on('pageerror', lambda e: g.bad.append('PAGE ' + str(e)[:300]))
        def got(r):
            if r.status >= 400 and 'favicon' not in r.url: g.bad.append(f'{r.status} {r.url}')
            g.kb += int(r.headers.get('content-length') or 0) / 1024
        g.on('response', got)
        g.set_content(f'<style>body{{margin:0}}iframe{{border:0;display:block;width:100vw;height:100vh}}</style><iframe sandbox="allow-scripts allow-popups" src="{U}play.html{q}"></iframe>')
        f = g.query_selector('iframe').content_frame(); f.wait_for_function('live&&!next'); f.wait_for_timeout(500); return g, f
    # is the picture moving?
    def moves(g, ms=500): a = g.screenshot(); g.wait_for_timeout(ms); return a != g.screenshot()
    if ONLY == ['frame']:
        for w, h in ((504, 504), (350, 350), (300, 300), (600, 338)):
            g, f = post(w, h); g.screenshot(path=str(O / f'frame_{w}.png'))
            off = f.evaluate("[...document.querySelectorAll('#go>*')].filter(e=>{const r=e.getBoundingClientRect();return r.left<0||r.right>innerWidth||r.bottom>innerHeight||e.scrollWidth>e.clientWidth+1}).map(e=>e.id)")
            ok(not off and not g.bad and moves(g), f'{w}x{h} moves, {g.kb:.0f} KB, cut off {off}, errors {g.bad}'); g.context.close()
    if ONLY == ['hands']:
        g, f = post(390, 390, has_touch=True, is_mobile=True, device_scale_factor=3); cur = lambda: f.evaluate('cur'); done = lambda: (f.wait_for_function('live&&!next'), f.wait_for_timeout(200))
        f.tap('#next'); done(); ok(cur() == 334, 'next'); f.tap('#prev'); done(); f.tap('#prev'); done(); ok(cur() == 332, 'previous')
        f.tap('#rand'); done(); ok(cur() != 332, f'random gave {cur()}')
        for v, e in (('512', 512), ('#7', 7)): f.fill('#num', v); f.press('#num', 'Enter'); done(); ok(cur() == e, f'typing {v}')
        for v in ('513', '0', 'abc'): f.fill('#num', v); f.press('#num', 'Enter'); ok(cur() == 7 and f.is_visible('#msg') and f.input_value('#num') == '7', f'typing {v} says no')
        f.evaluate("say('')"); f.tap('#pause'); g.wait_for_timeout(300); ok(not moves(g), 'pause holds still'); f.tap('#next'); done(); g.wait_for_timeout(300); ok(not moves(g), 'next piece stays paused'); f.tap('#pause'); g.wait_for_timeout(1200); ok(moves(g), 'play moves again')
        for _ in range(30): f.tap('#next')
        done(); g.wait_for_timeout(500); ok(cur() == 38 and f.evaluate("document.querySelectorAll('iframe').length") == 1 and moves(g), '30 quick taps, one picture left, still moving')
        g.screenshot(path=str(O / 'phone.png')); ok(f.get_attribute('#full', 'href').endswith('viewer/#38'), 'Full opens the same piece'); ok(not g.bad, f'errors {g.bad}'); g.context.close()
        g, f = post(400, 400, '?n=5', reduced_motion='reduce'); g.wait_for_timeout(400); ok(not moves(g), 'starts still when the device asks for less motion'); g.context.close()
        g = b.new_page(viewport=dict(width=390, height=800)); g.goto(U + '333.html'); f = g.frames[1]; f.wait_for_function('live&&!next'); g.wait_for_timeout(400); ok(f.evaluate('cur') == 333, 'page of #333 opens #333'); g.screenshot(path=str(O / 'page.png'))
        g = b.new_page(viewport=dict(width=390, height=700)); bad = []; g.on('pageerror', lambda e: bad.append(str(e))); g.goto((R / 'GODS-REMIX-POST.html').as_uri() + '?n=37'); g.wait_for_function('live&&!next'); g.click('#next'); g.wait_for_function('live&&!next'); g.wait_for_timeout(800); ok(moves(g) and not bad and not g.is_visible('#msg'), f'one-file copy moves {bad}')
    raf = 'window.requestAnimationFrame=f=>{window.__f=f;return 1}'
    if ONLY == ['same']:
        g = b.new_page(viewport=dict(width=504, height=452)); g.add_init_script(raf)
        for n in (1, 82, 333, 481, 13, 296, 512):
            r = []
            for u in ((V / 'original/gen_2023.html').as_uri(), U + 'art.html'):
                g.goto('about:blank'); g.goto(u + '#' + T[n - 1].lstrip('0')); r.append(g.evaluate("()=>{__f(1234);return document.getElementById('canvas').toDataURL()}"))
            ok(r[0] == r[1] and len(r[0]) > 5000, f'#{n} same as the original, every dot')
    if ONLY == ['all']:
        ok((R / 'docs/art.html').read_bytes().endswith((V / 'original/gen_2023.html').read_bytes()), 'the art code is the original, byte for byte')
        g = b.new_page(viewport=dict(width=300, height=300)); bad = []; g.on('pageerror', lambda e: bad.append(str(e)))
        r = g.request; miss = [n for n in range(1, 513) if not (f'?n={n}"' in (t := (R / f'docs/{n}.html').read_text('utf8')) and f'pics/{n}.jpg' in t and (R / f'docs/pics/{n}.jpg').stat().st_size > 6000)]
        ok(not miss, f'512 pages with their own number and picture, wrong: {miss}')
        for u in ('', '1.html', '333.html', '512.html', 'pics/333.jpg'): ok(r.get(U + u).status == 200, u or 'front page')
    b.close()
sys.exit(fail)
