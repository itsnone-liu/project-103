import puppeteer from 'puppeteer-core';
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const [htmlArg, tArg, boxArg, outPath] = process.argv.slice(2);
const html = resolve(htmlArg);
const CHROME = ['C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
  'C:\\Program Files (x86)\\Google\\Chrome\\Application\\chrome.exe'].find((p) => existsSync(p));
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  args: ['--no-sandbox', '--allow-file-access-from-files'] });
const page = await browser.newPage();
await page.setViewport({ width: 1920, height: 1080 });
page.on('pageerror', (e) => console.log('PAGEERROR', String(e).slice(0, 200)));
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
await new Promise((r) => setTimeout(r, 1500));
const t = Number(tArg);
await page.evaluate((tt) => window.P103.renderFrame(tt), t);
await new Promise((r) => setTimeout(r, 200));
const [x, y, w, h] = boxArg.split(',').map(Number);
if (outPath) {
  const buf = await page.screenshot({ clip: { x, y, width: w, height: h } });
  writeFileSync(outPath, buf);
}
console.log('t=' + t, 'ready=' + await page.evaluate(() => (window.__B2_FIG_READY__ ? window.__B2_FIG_READY__() : 'nofn')),
  'err=' + await page.evaluate(() => window.__B2_FIG_ERR__ || ''));
await browser.close();