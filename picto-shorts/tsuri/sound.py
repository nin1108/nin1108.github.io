"""「釣り」の効果音をすべて計算で作る (外部素材なし)。使い方: python sound.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from synth import *
from render import T, DUR

def pop(f0=380, f1=1150, d=.1): return norm(sweep(f0, f1, d)*np.hanning(int(d*SR)))
def plop(size=1.):
    """物が水に落ちる音"""
    d = .55; x = sweep(520/size, 190/size, .09)*np.hanning(int(.09*SR)); y = np.zeros(int(d*SR)); y[:len(x)] += x*.9
    b = sweep(260/size, 900/size, .1, 2)*np.hanning(int(.1*SR)); i = int(.09*SR); y[i:i+len(b)] += b*.7
    return norm(y+norm(bp(nz(d), 500/size, 5200)*env(d, .006, 9))*.75)
def sploosh(d=1.2): return norm(np.tanh(norm(lp(nz(d), 1100)*env(d, .01, 4.5))*2+norm(bp(nz(d), 900, 8000)*env(d, .02, 4))*1.3+sweep(130, 45, d, .4)*env(d, .003, 6)))
def bub(d, n, lo=260, hi=800):
    x = np.zeros(int(d*SR))
    for _ in range(n):
        dd = R.uniform(.03, .08); f = R.uniform(lo, hi); b = sweep(f, f*1.7, dd, 1.6)*np.hanning(int(dd*SR))*R.uniform(.2, 1); i = int(R.uniform(0, d-dd-.01)*SR); x[i:i+len(b)] += b
    return norm(x)
def kon(f=740): return norm(ding([f, f*2.76, f*5.4], .35, 14)+.5*tok(f*.7, .35))
def reel(d, rate=30):
    x = np.zeros(int(d*SR)); k = 0
    while k/rate < d-.03: c = bp(nz(.02), 2000, 8000)*env(.02, .0005, 220); i = int(k/rate*SR); x[i:i+len(c)] += c; k += 1
    return norm(x)
def creak(d):
    t = tt(d); f = 95+25*np.sin(t*7)+12*np.sin(t*17); ph = np.cumsum(f)/SR; x = (ph % 1)*2-1; return norm(bp(x, 300, 1800))*swell(d, .5, .6)
def whistle(notes):
    out_ = []
    for f, d in notes: t = tt(d); out_.append(np.sin(2*np.pi*np.cumsum(f*(1+.012*np.sin(2*np.pi*6*t)))/SR)*np.minimum(1, np.minimum(t, d-t)/.025)*(.94+.06*nz(d)))
    return np.concatenate(out_)
def gull(f=1500, n=3):
    o = []
    for i in range(n): d = .2; t = tt(d); s = np.interp(t/d, [0, .25, 1], [f*.8, f*1.25, f*.75]); ph = 2*np.pi*np.cumsum(s)/SR; o += [(np.sin(ph)+.5*np.sin(2*ph)+.3*np.sin(3*ph))*np.sin(np.pi*t/d)**.7, np.zeros(int(.07*SR))]
    return norm(np.concatenate(o))

# --- 波の音 (水上だけ)。ループのつなぎ目で大きさがそろうように 22 秒周期
n = tt(DUR); amb = norm(bp(nz(DUR), 250, 2600)); amb *= .55+.45*np.sin(2*np.pi*n*6/DUR)
g = np.interp(n, [0, T['dive']+.2, T['dive']+.7, T['up']-.05, T['up']+.1, T['down'], T['down']+.3, T['burst']-.1, T['burst'], DUR], [1, 1, 0, 0, 1, 1, 0, 0, 1, 1])
add(0, amb*g, .075); deep = norm(lp(nz(DUR), 160)); add(0, deep*(1-g), .16)

gulp1 = lambda a: add(a, gulp(), .5, .1)
for a in (.12, .34, .56): gulp1(a)
add(.8, whoosh(.14, 400, 1800), .16); add(T['toss'], whoosh(.3, 500, 3000, .35), .34, .2); add(T['plop'], plop(), .6, .6)
add(T['dive']+.1, whoosh(1.8, 140, 900, .45), .34); add(T['plop']+.25, bub(1.8, 34), .32, .1)
d = T['hit']-T['plop']-.1; add(T['plop']+.1, norm(sweep(1500, 520, d, 1.2)*np.minimum(1, (d-tt(d))/.02)*(.6+.4*np.sin(tt(d)*40))), .055)
snore = lambda a: add(a, norm(bp(nz(.4), 120, 700)*(.5+.5*np.sign(np.sin(2*np.pi*32*tt(.4))))*swell(.4, .6, 1)), .16, -.3)
snore(2.75)
add(T['hit'], kon(740), .8, -.3); add(T['hit'], boom(.35, 110), .4, -.2); add(T['hit']+.02, bub(.8, 14), .22, -.2)
add(T['hit']+.12, ding([988, 2960, 4930], .5, 9), .28); add(T['hit']+.21, ding([1319, 3950], .5, 9), .24); add(T['hit']+.46, tok(140, .25), .5); add(T['hit']+.5, kon(1200), .16, .3)
add(T['pick'], whoosh(.14, 300, 1300), .18); add(T['pick']+.1, pop(300, 700), .24)
for i, f in enumerate((196, 185)): add(T['angry']+i*.1, norm(ding([f, f*2, f*3, f*4.2], .7, 5)+.4*tok(f*.5, .7)), .5)
for i in range(5): add(T['angry']+.24+i*.12, whoosh(.09, 500, 2200), .12, (-1)**i*.2)
add(T['up']-.16, whoosh(.42, 220, 3600, .45), .5)
add(T['fish']-.02, whistle([(1568, .13), (1760, .13), (1976, .2), (1568, .2)]), .13, .2); add(6.0, gull(1450, 2), .05, -.6)

for dip, two, p, th, s, k, size, f, gain in ((T['d1'], 1, T['p1'], T['t1'], T['s1'], T['k1'], 1., 740, .34), (T['d2'], 0, T['p2'], T['t2'], T['s2'], T['k2'], 1.25, 540, .5), (T['d3'], 0, T['p3'], T['t3'], T['s3'], T['k3'], 1.7, 340, .75)):
    for q in range(1+two): add(dip+q*.17, pop(500, 1000, .06), .3, -.5); add(dip+q*.17+.02, bub(.12, 3), .12, -.5)
    if two or size == 1.25: add(dip+.08, ding([1760, 3520], .25, 16), .2)
    add(p-.02, whoosh(.16, 500, 4200, .4), .4, -.1); add(p, reel(.16, 60), .14); add(p+.04, plop(size), .5, -.5)
    add(p+.17, ding([523/size**.5, 659/size**.5], .3, 12), .2); add(p+.25, ding([622/size**.5, 740/size**.5], .35, 10), .18)
    add(th, whoosh(.32, 500, 3400, .35), .42, .1); add(s, plop(size), .55+.1*size, .6)
    add(k, kon(f), gain, .3); add(k, boom(.4, 90), gain*.55, .2); add(k+.06, bub(.9, 12), .16, .3)
add(11.35, bub(.35, 4, 180, 400), .2, -.4)                                    # 静けさ
add(T['bite'], boom(.6, 85), .55, -.2); add(T['bite'], reel(.85, 75), .3); add(T['bite']+.05, creak(1.1), .3); add(T['bite']+.12, ding([988, 2960, 4930], .5, 9), .3, .3); add(T['bite']+.21, ding([1319, 3950], .5, 9), .26, .3)
for i in range(3): add(T['bite']+.4+i*.2, tok(110+i*18, .2), .45)
add(T['down']-.02, whoosh(.5, 180, 1800, .5), .5); add(T['down']+.3, bub(1.2, 20), .16)
for q in (T['tug'], T['tug']+.32): add(q, tok(230, .18), .5); add(q, pop(300, 620, .09), .3)
add(T['crouch'], whoosh(.2, 200, 1400), .3); add(T['crouch']+.12, debris(.25, 12), .4)
d = T['burst']-T['launch']; add(T['launch'], norm(sweep(110, 900, d, 2)*tt(d)), .26); add(T['launch'], whoosh(d+.05, 250, 5000, .9), .65); add(T['launch'], bub(d, 20), .3)
add(T['burst'], sploosh(1.3), .85, -.4); add(T['burst'], boom(.8, 75), .5, -.3); add(T['burst']+.1, debris(.3, 14), .3, -.3)
add(T['burst']+.24, shakin(), .16, -.3); add(T['slam']-.11, whoosh(.12, 600, 5000, .8), .35)
add(T['slam'], boom(1.4, 90), .95, -.2); add(T['slam']+.02, debris(.8, 44), .7, -.3); add(T['slam']+.03, sploosh(.9), .5, .2)
add(T['slam']+.03, norm(sweep(420, 1900, .42, .6)*swell(.42, .3, 1)), .26, .4)                 # ひゅーん (上)
d = .5; add(T['land']-.52, norm(sweep(1900, 520, d, 1.3)*swell(d, .8, 1)), .24, .4)               # ひゅーん (下)
add(T['land'], boom(.5, 105), .6, .3); add(T['land'], tok(150, .3), .5, .3); add(T['land']+.04, plop(1.3), .3, .2)
add(T['point'], whoosh(.12, 700, 4000), .28, -.2); add(T['point']+.06, kon(620), .35, -.2)
add(T['bow'], whoosh(.18, 300, 1300), .2, .3); add(T['bow']+.13, tok(210, .2), .45, .3)
add(T['leave'], pop(260, 760, .14), .4, -.3); add(T['leave']+.03, whoosh(.36, 400, 2600, .4), .3, -.4); add(T['splash'], plop(1.5), .7, -.7)
add(T['gift'], plop(.8), .4, -.7); add(T['gift'], norm(sweep(500, 1300, .5, .7)*swell(.5, .5, 1)), .12, -.4); add(T['catch'], tok(300, .16), .5)
for i in range(6): add(T['catch']+.02+i*.121, norm(bp(nz(.05), 900, 6000)*env(.05, .001, 70)), .24*(1-i*.12))
add(T['cheer']+.05, shakin(), .3)
for i, f in enumerate((1047, 1319, 1568, 2093)): add(T['cheer']+.06+i*.06, ding([f, f*2, f*3], .7, 6), .17)
add(T['open']+.02, norm(hp(nz(.3), 3000)*env(.3, .002, 13)), .34); add(T['open']+.01, tok(1500, .07), .36)
for a in (20.72, 20.94, 21.55, 21.78): gulp1(a)
add(T['peek'], bub(.4, 7, 200, 520), .3, .7); add(T['peek']+.1, norm(ding([110, 165, 220], .9, 3)), .2, .5); add(T['peek']+.62, tok(1000, .06), .12, .6)
finish(sys.argv[1], DUR)
