# Vertical Shorts cut from the film: which moments, and upright cameras for them.  Frames keep their film numbers.   python vfilm.py  lists the cuts
from jfilm import *
at = lambda sc, s: round(SC[sc][0] + s * FPS_)
end = lambda sc: SC[sc][1]
# name: title (small, BIG, line under), chapter for the music, cuts in film frames, closing line
SHORTS = {
 'land':  dict(t=('WHAT IF YOU', 'JUMPED 3 m', 'and landed with straight legs?'), mus=(45, 96, True, .5), cuts=[(at('three', 0), end('three')), (at('force', 2.27), end('knees'))]),
 'gary':  dict(t=('WHAT IF YOU JUMPED', '50 m', 'with a passenger?'), mus=(40, 92, True, .6), cuts=[(at('carry', 1.46), end('sensor'))]),
 'bag':   dict(t=('WHAT IF YOU FELL', '300 m', 'onto an air bag?'), mus=(40, 92, True, .6), cuts=[(at('drop', 1.86), end('miss'))]),
 'tower': dict(t=('WHAT IF YOU COULD JUMP', '236 m', 'onto a skyscraper?'), mus=(43, 124, True, .8), cuts=[(at('storm', .98), end('storm')), (at('hang', 0), at('hang', 2.5)), (at('line', 0), at('line', 2.55)), (at('line', 4.42), end('line')), (at('go', 0), end('go')), (at('rise', 0), at('rise', 4.38)), (at('slow', 0), end('land'))]),
}
for q in SHORTS.values(): q['fr'] = [f for a, b in q['cuts'] for f in range(a, b)]
NEED = sorted({f for q in SHORTS.values() for f in q['fr']}); EDGE = {f for q in SHORTS.values() for a, b in q['cuts'] for f in (a, b - 1)}
def widen(c, k=1.1, up=0.): return lambda u, s, X: (lambda v: dict(v, fov=min(88, v['fov'] * k), tgt=(v['tgt'][0], v['tgt'][1], v['tgt'][2] + up)))(c(u, s, X))
VC = {   # shots whose wide camera does not survive being turned upright
 12: cam((2.0, -7.0, 1.0), (1.7, -6.4, .9), (-.35, 0, 3.3), (-.3, 0, 2.7), 60, 60),
 13: see((2.6, -3.7, .8), (2.3, -3.5, .9), (0, 0, .15), (0, 0, .3), 48),
 15: cam((2.4, -3.5, .6), (2.0, -3.0, .5), (0, 0, 1.35), (0, 0, 1.25), 46),
 16: cam((0, -9.4, 1.8), (0, -8.2, 1.5), (0, 0, 2.7), (0, 0, 1.7), 50),
 17: cam((0, -7.8, 1.1), (0, -7.0, 1.0), (0, 0, 1.45), (0, 0, 1.35), 49),
 53: cam((3.3, -3.5, 1.25), (2.9, -2.0, 1.3), (0, -.15, 1.85), (0, -.2, 1.6), 50),
 54: cam((-4.6, 3.0, 1.1), (-3.6, 2.5, 1.0), (0, -.2, 1.3), (0, -.2, 1.25), 44),
 58: cam((2.7, -2.8, 2.0), (2.3, -2.4, 1.7), (-.02, -.93, .5), (-.02, -.93, .5), 52),
 106: cam((-7.6, -13.6, 234.2), (-7.2, -13.2, 234.3), (-2.8, -18.8, 234.0), (-2.4, -18.5, 235.1), 48),
 108: see((6.6, -20.4, 234.0), (6.4, -20.0, 233.9), (0, 0, -.7), (0, 0, -.1), 48),
 109: see((5.4, -18.2, 233.8), (5.0, -18.8, 234.1), (.1, 0, .25), (0, 0, .25), 46),
}
for i, q in enumerate(S): q['cam'] = VC.get(i) or widen(q['cam'])
# the climb past the windows is held half a second longer, until the word "blur" is over
_q = S[103]; _n = at('rise', 4.38) - _q['a']; _q['tf'] = pw((0, 2.9), (_n / FPS_, 5.2)); _q['n'] = _n
for j in range(_n): FR[_q['a'] + j] = (103, j / _n, j / FPS_, _n, _q['a'])
if __name__ == '__main__':
    for n, q in SHORTS.items(): print(n, len(q['fr']) / FPS_, 's; shots', sorted({FR[f][0] for f in q['fr']}))
    print('frames', len(NEED))
