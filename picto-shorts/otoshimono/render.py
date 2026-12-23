"""ピクトグラムのコメディ Shorts「落とし物」(1080x1920 / 60fps) の映像を描く。
使い方: python render.py out.mp4                       … 全編
        python render.py --sheet a.png 列数 幅 時刻...  … 確認用の一覧
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from picto import *

W, H, DUR = 1080, 1920, 23.4
V, D, M, L = 0xFF5B2DA8, 0xFF27134C, 0xFF8468C0, 0xFFC4B0F0
SKY, SKY2, C1, C2, C3 = 0xFFBBAAE2, 0xFFA491D4, 0xFFAD9BDA, 0xFF9C88CE, 0xFF8C77C2
INK, WHITE = 0xFF19171D, 0xFFFFFFFF
FL = 1400                            # 道の高さ
PX, PTOP = 9100, -1700               # 電柱の x と、てっぺんの y
CLING = PTOP+470                     # しがみつく足の高さ
BODY = PX-240                        # 落ちた場所

T = dict(drop=.5, land=.85, rise=1.5, pick=2.15, hold=2.5, a=3.2, a_stop=4.6, a_hide=4.8, a_turn=4.95, a_go=5.8, b=6.2, b_stop=7.1, b_hide=7.28, b_turn=7.42, b_go=8.2,
         c=8.5, c_turn=9.1, c_try=10.0, shock=10.6, run=11.0, climb=12.75, top=14.1, up=14.95, see=15.4, offer=16.0, huh=16.45, take=16.95, bow=17.4, notice=17.75, fall=18.3, thud=18.8,
         soul=19.2, down=19.75, grab=20.2, push=20.75, wake=21.0, thanks=21.4, end=22.4)

def X(t):
    """男の x"""
    if t < T['a']: return 300*t
    if t < T['b']: return 2000+300*(min(t, T['a_stop'])-T['a'])+300*max(0, t-T['a_go'])
    if t < T['c']: return 4030+300*(min(t, T['b_stop'])-T['b'])+300*max(0, t-T['b_go'])
    if t < T['run']: return 6000+300*(min(t, T['c_turn'])-T['c'])
    if t < T['climb']: k = (t-T['run'])/(T['climb']-T['run']); return lerp(6180, PX-78, k**1.25)
    if t < T['fall']: return PX-78
    if t < T['thud']: return lerp(PX-78, BODY, prog(t, T['fall'], T['thud']-T['fall']))
    if t < T['end']: return BODY
    return 300*(t-DUR)

# ---------------------------------------------------------------- 男の芝居
fl = dict(floor=FL)
def walk(t):
    x = X(t); f = x*2*math.pi/240; s, c_ = math.sin(f), math.cos(f)
    return pose(x, 1, torso=5, head=-2+2*c_, a1=(-30*s, -30*s+22), a2=(30*s, 30*s+22), l1=(27*s, 27*s-8-34*max(0, c_)), l2=(-27*s, -27*s-8-34*max(0, -c_)), **fl)
def run_(t):
    x = X(t); f = x*2*math.pi/560; s, c_ = math.sin(f), math.cos(f)
    return pose(x, 1, torso=20, head=-10, a1=(-62*s, -62*s+80), a2=(62*s, 62*s+80), l1=(18+52*s, 18+52*s-24-74*max(0, c_)), l2=(18-52*s, 18-52*s-24-74*max(0, -c_)), y=26*abs(c_), **fl)
def climb_(t):
    k = inout(prog(t, T['climb']+.06, T['top']-T['climb']-.06)); f = k*34; s = math.sin(f)
    return pose(PX-78, 1, torso=6, head=-26, a1=(128+26*s, 118+34*s), a2=(128-26*s, 118-34*s), l1=(72+26*s, -30+20*s), l2=(72-26*s, -30-20*s), floor=lerp(FL, CLING, k))
def cl(y=0, **k): return pose(PX-78, 1, floor=CLING+y, **k)
def shiver(p): return lambda t: dict(p, x=p['x']+math.sin(t*95)*4)
def at(p, tm): return dict(p, x=X(tm))
s_stop = pose(0, 1, torso=-2, head=-4, a1=(10, 34), a2=(-10, 14), l1=(7, 2), l2=(-9, -6), **fl)
s_chill = pose(0, 1, torso=8, head=12, a1=(34, 128), a2=(26, 118), l1=(6, -4), l2=(-4, -12), **fl)
s_back = pose(0, -1, torso=-4, head=0, a1=(22, 60), a2=(-20, 10), l1=(12, 2), l2=(-14, -8), **fl)
s_peer = pose(0, -1, torso=16, head=4, a1=(118, 172), a2=(-26, 6), l1=(16, 2), l2=(-16, -12), **fl)
s_leap = pose(0, -1, torso=-22, head=-12, a1=(122, 155), a2=(-95, -60), l1=(78, 40), l2=(-8, -28), y=90, **fl)
c_hug = cl(torso=2, head=-6, a1=(100, 84), a2=(82, 98), l1=(88, -18), l2=(62, -34))
c_down = cl(torso=-6, head=34, a1=(98, 82), a2=(80, 96), l1=(88, -18), l2=(62, -34))
c_shock = cl(torso=-14, head=-8, a1=(92, 74), a2=(150, 176), l1=(92, -14), l2=(50, -44))
c_pat = cl(torso=0, head=22, a1=(100, 84), a2=(-24, 6), l1=(88, -18), l2=(62, -34))
c_take = cl(torso=10, head=0, a1=(96, 90), a2=(88, 92), l1=(88, -18), l2=(62, -34))
c_bow = cl(torso=56, head=26, a1=(66, 86), a2=(60, 80), l1=(88, -18), l2=(62, -34))
c_oh = cl(torso=-8, head=40, a1=(60, 130), a2=(48, 122), l1=(30, -10), l2=(-10, -30))
f_fall = dict(cl(torso=-10, head=-10, a1=(150, 170), a2=(-140, -165), l1=(60, 20), l2=(-40, -60)))
def falling(t): k = prog(t, T['fall'], T['thud']-T['fall'])**1.7; return dict(f_fall, x=X(t), floor=lerp(CLING, FL, k), rot=lerp(0, 96, k))
g_flat = pose(BODY+30, -1, rot=-90, torso=0, head=0, a1=(148, 172), a2=(-24, -10), l1=(6, 4), l2=(-14, -10), **fl)
g_up = pose(BODY, 1, torso=-8, head=-8, a1=(152, 172), a2=(-150, -172), l1=(24, 6), l2=(-24, -10), y=70, **fl)
g_stand = pose(BODY, 1, torso=0, head=-4, a1=(16, 40), a2=(-10, 14), l1=(7, 2), l2=(-9, -6), **fl)
g_bow = pose(BODY, 1, torso=52, head=22, a1=(20, 24), a2=(12, 16), l1=(6, 0), l2=(-4, 0), **fl)
class Play:
    """Track と同じだが、ポーズの代わりに時刻の関数も置ける"""
    def __init__(s, k): s.k = k
    def at(s, t):
        cur = None
        for kt, p, d, e_ in s.k:
            if t < kt: break
            q = p(t) if callable(p) else p; cur = mix(cur, q, e_(prog(t, kt, d))) if d and cur else q
        return cur
sn = (.12, back)
sa, sb, sc_ = X(T['a_stop']), X(T['b_stop']), X(T['c_turn'])
def on(p, x): return dict(p, x=x)
MAN = Play([(0, walk, 0, out), (T['a_stop'], on(s_stop, sa), .12, out), (T['a_stop']+.12, shiver(on(s_chill, sa)), .1, out), (T['a_turn'], on(s_back, sa), *sn), (T['a_turn']+.3, on(s_peer, sa), *sn), (T['a_go'], walk, .14, out),
    (T['b'], walk, 0, out), (T['b_stop'], on(s_stop, sb), .1, out), (T['b_stop']+.08, shiver(on(s_chill, sb)), .1, out), (T['b_turn'], on(s_back, sb), *sn), (T['b_turn']+.24, on(s_peer, sb), *sn), (T['b_go'], walk, .14, out),
    (T['c'], walk, 0, out), (T['c_turn'], on(s_back, sc_), .08, back), (T['shock'], on(s_leap, sc_+30), .1, out), (T['run'], run_, .12, out), (T['climb'], climb_, .1, out),
    (T['top'], c_hug, .12, out), (T['top']+.3, c_down, *sn), (T['see']+.02, shiver(c_shock), *sn), (T['huh'], c_take, .16, inout), (T['huh']+.16, c_pat, *sn), (T['take'], c_take, *sn),
    (T['bow'], c_bow, .13, out), (T['notice'], c_oh, *sn), (T['fall'], falling, .08, out), (T['thud'], g_flat, 0, out), (T['wake'], g_up, .12, out), (T['wake']+.22, g_stand, .12, inout),
    (T['thanks'], g_bow, .13, out), (T['thanks']+.42, g_stand, *sn), (T['end']-.22, on(g_stand, BODY), .1, out), (T['end'], walk, 0, out)])

# ---------------------------------------------------------------- 死神
RU, RL = 112, 104
def reach(dx, dy):
    """肩から見た手先 (前が +x、下が +y) を角度に直す"""
    d = clamp(math.hypot(dx, dy), 14, (RU+RL)*.998); a = math.degrees(math.atan2(dx, dy))
    A = math.degrees(math.acos(clamp((RU*RU+d*d-RL*RL)/(2*RU*d), -1, 1))); B_ = math.degrees(math.acos(clamp((RL*RL+d*d-RU*RU)/(2*RL*d), -1, 1)))
    return a-A, a+B_
def rp(lean=0, a1=(20, 60), a2=(30, 92), sc=6, sx=1, sy=1, eye=1, blush=0, lamp=0, bib=0, scv=1, look=0):
    return dict(lean=lean, a1u=a1[0], a1l=a1[1], a2u=a2[0], a2l=a2[1], sc=sc, sx=sx, sy=sy, eye=eye, blush=blush, lamp=lamp, bib=bib, scv=scv, look=look)
def rmix(a, b, k): return {n: lerp(a[n], b[n], k) for n in a}
r_idle = rp(); r_low = rp(sy=.02, sx=1.3)
r_pick = rp(lean=34, a1=(-8, -24), a2=(-30, 10), sc=-18)
r_hold = rp(a1=(48, 128), look=4)
r_call = rp(lean=10, a1=(78, 92), a2=(-20, 40), sc=-14, blush=1)
r_lamp = rp(sx=.6, sy=1.16, a1=(6, 2), a2=(14, 166), sc=0, eye=0, lamp=1)
r_phew = rp(lean=-4, a1=(60, 168), a2=(10, 70), sc=4, blush=1)
r_jizo = rp(sx=.86, sy=.5, a1=(38, 142), a2=(34, 138), eye=0, bib=1, scv=0)
r_froz = rp(lean=22, a1=(94, 98), a2=(-70, -30), sc=-34, eye=1.35)
r_chase = rp(lean=36, a1=(104, 112), a2=(-60, -20), sc=-52, blush=1)
r_up = rp(lean=0, a1=(14, 40), a2=(-52, -22), sc=-34)
r_offer = rp(lean=7, a1=(82, 88), a2=(-56, -24), sc=-40, blush=1)
r_oops = rp(lean=16, a1=(98, 80), a2=(-60, -30), scv=0, eye=1.35)
r_grab = rp(lean=14, a1=(118, 124), a2=(104, 116), scv=0)
r_push = rp(lean=34, a1=(48, 44), a2=(40, 36), scv=0)
r_wave = lambda t: rp(lean=-2, a1=(142, 172+24*math.sin((t-T['thanks'])*17)), a2=(12, 40), scv=0, blush=1, eye=0)
r_fine = rp(lean=0, a1=(16, 40), a2=(10, 34), scv=0)
class RPlay(Play):
    def at(s, t):
        cur = None
        for kt, p, d, e_ in s.k:
            if t < kt: break
            q = p(t) if callable(p) else p; cur = rmix(cur, q, e_(prog(t, kt, d))) if d and cur else q
        return cur
REA = RPlay([(0, r_low, 0, out), (T['rise'], r_idle, .32, back), (T['pick'], r_pick, .16, out), (T['hold'], r_hold, *sn), (T['hold']+.36, r_call, *sn),
    (T['a'], r_call, 0, out), (T['a_hide'], r_lamp, .1, back), (T['a_go']+.1, r_phew, .14, back), (T['b'], r_call, 0, out), (T['b_hide'], r_jizo, .1, back), (T['b_go']+.12, r_phew, .14, back),
    (T['c'], r_call, 0, out), (T['c_turn'], r_froz, .05, out), (T['c_try'], r_lamp, .42, inout), (T['shock']+.12, r_froz, .1, back), (T['run'], r_chase, .14, out),
    (T['climb']+.1, r_up, .2, out), (T['offer'], r_offer, .16, back), (T['take']+.12, r_up, *sn), (T['notice']+.12, r_oops, *sn), (T['down'], r_fine, 0, out), (T['grab'], r_grab, .1, out), (T['push'], r_push, .13, out),
    (T['wake']+.1, r_fine, *sn), (T['thanks']+.05, r_wave, .14, out)])
def rpos(t):
    """死神の (x, 足元 y, 向き)"""
    hov = math.sin(t*4)*7-16
    if t < T['a']: return -20+70*prog(t, T['pick'], .15)-40*prog(t, T['hold'], .15), FL+hov*prog(t, T['rise']+.2, .2), 1
    if t < T['b']: return X(min(t, T['a_go']))-430+(0 if t < T['a_go'] else 120*(t-T['a_go'])), FL+(hov if t < T['a_hide'] or t > T['a_go']+.1 else 0), 1
    if t < T['c']: return X(min(t, T['b_go']))-400+(0 if t < T['b_go'] else 120*(t-T['b_go'])), FL+(hov if t < T['b_hide'] or t > T['b_go']+.12 else 0), 1
    if t < T['run']: return sc_-490+300*min(0, t-T['c_turn']), FL-16+(math.sin(t*13)*3 if t < T['c_try'] else 14*prog(t, T['c_try'], .4)), 1
    if t < T['climb']+.3: return X(t)-lerp(490, 530, prog(t, T['run'], .5)), FL-60+math.sin(t*14)*16, 1
    if t < T['down']-.4: k = out(prog(t, T['up'], .5)); return PX+338, lerp(PTOP+1500, PTOP+545, k)+math.sin(t*3)*12, -1
    k = out(prog(t, T['down'], .4)); return BODY+215+135*inout(prog(t, T['wake']+.02, .2)), lerp(FL-1500, FL, k)+hov, -1
def wallet(c, x, y, rot=0, s=1.):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s); rect(c, -42, -30, 84, 60, WHITE, r=10); rect(c, -42, -30, 84, 26, V, r=10); rect(c, -42, -30, 84, 60, D, r=10, stroke=8); circ(c, 14, -2, 9, D); c.restore()
def reaper(c, x, y, face, p, t, hold=None):
    """ずきんの死神。足は無く、すその波で浮いている"""
    c.save(); c.translate(x, y); c.scale(face, 1); c.rotate(p['lean']); sx, sy = p['sx'], p['sy']
    pt = P(INK); sh = (0, -372*sy)
    def arm(n, back_):
        o = (sh[0]+(-22 if back_ else 14)*sx, sh[1]+14); a, b_ = math.radians(p[n+'u']), math.radians(p[n+'l']); k = 1 if sy > .75 else .62
        e_ = (o[0]+math.sin(a)*RU*k, o[1]+math.cos(a)*RU*k); h = (e_[0]+math.sin(b_)*RL*k, e_[1]+math.cos(b_)*RL*k); return o, e_, h
    def draw_arm(q): capsule(c, q[0], q[1], 30, 27, pt); capsule(c, q[1], q[2], 27, 34, pt); circ(c, q[2][0]+(q[2][0]-q[1][0])*.2, q[2][1]+(q[2][1]-q[1][1])*.2, 19, WHITE); circ(c, q[2][0]+(q[2][0]-q[1][0])*.2, q[2][1]+(q[2][1]-q[1][1])*.2, 19, INK, stroke=6)
    a1, a2 = arm('a1', False), arm('a2', True)
    if p['scv'] > .5:                # 大鎌
        h = a2[2]; c.save(); c.translate(*h); c.rotate(p['sc']); poly(c, [(0, 250), (0, -372)], D, stroke=17, close=False); poly(c, [(0, 250), (0, -372)], INK, stroke=11, close=False)
        q = skia.Path(); q.moveTo(-26, -372); q.cubicTo(80, -432, 210, -392, 262, -262); q.cubicTo(190, -340, 90, -352, -20, -330); q.close(); c.drawPath(q, P(WHITE)); c.drawPath(q, P(INK, stroke=9))
        if p['lamp'] > .05:
            g_ = p['lamp']; poly(c, [(236, -262), (290, -262), (400, -h[1]), (120, -h[1])], WHITE, a=.34*g_); rect(c, 232, -292, 62, 38, INK, r=10); circ(c, 263, -248, 25*g_, WHITE)
        c.restore()
    draw_arm(a2)
    # 衣
    hem = [(lerp(-122, 128, k/10)*sx*(1.02 if sy > .75 else 1.2), (0 if k % 2 else -34)*min(1, sy*1.2)+math.sin(t*6+k)*7*(p['lean'] != 0)) for k in range(11)]
    q = skia.Path(); q.moveTo(-60*sx, sh[1]-6); q.cubicTo(-96*sx, sh[1]*.6, -100*sx, sh[1]*.3, *hem[0])
    for w in hem[1:]: q.lineTo(*w)
    q.cubicTo(104*sx, sh[1]*.3, 92*sx, sh[1]*.6, 62*sx, sh[1]-6); q.close(); c.drawPath(q, pt)
    # 頭: 少し後ろへとがったずきんと、白い顔
    c.save(); c.translate(4, sh[1]-92*min(1, sy*1.35)); c.rotate(p['look'])
    q = skia.Path(); q.moveTo(-66, 96); q.cubicTo(-104, 20, -92, -66, -58, -98); q.quadTo(-70, -118, -104, -128); q.quadTo(-20, -138, 34, -84); q.cubicTo(88, -34, 84, 40, 58, 96); q.close(); c.drawPath(q, pt)
    c.drawOval(skia.Rect.MakeLTRB(-34, -58, 64, 56), P(WHITE))
    for ex in (0, 38):
        if p['eye'] > .5: s = p['eye']; c.drawOval(skia.Rect.MakeLTRB(ex-10*s, -14-15*s, ex+10*s, -14+15*s), pt)
        else: poly(c, [(ex-11, -12), (ex+11, -12)], INK, stroke=7, close=False)
    if p['blush'] > .4: 
        for ex in (-14, 50): c.drawOval(skia.Rect.MakeLTRB(ex-11, 10, ex+11, 24), P(L))
    if p['eye'] > 1.2: c.drawOval(skia.Rect.MakeLTRB(10, 16, 30, 40), pt)
    else: poly(c, [(12, 26), (28, 26)], INK, stroke=6, close=False)
    c.restore()
    if p['bib'] > .4: q = skia.Path(); q.moveTo(-44, sh[1]-14); q.lineTo(56, sh[1]-14); q.quadTo(70, sh[1]+70, 6, sh[1]+78); q.quadTo(-56, sh[1]+70, -44, sh[1]-14); c.drawPath(q, P(M)); c.drawPath(q, P(WHITE, stroke=6))
    draw_arm(a1)
    if hold: hold(c, a1[2])
    c.restore()
def jizo(c, x):
    for r_, col in ((0, 0xFFDDD6EE),):
        rect(c, x-46, FL-30, 92, 30, 0xFFB9ADD8, r=6); q = skia.Path(); q.moveTo(x-34, FL-28); q.lineTo(x-42, FL-120); q.quadTo(x, FL-176, x+42, FL-120); q.lineTo(x+34, FL-28); q.close(); c.drawPath(q, P(col)); circ(c, x, FL-186, 44, col)
        for ex in (-6, 20): poly(c, [(x+ex-8, FL-190), (x+ex+8, FL-190)], M, stroke=6, close=False)
        q = skia.Path(); q.moveTo(x-36, FL-146); q.lineTo(x+36, FL-146); q.quadTo(x+46, FL-88, x, FL-82); q.quadTo(x-46, FL-88, x-36, FL-146); c.drawPath(q, P(M))
def soul(c, x, y, t, k=1., sq=1.):
    c.save(); c.translate(x, y); c.scale(k*sq, k/sq); q = skia.Path(); w = [math.sin(t*7+i*.9)*18*(i/5) for i in range(6)]
    q.moveTo(-58, -178); q.cubicTo(-74, -100, -58, -40, -20+w[3], 30); q.quadTo(-6+w[4], 74, w[5]-34, 112); q.quadTo(40+w[4], 90, 34+w[3], 26); q.cubicTo(62, -40, 74, -100, 58, -178); q.quadTo(0, -232, -58, -178); q.close()
    for col, st in ((M, 16), (WHITE, 0)):
        c.drawPath(q, P(col, stroke=st)); circ(c, 0, -276, 50, col, stroke=st)
        for s in (-1, 1): capsule(c, (s*50, -168), (s*96, -96+math.sin(t*7+s)*12), 22+st/2, 16+st/2, P(col))
    circ(c, 0, -276, 50, WHITE); c.drawPath(q, P(WHITE))
    for ex in (-18, 18): poly(c, [(ex-9, -280), (ex, -274), (ex+9, -280)], M, stroke=6, close=False)
    c.drawOval(skia.Rect.MakeLTRB(-48, -372, 48, -344), P(M, stroke=18)); c.drawOval(skia.Rect.MakeLTRB(-48, -372, 48, -344), P(WHITE, stroke=9)); c.restore()

# ---------------------------------------------------------------- 町
def hsh(i, k=0): return random.Random(i*977+k*31+5)
def lamp_post(c, x):
    rect(c, x-9, FL-640, 18, 640, C3); q = skia.Path(); q.moveTo(x, FL-630); q.quadTo(x+6, FL-700, x+120, FL-690); c.drawPath(q, P(C3, stroke=17)); rect(c, x-20, FL-34, 40, 34, C3, r=5)
    poly(c, [(x+92, FL-676), (x+150, FL-676), (x+270, FL), (x-30, FL)], WHITE, a=.30); rect(c, x+88, FL-706, 68, 34, C3, r=10); circ(c, x+122, FL-668, 22, WHITE)
def town(c, cx, cy, z, t):
    c.drawColor(SKY)
    hw = 560/z+40
    def layer(f, fy): c.save(); c.translate(cx*(1-f), (cy-960)*(1-fy)); return cx*f-hw, cx*f+hw
    layer(0, .12); r = random.Random(12)      # 空
    c.save(); c.translate(-540, 0)
    rect(c, -400, -1400, 1900, 1550, SKY2); poly(c, [(x, 150+math.sin(x*.01)*26) for x in range(-400, 1501, 40)]+[(1500, 100), (-400, 100)], SKY2)
    for i in range(46):
        x, y, s = r.uniform(-100, 1180), r.uniform(-520, 640), r.uniform(4, 9); tw = .55+.45*math.sin(t*LOOP*r.choice((12, 16, 22))+i)
        if i % 5 == 0: poly(c, [(x, y-s*2.6), (x+s*.6, y-s*.6), (x+s*2.6, y), (x+s*.6, y+s*.6), (x, y+s*2.6), (x-s*.6, y+s*.6), (x-s*2.6, y), (x-s*.6, y-s*.6)], WHITE, a=tw)
        else: circ(c, x, y, s*.7, WHITE, a=tw)
    circ(c, 772, 310, 196, WHITE, a=.25); circ(c, 772, 310, 160, WHITE); 
    for x, y, q in ((716, 268, 30), (812, 352, 40), (806, 232, 18), (722, 372, 16)): circ(c, x, y, q, 0xFFE7DEFA)
    c.restore(); c.restore()
    a, b_ = layer(.35, .55)                   # 遠い町
    for i in range(int(a//230)-1, int(b_//230)+2):
        r = hsh(i); h = r.randint(180, 520); x = i*230; rect(c, x, 1330-h, 232, 2000, C1)
        for k in range(3):
            if r.random() < .6: rect(c, x+34+k*62, 1330-h+44+r.randint(0, 2)*66, 26, 34, SKY if r.random() < .6 else WHITE)
    c.restore()
    a, b_ = cx-hw, cx+hw                       # 家並み
    for i in range(int(a//620)-1, int(b_//620)+2):
        r = hsh(i, 3); x = i*620+r.randint(-20, 20); w, h = r.randint(430, 520), r.randint(470, 640); rect(c, x+30, FL-h, w, h, C2); poly(c, [(x-22, FL-h+4), (x+30+w*.3, FL-h-130), (x+30+w*.7, FL-h-130), (x+w+82, FL-h+4)], C3)
        for k in range(2):
            lit = r.random() < .5; wx = x+90+k*190; rect(c, wx, FL-h+56, 110, 92, WHITE if lit else C1, a=.9 if lit else 1); rect(c, wx+51, FL-h+56, 8, 92, C3)
    rect(c, a, FL-268, b_-a, 268, C1); rect(c, a, FL-284, b_-a, 24, C3)      # ブロック塀
    for n in range(4):
        y = FL-262+n*66; rect(c, a, y+60, b_-a, 5, C2)
        for i in range(int(a//130)-1, int(b_//130)+2): rect(c, i*130+(65 if n % 2 else 0), y, 5, 62, C2)
    for i in range(int(a//900)-1, int(b_//900)+2): 
        if abs(i*900+840-PX) > 700: lamp_post(c, i*900+840)
    for x in (3560, 3665, 3770): 
        if a < x < b_: jizo(c, x)
    if b_ > PX-900:                           # 行き止まりと電柱
        rect(c, PX+330, FL-1250, 1400, 1250, C3)
        for n in range(16):
            for k in range(8): rect(c, PX+346+k*150-(n % 2)*70, FL-1236+n*78, 136, 64, C2)
        rect(c, PX+314, FL-1286, 1400, 44, M)
        for y, w in ((PTOP+120, 330), (PTOP+230, 260)):
            for sg in (-1, 1): 
                q = skia.Path(); q.moveTo(PX+sg*(w-40), y-34); q.quadTo(PX+sg*(w-40)-700, y+190, PX+sg*(w-40)-2100, y-60); c.drawPath(q, P(D, stroke=5))
            rect(c, PX-w, y, 2*w, 22, D, r=6)
            for k in (-1, -.45, .45, 1): rect(c, PX+k*(w-26)-10, y-34, 20, 36, WHITE, r=6)
        rect(c, PX-23, PTOP, 46, FL-PTOP, D); rect(c, PX-15, PTOP+8, 11, FL-PTOP, V)
        for k in range(13): sg = 1 if k % 2 else -1; rect(c, PX+(14 if sg > 0 else -60), PTOP+640+k*180, 46, 10, D, r=5)
        rect(c, PX+18, PTOP+330, 66, 116, M, r=14); rect(c, PX+18, PTOP+330, 66, 116, D, r=14, stroke=7)
def road(c, a, b_):
    rect(c, a, FL, b_-a, 2400, D); rect(c, a, FL, b_-a, 30, V)
    for i in range(int(a//240)-1, int(b_//240)+2): rect(c, i*240, FL+150, 140, 22, V, r=5); rect(c, i*240+90, FL+330, 170, 26, V, r=5)
    for i in range(int(a//97)-1, int(b_//97)+2): r = hsh(i, 9); rect(c, i*97, FL+60+r.randint(0, 560), r.randint(16, 40), 10, 0xFF3A2068, r=5)

# ---------------------------------------------------------------- 場面
LOOP = 2*math.pi/DUR
def lines(c, x, y, n, r0, r1, col, k, a0=0, a1_=360, w=12):
    for i in range(n): a = math.radians(a0+(a1_-a0)*i/(n-1 if a1_-a0 < 360 else n)); poly(c, [(x+math.cos(a)*r0*k, y+math.sin(a)*r0*k), (x+math.cos(a)*r1*k, y+math.sin(a)*r1*k)], col, stroke=w, close=False)
def note(c, x, y, s, a): c.save(); c.translate(x, y); c.scale(s, s); c.rotate(8); circ(c, -10, 24, 15, V, a); poly(c, [(2, 22), (2, -34), (28, -22)], V, a, 9, close=False); c.restore()
def scene(c, t):
    cx, cy, z = cam(t); town(c, cx, cy, z, t); road(c, cx-600/z, cx+600/z)
    man = MAN.at(t); rx, ry, rf = rpos(t); rea = REA.at(t)
    show_r = T['rise'] <= t < T['climb']+.3 or T['up'] <= t < T['thud'] or T['down'] <= t < T['end']
    has = T['pick']+.14 <= t < T['take']+.06
    # 財布 (落ちるまで / 道の上)
    def pocket(c, j): 
        h, s_ = j['hip'], j['sh']; k = out(prog(t, .1, .35)) if t < 5 else 0
        wallet(c, h[0]-34*man['face'], h[1]-22-26*k, -14, .72)
    if T['drop'] <= t < T['pick']+.14:
        hx, hy = X(T['drop'])-34, FL-330; k = prog(t, T['drop'], T['land']-T['drop']); b2 = prog(t, T['land'], .2)
        wallet(c, lerp(hx, 118, k), lerp(hy, FL-32, k*k)-46*4*b2*(1-b2), 360*k-14+14*k, .85)
    def hold(c, h):
        if has and not (T['a_hide'] <= t < T['a_go']+.1 or T['b_hide'] <= t < T['b_go']+.12 or T['c_try']+.2 <= t < T['shock']+.12): wallet(c, h[0]+34, h[1]-16, -rea['lean'], .95)
    if show_r and t < T['fall']+10: 
        c.save()
        c.clipRect(skia.Rect.MakeLTRB(-2000, -3000, 20000, FL+4))
        if t < T['rise']+.32: k = prog(t, T['rise'], .3); c.drawOval(skia.Rect.MakeLTRB(rx-190*k, FL-14, rx+190*k, FL+16), P(INK, .8))
        reaper(c, rx, ry, rf, rea, t, hold); c.restore()
    # 本体と魂
    if T['soul'] <= t < T['push']+.14:
        k = out(prog(t, T['soul'], .75)); sx, sy = BODY-20+math.sin(t*3.2)*16*k, lerp(FL-10, FL-330, k)-26*math.sin(max(0, t-T['soul']-.5)*4)*0
        if t >= T['grab']: g_ = out(prog(t, T['grab'], .1)); sx += 34*g_+math.sin(t*50)*5*(t < T['push']); sy += 30*g_
        if t >= T['push']: q = prog(t, T['push'], .13)**1.4; sx, sy = lerp(sx, BODY-10, q), lerp(sy, FL+40, q)
        kk = lerp(.3, 1.08, k)*(1-.55*prog(t, T['push'], .13)); poly(c, [(BODY-10, FL-44), (sx, sy+60)], WHITE, a=.6, stroke=10, close=False); soul(c, sx, sy, t, kk, 1+.18*math.sin(t*50)*(T['grab'] < t < T['push']))
    def front(c, j):
        if T['take']+.06 <= t < T['thud']: h = j['a1h']; wallet(c, h[0]+22, h[1]-8, 0, .9)
    pk = pocket if (t < T['drop'] or t >= T['wake']) else None
    j = figure(c, man, V, behind=pk, front=front)
    if T['thud'] <= t < T['wake']: wallet(c, BODY-330, FL-28, 8, .85)
    fx(c, t, j, rx, ry, rea)
def fx(c, t, j, rx, ry, rea):
    hd = j['head']
    # 鼻歌 (終わりと始まりでつながる)
    u = t if t < 1.6 else t-DUR if t >= T['end'] else None
    if u is not None:
        for i in range(-2, 4):
            v = (u-i*.42)/.8
            if 0 < v < 1: note(c, hd[0]+76+(i % 2)*34-v*60, hd[1]-70-v*110, 1.15, math.sin(math.pi*v)**.5)
    # 寒気
    for t0 in (T['a_stop']+.12, T['b_stop']+.08):
        k = prog(t, t0, .1)
        if 0 < k and t < t0+.3:
            for s in (-1, 1):
                x = hd[0]+s*88; poly(c, [(x+s*o, hd[1]-40+n*26) for n, o in enumerate((0, 16, 0, 16, 0))], V, stroke=9, close=False)
    bang(c, sa+70, 720, '?', t, T['a_turn']+.32, V, .5); bang(c, sb+70, 720, '?', t, T['b_turn']+.26, V, .5)
    # 気まずい沈黙の「…」と汗
    for i in range(3):
        k = back(prog(t, T['c_turn']+.24+i*.16, .1))
        if k > 0 and t < T['c_try']+.1: circ(c, (sc_+rx)/2+40+i*56, 660, 13*k, V)
    v = prog(t, T['c_turn']+.3, .6)
    if 0 < v < 1: x, y = rx+130, FL-560+v*150; q = skia.Path(); q.moveTo(x, y-30); q.quadTo(x+24, y+6, x, y+16); q.quadTo(x-24, y+6, x, y-30); c.drawPath(q, P(WHITE)); c.drawPath(q, P(V, stroke=6))
    bang(c, sc_+90, 640, '!?', t, T['shock'], V, .5)
    if T['hold'] <= t < T['a']: k = back(prog(t, T['hold']+.04, .14)); lines(c, 128, FL-420, 7, 74, 108, WHITE, k*(1-prog(t, T['hold']+.42, .12)), -160, -20, 10)
    # 走る土けむりと風
    if T['run'] <= t < T['climb']+.3:
        for i in range(12):
            t0 = T['run']+i*.15; u = t-t0
            if 0 <= u < .4 and t0 < T['climb']: x = X(t0)-40; circ(c, x-60*u, FL-22-60*u, 16+70*u, WHITE, a=.8*(1-u/.4)); circ(c, x-70-90*u, FL-14-30*u, 10+44*u, L, a=1-u/.4)
        x0 = cam(t)[0]; r = random.Random(3)
        if t < T['climb']:
            for i in range(11): y, l, sp = r.uniform(300, 1330), r.uniform(120, 380), r.uniform(500, 1500); x = x0+560-((t*sp*1.4+i*260) % 1500); rect(c, x, y, l, 7, WHITE, r=3, a=.55)
    # 電柱の上
    if T['top']+.1 <= t < T['up']:
        for i in range(3):
            v = (t-T['top']-.1-i*.24)/.4
            if 0 < v < 1: circ(c, hd[0]-80-60*v, hd[1]+10-30*v, 12+18*v, WHITE, a=1-v)
    bang(c, PX-190, PTOP-70, '!?', t, T['see'], V, .55); bang(c, PX-190, PTOP-60, '?', t, T['huh']+.16, V, .4)
    if T['offer']+.08 <= t < T['take']: k = back(prog(t, T['offer']+.08, .15)); lines(c, PX+116, PTOP+160, 10, 72, 106+10*math.sin(t*16), WHITE, k, 0, 360, 10)
    if T['notice']+.1 <= t < T['fall']:
        for i in range(3):
            k = back(prog(t, T['notice']+.1+i*.1, .08)); circ(c, PX-240+i*46, PTOP-40, 11*k, V) if k > 0 else None
    # 落ちる線・着地
    if T['fall']+.05 <= t < T['thud']:
        for i in range(5): x = X(t)-110+i*55; rect(c, x, hd[1]-520-(i % 2)*90, 9, 330, WHITE, r=4, a=.7)
    u = t-T['thud']
    if 0 <= u < .7:
        for i in range(12): s = -1 if i % 2 else 1; k = out(u/.7); n = i//2; circ(c, BODY+s*(120+(50+n*52)*k), FL-22-(18+n*14)*k, (66-n*6)*(1-k*.6), WHITE if n % 2 else L, a=1-max(0, u-.4)/.3)
    u = t-T['push']-.12
    if 0 <= u < .3: lines(c, BODY-10, FL-60, 9, 120+260*u, 175+330*u, WHITE, 1, -180, 0, 13)
    if T['wake']+.05 <= t < T['wake']+.4: lines(c, hd[0], hd[1], 9, 92, 128, WHITE, back(prog(t, T['wake']+.05, .12)), -190, 10, 10)

# ---------------------------------------------------------------- カメラ
def cam(t):
    n = 1.32
    if t < T['a']:
        k = inout(prog(t, .72, .75)); z = lerp(1.5, n, k); return lerp(X(t)+20, 170, k), lerp(1060, 1000, k), z
    if t < T['b']: s = 2000+300*(min(t, T['a_stop'])-T['a']); return s-190, 940, 1.08
    if t < T['c']: s = 4030+300*(min(t, T['b_stop'])-T['b']); return s-262, 940, 1.08
    if t < T['run']: k = inout(prog(t, T['c_turn']+.15, .7)); s = X(min(t, T['c_turn'])); return s-lerp(215, 232, k), lerp(940, 1000, k), lerp(1.08, 1.24, k)*(1-.1*out(prog(t, T['shock'], .1)))
    if t < T['climb']+.02: k = out(prog(t, T['run'], .3)); return X(t)-lerp(232, 222, k), lerp(1000, 940, k), lerp(1.116, 1.0, k)
    if t < T['fall']:
        k = inout(prog(t, T['climb']+.06, T['top']-T['climb'])); y = lerp(940, PTOP+280, k); m = inout(prog(t, T['up']-.15, .4)); q = out(prog(t, T['offer'], .2)); w = out(prog(t, T['notice'], .15))
        return lerp(lerp(PX-300, PX-20, k), PX+92, m), y+10*m, lerp(1., 1.14, k)+.12*q-.06*w
    if t < T['end']:
        k = prog(t, T['fall']+.03, T['thud']-T['fall']-.02)**1.6; return lerp(PX+92, BODY+10, k)+130*inout(prog(t, T['wake'], .3)), lerp(PTOP+290, 960, k), lerp(1.2, 1.15, k)+.12*inout(prog(t, T['soul'], .5))-.06*inout(prog(t, T['wake'], .2))
    return X(t)+20, 1060, 1.5
SHAKES = [(T['climb']+.02, 24, 10), (T['thud'], 62, 6.5), (T['push']+.12, 20, 11), (T['shock'], 12, 12), (T['a_hide']+.06, 5, 14), (T['b_hide']+.06, 8, 13)]
CUTS = (T['a'], T['b'], T['c'], T['end'])
def shake(t): return sum(A*math.exp(-(t-s)*k)*math.cos((t-s)*62) for s, A, k in SHAKES if s <= t < s+1.2)
def smear(t):
    v = sum(A*.42*math.exp(-(t-s)*k*1.1) for s, A, k in SHAKES if s <= t < s+.6 and A > 20)
    if any(abs(t-x) < .02 for x in CUTS) or t < .02 or t > DUR-.02: return v
    return max(v, min(40, max(0, abs(cam(t+.008)[1]-cam(t-.008)[1])-3)*.4))
def paint(c, t):
    v = smear(t); x, y, z = cam(t)
    if v > .6: p = skia.Paint(); p.setImageFilter(skia.ImageFilters.Blur(.01, v, skia.TileMode.kClamp)); c.saveLayer(None, p)
    c.save(); c.translate(W/2, H/2+shake(t)); c.scale(z, z); c.translate(-x, -y); scene(c, t); c.restore()
    if v > .6: c.restore()
HOT = [(0, 1.5, 4), (1.48, 1.9, 8), (2.12, 3.1, 8), (3.2, 4.6, 4), (4.6, 5.45, 8), (5.75, 7.1, 4), (7.1, 7.85, 8), (8.15, 9.1, 4), (9.1, 9.25, 10), (9.98, 10.5, 5), (10.58, 12.75, 10), (12.75, 14.3, 7), (14.4, 14.6, 7), (14.93, 15.7, 8), (15.98, 17.2, 7), (17.38, 18.0, 8), (18.28, 19.2, 14), (19.7, 20.15, 26), (20.15, 20.35, 8), (20.7, 20.98, 14), (20.98, 21.3, 24), (21.4, 23.4, 4)]
if __name__ == '__main__': run(paint, DUR, HOT, sys.argv[1:], SKY)
