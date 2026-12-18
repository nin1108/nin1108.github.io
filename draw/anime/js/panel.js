// 右側のパネル。設定モード (画像と関節) とアニメーションモードで中身が変わる。
import {
  project, ui, sel, on, emit, commit, createCharacter, applyRig, prepare, resegment, byId, rootOf, childrenOf,
  editableKey, poseAt, keyAt, frames, defaultPose, clonePose,
} from './model.js';
import { h, $, toast, dialog, confirmDialog, pickFile, readDataURL, kvGet, kvDel } from './util.js';
import { partColor, samplePictogram } from './imageproc.js';
import { zOrderOf, requestRender, fitView } from './view.js';
import { setFrame } from './timeline.js';

let pending = false;
export function renderPanel() {
  if (pending) return;
  pending = true;
  requestAnimationFrame(() => {
    pending = false;
    const root = $('#panel');
    const a = document.activeElement;
    if (a && root.contains(a) && (a.tagName === 'INPUT' || a.tagName === 'SELECT') && a.type !== 'range' && a.type !== 'checkbox') {
      a.addEventListener('blur', () => renderPanel(), { once: true });
      return;
    }
    const scroll = root.scrollTop;
    root.innerHTML = '';
    root.append(charactersSection());
    const ch = sel();
    if (ch) {
      if (ui.mode === 'setup') root.append(...setupSections(ch));
      else root.append(...animSections(ch));
    }
    if (ui.mode === 'anim') root.append(projectSection());
    root.scrollTop = scroll;
  });
}

const sec = (title, ...kids) => h('section', { class: 'psec' }, h('h3', {}, title), ...kids);
const row = (...kids) => h('div', { class: 'prow' }, ...kids);
const btn = (label, onclick, extra = {}) => h('button', { type: 'button', class: 'btn small', onclick, ...extra }, label);
function num(label, value, onchange, { step = 1, min, max, unit = '', width = 64 } = {}) {
  const inp = h('input', { type: 'number', value: +(+value).toFixed(2), step, min, max, inputmode: 'decimal', style: { width: width + 'px' } });
  inp.addEventListener('change', () => { const v = parseFloat(inp.value); if (isFinite(v)) onchange(v); });
  inp.addEventListener('keydown', (e) => { e.stopPropagation(); if (e.key === 'Enter') inp.blur(); });
  return h('label', { class: 'pfield' }, h('span', {}, label), inp, unit ? h('em', {}, unit) : '');
}
function seg(options, value, onchange) {
  const w = h('div', { class: 'seg' });
  for (const [v, l, title] of options) w.append(h('button', { type: 'button', class: v === value ? 'on' : '', title: title || '', onclick: () => onchange(v) }, l));
  return w;
}

// ---------- キャラクター ----------
export async function addCharacterFrom(source, name) {
  const busy = $('#busy');
  busy.hidden = false;
  await new Promise((r) => setTimeout(r, 30));
  try {
    const ch = await createCharacter(source, { name });
    const many = project.characters.length;
    if (many) {
      // 2 人目以降は少しずらして置く
      ch.basePose.x += Math.min(project.width * 0.25, 120 * many) * (many % 2 ? 1 : -1);
    }
    project.characters.push(ch);
    ui.selected = ch.id;
    ui.selJoint = null;
    ui.mode = 'setup';
    commit('キャラクターを追加');
    emit('mode');
    toast(ch.joints.length ? '関節を自動で置きました。ずれていたらドラッグで直してください' : '関節を置いてください', 4000);
  } catch (e) {
    console.error(e);
    toast('画像を読み込めませんでした: ' + e.message, 4000);
  } finally {
    busy.hidden = true;
  }
}
export async function addFromFile() {
  const f = await pickFile('image/png,image/jpeg,image/webp,image/gif,image/svg+xml');
  if (!f) return;
  addCharacterFrom(await readDataURL(f), f.name.replace(/\.[^.]+$/, ''));
}
export function addSample() { addCharacterFrom(samplePictogram(), 'サンプル'); }
export async function addFromStudio() {
  const url = await kvGet('vector-studio', 'handoff').catch(() => null);
  if (!url) return toast('ベクタースタジオから送られた絵がありません');
  await kvDel('vector-studio', 'handoff');
  addCharacterFrom(url, 'ベクタースタジオの絵');
}

function charactersSection() {
  const list = h('div', { class: 'char-list' });
  project.characters.forEach((c, i) => {
    const thumb = h('canvas', { class: 'char-thumb', width: 40, height: 40 });
    const t = thumb.getContext('2d');
    const s = Math.min(40 / c.src.width, 40 / c.src.height);
    if (c.proc) {
      const tmp = c.procCanvas || (() => { const x = document.createElement('canvas'); x.width = c.proc.w; x.height = c.proc.h; x.getContext('2d').putImageData(c.proc.rgba, 0, 0); return x; })();
      t.drawImage(tmp, (40 - c.src.width * s) / 2, (40 - c.src.height * s) / 2, c.src.width * s, c.src.height * s);
    }
    const r = h('div', { class: 'char-row' + (c.id === ui.selected ? ' on' : '') },
      thumb,
      h('span', { class: 'char-name' }, c.name),
      h('button', { class: 'ibtn', title: c.visible ? '隠す' : '表示', onclick: (e) => { e.stopPropagation(); c.visible = !c.visible; commit('表示'); } }, c.visible ? '👁' : '—'),
      h('button', { class: 'ibtn', title: '前面へ', disabled: i === project.characters.length - 1, onclick: (e) => { e.stopPropagation(); project.characters.splice(i, 1); project.characters.splice(i + 1, 0, c); commit('重ね順'); } }, '↑'),
      h('button', { class: 'ibtn', title: '背面へ', disabled: i === 0, onclick: (e) => { e.stopPropagation(); project.characters.splice(i, 1); project.characters.splice(i - 1, 0, c); commit('重ね順'); } }, '↓'),
    );
    r.addEventListener('click', () => { ui.selected = c.id; ui.selJoint = null; emit('select'); emit('mode'); });
    r.addEventListener('dblclick', () => rename(c));
    list.prepend(r);
  });
  const ch = sel();
  return sec('キャラクター',
    project.characters.length ? list : h('p', { class: 'muted' }, 'まだありません。画像を読み込んでください。'),
    row(btn('＋ 画像から追加', addFromFile), btn('サンプル', addSample)),
    ch ? row(
      btn('名前', () => rename(ch)),
      btn('複製', () => duplicate(ch), { title: '同じ絵と関節で、別の動きを付けられるキャラクターを作ります' }),
      btn('削除', async () => {
        if (!(await confirmDialog('キャラクターを削除', `「${ch.name}」を削除しますか？`, '削除'))) return;
        project.characters = project.characters.filter((x) => x !== ch);
        ui.selected = project.characters.length ? project.characters[project.characters.length - 1].id : null;
        commit('キャラクターを削除');
        emit('mode');
      }),
    ) : '',
  );
}
async function rename(c) {
  const v = await dialog({ title: '名前を変更', fields: [{ key: 'n', label: '名前', type: 'text', value: c.name }] });
  if (v && v.n.trim()) { c.name = v.n.trim(); commit('名前'); }
}
function duplicate(ch) {
  const c = {
    ...ch, id: `c${Date.now().toString(36)}d`, name: ch.name + ' のコピー',
    joints: ch.joints.map((j) => ({ ...j })), zOrder: [...ch.zOrder],
    keys: ch.keys.map((k) => ({ ...k, pose: clonePose(k.pose) })), basePose: clonePose(ch.basePose),
  };
  const dx = project.width * 0.15;
  c.basePose.x += dx;
  for (const k of c.keys) k.pose.x += dx;
  project.characters.push(c);
  ui.selected = c.id;
  commit('複製');
}

// ---------- 設定モード ----------
function setupSections(ch) {
  const out = [];
  let thTimer = 0;
  const th = h('input', { type: 'range', min: 5, max: 250, value: ch.threshold, class: 'wide' });
  th.addEventListener('input', () => {
    clearTimeout(thTimer);
    thTimer = setTimeout(() => { ch.threshold = +th.value; prepare(ch); requestRender(); }, 120);
  });
  th.addEventListener('change', () => { ch.threshold = +th.value; prepare(ch); commit('背景の除去'); });
  out.push(sec('1. 背景を取り除く',
    row(h('label', { class: 'pfield' }, h('span', {}, '方法'), h('select', { onchange: (e) => { ch.bgMode = e.target.value; prepare(ch); commit('背景の除去'); } },
      ...[['auto', '自動'], ['color', '背景色をすべて透明に'], ['outside', '外側の背景だけ透明に'], ['alpha', '画像の透明部分を使う']].map(([v, l]) => h('option', { value: v, selected: ch.bgMode === v }, l))))),
    ch.bgMode !== 'alpha' ? h('label', { class: 'pfield col' }, h('span', {}, `しきい値 (大きいほど背景に近い色も消す): ${ch.threshold}`), th) : '',
  ));
  const tools = seg([['move', '関節を動かす'], ['add', '関節を追加', '選んだ関節の子として、タップした位置に追加'], ['brush', 'パーツを塗る', 'パーツの分け方を手で直す']], ui.tool, (v) => { ui.tool = v; renderPanel(); requestRender(); });
  const rigSec = sec('2. 関節を決める',
    row(btn('自動で推定', () => { const used = applyRig(ch, 'auto'); commit('関節を推定'); toast(used === 'auto' ? '形から関節を推定しました' : 'うまく推定できなかったので人型の型を当てはめました。ドラッグで合わせてください', 4000); }),
      btn('人型の型', () => { applyRig(ch, 'template'); commit('人型の型'); }),
      btn('1 本の棒', () => {
        const w = ch.src.width, hh = ch.src.height;
        ch.joints = [{ id: 1, name: '根元', parent: null, x: w / 2, y: hh * 0.9 }, { id: 2, name: '先端', parent: 1, x: w / 2, y: hh * 0.1 }];
        ch.nextId = 3; ch.zOrder = [2]; ch.overrides = null;
        for (const k of ch.keys) k.pose.a = {};
        resegment(ch); commit('関節をリセット');
      }, { title: '人以外の物 (旗・道具など) 用。関節を追加して使います' })),
    tools,
    ui.tool === 'brush' ? brushOptions(ch) : h('p', { class: 'hint' }, ui.tool === 'add'
      ? '関節を選んでから画面をタップすると、その先に新しい関節が付きます。'
      : '○ をドラッグして、関節を絵の関節 (首・ひじ・ひざなど) に合わせます。□ は全体の中心 (骨盤) です。'),
    row(h('label', { class: 'pcheck' }, h('input', { type: 'checkbox', checked: ui.showParts, onchange: (e) => { ui.showParts = e.target.checked; requestRender(); } }), 'パーツを色分け表示'),
      h('label', { class: 'pcheck', title: '関節の部分に丸い継ぎ目を足し、曲げてもすき間が出ないようにします' }, h('input', { type: 'checkbox', checked: ch.roundJoints, onchange: (e) => { ch.roundJoints = e.target.checked; resegment(ch); commit('関節を丸く'); } }), '関節を丸くつなぐ')),
  );
  out.push(rigSec);
  const j = byId(ch, ui.selJoint);
  if (j) out.push(jointSection(ch, j));
  out.push(orderSection(ch));
  out.push(h('div', { class: 'next' }, h('button', { type: 'button', class: 'btn primary big', onclick: () => { ui.mode = 'anim'; ui.tool = 'move'; emit('mode'); } }, '3. 動かしてみる →')));
  return out;
}
function brushOptions(ch) {
  const size = h('input', { type: 'range', min: 2, max: 80, value: ui.brushSize, class: 'wide', oninput: (e) => { ui.brushSize = +e.target.value; } });
  const j = byId(ch, ui.selJoint);
  return h('div', {},
    seg([['part', '選んだパーツ'], ['erase', '消す'], ['auto', '自動に戻す']], ui.brush, (v) => { ui.brush = v; renderPanel(); }),
    h('p', { class: 'hint' }, ui.brush === 'part'
      ? (j && j.parent != null ? h('span', {}, '塗る先: ', h('b', { style: { color: partColor(j.id) } }, `■ ${j.name}`), ' (関節をタップで切り替え)') : '塗る先のパーツを選ぶには、その先端の関節を「関節を動かす」で選んでください')
      : ui.brush === 'erase' ? 'なぞった部分を絵から取り除きます。' : 'なぞった部分を自動の分け方に戻します。'),
    h('label', { class: 'pfield col' }, h('span', {}, 'ブラシの大きさ'), size),
    row(btn('手で塗った部分をすべて元に戻す', () => { ch.overrides = null; resegment(ch); commit('塗り分けをリセット'); })),
  );
}
function jointSection(ch, j) {
  const isRoot = j.parent == null;
  const parentSel = h('select', { disabled: isRoot, onchange: (e) => {
    const pid = +e.target.value;
    // 自分の子孫は親にできない
    let p = byId(ch, pid);
    while (p) { if (p.id === j.id) return toast('子孫の関節は親にできません'); p = byId(ch, p.parent); }
    j.parent = pid; resegment(ch); commit('親を変更');
  } });
  for (const o of ch.joints) if (o !== j) parentSel.append(h('option', { value: o.id, selected: o.id === j.parent }, o.name));
  const nameIn = h('input', { type: 'text', value: j.name, onchange: (e) => { j.name = e.target.value.trim() || j.name; commit('関節の名前'); } });
  nameIn.addEventListener('keydown', (e) => e.stopPropagation());
  return sec('選んだ関節',
    row(h('label', { class: 'pfield' }, h('span', {}, '名前'), nameIn)),
    !isRoot ? row(h('label', { class: 'pfield' }, h('span', {}, 'つながる先'), parentSel)) : h('p', { class: 'hint' }, 'この関節が全体の中心です。アニメーションでは、ここをドラッグするとキャラクター全体が動きます。'),
    row(btn('この関節を削除', () => deleteJoint(ch, j)), !isRoot ? btn('中心にする', () => makeRoot(ch, j), { title: 'この関節を全体の中心 (回転・移動の基準) にします' }) : ''),
  );
}
function deleteJoint(ch, j) {
  if (j.parent == null) {
    const kids = childrenOf(ch, j.id);
    if (kids.length > 1) return toast('子の関節が 2 つ以上ある中心は削除できません');
    if (kids.length === 1) kids[0].parent = null;
  } else for (const c of childrenOf(ch, j.id)) c.parent = j.parent;
  ch.joints = ch.joints.filter((x) => x !== j);
  ch.zOrder = ch.zOrder.filter((id) => id !== j.id);
  if (ch.overrides) for (let i = 0; i < ch.overrides.length; i++) if (ch.overrides[i] === j.id) ch.overrides[i] = -1;
  for (const k of ch.keys) delete k.pose.a[j.id];
  ui.selJoint = null;
  resegment(ch);
  commit('関節を削除');
}
function makeRoot(ch, j) {
  // 根元から j までの親子関係を反転する
  const path = [];
  for (let p = j; p; p = byId(ch, p.parent)) path.push(p);
  for (let i = path.length - 1; i > 0; i--) path[i].parent = path[i - 1].id;
  j.parent = null;
  ch.zOrder = ch.joints.filter((x) => x.parent != null).map((x) => x.id);
  for (const k of ch.keys) k.pose.a = {};
  ch.basePose = defaultPose(ch);
  resegment(ch);
  commit('中心を変更');
}
function orderSection(ch) {
  const order = zOrderOf(ch);
  const list = h('div', { class: 'order-list' });
  [...order].reverse().forEach((id) => {
    const j = byId(ch, id);
    const idx = order.indexOf(id);
    const move = (d) => {
      const o = zOrderOf(ch);
      const i = o.indexOf(id);
      const t = i + d;
      if (t < 0 || t >= o.length) return;
      [o[i], o[t]] = [o[t], o[i]];
      ch.zOrder = o;
      commit('パーツの重なり順');
    };
    list.append(h('div', { class: 'order-row' + (ui.selJoint === id ? ' on' : ''), onclick: () => { ui.selJoint = id; emit('select'); } },
      h('span', { class: 'swatch', style: { background: partColor(id) } }),
      h('span', { class: 'grow' }, partName(ch, j)),
      h('button', { class: 'ibtn', title: '手前へ', disabled: idx === order.length - 1, onclick: (e) => { e.stopPropagation(); move(1); } }, '↑'),
      h('button', { class: 'ibtn', title: '奥へ', disabled: idx === 0, onclick: (e) => { e.stopPropagation(); move(-1); } }, '↓')));
  });
  return sec('パーツの重なり順 (上ほど手前)', list);
}
function partName(ch, j) {
  if (!j) return '';
  const p = byId(ch, j.parent);
  return p ? `${p.name} → ${j.name}` : j.name;
}

// ---------- アニメーションモード ----------
function animSections(ch) {
  const f = Math.round(ui.frame);
  const pose = poseAt(ch, f);
  const edit = (fn, label) => { const k = editableKey(ch, f); ui.selKey = f; fn(k.pose); commit(label); };
  const out = [];
  out.push(sec(`${ch.name} の位置と向き`,
    h('p', { class: 'hint' }, keyAt(ch, f) ? '◆ このフレームはキーフレームです' : '値を変えると、このフレームにキーフレームが作られます'),
    row(num('X', pose.x, (v) => edit((p) => { p.x = v; }, '位置')), num('Y', pose.y, (v) => edit((p) => { p.y = v; }, '位置'))),
    row(num('角度', pose.rot, (v) => edit((p) => { p.rot = v; }, '角度'), { unit: '°' }),
      num('大きさ', pose.scale * 100 / defaultPose(ch).scale, (v) => edit((p) => { p.scale = Math.max(0.01, v / 100 * defaultPose(ch).scale); }, '大きさ'), { unit: '%', min: 1 })),
    row(h('label', { class: 'pcheck' }, h('input', { type: 'checkbox', checked: !!pose.flip, onchange: (e) => edit((p) => { p.flip = e.target.checked; }, '左右反転') }), '左右反転'),
      btn('ポーズをリセット', () => edit((p) => { p.a = {}; }, 'ポーズをリセット'), { title: '関節の曲がりを最初の形に戻します' })),
  ));
  const j = byId(ch, ui.selJoint);
  if (j && j.parent != null) {
    out.push(sec(`関節: ${j.name}`,
      row(num('曲げる角度', pose.a[j.id] || 0, (v) => edit((p) => { p.a[j.id] = v; }, '関節の角度'), { unit: '°' }),
        btn('0° に戻す', () => edit((p) => { p.a[j.id] = 0; }, '関節の角度')))));
  }
  out.push(sec('使い方',
    h('ul', { class: 'tips' },
      h('li', {}, '○ 関節をドラッグ → 手足を曲げる (IK オンなら手先・足先を引っぱるとひじ・ひざも曲がる)'),
      h('li', {}, '□ 中心や体をドラッグ → キャラクターを移動。↻ をドラッグ → 全体を回転'),
      h('li', {}, 'タイムラインで時間を選んでポーズを付けると ◆ キーフレームが自動で作られ、その間がなめらかにつながります'),
      h('li', {}, '赤い影 = 前のキー、青い影 = 次のキー'),
    )));
  return out;
}

const SIZES = [['1920x1080', '横長 1920×1080 (YouTube)'], ['1280x720', '横長 1280×720'], ['1080x1080', '正方形 1080×1080'], ['1080x1920', '縦長 1080×1920 (ショート)'], ['720x720', '小さめ 720×720']];
function projectSection() {
  const cur = `${project.width}x${project.height}`;
  const sizeSel = h('select', { onchange: (e) => {
    const [w, hh] = e.target.value.split('x').map(Number);
    const sx = w / project.width, sy = hh / project.height;
    // キャラクターの位置を新しい大きさに合わせる
    const s = Math.min(sx, sy);
    for (const c of project.characters) for (const p of [c.basePose, ...c.keys.map((k) => k.pose)]) { p.x *= sx; p.y *= sy; p.scale *= s; }
    project.width = w; project.height = hh;
    commit('画面の大きさ');
    fitView();
  } });
  for (const [v, l] of SIZES) sizeSel.append(h('option', { value: v, selected: v === cur }, l));
  if (!SIZES.some(([v]) => v === cur)) sizeSel.prepend(h('option', { value: cur, selected: true }, cur));
  const bgSel = h('select', { onchange: (e) => { project.background = e.target.value === 'color' ? '#00b140' : e.target.value; commit('背景'); } });
  for (const [v, l] of [['#ffffff', '白'], ['#000000', '黒'], ['transparent', '透明'], ['color', 'カラー…']]) bgSel.append(h('option', { value: v, selected: v === project.background || (v === 'color' && !['#ffffff', '#000000', 'transparent'].includes(project.background)) }, l));
  return sec('作品の設定',
    row(h('label', { class: 'pfield' }, h('span', {}, '画面'), sizeSel)),
    row(num('長さ', project.duration, (v) => {
      const old = frames();
      project.duration = Math.max(0.2, Math.min(600, v));
      for (const c of project.characters) c.keys = c.keys.filter((k) => k.f < frames());
      if (ui.frame >= frames()) setFrame(frames() - 1);
      commit('長さ');
      void old;
    }, { unit: '秒', step: 0.5, min: 0.2 }),
    h('label', { class: 'pfield' }, h('span', {}, 'fps'), h('select', { onchange: (e) => {
      const nf = +e.target.value;
      const r = nf / project.fps;
      for (const c of project.characters) { for (const k of c.keys) k.f = Math.round(k.f * r); c.keys = c.keys.filter((k, i, a) => a.findIndex((x) => x.f === k.f) === i); }
      ui.frame = Math.round(ui.frame * r);
      project.fps = nf;
      commit('fps');
    } }, ...[12, 24, 30, 60].map((v) => h('option', { value: v, selected: v === project.fps }, String(v)))))),
    row(h('label', { class: 'pfield' }, h('span', {}, '背景'), bgSel),
      !['#ffffff', '#000000', 'transparent'].includes(project.background) ? h('input', { type: 'color', value: project.background, onchange: (e) => { project.background = e.target.value; commit('背景'); } }) : ''),
  );
}

export function initPanel() {
  on('change', renderPanel);
  on('select', renderPanel);
  on('mode', renderPanel);
  on('pose', () => { if (ui.mode === 'anim') renderPanel(); });
  on('frame', () => { if (ui.mode === 'anim' && !ui.playing) renderPanel(); });
  on('play', () => { if (!ui.playing) renderPanel(); });
  renderPanel();
}
void rootOf;
