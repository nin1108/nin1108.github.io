#!/usr/bin/env python3
"""ナレーション生成 (VOICEVOX CORE 0.16, 男性ボイス)。

themes/<theme>/script.json の "voicevox" 設定 (話者名・スタイル) で各行を合成し、
build/<theme>/narration/<id>.wav (24kHz) と narration.json を出力する (tts.py と同じ形式)。

- 各行は "max" 秒に収まるよう speedScale を自動調整する。
- 字幕チャンクの表示タイミングは AudioQuery のモーラ長 (子音長 + 母音長) から求めるので、
  発話と正確に同期する。
- VOICEVOX 一式の場所は環境変数 VOICEVOX_DIR (既定 /opt/vvx/vc)。
  公式ダウンローダ (voicevox_core の download-linux-x64) で取得し、利用規約に同意してから使う。
- 利用規約により、動画の概要欄などに「VOICEVOX:<キャラクター名>」のクレジット表記が必要。
"""
import glob, json, os, sys, io
import numpy as np
import soundfile as sf
from voicevox_core.blocking import Onnxruntime, OpenJtalk, Synthesizer, VoiceModelFile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
theme = sys.argv[1] if len(sys.argv) > 1 else 'elnino'
spec = json.load(open(os.path.join(ROOT, 'themes', theme, 'script.json')))
vcfg = spec.get('voicevox', {})
VV = os.environ.get('VOICEVOX_DIR', '/opt/vvx/vc')
outdir = os.path.join(ROOT, 'build', theme, 'narration'); os.makedirs(outdir, exist_ok=True)

ort_path = glob.glob(os.path.join(VV, 'onnxruntime', 'lib', Onnxruntime.LIB_VERSIONED_FILENAME))
ort = Onnxruntime.load_once(filename=ort_path[0]) if ort_path else Onnxruntime.load_once()
dic = glob.glob(os.path.join(VV, 'dict', 'open_jtalk_dic_utf_8-*'))[0]
synth = Synthesizer(ort, OpenJtalk(dic), cpu_num_threads=4)

# 話者 (名前 + スタイル名) から style_id と、それを含む VVM を探す
want_name, want_style = vcfg.get('speaker', '青山龍星'), vcfg.get('style', 'ノーマル')
style_id = None
for vvm in sorted(glob.glob(os.path.join(VV, 'models', 'vvms', '*.vvm'))):
    with VoiceModelFile.open(vvm) as m:
        for ch in m.metas:
            for st in ch.styles:
                if ch.name == want_name and st.name == want_style and style_id is None:
                    style_id = st.id
                    synth.load_voice_model(m)
if style_id is None:
    sys.exit(f'speaker not found: {want_name}/{want_style}')
print(f'VOICEVOX:{want_name} ({want_style}) style_id={style_id}')
SR = 24000


def _g(o, k):
    return o.get(k) if isinstance(o, dict) else getattr(o, k)


def moras(q):
    """AudioQuery → [(text, length_sec)] (speedScale 未適用)."""
    out = []
    for ap in q.accent_phrases:
        for m in _g(ap, 'moras'):
            out.append((_g(m, 'text'), (_g(m, 'consonant_length') or 0.0) + _g(m, 'vowel_length')))
        pm = _g(ap, 'pause_mora')
        if pm is not None:
            out.append(('、', _g(pm, 'vowel_length')))
    return out


def unvoice_off(q):
    """無声化 (大文字の I/U) を有声に戻して聞き取りやすくする。"""
    prev = 5.5
    for ap in q.accent_phrases:
        for m in _g(ap, 'moras'):
            v = _g(m, 'vowel')
            if v in ('I', 'U'):
                for k, val in (('vowel', v.lower()), ('vowel_length', 0.055), ('pitch', prev)):
                    if isinstance(m, dict): m[k] = val
                    else: setattr(m, k, val)
            p = _g(m, 'pitch')
            if p: prev = p


def synth_line(text, speed, voiced=False):
    q = synth.create_audio_query(text, style_id)
    if voiced: unvoice_off(q)
    q.speed_scale = speed
    # 読点の間を詰める (テンポを保ったまま区切りを残す)
    ps = vcfg.get('pauseScale', 0.5)
    for ap in q.accent_phrases:
        pm = _g(ap, 'pause_mora')
        if pm is not None:
            if isinstance(pm, dict): pm['vowel_length'] *= ps
            else: pm.vowel_length *= ps
    q.pitch_scale = vcfg.get('pitchScale', 0.0)
    q.intonation_scale = vcfg.get('intonationScale', 1.08)
    q.volume_scale = 1.0
    q.pre_phoneme_length = 0.06
    q.post_phoneme_length = 0.08
    q.output_sampling_rate = SR
    wav = synth.synthesis(q, style_id)
    a, sr = sf.read(io.BytesIO(wav), dtype='float32')
    return a, q


res = []
prev_end = 0.0
for ln in spec['lines']:
    if 'start' not in ln:  # 長尺: 前の行の終わり + 間 (gap) で自動配置
        ln['start'] = round(prev_end + ln.get('gap', 0.6), 3)
    speed = vcfg.get('speedScale', 1.15)
    for _ in range(8):
        a, q = synth_line(ln.get('tts', ln['text']), speed, ln.get('voiced', False))  # tts: 読み・間の調整用 (字幕は text)
        dur = len(a) / SR
        if dur <= ln['max'] or speed >= 1.5:
            break
        speed = min(1.5, speed * dur / ln['max'] * 1.01)
    sf.write(os.path.join(outdir, ln['id'] + '.wav'), a, SR)
    # モーラごとの開始時刻 (秒)
    ms = moras(q)
    t, starts = 0.06 / speed, []   # pre_phoneme_length も speed で縮む
    for _, L in ms:
        starts.append(t); t += L / speed
    # 字幕チャンク: チャンクごとのモーラ数の比で区切る
    cnt = [max(1, len(moras(synth.create_audio_query(s, style_id)))) for s in ln['subs']]
    cum = np.cumsum(cnt) / sum(cnt)
    bounds = [0.0] + [float(starts[min(len(starts) - 1, int(round(c * len(starts))))]) for c in cum[:-1]] + [dur]
    subs = [{'text': s, 'start': round(ln['start'] + max(0, bounds[k] - 0.03), 3), 'end': round(ln['start'] + bounds[k + 1], 3)}
            for k, s in enumerate(ln['subs'])]
    prev_end = ln['start'] + dur
    res.append({'id': ln['id'], 'start': ln['start'], 'chapter': ln.get('chapter'), 'dur': round(dur, 3), 'speed': round(speed, 3), 'text': ln['text'],
                'kana': q.kana, 'subs': subs})
    print(ln['id'], f'{dur:.2f}s speed={speed:.2f}', q.kana, flush=True)
total = round(prev_end + spec.get('tail', 2.0), 2) if spec.get('duration') == 'auto' else spec['duration']
print('total duration', total)
json.dump({'theme': theme, 'sr': SR, 'engine': 'voicevox', 'duration': total, 'speaker': f'VOICEVOX:{want_name}', 'style': want_style,
           'lines': res}, open(os.path.join(outdir, '..', 'narration.json'), 'w'), ensure_ascii=False, indent=1)
