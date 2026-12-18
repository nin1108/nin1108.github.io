// 起動・上部メニュー・書き出しダイアログ・キーボード・ドラッグ＆ドロップ。
import { project, ui, sel, on, emit, commit, undo, redo, canUndo, canRedo, resetHistory, serialize, deserialize, restoreAutosave, frames } from './model.js';
import { h, $, toast, dialog, confirmDialog, download, pickFile, readDataURL, kvGet } from './util.js';
import { initView, requestRender, fitView } from './view.js';
import { initTimeline, play, stop, setFrame, jumpKey, addKey, deleteKey, copyPose, pastePose } from './timeline.js';
import { initPanel, renderPanel, addFromFile, addSample, addFromStudio, addCharacterFrom } from './panel.js';
import { exportAnimation, capabilities } from './exporter.js';

function setMode(m) {
  if (m === 'anim' && !project.characters.length) return toast('先に画像を読み込んでください');
  ui.mode = m;
  if (m === 'setup' && ui.playing) stop();
  emit('mode');
}
function updateChrome() {
  document.body.classList.toggle('mode-setup', ui.mode === 'setup');
  document.querySelectorAll('.modes button').forEach((b) => b.classList.toggle('on', b.dataset.mode === ui.mode));
  $('#empty').hidden = project.characters.length > 0;
  $('#undo').disabled = !canUndo();
  $('#redo').disabled = !canRedo();
  document.title = `${project.name} - ピクトアニメ`;
}

// ---------- メニュー ----------
function showMenu(anchor, items) {
  document.querySelectorAll('.menu-pop').forEach((p) => p.remove());
  const pop = h('div', { class: 'menu-pop' });
  for (const it of items) {
    if (!it) { pop.append(h('hr')); continue; }
    pop.append(h('button', { type: 'button', onclick: () => { pop.remove(); it.run(); } }, h('span', {}, it.label), it.sc ? h('kbd', {}, it.sc) : ''));
  }
  document.body.append(pop);
  const r = anchor.getBoundingClientRect();
  const pr = pop.getBoundingClientRect();
  pop.style.left = Math.max(6, Math.min(innerWidth - pr.width - 6, r.right - pr.width)) + 'px';
  pop.style.top = r.bottom + 4 + 'px';
  setTimeout(() => document.addEventListener('pointerdown', function off(e) { if (!pop.contains(e.target)) { pop.remove(); document.removeEventListener('pointerdown', off); } }), 0);
}
async function newProject() {
  if (project.characters.length && !(await confirmDialog('新規作成', '今の作品を閉じて新しく始めますか？ (保存していない内容は消えます)', '新規作成'))) return;
  project.characters = [];
  Object.assign(project, { name: 'ピクトアニメ', width: 1920, height: 1080, fps: 30, duration: 4, background: '#ffffff' });
  ui.selected = null; ui.frame = 0; ui.mode = 'setup'; ui.selJoint = null;
  resetHistory();
  commit('新規');
  emit('mode');
}
async function saveProject() {
  const name = `${project.name || 'ピクトアニメ'}.picto.json`;
  download(new Blob([serialize()], { type: 'application/json' }), name);
  toast('作品ファイルを保存しました');
}
async function openProject() {
  const f = await pickFile('.json,application/json');
  if (!f) return;
  try {
    await deserialize(await f.text());
    project.name = f.name.replace(/(\.picto)?\.json$/i, '');
    toast('作品を開きました');
  } catch (e) { toast('開けませんでした: ' + e.message, 4000); }
}
async function renameProject() {
  const v = await dialog({ title: '作品の名前', fields: [{ key: 'n', label: '名前', type: 'text', value: project.name }] });
  if (v && v.n.trim()) { project.name = v.n.trim(); commit('作品の名前'); }
}
function help() {
  const body = h('div', { class: 'msg', html: `
    <p><b>1. 画像を読み込む</b> — 人の形のピクトグラム画像を読み込むと、背景を自動で取り除きます。うまく取れないときは「しきい値」を調整します。</p>
    <p><b>2. 関節を決める</b> — 自動で置かれた関節 (○) を、絵の首・肩・ひじ・手・ひざ・足に合わせてドラッグします。体の色分けがパーツの分かれ方です。おかしい所は「パーツを塗る」でなぞって直せます。</p>
    <p><b>3. 動かす</b> — タイムラインで時間を選び、関節をドラッグしてポーズを付けます。キーフレーム (◆) の間は自動でなめらかにつながります。</p>
    <p><b>4. 書き出す</b> — 「書き出し」から MP4・透過 WebM・PNG 連番を選べます。</p>
    <p class="muted">キー操作: Space 再生/停止、← → 1 コマ移動、K キーを追加、Delete キーを削除、Ctrl+Z 取り消し</p>` });
  dialog({ title: '使い方', body, cancelLabel: null, okLabel: '閉じる' });
}

async function exportDialog() {
  if (!project.characters.length) return toast('キャラクターがありません');
  if (ui.playing) stop();
  const caps = await capabilities(project.width, project.height);
  const disabled = [];
  if (!caps.mp4) disabled.push('mp4');
  if (!caps.webm) disabled.push('webm');
  if (!caps.webmAlpha) disabled.push('webm-alpha');
  const first = caps.mp4 ? 'mp4' : caps.webm ? 'webm' : 'png';
  const note = h('p', { class: 'note' });
  const v = await dialog({
    title: '書き出し',
    fields: [
      { key: 'format', label: '形式', type: 'select', value: first, disabled, options: [
        ['mp4', `MP4 動画${caps.mp4 ? '' : ' (この端末では使えません)'}`],
        ['webm', `WebM 動画${caps.webm ? '' : ' (使えません)'}`],
        ['webm-alpha', `WebM 動画・背景透過${caps.webmAlpha ? '' : ' (使えません)'}`],
        ['png', 'PNG 連番 (ZIP・背景透過可)'],
      ] },
      { key: 'scale', label: '大きさ', type: 'select', value: '1', options: [['0.5', `半分 (${Math.round(project.width / 2)}×${Math.round(project.height / 2)})`], ['1', `そのまま (${project.width}×${project.height})`]] },
    ],
    body: note,
    okLabel: '書き出す',
    onInput: (val) => {
      note.textContent = {
        mp4: `${frames()} コマ (${project.duration} 秒・${project.fps}fps)。背景は「作品の設定」の色になります${project.background === 'transparent' ? ' (透明のときは白)' : ''}。`,
        webm: 'Chrome・Edge などで再生できる動画です。',
        'webm-alpha': '背景が透明な動画です。動画編集ソフトで別の映像の上に重ねられます (対応ソフトのみ)。',
        png: '1 コマずつの PNG 画像を ZIP にまとめます。背景を透明にしたいときは「作品の設定」で背景を「透明」にしてください。',
      }[val.format];
    },
  });
  if (!v) return;
  const ctrl = new AbortController();
  const bar = h('div', {});
  const label = h('p', { class: 'msg' }, '書き出し中… 0%');
  const back = h('div', { class: 'modal-back' }, h('div', { class: 'modal' }, h('h2', {}, '書き出し中'), label, h('div', { class: 'progress' }, bar),
    h('div', { class: 'modal-buttons' }, h('button', { type: 'button', class: 'btn', onclick: () => ctrl.abort() }, '中止'))));
  document.body.append(back);
  try {
    await exportAnimation({
      format: v.format, scale: +v.scale, background: project.background, signal: ctrl.signal,
      onProgress: (p) => { bar.style.width = `${Math.round(p * 100)}%`; label.textContent = `書き出し中… ${Math.round(p * 100)}%`; },
    });
    toast('書き出しました');
  } catch (e) {
    if (e.name === 'AbortError') toast('書き出しを中止しました');
    else { console.error(e); toast('書き出しに失敗しました: ' + e.message, 5000); }
  } finally {
    back.remove();
  }
}

// ---------- キーボード ----------
function initKeys() {
  document.addEventListener('keydown', (e) => {
    const t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA' || t.tagName === 'SELECT')) return;
    if (document.querySelector('.modal-back')) return;
    const mod = e.ctrlKey || e.metaKey;
    const k = e.code;
    if (mod && k === 'KeyZ') { e.preventDefault(); if (e.shiftKey) redo(); else undo(); return; }
    if (mod && k === 'KeyY') { e.preventDefault(); redo(); return; }
    if (mod && k === 'KeyS') { e.preventDefault(); saveProject(); return; }
    if (mod && k === 'KeyO') { e.preventDefault(); openProject(); return; }
    if (mod && k === 'KeyE') { e.preventDefault(); exportDialog(); return; }
    if (ui.mode !== 'anim') return;
    if (mod && k === 'KeyC') { e.preventDefault(); copyPose(); return; }
    if (mod && k === 'KeyV') { e.preventDefault(); pastePose(); return; }
    if (mod) return;
    if (k === 'Space') { e.preventDefault(); play(); return; }
    if (k === 'ArrowRight') { e.preventDefault(); if (ui.playing) stop(); setFrame(Math.round(ui.frame) + (e.shiftKey ? project.fps : 1)); return; }
    if (k === 'ArrowLeft') { e.preventDefault(); if (ui.playing) stop(); setFrame(Math.round(ui.frame) - (e.shiftKey ? project.fps : 1)); return; }
    if (k === 'Home') { setFrame(0); return; }
    if (k === 'End') { setFrame(frames() - 1); return; }
    if (k === 'Comma') { jumpKey(-1); return; }
    if (k === 'Period') { jumpKey(1); return; }
    if (k === 'KeyK') { addKey(); return; }
    if (k === 'Delete' || k === 'Backspace') { e.preventDefault(); deleteKey(); return; }
  });
}

// ---------- ドラッグ＆ドロップ・貼り付け ----------
function initDrop() {
  const stage = $('#stage');
  stage.addEventListener('dragover', (e) => { e.preventDefault(); stage.classList.add('drop'); });
  stage.addEventListener('dragleave', () => stage.classList.remove('drop'));
  stage.addEventListener('drop', async (e) => {
    e.preventDefault();
    stage.classList.remove('drop');
    const f = [...e.dataTransfer.files][0];
    if (!f) return;
    if (/\.json$/i.test(f.name)) { try { await deserialize(await f.text()); } catch (err) { toast('開けませんでした: ' + err.message); } return; }
    if (f.type.startsWith('image/')) addCharacterFrom(await readDataURL(f), f.name.replace(/\.[^.]+$/, ''));
  });
  document.addEventListener('paste', async (e) => {
    const t = e.target;
    if (t && (t.tagName === 'INPUT' || t.tagName === 'TEXTAREA')) return;
    const f = [...(e.clipboardData ? e.clipboardData.files : [])].find((x) => x.type.startsWith('image/'));
    if (f) { e.preventDefault(); addCharacterFrom(await readDataURL(f), '貼り付けた画像'); }
  });
}

async function main() {
  initView($('#stage'));
  initTimeline($('#timeline'));
  initPanel();
  initKeys();
  initDrop();
  document.querySelectorAll('.modes button').forEach((b) => b.addEventListener('click', () => setMode(b.dataset.mode)));
  $('#undo').addEventListener('click', undo);
  $('#redo').addEventListener('click', redo);
  $('#exportBtn').addEventListener('click', exportDialog);
  $('#panelBtn').addEventListener('click', () => { document.body.classList.toggle('no-panel'); });
  $('#fileBtn').addEventListener('click', (e) => showMenu(e.currentTarget, [
    { label: '新規作成', run: newProject },
    { label: '作品を開く…', sc: 'Ctrl+O', run: openProject },
    { label: '作品を保存', sc: 'Ctrl+S', run: saveProject },
    { label: '作品の名前…', run: renameProject },
    null,
    { label: '画像からキャラクターを追加…', run: addFromFile },
    { label: 'サンプルを追加', run: addSample },
    { label: 'ベクタースタジオの絵を使う', run: addFromStudio },
    null,
    { label: '書き出し…', sc: 'Ctrl+E', run: exportDialog },
    { label: '表示を画面に合わせる', run: fitView },
    { label: '使い方', run: help },
  ]));
  $('#emptyOpen').addEventListener('click', addFromFile);
  $('#emptySample').addEventListener('click', addSample);
  $('#emptyStudio').addEventListener('click', addFromStudio);
  on('mode', updateChrome);
  on('change', updateChrome);
  on('history', updateChrome);
  on('notice', (m) => toast(m));
  on('stop', stop);

  const handoff = await kvGet('vector-studio', 'handoff').catch(() => null);
  const fromStudio = new URLSearchParams(location.search).has('from');
  const restored = await restoreAutosave();
  if (!restored) resetHistory();
  if (handoff) {
    $('#emptyStudio').hidden = false;
    if (fromStudio) { history.replaceState(null, '', location.pathname); await addFromStudio(); }
  }
  updateChrome();
  emit('mode');
  renderPanel();
  requestRender();
  window.__pa = { project, ui, sel };
}
main();
