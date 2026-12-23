// Link preview images of the GAID Observatory (design/SITE_PAGES.md, Section 8): 1,200 by 630 pixels, one for each
// chart (title, chart, Data source line) and one for every other page (site/previews/site.png).
// Run after build_site.py:  node code/preview_images.mjs            all images
//                           node code/preview_images.mjs <slug> ...  only these charts ("site" for the site image)
// Needs Node 22 or later and Google Chrome (another Chrome: set CHROME_PATH). Installs nothing, and serves the site to this
// computer only. The images sit outside site/assets and site/data, so they do not change the build version.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = join(dirname(fileURLToPath(import.meta.url)), '..', 'site'), OUT = join(SITE, 'previews');
const CHROME = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const WIDTH = 1200, HEIGHT = 630, TABS = 4;
const TYPES = { '.html': 'text/html; charset=utf-8', '.css': 'text/css', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json',
  '.svg': 'image/svg+xml', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };

const server = createServer((req, res) => {
  let p = normalize(join(SITE, decodeURIComponent(req.url.split('?')[0])));
  if (p.startsWith(SITE) && existsSync(p) && statSync(p).isDirectory()) p = join(p, 'index.html');
  if (!p.startsWith(SITE) || !existsSync(p)) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': TYPES[extname(p)] || 'application/octet-stream' }); res.end(readFileSync(p));
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const BASE = 'http://127.0.0.1:' + server.address().port;

/* Chrome, driven through its DevTools protocol */
const profile = mkdtempSync(join(tmpdir(), 'gaid-previews-'));
const chrome = spawn(CHROME, ['--headless=new', '--remote-debugging-port=0', '--user-data-dir=' + profile, '--no-first-run',
  '--no-default-browser-check', '--hide-scrollbars', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
const address = await new Promise((ok, no) => {
  let said = ''; setTimeout(() => no(new Error('Chrome did not start. ' + said)), 20000).unref();
  chrome.on('error', no); chrome.stderr.on('data', d => { said += d; const m = said.match(/ws:\/\/\S+/); if (m) ok(m[0]); });
});
const ws = new WebSocket(address); await new Promise(r => { ws.onopen = r; });
let last = 0; const waiting = new Map(), loads = new Map();
ws.onmessage = m => {
  const j = JSON.parse(m.data);
  if (j.id) { const [ok, no] = waiting.get(j.id); waiting.delete(j.id); j.error ? no(new Error(j.error.message)) : ok(j.result); }
  else if (j.method === 'Page.loadEventFired' && loads.has(j.sessionId)) loads.get(j.sessionId)();
};
const send = (method, params = {}, sessionId) => new Promise((ok, no) => { waiting.set(++last, [ok, no]); ws.send(JSON.stringify({ id: last, method, params, sessionId })); });
const pause = ms => new Promise(r => setTimeout(r, ms));
async function openTab() {
  const { targetId } = await send('Target.createTarget', { url: 'about:blank', newWindow: true });   // a window of its own, so that Chrome keeps drawing it
  const { sessionId } = await send('Target.attachToTarget', { targetId, flatten: true });
  const call = (m, p) => send(m, p, sessionId);
  await call('Page.enable'); await call('Runtime.enable');
  await call('Emulation.setDeviceMetricsOverride', { width: WIDTH, height: HEIGHT, deviceScaleFactor: 1, mobile: false });
  await call('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-color-scheme', value: 'light' }, { name: 'prefers-reduced-motion', value: 'reduce' }] });
  const run = async code => {
    const r = await call('Runtime.evaluate', { expression: code, awaitPromise: true, returnByValue: true });
    if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text);
    return r.result.value;
  };
  const until = async (code, what, ms = 20000) => { const t = Date.now(); while (!await run(code)) { if (Date.now() - t > ms) throw new Error('waited too long for ' + what); await pause(60); } };
  const go = async path => {
    const loaded = new Promise((ok, no) => { const t = setTimeout(() => no(new Error('the page did not load')), 30000); loads.set(sessionId, () => { clearTimeout(t); ok(); }); });
    await call('Page.navigate', { url: BASE + path }); await loaded;
  };
  const save = async name => {
    const { data } = await call('Page.captureScreenshot', { format: 'png', clip: { x: 0, y: 0, width: WIDTH, height: HEIGHT, scale: 1 } });
    const png = Buffer.from(data, 'base64');
    if (png.readUInt32BE(16) !== WIDTH || png.readUInt32BE(20) !== HEIGHT) throw new Error('wrong image size');
    writeFileSync(join(OUT, name + '.png'), png); return png.length;
  };
  const first = code => call('Page.addScriptToEvaluateOnNewDocument', { source: code });
  return { run, until, go, save, first };
}

/* one chart: its title, the chart as the page opens it, and the Data source line */
const chartPage = slug => `(async () => {
  const d = await (await fetch('/data/indicators/${slug}.json')).json();
  const box = document.querySelector('.gr-chart'), make = (tag, css, text) => { const x = document.createElement(tag); x.style.cssText = css; x.textContent = text; return x; };
  const sheet = make('div', 'position:fixed;inset:0;z-index:9999;box-sizing:border-box;padding:34px 44px 26px;display:flex;flex-direction:column;background:var(--bg);color:var(--ink)', '');
  const title = make('div', 'font:600 40px/1.12 "Cormorant Garamond",Georgia,serif;margin:0 0 14px;text-wrap:balance', d.title);
  const foot = make('div', 'display:flex;justify-content:space-between;gap:40px;margin-top:14px;font:400 17px/1.35 "Source Serif 4",Georgia,serif', '');
  foot.append(make('span', '', 'Data source: ' + d.source.name + ' (' + d.source.year + ')'), make('span', 'white-space:nowrap;font-weight:600', 'GAID Observatory, AI in Society'));
  box.style.cssText = 'flex:1;min-height:0;width:1112px;overflow:hidden;display:flex;justify-content:center;align-items:center';
  sheet.append(title, box, foot); document.documentElement.append(sheet);
  await document.fonts.load('600 40px "Cormorant Garamond"'); await document.fonts.load('400 17px "Source Serif 4"'); await document.fonts.ready;
  const room = box.clientHeight, redraw = async w => { box.style.width = w + 'px'; box.style.alignSelf = 'center'; dispatchEvent(new Event('resize')); await new Promise(r => setTimeout(r, 320)); return box.querySelector('svg'); };
  let svg = await redraw(1112);
  if (!svg) {
    const table = box.querySelector('table'); if (!table) return 'nothing drawn';
    // the one chart that opens as a table: its first rows, at a size that can be read in a preview
    box.style.alignItems = 'flex-start'; box.firstElementChild.style.cssText = 'width:1112px;max-height:none;overflow:hidden';
    table.style.cssText = 'width:100%;font-size:21px'; table.querySelectorAll('th').forEach(x => { x.style.fontSize = '15px'; });
    return 'table';
  }
  // a map grows taller with its width, so it is drawn again at the width whose height fits
  const h = svg.viewBox.baseVal.height; if (h > room * 1.02) svg = await redraw(Math.max(700, Math.floor(1112 * room / h)));
  const v = svg.viewBox.baseVal, k = Math.min(1112 / v.width, room / v.height);
  box.style.width = '1112px'; svg.style.cssText += ';flex:none;max-width:none;width:' + v.width * k + 'px;height:' + v.height * k + 'px';
  document.querySelectorAll('.profile-card').forEach(x => x.remove());
  return 'ok';
})()`;

async function chart(tab, slug) {
  await tab.go('/grapher/' + slug + '/?embed=1');
  await tab.until(`!!document.querySelector('.gr-chart svg, .gr-chart table')`, 'the chart');
  const state = await tab.run(chartPage(slug));
  if (state !== 'ok' && state !== 'table') throw new Error(state);
  await pause(80); return [await tab.save(slug), state];
}

/* every other page: the globe of the home page with the name of the site, always lit as at 10:00 UTC on 20 March 2026 */
async function site(tab) {
  await tab.first(`(() => { const D = Date, at = D.UTC(2026, 2, 20, 10); window.Date = class extends D { constructor(...a) { if (a.length) super(...a); else super(at); } static now() { return at; } }; })()`);
  await tab.go('/');
  await tab.until(`!!document.querySelector('.globe-hero.gh-ready')`, 'the globe', 40000);
  await tab.run(`(async () => {
    const s = document.createElement('style');
    s.textContent = 'header.site,.gh-home,.gh-find,.gh-zoom,.gh-hint,.gh-credit,.gh-tip,.gh-loading,.gh-panel{display:none!important}.globe-hero{position:fixed!important;inset:0!important;width:1200px!important;height:630px!important;margin:0!important;z-index:9998}.globe-hero{background:#020207!important}.gh-canvas{left:290px!important;-webkit-mask-image:linear-gradient(to right,transparent,#000 260px);mask-image:linear-gradient(to right,transparent,#000 260px)}';
    const name = document.createElement('div'); name.style.cssText = 'position:fixed;left:64px;top:0;height:630px;z-index:9999;display:flex;flex-direction:column;justify-content:center;color:#F5F0E8';
    name.innerHTML = '<div style="font:400 25px/1.2 Cormorant Garamond,Georgia,serif;letter-spacing:.2em;text-transform:uppercase;margin-bottom:16px">AI <i>in</i> Society</div><div style="font:600 78px/1 Cormorant Garamond,Georgia,serif">GAID<br>Observatory</div>';
    document.head.append(s); document.body.append(name); dispatchEvent(new Event('resize')); await document.fonts.ready; await new Promise(r => setTimeout(r, 2500));
  })()`);
  return [await tab.save('site'), 'ok'];
}

mkdirSync(OUT, { recursive: true });
const all = readdirSync(join(SITE, 'grapher'), { withFileTypes: true }).filter(f => f.isDirectory()).map(f => f.name);
const asked = process.argv.slice(2), queue = asked.length ? [...asked] : ['site', ...all], total = queue.length, failed = [], tables = [];
let bytes = 0;
await Promise.all(Array.from({ length: Math.min(TABS, total) }, async () => {
  const tab = await openTab(); let name;
  while ((name = queue.shift())) {
    try { const [n, state] = name === 'site' ? await site(tab) : await chart(tab, name); bytes += n; if (state === 'table') tables.push(name); }
    catch (err) { failed.push(name + ': ' + err.message); }
  }
}));
await send('Browser.close').catch(() => {});
await new Promise(r => { if (chrome.exitCode !== null) return r(); chrome.on('exit', r); setTimeout(r, 4000).unref(); });
rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); server.close();
console.log('preview images: ' + (total - failed.length) + ' of ' + total + ' | ' + (bytes / 1e6).toFixed(1) + ' MB' + (tables.length ? ' | shown as a table: ' + tables.join(', ') : ''));
if (failed.length) { console.error('FAILED\n' + failed.join('\n')); process.exitCode = 1; }
