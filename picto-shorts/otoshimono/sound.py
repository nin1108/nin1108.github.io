"""「落とし物」の効果音をすべて計算で作る (外部素材なし)。使い方: python sound.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from synth import *
from render import T, DUR, X, LOOP

def pop(f0=380, f1=1150, d=.1): return norm(sweep(f0, f1, d)*np.hanning(int(d*SR)))
def hum(notes):
    o = []
    for f, d in notes: t = tt(d); ph = 2*np.pi*np.cumsum(f*(1+.01*np.sin(2*np.pi*5.5*t)))/SR; o.append((np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph))*np.minimum(1, np.minimum(t, d-t)/.03))
    return norm(np.concatenate(o))
def step(f=150): return norm(tok(f, .12)+.5*bp(nz(.12), 900, 4200)*env(.12, .002, 55))
def ghost(d, f=520, w=.35):
    """ヒュ〜と揺れるお化けの音"""
    t = tt(d); g = f*(1+w*np.sin(2*np.pi*.9*t/d*1.4)+.03*np.sin(2*np.pi*6.5*t)); return norm((np.sin(2*np.pi*np.cumsum(g)/SR)+.25*np.sin(4*np.pi*np.cumsum(g)/SR))*np.sin(np.pi*t/d)**.8)
def gong(f=98, d=2.2): return ding([f, f*2.02, f*2.76, f*4.1, f*5.4], d, 1.9)
def chill(d=.36): t = tt(d); return norm(np.sin(2*np.pi*(1900+300*np.sin(2*np.pi*22*t))*t)*(.5+.5*np.sign(np.sin(2*np.pi*24*t)))*np.sin(np.pi*t/d))
def buzz(d): t = tt(d); return norm(np.tanh(3*np.sin(2*np.pi*120*t))*.5+.2*np.sin(2*np.pi*3600*t))*np.minimum(1, np.minimum(t, d-t)/.01)
def cloth(d=.18): return whoosh(d, 300, 2400, .4)

# --- 夜の虫と風。22 秒の中で整数回くり返すので、つなぎ目で途切れない
n = tt(DUR); cr = np.sin(2*np.pi*4200*n)*np.maximum(0, np.sin(LOOP*n*round(26*DUR)))**2*np.maximum(0, np.sin(LOOP*n*31))**.6
g = np.interp(n, [0, T['rise']-.05, T['rise'], T['rise']+.9, T['a_stop'], T['a_stop']+.05, T['a_go'], T['c_turn'], T['c_turn']+.05, T['c_try']-.1, T['run'], T['climb'], T['top'], T['top']+.3, T['fall'], T['thud']+.4, DUR], [1, 1, 0, .7, .8, .1, .8, .8, 0, 0, 0, 0, 0, .25, .2, .8, 1])
add(0, cr*g, .022, .4); wind = norm(bp(nz(DUR), 180, 700))*(.6+.4*np.sin(LOOP*n*5)); w = np.interp(n, [0, T['climb'], T['top'], T['fall'], T['thud'], DUR], [.2, .3, 1, 1, .2, .2]); add(0, wind*w, .1)
# 足音 (歩きと走り)。120 / 280 ごとに 1 歩
ts = np.arange(0, DUR, 1/480); xs = np.array([X(t) for t in ts])
for a, b, st, gain in ((0, 1.9, 120, .34), (T['a'], T['a_stop'], 120, .34), (T['a_go'], T['b_stop'], 120, .34), (T['b_go'], T['c_turn'], 120, .34), (T['run']+.05, T['climb'], 280, .5), (T['end'], DUR, 120, .34)):
    for i in range(int(a*480)+1, min(int(b*480), len(ts))):
        if 0 < xs[i]-xs[i-1] < 60 and int(xs[i]//st) != int(xs[i-1]//st): add(ts[i], step(150 if int(xs[i]//st) % 2 else 172), gain, .15)
mel = [(784, .2), (880, .2), (988, .32), (784, .2)]
add(.05, hum(mel), .12, .1); add(T['end']+.02, hum([(659, .2), (784, .2), (880, .34)]), .12, .1)
add(T['drop'], pop(700, 380, .09), .26, -.1); add(T['land'], tok(300, .14), .5, -.1); add(T['land']+.02, ding([2100, 3300], .2, 20), .1, -.1); add(T['land']+.2, tok(360, .1), .2, -.1)
add(T['rise'], gong(98), .5, -.2); add(T['rise'], ghost(1.3, 430), .17, -.3); add(T['rise'], whoosh(.4, 120, 900, .5), .4, -.3)
add(T['pick'], cloth(), .24, -.2); add(T['pick']+.12, pop(420, 900), .3, -.1); add(T['hold'], cloth(), .2, -.2); add(T['hold']+.04, ding([1319, 1976, 2637], .6, 7), .24, -.1); add(T['hold']+.38, ghost(.45, 600, .2), .13, -.2)
for a, d in ((T['a']+.1, 1.3), (T['b']+.05, .95), (T['c']+.02, .55)): add(a, ghost(d, 480), .13, -.4)
for s, h, tu, go, mode in ((T['a_stop'], T['a_hide'], T['a_turn'], T['a_go'], 0), (T['b_stop'], T['b_hide'], T['b_turn'], T['b_go'], 1)):
    add(s+.1, chill(), .1, .2); add(h, cloth(.14), .4, -.4); add(tu-.02, whoosh(.14, 500, 3200), .3, .2)
    if mode == 0: add(h+.08, ding([1200, 2600, 4100], .5, 9), .24, -.3); add(h+.1, buzz(go-h-.12), .035, -.3)
    else: add(h+.08, tok(120, .22), .5, -.4); add(h+.2, ding([392, 1090, 2180], 1.0, 5), .26, -.4)          # 木魚とおりん
    q = tu+(.32 if mode == 0 else .26); add(q, ding([523, 659], .3, 12), .22, .3); add(q+.09, ding([622, 740], .35, 10), .2, .3)
    add(go, step(140), .3, .2); add(go+.12, norm(bp(nz(.34), 700, 3200)*swell(.34, .2, 1.4)), .15, -.4)       # ふぅ
add(T['c_turn']-.02, whoosh(.12, 600, 4000), .36, .2); add(T['c_turn']+.02, tok(420, .3), .7, -.1); add(T['c_turn']+.03, ding([208, 311, 622], .8, 6), .3)
for i in range(3): add(T['c_turn']+.24+i*.16, tok(700, .09), .28)
add(T['c_turn']+.36, norm(sweep(900, 380, .5, .8)*swell(.5, .3, 1)), .1, -.3)
d = T['c_try']; add(d, norm(bp((np.cumsum(70+20*np.sin(tt(.42)*30))/SR % 1)*2-1, 300, 1600)*swell(.42, .5, .6)), .22, -.3); add(d+.4, ding([1200, 2600, 4100], .5, 9), .24, -.3)
add(T['shock'], ding([988, 2960, 4930], .5, 9), .36, .3); add(T['shock']+.09, ding([1319, 3950], .5, 9), .32, .3); add(T['shock'], boom(.4, 110), .4)
for i in range(4): add(T['run']-.12+i*.05, step(200+i*14), .3, .2)
add(T['run'], whoosh(1.7, 300, 3600, .6), .36); add(T['run']+.2, ghost(1.5, 760, .25), .17, -.4)
# 追いかけっこの太鼓
k = 0; q = T['run']+.05
while q < T['climb']-.05: add(q, tok(96 if k % 4 == 0 else 132, .16), .5 if k % 2 == 0 else .3); add(q, bp(nz(.04), 5000, 11000)*env(.04, .001, 120), .12); q += .11; k += 1
add(T['climb'], boom(.45, 120), .55, .2); add(T['climb'], ding([180, 470, 910], .6, 7), .3, .3)
for i in range(11): u = i/10; add(T['climb']+.1+u*1.2, tok(190+u*260, .1), .4, .1); add(T['climb']+.13+u*1.2, bp(nz(.05), 800, 4000)*env(.05, .001, 70), .16)
add(T['climb']+.06, norm(sweep(240, 1250, 1.25, 1.1)*np.minimum(1, (1.25-tt(1.25))/.05)*np.minimum(1, tt(1.25)/.05)*(.7+.3*np.sin(tt(1.25)*60))), .11)
for i in range(3): add(T['top']+.12+i*.24, norm(bp(nz(.16), 500, 2600)*swell(.16, .35, 1)), .16, -.1)
add(T['up'], ghost(.75, 400, .5), .22, .3); add(T['up']+.04, gong(98, 1.6), .42, .3)
add(T['see'], ding([988, 2960, 4930], .5, 9), .34, -.2); add(T['see']+.09, ding([1319, 3950], .5, 9), .3, -.2)
for i in range(6): add(T['see']+.12+i*.075, tok(900, .05), .12, -.2)                                   # がたがた
add(T['offer'], cloth(), .22, .3); add(T['offer']+.08, shakin(), .32, .2)
add(T['huh']+.16, ding([523, 659], .3, 12), .2, -.2); add(T['huh']+.25, ding([622, 740], .35, 10), .18, -.2)
add(T['take'], cloth(.12), .2); add(T['take']+.05, pop(500, 1200), .36); 
for i, f in enumerate((784, 988, 1175, 1568)): add(T['take']+.08+i*.055, ding([f, f*2, f*3], .6, 7), .16)
add(T['bow'], cloth(), .22, -.1); add(T['notice'], tok(500, .2), .55); 
for i in range(3): add(T['notice']+.1+i*.1, tok(700, .08), .28)
d = T['thud']-T['fall']; add(T['fall'], norm(sweep(1700, 420, d, 1.1)*np.minimum(1, (d-tt(d))/.02)*np.minimum(1, tt(d)/.03)), .28); add(T['fall'], whoosh(d, 300, 4200, .85), .5)
add(T['thud'], boom(1.0, 85), .9); add(T['thud'], debris(.5, 16), .35); add(T['thud']+.12, tok(300, .1), .2, .2)
for i, f in enumerate((523, 587, 659, 784, 880, 1047)): add(T['soul']+i*.09, ding([f, f*2.01, f*3.02], .9, 4.5), .15, (-1)**i*.3)
add(T['soul'], ghost(.8, 700, .3), .1); add(T['down'], whoosh(.4, 300, 2800, .4), .34, .3)
add(T['grab'], pop(900, 420, .1), .42); 
for i in range(4): add(T['grab']+.12+i*.11, norm(sweep(620, 900, .07)*np.hanning(int(.07*SR))), .2, (-1)**i*.2)
add(T['push'], whoosh(.16, 400, 3600, .7), .5); add(T['push']+.12, pop(240, 1300, .14), .6); add(T['push']+.12, boom(.35, 120), .5)
add(T['wake']+.02, shakin(), .3); add(T['wake']+.02, pop(300, 900, .12), .34); add(T['wake']+.3, step(150), .4)
add(T['thanks'], cloth(), .2, -.2); 
for i in range(4): add(T['thanks']+.12+i*.185, whoosh(.12, 600, 2400), .13, .4)
add(T['thanks']+.1, ding([659, 988, 1319], .9, 4), .2, .3)
finish(sys.argv[1], DUR)
