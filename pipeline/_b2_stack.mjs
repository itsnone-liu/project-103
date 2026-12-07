import puppeteer from 'puppeteer-core';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const [htmlArg, tArg] = process.argv.slice(2);
const html = resolve(htmlArg);
const CHROME = ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe'].find((p) => existsSync(p));
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  args: ['--no-sandbox', '--allow-file-access-from-files'] });
const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 1080 });
page.on('pageerror', (e) => console.log('PAGEERROR\n' + (e.stack || String(e))));
const assetDir = resolve(html, '..', 'assets');
if (existsSync(assetDir)) {
  const assetData = {};
  for (const f of readdirSync(assetDir)) {
    if (!/\.(jpe?g|png)$/i.test(f)) continue;
    const mime = /\.png$/i.test(f) ? 'image/png' : 'image/jpeg';
    assetData[f] = 'data:' + mime + ';base64,' + readFileSync(resolve(assetDir, f)).toString('base64');
  }
  if (Object.keys(assetData).length)
    await page.evaluateOnNewDocument((d) => {
      window.P103_ASSET_DATA = d; window.P103_EMBEDDED_ASSETS = d;
      window.P103_ASSETS = d; window.__P103_ASSETS__ = d;
    }, assetData);
}
await page.goto('file:///' + html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 30000 });
await new Promise((r) => setTimeout(r, 1200));
const t = Number(tArg);
const msg = await page.evaluate((tt) => {
  try { window.P103.renderFrame(tt); return 'ok'; } catch (e) { return String(e.stack || e); }
}, t);
console.log('t=' + t, msg.slice(0, 1500));
await browser.close();