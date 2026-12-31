"""Dedicated pictures for the thumbnail of long-form #16.   blender-env python gpu/nbthumb.py OUTDIR PCT SPP 'SET|moment|ex,ey,ez:tx,ty,tz:fov' .."""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import nbshoot as N, cv2
O, D = os.path.abspath(sys.argv[1]), N.Draw(int(sys.argv[2]), int(sys.argv[3])); os.makedirs(O, exist_ok=True)
for i, a in enumerate(sys.argv[4:]):
    q, t, c = a.split('|'); e, g, f = [tuple(map(float, v.split(','))) for v in c.split(':')]; d = N.F.PL.get(q, (1, 0)); r = lambda p: (p[0] * d[0] - p[1] * d[1], p[0] * d[1] + p[1] * d[0], p[2]); D.set(q); D.P.town and D.P.town.clear(r(e), r(g), 30); D.save(D.P.draw(float(t), .003, r(e), r(g), f[0], lambda: D.blender(O + '/x'), ), f'{O}/{i:05d}'); print('done', i, flush=True)
