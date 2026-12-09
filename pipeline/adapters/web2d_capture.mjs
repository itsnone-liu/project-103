// web2d_capture.mjs — BAC WEB_2D 帧捕获器（pipeline/adapters/）。
// 契约：目标 index.html 暴露 window.P103 = { duration, fps, width, height, renderFrame(t)->truthy }。
// 双通道错误（KP-003）：exit code + errors.json（console error / pageerror / renderFrame 异常 + 帧号）。
import puppeteer from 'puppeteer-core';
import { mkdirSync, rmSync, writeFileSync, existsSync, readdirSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const argv = Object.fromEntries(process.argv.slice(2).map(a => { const [k, v] = a.replace(/^--/, '').split('='); return [k, v ?? true]; }));
const CHROMES = [argv.chrome, process.env.CHROME_PATH,
  'C:/Program Files/Google/Chrome/Application/chrome.exe', 'C:/Program Files (x86)/Google/Chrome/Application/chrome.exe',
  '/usr/bin/google-chrome', '/usr/bin/chromium'];
const CHROME = CHROMES.find(p => p && existsSync(p));
if (!CHROME) { console.error('Chrome not found: --chrome=<path> or CHROME_PATH'); process.exit(2); }

const html = resolve(argv.html), outDir = resolve(argv.out || 'frames');
const fps = argv.fps ? +argv.fps : 24;
// 2026-10-17 分片模式判定提前：shard 进程绝不做 rmSync（并发下会互删他片帧）——
// 分片时的清场责任在驱动方（web2d.py 起进程前清）；全量模式保留 KP-008 清空语义。
const _shardSpec = argv.shard ? String(argv.shard) : '';
// 2026-10-18 修复：先清后建（原 mkdir→rmSync 顺序会把刚建的目录删掉，
// 单进程模式首帧 screenshot ENOENT crash，errors.json 冻结在上轮内容）。
if (!_shardSpec) rmSync(outDir, { recursive: true, force: true });   // KP-008：全量渲染前清空
mkdirSync(outDir, { recursive: true });

const errors = [];
let shardTag = '';                                            // 提升到顶层：try 块级作用域会在块外 ReferenceError
const browser = await puppeteer.launch({ executablePath: CHROME, headless: 'new',
  // 2026-10-17: file:// 页面绘制 file:// 图片后 getImageData 会因 origin 'null' 污染抛 SecurityError
  // （dh-c0-01 makeDuotone 运行时读像素 → 真图全部 unavailable 兜底示意）。加 flag 解除本地文件同源限制。
  args: ['--no-sandbox', '--disable-dev-shm-usage', '--force-device-scale-factor=1', '--allow-file-access-from-files'] });
try {
  const page = await browser.newPage();
  // 2026-10-18 KP-013：sol 有时生成"单文件模式"加载器——只认
  // window.P103_ASSET_DATA 注入的 data:image URI（不 fetch 本地路径），
  // 未提供时静默画占位框（"档案图像未载入"），ready/QA/0-blank 全部照常通过，
  // 唯一暴露途径是 VLM 抽帧对证（dh-c3-07 实况）。
  // 宿主侧一劳永逸修复：任何页面脚本运行前，把 code/assets/ 全部图片
  // 注入为 P103_ASSET_DATA；本地 fetch 模式的旧代码不读该全局，无影响。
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
        // sol 每段随机选用注入全局名（P103_ASSET_DATA / P103_EMBEDDED_ASSETS / P103_ASSETS / __P103_ASSETS__）——四别名齐发。
        window.P103_ASSET_DATA = d; window.P103_EMBEDDED_ASSETS = d;
        window.P103_ASSETS = d; window.__P103_ASSETS__ = d;
      }, assetData);
  }
  await page.setViewport({ width: +argv.width || 1920, height: +argv.height || 1080 });
  page.on('pageerror', e => errors.push({ kind: 'pageerror', message: String(e) }));
  // 2026-10-18 诊断增强：console "Failed to load resource" 不带 URL；网络层 requestfailed 带。
  page.on('requestfailed', r => { try { errors.push({ kind: 'netfail', message: ((r.failure() && r.failure().errorText) || '') + ' ' + r.url().slice(0, 180) }); } catch (_) {} });
  page.on('console', m => { if (m.type() === 'error') { const loc = m.location && m.location(); errors.push({ kind: 'console', message: m.text().slice(0, 300), url: loc && loc.url ? String(loc.url).slice(0, 200) : undefined }); } });
  await page.goto('file:///' + html.replace(/\\/g, '/'), { waitUntil: 'load', timeout: 30000 });
  // KP-009：sol 有时只挂别名（__P103__/__WEB2D__/web2d/__animation 或裸 renderFrame）
  // 而漏掉契约主名 window.P103 → waitForFunction 静默超时，repair 循环拿不到有效错误。
  // 兼容垫片：从任一别名合成 P103；全部缺席才报点名错误。
  await page.waitForFunction(
    'window.P103 || window.__P103__ || window.__WEB2D__ || window.web2d || window.__animation || window.renderFrame',
    { timeout: 15000 }).catch(() => {
      throw new Error('CONTRACT: window.P103 及全部已知别名（__P103__/__WEB2D__/web2d/__animation/renderFrame）' +
        '15s 内均未出现——init 未执行或契约对象缺失');
    });
  await page.evaluate(() => {
    if (!window.P103) {
      const api = window.__P103__ || window.__WEB2D__ || window.web2d || window.__animation || {};
      const rf = typeof api.renderFrame === 'function' ? api.renderFrame.bind(api)
        : (typeof window.renderFrame === 'function' ? window.renderFrame : null);
      // KP-010：sol 的 renderAt 常回显时间 t 或不返回值——t=0 时是 falsy 数字，
      // 契约的 truthy 检查只在 frame 0 误报。包装成恒真；真正的绘制失败仍以
      // renderFrame 异常形式上报，空白帧由 produce 的 frame_variance QA 兜底。
      window.P103 = Object.assign({}, api, {
        renderFrame: (...a) => { const r = rf && rf(...a); return r ? r : true; },
      });
    }
  });
  // KP-011 帧号/秒语义探测：sol 有时把 renderFrame 生成成帧号语义（内部再 /FPS），
  // 而捕获契约传秒——不桥接则全片内容被压到 1/FPS 时长，画面按 24 倍慢放
  // （4.3/5.1 实况：转场出现在 STARTS[1]*24≈151s，其余时间静止）。
  // 探针 raw(1)：返回 time≈1 → 秒语义（不桥接）；≈1/FPS → 帧语义（乘 FPS 桥接）。
  await page.evaluate(() => {
    const P = window.P103;
    const fps = (P && Number(P.fps)) || 24;
    const raw = P.renderFrame.bind(P);
    let pr = NaN;
    try {
      const r = raw(1);
      pr = r && typeof r === 'object' ? Number(r.time) : Number(r);
    } catch (e) { pr = NaN; }
    if (Number.isFinite(pr) && Math.abs(pr - 1) > 0.05
        && Math.abs(pr - 1 / fps) < 0.02) {
      window.P103.renderFrame = (t) => {
        const r = raw(t * fps);
        return r ? r : true;
      };
      window.__P103_FRAME_SEMANTICS__ = true;
    }
  });
  // KP-012：sol 的 fail-closed 代码常在 renderFrame 开头守卫 ready（"Await window.P103.ready"），
  // 而上方 waitForFunction 只等契约对象出现——图片/字体的 ready promise 还没 resolve 就开跑，
  // 全帧报守卫错误（dh-c3-01 实况：probe 等 ready 通过、capture 全帧失败）。
  // 等待 ready resolve（限时 25s；reject 则带真实原因给 repair 循环）；无 ready 的旧代码立即通过。
  await page.evaluate(() => Promise.race([
    (window.P103 && window.P103.ready) || Promise.resolve(),
    new Promise((_, rej) => setTimeout(
      () => rej(new Error('P103.ready 25s 未 resolve（资源加载挂起）')), 25000))
  ])).catch(e => { throw new Error('READY: ' + (e && e.message ? e.message : e)); });
  // 竞态防御：取消页面自驱动的 rAF/定时器循环（如"本地预览"），它们会在
  // renderFrame(t) 与 screenshot 之间用自有时钟重绘画布，污染捕获帧。
  await page.evaluate(() => {
    for (let id = 1; id < 100000; id++) { window.cancelAnimationFrame(id); window.clearInterval(id); window.clearTimeout(id); }
  });

  const spec = await page.evaluate(() => ({ ...window.P103, renderFrame: null }));
  const duration = argv.duration ? +argv.duration : (spec.duration || 0);
  if (!duration || duration <= 0) throw new Error('P103.duration 缺失/非法');
  const fpsEff = spec.fps || fps, w = spec.width || 1920, h = spec.height || 1080;
  // Match capture viewport to declared frame size; center-aligned preview layouts
  // otherwise get cropped by the old fixed 1920x1080 viewport clip.
  await page.setViewport({ width: w, height: h });
  await page.addStyleTag({ content: `html,body{width:${w}px!important;height:${h}px!important;min-height:0!important;margin:0!important;padding:0!important;display:block!important;overflow:hidden!important} canvas#stage{position:absolute!important;left:0!important;top:0!important;width:${w}px!important;height:${h}px!important;max-width:none!important;box-shadow:none!important} .cap{display:none!important}` });
  const n = Math.max(1, Math.round(duration * fpsEff));

  // 2026-10-17 渲染分片（批2 工序升级，用户批准）：--shard=k/N 只渲染第 k 片的帧区间，
  // 各片写同一 outDir（帧文件名天然不冲突），错误写 capture_errors.shard{k}.json 由驱动方合并。
  // 无 --shard 参数 = 全量渲染（旧行为，probe/单进程路径不变）。
  const shardArg = _shardSpec; // 形如 "1/4"（顶层已解析，此处仅判空）
  let i0 = 0, i1 = n;
  if (shardArg) {
    const mm = /^(\d+)\/(\d+)$/.exec(String(shardArg));
    if (!mm) throw new Error('shard 参数格式应为 k/N，如 1/4');
    const k = +mm[1], N = +mm[2];
    if (N < 1 || k < 1 || k > N) throw new Error(`shard k/N 越界: ${shardArg}`);
    i0 = Math.floor(n * (k - 1) / N);
    i1 = (k === N) ? n : Math.floor(n * k / N);
    shardTag = `.shard${k}`;
    console.log(`shard ${k}/${N}: frames [${i0}, ${i1}) of ${n}`);
  }

  for (let i = i0; i < i1; i++) {
    const t = i / fpsEff;
    let ok;
    try { ok = await page.evaluate(tt => window.P103.renderFrame(tt), t); }
    catch (e) { errors.push({ kind: 'renderFrame', frame: i, t, message: String(e).slice(0, 300) }); ok = false; }
    if (!ok && ok !== false) { errors.push({ kind: 'contract', frame: i, message: 'renderFrame 未返回真值' }); }
    await page.screenshot({ path: `${outDir}/f${String(i).padStart(5, '0')}.jpg`, type: 'jpeg', quality: 92,
      clip: { x: 0, y: 0, width: w, height: h } });
    if (i % 48 === 0) console.log(`frame ${i}/${n} t=${t.toFixed(2)}s`);
  }
  console.log(`captured ${shardTag ? (i1 - i0) + ' (shard) ' : ''}${n} frames (${duration}s @ ${fpsEff}fps ${w}x${h})`);
} finally {
  await browser.close();
}
writeFileSync(`${outDir}/../capture_errors${shardTag}.json`, JSON.stringify(errors, null, 1));
if (errors.length) { console.error(`ERRORS: ${errors.length} 条（见 capture_errors.json）`); process.exit(1); }
console.log('capture OK');
