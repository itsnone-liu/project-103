// _ls_b4_stack.mjs — 抓 index.html 运行时异常栈（给探针报 ReferenceError 的段定位）
// 用法: node 景观设计基础/_ls_b4_stack.mjs --html=runs/ls-11-04/code/index.html --duration=297.66
import puppeteer from '../pipeline/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js';
import { existsSync } from 'node:fs';
import { resolve } from 'node:path';

const argv = Object.fromEntries(process.argv.slice(2).map(a => { const [k, v] = a.replace(/^--/, '').split('='); return [k, v ?? true]; }));
const CHROMES = ['C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe'];
const CHROME = CHROMES.find(p => existsSync(p));
const html = resolve(argv.html);
const duration = +argv.duration || 300;
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-device-scale-factor=1', '--allow-file-access-from-files'] });
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 1920, height: 1080 });
  page.on('pageerror', e => console.log('PAGEERROR', e.stack || String(e)));
  await page.goto('file:///' + html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 30000 });
  await page.waitForFunction('window.P103 && typeof window.P103.renderFrame === "function"', { timeout: 20000 });
  for (let t = 0; t <= duration; t += 1.5) {
    const r = await page.evaluate(tt => {
      try { window.__T = tt; window.P103.renderFrame(tt); return null; }
      catch (e) { return { t: tt, msg: String(e), stack: String(e && e.stack || '') }; }
    }, t);
    if (r) { console.log(JSON.stringify(r)); break; }
    await new Promise(r => setTimeout(r, 12));
  }
} finally { await browser.close(); }
