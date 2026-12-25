# Sound: every bang lands on the moment the car touches the wall; music per chapter, ducked under the voice.   python3 sound.py
import os, sys; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
from dfilm import *; from narrated import mix
C = []; at = lambda q, s: q['a'] / 30 + s; w = lambda sc, x, k=0: SC[sc][0] / 30 + W(sc, x, k)
G = {50: .45, 100: .6, 200: .8, 400: .95, 800: 1.05, 1600: 1.15, 3200: 1.25, 6400: 1.35}
for q in S:   # crashes in real time: boom at contact, engine rush before, debris after
    if q['kind'] != 'b' or q.get('env') == 'house': continue
    t = np.array([q['tf'](i / 30) for i in range(q['n'])]); r = (t[-1] - t[0]) / q['len']; k = np.nonzero((t[:-1] < 0) & (t[1:] >= 0))[0]
    if r > .9 and len(k) and q['sc'] != 'end':
        h = at(q, k[0] / 30 + .02); g = G[q['kmh']]; C += [(h - .55, 'whoosh', .35 + .3 * g, 1.1), (h, 'hit' if q['kmh'] <= 100 else 'boom', g, 1.6 + g * 2)]
        if q['kmh'] >= 200: C += [(h + .04, 'debris', .35 + .4 * g, 1.8)]
        if q['kmh'] >= 3200: C += [(h + .05, 'roar', .7, 2.5)]
    elif 0 < r < .5 and q['kmh'] >= 50: C += [(at(q, 0), 'rumble', .45, q['len']), (at(q, 0), 'whoosh', .4, 1.4)]; (q['kmh'] >= 400 and C.append((at(q, .6), 'debris', .45, q['len'] - .8)))
    if q.get('up'): C.append((at(q, q['up'][0]), 'hit', .28, .9))
C += [(0, 'boom', 1., 4)]; f = lambda n, j=0: [q for q in S if q.get('fn') == n][j]
nine = [q for q in S if q['sc'] == 'nine'][1]; C += [(at(nine, 0), 'boom', 1.35, 5), (at(nine, .1), 'roar', .9, 4), (at(nine, -.5), 'whoosh', .8, 1.)]
C += [(at(f('ten'), .1), 'whoosh', .7, 2.), (at(f('eleven'), .1), 'whoosh', .8, 2.4), (at(f('twelve'), 0), 'rumble', .45, 6), (w('twelve', 'mountain') + .25, 'boom', 1.25, 5), (w('twelve', 'mountain') + .3, 'roar', .7, 2.5), (w('twelve', 'mountain') - .1, 'whoosh', .8, .9)]
a = at(f('three'), 0); C += [(a + x, 'boom', g, 4) for x, g in ((.42, 1.), (1.72, 1.15), (2.5, 1.3))] + [(a + 2.6, 'roar', .8, 3), (at(f('nyl'), .2), 'whoosh', .8, 3), (at(f('probe'), .4), 'whoosh', .9, 2.4)]
C += [(at(f('hiro'), .75), 'boom', 1.35, 5), (at(f('hiro'), .85), 'roar', .9, 3.5), (at(f('dash'), .5), 'riser', .01, .2), (at(f('dash'), 2.95), 'riser', .7, 2.4), (at(f('dash'), 2.95), 'hit', .5, 1.2)]
C += [(w('twenty', x) + .35, 'boom', g, 4.5) for x, g in (('seventeen', 1.1), ('eighteen', 1.2), ('nineteen', 1.3))] + [(w('twenty', 'crash') + .75, 'boom', 1.5, 6), (w('twenty', 'crash') + .8, 'roar', 1., 4)]
C += [(at(f('big'), .9), 'boom', 1.4, 6), (at(f('moon'), 1.2), 'heart', .5, 2.5), (w('twentyfour', 'twenty') + .45, 'boom', 1.2, 5), (w('twentyfour', 'twenty', 1) + .45, 'boom', 1.45, 6), (w('twentyfour', 'twenty', 1) + .5, 'roar', .9, 3.5), (at(f('light'), 2.), 'riser', .6, 1.8), (at(f('moonrace'), .75), 'whoosh', 1., 1.7), (at(f('moonrace'), 2.4), 'hit', .6, 1.5)]
C += [(w('city', x), 'heart', .8, 1.4) for x in ('three', 'two', 'one')]; e = SC['white'][0] / 30
C += [(e - .02, 'boom', 1.8, 7), (e + .05, 'roar', 1.2, 5), (e + .6, 'rumble', .9, 8), (at(f('crater'), 0), 'rumble', .6, 3), (at([q for q in S if q.get('env') == 'house'][0], 1.55), 'boom', 1.0, 3), (at([q for q in S if q.get('env') == 'house'][0], 1.6), 'debris', .9, 2.4), (at([q for q in S if q.get('env') == 'house'][0], 1.5), 'wind', .9, 2.6)]
C += [(w('ten10', 'ten'), 'hit', .5, 1.2), (w('again', 'again'), 'hit', .6, 1.4), (w('no', 'faster'), 'hit', .7, 1.6), (at(f('recap'), 0), 'riser', .01, .2), (at(f('recap'), f('recap')['len']), 'riser', .6, 4.)] + [(at(f('recap'), f('recap')['len'] / 12 * i), 'hit', .18 + .02 * i, .5) for i in range(12)]
C = sorted((max(0, a), k, g, d) for a, k, g, d in C)
roots = dict(cold=(38, 84, False, .7), one=(45, 100, True, .42), pieces=(43, 112, True, .5), wall=(41, 116, True, .6), space=(40, 104, True, .6), bombs=(38, 116, True, .75), last=(36, 72, False, .8), no=(43, 96, False, .5))
QUIET = [(w('city', 'three') - .3, e - .05), (SC['no'][0] / 30, SC['no'][0] / 30 + .9)]
if __name__ == '__main__': mix(D, TL, C, 'out/dc/film.wav', roots, QUIET); print(len(C), 'cues', TL['total'])
