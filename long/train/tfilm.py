# Shot list of the runaway-train film, timed to the narration.   python3 long/train/tfilm.py prints it.
#   sh(scene, seconds, place, sim, clock, camera): clock = (simulated time at the start of the shot, playback speed), one speed per shot
import sys, os, math, json; R = '/home/user/what-if-shorts/'; os.chdir(R); sys.path[:0] = [R + 'cine', R + 'long/train']; import numpy as np
from narrated import timeline
D = 'long/train'; FPS = 30
TL = timeline(D, pad=.45, ch_pad=.7, tail=5., extra=dict(ship=1.4, title=.3, cheat=.5, car=1.3, jam=2.6, house=1.6, beds=1.8, jethit=1.6, pool=.2, jellyhit=1.2, jellyend=1.2, lay=.6, under=1.6, stand=2.2, drop=4.6, shipwait=.6, shiphit=3.0, shipend=2.0, twowait=.6, twohit=7.0, twoend=1.0, nethit=1.4, netback=2.4, hill=1.2, roll=1.6, pyrhit=2.6, faster=3.4, max=4.2, gone=3.4, real=.3))
SC = {n: (round(a * FPS), round((a + b) * FPS)) for n, a, b in TL['scenes']}; TOT = max(b for a, b in SC.values()); TIM = json.load(open(D + '/timing.json'))
def W(sc, w, k=0):
    a, b = [x / FPS for x in SC[sc]]; out = []
    for f, a0, a1, at in TL['voice']:
        if a - .1 <= at < b - .2 or (a == 0 and at < 1):
            for ch in TIM:
                if ch['file'] == f: out += [at + p - a0 - a for x, p, q in ch['words'] if a0 <= p < a1 and x.lower().strip('.,?!').split('-')[0] == w]
    return out[k]
class Fr:      # where the front of the train is, from the stored run
    def __init__(S, k): Z = np.load(f'out/tn/x/{k}_i.npz', allow_pickle=True); S.X = Z['TR'].astype(float); S.f = float(Z['fps'])
    def __call__(S, t):
        q = t * S.f; n = len(S.X) - 1
        if q <= 0: return S.X[0, 0] + S.X[0, 1] * t
        if q >= n: return S.X[-1, 0] + S.X[-1, 1] * (t - n / S.f)
        a = int(q); return S.X[a, 0] * (1 - q + a) + S.X[a + 1, 0] * (q - a)
_F = {}
def fr(k):
    if k not in _F: _F[k] = Fr(k)
    return _F[k]
V0 = 100 / 3.6; free = lambda x0=0.: (lambda t: x0 + V0 * t); still = lambda x: (lambda t: x)
XT = np.array([0., .00204, .00405, .00601, .00802, .01001, .01203, .014, .01604, .01801, .02004, .02202, .024, .02604, .02802, .03, .03204, .03402, .036, .03804, .04002, .042]); XF = np.array([-116., -96.5, -79.3, -64.1, -50.1, -37.5, -25.8, -15.3, -5.4, 3.5, 12., 19.8, 27.1, 34.1, 40.6, 46.8, 52.7, 58.3, 63.5, 68.7, 73.5, 78.2]); xfr = lambda t: -116 + 10000. * t if t < 0 else float(np.interp(t, XT, XF))
e3 = lambda u: u * u * (3 - 2 * u); cl = lambda x: float(np.clip(x, 0, 1)); mixv = lambda a, b, u: np.array(a, float) * (1 - u) + np.array(b, float) * u
def shk(s, sh):
    if not sh or s < sh[0]: return np.zeros(3)
    return np.array([math.sin(s * 61), math.sin(s * 49 + 1), math.sin(s * 55 + 2)]) * sh[1] * math.exp(-(s - sh[0]) * 2.6)
def fix(e0, e1, t0, t1=None, f0=50, f1=None, sh=None):
    def c(u, s, x): w = shk(s, sh); u = e3(u); return dict(eye=tuple(mixv(e0, e1 or e0, u) + w), tgt=tuple(mixv(t0, t1 or t0, u) + w * .6), fov=f0 + ((f1 or f0) - f0) * u)
    return c
def ride(e0, e1, t0, t1=None, f0=50, f1=None, sh=None):      # moves with the front of the train
    g = fix(e0, e1, t0, t1, f0, f1, sh)
    def c(u, s, x): q = g(u, s, x); q['eye'] = (q['eye'][0] + x, *q['eye'][1:]); q['tgt'] = (q['tgt'][0] + x, *q['tgt'][1:]); return q
    return c
def up(g):      # ... on the 4 % slope
    def c(u, s, x): q = g(u, s, x); z = .04 * max(0, x); q['eye'] = (*q['eye'][:2], q['eye'][2] + z); q['tgt'] = (*q['tgt'][:2], q['tgt'][2] + z); return q
    return c
def follow(e0, e1, off, lo, hi, z=2.5, f0=45, f1=None, sh=None, y=0):      # stands still and turns with the train
    g = fix(e0, e1, (0, y, z), None, f0, f1, sh)
    def c(u, s, x): q = g(u, s, x); q['tgt'] = (q['tgt'][0] + min(hi, max(lo, x + off)), *q['tgt'][1:]); return q
    return c
S = []
def sh(sc, L, env, sim, clock, cam, front=None, **k): S.append(dict(sc=sc, L=L, env=env, sim=sim, t0=clock[0], rate=clock[1], cam=cam, front=front or (fr(sim) if sim else free()), **k))
def hit(k, x, at, rate=1.):      # clock such that the front reaches x (metres) at second `at` of the shot
    T = fr(k); lo, hi = -30., 40.
    X = T.X[:, 0]; n = int(X.argmax()) + 1; t = float(np.interp(x, X[:n], np.arange(n) / T.f)) if x > X[0] else (x - X[0]) / T.X[0, 1]; return t - at * rate, rate
def cont(k=-1, skip=0., rate=None):      # carry on where shot k stopped
    q = S[k]; return q['t0'] + q['L'] * q['rate'] + skip, rate or q['rate']
# ================= cold open
k = W('ship', 'and') - .15; a = W('ship', 'titanic') + 1.35
sh('ship', k, 'dock', 'ship', hit('ship', -14, a), ride((-24, -9, 10.5), (-20, -8, 9.5), (30, 0, 5.5), (30, 0, 7), 64, 58), title=1, sun=205)
sh('ship', None, 'dock', 'ship', cont(), follow((-52, -36, 5), (-46, -32, 5), 8, -44, -10, 10, 70, 64, sh=(a - k, .30)), title=1, sun=205, dust=1)
k1 = W('title', 'to', 1) + .3; k2 = W('title', 'things') - .1; b = W('title', 'until') - .1; m = (k2 + b) / 2
sh('title', k1, 'dock', 'ship', hit('ship', 16, .35), fix((48, -36, 7), (56, -34, 9), (8, 0, 8), (12, 0, 7.5), 64, sh=(.3, .25)), title=1, dust=1, sun=140)
sh('title', k2 - k1, 'house', 'house', hit('house', -6, .15), fix((-20, -20, 6), (-18, -20, 6), (3, 0, 3), None, 52, sh=(.15, .1)), dust=1)
sh('title', m - k2, 'wheat', 'beds', hit('beds', 6, 0.), fix((14, -20, 8), (15, -19, 8), (8, 0, 4), None, 60))
sh('title', b - m, 'airport', 'jet', hit('jet', -2, .1), fix((-24, 34, 14), (-22, 33, 13), (2, 6, 3), None, 58, sh=(.1, .15)), dust=1)
sh('title', None, 'green', None, (-1.4, 1.), follow((14, -7, 1.3), (14, -6.6, 1.3), -3, -50, 6, 2.4, 40), free())
# ================= the train and the one rule
a = W('train', 'a') - .1; b = W('train', 'ten') - .1; c = W('train', 'a', 1) - .15; d = W('train', "it's") - .1; e = W('train', 'and') - .15; g = W('train', "it's", 1) - .1
sh('train', a, 'green', None, (6, 1.), ride((15, -10, 2.6), (13, -9, 2.4), (-6, 0, 2.6), None, 44))
sh('train', b - a, 'green', None, (7.4, 1.), ride((60, -90, 60), (-160, -110, 74), (-90, 0, 0), (-420, 0, 0), 56), two=1)
sh('train', c - b, 'green', None, (12, 1.), ride((-22, -8.5, 1.1), (-34, -8.0, 1.1), (-30, 0, 1.9), (-46, 0, 2.2), 62))
sh('train', d - c, 'green', None, (-2.2, 1.), follow((22, -6.2, 1.5), (22, -6.0, 1.5), -4, -60, 60, 2.6, 34, 52), big='100 km/h')
sh('train', e - d, 'green', None, (20, 1.), ride((13, -13, 9), (6, -15, 10), (-14, 0, 2.0), (-24, 0, 2.0), 54))
sh('train', None, 'green', None, (-5.2, 1.), fix((66, -1.9, 1.9), (66, -1.9, 1.9), (0, 0, 3.0), None, 15, 12))
a = W('cheat', 'it') - .1; b = W('cheat', 'everything') - .15; c = W('cheat', "nobody's") - .15; d = W('cheat', "let's") - .15
sh('cheat', a, 'green', None, (40, 1.), ride((5.5, -3.8, 5.2), (4.8, -3.6, 5.0), (-3, 0, 3.2), None, 50))
sh('cheat', b - a, 'green', None, (30, 1.), ride((-1.2, -4.2, .62), (-5.2, -4.0, .62), (-3.4, 0, .7), (-7.4, 0, .7), 48))
sh('cheat', c - b, 'green', None, (3.2, 1.), follow((200, -34, 18), (196, -32, 17), -10, 40, 170, 1, 36))
sh('cheat', d - c, 'green', None, (25, 1.), ride((4.6, -2.7, 4.1), (4.0, -2.4, 4.1), (-1.9, 0, 3.5), None, 40))
sh('cheat', None, 'green', 'car', hit('car', -1, 3.6), fix((9.5, -2.7, 1.4), (8.8, -2.6, 1.35), (-5, 0, 1.5), None, 46))
# ================= small things
a = W('car', 'the') + .9; b = a + 1.65; c = W('car', 'the', 1) - .15
sh('car', b, 'green', 'car', hit('car', -1, a), follow((13.5, -7.2, 1.9), (13.5, -7.0, 1.9), 1, -4, 40, 1.6, 48, 40, sh=(a, .07)), dust=1)
sh('car', c - b, 'green', 'car', hit('car', -1, .55, .24), fix((9.4, -4.2, 1.5), (11.5, -4.4, 1.5), (.5, 0, 1.2), (3.0, 0, 1.3), 50), slow=.24, res=('ninety', '99.97'), dust=1)
sh('car', None, 'green', 'car', hit('car', 14, 0., .8), ride((11, -7.5, 2.2), (9.5, -7.8, 2.6), (.5, 0, 1.6), None, 50), dust=1)
a = W('jam', 'forty') - .1; b = W('jam', 'and') - .5; c = W('jam', 'ninety') - .2
sh('jam', a, 'dusk', 'jam', hit('jam', -1.5, b + 1.1), fix((-9, -8, 2.4), (-4, -8.4, 2.0), (6, 0, 1.0), (16, 0, 1.0), 56))
sh('jam', b - a, 'dusk', 'jam', cont(), fix((150, -9, 3.2), (138, -8, 3.0), (90, 0, .6), (80, 0, .6), 50))
sh('jam', c - b, 'dusk', 'jam', cont(), follow((26, -13, 4.2), (30, -13, 4.4), 4, -2, 70, 1.6, 54, 50, sh=(1.1, .08)), dust=1)
sh('jam', None, 'dusk', 'jam', cont(), ride((34, 16, 10), (30, 17, 12), (4, 0, 1.5), None, 52), dust=1, res=('ninety', '99.5'))
a = W('house', 'two') + 1.0; b = W('house', 'ninety') - .25; c = W('house', 'the') - .1
sh('house', a, 'house', 'house', hit('house', -6, b + -.2 + .1), fix((-6, -24, 3.4), (1, -23, 3.0), (0, 0, 3.4), None, 48))
sh('house', b - a, 'house', 'house', cont(), follow((-23, -17, 5.0), (-22, -17, 5.0), 8, -13, 4, 3.2, 58, 54, sh=(b - a - .1, .12)), dust=1)
S[-1]['t0'] = hit('house', -6, b - a - 1.0)[0]; S[-2]['t0'] = S[-1]['t0'] - S[-2]['L']
sh('house', c - b, 'house', 'house', cont(), follow((34, -16, 5), (38, -16, 5), 0, 0, 40, 3.0, 56), dust=1, res=('ninety', '99.9'))
sh('house', None, 'house', 'house', hit('house', -6, .35, .30), fix((17, -14, 4.6), (22, -14, 5.2), (1, 0, 3.0), (8, 0, 2.8), 58), dust=1, slow=.3)
a = W('beds', 'nineteen') - .15; b = W('beds', 'this') - .7; c = W('beds', 'and') - .2; d = W('beds', 'the', 2) - .1
sh('beds', a, 'wheat', 'beds', (-6, 1.), fix((-16, -20, 3.0), (-8, -21, 3.4), (8, 0, 3.0), (10, 0, 3.0), 52), front=still(-140))
sh('beds', b - a, 'wheat', 'beds', hit('beds', 0, b - a + .5), fix((-14, -13, 15), (-6, -16, 17), (12, 0, 2.6), None, 58))
sh('beds', c - b, 'wheat', 'beds', cont(), follow((21, -19, 6), (30, -20, 6), 7, 4, 60, 3.4, 58, sh=(.5, .06)))
sh('beds', d - c, 'wheat', 'beds', hit('beds', 2, 0., .30), fix((-3, -11, 8.5), (10, -13, 9), (6, 0, 3.6), (18, 0, 3.6), 60), slow=.3, res=('half', '99.5'))
sh('beds', None, 'wheat', 'beds', hit('beds', 62, 0., .75), ride((13, -8, 4.4), (11, -7, 3.8), (0, 0, 2.6), None, 50))
# ================= the jumbo jet
a = W('jetpark', 'a') - .1
sh('jetpark', a, 'airport', 'jet', (-20, 1.), fix((-8, 52, 2.4), (-12, 49, 2.6), (0, 14, 4.2), None, 50), front=still(-300))
sh('jetpark', None, 'airport', 'jet', hit('jet', -3, 5.6), fix((-52, 34, 30), (-44, 36, 26), (0, -2, 1), None, 58))
a = W('jethit', 'because') - .15; b = W('jethit', 'the', 2) - .15; c = W('jethit', 'the', 3) - .15; r = .9
sh('jethit', r + 2.4, 'airport', 'jet', hit('jet', -3, r), follow((-40, 27, 8), (-36, 28, 8), 6, -30, 14, 3.4, 58, 54, sh=(r, .15)), dust=1, res=('three', '97'))
sh('jethit', a + 1.9 - r - 2.4, 'airport', 'jet', hit('jet', -4, .3, .25), fix((17, 19, 13), (24, 16, 12), (1, 0, 3), (8, 0, 3), 56), slow=.25, dust=1)
sh('jethit', b - a - 1.9, 'airport', 'jet', hit('jet', 30, 0., .8), fix((62, -46, 34), (70, -40, 30), (8, 0, 2), None, 58), dust=1)
sh('jethit', c - b, 'airport', 'jet', (4.2, .8), fix((-20, 12, 17), (-14, 10, 21), (2, -2, 2), None, 62))
sh('jethit', None, 'airport', 'jet', (6.0, .8), fix((-22, 44, 3.4), (-19, 40, 3.2), (0, 8, 4.4), None, 58))
# ================= jelly
a = W('pool', 'like') - .1; b = W('pool', "that's") - .1; c = W('pool', 'two') - .15
sh('pool', a, 'jelly', None, (0, 1.), ride((-34, -3.5, 9.5), (-26, -2.5, 8.2), (30, 0, 1.5), None, 56), notjelly=1)
sh('pool', b - a, 'jelly', 'jelly', (-30, .5), fix((-12, -25, 7), (6, -27, 8), (22, 0, 1.6), (27, 0, 1.6), 56), front=still(-200), two=1)
sh('pool', c - b, 'jelly', 'jelly', (-30, .5), fix((3, -9.5, 5.8), (8, -9.5, 6.0), (13, 0, 4.0), (19, 0, 4.0), 48), front=still(-200), two=1)
sh('pool', None, 'jelly', 'jelly', hit('jelly', 0, SC['pool'][1] / 30 - SC['pool'][0] / 30 - c + .05), fix((-34, -13, 8), (-31, -13, 7.4), (6, 0, 2.0), None, 50))
a = W('jellyhit', 'the') - .15; b = W('jellyhit', 'so') - .1; c = W('jellyhit', 'and') - .1
sh('jellyhit', a, 'jelly', 'jelly', hit('jelly', 0, .05, .75), follow((8, -20, 7), (30, -21, 7), 9, 2, 70, 2.6, 60, sh=(.05, .1)))
sh('jellyhit', b - a, 'jelly', 'jelly', hit('jelly', 0, .1, .40), fix((-10, -9, 11), (-2, -10, 13), (7, 0, 2), (18, 0, 2), 62), slow=.4)
sh('jellyhit', c - b, 'jelly', 'jelly', hit('jelly', 14, 0., .45), ride((14, -21, 10), (10, -21, 10.5), (2, 0, 2.0), None, 58), slow=.45)
sh('jellyhit', None, 'jelly', 'jelly', hit('jelly', 37, 0., .55), fix((74, -12.5, 2.8), (76, -12, 2.8), (46, 0, 2.6), None, 56), slow=.55)
sh('jellyend', None, 'jelly', 'jelly', hit('jelly', 58, 0., .5), ride((25, -19, 7), (21, -17, 6), (-2, 0, 2.2), None, 54), res=('sixty', '69'))
# ================= the Eiffel Tower
a = W('lay', 'ten') - .1; b = W('lay', "that's") - .1; c = W('lay', 'so') - .15
sh('lay', a, 'paris', 'eiffel_still', (0, 1.), fix((-150, 150, 30), (-140, 158, 46), (0, -40, 100), (0, -50, 120), 72), front=still(-900), two=1)
sh('lay', b - a, 'paris', 'eiffel_still', (0, 1.), fix((-70, 24, 3), (-66, 26, 3), (0, -50, 66), (0, -50, 90), 78), front=still(-900), two=1)
sh('lay', c - b, 'paris', None, (0, 1.), ride((16, 9, 3), (14, 8, 2.8), (-8, 0, 2.5), None, 46), free(-700), sun=30)
sh('lay', None, 'paris', None, (0, 1.), fix((-150, 120, 62), (-138, 126, 58), (0, 10, 14), None, 66), free(-128), lie=1)
a = W('under', 'the') - .15; b = W('under', 'we') - .1
sh('under', a, 'paris', None, (0, 1.), follow((-34, 21, 4), (-26, 22, 4), 12, -20, 22, 9, 66), free(-31), lie=1)
sh('under', b - a, 'paris', None, (0, 1.), fix((74, -6, 6), (70, -7, 5), (0, 2, 10), None, 52), free(2), lie=1, sun=110)
sh('under', None, 'paris', None, (0, 1.), fix((150, 96, 70), (170, 92, 74), (20, 14, 8), None, 58), free(150), lie=1)
a = W('stand', 'and') - .15; b = W('stand', 'the', 2) - .15; c = W('stand', "it's") - .1; d = W('stand', "that's") - .1; h = 1.0
sh('stand', a - h, 'paris', 'eiffel', hit('eiffel', -61, a), fix((-112, 66, 5), (-110, 62, 5), (-24, -30, 60), (-24, -30, 52), 80))
sh('stand', b - a + h, 'paris', 'eiffel', cont(), follow((-92, 27, 6), (-88, 28, 6), 14, -72, -20, 7, 62, sh=(h, .1)), dust=1)
sh('stand', c - b, 'paris', 'eiffel', hit('eiffel', 34, .5), follow((74, 30, 8), (78, 30, 9), 10, 30, 62, 10, 66, sh=(.5, .1)), dust=1)
sh('stand', d - c, 'paris', 'eiffel', (7.5, 1.), fix((-60, 34, 3), (-54, 32, 3), (-20, -44, 120), (-16, -44, 140), 84))
sh('stand', None, 'paris', 'eiffel', (11.5, 1.), fix((-230, 170, 60), (-215, 182, 80), (10, -40, 95), None, 70), res=('air', '98', 0), two=1)
a = W('drop', 'we') - .15; b = W('drop', 'there') - .1; c = W('drop', 'ninety') - .1
sh('drop', a, 'paris', 'eiffel_drop', (1.2, 1.), fix((-95, 50, 4), (-91, 48, 4), (-34, 6, 14), None, 60))
sh('drop', c + .4 - a, 'paris', 'eiffel_drop', cont(), fix((-210, 130, 48), (-200, 134, 52), (10, -10, 110), (10, 6, 70), 78, sh=(4.6, .4)), dust=1, two=0)
sh('drop', W('drop', 'and', 1) - c - .5, 'paris', 'eiffel_drop', cont(), fix((108, 104, 12), (102, 106, 14), (0, 0, 46), (0, 0, 36), 82), dust=1, res=('ninety', '91'))
sh('drop', None, 'paris', 'eiffel_drop', cont(), fix((-111, 74, 20), (-98, 88, 26), (16, -6, 22), None, 76), dust=1)
# ================= Titanic
a = W('shipwait', 'fifty') - .15; b = W('shipwait', 'surely') - .15
sh('shipwait', a, 'dock', 'ship', (-30, 1.), fix((-92, 118, 8), (-84, 112, 9), (0, 10, 22), (0, 0, 22), 70), front=still(-400), sun=218, two=1)
sh('shipwait', b - a, 'dock', 'ship', (-30, 1.), fix((-30, -128, 3.5), (-28, -120, 3.5), (2, -60, 21), (2, -50, 21), 76), front=still(-400), sun=218, two=1)
sh('shipwait', None, 'dock', 'ship', hit('ship', -14, SC['shipwait'][1] / 30 - SC['shipwait'][0] / 30 - b + .5), ride((-34, -10, 11), (-30, -9, 10), (24, 0, 7), None, 62), sun=218)
a = W('shiphit', 'out') + .05; b = W('shiphit', 'those') + .1; c = W('shiphit', 'they') + .1; h = .5
sh('shiphit', a, 'dock', 'ship', hit('ship', -14, h, .8), follow((-44, -26, 6), (-40, -27, 6), 4, -40, -10, 8, 60, sh=(h, .3)), sun=218, dust=1)
sh('shiphit', b - a, 'dock', 'ship', hit('ship', 12, .35, .8), fix((52, 26, 5), (62, 28, 6), (10, 0, 7), (16, 0, 7), 66, sh=(.3, .25)), sun=140, dust=1)
sh('shiphit', c - b, 'dock', 'ship', hit('ship', 34.5, 0., .30), fix((45, -14, 15), (53, -13.5, 14), (24, 1, 11.5), (32, 1, 10), 60), slow=.3, sun=140, dust=1)
sh('shiphit', None, 'dock', 'ship', hit('ship', 48, 0., .7), fix((104, -30, 12), (110, -28, 11), (40, 0, 6), None, 62), sun=140, dust=1)
a = W('shipend', 'the') - .15; b = W('shipend', 'and') - .1
sh('shipend', a, 'dock', 'ship', (5.2, .9), fix((118, -62, 22), (122, -56, 24), (30, 0, 8), None, 58), sun=140, res=('eighty', '80'))
sh('shipend', b - a, 'dock', 'ship', (7.5, .9), fix((46, -17, 5), (42, -16, 5), (14, 0, 8), None, 62), sun=140)
sh('shipend', None, 'dock', 'ship', (11, .9), fix((150, -130, 60), (160, -118, 66), (10, 0, 8), None, 62), sun=140, two=1)
# ================= the second train
a = W('twowait', 'and') - .1; b = W('twowait', 'another') - .15; T_ = SC['twowait'][1] / 30 - SC['twowait'][0] / 30
sh('twowait', a, 'snow', None, (0, 1.), ride((8.5, -3.3, .75), (7, -3.1, .75), (-6, 0, 3.0), None, 62), free(-900))
sh('twowait', b - a, 'snow', None, (0, 1.), ride((-60, -30, 16), (-90, -34, 18), (30, 0, 2), (0, 0, 2), 58), free(-700))
sh('twowait', None, 'snow', 'train2', hit('train2', -1, T_ - b + .35), fix((-10, 14, 3.4), (-7, 12.6, 3.2), (6, 0, 2.4), None, 58))
a = W('twohit', 'every') - .1; b = W('twohit', 'the', 1) - .1; c = W('twohit', 'the', 2) - .1; d = W('twohit', 'and') - .15; L = SC['twohit'][1] / 30 - SC['twohit'][0] / 30
sh('twohit', a + .6, 'snow', 'train2', hit('train2', -1, .35), follow((18, -19, 4), (24, -20, 4.4), 6, -10, 60, 2.6, 58, sh=(.35, .15)), dust=1)
sh('twohit', b - a - .6, 'snow', 'train2', cont(), ride((-30, -60, 44), (0, -66, 50), (70, 0, 0), (110, 0, 0), 60), dust=1)
sh('twohit', c - b, 'snow', 'train2', cont(), ride((52, -26, 6), (44, -27, 7), (18, 0, 2), None, 60), dust=1)
sh('twohit', d - c, 'snow', 'train2', cont(), ride((36, 32, 20), (30, 34, 24), (4, 0, 1), None, 62), dust=1)
sh('twohit', (L - d) / 2, 'snow', 'train2', (22., 1.), ride((-60, -70, 40), (-50, -76, 46), (10, 0, 0), None, 62), dust=1)
sh('twohit', None, 'snow', 'train2', (31.5, 1.), ride((40, -32, 19), (34, -33, 20), (4, 0, 1.5), None, 60), dust=1)
a = W('twoend', 'we') - .1; b = W('twoend', 'the') - .15
sh('twoend', a, 'snow', 'train2', (36.2, 1.), ride((20, -26, 15), (16, -25, 14), (-2, 0, 2.0), None, 54), res=('forty', '47'))
sh('twoend', b - a, 'snow', 'train2', (37.6, .8), ride((90, -70, 40), (80, -76, 44), (-60, 0, 0), None, 60))
sh('twoend', None, 'snow', 'train2', (32.3, 1.), fix((410, -86, 50), (440, -100, 60), (560, 0, 0), (600, 0, 0), 62))
# ================= the net
a = W('netwait', 'catch') - .15; b = W('netwait', 'this') - .1; c = W('netwait', 'basically') - .1; T_ = SC['netwait'][1] / 30 - SC['netwait'][0] / 30
sh('netwait', a, 'desert', None, (0, 1.), ride((30, -34, 13), (24, -36, 14), (-30, 0, 1), None, 52), free(-700))
sh('netwait', b - a, 'desert', None, (0, 1.), ride((13, 7, 2.6), (12, 6.6, 2.5), (-4, 0, 2.7), None, 42), free(-600))
sh('netwait', c - b, 'desert', 'net', (-30, 1.), fix((-46, -34, 4), (-40, -30, 4.4), (0, 10, 8), None, 70), front=still(-400), two=1)
sh('netwait', None, 'desert', 'net', hit('net', -1, T_ - c + .3), fix((60, -26, 15), (56, -22, 13), (-10, 0, 5), None, 66))
NT = lambda v: float(np.interp(-v, -fr('net').X[60:300, 1] * 3.6, np.arange(60, 300) / 30.)); a = W('nethit', 'and') - .1; b = W('nethit', 'fifty', 1) - .15; c = W('nethit', "it's", 1) - .3; w8, w5, w2 = [W('nethit', x, i) for x, i in (('eighty', 0), ('fifty', 1), ('twenty', 0))]
sh('nethit', a, 'desert', 'net', hit('net', -1, .05, .5), follow((34, -30, 9), (60, -34, 10), 8, 0, 110, 4, 66))
sh('nethit', b - a, 'desert', 'net', (NT(80) - (w8 - a), 1.), ride((34, -20, 6), (30, -18, 5), (-10, 0, 5), None, 58), res=('eighty', '80', 0))
sh('nethit', c - b, 'desert', 'net', (NT(50) - (w5 - b), (NT(20) - NT(50)) / (w2 - w5)), fix((70, -86, 48), (84, -80, 44), (66, 0, 2), (76, 0, 2), 72), res=('fifty', '50', 1), res2=('twenty', '20', 0))
L = SC['nethit'][1] / 30 - SC['nethit'][0] / 30; te = NT(.0); sh('nethit', None, 'desert', 'net', (te - (L - c - .5) * .28, .28), fix((156, -12, 3.6), (150, -9, 3.2), (130, 0, 3), None, 48))
a = W('netback', 'and') - .1; b = W('netback', 'that') - .15; c = W('netback', 'we', 1) - .15; d = W('netback', "we've") - .15
sh('netback', a, 'desert', 'net', (te - .5, .5), follow((118, -30, 9), (112, -32, 10), -8, 0, 200, 3, 60))
sh('netback', b - a, 'desert', 'net', (te + 2.2, 1.), fix((60, -96, 46), (40, -100, 48), (60, 0, 2), (30, 0, 2), 72))
sh('netback', c - b, 'desert', 'net', (te + 4.6, 1.), ride((38, -26, 8), (34, -28, 9), (-6, 0, 4), None, 60), res=('ninety', '96', 0))
sh('netback', d - c, 'desert', 'net', (te + 9., 1.), follow((-150, -34, 7), (-160, -36, 8), 4, -420, 40, 3, 60))
sh('netback', None, 'desert', 'net', (te + 14., 1.), ride((17, -8, 2.8), (15, -7.6, 2.7), (-8, 0, 2.6), None, 48))
# ================= the hill
a = W('hill', 'this') - .15; b = W('hill', 'no') - .1; c = W('hill', 'the') - .1; d = W('hill', 'it') - .1; e = W('hill', 'nothing') - .1; H = 'hill'
sh('hill', a, 'alps', None, (-8, 1.), ride((14, -10, 2.8), (13, -9, 2.6), (-8, 0, 2.6), None, 46), H)
sh('hill', b - a, 'alps', None, (-14, 1.), fix((-90, -40, 16), (-90, -40, 26), (700, 0, 24), (700, 0, 24), 62), H, two=1)
sh('hill', c - b, 'alps', None, (-1.2, 1.), follow((60, -15, 4.5), (60, -14, 4.5), 10, -80, 140, 3, 58), H)
sh('hill', d - c, 'alps', None, (14, 1.), up(ride((10, -12, 5), (-6, -13, 7), (-12, 0, 3), (-22, 0, 2), 58)), H)
sh('hill', e - d, 'alps', None, (24., 73. / (e - d)), fix((420, -185, 78), (760, -185, 96), (640, 0, 22), (1080, 0, 40), 66), H, res=('stops', '0', 1))
sh('hill', None, 'alps', None, (95., 1.), fix((1702, -108, 76), (1698, -106, 75.8), (1618, 0, 66), None, 60), H, two=1)
a = W('roll', 'so') - .1; b = W('roll', 'you', 1) - .15
sh('roll', a, 'alps', None, (101., 2.), fix((1690, -11, 71), (1684, -11, 71), (1630, 0, 69), None, 48), H)
sh('roll', b - a, 'alps', None, (118., 4.), fix((1000, -230, 100), (960, -230, 96), (1300, 0, 50), (1100, 0, 44), 70), H)
sh('roll', None, 'alps', None, (140., 7.), fix((330, -210, 82), (250, -210, 76), (640, 0, 20), (420, 0, 12), 68), H)
# ================= the pyramid
a = W('pyr', 'so') - .1; b = W('pyr', 'the') - .15; c = W('pyr', 'six') - .1; d = W('pyr', 'six', 1) - .1; T_ = SC['pyr'][1] / 30 - SC['pyr'][0] / 30
sh('pyr', a, 'giza', 'pyr100', (-14, 1.), ride((-30, -13, 14), (-24, -11, 12), (60, 0, 12), None, 58), free(-120))
sh('pyr', b - a, 'giza', 'pyr100', (-30, 1.), fix((-240, -60, 5), (-232, -58, 5), (0, 0, 40), (0, 0, 66), 66), still(-900), two=1)
sh('pyr', c - b, 'giza', 'pyr100', (-30, 1.), fix((-300, -330, 70), (-270, -350, 90), (0, 0, 56), None, 46), still(-900), two=1)
sh('pyr', d - c, 'giza', 'pyr100', (-30, 1.), fix((-132, -112, 6), (-128, -104, 10), (-60, -40, 60), (-60, -40, 70), 70), still(-900), two=1)
sh('pyr', None, 'giza', 'pyr100', hit('pyr100', -115, T_ - d + .3), ride((-42, -10, 13), (-38, -9, 12), (60, 0, 32), (60, 0, 26), 66))
a = W('pyrhit', 'it') + .35; b = W('pyrhit', 'after') - .1; c = W('pyrhit', 'the') - .15
sh('pyrhit', a, 'giza', 'pyr100', hit('pyr100', -115, .3), follow((-150, -30, 6), (-146, -32, 6), 6, -140, -112, 7, 56, sh=(.3, .25)), dust=1)
sh('pyrhit', b - a, 'giza', 'pyr100', cont(), fix((-165, 26, 18), (-172, 28, 20), (-100, 0, 8), None, 56), dust=1, res=('stopped', '0', 0))
sh('pyrhit', c - b, 'giza', 'pyr100', (9.5, 1.), fix((-150, -7, 3.4), (-146, -6, 3.2), (-108, 0, 6), None, 60))
sh('pyrhit', None, 'giza', 'pyr100', (11.9, .02), fix((-210, -190, 60), (-240, -230, 80), (-20, 0, 50), None, 58), two=1)
a = W('faster', 'this') - .1; b = W('faster', 'and') + .15; c = W('faster', "there's") - .1; X3 = 'pyr3000'
sh('faster', a, 'giza', X3, (-3.4, 1.), ride((20, -13, 3), (17, -12, 2.8), (-10, 0, 2.6), None, 50), blur=1)
sh('faster', b - a, 'giza', X3, hit(X3, -114, b - a - 1.1), fix((-250, -190, 34), (-246, -194, 36), (-70, 0, 40), None, 60, sh=(b - a - 1.1, .5)), dust=1, big='3,000 km/h')
sh('faster', c - b + .8, 'giza', X3, hit(X3, 98, .2, .4), fix((250, -76, 12), (262, -78, 14), (110, 0, 26), None, 62, sh=(.3, .4)), slow=.4, sun=140, dust=1)
sh('faster', None, 'giza', X3, (2.6, .9), fix((300, -210, 60), (290, -230, 66), (50, 0, 44), None, 60), sun=140, dust=1)
a = W('max', 'ten') - .1; b = W('max', 'at') - .1; c = W('max', 'eight') - .3; X = 'pyrX'
sh('max', a, 'giza', X, (-.0125, .0036), fix((-196, -48, 12), (-200, -50, 13), (-128, 0, 14), None, 66), xfr, slow=.0036, big='36,000 km/h')
sh('max', b - a, 'giza', X, (.0003, .0085), fix((-250, -240, 60), (-262, -250, 64), (-20, 0, 50), None, 60), xfr, slow=.0085, dust=1)
sh('max', c - b, 'giza', X, (.018, .10), fix((-300, -430, 60), (-340, -500, 80), (0, 0, 80), (0, 0, 110), 62), xfr, slow=.1, notrain=1, dust=1)
sh('max', None, 'giza', X, (.10, 1.), fix((-420, -1500, 90), (-440, -1700, 130), (0, 0, 330), (0, 0, 560), 70, sh=(.05, 6.)), xfr, notrain=1, dust=1)
sh('gone', None, 'giza', X, (13., 1.), fix((200, -400, 46), (190, -370, 38), (-30, 0, 14), None, 60), xfr, notrain=1, dust=1)
# ================= what is real
a = W('real', 'six') - .1; b = W('real', 'or') - .1; c = W('real', 'and') - .1; d = W('real', 'an') - .1; e = W('real', 'still') - .15; g = W('real', 'it', 1) - .1
sh('real', a, 'green', None, (3, 1.), ride((14, -9, 2.6), (13, -8.6, 2.5), (-7, 0, 2.6), None, 46))
sh('real', b - a, 'giza', 'pyr100', (11.9, .02), fix((-250, -120, 30), (-262, -126, 34), (-40, 0, 44), None, 60), two=1)
sh('real', c - b, 'alps', None, (60., 1.), fix((700, -170, 72), (712, -170, 74), (1150, 0, 46), None, 60), H)
sh('real', d - c, 'dusk', None, (0, 1.), ride((26, -5, 2.0), (24, -5, 2.0), (-10, 0, 2.6), None, 30), free(-500))
sh('real', (e - d) / 2, 'dusk', None, (0, 1.), ride((-3, -4.4, .8), (-9, -4.4, .8), (-9, 0, .8), (-15, 0, .8), 54), free(-420))
sh('real', (e - d) / 2, 'dusk', None, (0, 1.), ride((4.8, -3, 4.1), (4.2, -2.8, 4.1), (-1.9, 0, 3.4), None, 42), free(-350))
sh('real', g - e, 'dusk', None, (0, 1.), ride((40, -70, 40), (-120, -84, 50), (-60, 0, 0), (-300, 0, 0), 56), free(-300), two=1)
sh('real', None, 'dusk', None, (0, 1.), fix((60, -2.1, 1.8), (60, -2.1, 1.8), (0, 0, 2.6), None, 16, 14), free(-190))
sh('last', None, 'dusk', None, (0, 1.), fix((3.9, -19.5, 2.3), (3.4, -18.6, 2.1), (-1.2, 0, 2.2), (-.6, 0, 2.2), 56), free(-26), wait=1)
# ---- frames
FR = []
def close():
    i = 0
    for n, a, b in TL['scenes']:
        A, B = SC[n]; Q = [q for q in S if q['sc'] == n]; assert Q and Q[-1]['L'] is None or n, n; s = 0.
        for j, q in enumerate(Q): q['a'] = A + round(s * FPS); q['L'] = q['L'] or (B - q['a']) / FPS; assert q['L'] > .3, (n, j, q['L']); s += q['L']; q['n'] = (B if j == len(Q) - 1 else A + round(s * FPS)) - q['a']; q['len'] = q['n'] / FPS
        assert abs(Q[-1]['a'] + Q[-1]['n'] - B) < 2, n
    S.sort(key=lambda q: q['a']); assert all(p['a'] + p['n'] == q['a'] for p, q in zip(S, S[1:])), 'gap'
    for i, q in enumerate(S): FR.extend((i, k / FPS) for k in range(q['n']))
    assert len(FR) == TOT
close()
for q in S:
    if isinstance(q['front'], str): q['front'] = None
    if q['rate'] <= .5 and q['sim'] != 'pyrX': q['two'] = 1      # slow motion: every second frame is enough
if __name__ == '__main__':
    for i, q in enumerate(S): print(i, q['a'], f"{q['a']/30:.1f}s", q['sc'], round(q['len'], 1), q['env'], q['sim'], round(q['t0'], 2), '->', round(q['t0'] + q['len'] * q['rate'], 2), 'x' + str(round(q['rate'], 2)))
    print('total', TOT / 30, 'half-rate frames saved', sum(q['n'] // 2 for q in S if q.get('two')), 'dust frames', sum(q['n'] for q in S if q.get('dust')))
