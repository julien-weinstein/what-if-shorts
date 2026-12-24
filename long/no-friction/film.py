# The film: sets, cameras and shots, timed to the narration.   python film.py list | stills SCENE.frac/... | render [scenes] | sheet
import sys, os, math, json; R = '/home/user/what-if-shorts/'; sys.path[:0] = [R + 'long/no-friction', R + 'cine']; os.chdir(R)
import numpy as np
from narrated import timeline
D = 'long/no-friction'; FPS_ = 24; TL = timeline(D, pad=.42, ch_pad=.75, tail=2.6, extra=dict(land=.6, ouch=1.6, out=.6, drift=1.0, flip=.5, slide=1.0, shirt=2.2))
SC = {n: (round(a * FPS_), round((a + b) * FPS_)) for n, a, b in TL['scenes']}; TOT = max(b for a, b in SC.values())
e3 = lambda u: u * u * (3 - 2 * u); cl = lambda x: float(np.clip(x, 0, 1)); lerp = lambda a, b, u: tuple(np.array(a, float) * (1 - u) + np.array(b, float) * u)
def cam(e0, e1, t0, t1, f0=38, f1=None, roll=0., ap=0., foc=None, ease=True): return lambda u, s, X: dict(eye=lerp(e0, e1, e3(u) if ease else u), tgt=lerp(t0, t1, e3(u) if ease else u), fov=f0 + ((f1 or f0) - f0) * (e3(u) if ease else u), roll=roll, ap=ap, **({'foc': foc} if foc else {}))
def lin(a, v): return lambda t: a + v * t
def word(sc, w, k=0, exact=False):   # seconds from the start of a scene to a spoken word
    a, b = [x / FPS_ for x in SC[sc]]; out = []
    for f, a0, a1, at in TL['voice']:
        if a - .1 <= at < b:
            for ch in json.load(open(D + '/timing.json')):
                if ch['file'] == f: out += [at + p - a0 - a for x, p, q in ch['words'] if a0 <= p < a1 and (x.lower().strip('.,?!') == w if exact else x.lower().strip('.,?!').startswith(w))]
    return out[k]
# (scene, length in s or None = rest, set, simulated time, camera, extras for the finish)
S = []
def shot(sc, L, env, tf, cm, **k): S.append(dict(sc=sc, L=L, env=env, tf=tf, cam=cm, **k))
def build_shots():
    # ---- cold open
    shot('hook', 4.6, 'walk', lin(0, .1), cam((4.9, -1.7, 1.9), (4.3, -.9, 1.6), (-.5, .9, .95), (-.4, 1.1, .95), 44, 40), title=1)
    shot('hook', None, 'walk', lin(.4, .1), cam((.55, 4.6, 1.5), (.35, 3.9, 1.35), (0, 0, 1.0), (0, 0, 1.0), 40, 38), door=1)
    k = word('switch', 'friction'); shot('switch', k + 1.0, 'switch', lambda t, k=k: t - k - .1, cam((.05, .62, 1.27), (.03, .46, 1.24), (0, 0, 1.2), (0, 0, 1.2), 34), flip=k + .1)
    shot('switch', None, 'idle', lin(1.15, .55), cam((3.9, .9, 1.25), (3.6, .9, 1.2), (0, .1, .9), (0, .1, .85), 38))
    shot('rule', 7.6, 'idle', lin(1.75, .21), cam((2.6, 1.9, .9), (2.9, .4, .7), (0, .05, .8), (0, -.1, .45), 40), bones=1)
    shot('rule', None, 'idle', lin(2.2, .5), cam((-.9, -.6, 3.6), (-.3, -.2, 3.9), (0, .1, .1), (0, .05, .1), 42))
    shot('goal', 5.0, 'idle', lin(5.2, .8), cam((-.5, -1.9, .55), (-.35, -1.75, .6), (.12, 1.5, .7), (.1, 1.6, .72), 46), measure=1)
    shot('goal', None, 'idle', lin(6, .8), cam((3.2, -.5, 1.0), (2.9, -.3, .9), (0, .2, .25), (0, .2, .25), 36))
    # ---- attempts
    k = word('walk', 'without'); shot('walk', 2.6, 'walk', lin(.55, .3), cam((4.0, .1, 1.1), (3.6, .1, 1.05), (0, .15, .9), (0, .15, .9), 36), tag='ATTEMPT 1: WALK')
    shot('walk', k - 2.6 - .1, 'final', lambda t: 2.35 + t * .42, lambda u, s, X: dict(eye=(1.75, X[1] + .15, .34), tgt=(0, X[1] + .12, .22), fov=38), tag='ATTEMPT 1: WALK', arrows=1, gauge=1.)
    shot('walk', None, 'walk', lin(1.45, .72), cam((3.7, .75, .95), (3.7, .75, .75), (0, .15, .85), (0, .1, .5), 40), tag='ATTEMPT 1: WALK')
    shot('land', None, 'walk', lambda t: 1.75 + min(t, 5) * .34 + max(0, t - 5) * .6, cam((3.5, -.1, .8), (3.2, 0, .75), (0, .0, .75), (0, .0, .62), 38), plumb=1)
    shot('crawl', 6.6, 'crawl', lin(.1, 1), cam((2.3, 1.7, .8), (2.5, 1.0, .75), (0, 0, .15), (0, 0, .15), 38), tag='ATTEMPT 2: CRAWL')
    shot('crawl', None, 'crawl', lin(1.2, 1), cam((.02, -.05, 3.7), (.02, -.05, 3.0), (0, 0, 0), (0, 0, 0), 40, roll=90), tag='ATTEMPT 2: CRAWL', dot=1)
    shot('slide', 5.4, 'slide', lin(.15, .75), cam((4.6, -.3, 1.45), (4.2, 1.1, 1.2), (0, .3, .8), (0, 1.7, .5), 42), speed=1)
    shot('slide', None, 'slide', lin(3.0, .8), lambda u, s, X: dict(eye=(1.5 - .5 * u, max(6.2, X[1] + 2.9), .85), tgt=(X[0] * .6, X[1], .3), fov=42), speed=1)
    # ---- things
    shot('shelf', None, 'shelf', lin(1.7, .30), cam((.95, 2.1, 1.75), (.35, 2.35, 1.5), (0, .1, 1.55), (0, .1, 1.35), 40), small=1)
    shot('screw', None, 'screw', lambda t: t, cam((.16, .20, .055), (.12, .155, .035), (0, .02, 0), (0, .035, 0), 34, ap=.0035, foc=.17))
    k = word('shirt', 'no', 0, True); shot('shirt', word('shirt', 'no', 2, True) - .3, 'yarn', lambda t, k=k: .0 + max(0, t - k) * .55, cam((.1, 1.85, 1.35), (0, 2.5, 1.2), (0, 0, 1.0), (0, 0, .97), 38, ap=.03, foc=2.1))
    shot('shirt', None, 'shirt', lin(-.5, .8), cam((.5, 2.5, 1.55), (.2, 2.3, 1.3), (0, 0, 1.3), (0, 0, 1.0), 40))
    shot('left', None, 'crawl', lin(8, .9), cam((1.0, 1.75, .5), (.95, 1.6, .5), (0, .2, .2), (0, .2, .2), 36))
    shot('hook2', 4.9, 'hang', lin(1.2, .8), cam((.42, .62, 1.72), (.26, .52, 1.62), (0, .03, 1.57), (0, .03, 1.565), 28, ap=.006), small=1)
    shot('hook2', 4.6, 'hang', lin(4, .9), cam((1.05, 1.0, 1.75), (.85, .95, 1.6), (.55, .2, 1.22), (.55, .2, 1.22), 28, ap=.006), small=1)
    shot('hook2', None, 'idle', lin(7.2, .3), cam((2.0, -.9, .45), (1.7, -.7, .45), (0, .05, .25), (0, .05, .25), 34))
    # ---- escape
    k = word('throw', 'throws'); T0 = 1.86; shot('throw', k - .5, 'throw', lin(.0, .12), cam((2.9, -1.4, .95), (2.4, -.8, .75), (0, 0, .5), (0, -.1, .5), 38), tag='ATTEMPT 3: THROW SOMETHING')
    shot('throw', None, 'throw', lambda t: T0 - .75 + t * .5 if t < 2.2 else T0 + .35 + (t - 2.2) * .8, cam((4.1, -1.0, .95), (4.3, -.8, 1.0), (0, -.55, .45), (0, -.4, .35), 44), tag='ATTEMPT 3: THROW SOMETHING')
    shot('drift', 7.4, 'throw', lin(4.2, 1.0), cam((4.5, .1, 1.5), (4.3, .7, 1.2), (-.1, .1, .3), (-.1, .8, .3), 44), speed=1, togo=1)
    shot('drift', None, 'throw', lin(12.2, 1.0), lambda u, s, X: dict(eye=(.75, X[1] + 1.75, .42), tgt=(0, X[1], .22), fov=42), speed=1, togo=1)
    shot('out', 6.2, 'throw', lin(17.0, 1.05), cam((1.7, 6.3, 1.25), (1.5, 6.0, 1.05), (0, 2.9, .5), (0, 3.4, .35), 42), speed=1)
    shot('out', None, 'street', lin(.2, .8), cam((3.4, -106, 24.5), (2.4, -105, 20.4), (0, -80, 11), (0, -72, 8), 48))
    # ---- street
    shot('hill', None, 'street', lin(1.2, .75), lambda u, s, X: dict(eye=(1.6 + .5 * math.sin(s * .5), X[1] - 5.2, X[2] + 2.0), tgt=(X[0] * .6, X[1] + 4, X[2] - .35), fov=48), speed=1)
    k = word('cars', 'bus'); shot('cars', 3.2, 'street', lin(-.25, .7), cam((-3.6, -67, 11.6), (-3.8, -66, 10.9), (-7.4, -55.5, 7.4), (-7.4, -54.5, 7.0), 42))
    shot('cars', k - .3 - 3.2, 'street', lin(3.4, .72), cam((0, -31, 7.6), (0, -29, 5.8), (0, -60, 6.6), (0, -52, 4.6), 46))
    shot('cars', None, 'street', lin(2.6, .82), lambda u, s, X: (lambda y: dict(eye=(4.4, y + 1.2, VALz(y + 1.2) + 1.25), tgt=(-1.0, y - 1.8, VALz(y - 1.8) + .85), fov=50))(busy(s)), race=1)
    shot('wall', 4.4, 'house', lin(1.0, .42), cam((3.4, 5.6, 1.9), (3.2, 5.2, 1.7), (0, 0, 1.45), (0, 0, 1.3), 42))
    shot('wall', None, 'house', lin(2.75, .55), cam((-6.4, 3.4, 1.5), (-5.9, 3.9, 1.35), (0, 0, 1.0), (0, 0, .7), 42))
    k = word('sand', 'without'); shot('sand', k, 'sand', lin(0., .06), cam((3.9, -4.3, 1.5), (3.0, -3.6, 1.1), (0, 0, .5), (0, 0, .5), 40))
    shot('sand', 5.0, 'sand', lin(.95, .42), cam((4.4, -5.0, 1.25), (4.7, -5.4, 1.2), (0, 0, .4), (0, 0, .2), 44))
    shot('sand', None, 'sand', lin(1.6, .55), cam((1.6, -4.4, 9.5), (.8, -3.2, 12.5), (0, 0, 0), (0, 0, 0), 44))
    k = word('fault', 'now'); shot('fault', k, 'fault', lin(-20, .1), cam((150, -215, 105), (75, -170, 62), (0, 10, -8), (0, 0, -12), 42))
    shot('fault', 5.0, 'fault', lin(-.35, .62), cam((17, -66, 27), (15, -60, 24), (0, 4, 0), (0, 8, 0), 48), shake=1)
    shot('fault', None, 'globe', lin(0, 1), cam((0, -3.2, .9), (0, -3.0, .5), (0, 0, 0), (0, 0, 0), 42))
    # ---- bottom
    shot('valley', 6.0, 'street', lin(7.2, 1.25), cam((5.4, -25, 15), (3.0, -29, 13), (0, 2, 0), (0, 6, 0), 50))
    shot('valley', 5.4, 'street', lin(17, 1.9), cam((0, 47, 23), (0, 44, 25), (0, 4, 0), (0, 0, 0), 48), fast=2)
    shot('valley', None, 'street', lin(33, 2.2), cam((4.5, 25, 7), (3.5, 27, 8), (0, 4, 1), (0, 6, 1), 48), fast=2)
    shot('pole', 5.6, 'pole', lin(.05, .30), lambda u, s, X: dict(eye=(1.7, X[1] - 2.2, 1.35), tgt=(-.1, X[1] + 2.4, .45), fov=46), rollx=7)
    shot('pole', None, 'pole', lambda t: 1.7 + t * .055, cam((2.4, -1.2, .62), (1.9, -.9, .55), (0, -.55, .35), (0, -.45, .35), 36, roll=-7))
    shot('ouch', 2.2, 'pole', lin(1.92, .42), cam((2.9, -.9, .85), (2.6, -.7, .75), (0, -.35, .35), (0, -.2, .3), 38, roll=-7))
    shot('ouch', None, 'pole', lin(3.0, .9), cam((2.2, 1.9, 1.7), (1.7, 1.9, 1.5), (0, .0, .35), (0, .0, .3), 38, roll=4))
    # ---- on
    shot('flip', None, 'switch', lambda t: -(t - 1.0) - .06, cam((.05, .52, 1.26), (.03, .44, 1.23), (0, 0, 1.2), (0, 0, 1.2), 34), flipon=1.0)
    shot('quiet', 4.6, 'street', lin(61.3, .55), cam((3.6, 24, 4.6), (3.4, 22, 4.0), (0, 0, 1), (0, 0, 1), 46), on=1)
    shot('quiet', None, 'hang', lin(10, .3), cam((.30, .55, 1.66), (.24, .50, 1.61), (0, .03, 1.57), (0, .03, 1.565), 28, ap=.006), small=1, on=1)
    k = word('step', 'pushes'); shot('step', k - .5, 'final', lin(0.1, .22), cam((3.6, -.9, 1.25), (3.0, -.3, 1.15), (0, .2, .95), (0, .3, .95), 38), on=1)
    shot('step', 2.6, 'final', lambda t: 2.0 + t * .4, lambda u, s, X: dict(eye=(1.5, X[1] + .3, .3), tgt=(0, X[1] + .15, .18), fov=36), on=1, arrows=1)
    shot('step', None, 'final', lin(3.0, .8), cam((-.55, -2.6, 1.35), (-.35, -2.2, 1.35), (.05, 2.6, 1.0), (0, 3.2, 1.05), 44), on=1)
from numpy import tan, radians
def VALz(y): a = abs(y); return float(np.where(a < 9, 0, np.where(a < 25, tan(radians(10)) * (a - 9) ** 2 / 32, tan(radians(10)) * (a - 17))))
_st = {}
def busy(s):
    if not _st: z = np.load('out/nf/street.npz'); _st.update(y=z['X'][:, list(z['names']).index('orange|bigorange'), 1])
    return float(np.interp(s * 40, np.arange(len(_st['y'])), _st['y']))
build_shots()
def lay():   # frames for every shot
    used = {}
    for s in S:
        a, b = SC[s['sc']]; s0 = used.get(s['sc'], a); s['a'] = s0; s['b'] = b if s['L'] is None else min(b, s0 + round(s['L'] * FPS_)); used[s['sc']] = s['b']
    bad = [(k, SC[k][1] - v) for k, v in used.items() if v != SC[k][1]]; assert not bad and set(used) == set(SC), (bad, set(SC) - set(used)); assert all(s['b'] > s['a'] + 12 for s in S), [(s['sc'], s['a'], s['b']) for s in S if s['b'] <= s['a'] + 12]
lay()
def shot_at(n): return next(s for s in S if s['a'] <= n < s['b'])
if __name__ == '__main__' and sys.argv[1] == 'list':
    for s in S: print(s['sc'], s['env'], s['a'], s['b'], round((s['b'] - s['a']) / 24, 1), 'sim', round(s['tf'](0), 2), '->', round(s['tf']((s['b'] - s['a']) / 24), 2))
    print('total', TOT, 'frames', round(TOT / 24, 1), 's')
