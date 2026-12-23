"""「ネコと棚」の効果音をすべて計算で作る (外部素材なし)。使い方: python sound.py out.wav"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from synth import *
from render import T, DUR, LOOP

def pop(f0=380, f1=1150, d=.1): return norm(sweep(f0, f1, d)*np.hanning(int(d*SR)))
def hum(notes):
    o = []
    for f, d in notes: t = tt(d); ph = 2*np.pi*np.cumsum(f*(1+.01*np.sin(2*np.pi*5.5*t)))/SR; o.append((np.sin(ph)+.35*np.sin(2*ph)+.12*np.sin(3*ph))*np.minimum(1, np.minimum(t, d-t)/.03))
    return norm(np.concatenate(o))
def meow(d=.55, base=520, up=1.35):
    """のこぎり波に、口の開き (イ→ア→オ) にあたる共鳴を付けて鳴き声にする"""
    t = tt(d)/d; f = base*np.interp(t, [0, .25, .6, 1], [.85, up, up*.92, .72])*(1+.012*np.sin(2*np.pi*7*tt(d))); ph = np.cumsum(f)/SR; src = 2*(ph % 1)-1
    o = np.zeros_like(src)
    for lo, hi, pts in ((380, 700, [.7, .5, .8, 1]), (800, 1500, [.1, 1, .9, .3]), (2000, 3300, [1, .5, .25, .08])): o += bp(src, lo, hi)*np.interp(t, [0, .35, .7, 1], pts)
    return norm((o+.03*nz(d))*np.sin(np.pi*np.clip(t, 0, 1))**.45)
def purr(d):
    t = tt(d); br = .55+.45*np.sin(2*np.pi*1.15*t-1); am = np.maximum(0, np.sin(2*np.pi*(25+2*np.sin(2*np.pi*1.15*t))*t))**1.6
    return norm((bp(nz(d), 90, 420)+.35*bp(nz(d), 500, 1500))*am*br)*np.minimum(1, np.minimum(t, d-t)/.12)
def scoot(d=.16): return norm(bp(nz(d), 350, 1900)*(.6+.4*np.sign(np.sin(2*np.pi*75*tt(d))))*np.hanning(int(d*SR))**.5)
def catch(): return norm(tok(300, .16)+.8*bp(nz(.16), 1200, 6000)*env(.16, .0005, 60))
def glass(d=.8, n_=22):
    x = np.zeros(int(d*SR))
    for _ in range(n_): f = R.uniform(1800, 7200); dd = R.uniform(.08, .3); y = np.sin(2*np.pi*f*tt(dd))*env(dd, .0008, 22)*R.uniform(.15, 1); i = int(R.beta(1.1, 3)*(d-dd)*SR); x[i:i+len(y)] += y
    return norm(x)
def water(d=.3):
    x = .35*norm(bp(nz(d), 600, 3500)*env(d, .01, 11)); b = int(.06*SR)
    for f, o in ((420, 0), (560, .07), (380, .15)): i = int(o*SR); x[i:i+b] += sweep(f, f*1.7, .06)[:b]*np.hanning(b)
    return norm(x)
def q(a, g=.3, p=0): add(a, ding([988, 2960, 4930], .5, 9), g, p); add(a+.09, ding([1319, 3950], .5, 9), g*.9, p)

# --- 昼間の部屋。時計の音はループのつなぎ目で途切れない間隔に
for i in range(36): add(i*DUR/36+.02, tok(1500 if i % 2 else 1250, .04), .05, -.4)
mel = [(784, .16), (988, .16), (1175, .24), (988, .2)]
add(DUR-1.15, hum(mel), .12, .3); add(.02, hum([(1175, .16), (1319, .28)]), .12, .3)
# 1 個目
add(T['s1']-.2, pop(500, 760, .07), .16, -.3); add(T['s1'], scoot(), .5, -.1); add(T['s1']+.14, ding([1760, 3520], .3, 14), .26, .3)
add(T['s2'], scoot(.18), .55, -.1); add(T['s2']+.06, whoosh(.16, 500, 2600), .24, .3)
for i in range(4): add(T['stare']+.02+i*.15, whoosh(.08, 700, 2200), .09, .3)
def push(a, d, f0, f1, g=.2): add(a, scoot(.12), .5, -.1); add(a+.02, whoosh(.13, 500, 3600), .35, -.1); add(a+.05, norm(sweep(f0, f1, d-.05, 1.1)*np.minimum(1, (d-.05-tt(d-.05))/.02)), g)
push(T['push1'], T['catch1']-T['push1'], 1300, 620); add(T['push1']+.06, whoosh(.28, 300, 2600), .3, .3); add(T['catch1'], catch(), .75, .1); add(T['catch1']+.03, ding([1568, 3136], .3, 12), .2, .1)
add(T['catch1']+.35, norm(bp(nz(.34), 700, 3200)*swell(.34, .2, 1.4)), .15, .2)
# 上の段へ
for k, f in (('hop2', 420), ('hop3', 500), ('hop4', 590)): add(T[k]+.1, norm(sweep(f, f*2.1, .2)*np.sin(np.pi*tt(.2)/.2)), .3, -.4); add(T[k]+.36, tok(260, .12), .4, -.4); add(T[k]+.36, bp(nz(.05), 400, 2500)*env(.05, .001, 70), .15, -.4)
q(T['hop2']+.22, .28, .3)
push(T['push2'], T['catch2']-T['push2'], 1200, 640); add(T['push2']+.12, whoosh(.2, 400, 2600), .28, .2); add(T['catch2'], catch(), .75); add(T['catch2']+.03, ding([1760, 3520], .3, 12), .2)
for i in range(5): add(T['hop3']+.22+i*.12, whoosh(.09, 600, 2400), .13, .3*(-1)**i)
push(T['push3'], T['catch3']-T['push3'], 1250, 560); add(T['push3']+.14, whoosh(.24, 300, 2400), .3, .2); add(T['catch3'], catch(), .75); add(T['catch3']+.02, ding([2093, 4186], .6, 7), .26)
for i in range(6): add(T['catch3']+.12+i*.13, tok((520, 470)[i % 2], .07), .2*(1-i*.1), (-1)**i*.3)
q(T['hop4']+.2, .34, .3); add(T['hop4']+.3, ding([1568, 1760], .4, 8), .2, .3)
# にらみ合い
add(T['cu'], norm(ding([110, 165, 233], 1.1, 2.4)), .34); add(T['cu']+.12, water(), .2, .2); add(T['paw']+.02, pop(480, 720, .08), .18); add(T['s4'], scoot(.2), .6); add(T['s4']+.02, water(), .3, .2); add(T['s4']+.06, ding([1047, 1109], .5, 6), .14)
for i in range(6): add(T['plead']+.02+i*.115, whoosh(.09, 600, 2600), .2, .35*(-1)**i)
add(T['plead'], norm(ding([116, 174, 246], .8, 3)), .26)
add(T['back4']+.03, meow(.3, 560, 1.2), .3, -.2)
# スローモーションの落下: 低い心臓の音と、長く下がる笛
a, d = T['push4'], T['catch4']-T['push4']; add(a, scoot(.2), .6); add(a+.02, water(.3), .4); add(a+.05, norm(sweep(1500, 380, d-.05, .9)*np.minimum(1, (d-.05-tt(d-.05))/.03)*(.75+.25*np.sin(2*np.pi*9*tt(d-.05)))), .2)
for i in range(3): add(a+.22+i*.42, boom(.22, 62), .5); add(a+.35+i*.42, boom(.2, 55), .3)
add(a+.1, norm(lp(nz(d-.1), 420)*swell(d-.1, .85, 1.5)), .2)
add(T['catch4'], catch(), .8); add(T['catch4'], boom(.35, 115), .5); add(T['catch4']+.02, water(), .5)
for i in range(9): add(T['catch4']+.1+i*.095, tok((620, 540, 700)[i % 3], .07), .24*(1-i*.08), (-1)**i*.4); 
add(T['catch4']+.1, norm(sweep(420, 640, .8)*(.5+.5*np.sin(2*np.pi*5*tt(.8)))*np.hanning(int(.8*SR))), .1)
add(T['hero'], shakin(), .42)
for i, f in enumerate((523, 659, 784, 1047)): add(T['hero']+.02+i*.07, norm(ding([f, f*2, f*3, f*4], 1.0, 3.2)+.3*norm(sum(np.sin(2*np.pi*f*h*tt(1.0))/h for h in (1, 3, 5))*env(1.0, .01, 3))), .24)
# ネコが下りてくる
add(T['down']+.1, norm(sweep(900, 330, .34)*np.sin(np.pi*tt(.34)/.34)), .24, -.3); add(T['walk'], tok(210, .14), .5, -.2)
for i in range(4): add(T['walk']+.1+i*.13, tok(640, .05), .16, -.2)
add(T['sit']+.05, meow(.52, 500, 1.4), .5, -.1); add(T['rub'], purr(T['oh']-T['rub']), .52)
for i, f in enumerate((784, 880, 988, 1175, 1319)): add(T['rub']+.2+i*.27, ding([f, f*2], .5, 7), .13, .3*(-1)**i)
add(T['love'], pop(300, 900, .14), .5, .2); 
for i in range(3): add(T['love']+.02+i*.2, boom(.16, 70), .4); 
for i, f in enumerate((1047, 1319, 1568)): add(T['love']+.03+i*.05, ding([f, f*2, f*3], .7, 5), .18, .2)
# あっ → がしゃーん
add(T['oh'], tok(500, .2), .6)
for i in range(3): add(T['oh']+.05+i*.1, tok(700, .08), .28)
add(T['crash']-.22, whoosh(.24, 400, 5000, .85), .5); add(T['crash'], boom(1.0, 90), .85); add(T['crash'], glass(1.1, 34), .55); add(T['crash']+.02, debris(1.0, 46), .7); add(T['crash']+.05, water(), .5)
add(T['crash']+.1, ding([2093, 4186, 5274], .9, 4), .24, .4); add(T['crash']+.62, ding([2093, 4186], .4, 9), .12, -.5)
add(T['crash']+.75, tok(900, .08), .14, .4)
add(T['lap']+.05, purr(T['tidy']-T['lap']-.05), .5, -.1); add(T['lap']+.75, meow(.36, 560, 1.15), .28, -.2)
lull = [(523, .3), (659, .3), (784, .42), (659, .5)]; add(T['lap']+.1, hum(lull), .1, .1)
# 早回しの片づけ
for i, f in enumerate((523, 659, 784, 1047)): a = T['p%d' % (i+1)]; add(a-.12, whoosh(.14, 500, 3600, .7), .34, (-1)**i*.2); add(a, tok(330+i*60, .14), .6, -.2); add(a, ding([f, f*2, f*3], .45, 8), .26, -.2)
add(T['done'], tok(170, .14), .4, .3); add(T['hop1']+.1, norm(sweep(380, 800, .22)*np.sin(np.pi*tt(.22)/.22)), .28, -.4); add(T['hop1']+.38, tok(260, .12), .4, -.4)
finish(sys.argv[1], DUR)
