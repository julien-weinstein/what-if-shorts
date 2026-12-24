# The film: sets, cameras and shots, timed to the narration.   python jfilm.py  prints the shot list
import sys, os, math, json; R = '/home/user/what-if-shorts/'; sys.path[:0] = [R + 'cine']; os.chdir(R)
import numpy as np
from narrated import timeline
D = 'long/any-height'; FPS_ = 24; TL = timeline(D, pad=.42, ch_pad=.75, tail=3.4, extra=dict(storm=1.8, no=.8, montage=1.0, stop=.3, three=1.0, eight=.8, straps=1.6, miss=2.0, go=1.9, land=3.4, throw=3.4, stairs=1.0, slow=.6, last=.8))
SC = {n: (round(a * FPS_), round((a + b) * FPS_)) for n, a, b in TL['scenes']}; TOT = max(b for a, b in SC.values()); TIM = json.load(open(D + '/timing.json'))
e3 = lambda u: u * u * (3 - 2 * u); cl = lambda x: float(np.clip(x, 0, 1)); lerp = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
def cam(e0, e1, t0, t1, f0=40, f1=None, roll=0.): return lambda u, s, X: dict(eye=lerp(e0, e1, e3(u)), tgt=lerp(t0, t1, e3(u)), fov=f0 + ((f1 or f0) - f0) * e3(u), roll=roll)
def fol(e0, e1, t0=(0, 0, .1), t1=None, f0=46, f1=None, roll=0.): return lambda u, s, X: dict(eye=tuple(np.array(X) + lerp(e0, e1, e3(u))), tgt=tuple(np.array(X) + lerp(t0, t1 or t0, e3(u))), fov=f0 + ((f1 or f0) - f0) * e3(u), roll=roll)
def see(e0, e1, d0=(0, 0, 0), d1=None, f0=46, f1=None, k=1.): return lambda u, s, X: dict(eye=lerp(e0, e1, e3(u)), tgt=tuple(np.array(X) + lerp(d0, d1 or d0, e3(u))), fov=f0 + ((f1 or f0) - f0) * e3(u))
def lin(a, v): return lambda t: a + v * t
def hit(at, when, v): return lambda t: at + (t - when) * v          # simulated moment `at` falls on second `when` of the shot
def pw(*P): xs, ys = zip(*P); return lambda t: float(np.interp(t, xs, ys)) if t <= xs[-1] else ys[-1] + (t - xs[-1]) * (ys[-1] - ys[-2]) / (xs[-1] - xs[-2])
def word(sc, w, k=0):   # seconds from the start of a scene to a spoken word
    a, b = [x / FPS_ for x in SC[sc]]; out = []
    for f, a0, a1, at in TL['voice']:
        if a - .1 <= at < b - .2:
            for ch in TIM:
                if ch['file'] == f: out += [at + p - a0 - a for x, p, q in ch['words'] if a0 <= p < a1 and x.lower().strip('.,?!').split('-')[0] == w]
    return out[k]
S = []
def shot(sc, L, env, tf, cm, **k): S.append(dict(sc=sc, L=L, env=env, tf=tf, cam=cm, **k))
W = word
# ---- cold
shot('air', None, 'cold', lin(6.35, .15), fol((1.5, -1.9, 3.3), (3.1, -3.6, 1.5), (0, 0, -.2), (0, 0, .1), 66, 58), title=1)
shot('stop', None, 'cold', lin(7.52, .03), fol((3.0, -4.0, .9), (-3.6, -3.3, .1), (0, 0, .1), (0, 0, .15), 52, 44), hud=1, two=1)
k = W('ask', 'but') ; shot('ask', k - .1, 'cold', pw((0, 7.78), (1.2, 8.1), (3, 9.4), (9, 14.5)), lambda u, s, X: dict(eye=(-52 + 2.2, -66 - 2.6, 304.3), tgt=tuple(X), fov=58 - 38 * u), hud=1)
shot('ask', None, 'cold', lin(11.2, .75), fol((.5, -.9, 4.6), (-.6, -1.2, 5.2), (0, .2, 0), None, 74), hud=1)
# ---- day one
k = W('wake', 'hit'); shot('wake', k - .55, 'ceil', lin(.1, .33), cam((2.5, -2.9, 1.55), (1.9, -2.4, 1.5), (.2, .3, 1.45), (.1, .2, 1.5), 50), tag='DAY 1')
shot('wake', None, 'ceil', hit(1.35, .6, .32), cam((1.5, -1.6, 2.15), (1.7, -1.9, 1.9), (0, 0, 2.2), (0, .1, 1.9), 46))
k1, k2 = W('pick', 'one'), W('pick', 'two'); shot('pick', k1 - 1.4, 'y_talk', lin(.6, .55), cam((-3.2, -3.6, 1.5), (-2.6, -3.0, 1.5), (-.4, 0, 1.3), (-.5, 0, 1.4), 38))
shot('pick', k2 - k1 + .3, 'y_t1', hit(1.61, 1.5, .55), cam((2.6, -5.8, 1.3), (2.2, -5.2, 1.3), (-.9, 0, 1.5), (-.8, 0, 1.5), 46), hud=1, line=1.)
shot('pick', None, 'y_t2', hit(1.75, 1.3, .55), cam((2.9, -5.6, .7), (2.5, -5.0, .7), (-.9, 0, 1.9), (-.8, 0, 1.9), 52), hud=1, line=2.)
k, k2 = W('leo', 'who'), W('leo', 'he'); shot('leo', k - .1, 'y_talk', lin(.7, .9), cam((2.6, -4.2, 1.6), (2.0, -3.7, 1.5), (0, 0, 1.1), (.1, 0, 1.15), 40))
shot('leo', k2 - k + .1, 'cr1', lin(.4, .55), cam((9, -31, 213), (6.5, -28, 213.5), (.3, -18.5, 210.9), (.4, -18.5, 211), 40), name='LEO')
shot('leo', None, 'y_talk', lin(6.6, .75), cam((-1.9, -2.3, 1.6), (-1.5, -2.0, 1.6), (.5, 0, 1.35), (.55, 0, 1.4), 38))
k = W('three', 'straight'); shot('three', k + .1, 'y_t3s', hit(2.65, k + .15, .62), cam((3.4, -8.2, 1.0), (3.1, -7.6, .9), (-.8, 0, 2.5), (-.7, 0, 2.2), 58, 58), hud=1, line=3.)
shot('three', None, 'y_t3s', lin(2.63, .42), cam((2.4, -2.8, .7), (2.1, -2.5, .8), (0, 0, .8), (0, .1, .45), 42), hud=1)
k = W('force', 'three', 0); shot('force', k - .15, 'y_talk', lin(9.6, .3), cam((-1.6, -2.2, 1.5), (-1.4, -2.0, 1.5), (.5, 0, 1.3), (.5, 0, 1.3), 40), napkin=1)
shot('force', None, 'y_t3s', lin(2.60, .028), cam((1.7, -2.3, .45), (1.4, -1.9, .4), (0, 0, .75), (0, 0, .65), 40), force=(60, '3 m ÷ 0.05 m'), two=1)
k = W('knees', 'but'); shot('knees', W('knees', 'fold') + 1.6, 'y_two', hit(2.65, W('knees', 'fold') + .1, .6), cam((0, -7.6, 1.7), (0, -6.6, 1.5), (0, 0, 1.9), (0, 0, 1.2), 46), split=1)
shot('knees', None, 'y_two', pw((0, 2.60), (4, 2.80), (9, 3.4)), cam((0, -5.2, .9), (0, -4.6, .85), (0, 0, .85), (0, 0, .75), 46), split=2)
shot('rule', None, 'y_t3b', pw((0, 1.12), (4.2, 1.95), (6, 2.55), (8, 3.0)), cam((.9, -2.6, .25), (1.2, -3.0, .35), (0, 0, 2.6), (0, 0, 2.2), 62), hud=1)
# ---- up
k = W('roof', 'and'); shot('roof', k - .1, 'roof', hit(1.2, k - 1.5, .6), cam((1.5, -8.5, 1.9), (2.3, -7.6, 2.2), (10, .3, 2.6), (10, .2, 3.2), 48), tag='DAY 4')
shot('roof', None, 'roof', pw((0, 1.75), (3.6, 2.5), (6, 3.4)), cam((13.6, -5.2, 6.6), (13.2, -4.4, 6.3), (10.4, 0, 5.9), (10.9, 0, 5.8), 44), hud=1)
k = W('apex', 'if'); shot('apex', k - .1, 'sign', pw((0, 1.9), (5, 2.38), (8, 2.6)), cam((3.4, -2.6, 9.6), (3.1, -1.9, 10.2), (0, 2.6, 9.6), (0, 2.8, 10.0), 44), hud=1, zero=1)
k2 = W('apex', 'going'); shot('apex', k2 - k, 'sign', lin(2.42, .4), cam((-2.6, 1.2, 9.8), (-2.2, 1.3, 9.7), (0, 3.2, 9.5), (0, 3.3, 9.6), 44), hud=1)
shot('apex', None, 'five', lin(3.4, .3), cam((1.2, 5.4, 18.4), (1.0, 4.2, 19.6), (0, 2.6, 13.0), (0, 1.0, 9.0), 58))
k = [W('montage', w) for w in ('a bus', )] if 0 else [W('montage', 'bus'), W('montage', 'billboard'), W('montage', 'church'), W('montage', 'and')]
shot('montage', 2.7, 'bus', hit(2.03, k[0] + .1, .7), cam((4.2, -7.4, 1.5), (3.6, -6.6, 1.8), (-1.8, 0, 2.4), (-2.6, 0, 2.8), 50), hud=1)
shot('montage', 1.7, 'sign', hit(2.45, .85, .75), cam((6.5, -9, 5.2), (5.6, -8.2, 6.2), (0, 3, 9.2), (0, 3, 9.8), 46), hud=1)
shot('montage', 1.8, 'church', hit(3.5, .85, .8), cam((7.5, -7.5, 25.2), (6.0, -5.5, 27.6), (0, 3, 25.5), (0, 3.6, 26.8), 48), hud=1)
shot('montage', None, 'stairs', lin(4.6, 1.0), cam((.2, .3, 62.4), (0, .2, 61.2), (.3, 0, 40), (.2, 0, 40), 66))
k = W('gary', 'gary', 1) ; shot('gary', W('gary', 'this') - .2, 'gbench', lin(.9, .8), cam((1.9, -3.7, 1.35), (1.4, -3.2, 1.25), (0, 0, .95), (0, 0, .95), 40))
shot('gary', k - W('gary', 'this') + 1.9, 'gbench', lin(4.0, .5), cam((1.25, -1.5, 1.15), (1.0, -1.35, 1.1), (.42, -.15, .9), (.42, -.15, .95), 38), name='GARY')
shot('gary', None, 'gbench', lin(6.6, .8), cam((-1.7, -2.6, 1.25), (-1.4, -2.4, 1.2), (0, 0, .85), (0, 0, .9), 38))
k = W('eight', 'forty'); shot('eight', k - .3, 'y_g8', hit(2.48, k - .75, .8), cam((4.2, -8.0, 1.2), (3.6, -7.0, 1.0), (-.8, 0, 5.6), (-.3, -.2, 1.6), 66, 52), hud=1)
shot('eight', W('eight', 'you') - k + .2, 'y_g8', lin(2.45, .12), cam((2.9, -3.0, .6), (2.6, -2.7, .55), (0, -.2, .9), (0, -.4, .45), 46), force=None, two=1, big='45 km/h')
shot('eight', 2.6, 'y_talk', lin(5.2, .3), cam((-1.6, 2.1, 1.4), (-1.4, 1.8, 1.45), (-.62, 0, 1.4), (-.62, 0, 1.45), 36))
shot('eight', None, 'y_g8', lin(3.9, .3), cam((.3, -1.2, 3.5), (.1, -1.0, 3.0), (0, -.9, 0), (0, -.9, 0), 46))
k = W('fifteen', 'half'); shot('fifteen', k - .1, 'five', lin(.0, .1), cam((9, -15, 1.6), (6.5, -13, 1.7), (0, 3, 3.0), (0, 3, 9.8), 58))
k2 = W('fifteen', "that's"); shot('fifteen', k2 - k, 'five', lin(.4, .05), cam((3.2, -5.0, 16.6), (2.2, -3.0, 18.6), (0, 2.2, 8), (0, 1.6, 2), 60), half=1)
shot('fifteen', None, 'five', hit(1.05, W('fifteen', 'you', -1) - k2 + .2, .75), cam((8, -13, 2.0), (6, -10, 3.4), (0, 1.5, 6), (0, 2.5, 12), 58), hud=1, floors=1)
# ---- famous
k = W('clip', 'by'); shot('clip', k, 'over', hit(1.99, 2.3, .62), cam((-1.5, -11, 1.7), (-1.5, -10, 1.7), (-1.2, 0, 3.0), (-1.4, 0, 3.0), 50), tag='DAY 9', phone=0)
shot('clip', None, 'over', pw((0, 1.0), (4.5, 3.0), (6, 3.8)), cam((-1.6, -10, 1.8), (-1.8, -9.4, 1.8), (-1.2, 0, 3.0), (-1.4, 0, 3.0), 50), phone=1)
k, k2 = W('hoop', 'you', 1), W('hoop', 'every'); shot('hoop', k, 'hoop', pw((0, 1.25), (2.4, 2.25), (5, 3.0)), cam((3.4, -3.4, 1.0), (3.0, -2.5, 1.7), (0, .4, 2.6), (0, .5, 3.1), 52), hud=1)
shot('hoop', k2 - k, 'homer', hit(3.22, (k2 - k) * .62, .5), fol((2.4, 1.9, .5), (1.9, 2.4, -.1), (0, 0, .5), None, 58), hud=1)
shot('hoop', None, 'hoop', lin(2.7, .5), cam((-3.2, -5.6, 1.5), (-2.6, -4.8, 1.5), (0, .3, 1.8), (0, .4, 1.9), 48), ban=1)
k, k2 = W('bag', 'because'), W('bag', 'thirty'); k3 = W('bag', 'sixty'); shot('bag', k - .1, 'bag30', lin(0, .1), cam((17, -21, 2.0), (11, -20, 4.2), (0, -4, 2.2), (0, -4, 2.8), 52, 48))
shot('bag', k2 - k - .3, 'bag30', pw((0, 5.62), (4.5, 6.05), (8, 6.4)), cam((5.5, -6.5, 11.5), (4.2, -5.0, 10.2), (0, 0, 3.8), (0, .6, 3.2), 52), stopd=1)
shot('bag', k3 - k2, 'bag30', pw((0, 2.6), (1.4, 5.6), (3, 6.3)), cam((13, -17, 5.0), (12, -15.5, 6.5), (0, -4, 15), (0, 0, 5.0), 76, 58), hud=1)
shot('bag', None, 'bag60', pw((0, 6.6), (1.5, 7.85), (4, 9.1)), fol((3.2, -3.4, 5.5), (3.6, -3.6, 5.8), (0, 0, 0), None, 60), hud=1)
k = W('record', 'so'); shot('record', k - .1, 'bag60', pw((0, 4.35), (6, 5.4)), fol((5.0, -5.5, 2.6), (5.8, -4.6, 3.2), (0, 0, -.6), None, 60), ladder=1)
shot('record', None, 'homer', lin(.1, .1), cam((38, -20, 9), (46, -14, 9), (70, 10, 9), (72, 18, 9.5), 46), chant=1)
shot('offer', None, 'drop', lin(0, 0), cam((11.4, -5.6, 1.35), (12.3, -4.7, 1.3), (13.2, -1.05, 1.15), (13.2, -1.05, 1.15), 42))
k = W('water', 'the'); shot('water', k - .1, 'y_talk', lin(7.3, .7), cam((-1.6, -2.6, 1.55), (-1.3, -2.3, 1.55), (.3, 0, 1.3), (.45, 0, 1.35), 40))
k2 = W('water', 'they'); shot('water', k2 - k, 'water', pw((0, .7), (4, 2.6), (7, 3.4)), fol((3.4, -4.4, 1.6), (2.6, -3.6, 2.6), (0, 0, -.2), None, 58), hud=1)
shot('water', None, 'water', pw((0, 3.1), (1.2, 3.54), (6, 5.4)), cam((5.5, -9.5, 1.3), (4.8, -8.6, 1.6), (0, 0, 3.2), (0, 0, .8), 50), hud=1)
# ---- limits
shot('carry', 3.7, 'strap', lin(.1, .12), cam((2.6, -2.8, 1.25), (2.2, -1.2, 1.3), (0, -.15, 1.1), (0, -.2, 1.15), 42))
shot('carry', None, 'strap', lin(.55, .24), cam((-6.5, 4.2, 1.1), (-5.2, 3.5, 1.0), (0, -.2, 1.5), (0, -.2, 1.4), 40))
shot('straps', None, 'strap', pw((0, 1.40), (1.0, 1.57), (1.9, 1.85), (4.6, 4.2)), cam((3.9, 2.9, .8), (3.7, 2.7, .9), (0, -.3, 1.7), (0, -.4, .55), 54, 46), hud=1)
k, k2, k3 = W('sensor', 'gary'), W('sensor', 'his'), W('sensor', 'if'); shot('sensor', k, 'strap', pw((0, 1.9), (3, 3.2), (6, 4.0)), fol((.8, -1.6, -3.4), (.7, -1.8, -3.0), (0, 0, .3), None, 64), hud=1)
shot('sensor', k2 - k, 'strap', pw((0, 1.555), (6, 1.625), (9, 1.68)), cam((2.5, -2.1, .9), (2.3, -1.8, 1.0), (0, -.25, 1.15), (0, -.25, 1.35), 42), two=1)
shot('sensor', k3 - k2, 'strap', lin(4.6, .1), cam((1.7, -2.0, 1.0), (1.4, -1.7, .85), (.1, -.7, .2), (.1, -.7, .2), 40), force=(126, 'Gary’s chest sensor'))
shot('sensor', None, 'strap', lin(5.2, .1), cam((.4, -.6, 4.2), (.2, -.7, 6.4), (.1, -.7, 0), (.1, -.7, 0), 42))
shot('alone', None, 'strap', pw((0, 4.35), (7, 5.0)), fol((4.6, -6.5, 1.2), (9, -13, 4), (0, 0, 0), None, 44), two=1)
k, k2 = W('drop', "there's"), W('drop', 'and', 0); shot('drop', k - .1, 'drop', lin(0, 0), cam((9, -9, 303.5), (5.5, -7, 301.5), (0, -1, 300.6), (0, -1, 299.8), 50), hud=1)
shot('drop', k2 - k, 'drop', lin(0, 0), cam((1.9, 1.3, 300.4), (1.6, 1.1, 300.2), (.6, -1.0, 280), (.6, -1.0, 280), 62), wind=11)
rel = W('drop', 'let') - k2 + .1; shot('drop', None, 'drop', lambda t, r=rel: max(0, t - r), lambda u, s, X: dict(eye=(4.2 - .3 * u, -6.2 + .3 * u, 300.4), tgt=tuple(X), fov=44, roll=0.), hud=1)
dd = SC['drop'][1] / 24 - SC['drop'][0] / 24 - k2 - rel; n1, n2 = 3.7, 3.4; tt = (SC['drift'][1] - SC['drift'][0]) / 24; sl = (9.15 - dd) / tt; shot('drift', n1, 'drop', lin(dd, sl), fol((2.4, -2.7, 1.6), (3.0, -2.2, 2.2), (0, 0, -.1), None, 60), hud=1)
shot('drift', n2, 'drop', lin(dd + n1 * sl, sl), fol((-.6, -.4, 6.0), (-.9, -.4, 7.5), (0, 0, 0), None, 58), hud=1, off=1)
shot('drift', None, 'drop', lin(dd + (n1 + n2) * sl, sl), fol((3.6, -4.4, 2.2), (2.2, -7.6, 1.0), (0, 0, -.3), (-.6, 0, -.6), 54, 62), hud=1)
shot('miss', None, 'drop', pw((0, 9.27), (1.0, 9.41), (3.2, 10.6), (5, 12.5)), cam((20.5, -9.8, 1.9), (20.0, -9.2, 1.7), (12.2, -1.2, 2.6), (11.8, -1.8, 1.2), 54))
k, k2 = W('no', 'you', 1), W('no', 'and'); k3 = W('no', 'you', 2); shot('no', k, 'no', lin(.3, .5), cam((9.4, -15.0, 1.8), (9.6, -14.6, 1.75), (12.0, -2.0, .8), (12.0, -2.0, .8), 40))
shot('no', k3 - k, 'no', lin(1, .4), cam((14, -13, 2.2), (14.6, -12.4, 2.4), (44, -34, 8), (50, -8, 9), 50))
shot('no', k2 - k3 + .1, 'no', lin(1.4, .4), cam((12.4, -5.0, 3.0), (12.6, -4.6, 3.3), (12.4, -1.9, .2), (12.5, -1.8, .2), 44))
shot('no', None, 'no', hit(2.75, .5, .9), cam((9.3, -14.9, 1.6), (9.5, -14.4, 1.6), (9.9, -11.6, 1.42), (10.0, -11.6, 1.48), 36))
# ---- nobody
k = W('fraud', 'the million'.split()[1]) - .25; shot('fraud', k, 'y_talk', lin(5.4, .3), cam((-1.7, 1.9, 1.7), (-1.4, 1.5, 1.6), (-.62, 0, 1.35), (-.62, 0, 1.4), 38), fake=1)
shot('fraud', None, 'jet', lin(3.5, 1.0), fol((3.2, 3.8, -1.2), (2.8, 4.4, -.4), (0, 0, .1), None, 48))
k = W('twist', 'the'  , 1) if 0 else W('twist', 'air') - .2; shot('twist', k, 'cold', lin(9.6, .3), fol((3.4, -3.8, 1.2), (2.8, -3.2, 3.0), (0, 0, 0), None, 54), hud=1)
shot('twist', None, 'cold', lin(11.6, .30), fol((2.0, -2.4, 3.8), (-1.6, -2.6, 4.4), (0, 0, 0), None, 60), chart=1)
k, k2, k3 = W('net', 'and landed'.split()[1]), W('net', 'he'), W('net', 'it'); shot('net', 4.6, 'net', lin(.3, .55), fol((2.6, -3.0, 1.1), (2.9, -2.4, 1.6), (0, 0, 0), None, 56), hud=1)
shot('net', k - 4.6 - .3, 'net', pw((0, 3.0), (k - 4.9, 5.15)), fol((-.8, -1.6, 5.2), (-.4, -1.4, 6.0), (0, .3, 0), None, 62), hud=1)
shot('net', k2 - k + 1.5, 'net', pw((0, 5.2), (.5, 5.4), (2.4, 6.5), (4, 7.8)), cam((41, -7, 65), (38, -5, 63), (0, 0, 57), (0, 0, 53.5), 50), hud=1)
shot('net', None, 'net', lin(8.0, .5), cam((1.5, -13, 65), (4, -21, 72), (0, 0, 57), (0, 0, 56), 48))
k = W('quit', 'leo') - .2; shot('quit', k, 'bench', lin(3.0, .7), cam((2.4, -3.0, 1.3), (2.9, -3.8, 1.5), (0, 0, .85), (0, 0, .9), 40))
shot('quit', None, 'cr1', lin(.9, .4), cam((13, -36, 207), (15, -40, 206), (0, -18.5, 211), (0, -18.5, 212), 40))
# ---- tower
k, k2 = W('storm', 'two'), W('storm', 'snaps'); shot('storm', k - .1, 'cr1', lin(.3, .35), cam((52, -86, 236), (34, -66, 226), (0, -18, 206), (0, -18, 210), 46), tag='DAY 30')
shot('storm', k2 - k - .4, 'cr1', lin(1.6, .3), cam((1.6, -21.5, 216.5), (1.2, -21, 215.2), (.6, -18.9, 205), (.6, -19.2, 200), 60), alt='210 m')
shot('storm', None, 'cr1', pw((0, 2.8), (.5, 3.0), (1.6, 3.6), (4, 5.6)), cam((6.4, -25.5, 211.8), (6.0, -25.0, 211.5), (0, -18.6, 210.7), (.3, -18.6, 210.2), 46), shake=.5)
k, k2 = W('hang', 'the power'.split()[1]) - .2, W('hang', 'and') - .1; shot('hang', k, 'cr1', lin(5.4, .8), cam((-3.8, -23, 212.5), (-3.0, -22.4, 212.0), (1.4, -18.6, 210), (1.6, -18.6, 210), 48))
shot('hang', k2 - k, 'cr1', lin(6.6, .8), cam((-30, -78, 2.4), (-24, -70, 2.4), (0, -18, 90), (0, -18, 160), 66), climb=1)
shot('hang', None, 'cr1', lin(8.2, .8), cam((3.6, -20.6, 218), (3.4, -20.4, 217.2), (1.8, -19, 208), (1.8, -19, 206), 58))
k = W('line', "there's", 1) - .1; shot('line', k, 'go', lin(.1, .05), cam((-5.4, -13.8, 235.2), (-3.8, -14.6, 234.6), (-1.7, -17.0, 233.5), (-1.7, -17.1, 233.6), 44))
shot('line', None, 'go', lin(.3, .05), cam((-7, -10.5, 236.5), (-8, -9.6, 237.4), (0, -18.5, 232), (0, -18.5, 231), 50))
k, k2 = W('grab', 'but') - .1, W('grab', "you'd") - .1; shot('grab', k, 'go', lin(.1, .1), cam((-16.2, -36.2, .45), (-16.0, -35.6, .45), (-13.8, -28.5, 5), (-13.4, -27, 6.5), 74))
shot('grab', k2 - k + 1.4, 'strap', lin(4.8, .1), cam((1.5, -2.2, .5), (1.3, -2.0, .5), (.1, -.7, .2), (.1, -.7, .25), 38), memory=1)
shot('grab', None, 'cr1', lin(9.2, .5), cam((4.6, -21.6, 210.6), (4.2, -21.2, 210.4), (1.8, -18.6, 209.8), (1.8, -18.6, 209.8), 40))
k, k2, k3, k4 = W('number', 'two') - .1, W('number', 'pick') - .1, W('number', 'pick', 1) - .1, W('number', 'how') - .1; shot('number', k, 'go', lin(.2, .1), cam((-13.6, -35.8, .5), (-13.9, -35.0, .5), (-13.6, -26, 9), (-13, -24, 12), 76))
shot('number', k2 - k, 'go', lin(.4, .05), cam((-40, -70, 215), (-32, -60, 236), (0, -18, 222), (0, -18, 232), 46), alt='233 m')
shot('number', k3 - k2, 'low', pw((0, 5.0), (2.4, 7.03), (5, 9.4)), see((-11, -26, 235.4), (-10, -25.6, 235.8), (.5, .4, -.4), None, 32), tag='229 m: TOO LOW', hud=1, ghost=1)
shot('number', k4 - k3, 'go', pw((0, 7.5), (1.6, 8.30), (4, 8.6)), cam((-7, -21.5, 234.8), (-6.2, -20.9, 234.6), (1.6, -16, 236), (2.6, -15.6, 234.2), 52), tag='TOO HIGH: A FALL', hud=1, ghost=1)
k5 = W('number', 'three') - .5; shot('number', k5 - k4, 'go', lin(.3, .12), cam((-13.7, -29.4, 1.55), (-14.0, -29.8, 1.6), (-14.93, -31.2, 1.4), (-14.93, -31.2, 1.5), 40))
shot('number', None, 'y_t3b', hit(2.72, 1.5, .45), cam((2.3, -3.4, .9), (2.0, -3.0, .85), (0, 0, 1.4), (0, 0, .8), 46), memory=1)
k, k2 = W('wind', 'you'), W('wind', 'so') - .1; shot('wind', k2, 'steps', lin(0, .05), cam((2.6, -37.5, 2.2), (1.4, -36.5, 2.0), (0, -28, 8), (0, -28, 10), 60), number=236)
shot('wind', None, 'steps', lin(.6, 1.0), fol((-1.2, -5.0, .5), (.4, -5.0, .7), (-.3, 0, .15), None, 44), steps=1)
shot('go', None, 'go', pw((0, .25), (2.55, 1.32), (3.1, 1.54), (3.7, 1.72), (5, 2.2)), cam((-12.6, -34.6, .7), (-12.9, -34.9, .7), (-14.9, -31.0, 1.3), (-14.7, -30.6, 2.6), 58, 66), hud=1, shake=.35)
# ---- top
k = W('rise', 'leo') - .5; shot('rise', 1.9, 'go', lin(1.75, .55), fol((-1.6, -3.0, -4.6), (-1.2, -2.6, -5.0), (.1, .4, 1.2), None, 74), hud=1)
shot('rise', k - 1.9, 'go', pw((0, 2.9), (k - 1.9, 5.0)), fol((-3.6, -3.0, 2.4), (-4.4, -2.0, 3.0), (.3, .5, -.6), None, 66), hud=1)
shot('rise', None, 'go', pw((0, 5.02), (3.6, 5.26), (7.2, 5.48), (9, 5.7)), cam((5.2, -30.0, 208.4), (5.6, -30.2, 209.4), (-2.4, -19.4, 209.4), (-2.4, -19.4, 211.6), 56), hud=1)
k, k2, k3 = W('slow', 'fifty') if 0 else W('slow', 'the edge'.split()[1]) - .2, W('slow', 'your'), W('slow', 'and', 1) - .1; shot('slow', k, 'go', pw((0, 5.32), (W('slow', 'twenty') + .1, 5.475), (W('slow', 'ten') + .1, 6.0), (k, 6.45)), fol((-2.6, -4.6, .9), (-1.8, -4.4, .2), (.2, 1, .8), (.2, 1, 1.4), 58), hud=1, left=1)
shot('slow', k3 - k, 'go', pw((0, 6.5), (3.4, 7.05), (6, 7.4)), cam((-9.6, -12.6, 234.0), (-9.2, -12.2, 234.1), (-3.0, -18.8, 233.9), (-2.4, -18.4, 235.2), 54), hud=1, left=1)
shot('slow', None, 'go', lin(7.52, .03), fol((3.2, -4.2, .9), (-2.8, -4.4, .5), (0, 0, .1), None, 50), hud=1, two=1)
k = W('land', 'fold'); shot('land', k - .1, 'go', pw((0, 7.72), (k, 8.33)), cam((6.6, -20.4, 234.0), (6.4, -20.0, 233.9), (1.4, -16, 235.8), (2.8, -15.6, 234.0), 48), hud=1)
shot('land', None, 'go', pw((0, 8.30), (1.4, 8.60), (4, 10.4), (6, 11.6)), cam((5.6, -18.2, 233.7), (5.2, -18.9, 234.1), (2.8, -15.4, 233.7), (2.8, -15.4, 233.9), 44), hud=1, force=(7, '3 m ÷ 0.5 m'))
k, k2 = W('throw', 'leo') - .1, W('throw', 'eleven') - .1; k3 = W('throw', 'second') - .2; shot('throw', k, 'cr2', lin(1.1, 1.1), cam((-6.0, -20.5, 235.4), (-5.6, -20.3, 235.2), (-1.2, -18.2, 233.2), (-1.0, -18.4, 231.4), 50))
shot('throw', k2 - k, 'cr2', lin(6.95, 1.1), cam((5.6, -22.6, 210.6), (5.0, -22.4, 210.5), (1.2, -18.6, 210), (1.0, -18.6, 209.9), 46))
shot('throw', k3 - k2 + .5, 'cr2', lin(9.6, .7), cam((-3.2, -21.6, 214.6), (-3.0, -21.4, 214.2), (.6, -18.7, 209.4), (.6, -18.7, 209.4), 50))
shot('throw', 3.0, 'cr2', pw((0, 10.75), (.5, 11.0), (2, 11.9), (6, 16.2)), cam((3.4, -23.4, 216.6), (3.2, -23.2, 217.0), (0, -19, 206), (-.4, -19.2, 200), 58), shake=.4)
shot('throw', None, 'cr2', lin(12.4, .9), cam((-4.4, -21.8, 214.5), (-4.2, -21.6, 214.2), (-.6, -19.0, 205), (-.6, -19.0, 203), 66))
k = W('sit', 'for') - .1; k2, k3 = W('sit', 'then') - .1, W('sit', 'how') - .3; shot('sit', k, 'cr2', lin(31.4, 1.0), cam((-6.4, -20.2, 234.8), (-5.8, -20.0, 234.6), (-1.6, -18.3, 232.6), (-1.6, -18.3, 232.8), 48))
shot('sit', k2 - k, 'sit', lin(2.6, .7), cam((0, -29, 235.4), (0, -26.8, 234.8), (0, -18, 233.0), (0, -18, 233.1), 44))
shot('sit', k3 - k2, 'sit', hit(6.5, 1.2, .9), cam((.1, -16.3, 235.0), (.1, -16.5, 235.1), (.05, -18.9, 231.8), (.05, -19.1, 231.2), 62))
shot('sit', None, 'sit', lin(8.6, .8), cam((-1.8, -20.9, 233.7), (-1.6, -20.6, 233.7), (.1, -17.9, 233.4), (.1, -17.9, 233.4), 38))
shot('stairs', None, 'stairs', lin(3, 1.0), cam((0, .1, 61.6), (0, .1, 65.2), (.1, 0, 30), (.1, 0, 30), 62, 70), climb=2)
k, k2 = W('last', 'the'), W('last', 'where') - 1.7; shot('last', k2, 'cold', lin(7.45, .03), fol((-3.4, -4.6, .5), (3.6, -4.8, 1.6), (0, 0, .1), None, 48, 56), two=1)
shot('last', None, 'last', pw((0, .95), (1.7 + .75, 2.07), (4, 2.9), (12, 4.3)), lambda u, s, X: (lambda v: dict(eye=(4.2 + 56 * v, -38.6 - 190 * v, 1.4 + 150 * v), tgt=lerp((1.5, -34, 1.35), (0, -14, 116), v ** .8), fov=46 + 20 * v))(e3(cl((s - 3.4) / 5.2))), end=1)
def slow_enough(q):   # is the picture calm enough to render every second frame and interpolate the ones between?
    z = np.load(f"out/nf/{Z[q['env']]}.npz", allow_pickle=True); X, nm, fps = z['X'], [str(x) for x in z['names']], 120.; ix = [i for i, x in enumerate(nm) if x.split('_')[0] in ('m', 'g', 'l') and x[1:2] == '_']; h = nm.index('g_pelvis' if q['env'] in ('drop', 'y_g8') else 'l_pelvis' if 'm_pelvis' not in nm else 'm_pelvis'); off = OFF.get(q['env'], (0, 0, 0)); worst = []
    def pr(s): t = max(0, q['tf'](s)); at = lambda tt: X[min(len(X) - 1, max(0, int(round(tt * fps))))]; H = np.mean([at(t + d)[h] for d in (-.12, -.06, 0, .06, .12)], 0) + off; c = q['cam'](min(1, s * FPS_ / q['n']), s, H); e, g = np.array(c['eye'], float), np.array(c['tgt'], float); f = g - e; dist = np.linalg.norm(f); f /= dist; r = np.cross(f, [0, 0, 1.]); r /= np.linalg.norm(r); u = np.cross(r, f); return e, f, r, u, 960 / math.tan(math.radians(c['fov']) / 2), at(t)[ix] + off, g
    for s in np.linspace(0, q['n'] / FPS_ - .05, 14):
        A, B = pr(s), pr(s + 1 / FPS_); P = np.concatenate([(A[5] + B[5]) / 2 * 0 + A[5], A[6][None], A[6][None] * 1 + (0, 0, 1.)]); P2 = np.concatenate([B[5], A[6][None], A[6][None] + (0, 0, 1.)]); f = lambda C, Q: np.stack([(Q - C[0]) @ C[2], (Q - C[0]) @ C[3]], 1) / np.maximum(.3, (Q - C[0]) @ C[1])[:, None] * C[4]; worst.append(np.abs(f(B, P2) - f(A, P)).max())
    return float(np.sort(worst)[-2])
OFF = dict(cold=(-52, -66, 0), steps=(.07, -31.21, .1), last=(1.5, -34, .1)); Z = {}
for l in open(D + '/jsets2.py'):
    if l.startswith('for k in ') and 'ENV[' in l: _k = l.split("'")[1].split(); Z.update({('y_' + k if "'y_'" in l else k): 'j_' + ('t3b' if k == 'two' else k) for k in _k})
Z.update(ceil='j_ceil', hoop='j_hoop', net='j_net', water='j_water', stairs='j_stairs', bench='j_bench', gbench='j_gbench', no='j_no', last='j_t1')
FR = {}; _b = {}
for i, q in enumerate(S): _b.setdefault(q['sc'], []).append(i)
assert list(_b) == list(SC), [x for x in SC if x not in _b]
for sc, ids in _b.items():
    a, b = SC[sc]; f = a
    for i in ids:
        n = b - f if S[i]['L'] is None else round(S[i]['L'] * FPS_); assert n > 6 and f + n <= b, (sc, i, n, f, b); S[i].update(a=f, n=n)
        for j in range(n): FR[f + j] = (i, j / n, j / FPS_, n, f)
        f += n
    assert f == b, sc
for q in S: q['mv'] = slow_enough(q); q['two'] = q['mv'] < 27 and q['env'] not in ('water', 'stairs')
if __name__ == '__main__':
    for i, q in enumerate(S): print(i, q['sc'], q['env'], round(q['a'] / 24, 1), round(q['n'] / 24, 1), 't', round(q['tf'](0), 2), round(q['tf'](q['n'] / 24), 2), 'mv', round(q['mv'], 1), 'TWO' if q['two'] else '')
    print('frames', TOT, 'min', TOT / 24 / 60, 'to render', sum((q['n'] + 1) // 2 if q.get('two') else q['n'] for q in S))
