"""Draw frames of the jumbo film (jfilm.py).   blender-env python gpu/jshoot.py all | every15 | a-b | f0,f1  PCT SPP     OUT=folder; many can run at once (lock files); frames that exist are skipped"""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy; F = __import__(os.environ.get('FILM', 'jfilm')); PORT = bool(os.environ.get('PORT')); from bkit import *; from mathutils import Matrix
def nums(c): return [[float(q) for q in p.split(',')] for p in c.split(':')]
def mixc(A, B, u): a, b = nums(A), nums(B); u = min(1, max(0, u)); u = u * u * (3 - 2 * u) * .6 + u * .4; return [[x + (y - x) * u for x, y in zip(p, q)] for p, q in zip(a, b)]
class Ground:
    def __init__(S, k): import jview as JV; S.V = JV; S.s = JV.Stage(k); S.ex = bpy.context.scene.view_settings.exposure; S.last = None
    def aim(S, co, p, f, key):
        s = S.s; k = s.k; o = s.xy(f); o = np.array([0, o[1], 0.]); fe = p[3][0] if len(p) > 3 else 1.; ft = p[4][0] if len(p) > 4 else fe; e, g = Vector((np.array(p[0]) * k + o * fe) * s.U), Vector((np.array(p[1]) * k + o * ft) * s.U); z = (e - g).normalized(); x = Vector((0, 0, 1)).cross(z).normalized(); co.location = e; co.rotation_mode = 'XYZ'; co.rotation_euler = Matrix((x, z.cross(x), z)).transposed().to_euler('XYZ', co.rotation_euler) if key is not None else Matrix((x, z.cross(x), z)).transposed().to_euler(); co.data.sensor_fit = 'VERTICAL' if PORT else 'HORIZONTAL'; co.data.angle = math.radians(p[2][0])
        if key is not None: co.keyframe_insert('location', frame=key); co.keyframe_insert('rotation_euler', frame=key)
    def draw(S, sc, co, q, s):
        f = q['f0'] + s * q['rate']; n = max(1, q['n'] - 1); S.last != f and S.s.frame(f); S.last = f; co.animation_data_clear(); blur = S.s.k <= 30
        for d in ((-1, 0, 1) if blur else (0,)): S.aim(co, mixc(q['A'], q['B'], (s + d) / n), f + d * q['rate'], 1 + d if blur else None)
        co.data.clip_start = .02 * S.s.k * S.s.U; co.data.clip_end = 60000 * max(1, S.s.k / 10) * S.s.U; sc.frame_set(1); sc.render.use_motion_blur = blur; sc.render.motion_blur_shutter = .5
class Orbit:
    def __init__(S, k): import jorbit as JO; S.O = JO; S.s = JO.Orb(); bpy.context.scene.cycles.volume_step_rate = .15
    def draw(S, sc, co, q, s): f = q['f0'] + s * q['rate']; S.s.frame(f); p = mixc(q['A'], q['B'], s / max(1, q['n'] - 1)); S.O.cam(co, ':'.join(','.join(map(str, a)) for a in p), S.s.yc); sc.frame_set(1); sc.render.use_motion_blur = False
if __name__ == '__main__':
    from bview import start; w, pct, spp = sys.argv[1:4]; out = os.environ.get('OUT', 'out/jj/f'); os.makedirs(out, exist_ok=True); N = range(F.TOT)
    L = list(N) if w == 'all' else list(N)[int(w[5:]) // 2::int(w[5:])] if w[:5] == 'every' else [int(x) for x in w.split(',')] if '-' not in w else list(range(*map(int, w.split('-'))))
    env = os.environ.get('ENVS'); L = [f for f in L if not env or F.S[F.FR[f][0]]['env'] in env.split(',')]; E = []; [E.append(e) for e in (F.S[F.FR[f][0]]['env'] for f in L) if e not in E]; r = int(os.environ.get('ROT', 0)); E = E[r % max(1, len(E)):] + E[:r % max(1, len(E))]
    for e in E:
        todo = [f for f in L if F.S[F.FR[f][0]]['env'] == e and not os.path.exists(f'{out}/{f:05d}.jpg')]; A = None
        for f in todo:
            p = f'{out}/{f:05d}.jpg'
            if os.path.exists(p): continue
            try: os.close(os.open(p[:-4] + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            t0 = time.time()
            if A is None: bpy.ops.wm.read_factory_settings(use_empty=True) if e != E[0] else None; sc, co = start(pct, spp); sc.render.resolution_x, sc.render.resolution_y = (1080, 1920) if PORT else (1920, 1080); A = (Orbit if e == 'orb' else Ground)(e)
            i, s = F.FR[f]; A.draw(sc, co, F.S[i], s); sc.render.filepath = os.path.abspath(p[:-4] + '.tmp.jpg'); bpy.ops.render.render(write_still=True); os.replace(p[:-4] + '.tmp.jpg', p); os.remove(p[:-4] + '.lock'); print('FRAME', f, e, round(time.time() - t0, 1), flush=True)
