#!/usr/bin/env node
// ヘッドレス Chromium (WebGL) でフレームを 1 枚ずつ決定論的に描画し、PNG 連番に書き出す。
// 速い動きのフレームはサブフレームを平均してモーションブラーを付ける。
//
// 使い方:
//   node scripts/render.mjs --theme elnino --out build/elnino/frames [--from 0 --to 1199] [--step 1]
//                           [--workers 3] [--frames 10,200,400] [--noblur]
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { createRequire } from 'node:module';

const require = createRequire(import.meta.url);
let chromium;
try { ({ chromium } = require('playwright')); } catch { ({ chromium } = await import('/opt/node-tools/node_modules/playwright/index.mjs')); }
const { PNG } = require('pngjs');

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = Object.fromEntries(process.argv.slice(2).reduce((a, v, i, arr) => {
  if (v.startsWith('--')) a.push([v.slice(2), arr[i + 1] && !arr[i + 1].startsWith('--') ? arr[i + 1] : true]); return a;
}, []));
const theme = args.theme || 'elnino';
const SPEC = JSON.parse(fs.readFileSync(path.join(path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..'), 'themes', theme, 'script.json')));
const VW = SPEC.width || 1080, VH = SPEC.height || 1920;
const outDir = path.resolve(ROOT, args.out || `build/${theme}/frames`);
fs.mkdirSync(outDir, { recursive: true });

// 静的ファイルサーバ
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.woff2': 'font/woff2', '.wav': 'audio/wav' };
const server = http.createServer((req, res) => {
  const p = path.join(ROOT, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(ROOT) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); return res.end(); }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const url = `http://127.0.0.1:${server.address().port}/src/index.html?theme=${theme}&w=${VW}&h=${VH}`;

async function openPage() {
  const browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-gpu-vsync', '--font-render-hinting=none'] });
  const page = await browser.newPage({ viewport: { width: VW, height: VH }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error') console.error('[page]', m.text()); });
  page.on('pageerror', e => console.error('[pageerror]', e.message));
  await page.goto(url);
  await page.waitForFunction(() => window.READY || window.INIT_ERROR, null, { timeout: 300000 });
  const err = await page.evaluate(() => window.INIT_ERROR);
  if (err) throw new Error(err);
  return { browser, page };
}

const clip = { x: 0, y: 0, width: VW, height: VH };
async function shot(page, f, sub) {
  await page.evaluate(([f, s]) => window.renderFrame(f, s), [f, sub]);
  return page.screenshot({ clip, type: 'png', animations: 'disabled', caret: 'hide' });
}

async function frameBuffer(page, f, blur) {
  const n = blur ? await page.evaluate(f => window.motionSamples(f), f) : 1;
  if (n <= 1) return shot(page, f, 0);
  // シャッター角 180°: フレーム間隔の前後 1/4 ずつ
  let acc = null, w = 0, h = 0;
  for (let i = 0; i < n; i++) {
    const sub = -0.25 + 0.5 * (i + 0.5) / n;
    const png = PNG.sync.read(await shot(page, f, sub));
    if (!acc) { w = png.width; h = png.height; acc = new Float32Array(png.data.length); }
    for (let k = 0; k < png.data.length; k++) acc[k] += png.data[k];
  }
  const out = new PNG({ width: w, height: h });
  for (let k = 0; k < acc.length; k++) out.data[k] = Math.round(acc[k] / n);
  return PNG.sync.write(out, { deflateLevel: 1 });
}
async function renderOne(page, f, blur) {
  fs.writeFileSync(path.join(outDir, `f_${String(f).padStart(5, '0')}.png`), await frameBuffer(page, f, blur));
}
// セグメント単位で直接動画化 (長尺でディスクを使わない): ffmpeg へ PNG をパイプ
import { spawn } from 'node:child_process';
async function renderSegment(page, frames, file, fps, blur) {
  const tmp = file + '.part.mp4';
  const ff = spawn('ffmpeg', ['-y', '-hide_banner', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', '-',
    '-c:v', 'libx264', '-preset', 'medium', '-crf', '10', '-pix_fmt', 'yuv420p', '-r', String(fps), tmp], { stdio: ['pipe', 'inherit', 'inherit'] });
  const done = new Promise((res, rej) => ff.on('close', c => c === 0 ? res() : rej(new Error('ffmpeg ' + c))));
  for (const f of frames) {
    const buf = await frameBuffer(page, f, blur);
    if (!ff.stdin.write(buf)) await new Promise(r => ff.stdin.once('drain', r));
  }
  ff.stdin.end(); await done;
  fs.renameSync(tmp, file);
}

const probe = await openPage();
const info = await probe.page.evaluate(() => window.getTimeline());
fs.writeFileSync(path.join(ROOT, `build/${theme}/timeline.json`), JSON.stringify(info, null, 1));
const total = Math.round(info.duration * info.fps);
let frames;
if (args.frames) frames = String(args.frames).split(',').map(Number);
else {
  const from = +(args.from ?? 0), to = +(args.to ?? total - 1), step = +(args.step ?? 1);
  frames = []; for (let f = from; f <= to; f += step) frames.push(f);
}
const blur = !args.noblur;
const nW = Math.max(1, +(args.workers || 1));
if (args.segments) { // --segments <フレーム数>: 長尺モード
  const SEG = +args.segments, segs = [];
  for (let s0 = 0; s0 < frames.length; s0 += SEG) segs.push(frames.slice(s0, s0 + SEG));
  const pagesS = [probe];
  for (let i = 1; i < nW; i++) pagesS.push(await openPage());
  let nextS = 0, doneS = 0; const t0s = Date.now();
  await Promise.all(pagesS.map(async ({ page }) => {
    while (nextS < segs.length) {
      const k = nextS++, file = path.join(outDir, `seg_${String(segs[k][0]).padStart(6, '0')}.mp4`);
      if (fs.existsSync(file) && !args.force) { doneS++; continue; }   // 途中から再開できる
      await renderSegment(page, segs[k], file, info.fps, blur);
      doneS++;
      const el = (Date.now() - t0s) / 1000;
      console.log(`segment ${doneS}/${segs.length}  ${(el / 60).toFixed(1)}min elapsed`);
    }
  }));
  for (const p of pagesS) await p.browser.close();
  server.close(); console.log('rendered segments to', outDir); process.exit(0);
}
const pages = [probe];
for (let i = 1; i < nW; i++) pages.push(await openPage());
let next = 0, done = 0; const t0 = Date.now();
await Promise.all(pages.map(async ({ page }) => {
  while (next < frames.length) {
    const f = frames[next++];
    await renderOne(page, f, blur);
    done++;
    if (done % 20 === 0 || done === frames.length) {
      const el = (Date.now() - t0) / 1000;
      console.log(`${done}/${frames.length} frames  ${(el / done).toFixed(2)}s/frame  eta ${((frames.length - done) * el / done / 60).toFixed(1)}min`);
    }
  }
}));
for (const p of pages) await p.browser.close();
server.close();
console.log('rendered', frames.length, 'frames to', outDir);
