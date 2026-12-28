# dedicated thumbnail pictures of the wind film: python gpu/wthumb.py ROOT OUT PCT SPP   (sharp: hardly any motion blur; own cameras)
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']
import bpy; from bkit import *; from bview import start; import numpy as np, wview; V = lambda *a: np.array(a, float); ROOT, out, pct, spp = sys.argv[1:5]; os.makedirs(out, exist_ok=True)
CAM = dict(a=((-8.5, -13, 1.3), (1.5, -1, 4.4), 66), b=((-3, -14.5, 1.2), (2, 0, 4.6), 66), c=((-12, -11, 1.5), (1, -1, 4.2), 62), d=((9, -15, 1.4), (1.5, 0, 4.4), 66))
sc, co = start(pct, spp); X = wview.Scene(ROOT, 'yard', 400)
for f in (12, 14, 16, 18, 21):
    X.frame(f)
    for n, (e, g, fv) in CAM.items():
        for j in (0, 1): aim(co, dict(eye=V(*e), tgt=V(*g), fov=fv), 1 + j)
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .12; sc.frame_set(1); sc.render.filepath = f'{out}/{n}{f}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', n, f, flush=True)
