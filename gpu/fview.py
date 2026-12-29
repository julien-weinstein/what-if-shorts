"""Draw the fast-car film (16:9).   python fview.py SCENE OUT f0,f1.. PCT SPP ex,ey,ez:tx,ty,tz:FOV[:follow]     eye and target are measured from the car; follow 1 = travels with it"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy; from bkit import *; from bview import solid2, flat, trees, haze; import cview as CV, build as B, herocar as HC
from scipy.ndimage import gaussian_filter
ROOT = os.environ.get('FC', H_ + '/../out/fc'); SETS = {}
def sets(f): SETS[f.__name__] = f; return f
@sets
def house():      # the car comes along a street that ends at this house
    r = np.random.default_rng(3); sky(38, 235, .085); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('road', solid2('road', (.075, .075, .08), .8), -600, -3.4, -7.5, 3.4, .012); [flat(f'walk{s}', solid2('walk', (.42, .41, .39), .7), -600, s * 4.4 - .8, -7.5, s * 4.4 + .8, .02) for s in (-1, 1)]
    N = [(x, s * 13.5, 180 if s > 0 else 0, w) for x, w in ((-14, 9.), (-30, 8.4), (-46, 9.6), (-62, 9.), (18, 8.4), (34, 9.)) for s in (-1, 1)]; CV.neighbours(N, 1); trees([(x + r.uniform(-1.5, 1.5), s * (22 + r.uniform(0, 4)), r.uniform(6, 10)) for x in range(-70, 60, 13) for s in (-1, 1)] + [(26 + r.uniform(-2, 2), y, r.uniform(7, 10)) for y in (-6, 7)], r)
    CV.lawn(45, lambda x, y: ~((x < -7.4) & (np.abs(y) < 5.4)) & ~((np.abs(x) < 3.7) & (np.abs(y) < 4.4))); return dict(pal=CV.palette((.80, .74, .58), (.13, .12, .125)), haze=900., dust=(.62, .57, .48), dk=1.)
class Show:
    def __init__(S, name):
        S.k = name; S.d = f'{ROOT}/{name}'; S.G = dict(np.load(S.d + '/geo.npz')); S.c = int(S.G['car']); S.slow = float(S.G['slow']); S.v = float(S.G['kmh']) / 3.6; S.K = SETS[name](); S.P = CV.Parts(S.G, S.K['pal'], skip=(S.c,)); S.car, S.wh = HC.car(); S.x0 = float(np.load(S.d + '/0000.npz')['car'][0]); S.K.get('haze') and haze(S.K['haze'])
        for o in [S.car, *S.wh]: o.rotation_mode = 'XYZ'
    def frame(S, f):
        z = np.load(f'{S.d}/{f:04d}.npz'); p = f'{S.d}/{f + 1:04d}.npz'; y = np.load(p) if os.path.exists(p) else z; S.P.set(z['x'], z['q'], y['x'], y['q'])
        for g in (f - 1, f, f + 1):
            x = S.x0 + S.v * g / 30 / S.slow; S.car.location = (x, 0, 0); S.car.keyframe_insert('location', frame=g)
            for w in S.wh: w.rotation_euler.y = x / HC.WR; w.keyframe_insert('rotation_euler', frame=g)
        for o in [S.car, *S.wh]: lin(o)
        return S.x0 + S.v * f / 30 / S.slow
def lin(o):
    a = o.animation_data.action
    for L in a.layers:
        for s in L.strips:
            for b in s.channelbags:
                for c in b.fcurves:
                    for k in c.keyframe_points: k.interpolation = 'LINEAR'
def aim(co, X, cam, g):      # X = how far the car has come
    e, t, fov, *fl = cam.split(':'); fl = float(fl[0]) if fl else 1.; e = np.array([float(q) for q in e.split(',')]); t = np.array([float(q) for q in t.split(',')]); e[0] += X * fl; t[0] += X; co.location = e; co.rotation_euler = (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); co.data.sensor_fit = 'HORIZONTAL'; co.data.angle = math.radians(float(fov)); [co.keyframe_insert(k, frame=g) for k in ('location', 'rotation_euler')]
if __name__ == '__main__':
    name, out, fr, pct, spp = sys.argv[1:6]; sc, co = CV.start(pct, spp); sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; S = Show(name); os.makedirs(out, exist_ok=True); import time
    for f in [int(q) for q in fr.split(',')]:
        t0 = time.time(); X = S.frame(f)
        for j, cam in enumerate(sys.argv[6:]):
            for g in (f - 1, f, f + 1): aim(co, X + S.v * (g - f) / 30 / S.slow, cam, g)
            lin(co); sc.frame_set(f); sc.render.filepath = f'{out}/{f:04d}_{j}.jpg'; bpy.ops.render.render(write_still=True); print('done', f, j, f'{time.time() - t0:.0f}s', flush=True)
