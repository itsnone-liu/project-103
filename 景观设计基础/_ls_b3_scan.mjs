// _ls_b3_scan.mjs — 一次 Chrome 会话内批量抓帧（改码后逐句验墨迹用）。
// 用法: node 景观设计基础/_ls_b3_scan.mjs --html=runs/ls-7-01/code/index.html --outdir=runs/ls-7-01/out/scan --times="1.2,9.4,..."
import puppeteer from '../pipeline/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js';
import { existsSync, readdirSync, readFileSync, mkdirSync } from 'node:fs';
import { resolve, join } from 'node:path';

const argv = Object.fromEntries(process.argv.slice(2).map(a => { const [k, v] = a.replace(/^--/, '').split('='); return [k, v ?? true]; }));
const CHROME = [process.env.CHROME_PATH, 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'].find(p => p && existsSync(p));
const html = resolve(argv.html), outdir = resolve(argv.outdir);
const times = String(argv.times || '').split(',').map(Number).filter(Number.isFinite);
mkdirSync(outdir, { recursive: true });
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-device-scale-factor=1', '--allow-file-access-from-files'] });
try {
  const page = await browser.newPage();
  const assetDir = resolve(html, '..', 'assets');
  if (existsSync(assetDir)) {
    const d = {};
    for (const f of readdirSync(assetDir)) {
      if (!/\.(jpe?g|png)$/i.test(f)) continue;
      d[f] = 'data:' + (/\.png$/i.test(f) ? 'image/png' : 'image/jpeg') + ';base64,' + readFileSync(resolve(assetDir, f)).toString('base64');
    }
    if (Object.keys(d).length) await page.evaluateOnNewDocument(x => {
      window.P103_ASSET_DATA = x; window.P103_EMBEDDED_ASSETS = x; window.P103_ASSETS = x; window.__P103_ASSETS__ = x;
    }, d);
  }
  await page.setViewport({ width: 1920, height: 1080 });
  await page.goto('file:///' + html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 30000 });
  await page.waitForFunction('window.P103 && typeof window.P103.renderFrame === "function"', { timeout: 20000 });
  for (let i = 0; i < times.length; i++) {
    const t = times[i];
    await page.evaluate(tt => window.P103.renderFrame(tt), t);
    await new Promise(r => setTimeout(r, 60));
    await page.evaluate(tt => window.P103.renderFrame(tt), t);
    await page.screenshot({ path: join(outdir, `s${String(i + 1).padStart(2, '0')}.jpg`), type: 'jpeg', quality: 80,
      clip: { x: 0, y: 0, width: 1920, height: 1080 } });
  }
  console.log('scan ok', times.length);
} finally { await browser.close(); }
