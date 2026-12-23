// 見本動画と YMM4 プロジェクト一式を作る共通処理。各作品の build.cjs から呼ぶ (Playwright の Chromium・ffmpeg・python3+numpy が必要)
const { chromium } = require('playwright'), { spawn, execFileSync } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const ROOT = path.join(__dirname, '..'), SAMPLES = 6, WORKERS = 4;
const NAMES = { bgm: 'BGM', slide: 'スライド', calendar: 'カレンダー', click: 'クリック', bank: '銀行', coin: '硬貨', complete: '納税完了', cheer: 'ガッツポーズ' };
const ZIP = "import zipfile,os,sys\nd,o=sys.argv[1:]\nz=zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED,compresslevel=9)\nfor r,_,fs in os.walk(d):\n  for f in sorted(fs): z.write(os.path.join(r,f),os.path.relpath(os.path.join(r,f),os.path.dirname(d)))\nz.close()";
/** 作品フォルダ dir の scene.js・sound.py・readme.txt から、mp4 と zip を同じフォルダに作る。引数「ymmp 出力先」ならプロジェクトだけ */
module.exports = (name, dir) => (async () => {
  const only = process.argv[2] === 'ymmp', OUT = path.join(only ? path.resolve(process.argv[3]) : fs.mkdtempSync(path.join(os.tmpdir(), name + '-')), 'picto_' + name), SCENE = `/${path.basename(dir)}/scene.js`;
  fs.mkdirSync(OUT, { recursive: true }); const tmp = fs.mkdtempSync(path.join(os.tmpdir(), name + '-png-'));
  const sounds = execFileSync('python3', [path.join(dir, 'sound.py'), path.join(OUT, 'sound')]).toString().trim().split('\n').map((l) => l.split(' ')).map(([f, a, n]) => [f, NAMES[f], +a, +n]);
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, path.normalize(q.url)); if (q.url.endsWith('.js') && fs.existsSync(f)) { r.setHeader('content-type', 'text/javascript'); r.end(fs.readFileSync(f)); } else { r.setHeader('content-type', 'text/html'); r.end('<!doctype html>'); } });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok)); const b = await chromium.launch(); let next = 0, END = 1;
  await Promise.all(Array.from({ length: WORKERS }, async (_, w) => {
    const page = await b.newPage(); page.on('pageerror', (e) => { throw e; }); await page.goto(`http://127.0.0.1:${srv.address().port}/`); await page.addScriptTag({ path: path.join(ROOT, '../draw/vendor/paper-core.min.js') });
    END = await page.evaluate(async ([S, SCENE]) => {
      const { def } = await import(SCENE), { paint } = await import('/lib/kit.js'), c = Object.assign(document.createElement('canvas'), { width: 1920, height: 1080 }), x = c.getContext('2d', { willReadFrequently: true }), acc = new Uint16Array(1920 * 1080 * 4);
      window.frame = async (f) => { // ごく軽いモーションブラー
        acc.fill(0); for (let s = 0; s < S; s++) { paint(x, def, (f + s / S * 0.4) / def.FPS); const d = x.getImageData(0, 0, 1920, 1080).data; for (let i = 0; i < d.length; i++) acc[i] += d[i]; }
        const o = x.createImageData(1920, 1080); for (let i = 0; i < acc.length; i++) o.data[i] = Math.round(acc[i] / S); x.setTransform(1, 0, 0, 1, 0, 0); x.putImageData(o, 0, 0);
        const u = new Uint8Array(await (await new Promise((r) => c.toBlob(r, 'image/png'))).arrayBuffer()); let t = ''; for (let i = 0; i < u.length; i += 32768) t += String.fromCharCode(...u.subarray(i, i + 32768)); return btoa(t);
      }; return def.END;
    }, [SAMPLES, SCENE]);
    if (w === 0) { const d = await page.evaluate(async ([s, SCENE]) => (await import('/lib/convert.js')).project((await import(SCENE)).def, s), [sounds, SCENE]); fs.writeFileSync(path.join(OUT, name + '.ymmp'), '\ufeff' + JSON.stringify(d)); const k = d.Timeline.Items.map((i) => i.KeyFrames.Count); console.log('アイテム', k.length, 'レイヤー', d.Timeline.MaxLayer + 1, '中間点 最大', Math.max(...k)); if (only) next = 1e9; }
    while (next < END) { const f = next++; fs.writeFileSync(path.join(tmp, String(f).padStart(5, '0') + '.png'), Buffer.from(await page.evaluate((n) => window.frame(n), f), 'base64')); }
  }));
  await b.close(); srv.close();
  if (!only) await new Promise((ok, ng) => spawn('ffmpeg', ['-y', '-loglevel', 'error', '-framerate', '60', '-i', path.join(tmp, '%05d.png'), '-i', path.join(OUT, 'sound/zenbu.wav'), '-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', 'slow', '-crf', '15', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', path.join(OUT, 'mihon.mp4')], { stdio: 'inherit' }).on('exit', (c) => (c ? ng(Error('ffmpeg ' + c)) : ok())));
  fs.rmSync(tmp, { recursive: true });
  fs.writeFileSync(path.join(OUT, 'readme.txt'), '\ufeff' + fs.readFileSync(path.join(dir, 'readme.txt'), 'utf8').replace(/\n/g, '\r\n'));
  if (!only) { fs.copyFileSync(path.join(OUT, 'mihon.mp4'), path.join(dir, name + '.mp4')); execFileSync('python3', ['-c', ZIP, OUT, path.join(dir, `picto_${name}_ymm4.zip`)]); fs.rmSync(path.dirname(OUT), { recursive: true }); }
})().catch((e) => { console.error(e); process.exit(1); });
