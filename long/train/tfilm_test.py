import sys, os; sys.path[:0] = ['long/train']; from tset import sim
def rel(e, t, fov): return lambda u, s, x: dict(eye=(x + e[0], e[1], e[2]), tgt=(x + t[0], t[1], t[2]), fov=fov)
def fix(e, t, fov): return lambda u, s, x: dict(eye=e, tgt=t, fov=fov)
S = []; 
def T(env, k, t, cam): S.append(dict(env=env, sc=env, sim=k, t0=t, rate=1., len=1., cam=cam, front=(sim(k).fr if k else (lambda t: 27.8 * t)), a=len(S), n=1))
T('green', None, 0, rel((9, -9, 2.4), (-6, 0, 2.6), 42)); T('green', 'car', .62, rel((9, -8, 2.), (1, 0, 1.4), 45)); T('green', 'jam', 2.6, rel((26, -16, 9), (8, 0, 1), 45))
T('house', 'house', .3, fix((-20, -17, 7), (0, 0, 3), 45)); T('house', 'house', 1.25, fix((22, -15, 5), (4, 0, 3), 45))
T('wheat', 'beds', .7, fix((-9, -20, 9), (9, 0, 3), 45)); T('wheat', 'beds', 1.7, rel((13, -15, 6), (0, 0, 3), 45))
T('airport', 'jet', .5, fix((-30, 50, 22), (0, 0, 3), 45)); T('airport', 'jet', 2.7, rel((22, -22, 9), (0, 0, 3), 48))
T('jelly', 'jelly', .8, fix((-14, -22, 11), (16, 0, 2), 48)); T('jelly', 'jelly', 2.1, rel((16, -17, 8), (4, 0, 2), 48))
FR = [(i, 0.) for i in range(len(S))]; TOT = len(S)
