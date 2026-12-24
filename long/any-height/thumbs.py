import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from jshoot import *
pct, spp = int(sys.argv[1]), int(sys.argv[2]); only = sys.argv[3].split(',') if len(sys.argv) > 3 else None; os.makedirs('out/jth', exist_ok=True)
V = dict(a=('cold', 8.35, (.80, -1.22, 1.72), (.50, .28, -.42), 76), b=('cold', 7.66, (-1.15, -1.45, 1.15), (.62, 0, -.02), 72), f=('go', 5.22, (11.6, -2.6, 5.6), (4.2, 1.6, -.4), 52), g=('go', 5.30, (13.4, -3.6, 1.2), (4.6, 1.2, 0), 50))
last = None
for k, (env, t, e, g, fov) in V.items():
    if only and k not in only: continue
    if env != last: sc, co, E = scene(env, pct, spp); last = env
    H = hero(E, t); sc.cycles.denoising_quality = 'HIGH'; render(sc, co, E, lambda d: (t + d * .002, dict(eye=H + np.array(e), tgt=H + np.array(g), fov=fov)), .002, f'out/jth/{k}.jpg')
