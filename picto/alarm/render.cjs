// 書き出し: node render.cjs 出力.mp4   (Playwright の Chromium・ffmpeg・python3+numpy が必要)
// 1 フレームを 12 回に分けて描き、平均してモーションブラー (シャッター 180°) にする。
// シャッターはコマの頭から開くので、打撃などの瞬間 (コマの頭に合わせてある) は二重写しにならない。
const { chromium } = require('playwright');
const { spawn, execFileSync } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const OUT = path.resolve(process.argv[2] || 'alarm.mp4'), SAMPLES = 12, SHUTTER = 0.5, WORKERS = 4;
(async () => {
  const srv = http.createServer((q, r) => {
    if (q.url === '/scene.js') { r.setHeader('content-type', 'text/javascript'); r.end(fs.readFileSync(path.join(__dirname, 'scene.js'))); }
    else { r.setHeader('content-type', 'text/html'); r.end('<!doctype html>'); }
  });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'alarm-'));
  const wav = path.join(dir, 'a.wav');
  execFileSync('python3', [path.join(__dirname, 'sound.py'), wav], { stdio: 'inherit' });
  const browser = await chromium.launch();
  let total = Infinity, next = 0, fps = 60;
  const work = async () => {
    const page = await browser.newPage();
    page.on('pageerror', (e) => { throw e; });
    await page.goto(`http://127.0.0.1:${srv.address().port}/`);
    const info = await page.evaluate(async ([S, SH]) => {
      const m = await import('/scene.js');
      const c = Object.assign(document.createElement('canvas'), { width: m.W, height: m.H });
      const x = c.getContext('2d', { willReadFrequently: true }), acc = new Uint16Array(m.W * m.H * 4);
      const noise = new Float32Array(65536).map(() => Math.random() - 0.5); // 階調の縞を防ぐ
      window.frame = async (f) => {
        acc.fill(0);
        for (let s = 0; s < S; s++) {
          m.draw(x, (f + ((s + 0.5) / S) * SH) / m.FPS);
          const d = x.getImageData(0, 0, m.W, m.H).data;
          for (let i = 0; i < d.length; i++) acc[i] += d[i];
        }
        const o = x.createImageData(m.W, m.H), d = o.data;
        for (let i = 0; i < d.length; i += 4) { const n = noise[(i * 7 + (i >> 9) * 131) & 65535]; for (let k = 0; k < 3; k++) d[i + k] = acc[i + k] / S + n; d[i + 3] = 255; }
        x.setTransform(1, 0, 0, 1, 0, 0); x.putImageData(o, 0, 0);
        const b = new Uint8Array(await (await new Promise((r) => c.toBlob(r, 'image/png'))).arrayBuffer());
        let t = ''; for (let i = 0; i < b.length; i += 32768) t += String.fromCharCode(...b.subarray(i, i + 32768));
        return btoa(t);
      };
      return [Math.round(m.DURATION * m.FPS), m.FPS];
    }, [SAMPLES, SHUTTER]);
    [total, fps] = info;
    while (next < total) {
      const f = next++;
      fs.writeFileSync(path.join(dir, `${String(f).padStart(5, '0')}.png`), Buffer.from(await page.evaluate((n) => window.frame(n), f), 'base64'));
      if (f % 30 === 0) console.log(`${f} / ${total}`);
    }
  };
  await Promise.all(Array.from({ length: WORKERS }, work));
  await browser.close(); srv.close();
  const args = ['-y', '-loglevel', 'error', '-framerate', String(fps), '-i', path.join(dir, '%05d.png'), '-i', wav,
    '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '14', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709',
    '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT];
  await new Promise((ok, ng) => spawn('ffmpeg', args, { stdio: 'inherit' }).on('exit', (c) => (c ? ng(new Error(`ffmpeg ${c}`)) : ok())));
  fs.rmSync(dir, { recursive: true });
  console.log(OUT);
})().catch((e) => { console.error(e); process.exit(1); });
