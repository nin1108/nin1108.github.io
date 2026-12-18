// 起動処理。
import { paper, state, on, resetHistory, newLayer, requestRender, emit, toast } from './core.js';
import { initRender, fitArtboard } from './render.js';
import { initInput } from './input.js';
import { initUI } from './ui.js';
import { initPanels } from './panels.js';
import { setTool } from './tools.js';
import * as io from './io.js';

async function main() {
  if (!window.paper) {
    document.body.textContent = '描画エンジンを読み込めませんでした。ページを再読み込みしてください。';
    return;
  }
  // 同梱フォント (網走明朝)
  try {
    const f = new FontFace('Abashiri Mincho', 'url(../editor/fonts/AbashiriMincho.woff2)');
    document.fonts.add(f);
    f.load().then(() => paper.view && paper.view.update(true)).catch(() => {});
  } catch { /* noop */ }

  const stage = document.getElementById('stage');
  initRender(stage);
  initInput(document.getElementById('ov'));
  initUI();
  initPanels();
  io.initDropAndPaste(stage);

  const restored = await io.restoreAutosave();
  if (!restored) {
    newLayer('レイヤー 1');
    resetHistory();
    fitArtboard();
  }
  on('doc', io.scheduleAutosave);
  on('artboard', requestRender);
  document.fonts && document.fonts.addEventListener && document.fonts.addEventListener('loadingdone', () => paper.view.update(true));
  setTool('select');
  emit('doc');
  emit('selection');
  emit('view');
  requestRender();
  if (restored) toast('前回の作業を復元しました');
  window.__vs = { paper, state }; // デバッグ用
}
main();
