// _ls_b1_textprobe.mjs — 运行时文字探针：拦截 canvas fillText/strokeText，抓 undefined/NaN 等占位文本。
// 用法: node 景观设计基础/_ls_b1_textprobe.mjs --html=runs/ls-00/code/index.html --duration=297.25 [--step=1.5]
import puppeteer from '../pipeline/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const argv = Object.fromEntries(process.argv.slice(2).map(a => { const [k, v] = a.replace(/^--/, '').split('='); return [k, v ?? true]; }));
const CHROMES = [argv.chrome, process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'];
const CHROME = CHROMES.find(p => p && existsSync(p));
if (!CHROME) { console.error('Chrome not found'); process.exit(2); }
const html = resolve(argv.html);
const duration = +argv.duration || 300;
const step = +argv.step || 1.5;

const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-device-scale-factor=1', '--allow-file-access-from-files'] });
const bad = [];
let frames = 0, errs = [];
try {
  const page = await browser.newPage();
  const assetDir = resolve(html, '..', 'assets');
  if (existsSync(assetDir)) {
    const assetData = {};
    for (const f of readdirSync(assetDir)) {
      if (!/\.(jpe?g|png)$/i.test(f)) continue;
      const mime = /\.png$/i.test(f) ? 'image/png' : 'image/jpeg';
      assetData[f] = 'data:' + mime + ';base64,' + readFileSync(resolve(assetDir, f)).toString('base64');
    }
    if (Object.keys(assetData).length)
      await page.evaluateOnNewDocument(d => {
        window.P103_ASSET_DATA = d; window.P103_EMBEDDED_ASSETS = d;
        window.P103_ASSETS = d; window.__P103_ASSETS__ = d;
      }, assetData);
  }
  await page.evaluateOnNewDocument(() => {
    window.__BADTEXT = [];
    const RX = /undefined|NaN|\[object|TODO|占位/;
    for (const fn of ['fillText', 'strokeText']) {
      const orig = CanvasRenderingContext2D.prototype[fn];
      CanvasRenderingContext2D.prototype[fn] = function (text, ...rest) {
        const s = String(text);
        if (RX.test(s)) {
          const st = (new Error().stack || '').split('\n').slice(1, 8).join(' | ').slice(0, 700);
          window.__BADTEXT.push({ fn, text: s.slice(0, 120), t: window.__T, stack: st });
        }
        return orig.call(this, text, ...rest);
      };
    }
  });
  await page.setViewport({ width: 1920, height: 1080 });
  page.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await page.goto('file:///' + html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 30000 });
  await page.waitForFunction('window.P103 && typeof window.P103.renderFrame === "function"', { timeout: 20000 });
  for (let t = 0; t <= duration; t += step) {
    await page.evaluate(tt => { window.__T = tt; window.P103.renderFrame(tt); }, t);
    await new Promise(r => setTimeout(r, 12));
    frames++;
  }
  bad.push(...(await page.evaluate(() => window.__BADTEXT.map(o => ({ ...o, t: Math.round((o.t || 0) * 10) / 10 })))));
} catch (e) {
  errs.push('FATAL ' + String(e).slice(0, 200));
} finally {
  await browser.close();
}
const uniq = [];
const seen = new Set();
for (const b of bad) { const k = b.text; if (!seen.has(k)) { seen.add(k); uniq.push(b); } }
console.log(JSON.stringify({ html, frames, bad_count: bad.length, bad_uniq: uniq.slice(0, 12), errors: errs.slice(0, 6) }));
process.exit(bad.length || errs.length ? 1 : 0);
