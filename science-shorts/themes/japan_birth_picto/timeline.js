// 「日本列島の誕生」ピクトグラム版: 実測データの地図・ナレーションは元のテーマを使い、
// scenes.js のコント (全画面) と、地図の上のステッカー人形を重ねる。
import { buildTimeline as base } from '../japan_birth/timeline.js';
import { buildScenes } from './scenes.js';

export function buildTimeline(narr) {
  const T = base(narr), S = buildScenes(narr);
  const seen = (t0, t1) => !S.active(t0) || !S.active(t1);
  T.picto = S;
  T.subStyle = 'picto';
  // 章題・大見出しは看板で見せるので、地図の上に出るものだけ残す
  T.pictoChapters = true;
  T.keywords = T.keywords.filter(k => k.text === 'フォッサマグナ').map(k => ({ ...k, y: 17 }));
  T.props = T.props.filter((_, i) => ![1, 3, 5].includes(i));   // 3D のコンベア・島・万力はコントに置き換え
  const at = id => narr.lines.find(l => l.id === id).start;
  T.mapFilter = t => (t > at('c5b') && t < at('c5e') + 3 ? 'brightness(1.12)' : t > at('c1e') - 1 && t < at('c1f') ? 'brightness(1.28) saturate(1.05)' : 'brightness(1.5) saturate(1.12)');
  { // 東北の山々 → 日本アルプス: 言葉に合わせてカメラを一拍待たせる
    const c = narr.lines.find(l => l.id === 'c4d').start, i = T.camera.keys.findIndex(k => k.t > c); T.camera.keys.splice(i, 0, { ...T.camera.keys[i - 1], t: c + 1.25, ease: 'inOutSine' }); }
  const drop = new Set(['大陸の縁', '東日本', '本州・四国・九州はひとつの島', '伊豆半島', '丹沢']), move = { '瀬戸内海が陸地に': [131.0, 36.6], '奥羽山脈': [143.4, 39.6], '日本アルプス': [138.2, 36.95], '宗谷海峡が陸続きに': [139.6, 45.2] };
  T.labels = T.labels.filter(l => seen(l.t0 + .3, l.t1 - .3) && !drop.has(l.text)).map(l => move[l.text] ? { ...l, lon: move[l.text][0], lat: move[l.text][1] } : l);
  // 効果音: 元の音は地図の場面の分だけ残す
  const keep = new Set(['blip', 'water', 'creak', 'line_draw', 'zap', 'tick_bed']);
  T.sfx = [...T.sfx.filter(([t, n]) => keep.has(n) && !S.active(t)), ...S.sfx].sort((a, b) => a[0] - b[0]);
  T.camera.shakes = T.camera.shakes.map(s => ({ ...s, amp: s.amp * 1.4 }));
  T.music = { ...T.music, comic: true, bpm: 116, cuts: S.cuts, gainDb: -15 };
  return T;
}
