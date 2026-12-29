"""Thumbnail picture of #200.   blender-env python gpu/bathumb.py RUN MOMENT OUT.jpg PCT SPP CAM"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy, ballview as BV, fshoot as X, fview as V
run, g, out, pct, spp, cam = sys.argv[1:7]; g = float(g); sc, co, r = X.start(pct, spp); r.resolution_x, r.resolution_y = 1080, 1920; S = BV.make(run); S.film(g, .02)
for d in (-1, 0, 1): V.aim(co, 0., cam + ':1:1', 1 + d)
V.lin(co); co.data.clip_start = .05; co.data.clip_end = 40000; sc.frame_set(1); r.use_motion_blur = False; r.filepath = os.path.abspath(out); bpy.ops.render.render(write_still=True)
