"""python pictures.py [again]   The preview picture of all 512 pieces, drawn by the untouched art code. Four run side by side."""
import sys, os, json, base64, subprocess
from pathlib import Path
from playwright.sync_api import sync_playwright
H = Path(__file__).parent; S = H / 'docs'; T = json.loads(Path((lambda f: f.read_text().strip() if f.exists() else H.parent / 'gods-remix-viewer')(H / 'viewer.local.txt'), 'data/tokens.json').read_text())
part = [int(a) for a in sys.argv[1:] if a.isdigit()]
if not part: sys.exit(max(p.wait() for p in [subprocess.Popen([sys.executable, __file__, str(k), *sys.argv[1:]]) for k in range(4)]))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']); g = b.new_page(viewport=dict(width=600, height=600))
    g.add_init_script('window.requestAnimationFrame=f=>{window.__f=f;return 1}')
    for n in range(part[0] + 1, 513, 4):
        out = S / f'pics/{n}.jpg'
        if out.exists() and 'again' not in sys.argv: continue
        g.goto('about:blank'); g.goto((S / 'art.html').as_uri() + '#' + T[n - 1].lstrip('0'))
        u = g.evaluate("()=>{__f(1320);const c=document.createElement('canvas');c.width=c.height=600;const x=c.getContext('2d');x.fillStyle='#fff';x.fillRect(0,0,600,600);x.drawImage(document.getElementById('canvas'),0,0);return c.toDataURL('image/jpeg',.85)}")
        out.write_bytes(base64.b64decode(u.split(',')[1]))
    b.close()
