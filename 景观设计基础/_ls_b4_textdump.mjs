// _ls_b4_textdump.mjs — 抓指定时刻画布上所有 fillText 文案（查句号↔画面错位/空句）。
// 用法: node 景观设计基础/_ls_b4_textdump.mjs --html=runs/ls-12-03/code/index.html --times=3.3,9.78,...
import puppeteer from '../pipeline/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const argv = Object.fromEntries(process.argv.slice(2).map(a => { const [k, v] = a.replace(/^--/, '').split('='); return [k, v ?? true]; }));
const CHROMES = [argv.chrome, process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'];
const CHROME = CHROMES.find(p => p && existsSync(p));
if (!CHROME) { console.error('Chrome not found'); process.exit(2); }
const html = resolve(argv.html);
const times = String(argv.times || '').split(',').map(Number).filter(Number.isFinite);

const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-device-scale-factor=1', '--allow-file-access-from-files'] });
const out = [];
let errs = [];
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
    window.__TEXTS = [];
    for (const fn of ['fillText', 'strokeText']) {
      const orig = CanvasRenderingContext2D.prototype[fn];
      CanvasRenderingContext2D.prototype[fn] = function (text, ...rest) {
        const s = String(text);
        if (s.trim()) window.__TEXTS.push(s.trim());
        return orig.call(this, text, ...rest);
      };
    }
  });
  await page.setViewport({ width: 1920, height: 1080 });
  page.on('pageerror', e => errs.push(String(e).slice(0, 200)));
  await page.goto('file:///' + html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 30000 });
  await page.waitForFunction('window.P103 && typeof window.P103.renderFrame === "function"', { timeout: 20000 });
  for (const t of times) {
    try {
      await page.evaluate(tt => { window.__TEXTS = []; window.P103.renderFrame(tt); }, t);
      const texts = await page.evaluate(() => window.__TEXTS);
      out.push({ t, n: texts.length, texts });
    } catch (e) {
      out.push({ t, n: 0, texts: [], err: String(e).slice(0, 160) });
    }
  }
} catch (e) {
  errs.push('FATAL ' + String(e).slice(0, 200));
} finally {
  await browser.close();
}
console.log(JSON.stringify({ html, n: out.length, out, errors: errs.slice(0, 6) }));
process.exit(0);
