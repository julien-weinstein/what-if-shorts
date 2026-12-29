"""Pictures for the thumbnail of #13: the car in front of the burning Earth.   blender-env python gpu/fthumb.py OUT.jpg PCT SPP ex,ey,ez:tx,ty,tz:fov earth_x,y,z"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import bpy, fshoot as X; from bkit import *
out, pct, spp, cam, ear = sys.argv[1:6]; sc, co, r = X.start(pct, spp); r.resolution_x, r.resolution_y = 1920, 1080; S = X.Space('moon'); q = dict(f0=0, rate=1.); S.draw(sc, co, q, 0)
S.m.location = (0, 0, -9e5); S.o.location = [float(v) for v in ear.split(',')]; S.o.rotation_euler = (.4, .2, float(os.environ.get('ROT', .6))); [setattr(w.rotation_euler, 'y', .3) for w in S.wh]
for l in bpy.data.lights: l.energy *= float(os.environ.get("SUNX", 1.6)) if l.type == "SUN" else float(os.environ.get("FILL", 5))
e, g, f = X.nums(cam); X.look(co, e, g, f[0]); co.data.clip_end = 2e6; sc.frame_set(1); sc.render.use_motion_blur = False; sc.render.filepath = os.path.abspath(out); os.environ.get('ALPHA') and (setattr(sc.render, 'film_transparent', True), setattr(r.image_settings, 'file_format', 'PNG'), setattr(r.image_settings, 'color_mode', 'RGBA'), setattr(S.o, 'hide_render', True), setattr(S.m, 'hide_render', True), [setattr(o, 'hide_render', True) for o in bpy.data.objects if 'star' in o.name.lower()]); bpy.ops.render.render(write_still=True)
