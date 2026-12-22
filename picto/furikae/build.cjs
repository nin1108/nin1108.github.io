// 見本動画と YMM4 プロジェクト一式を作る: node build.cjs 出力フォルダ   (Playwright の Chromium・ffmpeg・python3+numpy が必要)
const { chromium } = require('playwright'), { spawn, execFileSync } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const OUT = path.resolve(process.argv[2] || 'picto_furikae'), ROOT = path.join(__dirname, '..'), SAMPLES = 6, WORKERS = 4;
const NAMES = { bgm: 'BGM', slide: 'スライド', calendar: 'カレンダー', bank: '銀行', coin: '硬貨', complete: '納税完了', notice: 'お知らせ', mug: 'カップ', cheer: 'ガッツポーズ' };
(async () => {
  fs.mkdirSync(OUT, { recursive: true }); const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'furikae-'));
  const sounds = execFileSync('python3', [path.join(__dirname, 'sound.py'), path.join(OUT, 'sound')]).toString().trim().split('\n').map((l) => l.split(' ')).map(([f, a, n]) => [f, NAMES[f], +a, +n]);
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, path.normalize(q.url)); if (q.url.endsWith('.js') && fs.existsSync(f)) { r.setHeader('content-type', 'text/javascript'); r.end(fs.readFileSync(f)); } else { r.setHeader('content-type', 'text/html'); r.end('<!doctype html>'); } });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok)); const b = await chromium.launch(); let next = 0, END = 1;
  await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
    const page = await b.newPage(); page.on('pageerror', (e) => { throw e; }); await page.goto(`http://127.0.0.1:${srv.address().port}/`); await page.addScriptTag({ path: path.join(ROOT, '../draw/vendor/paper-core.min.js') });
    END = await page.evaluate(async (S) => {
      const { def } = await import('/furikae/scene.js'), { paint } = await import('/lib/kit.js'), c = Object.assign(document.createElement('canvas'), { width: 1920, height: 1080 }), x = c.getContext('2d', { willReadFrequently: true }), acc = new Uint16Array(1920 * 1080 * 4);
      window.frame = async (f) => { // ごく軽いモーションブラー
        acc.fill(0); for (let s = 0; s < S; s++) { paint(x, def, (f + s / S * 0.4) / def.FPS); const d = x.getImageData(0, 0, 1920, 1080).data; for (let i = 0; i < d.length; i++) acc[i] += d[i]; }
        const o = x.createImageData(1920, 1080); for (let i = 0; i < acc.length; i++) o.data[i] = Math.round(acc[i] / S); x.setTransform(1, 0, 0, 1, 0, 0); x.putImageData(o, 0, 0);
        const u = new Uint8Array(await (await new Promise((r) => c.toBlob(r, 'image/png'))).arrayBuffer()); let t = ''; for (let i = 0; i < u.length; i += 32768) t += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(t);
      }; return def.END;
    }, SAMPLES);
    if (w === 0) { const d = await page.evaluate(async (s) => (await import('/lib/convert.js')).project((await import('/furikae/scene.js')).def, s), sounds); fs.writeFileSync(path.join(OUT, 'furikae.ymmp'), '\ufeff' + JSON.stringify(d)); const k = d.Timeline.Items.map((i) => i.KeyFrames.Count); console.log('アイテム', k.length, 'レイヤー', d.Timeline.MaxLayer + 1, '中間点 最大', Math.max(...k)); if (process.argv[3] === 'ymmp') next = 1e9; }
    while (next < END) { const f = next++; fs.writeFileSync(path.join(tmp, String(f).padStart(5, '0') + '.png'), Buffer.from(await page.evaluate((n) => window.frame(n), f), 'base64')); }
  }));
  await b.close(); srv.close();
  if (process.argv[3] !== 'ymmp') await new Promise((ok, ng) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '60', '-i', path.join(tmp, '%05d.png'), '-i', path.join(OUT, 'sound/zenbu.wav'), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', path.join(OUT, 'mihon.mp4')], { stdio: 'inherit' }).on('exit', (c) => (c ? ng(Error('ffmpeg ' + c)) : ok())));
  fs.rmSync(tmp, { recursive: true });
})().catch((e) => { console.error(e); process.exit(1); });
