# dedicated thumbnail pictures of the tornado film: python gpu/nthumb.py ROOT OUT SCENE PCT SPP   (sharp: hardly any motion blur; own cameras)
import sys, os; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']
import bpy; from bkit import *; from bview import start; import numpy as np, nview; V = lambda *a: np.array(a, float); ROOT, out, sc_, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True)
CAM = dict(suburb=((8, 22, 34, 46), dict(a=((34, -58, 1.9), (-46, 60, 44), 66), b=((60, -110, 6), (-60, 80, 90), 70))), downtown=((30, 50, 75, 100), dict(a=((-250, -1450, 60), (-60, 100, 470), 62), b=((520, -900, 25), (-100, 100, 330), 70))), gas=((40, 66, 76), dict(a=((36, -44, 1.8), (-22, 20, 24), 66),)))
sc, co = start(pct, spp); sc.cycles.volume_biased = True; X = nview.Scene(ROOT, sc_)
for f in CAM[sc_][0]:
    for n, (e, g, fv) in CAM[sc_][1].items():
        X.eye = V(*e); X.frame(f, 340)
        for j in (1, 2): aim(co, X.cam(V(*e), V(*g), fv), j)
        sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .12; sc.frame_set(1); sc.render.filepath = f'{out}/{sc_}_{n}_{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', n, f, flush=True)
