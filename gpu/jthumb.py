"""Thumbnail pictures of the jumbo film: blender-env python gpu/jthumb.py STAGE FRAME OUT.jpg PCT SPP CAMERA..      several cameras: OUT gets -0, -1, ..   PORT=1 upright   (lettering: jthumb_text.py)"""
import sys, bpy; sys.path[:0] = ['gpu', 'blender']; import jshoot as J; from bview import start
k, f, out, pct, spp = sys.argv[1:6]; sc, co = start(pct, spp); sc.render.resolution_x, sc.render.resolution_y = (1080, 1920) if J.PORT else (1920, 1080); G = J.Ground(k)
for i, c in enumerate(sys.argv[6:]): G.draw(sc, co, dict(f0=float(f), rate=.12, n=2, A=c, B=c), 0); import os; sc.render.filepath = os.path.abspath(out.replace('.jpg', f'-{i}.jpg')); bpy.ops.render.render(write_still=True); print('SAVED', i, flush=True)
