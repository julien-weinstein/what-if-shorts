# how long does a frame take with other volume settings?   python gpu/bspeed.py
import sys, os, time, bpy; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../blender']; sys.argv = ['x']
import bfilm as B; from bkit import *; from bview import *
nm, f, pct = os.environ['SH'], int(os.environ['F']), os.environ.get('PCT', '67'); s = [x for x in B.S if x[0] == nm][0]; n = round(B.T0[nm] * 30) + f - s[2]; sc, co = start(pct, '24'); K = SETS[s[1]](); P = Piece(f'/w/v/bl/{s[1]}', K['sc'], K['dust'], K.get('vx', 1.)); K.get('haze') and haze(K['haze']); K.get('dem') and P.slope(K['dem']); t = time.time(); P.frame(f); print('LOAD', time.time() - t); [aim(co, B.cam(n + j), 1 + j) for j in (0, 1)]; sc.frame_set(1); os.makedirs('/w/sp', exist_ok=True); c = sc.cycles
print('NOW', c.volume_step_rate, c.volume_max_steps, c.volume_bounces, c.max_bounces, c.samples, c.use_adaptive_sampling, getattr(c, 'volume_biased', None))
for tag, kw in dict(warm={}, now={}, biased=dict(volume_biased=True, volume_step_rate=2., volume_max_steps=256), biased4=dict(volume_biased=True, volume_step_rate=5., volume_max_steps=128), b2=dict(volume_biased=True, volume_step_rate=3., volume_max_steps=128, volume_bounces=2)).items():
    try: [setattr(c, k, v) for k, v in kw.items()]
    except Exception as e: print(tag, e); continue
    sc.render.filepath = f'/w/sp/{nm}_{tag}.jpg'; t = time.time(); bpy.ops.render.render(write_still=True); print('TIME', nm, tag, round(time.time() - t, 1), flush=True)
