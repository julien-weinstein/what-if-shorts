"""Are the cameras of long-form #16 outside buildings, and do they see what they look at?   python3 gpu/nbcamcheck.py"""
import os, sys, math; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path.insert(0, 'gpu')
import numpy as np, nbfilm as F; from shapely.geometry import Polygon, Point, LineString; from shapely.strtree import STRtree
def load(n):
    z = np.load(f'out/nb/map/{n}_b.npz'); P, H, O = z['P'], z['H'], z['O']; G = [Polygon(P[a:b]).buffer(0) if b - a > 2 else Point(0, 0) for a, b in zip(O, O[1:])]; return G, H, STRtree(G)
def look(B, C):
    G, H, T = B; o = []
    for e, g in C:
        p = Point(e[:2]); near = [(round(G[j].distance(p)), round(float(H[j]))) for j in T.query(p.buffer(14)) if G[j].distance(p) < 14 and H[j] > e[2] - 6]; q = np.array(g) - e; L = LineString([e[:2], g[:2]]); bl = []
        for j in T.query(L):
            c = L.intersection(G[j])
            if c.is_empty: continue
            d = p.distance(c); d < .72 * L.length and H[j] > e[2] + q[2] * d / L.length and bl.append((round(d), round(float(H[j]))))
        o.append((near[:2], sorted(bl)[:3]))
    return o
if __name__ == '__main__':
    B = {}
    for s in F.shots():
        n = s['set']
        if not os.path.exists(f'out/nb/map/{n}_b.npz') or n in ('ny', 'nyc'): continue
        if n not in B: B[n] = load(n)
        C = [F.cam(s, u)[:2] for u in (0, .5, 1)]; o = look(B[n], C); bad = any(a or b for a, b in o); print(s['id'], 'BAD' if bad else 'ok', o if bad else '')
        if not bad: continue
        rot = lambda e, g, a, z: ([g[0] + (e[0] - g[0]) * math.cos(a) - (e[1] - g[1]) * math.sin(a), g[1] + (e[0] - g[0]) * math.sin(a) + (e[1] - g[1]) * math.cos(a), e[2] * z], g); K = sorted((abs(a) / 25 + (z - 1) * 2.5, a, z) for a in range(-75, 76, 5) for z in (1, 1.15, 1.3, 1.5, 1.8))
        for c, a, z in K:
            if not any(x or y for x, y in look(B[n], [rot(e, g, math.radians(a), z) for e, g in C])):
                r = [[[float(v) for v in q.split(',')] for q in s[k].split(':')] for k in 'ab']; print('    ->', a, z, ', '.join("'%s'" % ':'.join([','.join(f'{v:g}' for v in np.round(rot(q[0], q[1], math.radians(a), z)[0], 1)), ','.join(f'{v:g}' for v in q[1]), f'{q[2][0]:g}']) for q in r)); break
        else: print('    nothing better')
