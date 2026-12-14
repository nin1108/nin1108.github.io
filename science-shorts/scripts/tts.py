#!/usr/bin/env python3
"""ナレーション生成 (Kokoro-82M, 日本語男性ボイス jm_kumo)。

themes/<theme>/script.json の各行を合成し、無音をトリミングして
build/<theme>/narration/<id>.wav (24kHz) と narration.json (実尺・字幕タイミング) を出力する。
各行は "max" 秒に収まるよう話速を自動調整する。
字幕チャンクの表示タイミングは、各チャンクのモーラ数 (かな文字数) 比で行内に割り付ける。
"""
import json, os, sys, re
import numpy as np
import soundfile as sf
from kokoro import KPipeline
from misaki import ja

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
theme = sys.argv[1] if len(sys.argv) > 1 else 'elnino'
spec = json.load(open(os.path.join(ROOT, 'themes', theme, 'script.json')))
outdir = os.path.join(ROOT, 'build', theme, 'narration'); os.makedirs(outdir, exist_ok=True)
pipe = KPipeline(lang_code='j', repo_id='hexgrad/Kokoro-82M')
g2p = ja.JAG2P()
SR = 24000


def synth(text, speed):
    res = list(pipe(text, voice=spec.get('voice', 'jm_kumo'), speed=speed))
    a = np.concatenate([r.audio.numpy() for r in res]).astype(np.float32)
    # 音素ごとの予測長 (1 単位 = 600 サンプル = 1/40 秒) から各音素の開始時刻を求める
    ps, starts, off = '', [], 0.0
    for r in res:
        d = r.pred_dur.numpy().astype(np.float64) / 40.0
        c = np.concatenate([[0], np.cumsum(d)])
        starts += list(off + c[1:1 + len(r.phonemes)])  # 先頭は BOS
        ps += r.phonemes; off += len(r.audio) / SR
    # 前後の無音をトリム (-52 dB, 子音の立ち上がりを残す)
    env = np.abs(a); thr = 10 ** (-52 / 20) * env.max()
    idx = np.where(env > thr)[0]
    i0 = max(0, idx[0] - int(0.07 * SR))
    a = a[i0: idx[-1] + int(0.08 * SR)]
    return a, ps, np.array(starts) - i0 / SR


def weight(s):
    # 字幕チャンクの発話量の目安: 句読点を除く文字数 (漢字は 2 モーラ相当)
    s = re.sub(r'[、。？！…\s]', '', s)
    return sum(2.0 if '一' <= ch <= '鿿' else 1.0 for ch in s) + 0.6


res = []
for ln in spec['lines']:
    speed = ln.get('speed', 1.12)
    for _ in range(8):
        a, ps, pst = synth(ln['text'], speed)
        dur = len(a) / SR
        if dur <= ln['max'] or speed >= 1.45:
            break
        speed = min(1.45, speed * dur / ln['max'] * 1.01)
    sf.write(os.path.join(outdir, ln['id'] + '.wav'), a, SR)
    # 字幕チャンクの境界 = チャンクごとの音素数の比で全体の音素列を分割し、その音素の発音開始時刻
    lens = [max(1, len(g2p(s)[0] or '')) for s in ln['subs']]
    cum = np.cumsum(lens) / sum(lens)
    bounds = [0.0] + [float(np.clip(pst[min(len(pst) - 1, int(round(c * len(pst))))], 0, dur)) for c in cum[:-1]] + [dur]
    subs = [{'text': s, 'start': round(ln['start'] + max(0, bounds[k] - 0.03), 3), 'end': round(ln['start'] + bounds[k + 1], 3)}
            for k, s in enumerate(ln['subs'])]
    res.append({'id': ln['id'], 'start': ln['start'], 'dur': round(dur, 3), 'speed': round(speed, 3),
                'text': ln['text'], 'phonemes': g2p(ln['text'])[0], 'subs': subs})
    print(ln['id'], f'{dur:.2f}s speed={speed:.2f}', flush=True)
json.dump({'theme': theme, 'sr': SR, 'lines': res}, open(os.path.join(outdir, '..', 'narration.json'), 'w'),
          ensure_ascii=False, indent=1)
