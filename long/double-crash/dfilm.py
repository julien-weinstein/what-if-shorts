# Shot list for the doubling crash, timed to the narration.   python3 dfilm.py prints it.   kind 'b' = Blender test site (dblender.py), 'c' = cine engine (double-crash.py, function v_NAME)
import sys, os, math, json; R = '/home/user/what-if-shorts/'; sys.path[:0] = [R + 'cine']; os.chdir(R); import numpy as np
from narrated import timeline
D = 'long/double-crash'; FPS_ = 30; TL = timeline(D, pad=.40, ch_pad=.6, tail=3.0, extra=dict(fifty=.9, hundred=.4, twohundred=.9, four=.3, slow=.6, eight=1.0, sixteen=.9, seven=1.6, eightb=.8, newwall=.7, nine=1.6, twelve=1.6, sixteenb=.5, twenty=1.2, twentytwo=.6, twentyfour=.8, city=1.5, white=1.0, hole=.4, ten10=1.6))
SC = {n: (round(a * FPS_), round((a + b) * FPS_)) for n, a, b in TL['scenes']}; TOT = max(b for a, b in SC.values()); TIM = json.load(open(D + '/timing.json'))
e3 = lambda u: u * u * (3 - 2 * u); cl = lambda x: float(np.clip(x, 0, 1)); lerp = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
def cam(e0, e1, t0, t1=None, f0=40, f1=None, roll=0., sh=None):   # sh = (second, size): camera shake after the hit
    def f(u, s):
        k = sh[1] * math.exp(-(s - sh[0]) * 3.2) if sh and s > sh[0] else 0; w = np.array([math.sin(s * 71), math.sin(s * 57 + 1), math.sin(s * 63 + 2)]) * k; return dict(eye=tuple(np.array(lerp(e0, e1, e3(u))) + w), tgt=tuple(np.array(lerp(t0, t1 or t0, e3(u))) + w * .6), fov=f0 + ((f1 or f0) - f0) * e3(u), roll=roll)
    return f
def track(eye0, eye1, v, at, f0, sh, y0=-60., off=(0, .9)):   # stands by the wall and turns with the car
    def f(u, s):
        y = min(-1.6, max(y0, -2. + v / 3.6 * (s - at))); k = sh * math.exp(-(s - at) * 3.2) if s > at else 0; w = np.array([math.sin(s * 71), math.sin(s * 57 + 1), math.sin(s * 63 + 2)]) * k; return dict(eye=tuple(np.array(lerp(eye0, eye1, e3(u))) + w), tgt=tuple(np.array([off[0], y, off[1]]) + w * .6), fov=f0 + 14 * cl((y + 40) / 38.), roll=0.)
    return f
def rt(at, rate=1.): return lambda s: (s - at) * rate          # the car touches the wall at second `at` of the shot; one constant speed
def slowmo(t0, rate): return lambda s: t0 + s * rate
def W(sc, w, k=0):
    a, b = [x / FPS_ for x in SC[sc]]; out = []
    for f, a0, a1, at in TL['voice']:
        if a - .1 <= at < b - .2:
            for ch in TIM:
                if ch['file'] == f: out += [at + p - a0 - a for x, p, q in ch['words'] if a0 <= p < a1 and x.lower().strip('.,?!').split('-')[0] == w]
    return out[k]
S = []
def b(sc, L, kmh, tf, cm, **k): S.append(dict(kind='b', sc=sc, L=L, kmh=kmh, tf=tf, cam=cm, **k))
def c(sc, L, fn, **k): S.append(dict(kind='c', sc=sc, L=L, fn=fn, **k))
NEAR = (-7.6, -3.2, 0); MID = (-13, -7, -10); FAR = (-24, -22, -25); VFAR = (-60, -120, -40); st = lambda *a: a
# ---------------- cold: the 800 km/h run, already touching the wall, in slow motion
b('flash', None, 800, slowmo(.0015, .0036), cam((6.4, -8.6, 1.5), (7.4, -7.4, 1.9), (0, -1.5, 1.2), (.3, -.4, 1.9), 44), title=1)
b('back', None, 50, lambda s: -9., cam((5.6, -134, 1.1), (4.6, -133, 1.0), (0, -127, .8), None, 36), hudoff=1)
# ---------------- one
k1, k2, k3 = W('rules', 'one', 1), W('rules', 'every'), W('rules', 'and')
b('rules', k1 - .1, 50, lambda s: -3., cam((4.8, -47, 1.0), (4.4, -45.6, 1.1), (0, -43, .8), None, 40), hudoff=1)
b('rules', k2 - k1, 50, lambda s: -9., cam((9, -12, 1.4), (8, -10.5, 1.5), (0, 0, 2.3), None, 48), hudoff=1, nocar=1)
b('rules', k3 - k2, 50, lambda s: -1.7, cam((21, -34, 9), (18, -30, 7.4), (-2, -9, .8), None, 44), hudoff=1, jd=NEAR)
b('rules', None, 50, lambda s: -.9, cam((2.6, -15.7, 1.35), (2.0, -15.3, 1.32), (0, -14.4, 1.05), None, 38), hudoff=1)
k = W('fifty', 'front') - .3; k2 = W('fifty', 'the', 2) - .1; k3 = W('fifty', 'judges') - .15
b('fifty', k, 50, rt(k - .75), track((8.6, -4.6, 1.5), (8.0, -5.2, 1.4), 50, k - .75, 30, .05), jd=NEAR)
b('fifty', k3 - k, 50, slowmo(-.05, .055), cam((5.2, -4.4, .9), (4.2, -3.4, .8), (0, -1.4, .7), (0, -1.0, .7), 38), slow=18)
b('fifty', None, 50, lambda s: 1.1, cam((3.6, -8.6, 1.6), (2.6, -8.0, 1.6), (-6.6, -3.2, 1.5), None, 38), jd=NEAR, up=(.55, '222'))
k = W('hundred', 'so') - .1; k2 = W('hundred', "that's") - .1; k3 = W('hundred', 'remember') - .1
b('hundred', k, 100, rt(W('hundred', 'a') + .4), track((7.8, -6.6, 1.1), (7.4, -7.0, 1.1), 100, W('hundred', 'a') + .4, 30, .09, -70), jd=NEAR)
b('hundred', k2 - k, 100, slowmo(-.03, .035), cam((-4.6, -5.4, 1.3), (-3.6, -4.6, 1.1), (0, -1.5, .7), (0, -1.0, .7), 40), slow=29, energy=1)
c('hundred', k3 - k2, 'rule')
b('hundred', None, 100, lambda s: 1.1, cam((6.6, -7.0, 1.0), (5.2, -5.2, 1.1), (-1.6, -2.2, 1.2), None, 42), jd=NEAR, up=(.4, '444'))
k = W('twohundred', 'four') - .1; k2 = W('twohundred', 'technically') - .15
b('twohundred', k, 200, rt(W('twohundred', 'two') + .5), track((7.0, -8.8, .8), (6.8, -9.2, .8), 200, W('twohundred', 'two') + .5, 30, .14, -80), jd=NEAR)
b('twohundred', k2 - k, 200, slowmo(-.012, .024), cam((3.2, -3.6, 6.2), (2.4, -3.0, 6.6), (0, -2.0, .4), (0, -1.4, .4), 46), slow=42, ruler=1)
b('twohundred', None, 200, lambda s: 1.1, cam((5.6, -6.6, 1.0), (5.1, -6.2, 1.0), (-1.15, -2.05, .95), None, 46), jd=NEAR, up=(.7, '555'))
# ---------------- pieces
k = W('four', 'and') - .2; k2 = W('four', 'at') - .1; k3 = W('four', 'so') - .15; h = W('four', 'four', 1) + .6
b('four', k, 400, rt(h), cam((12.5, -9.6, 1.9), (11.6, -8.6, 1.8), (0, -2.2, 1.6), (0, -1.2, 1.9), 46, sh=(h, .22)), jd=MID)
b('four', k2 - k, 400, lambda s: 1.2 + s * .5, cam((9.5, -11, 2.2), (6.8, -8.4, 1.6), (0, -.8, 1.0), None, 44), jd=MID, up=(1.6, '777'))
b('four', k3 - k2, 400, slowmo(-.004, .036 / (k3 - k2) * .55), cam((4.6, -6.4, 1.1), (3.8, -5.0, 1.0), (0, -1.9, .8), (0, -1.0, .8), 40), slow=-1)
b('four', None, 400, slowmo(.0155, .009), cam((3.8, -5.0, 1.0), (6.4, -5.8, 1.6), (0, -1.0, .8), (0, -.4, 1.3), 40, 50), slow=-1)
b('slow', None, 400, slowmo(-.06, 1 / 30), cam((1.2, -9.6, 4.0), (.4, -8.2, 3.2), (0, -.4, 1.3), (0, -.2, 1.7), 48), slow=-1)
k = W('eight', 'the') - .15; h = W('eight', 'eight') + .7; k2 = W('eight', 'in') - .15; k3 = W('eight', 'the', 1) - .15
b('eight', k2, 800, rt(min(h, k2 - 1.6)), cam((6.4, -30, 1.6), (6.2, -29, 1.6), (-1.5, 0, 1.6), (-1.2, 0, 2.0), 34, sh=(min(h, k2 - 1.6), .3)), jd=FAR)
b('eight', k3 - k2, 800, slowmo(.0, .0042), cam((-7.8, -7.2, 1.2), (-6.4, -8.0, 2.0), (0, -1.0, 1.2), (0, -.3, 1.8), 48), slow=-1, sandia=1)
b('eight', None, 800, lambda s: 1.2 + s * .6, cam((7.4, -9.6, 1.0), (5.4, -6.4, .7), (0, -.4, .9), (0, -.2, .6), 42), jd=FAR, up=(1.2, '888'))
h = W('sixteen', 'hundred') + .9; k = W('sixteen', 'so') - .2; k2 = W('sixteen', 'you', 1) - .15
b('sixteen', k, 1600, rt(h), cam((8.2, -5.6, 1.5), (8.2, -5.6, 1.6), (0, -1.6, 1.8), (0, -.9, 2.3), 62, sh=(h, .5)))
b('sixteen', k2 - k, 1600, slowmo(-.001, .0033), cam((5.4, -9.4, 1.4), (6.6, -8.0, 2.4), (0, -1.0, 1.2), (0, -.2, 2.0), 50), slow=-1)
b('sixteen', None, 1600, lambda s: 1.0 + s, cam((3.4, -14, 1.5), (2.8, -11.5, 1.4), (-.4, 0, 1.9), None, 46))
b('score', None, 1600, lambda s: 3.6, cam((-9, -13, 1.5), (-6, -9, 1.3), (0, 0, 1.9), None, 46), score=1, hudoff=1)
# ---------------- wall
h = W('seven', 'two') + 1.0; k = max(h + 1.2, W('seven', 'for') - .1); k2 = W('seven', 'the', 1) - .15; k3 = W('seven', 'the', 3) - .2
b('seven', k, 3200, rt(h), cam((13.5, -9.0, 1.8), (13.5, -8.8, 1.9), (0, .4, 2.0), None, 50, sh=(h, .6)))
b('seven', k3 - k, 3200, slowmo(-.0005, .0105 / (k3 - k)), cam((5.6, -7.6, 1.2), (6.8, -6.2, 1.8), (0, -.6, 1.2), (0, .3, 1.6), 46), slow=-1)
b('seven', None, 3200, slowmo(.03, .14), cam((8.4, 13.5, 1.6), (9.4, 15.5, 1.9), (0, 3.0, 1.7), (0, 5.0, 1.5), 48), slow=-1)
h = W('eightb', 'hundred') + .75; k = max(h + 1.5, W('eightb', 'there') + .8); k2 = W('eightb', 'the', 0) - .15
b('eightb', k, 6400, rt(h), cam((12.0, 19, 2.2), (12.4, 20, 2.2), (0, 2.6, 2.2), (0, 4.0, 2.2), 52, sh=(h, .7)))
b('eightb', k2 - k, 6400, slowmo(.01, .16), cam((-15, -13, 7.5), (-13, -14, 8.5), (0, 2.4, 1.2), (0, 3.4, 1.0), 46), slow=-1)
b('eightb', None, 6400, lambda s: 3.6, cam((-44, -127, 1.7), (-46.5, -125.5, 1.7), (-60, -120, 1.25), None, 34), jd=VFAR, up=(1.0, '999'), intact=0, hudoff=1)
k = W('newwall', 'it') - .1; b('newwall', k, 50, lambda s: -9., cam((15, -15, 1.7), (12, -13, 1.6), (0, 2, 3.0), None, 50), env='steel', nocar=1, steel=1, hudoff=1)
b('newwall', None, 1600, slowmo(-.034, .0088), cam((6.4, -11.5, 1.1), (5.6, -9.6, 1.0), (0, -8.6, .9), (0, -2.6, 1.3), 50), env='steel', intact=1, hudoff=1)
k = W('nine', 'up') - .3; k2 = W('nine', 'it') - .2; k3 = W('nine', "that's") - .1; h = W('nine', 'hundred') + .35; BM = dict(env='steel', nocar=1)
b('nine', h, 50, lambda s: -9., cam((34, -46, 3.2), (33, -44, 3.0), (0, -2, 5.0), None, 46), **BM); b('nine', k2 - h, 50, lambda s: -9., cam((33, -44, 3.0), (39, -52, 3.6), (0, -2, 5.0), (0, -2, 8.0), 46, 50, sh=(0, .5)), boom=(0., 1.), **BM); b('nine', k3 - k2, 50, lambda s: -9., cam((7.6, -137, 1.9), (6.4, -135.6, 1.7), (2.3, -127, 1.0), None, 44), env='steel', tnt=1, hudoff=1); b('nine', None, 50, lambda s: -9., cam((-3.4, -122.2, .9), (-2.6, -121.6, .8), (0, -126, .85), None, 38), env='steel', hudoff=1)
# ---------------- space
c('ten', None, 'ten'); c('eleven', None, 'eleven'); k = W('twelve', "we've") - .1; c('twelve', k, 'twelve'); c('twelve', None, 'mountain')
k = W('fifteen', 'new') - .2; k2 = W('fifteen', 'nothing') - .2; k3 = W('fifteen', 'and') - .15; c('fifteen', k, 'three'); c('fifteen', k2 - k, 'nyl'); c('fifteen', k3 - k2, 'probe'); b('fifteen', None, 50, lambda s: -9., cam((3.0, -131.5, 1.5), (2.2, -130.2, 1.35), (0, -127.6, 1.0), None, 36), hudoff=1, cup=1)
# ---------------- bombs
k = W('sixteenb', 'its') - .2 if 0 else W('sixteenb', "it's") - .2; k2 = W('sixteenb', 'all') - .2; c('sixteenb', k, 'hiro'); b('sixteenb', k2 - k, 50, lambda s: -9., cam((-4.6, -132, 1.0), (-3.8, -131, 1.1), (0, -127, .8), None, 36), hudoff=1, kilo=1); c('sixteenb', None, 'dash')
c('twenty', None, 'twenty'); k = W('twentytwo', 'the', 1) - .2; c('twentytwo', W('twentytwo', 'the') - .15, 'big'); c('twentytwo', k - W('twentytwo', 'the') + .15, 'tsar') ; c('twentytwo', None, 'moon', mode=0)
k = W('twentyfour', "we're") - .2; c('twentyfour', k, 'pair'); c('twentyfour', None, 'light')
# ---------------- last
k = W('start', 'eight') - .15; k2 = W('start', 'at') - .15; b('start', k, 50, lambda s: -9., cam((1.6, -119, .7), (1.2, -120.5, .7), (0, -127, .85), None, 34), hudoff=1); c('start', k2 - k, 'number'); c('start', None, 'moonrace')
k = W('city', 'same') - .15; k2 = W('city', 'three') - .2; b('city', k, 50, lambda s: -9., cam((14, -20, 3.0), (11, -16, 2.2), (0, 0, 2.2), None, 46), hudoff=1, nocar=1); b('city', k2 - k, 50, lambda s: -2.2, cam((3.4, -37, 1.0), (2.8, -36.4, 1.0), (0, -30, 1.1), None, 46), hudoff=1); b('city', None, 50, lambda s: -.42, cam((2.6, -8.6, .55), (1.5, -7.4, .5), (0, -4, .95), (0, -3.4, 1.0), 44), hudoff=1, count=1)
k = W('white', 'three') - .2; c('white', k, 'last'); c('white', None, 'dots'); k = W('hole', 'a') - .15; k2 = W('hole', 'you') - .15; c('hole', k, 'crater'); b('hole', k2 - k, 50, lambda s: s - .55, cam((-20, -31, 2.4), (-22, -30, 2.8), (2, -6, 3.0), (6, -2, 2.8), 48, sh=(1.55, .10)), env='house', hudoff=1); c('hole', None, 'moon', mode=1); c('ten10', None, 'moon', mode=2)
# ---------------- no
c('again', None, 'again'); k = W('no', "that's") - .2; c('no', None, 'limit'); c('why', None, 'curve')
k = W('end', 'so') - .2; c('end', k, 'recap'); b('end', None, 50, lambda s: -28.2 + s, cam((3.6, -404, 1.0), (3.9, -404, 2.6), (.2, -386, .9), (.6, -330, 1.6), 38), hudoff=1, end=1, nowall=1)
FR = {}; _b = {}
for i, q in enumerate(S): _b.setdefault(q['sc'], []).append(i)
assert list(_b) == list(SC), [x for x in SC if x not in _b]
for sc, ids in _b.items():
    a, e = SC[sc]; f = a
    for i in ids:
        n = e - f if S[i]['L'] is None else round(S[i]['L'] * FPS_); assert n > 8 and f + n <= e, (sc, i, n, f, e); S[i].update(a=f, n=n, len=n / FPS_)
        for j in range(n): FR[f + j] = (i, j / FPS_)
        f += n
    assert f == e, sc
FL = 540 / math.tan(math.radians(20))
def calm(q):   # calm enough to render every second frame?
    if q['kind'] != 'b': return False
    rate = abs(q['tf'](1.) - q['tf'](.9)) / .1; v = q['kmh'] / 3.6 * rate if min(q['tf'](0), q['tf'](q['len'])) < .06 else 0
    c0, c1 = q['cam'](.45, q['len'] * .45), q['cam'](.45 + .1 / q['len'], q['len'] * .45 + .1); m = np.linalg.norm(np.array(c1['eye']) - c0['eye']) * 10 / max(1, np.linalg.norm(np.array(c0['eye']) - c0['tgt'])); return rate < .7 and v < 3 and m < 1.
for q in S: q['two'] = calm(q)
if __name__ == '__main__':
    for i, q in enumerate(S): print(i, q['kind'], q['sc'], q.get('kmh', q.get('fn')), round(q['a'] / 30, 1), round(q['len'], 1), (round(q['tf'](0), 3), round(q['tf'](q['len']), 3)) if q['kind'] == 'b' else '', 'TWO' if q['two'] else '')
    B = [q for q in S if q['kind'] == 'b']; print('total s', TOT / 30, 'blender frames', sum(q['n'] for q in B), 'to render', sum(q['n'] // 2 + 1 if q['two'] else q['n'] for q in B), 'cine frames', sum(q['n'] for q in S if q['kind'] == 'c'))
