// _smoke_stack.mjs — 捕获首个 renderFrame 异常的完整调用栈（行号）
import puppeteer from 'puppeteer-core';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const html = resolve(process.argv[2]);
const t0 = +process.argv[3];
const CHROMES = [process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'];
const CHROME = CHROMES.find(p => p && existsSync(p));
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-device-scale-factor=1', '--allow-file-access-from-files'] });
try {
  const page = await browser.newPage();
  page.on('pageerror', e => console.log('PAGEERROR:', String(e).slice(0, 400)));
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
  await page.goto('file:///' + html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 30000 });
  await page.waitForFunction('!!window.P103', { timeout: 10000 });
  const stack = await page.evaluate((tt) => {
    try { window.P103.renderFrame(tt); return 'NO ERROR'; }
    catch (e) { return String(e.stack).slice(0, 900); }
  }, t0);
  console.log(stack);
} finally {
  await browser.close();
}
