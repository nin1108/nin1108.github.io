// 書き出し: MP4 (H.264) / WebM (VP9・透過) / PNG 連番 (ZIP)。動画は WebCodecs + mediabunny。
import { project, frames, poseAt } from './model.js';
import { drawCharacter } from './view.js';
import { download } from './util.js';

let mb = null;
async function mediabunny() {
  if (!mb) mb = await import('../../vendor/mediabunny.min.mjs');
  return mb;
}
export async function capabilities(width, height) {
  const out = { mp4: false, webm: false, webmAlpha: false };
  if (typeof VideoEncoder === 'undefined') return out;
  try {
    const m = await mediabunny();
    out.mp4 = await m.canEncodeVideo('avc', { width, height, frameRate: project.fps });
    out.webm = await m.canEncodeVideo('vp9', { width, height, frameRate: project.fps });
    out.webmAlpha = out.webm && await m.canEncodeVideo('vp9', { width, height, frameRate: project.fps, alpha: 'keep' });
  } catch (e) { console.warn(e); }
  return out;
}

export function renderFrame(c2d, f, scale, background) {
  const W = c2d.canvas.width, H = c2d.canvas.height;
  c2d.setTransform(1, 0, 0, 1, 0, 0);
  c2d.clearRect(0, 0, W, H);
  if (background && background !== 'transparent') { c2d.fillStyle = background; c2d.fillRect(0, 0, W, H); }
  const base = [scale, 0, 0, scale, 0, 0];
  for (const ch of project.characters) if (ch.visible) drawCharacter(c2d, ch, poseAt(ch, f), base);
}

const even = (v) => Math.max(2, Math.round(v / 2) * 2);

/** format: 'mp4' | 'webm' | 'webm-alpha' | 'png' */
export async function exportAnimation({ format, scale = 1, background, onProgress, signal }) {
  const W = even(project.width * scale), H = even(project.height * scale);
  const s = W / project.width;
  const canvas = document.createElement('canvas');
  canvas.width = W; canvas.height = H;
  const c2d = canvas.getContext('2d', { alpha: true });
  const n = frames();
  const name = project.name || 'ピクトアニメ';
  if (format === 'png') {
    const files = [];
    for (let f = 0; f < n; f++) {
      if (signal && signal.aborted) throw new DOMException('中止しました', 'AbortError');
      renderFrame(c2d, f, s, background);
      const blob = await new Promise((r) => canvas.toBlob(r, 'image/png'));
      files.push({ name: `${name}_${String(f + 1).padStart(4, '0')}.png`, data: new Uint8Array(await blob.arrayBuffer()) });
      onProgress && onProgress((f + 1) / n);
    }
    download(new Blob([zip(files)], { type: 'application/zip' }), `${name}_png.zip`);
    return;
  }
  const m = await mediabunny();
  const alpha = format === 'webm-alpha';
  const isMp4 = format === 'mp4';
  const output = new m.Output({
    format: isMp4 ? new m.Mp4OutputFormat({ fastStart: 'in-memory' }) : new m.WebMOutputFormat(),
    target: new m.BufferTarget(),
  });
  const source = new m.CanvasSource(canvas, {
    codec: isMp4 ? 'avc' : 'vp9',
    bitrate: m.QUALITY_HIGH,
    ...(alpha ? { alpha: 'keep' } : {}),
  });
  output.addVideoTrack(source, { frameRate: project.fps });
  await output.start();
  try {
    for (let f = 0; f < n; f++) {
      if (signal && signal.aborted) throw new DOMException('中止しました', 'AbortError');
      renderFrame(c2d, f, s, alpha ? 'transparent' : (background === 'transparent' ? '#ffffff' : background));
      await source.add(f / project.fps, 1 / project.fps);
      onProgress && onProgress((f + 1) / n);
    }
    await output.finalize();
  } catch (e) {
    try { await output.cancel(); } catch { /* noop */ }
    throw e;
  }
  const buf = output.target.buffer;
  download(new Blob([buf], { type: isMp4 ? 'video/mp4' : 'video/webm' }), `${name}${alpha ? '_透過' : ''}.${isMp4 ? 'mp4' : 'webm'}`);
}

// ---------- ZIP (無圧縮) ----------
const CRC = (() => {
  const t = new Uint32Array(256);
  for (let n = 0; n < 256; n++) { let c = n; for (let k = 0; k < 8; k++) c = c & 1 ? 0xedb88320 ^ (c >>> 1) : c >>> 1; t[n] = c >>> 0; }
  return t;
})();
function crc32(d) { let c = 0xffffffff; for (let i = 0; i < d.length; i++) c = CRC[(c ^ d[i]) & 255] ^ (c >>> 8); return (c ^ 0xffffffff) >>> 0; }
export function zip(files) {
  const enc = new TextEncoder();
  const parts = [];
  const central = [];
  let offset = 0;
  for (const f of files) {
    const nameB = enc.encode(f.name);
    const crc = crc32(f.data);
    const lh = new DataView(new ArrayBuffer(30));
    lh.setUint32(0, 0x04034b50, true); lh.setUint16(4, 20, true); lh.setUint16(6, 0x0800, true); lh.setUint16(8, 0, true);
    lh.setUint32(14, crc, true); lh.setUint32(18, f.data.length, true); lh.setUint32(22, f.data.length, true); lh.setUint16(26, nameB.length, true);
    parts.push(new Uint8Array(lh.buffer), nameB, f.data);
    const ch = new DataView(new ArrayBuffer(46));
    ch.setUint32(0, 0x02014b50, true); ch.setUint16(4, 20, true); ch.setUint16(6, 20, true); ch.setUint16(8, 0x0800, true);
    ch.setUint32(16, crc, true); ch.setUint32(20, f.data.length, true); ch.setUint32(24, f.data.length, true); ch.setUint16(28, nameB.length, true);
    ch.setUint32(42, offset, true);
    central.push(new Uint8Array(ch.buffer), nameB);
    offset += 30 + nameB.length + f.data.length;
  }
  const cSize = central.reduce((a, b) => a + b.length, 0);
  const end = new DataView(new ArrayBuffer(22));
  end.setUint32(0, 0x06054b50, true); end.setUint16(8, files.length, true); end.setUint16(10, files.length, true);
  end.setUint32(12, cSize, true); end.setUint32(16, offset, true);
  return new Blob([...parts, ...central, new Uint8Array(end.buffer)]);
}
