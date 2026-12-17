import puppeteer from "./pipeline/node_modules/puppeteer-core/lib/puppeteer/puppeteer-core.js";

const exe = "C:/Program Files/Google/Chrome/Application/chrome.exe";
const browser = await puppeteer.launch({ executablePath: exe, headless: "new", args: ["--no-sandbox", "--allow-file-access-from-files"] });
const page = await browser.newPage();
await page.setViewport({ width: 1440, height: 1000, deviceScaleFactor: 1 });
await page.goto("http://127.0.0.1:8861/lsv4.html", { waitUntil: "networkidle2", timeout: 45000 });
await new Promise(r => setTimeout(r, 2000));
await page.screenshot({ path: "景观设计基础/_gallery_ls_b4_top.jpg", quality: 88, type: "jpeg" });
await page.evaluate(() => document.querySelectorAll(".seg")[8].scrollIntoView({ block: "start" }));
await new Promise(r => setTimeout(r, 1200));
await page.screenshot({ path: "景观设计基础/_gallery_ls_b4_12-01.jpg", quality: 88, type: "jpeg" });
await page.evaluate(() => document.querySelectorAll(".seg")[15].scrollIntoView({ block: "start" }));
await new Promise(r => setTimeout(r, 1200));
await page.screenshot({ path: "景观设计基础/_gallery_ls_b4_12-06.jpg", quality: 88, type: "jpeg" });
const info = await page.evaluate(() => ({
  title: document.title,
  cards: document.querySelectorAll(".seg").length,
  videos: [...document.querySelectorAll("video")].map(v => ({ src: v.getAttribute("src"), w: v.videoWidth, h: v.videoHeight, err: v.error?.code || null })),
  imgs: [...document.images].map(i => ({ src: i.getAttribute("src"), ok: i.naturalWidth > 0 })),
  ledger: !!document.body.innerText.includes("B4"),
}));
console.log(JSON.stringify(info, null, 1));
await browser.close();
