#!/usr/bin/env python3
"""ナレーション原稿 (Markdown) と字幕データ (SRT / JSON) を書き出す。"""
import json, os, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
theme = sys.argv[1] if len(sys.argv) > 1 else 'elnino'
N = json.load(open(os.path.join(ROOT, 'build', theme, 'narration.json')))
S = json.load(open(os.path.join(ROOT, 'themes', theme, 'script.json')))
out = os.path.join(ROOT, 'out'); os.makedirs(out, exist_ok=True)
def ts(t):
    ms = int(round(t * 1000)); h, ms = divmod(ms, 3600000); m, ms = divmod(ms, 60000); s, ms = divmod(ms, 1000)
    return f'{h:02d}:{m:02d}:{s:02d},{ms:03d}'
srt, i = [], 1
for ln in N['lines']:
    for s in ln['subs']:
        srt.append(f"{i}\n{ts(s['start'])} --> {ts(s['end'])}\n{s['text']}\n"); i += 1
open(os.path.join(out, f'{theme}_subtitles.srt'), 'w').write('\n'.join(srt))
json.dump(N, open(os.path.join(out, f'{theme}_subtitles.json'), 'w'), ensure_ascii=False, indent=1)
VOICE = (f"尺 {S['duration']} 秒 / 声: {N['speaker']}（{N.get('style', '')}）— VOICEVOX CORE で合成" if N.get('engine') == 'voicevox'
         else f"尺 {S['duration']} 秒 / 声: Kokoro-82M `{S['voice']}` (日本語・男性)")
md = [f"# ナレーション原稿: {S['title']}", '', VOICE, '',
      '| 開始 | 長さ | 話速 | ナレーション |', '|---:|---:|---:|---|']
for ln in N['lines']:
    md.append(f"| {ln['start']:.2f}s | {ln['dur']:.2f}s | ×{ln['speed']} | {ln['text']} |")
open(os.path.join(out, f'{theme}_narration.md'), 'w').write('\n'.join(md) + '\n')
print('exported')
