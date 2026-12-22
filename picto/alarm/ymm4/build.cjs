// YMM4 プロジェクト一式を作る: node build.cjs 出力フォルダ   (Playwright の Chromium と python3+numpy が必要)
const { chromium } = require('playwright'), { execFileSync } = require('child_process');
const http = require('http'), fs = require('fs'), path = require('path'), os = require('os');
const OUT = path.resolve(process.argv[2] || 'picto_alarm'), ROOT = path.join(__dirname, '..');
const NAMES = { sleep: '寝息と秒針', alarm: 'アラーム', jump: '飛び起きる', land: '着地', slap: '叩く', flip: '宙返り', morning: '朝' };
(async () => {
  for (const d of ['parts', 'sound']) fs.mkdirSync(path.join(OUT, d), { recursive: true });
  const tmp = path.join(fs.mkdtempSync(path.join(os.tmpdir(), 'ymm4-')), 'mix.wav');
  const sounds = execFileSync('python3', [path.join(ROOT, 'sound.py'), tmp, path.join(OUT, 'sound')]).toString().trim().split('\n').map((l) => l.split(' ')).map(([f, a, n]) => [f, NAMES[f], +a, +n]);
  fs.rmSync(path.dirname(tmp), { recursive: true });
  const srv = http.createServer((q, r) => { const f = path.join(ROOT, '..', path.normalize(q.url)); if (q.url.endsWith('.js') && fs.existsSync(f)) { r.setHeader('content-type', 'text/javascript'); r.end(fs.readFileSync(f)); } else { r.setHeader('content-type', 'text/html'); r.end('<!doctype html>'); } });
  await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
  const b = await chromium.launch(), page = await b.newPage(); page.on('pageerror', (e) => { throw e; });
  await page.goto(`http://127.0.0.1:${srv.address().port}/`);
  await page.addScriptTag({ path: path.join(ROOT, '../../draw/vendor/paper-core.min.js') });
  const res = await page.evaluate(async (sounds) => {
    const c = await import('/lib/convert.js'), l = await import('/alarm/ymm4/layers.js'), s = await import('/alarm/scene.js');
    return { main: c.project({ ...l, FPS: s.FPS, name: 'alarm', dir: 'C:\\picto_alarm\\' }, sounds), png: ['vignette'].map((n) => [n, l.renderImage(n).toDataURL('image/png').split(',')[1]]) };
  }, sounds);
  await b.close(); srv.close();
  for (const [n, d] of res.png) fs.writeFileSync(path.join(OUT, 'parts', n + '.png'), Buffer.from(d, 'base64'));
  for (const [f, d] of [['alarm', res.main]]) {
    fs.writeFileSync(path.join(OUT, f + '.ymmp'), '\ufeff' + JSON.stringify(d));
    const k = d.Timeline.Items.map((i) => i.KeyFrames.Count);
    console.log(f, 'アイテム', k.length, 'レイヤー', d.Timeline.MaxLayer + 1, '中間点 最大', Math.max(...k), '平均', (k.reduce((a, c) => a + c) / k.length).toFixed(1));
  }
})().catch((e) => { console.error(e); process.exit(1); });
