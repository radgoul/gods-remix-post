// node build.mjs   Makes docs/ from src/ and the God's Remix viewer. It only READS the viewer's folder; the art code goes in byte for byte.
import {readFileSync as r, writeFileSync as w, mkdirSync, existsSync} from 'node:fs';
const V = existsSync(new URL('viewer.local.txt', import.meta.url)) ? r(new URL('viewer.local.txt', import.meta.url), 'utf8').trim() : new URL('../gods-remix-viewer/', import.meta.url).pathname.replace(/^\/(\w:)/, '$1'), HOME = 'https://radgoul.github.io/gods-remix-post/', D = new URL('.', import.meta.url), S = new URL('docs/', D);
const view = r(V + 'src/viewer.html', 'utf8'), LICENSE = r(V + 'LICENSE', 'utf8'), TOKENS = JSON.parse(r(V + 'data/tokens.json', 'utf8'));
const part = name => { const m = view.match(new RegExp(`const ${name}=(function[\\s\\S]*?\\n\\});?\\n`)); if (!m) throw Error('the viewer changed: no ' + name); return m[1]; };
if (TOKENS.length !== 512) throw Error('expected 512 pieces');
mkdirSync(new URL('pics/', S), {recursive: true});
// The viewer's own helper decides when the art draws, never what.
w(new URL('art.html', S), `<!--\n${LICENSE}-->\n<script>(${part('HOOK')})(true,(${part('SIZED')})())</script>` + r(V + 'original/gen_2023.html', 'utf8'));
w(new URL('LICENSE', S), LICENSE); w(new URL('LICENSE', D), LICENSE); w(new URL('.nojekyll', S), '');
const fill = (f, p) => r(new URL('src/' + f, D), 'utf8').replace(/@@(\w+)@@/g, (m, k) => { if (!(k in p)) throw Error('unknown part ' + k); return p[k]; });
w(new URL('play.html', S), fill('play.html', {LICENSE, TOKENS: JSON.stringify(TOKENS)}));
const page = n => fill('page.html', {LICENSE, HOME, TITLE: n ? `God's Remix #${n}` : "God's Remix", URL: HOME + (n || ''), PLAY: 'play.html' + (n ? '?n=' + n : ''), PIC: `pics/${n || 333}.jpg`});
// One file to try without internet: the same page with the art inside.
const js = JSON.stringify(r(new URL('art.html', S), 'utf8')).replace(/</g, '\\u003c'), solo = r(new URL('play.html', S), 'utf8').split("f.src='art.html#'+");
if (solo.length !== 2) throw Error('play.html changed'); w(new URL('GODS-REMIX-POST.html', D), solo.join(`f.src=(window.ART||=URL.createObjectURL(new Blob([${js}],{type:'text/html'})))+'#'+`));
w(new URL('index.html', S), page(0)); for (let n = 1; n <= 512; n++) w(new URL(n + '.html', S), page(n));
let miss = 0; for (let n = 1; n <= 512; n++) if (!existsSync(new URL(`pics/${n}.jpg`, S))) miss++;
console.log('built', miss ? `, ${miss} pictures missing: python pictures.py` : ', all pictures there');
