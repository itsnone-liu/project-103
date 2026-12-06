// _smoke.mjs — renderFrame 全时长采样冒烟（0.5s 步进），一次收集全部运行时异常
// 用法: node _smoke.mjs <index.html 绝对路径> [步长秒，默认 0.5]
import puppeteer from 'puppeteer-core';
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const html = resolve(process.argv[2]);
const step = process.argv[3] ? +process.argv[3] : 0.5;
const CHROMES = [process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'];
const CHROME = CHROMES.find(p => p && existsSync(p));
if (!CHROME) { console.error('Chrome not found'); process.exit(2); }

const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-device-scale-factor=1', '--allow-file-access-from-files'] });
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080 });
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
  const result = await page.evaluate((st) => {
    const P = window.P103;
    const total = (P && Number(P.duration)) || 323.3;
    const errs = [];
    let t = 0;
    for (; t <= total + 0.001; t += st) {
      try { P.renderFrame(Math.min(t, total)); } catch (e) {
        errs.push({ t: +t.toFixed(3), msg: String(e && e.message || e).slice(0, 180) });
        if (errs.length >= 500) break;
      }
    }
    return { total, sampled: +(t / st).toFixed(0), errs, hasFig: !!(window.P103_ASSET_DATA) };
  }, step);
  console.log(`总时长 ${result.total}s，采样 ${result.sampled} 点，异常 ${result.errs.length} 处`);
  // 相邻同类异常压缩输出
  const seen = [];
  for (const e of result.errs) {
    const last = seen[seen.length - 1];
    if (last && last.msg === e.msg) { last.end = e.t; last.n++; }
    else seen.push({ start: e.t, end: e.t, n: 1, msg: e.msg });
  }
  for (const s of seen) console.log(`  t ${s.start}–${s.end} (${s.n}次): ${s.msg}`);
  process.exit(result.errs.length ? 1 : 0);
} finally {
  await browser.close();
}
