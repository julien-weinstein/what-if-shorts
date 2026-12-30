"""Dedicated thumbnail pictures of #13: blender-env python gpu/cthumb.py PLACE PCT SPP OUT 'moment|camera' ..      camera as in ffilm.py; hardly any motion blur"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import bpy, fshoot as X
env, pct, spp, out = sys.argv[1:5]; sc, co, S = X.scene(env, pct, spp)
for i, a in enumerate(sys.argv[5:]):
    f, c = a.split('|'); [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; S.draw(sc, co, dict(env=env, f0=float(f), rate=.05, n=2, A=c, B=c), 0); co.data.clip_start = float(os.environ.get('NEAR', .05)); sc.render.motion_blur_shutter = float(os.environ.get('SHUT', .3)); sc.render.filepath = os.path.abspath(f'{out}-{i}.jpg'); bpy.ops.render.render(write_still=True); print('SAVED', i, flush=True)
