"""前半: 誕生から結婚まで"""
from base import *
father, mother = Who(DAD), Who(MOM, 'f', scale=.94)
def hero(age, **k): return Who(HERO, 'm', age)(**k)
def wphase(x, who): return x/(250*who.s)
def walker(c, who, x, y, face=1, amp=1., front=None, behind=None, **k): return fig(c, who, x, y, wk(wphase(x, who)*face, face, amp, **k), front, behind)
def pw(t, *pts):
    """折れ線 (時刻, 値)。間はなめらか"""
    for (a, u), (b, v) in zip(pts, pts[1:]):
        if t < b: return lerp(u, v, inout(prog(t, a, b-a)))
    return pts[-1][1]
def lin(t, *pts): return float(np.interp(t, [p[0] for p in pts], [p[1] for p in pts]))

def title(c, t, d):
    c.drawColor(0xFF14161C); b = (t % 1.0); pul = math.exp(-b*7)+.75*math.exp(-max(0, b-.28)*8)*(b > .28); a = prog(t, .4, 1.2)
    glow(c, 960, 520, 300+90*pul, 0xFFE5583A, (.35+.4*pul)*a); circ(c, 960, 520, 15+7*pul, 0xFFFFD9C6, a)
    k = prog(t, 3.0, 1.2)*(1-prog(t, 7.4, .8)); 
    with fade(c, k, 14*(1-prog(t, 3.0, 1.2))): text(c, '人の一生', 960, 740, 92, WHITE, 1, gap=34); 
    f = prog(t, d-.55, .55)
    if f > 0: circ(c, 960, 520, 1300*f**2, WHITE)

def _corridor(c, t, d, second):
    c.drawColor(0xFFE4ECEA); rect(c, 0, 560, 1920, 14, 0xFFC3D3CF); rect(c, 0, 574, 1920, GT-574, 0xFFD6E2DF); rect(c, 0, GT, 1920, 300, 0xFFB4C4C0); rect(c, 0, GT, 1920, 10, 0xFF9FB2AD)
    for x in (110, 1690): window(c, x, 250, 190, 250, 0xFF36436A); circ(c, x+130, 310, 26, 0xFFF6EFC8); frame_(c, x, 250, 190, 250)
    cry = 5.9 if second else 7.4; hh = 1.2+t*(1.4 if t < cry else 0)+(cry*0 if t < cry else cry*1.4); clock(c, 960, 250, 74, hh)
    op = back(prog(t, cry+1.5, .25)); on = t < cry
    if op > .1: poly(c, [(1240, GT), (1460, GT), (1300-200, 1080), (800, 1080)], 0xFFFFF2CF, a=.7*op)
    door(c, 1350, GT, 230, 480, op, 0xFF9DB8B4); rect(c, 1270, 290, 160, 50, INK, r=12); rect(c, 1278, 298, 144, 34, 0xFFE8493A if on else 0xFF59605F, r=8)
    if on: glow(c, 1350, 315, 150, 0xFFFF6A50, .35)
    shadow(c, 340, 740, FL-2); rect(c, 330, FL-106, 420, 24, 0xFF6F8F8A, r=8); [rect(c, x, FL-86, 16, 86, 0xFF58736F) for x in (360, 704)]; rect(c, 330, FL-228, 420, 60, 0xFF7E9F9A, r=10)
    main = hero(31) if second else father
    # 行ったり来たり
    def pace(u, x0=800, x1=1180, v=300): 
        p = 2*(x1-x0)/v; q = (u % p)/p; x = x0+(x1-x0)*(q*2 if q < .5 else 2-q*2); return x, 1 if q < .5 else -1, u*v
    jump = lambda t0, x, face: Play((0, ps(face, torso=2, a1=(12, 20))), (t0, ps(face, torso=-10, head=-14, a1=(150, 172), a2=(-150, -172), l1=(30, 0), l2=(-30, -20)), .12, out)).at(t)
    def reaction(who, x, face, old=0):
        u = t-cry; y = 0
        if u < 1.35: y = max(0, abs(math.sin(u*math.pi/.45))*74*(1-.12*old*4)); p = jump(cry+.04, x, face)
        else: x = lerp(x, 1345, prog(u, 1.7, 1.15)); p = rn(x/(520*who.s), 1) if u > 1.7 and not old else wk(x/(250*who.s), 1); 
        if u > 2.8: return
        fig(c, who, x, FL-y, p, g=FL)
    if second:
        gp = father(age=66, old=.75)
        if t < 2.6: fig(c, gp, 540, FL, Play((0, ps(1, torso=2, a1=(40, 70), a2=(30, 60), **SITC)), (1.6, ps(1, torso=0, head=-10, a1=(40, 70), a2=(30, 60), **SITC), *sn), (2.3, ps(1, torso=20, a1=(40, 60), l1=(60, -10), l2=(50, -20)), .25, inout)).at(t))
        elif t < cry: u = t-2.6; x, f, s = pace(max(0, t-.32)); k = inout(prog(u, 0, .7)); xx = lerp(560, x-150*f, k); fig(c, gp, xx, FL, wk(s/(250*gp.s), f if k > .9 else 1))
        else: x, f, _ = pace(cry); reaction(gp, x-150*f, 1, 1)
    if t < cry and (second or not 4.6 < t < 6.5):
        u = t if t < 4.6 or second else t-1.9; x, f, s = pace(u, v=300+30*u); x, f, s = pace(u); walkp = wk(s/(250*main.s), f, 1.05, torso=10, head=10, a1=(20, 80), a2=(-26, -60)); fig(c, main, x, FL, walkp)
        tear(c, x+f*-10+46, FL-430+((t*70) % 40), .8, .8) if int(t*1.4) % 3 == 0 else None
    elif t < cry:                                   # 座ってもまた立つ
        x0, _, _ = pace(4.6); k = inout(prog(t, 4.6, .35)); x = lerp(x0, 640, k) if t < 5.6 else lerp(640, x0, inout(prog(t, 6.1, .4)))
        p = Play((0, wk(x/(250*main.s), -1)), (4.95, ps(1, torso=22, head=8, a1=(56, 76+0), a2=(50, 70), **SITC), .14, out), (5.35, lambda q: ps(1, torso=22, head=8, a1=(56+4*math.sin(q*40), 76), a2=(50, 70), l1=(88, 2+6*abs(math.sin(q*28))), l2=(80, -6)), .05, out), (5.95, ps(1, torso=0, a1=(20, 40)), .14, back)).at(t); fig(c, main, x, FL, p)
    else: x, f, _ = pace(cry if second else cry-1.9); reaction(main, x, 1); 
    mark(c, '!', (x if t > cry else 0)+20, FL-520, t, cry+.03, HERO, .9, 120)
    if t > cry+.1:
        for i in range(3):
            v = prog(t, cry+.05+i*.42, .6)
            if 0 < v < 1: [c.drawArc(skia.Rect.MakeLTRB(1350-160*v-70*q, 600-160*v-70*q, 1350+160*v+70*q, 600+160*v+70*q), 200, 140, False, P(HERO, (1-v)*.8, 9)) for q in (0, 1)]
def corridor(c, t, d):
    with cam(c, 960, 620, 1.16): _corridor(c, t, d, False)

def meet(c, t, d):
    k = prog(t, 0, d)
    with cam(c, lerp(960, 1110, k), lerp(560, 640, k), lerp(1.06, 1.26, inout(k))): _meet(c, t, d)
def _meet(c, t, d):
    grad(c, -200, FL, 0xFFFFEFD2, 0xFFFFF8EA); rect(c, 0, GT, 1920, 300, 0xFFE3CDAA)
    window(c, 700, 200, 420, 330, 0xFFFFD79B); circ(c, 910, 420, 90, 0xFFFFF3D0); glow(c, 910, 420, 420, 0xFFFFF0C0, .8); frame_(c, 700, 200, 420, 330)
    rect(c, 640, 170, 70, 420, 0xFFF7E3C2); rect(c, 1112, 170, 70, 420, 0xFFF7E3C2)
    if True:
        bed(c, 1390, FL, 460); m = mother; bx, by = 1350, FL-96
        W_ = fig(c, m(kind='F'), bx+40, by+46, ps(-1, torso=-6, head=16, a1=(46, 96), a2=(40, 92), l1=(90, 88), l2=(86, 92)), g=False)
        rect(c, 1170, FL-128, 310, 88, 0xFFDCE6EF, r=22); bundle(c, W_['a1h'][0]+34, W_['a1h'][1]-30, 1.0, 0, 3*math.sin(t*2.2))
        x = lerp(260, 1035, 1-(1-prog(t, .1, 2.6))**1.6); tip = t < 2.6
        p = Play((0, lambda q: wk(x/(130*father.s), 1, .55, torso=14, head=8, a1=(40, 110), a2=(34, 104))), (2.6, ps(1, torso=26, head=12, a1=(50, 100), a2=(30, 80), l1=(16, -4), l2=(-14, -14)), .4, inout), (3.6, lambda q: ps(1, torso=30, head=14, a1=(66+2*math.sin(q*30), 88), a2=(40, 90), l1=(16, -4), l2=(-14, -14)), .3, inout)).at(t)
        w = fig(c, father, x, FL, p); 
        if t > 3.9: tear(c, w['head'][0]+34, w['head'][1]+20+40*((t*1.3) % 1), .9, 1-((t*1.3) % 1))
        for i in range(4):
            v = (t-2.9-i*.5)/1.2
            if 0 < v < 1: heart(c, 1230+i % 2*60, FL-330-120*v, .7, HERO, math.sin(math.pi*v))
def grip1(c, t, d): grip(c, t, DAD, HERO, 0xFFFFE6CC, prog(t, 1.2, .5), .62)

def house(c, x, y, k=1.):
    with at(c, x, y, k):
        rect(c, -330, -330, 660, 330, 0xFFF3E4CC); poly(c, [(-400, -320), (-250, -520), (250, -520), (400, -320)], 0xFF55657A); rect(c, -410, -332, 820, 20, 0xFF45546A, r=6)
        rect(c, -270, -262, 330, 222, 0xFFFFF6DC); [rect(c, -270+i*110-4, -262, 8, 222, 0xFFB58F63) for i in range(4)]; rect(c, -290, -42, 380, 22, 0xFFB58F63); [rect(c, -270+i*110, -20, 14, 20, 0xFF94734D) for i in range(4)]
        rect(c, 130, -250, 130, 250, 0xFFA9784E, r=4); circ(c, 236, -120, 8, 0xFFF3D27A)
def garden(c, sky0, sky1, grass=0xFFA8CC7E, hx=360, hills=True):
    grad(c, 0, FL, sky0, sky1)
    if hills:
        for x, r, col in ((250, 520, .55), (900, 640, .7), (1650, 560, .6)): c.drawOval(skia.Rect.MakeLTRB(x-r, FL-250*col, x+r, FL+300), P(mixc(grass, sky1, .55)))
    if hx is not None: house(c, hx, GT+14)
    rect(c, -400, GT, 2720, 400, grass); rect(c, -400, GT, 2720, 12, mixc(grass, INK, .14))
def sapling(c, t, d):
    k = inout(prog(t, .2, 4.6))
    with cam(c, lerp(960, 1160, k), lerp(540, 690, k), lerp(1, 1.5, k)): _sapling(c, t, d)
def _sapling(c, t, d):
    garden(c, 0xFFBFE3F2, 0xFFF3FAF2); cloud_(c, 1250+t*9, 190, 1.2); cloud_(c, 1720+t*6, 290, .8); tx = 1240
    with at(c):
        pl = 3.0; hole = clamp(t/2.4); c.drawOval(skia.Rect.MakeLTRB(tx-70, FL-10, tx+70, FL+24), P(0xFF7B5B3E))
        for i in range(3):
            v = (t-.45-i*.8)/.45
            if 0 < v < 1: [circ(c, tx+60+j*24*v+60*v, FL-150*v*(1-v)*2.4-j*14, 8, 0xFF7B5B3E) for j in range(4)]
        if t > pl: tree(c, tx, FL+4, .02+.03*back(prog(t, pl, .3)), t=t); circ(c, tx, FL+4, 26, 0xFF7B5B3E); rect(c, tx-60, FL+2, 120, 24, 0xFF7B5B3E, r=12)
        q = (t % .8)/.8; dig = math.sin(q*math.pi*2)
        def shovel(cc, W_, x, y, s):
            if t < 2.5: cc.save(); cc.scale(1/s, 1/s); cc.translate(-x, -y); h = W_['a1h']; a = W_['a2h']; poly(cc, [(a[0]-10, a[1]-30), (h[0]+46, h[1]+84)], 0xFF9A7650, stroke=10, close=False); poly(cc, [(h[0]+24, h[1]+72), (h[0]+68, h[1]+62), (h[0]+80, h[1]+120), (h[0]+52, h[1]+130)], 0xFF8C98A4); cc.restore()
        p = Play((0, lambda u: ps(1, torso=30+14*dig, head=6, a1=(62-10*dig, 60), a2=(20, 70), l1=(24, 2), l2=(-20, -24))), (2.5, ps(1, torso=46, head=0, a1=(60, 58), a2=(50, 50), **KNEEL), .25, inout), (3.5, lambda u: ps(1, torso=46+4*math.sin(u*14), head=0, a1=(48+8*math.sin(u*14), 30), a2=(40-8*math.sin(u*14), 24), **KNEEL), .2, inout), (4.7, ps(1, torso=-4, head=-4, a1=(42, -30), a2=(-46, 24)), .25, back)).at(t)
        fig(c, father, tx-118-(20*prog(t, 4.7, .2)), FL, p, front=shovel)
        w = fig(c, mother, tx+190, FL, ps(-1, torso=-4, head=12+4*math.sin(t*1.6), a1=(48, 100), a2=(38, 96))); bundle(c, w['a1h'][0]+42, w['a1h'][1]-22, .82, 0, 5*math.sin(t*2))
        if t > 4.9: lines(c, tx, FL-60, 9, 86, 116, 0xFFFFFFFF, back(prog(t, 4.9, .16))*(1-prog(t, 5.6, .3)), -170, -10, 9)
        for i in range(5):
            v = (t-4.9-i*.3)/1.3
            if 0 < v < 1: heart(c, tx-20+i*26-40, FL-170-120*v, .55, HERO, math.sin(math.pi*v))

def living(c, sky=0xFFBFE3F2, wall=0xFFFBEFD9, g=.08, season='spring', t=0, modern=False):
    c.drawColor(wall); rect(c, 0, GT, 1920, 300, 0xFFD9B98C); [rect(c, 0, FL+k*62+50, 1920, 5, 0xFFC7A576) for k in range(4)]; rect(c, 0, GT-20, 1920, 20, 0xFFEAD6B4)
    window(c, 200, 230, 420, 420, sky); c.save(); c.clipRect(skia.Rect.MakeXYWH(200, 230, 420, 420)); rect(c, 200, 560, 420, 120, 0xFFA8CC7E); tree(c, 430, 580, g, season, t); c.restore(); frame_(c, 200, 230, 420, 420)
    rect(c, 1560, 560, 280, 320, 0xFFC69867, r=8); [rect(c, 1580, 582+i*100, 240, 84, 0xFFD6AC7C, r=6) for i in range(3)]; rect(c, 1620, 470, 150, 90, INK if modern else 0xFF8A6A4A, r=8); rect(c, 1632, 482, 126, 66, 0xFF9DB7C4, r=4)
    c.drawOval(skia.Rect.MakeLTRB(480, FL+26, 1500, FL+130), P(0xFFE9A98B)); c.drawOval(skia.Rect.MakeLTRB(520, FL+38, 1460, FL+118), P(0xFFF3C6AE, stroke=6))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'picto-shorts', 'neko'))
import importlib.util
_s = importlib.util.spec_from_file_location('neko_render', os.path.join(HERE, '..', '..', 'picto-shorts', 'neko', 'render.py')); nk = importlib.util.module_from_spec(_s); _s.loader.exec_module(nk)
def cat(c, x, y, face, p, t, k=.8, a=1., g=None):
    if g is not False: shadow(c, x-92*k, x+92*k, y if g is None else g, 1 if g is None else clamp(1-(g-y)/300, .3, 1))
    c.save(); c.translate(x, y); c.scale(k, k); nk.cat(c, 0, 0, face, p, t); c.restore()

def crawl(c, t, d):
    k = inout(prog(t, 0, d)); 
    with cam(c, lerp(860, 1130, k), 660, lerp(1.35, 1.5, k)): _crawl(c, t, d)
def _crawl(c, t, d):
    living(c, t=t); b = hero(lerp(.6, 1., prog(t, 0, d))); u = min(t, 3.7); x = 420+u*165; ball = 640+u*190+(0 if t < 3.7 else 0)
    bx = min(ball, 1330); by = FL-34-abs(math.sin(min(t, 3.7)*5))*26*(1-prog(t, 2.8, .9)); 
    catp = nk.c_sit if t < 3.45 else nk.c_leap if t < 3.8 else nk.c_smug; cat(c, 1420, FL-(0 if not 3.45 < t < 3.8 else 120*math.sin(math.pi*prog(t, 3.45, .35))), -1, catp, t, .82, g=FL)
    shadow(c, bx-34, bx+34, FL, .8); 
    with at(c, bx, by, 1, bx*1.6): circ(c, 0, 0, 36, 0xFF4FA3C7); star(c, 0, 0, 20, WHITE); 
    s = math.sin(t*9); cp_ = dict(torso=76, head=-52, a1=(8+18*s, 4), a2=(8-18*s, 4), l1=(4-16*s, -84), l2=(4+16*s, -86))
    p = Play((0, lambda q: ps(1, **cp_)), (3.75, ps(1, torso=8, head=-16, a1=(60, 80), a2=(40, 70), l1=(92, 88), l2=(84, 92)), .2, back), (4.2, lambda q: ps(1, torso=6, head=-16, a1=(90+30*math.sin(q*16), 110+30*math.sin(q*16)), a2=(80-30*math.sin(q*16), 100), l1=(92, 88), l2=(84, 92)), .1, out)).at(t)
    fig(c, b, x, FL, p); mark(c, '!', 1420, FL-300, t, 3.46, INK, .6, 80)
    w = fig(c, mother, 1130 if 0 else 230, FL, ps(1, torso=10, head=12, a1=(30, 60), a2=(20, 50), **SITF)); fig(c, father, 130 if 0 else 90, FL, ps(1, torso=4, head=12, a1=(30, 50), a2=(-10, 10), **SITF))

def _steps(c, t, d, baby, pa, ma, room):
    X1 = 1290; u_ = inout(prog(t, 5.4, 1.3)); z = lerp(1.36, 1.28, u_)
    c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-lerp(1010, 1150, u_), -lerp(640, 560, u_)); room()
    tgt = 6.1; lift = out(prog(t, 6.35, .3)); spin = max(0, t-6.7)
    walk_x = lin(t, (0, 700), (3.3, 700), (3.8, 770), (4.1, 775), (4.6, 850), (4.9, 855), (5.3, 950), (5.6, 965), (6.1, 1130)); wob = math.sin(t*7)*9
    # 親
    clap = math.sin(t*16)
    armp = lambda q: ps(-1, torso=14, head=-4, a1=(82+5*math.sin(q*3), 84), a2=(66, 72), **KNEEL)
    pp = Play((0, armp), (1.75, ps(-1, torso=26, head=-6, a1=(100, 110), a2=(90, 100), **KNEEL), *sn), (2.5, armp, .2, inout), (6.1, ps(-1, torso=20, a1=(66, 80), a2=(56, 72), **KNEEL), .12, out), (6.35, lambda q: ps(-1, torso=-8, head=-22, a1=(150, 168), a2=(140, 160)), .3, out)).at(t)
    mp_ = Play((0, lambda q: ps(-1, torso=10, head=0, a1=(60, 100+8*math.sin(q*3)), a2=(50, 92), **KNEEL)), (1.75, ps(-1, torso=18, head=-4, a1=(70, 170), a2=(60, 160), **KNEEL), *sn), (2.6, lambda q: ps(-1, torso=10, a1=(70+10*math.sin(q*16), 100), a2=(70-10*math.sin(q*16), 100), **KNEEL), .2, inout), (6.4, lambda q: ps(-1, torso=-2, head=-12, a1=(80+12*math.sin(q*18), 118), a2=(80-12*math.sin(q*18), 118)), .2, out)).at(t)
    if t > 6.1: X1p = X1
    fig(c, ma, X1+190, FL, mp_); w = fig(c, pa, X1, FL, pp)
    stand = lambda q: ps(1, torso=6+wob*.5, head=-6, a1=(110+wob, 130+wob), a2=(-110+wob, -130+wob), l1=(12+wob*.4, -4), l2=(-14+wob*.4, -14))
    def step_(q): f = walk_x/62*math.pi; s = math.sin(f); return ps(1, torso=8+wob*.6, head=-8, a1=(112+wob, 134), a2=(-108+wob, -132), l1=(22*s+6, 22*s-8), l2=(-22*s+2, -22*s-10))
    if t < 6.12:
        p = Play((0, lambda q: ps(1, torso=74, head=-50, a1=(8, 2), a2=(4, 0), l1=(4, -84), l2=(4, -86))), (.5, ps(1, torso=50, head=-30, a1=(20, 10), a2=(10, 0), l1=(40, -40), l2=(20, -50)), .3, inout), (.95, stand, .25, back), (1.75, ps(1, torso=-14, head=6, a1=(70, 60), a2=(60, 50), l1=(94, 86), l2=(84, 92)), .12, out), (2.4, ps(1, torso=46, head=-30, a1=(20, 10), a2=(10, 0), l1=(40, -40), l2=(20, -50)), .25, inout), (2.8, stand, .25, back), (3.3, step_, .1, out)).at(t); fig(c, baby, walk_x, FL, p)
    else:
        k = lift; hx, hy = (w['a1h'][0]+w['a2h'][0])/2, min(w['a1h'][1], w['a2h'][1]); bx, by = lerp(1150, hx, k), lerp(FL, hy+66, k)-max(0, math.sin(spin*7))*34*(t > 6.7); fig(c, baby, bx, by, ps(1, torso=4, head=-4, a1=(130+20*math.sin(t*14), 150), a2=(-130-20*math.sin(t*14), -150), l1=(24+14*math.sin(t*14), 0), l2=(-24-14*math.sin(t*14), -14)), g=False)
    if 1.78 < t < 2.1: lines(c, 690, FL-14, 6, 40, 66, INK, 1, -170, -10, 7, 1-prog(t, 1.95, .15))
    mark(c, '!', X1+60, FL-430, t, 1.78, INK, .6, 90)
    if t > 6.7:
        for i in range(9):
            v = (t-6.7-i*.16)/1.1
            if 0 < v < 1: q = random.Random(i); xx = X1+q.uniform(-330, 330); (heart(c, xx, FL-430-150*v, .7, HERO, math.sin(math.pi*v)) if i % 2 else spark4(c, xx, FL-470-120*v, 26, 0xFFF3B63A, math.sin(math.pi*v)))
    c.restore()
def firststep(c, t, d): _steps(c, t, d, hero(1.2), father, mother, lambda: living(c, t=t, g=.1))

def pillar_(c, x, marks, col=0xFFB58F63):
    rect(c, x-46, 0, 92, FL, col); rect(c, x-46, 0, 14, FL, mixc(col, WHITE, .25)); rect(c, x+30, 0, 16, FL, mixc(col, INK, .12))
    for y, s, a in marks: rect(c, x-34, y-3, 60*a, 6, INK); text(c, s, x-58, y+7, 19, INK, a, align=1)
def pillar(c, t, d):
    with cam(c, 1010, 690, 1.75+.05*t/d): _pillar(c, t, d)
def _pillar(c, t, d):
    c.drawColor(0xFFFBEFD9); rect(c, 0, GT, 1920, 300, 0xFFD9B98C); rect(c, 0, GT-20, 1920, 20, 0xFFEAD6B4); window(c, 230, 230, 400, 400, (0xFFBFE3F2, 0xFFFFD9A8, 0xFFBFE3F2)[min(2, int(t/1.8))]); frame_(c, 230, 230, 400, 400)
    i = min(2, int(t/1.7)); u = t-i*1.7; ages = (3, 4, 5); hs = [7.3*S*interp(AGE_S, a)+12 for a in ages]; hs = [FL-Who(HERO, 'm', a).s*S*(3.44+.42+2.35+.13+interp(AGE_H, a)) for a in ages]
    mk = [(hs[j], f'{ages[j]}さい', 1.) for j in range(i)]+([(hs[i], f'{ages[i]}さい', prog(u, .75, .2))] if u > .75 else []); pillar_(c, 960, mk)
    b = hero(ages[i]); tip = i == 2 and .1 < u < .72; fig(c, b, 962, FL-(26 if tip else 0), ps(1 if 0 else -1, torso=-2, head=-4, a1=(4, 4), a2=(-4, -4), l1=(3, 0), l2=(-3, 0)), g=FL)
    dx = 1118; hd = lh(father, dx, FL, 1000, hs[i]-4); p = Play((0, ps(-1, torso=10, head=6, a1=(60, 90), a2=(-10, 10))), (.35, ps(-1, torso=14, head=8, h1=hd, a2=(-10, 14)), .2, inout), (1.35, ps(-1, torso=4, a1=(30, 60), a2=(-10, 10)), .2, inout)).at(u); p = dict(p, floor=0)
    if i == 2: p = Play((0, ps(-1, torso=14, head=10, h1=lh(father, dx, FL, 985, hs[2]-46), a2=(-10, 14))), (.62, ps(-1, torso=16, head=10, h1=lh(father, dx, FL, 985, hs[2]-16), a2=(-10, 14)), .1, out), (1.5, ps(-1, torso=-6, head=-8, a1=(42, -30), a2=(-46, 24)), .2, back)).at(u)
    w = fig(c, father, dx, FL, p)
    if i < 2 and u < 1.3: rect(c, w['a1h'][0]-34, w['a1h'][1]-6, 44, 10, 0xFFF3B63A, r=4)
    if tip: lines(c, 962, FL-6, 5, 40, 62, HERO, 1, -160, -20, 6)
    if i == 2 and u > 1.55: lines(c, 962, hs[2]-20, 9, 90, 124, 0xFFF3B63A, back(prog(u, 1.55, .15)), -190, 10, 9)

def river(c, t, d):
    grad(c, 0, 760, 0xFFF08A4B, 0xFFFFD68A); circ(c, 1330, 560, 120, 0xFFFFF0B8); glow(c, 1330, 560, 460, 0xFFFFE29A, .7); x = t*52
    for i in range(5): cloud_(c, (i*520-x*.3) % 2400-200, 170+i % 3*80, 1.2-.2*(i % 3), 0xFFFFC08A, .8)
    for i in range(16): w, h = 100+i*37 % 90, 60+i*53 % 130; xx = (i*170-x*.5) % 2600-250; rect(c, xx, 700-h, w, h+60, 0xFFB4614B)
    rect(c, 0, 700, 1920, 130, 0xFFE07F4C); [rect(c, (i*233+t*30) % 2100-120, 716+i*23 % 100, 90+i*29 % 80, 5, 0xFFFFD68A, r=2, a=.7) for i in range(16)]
    poly(c, [(0, 830), (1920, 830), (1920, 1080), (0, 1080)], 0xFF4A2B33); [rect(c, (i*96-x*3.2) % 2100-90, 812+i % 3*6, 6, 26, 0xFF4A2B33, r=3) for i in range(24)]
    sil = 0xFF3A2230; dk, k = father(col=sil), hero(5, col=sil); X0 = 820+t*20; jump = 0
    for a in (2.0, 3.5, 5.0): v = (t-a)/.55; jump += math.sin(math.pi*v)*110 if 0 < v < 1 else 0
    ph = t*1.05; y = FL-40; kx = X0+118+(22 if jump else 0); wh = (X0+72, y-196-jump*.35)
    fig(c, dk, X0, y, dict(wk(ph, 1, .9), **{k_: v_ for k_, v_ in ps(1, torso=4, h1=lh(dk, X0, y, *wh)).items() if k_ in ('a1u', 'a1l')}))
    base_ = wk(ph*1.6, 1, 1.) if not jump else ps(1, torso=-10, head=-10, a1=(120, 140), l1=(60, 10), l2=(-20, -60)); q = ps(1, torso=base_['torso'], head=base_['head'], h2=lh(k, kx, y-jump, *wh)); base_ = dict(base_, a2u=q['a2u'], a2l=q['a2l']); fig(c, k, kx, y-jump, base_, g=y)
    for i in range(3):                              # 赤とんぼ
        xx = (300+i*640-t*90) % 2100-60; yy = 380+i*70+math.sin(t*3+i)*30; poly(c, [(xx, yy), (xx+52, yy+4)], sil, stroke=7, close=False); [poly(c, [(xx+14, yy), (xx+20+s*16, yy-34*abs(math.sin(t*30+s)))], sil, a=.6, stroke=5, close=False) for s in (-1, 1)]

def street(c, t, sky=(0xFFBFE3F2, 0xFFFDF4EE), gate=True, blossom=True):
    grad(c, 0, FL, *sky); cloud_(c, 380+t*8, 170, 1.1); cloud_(c, 1180+t*6, 240, .8)
    if gate:
        rect(c, 1330, 380, 700, 500, 0xFFEFE3D0); [rect(c, 1390+i*140, 430+j*140, 90, 86, 0xFFA9CBD8) for i in range(4) for j in range(2)]; rect(c, 1600, 300, 160, 90, 0xFFEFE3D0); clock(c, 1680, 345, 32, 8.2)
        for x in (1120, 1500): rect(c, x, 600, 60, 280, 0xFFA2795A, r=4); rect(c, x-8, 588, 76, 22, 0xFF8A6549, r=5)
    if blossom: tree(c, 250, FL, .78, 'spring', t); tree(c, 760, FL-6, .55, 'spring', t+2)
    rect(c, 0, GT, 1920, 300, 0xFFCFC7BA); rect(c, 0, GT, 1920, 10, 0xFFB5AB9C)
def _school(c, t, d, pa, kid, acc, second=False):
    street(c, t); 
    fr = [Who(SHADE[0], 'm', 6, acc=('bag', 'yellow')), Who(SHADE[1], 'd', 6, acc=('yellow',))]
    for i, f in enumerate(fr): xx = 1290+i*95+max(0, t-4.9)*150; fig(c, f, xx, FL, ps(-1, torso=2, a1=(150+18*math.sin(t*9+i), 168+24*math.sin(t*9+i)), a2=(-10, 0)) if t < 4.9 else wk(xx/(250*f.s), 1))
    x = lerp(120, 760, prog(t, 0, 2.9)); kx = x+112; let = 3.15; y = FL; wh = (x+62, y-190)
    p = wk(wphase(x, pa), 1) if t < 2.9 else ps(1)
    if t < let: q = ps(1, torso=p['torso'], head=p['head'], h1=lh(pa, x, y, *wh)); p = dict(p, a1u=q['a1u'], a1l=q['a1l'])
    else: hold_ = ps(1, torso=2, head=2, a1=(34, 46)); p = Play((0, hold_), (4.15, ps(1, torso=6, head=26, a1=(52, 96)), .3, inout), (5.2, lambda u: ps(1, torso=0, a1=(140, 164+14*math.sin(u*9))), .22, back), (6.6, ps(1, torso=2, head=4, a1=(12, 18)), .3, inout)).at(t)
    fig(c, pa, x, y, p)
    if t < let:
        q0 = wk(wphase(x, kid)*1.0, 1, .9) if t < 2.9 else ps(1, torso=14, a1=(40, 60)); q = ps(1, torso=q0['torso'], head=q0['head'], h2=lh(kid, kx, y, *wh)); fig(c, kid, kx, y, dict(q0, a2u=q['a2u'], a2l=q['a2l']))
    else:
        kx2 = lin(t, (let, 872), (4.7, 1210), (5.7, 1210), (8, 1560)); turn = 4.75 < t < 5.7; fig(c, kid, kx2, y, ps(-1, torso=-4, head=-4, a1=(150, 170+22*math.sin(t*12))) if turn else rn(kx2/(520*kid.s), 1) if t < 4.75 else wk(kx2/(250*kid.s), 1))
    if second:                                      # 父の思い出がそっと並ぶ
        a = inout(prog(t, 3.9, .7))*(1-prog(t, 6.3, .7)); 
        if a > 0:
            with fade(c, a*.42): fig(c, father(age=60, old=.5), x-120, y, Play((0, ps(1, a1=(10, 14))), (4.4, ps(1, torso=6, head=6, h1=lh(father, x-120, y, x-22, y-296)), .4, inout)).at(t))
    petals(c, t, 46, 3); mark(c, '…', x+70, FL-430, t, 4.05, INK, .9, 90)
def school(c, t, d):
    with cam(c, 900, 640, 1.2): _school(c, t, d, father, hero(6, acc=('bag', 'yellow')), ())

def summer(c, t, d):
    k = inout(prog(t, 4.6, 1.6)); grad(c, 0, FL, mixc(0xFF8FD0EE, 0xFFF0935A, k), mixc(0xFFEAF7F2, 0xFFFFDC9A, k)); 
    cl = mixc(WHITE, 0xFFFFC79A, k); cloud_(c, 1500, 330, 2.2, cl); cloud_(c, 1640, 250, 1.8, cl); cloud_(c, 330, 210, 1.1, cl); circ(c, lerp(300, 420, k), lerp(150, 640, k), 70, mixc(0xFFFFF3B8, 0xFFFFE08A, k)); gr = mixc(0xFF86BF62, 0xFF9A8A4E, k)
    c.drawOval(skia.Rect.MakeLTRB(-200, 650, 1100, 1300), P(mixc(gr, WHITE, .25))); c.drawOval(skia.Rect.MakeLTRB(900, 690, 2300, 1300), P(mixc(gr, WHITE, .18))); rect(c, 0, GT, 1920, 300, gr); tx = 1130
    tree(c, tx, FL+6, .92, 'summer', t); sw = 2.35; bug = (tx-34, FL-250)
    a_, b = hero(8, acc=('cap',)), Who(SHADE[2], 'm', 8, acc=('yellow',)); ax = lin(t, (0, 560), (1.7, 800), (4.9, 800), (8, 260)); bx = lin(t, (0, 1420), (4.9, 1420), (8, 1960)) if t > 4.9 else lin(t, (0, 1420), (1.6, 1330), (2.2, 1230), (4.9, 1230))
    if t > 4.9: bx = lin(t, (4.9, 1230), (8, 1800))
    if t < sw: circ(c, *bug, 12, 0xFF6B4A2E); [poly(c, [bug, (bug[0]+s*12, bug[1]+22)], 0xFFE9E2CF, stroke=7, close=False) for s in (-1, 1)]; [c.drawArc(skia.Rect.MakeLTRB(bug[0]-30-22*i-8*math.sin(t*40), bug[1]-30-22*i, bug[0]+30+22*i, bug[1]+30+22*i), 150, 60, False, P(INK, .5, 4)) for i in range(2)]
    else: u = t-sw; bx_, by_ = bug[0]+120*math.sin(u*5)-u*90, bug[1]-u*240; circ(c, bx_, by_, 11, 0xFF6B4A2E); [poly(c, [(bx_, by_), (bx_+s*24, by_-10+16*math.sin(u*60))], WHITE, stroke=7, close=False) for s in (-1, 1)]
    swing = prog(t, sw-.1, .16)
    def net(cc, W_, x, y, s):
        if t > 4.9 and 0: return
        cc.save(); cc.scale(1/s, 1/s); cc.translate(-x, -y); h = W_['a1h']; an = math.radians(lerp(28, 96, swing) if t < 4.9 else -20); L_ = 250; tip = h[0]+math.sin(an)*L_, h[1]-math.cos(an)*L_; poly(cc, [(h[0]-math.sin(an)*50, h[1]+math.cos(an)*50), tip], 0xFFB88A55, stroke=8, close=False)
        with at(cc, *tip, 1, math.degrees(an)): q = skia.Path(); q.moveTo(-44, 0); q.quadTo(0, 150, 44, 0); cc.drawPath(q, P(WHITE, .75)); cc.drawOval(skia.Rect.MakeLTRB(-46, -16, 46, 16), P(INK, stroke=6))
        cc.restore()
    if t < 4.9: pb = Play((0, lambda q: wk(bx/(250*b.s), -1)), (2.2, ps(-1, torso=14, head=-10, a1=(60, 100)), *sn), (sw+.08, ps(-1, torso=-6, head=20, a1=(90, 170), a2=(80, 160), l1=(20, 4), l2=(-16, -10)), .1, out), (3.2, lambda q: ps(-1, torso=-10+6*math.sin(q*18), head=-10, a1=(40, 110), a2=(30, 100)), .2, inout)).at(t); fig(c, b, bx, FL, pb)
    else: fig(c, b, bx, FL, wk(wphase(bx, b), 1, .8, a1=(150, 170+20*math.sin(t*10))))
    pa = Play((0, lambda q: wk(ax/(200*a_.s), 1, .6, torso=16, a1=(60, 110))), (1.7, ps(1, torso=6, head=-12, a1=(110, 150), a2=(60, 120)), .2, inout), (sw-.1, ps(1, torso=22, a1=(80, 78), a2=(70, 74), l1=(36, 6), l2=(-24, -36)), .12, out), (3.0, ps(1, torso=0, head=-6, a1=(90, 100), a2=(40, 110)), .2, inout), (3.4, lambda q: ps(1, torso=-10+6*math.sin(q*18), head=-10, a1=(60, 90), a2=(30, 100)), .2, inout)).at(t)
    if t < 4.9: fig(c, a_, ax, FL, pa, front=net)
    else: fig(c, a_, ax, FL, wk(wphase(ax, a_)*-1, -1, .8, a2=(-150, -170+20*math.sin(t*10))), front=net)
    mark(c, '!?', bx+10, FL-400, t, sw+.1, INK, .7, 90)
    if 3.3 < t < 4.8: text(c, 'あはは', 1010, FL-420, 44, INK, .8*math.sin(math.pi*prog(t, 3.3, 1.5))**.5)

def relay(c, t, d):
    grad(c, 0, 640, 0xFF8FCBEA, 0xFFEAF6F4); [poly(c, [(i*150-40, 90+30*math.sin(i)), (i*150+20, 96+30*math.sin(i)), (i*150-10, 140+30*math.sin(i))], (0xFFE86A5A, 0xFFF3B63A, 0xFF5FA8D3, 0xFF6DB56D)[i % 4]) for i in range(14)]; poly(c, [(i*150-10, 92+30*math.sin(i)) for i in range(15)], INK, stroke=3, close=False)
    cx = lin(t, (0, 500), (2.2, 960), (4.0, 1000), (7.0, 1560), (8, 1600)); c.save(); c.translate(960-cx*.5-460, 0)
    for i in range(38): q = random.Random(i); up_ = abs(math.sin(t*(5+q.random()*4)+i))*16*(1 if t < 2.2 or t > 4 else .15); w_ = Who(SHADE[i % 4], 'mfd'[i % 3], 30, scale=.62); fig(c, w_, -100+i*68, 690-up_, ps(-1 if i % 2 else 1, a1=(150, 170) if (i+int(t*3)) % 4 == 0 and (t < 2.2 or t > 3.9) else (20, 60)), g=False)
    c.restore(); fx_ = 960-cx*.5-460
    shout = 3.15; dadx = 1180+fx_*0; fig(c, father(scale=.8), dadx, 716, Play((0, ps(-1, a1=(30, 70))), (2.35, ps(-1, torso=8, head=-6, a1=(80, 160), a2=(70, 150)), *sn), (shout, lambda q: ps(-1, torso=10, head=-14, a1=(130+16*math.sin(q*14), 60), a2=(120-16*math.sin(q*14), 60)), *sn), (6.6, lambda q: ps(-1, torso=-8, a1=(160, 175), a2=(-160, -175), y=30*abs(math.sin(q*9))), .1, out)).at(t))
    rect(c, 0, 686, 1920, 420, 0xFFD79A6B); [rect(c, 0, 760+i*84, 1920, 6, WHITE, a=.8) for i in range(4)]
    hx = lin(t, (0, 260), (2.15, 830), (2.6, 930), (4.0, 930), (6.7, 1520), (8, 1660)); gx = 1520
    rect(c, gx-5, 560, 10, 420, WHITE); 
    if t < 6.62: poly(c, [(gx, 700), (gx+60, 990)], WHITE, stroke=9, close=False)
    else: q = prog(t, 6.62, .5); poly(c, [(gx-60, 760), (hx, 800+math.sin(t*9)*10), (gx+40, 960-30*q)], WHITE, stroke=9, close=False)
    for i, (y, v) in enumerate(((800, 1.12), (872, 1.0), (1010, 1.2))): f = Who(SHADE[i], 'm', 10); xx = 230+v*t*330; fig(c, f, xx, y, rn(xx/(520*f.s), 1))
    h = hero(10, acc=('cap',) if 0 else ()); y = 944
    p = Play((0, lambda q: rn(hx/(520*h.s), 1)), (2.15, ps(1, torso=62, head=-20, a1=(130, 140), a2=(120, 130), l1=(-20, -40), l2=(-50, -80), y=30), .1, out), (2.4, ps(1, rot=88, torso=0, head=-10, a1=(160, 170), a2=(150, 176), l1=(6, -6), l2=(-8, -16)), .12, out), (3.45, ps(1, torso=60, head=-40, a1=(20, 6), a2=(10, 0), l1=(80, -30), l2=(6, -86)), .3, inout), (3.95, lambda q: rn(hx/(470*h.s), 1, torso=22), .15, out), (6.7, lambda q: ps(1, torso=16, head=10, a1=(40, 60), a2=(30, 50), l1=(20, 0), l2=(-14, -10)), .3, inout)).at(t); fig(c, h, hx, y, p)
    if 2.4 < t < 3.0: [circ(c, hx+60+i*30-60*prog(t, 2.4, .6), y-14-20*prog(t, 2.4, .6), 20*(1-prog(t, 2.4, .6))+4, 0xFFEBC09A) for i in range(5)]
    mark(c, '…', hx+30, y-130, t, 2.65, INK, .8, 90)
    if shout < t < 6.6:
        for i in range(3): v = ((t-shout)*1.8+i*.33) % 1; c.drawArc(skia.Rect.MakeLTRB(dadx-90-120*v, 400-60*v, dadx+10-60*v, 500+60*v), 130, 100, False, P(DAD, 1-v, 9))
    if t > 6.62: r = random.Random(7); [rect(c, r.uniform(500, 1900), (r.uniform(-900, 0)+(t-6.62)*620*r.uniform(.7, 1.3)) , 14, 22, (0xFFE86A5A, 0xFFF3B63A, 0xFF5FA8D3, 0xFF6DB56D)[i % 4], r=3) for i in range(70)]

def burst(c, x, y, t, col, R=250, n=22, seed=0):
    if not 0 < t < 1.7: return
    k = 1-(1-min(1, t/1.0))**3; a = 1-prog(t, .8, .9)
    glow(c, x, y, R*2.1, col, .55*a*(1-prog(t, 0, .8)))
    for ring, m in ((1., n), (.62, n*2//3), (.3, n//3)):
        for i in range(m): q = 2*math.pi*(i+ring*3)/m; rr = R*ring*k; xx, yy = x+math.cos(q)*rr, y+math.sin(q)*rr+70*t*t*.6; poly(c, [(x+math.cos(q)*rr*.78, y+math.sin(q)*rr*.78+60*t*t*.5), (xx, yy)], col if ring != .62 else 0xFFFFF3C4, a=a, stroke=8, close=False); circ(c, xx, yy, 8, WHITE, a)
def fireworks(c, t, d):
    grad(c, 0, FL, 0xFF11183A, 0xFF3A3F78); r = random.Random(3); [circ(c, r.uniform(0, 1920), r.uniform(0, 600), r.uniform(1, 3), WHITE, r.uniform(.3, .9)) for _ in range(90)]
    bs = ((.2, 960, 330, 0xFFFF8A5C, 300), (1.4, 520, 270, 0xFF7FD4F0, 230), (2.0, 1430, 300, 0xFFFFD45C, 250), (3.1, 860, 250, 0xFFF58BB8, 330), (4.0, 400, 330, 0xFFA6E07A, 210), (4.25, 1520, 260, 0xFFB79BF2, 240), (4.6, 980, 330, 0xFFFFC46B, 380))
    li = 0; lc = 0
    for t0, x, y, col, R in bs:
        u = t-t0; 
        if -.6 < u < 0: v = (u+.6)/.6; poly(c, [(x, lerp(800, y, v)), (x, lerp(820, y+50, v))], 0xFFFFE9B0, stroke=6, close=False)
        burst(c, x, y, u, col, R); 
        if 0 < u < 1.2: li += (1-u/1.2)*.5; lc = col
    rect(c, 0, 740, 1920, 60, 0xFF27305E); [rect(c, x*150-20, 740-(x*47 % 70), 120, 90, 0xFF1D2449) for x in range(14)]; rect(c, 0, 800, 1920, 300, 0xFF141A38); rect(c, 0, 800, 1920, 6, lc or 0xFF27305E, a=min(1, li))
    sil = lambda col: mixc(0xFF0B0F22, col, min(.85, li*1.5)+.22); y = 930
    fig(c, father(col=sil(DAD)), 820, y, ps(1, torso=-10, head=-20, a1=(-30, -10), a2=(-34, -14), l1=(125, 47), l2=(118, 55))); fig(c, mother(col=sil(MOM), kind='F'), 1150, y, ps(-1, torso=-8, head=-20, a1=(50, 40), a2=(40, 34), l1=(125, 47), l2=(118, 55)))
    j = max(0, math.sin((t-.3)*5.6))*34 if any(0 < t-q[0] < .9 for q in bs) else 0; fig(c, hero(10, col=sil(HERO)), 985, y-j, ps(1, torso=-10, head=-16, a1=(140, 165), a2=(-140, -165), l1=(10, 2), l2=(-10, -4)), g=y)
