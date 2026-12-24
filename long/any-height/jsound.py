# Sound: impacts and take-offs land on the simulated moment; music per chapter, ducked under the voice.   python3 jsound.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jfilm import *; from narrated import mix
C = []; A = lambda q, s: q['a'] / FPS_ + s
def when(q, t):   # second of the shot at which the simulation reaches time t
    L = q['n'] / FPS_; s = np.linspace(0, L, 1200); v = np.array([q['tf'](x) for x in s]); k = np.where((v[:-1] < t) & (v[1:] >= t))[0]; return s[k[0]] if len(k) else None
EV = {}   # env -> [(simulated time, kind, gain, length)]
for env in set(q['env'] for q in S):
    z = np.load(f'out/nf/{Z[env]}.npz', allow_pickle=True); k = [x for x in z.files if x.startswith('vel_')]; p = ('g_' if env in ('drop', 'y_g8') else 'm_'); p = p if 'vel_' + p in k else k[0][4:]; V = z['vel_' + p][:, 2]; P_ = z['com_' + p][:, 2]; g = lambda n: float(z[n]) if n in z.files else -1; e = EV.setdefault(env, [])
    if g('t0') > 0: h = g('H'); e.append((g('t0') + .05, 'whoosh', min(1.1, .45 + h / 200), 1.3 if h < 20 else 2.4)); (h > 40 and e.append((g('t0') + .05, 'boom', .8, 4)))
    if g('tl') > 0 and env not in ('cold', 'homer', 'low'): i = int(g('tl') * 120); v = -V[max(0, i - 14):i + 6].min() * 3.6; e.append((g('tl'), 'hit', float(np.clip(v / 34, .28, 1.0)), 2.2))
    if g('hit') > 0: e.append((g('hit'), 'boom' if env != 'water' else 'hit', 1.0, 5)); env == 'water' and e.append((g('hit'), 'roar', .7, 3)); env == 'drop' and e.append((g('hit') + .05, 'debris', .7, 2.5))
EV['bag30'] += [(5.62, 'hit', .55, 2.4), (5.62, 'whoosh', .7, 1.8)]; EV['bag60'] += [(7.75, 'hit', .7, 2.6), (7.75, 'whoosh', .8, 2.)]; EV['y_g8'] = [(2.48, 'hit', 1., 3.)]; EV['ceil'] = [(1.35, 'hit', .55, 1.6)]
EV['cr1'] = [(3.0, 'hit', 1., 3.), (3.05, 'rumble', .7, 2.5), (3.9, 'debris', .4, 1.5)]; EV['cr2'] = [(11.0, 'boom', 1., 5.), (11.05, 'roar', .5, 3.)]; EV['net'] = [(5.37, 'hit', .9, 3.), (5.37, 'whoosh', .9, 2.4)]; EV['hoop'] += [(1.98, 'hit', .5, 1.4)]; EV['homer'] = [(3.22, 'hit', .4, 1.2)] + EV['homer']
used = set()
for i, q in enumerate(S):
    L = q['n'] / FPS_
    if q.get('split') == 2 or q.get('memory') and q['env'] == 'strap': continue
    for t, k, g, d in EV[q['env']]:
        s = when(q, t)
        if s is not None: C.append((A(q, s), k, g * (.6 if q.get('split') else 1), d))
idx = lambda sc, j=0: [q for q in S if q['sc'] == sc][j]
def wind(sc, js, g): [C.append((A(idx(sc, j), -.15), 'wind', g, idx(sc, j)['n'] / FPS_ + .5)) for j in js]
wind('air', [0], .8); wind('stop', [0], .28); wind('ask', [0, 1], .9); wind('alone', [0], .4); wind('drop', [0, 1, 2], .45); wind('drift', [0, 1, 2], 1.); wind('twist', [0, 1], .55); wind('net', [0, 1], .9); wind('storm', [0, 1, 2], .8); wind('hang', [0, 1, 2], .7); wind('line', [0, 1], .5); wind('grab', [2], .6); wind('number', [1, 2], .5); wind('rise', [0, 1, 2], 1.); wind('slow', [0, 1], .6); wind('slow', [2], .22); wind('throw', [0, 1, 2, 3, 4], .5); wind('sit', [1, 2, 3], .25); wind('last', [0], .5)
C += [(.0, 'boom', .8, 5), (A(idx('ask'), .2), 'roar', .5, 4), (A(idx('drop', 0), 0), 'rumble', .45, idx('drop', 0)['n'] / 24 + 1), (A(idx('miss'), .55), 'riser', .9, 3.2), (A(idx('go'), 2.95), 'riser', 1., 4.2), (A(idx('rise'), 0), 'roar', .8, 5), (A(idx('rise', 2), 3.2), 'whoosh', .9, 1.8), (A(idx('number', 0), .2), 'heart', .7, 9), (A(idx('wind', 0), 1.), 'heart', .55, 7), (A(idx('hang', 1), 0), 'heart', .5, 6), (A(idx('sensor', 2), .7), 'hit', .7, 3), (A(idx('force', 1), .4), 'hit', .4, 2), (A(idx('throw', 3), .5), 'riser', .8, 3.), (A(idx('throw', 0), .3), 'whoosh', .6, 1.2), (A(idx('storm', 2), .5), 'riser', .8, 3.5), (A(idx('last', 1), 3.6), 'whoosh', .5, 4.)]
for k in range(4): C.append((A(idx('hoop', 2), .35 + .6 * k + .15), 'hit', .35, 1.))
for sc, j in (('clip', 1), ('hoop', 0), ('hoop', 1), ('bag', 2), ('record', 1), ('fraud', 1)): C.append((A(idx(sc, j), 0), 'roar', .30, idx(sc, j)['n'] / 24 + 1.2))   # the crowd
C = [(max(0, a), k, g, d) for a, k, g, d in sorted(C)]
roots = dict(cold=(38, 84, False, .7), first=(45, 96, False, .42), up=(47, 104, False, .42), famous=(43, 116, True, .5), limits=(40, 92, True, .6), nobody=(41, 72, False, .5), tower=(38, 112, True, .85), top=(43, 124, True, .8))
q3 = idx('slow', 2); q4 = idx('miss'); QUIET = [(A(idx('stop'), .1), A(idx('stop'), idx('stop')['n'] / 24)), (A(q4, 1.5), A(q4, q4['n'] / 24 + 1.8)), (A(q3, 0), A(q3, q3['n'] / 24 + 1.6)), (A(idx('sit', 1), 0), A(idx('sit', 3), 3))]
if __name__ == '__main__':
    for c in C: print(round(c[0], 2), *c[1:])
    mix(D, TL, C, 'out/jump.wav', roots, QUIET)
