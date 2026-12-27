# Sound: every bang lands on the frame where the train hits; music per chapter, ducked under the voice.   python3 long/train/sound.py -> out/tn/film.wav
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from tfilm import *; from narrated import mix
C = []; at = lambda q, s: q['a'] / 30 + s
HIT = dict(car=(-1, 'hit', .55, 1.2), jam=(-1.5, 'hit', .8, 1.6), house=(-6, 'boom', .85, 2.4), beds=(0, 'hit', .5, 1.2), jet=(-3, 'boom', 1.0, 3.), jelly=(0, 'hit', .75, 1.8), eiffel=(-61, 'boom', .8, 2.6), ship=(-14, 'boom', 1.35, 5.), train2=(-1, 'boom', 1.2, 4.), net=(-1, 'hit', .5, 1.4), pyr100=(-115, 'boom', 1.2, 4.), pyr3000=(-114, 'boom', 1.5, 6.))
DEB = dict(house=.9, jet=.9, ship=1.0, jam=.7, train2=.8, eiffel=.6, pyr100=.7, pyr3000=.9, car=.35)
for q in S:
    k = q['sim']; X = np.array([q['front'](q['t0'] + i / 30 * q['rate']) if q['front'] else 0 for i in range(q['n'])]); L = q['len']; d = abs(np.array([q['cam'](min(1, i / 30 / L), i / 30, X[i])['eye'][0] for i in range(q['n'])]) - X); v = abs(np.diff(X)).mean() * 30 if q['n'] > 1 else 0
    if q['env'] == 'alps': C.append((at(q, 0), 'wind', .3, L + .6)); continue
    if k == 'pyrX': continue
    near = d.min() < 70 and v > 2                       # the train itself: a low rumble while it is close
    if near and not q.get('notrain'): C.append((at(q, 0), 'rumble', .42 if q['rate'] > .7 else .26, L + .3))
    j = int(d.argmin())
    if near and q['rate'] > .7 and 6 < j < q['n'] - 4 and d[0] > 20 and k is None: C.append((at(q, j / 30 - .5), 'whoosh', .7, 1.3))
    if k in HIT:
        x, sfx, g, sec = HIT[k]; i = np.flatnonzero((X[:-1] < x) & (X[1:] >= x))
        if len(i): h = at(q, i[0] / 30 + .03); C += [(h, sfx, g, sec)]; q['rate'] > .7 and C.append((h - .5, 'whoosh', .45, 1.)); k in DEB and C.append((h + .08, 'debris', DEB[k], 2.6 if q['rate'] > .5 else 3.6))
        elif q['rate'] < .7 and k in DEB and X[0] < 60 and q['len'] > 1: C += [(at(q, 0), 'debris', DEB[k] * .6, min(4., L))]
w = lambda sc, x, k=0: SC[sc][0] / 30 + W(sc, x, k); sh_ = lambda sc, j=0: [q for q in S if q['sc'] == sc][j]
C += [(at(sh_('title', j), .12), 'hit', .6, 1.2) for j in (1, 2, 3)] + [(0, 'boom', .7, 3.5), (at(sh_('ship', 0), sh_('ship', 0)['len'] + .9), 'riser', .5, 3.)]
C += [(at(sh_('stand', 2), .5), 'boom', .8, 2.6), (at(sh_('stand', 2), .6), 'debris', .7, 2.5), (at(sh_('under', 0), .1), 'whoosh', .9, 1.8)]
a = at(sh_('drop', 1), 0); C += [(a, 'rumble', .7, 7.), (a + 2.2, 'debris', .5, 3.), (a + 4.4, 'boom', 1.1, 4.), (a + 5.6, 'boom', 1.3, 5.), (a + 5.7, 'debris', .9, 4.), (a + 7.4, 'boom', 1.0, 4.), (a + 9.0, 'debris', .6, 4.)]
b = at(sh_('twohit', 0), .4); C += [(b + x, 'hit', g, 1.1) for x, g in ((1.1, .7), (2.0, .65), (2.9, .6), (3.7, .6), (4.4, .55), (5.0, .55), (5.6, .5), (6.2, .5), (6.9, .45), (7.6, .45), (8.4, .4), (9.2, .4), (10.4, .4), (11.6, .4), (13.0, .4), (14.6, .35), (16.4, .35), (18.2, .35), (20., .3))] + [(b + 6, 'debris', .5, 4.), (b + 14, 'debris', .45, 4.)]
q = sh_('nethit', 3); C += [(at(q, q['len'] - .4), 'riser', .55, 5.), (at(sh_('nethit', 0), .1), 'rumble', .4, 8.), (at(sh_('netback', 1), 0), 'whoosh', .8, 2.), (at(sh_('netback', 3), .2), 'whoosh', .9, 2.)]
q = sh_('max', 0); C += [(at(q, q['len']), 'riser', .8, 2.6)]; q = sh_('max', 1); C += [(at(q, .05), 'boom', 1.3, 4.)]; q = sh_('max', 2); C += [(at(q, .0), 'rumble', .9, 4.)]; q = sh_('max', 3); C += [(at(q, .0), 'boom', 1.8, 7.), (at(q, .1), 'roar', 1.2, 5.), (at(q, 1.5), 'rumble', .8, 8.), (at(sh_('gone'), 0), 'wind', .6, 6.), (at(sh_('gone'), 1.), 'debris', .4, 4.)]
q = sh_('last'); C += [(at(q, .4), 'whoosh', .8, 1.6), (at(q, 0), 'rumble', .5, q['len'])]
C = sorted((max(0, a), k, g, d) for a, k, g, d in C)
roots = dict(cold=(38, 92, True, .7), rules=(43, 104, True, .42), small=(45, 112, True, .42), jet=(43, 112, True, .5), jelly=(48, 108, True, .42), eiffel=(41, 104, True, .5), titanic=(38, 96, True, .6), two=(40, 116, True, .55), net=(45, 116, True, .5), hill=(48, 84, False, .6), pyramid=(36, 108, True, .7), end=(43, 84, False, .55))
if __name__ == '__main__':
    q = sh_('max', 3); mix(D, TL, C, 'out/tn/film.wav', roots, [(at(q, 0) - .5, at(q, 0) + 3.)]); print(len(C), 'cues', TL['total'])
