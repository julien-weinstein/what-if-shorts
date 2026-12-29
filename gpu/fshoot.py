"""Draw frames of the fast-car film (ffilm.py).   blender-env python gpu/fshoot.py all | every15 | a-b | f0,f1  PCT SPP     OUT=folder; many can run at once (lock files); FRAMES that exist are skipped"""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender', H_ + '/../long/fast-car']
import numpy as np, bpy; import cview as CV, fview as V, ffilm as F, herocar as HC, starline as SL, worb as WO; from bkit import *; from mathutils import Matrix
def nums(c): return [[float(q) for q in p.split(',')] for p in c.split(':')]
def mixc(A, B, u): a, b = nums(A), nums(B); u = u * u * (3 - 2 * u) * .6 + u * .4; return ':'.join(','.join(f'{x + (y - x) * u:.5f}' for x, y in zip(p, q)) for p, q in zip(a, b))
def look(co, e, g, fov, up=(0, 0, 1), roll=0.): e, g = Vector(e), Vector(g); z = (e - g).normalized(); x = Vector(up).cross(z).normalized(); co.location = e; co.rotation_mode = 'QUATERNION'; co.rotation_quaternion = Matrix((x, z.cross(x), z)).transposed().to_quaternion(); co.data.sensor_fit = 'HORIZONTAL'; co.data.angle = math.radians(fov)
EXPO = {('tower', 0): 1.1, ('towers', 78): 1.}      # street level in the shade of the towers
class Land:      # everything on the ground drawn by fview
    def __init__(S, k): S.s = V.make(k); S.k = k; S.first = True; S.ex = bpy.context.scene.view_settings.exposure
    def draw(S, sc, co, q, s):
        sc.view_settings.exposure = EXPO.get((q['env'], q['f0']), S.ex)
        f = q['f0'] + s * q['rate']; S.s.film(f, q['rate']); n = max(1, q['n'] - 1); co.rotation_mode = 'XYZ'
        for d in (-1, 0, 1): V.aim(co, S.s.X(f + d * q['rate']), mixc(q['A'], q['B'], min(1, max(0, (s + d) / n))), 1 + d)
        V.lin(co); co.data.clip_start = .05; co.data.clip_end = 40000; sc.frame_set(1); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
class Town:
    def __init__(S, k): import stripview as SV; S.V = SV; S.c = SV.City(f'{V.ROOT}/{k}'); S.L = f'{V.ROOT}/{k}'; S.n = len([q for q in os.listdir(S.L) if q[:4].isdigit()])
    def draw(S, sc, co, q, s): f = min(S.n - 2, int(round(q['f0'] + s * q['rate']))); S.c.frame(f); e, g, fv = nums(mixc(q['A'], q['B'], s / max(1, q['n'] - 1))); look(co, np.array(e) * S.V.U, np.array(g) * S.V.U, fv[0]); co.data.clip_end = 2e5; sc.frame_set(1); sc.render.use_motion_blur = False
class Star:
    def __init__(S, k): S.s = SL.Line(k); S.c = S.s.c
    def draw(S, sc, co, q, s): f = q['f0'] + s * q['rate']; S.s.frame(f); b = q['A'] == 'b'; e, g = np.array(S.c['e2' if b else 'e']), np.array(S.c['g2' if b else 'g']); look(co, g + (e - g) * (1 + .0012 * f), g, S.c['fov2' if b else 'fov']); co.data.clip_start = 1e-4; co.data.clip_end = 1000; sc.frame_set(1); sc.render.use_motion_blur = False
class Space:      # the car itself in space; one unit is a metre beside the car and a kilometre for the planets, which only have to look the right size
    def __init__(S, k):
        S.k = k; w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.5, .6, .8, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .012; S.car, S.wh = HC.car()
        d = dict(leave=(.35, .55, -.62), dive=(.75, .45, -.35), moon=(.55, .62, -.42))[k]; l = bpy.data.lights.new('sun', 'SUN'); l.energy = 5.; l.angle = .009; o = link(bpy.data.objects.new('sun', l)); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); r = np.random.default_rng(5); p = r.normal(0, 1, (6000, 3)); p /= np.linalg.norm(p, axis=1, keepdims=True); points('stars', p * 6e5, (r.pareto(2.2, 6000).clip(0, 5) * .05 + .10) * 1500, WO.glow('star', (1., .97, .92), 2.2), tone=np.clip(r.pareto(1.6, 6000) * .5, .15, 4))
        S.o, la, lo = WO.globe(); S.o.rotation_mode = 'XYZ'; S.r = 6371.; S.o.scale = (S.r,) * 3; n = len(la); attr(S.o, 'heat', np.full(n, 1.05 if k == 'moon' else 0., 'f4'))
        if k == 'leave': pass
        if k == 'moon':
            m, t, b = mat('moon', (.4, .4, .4), .95); tx = nd(t, 'ShaderNodeTexImage'); tx.image = bpy.data.images.load(os.path.abspath(H_ + '/../out/mw/moon.jpg')); t.links.new(tx.outputs[0], b.inputs['Base Color']); bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=1737.); S.m = bpy.context.object; S.m.data.materials.append(m); S.m.data.shade_smooth(); bump(t, b, tx.outputs[0], .5, 12.); S.m.rotation_euler = (.2, .1, 2.2)
        f = bpy.data.lights.new('fill', 'AREA'); f.energy = 260.; f.size = 9.; f.color = (.62, .76, 1.) if k != 'moon' else (1., .62, .36); o = link(bpy.data.objects.new('fill', f)); o.location = (2, 6, -7) if k == 'leave' else (-9, 4, 1); o.rotation_euler = (Vector((0, 0, .7)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    def draw(S, sc, co, q, s):
        t = (q['f0'] + s * q['rate']) / FPS_
        for w in S.wh: w.rotation_mode = 'XYZ'; w.rotation_euler.y = t * 21.
        if S.k == 'leave':      # 150 km up at 7.8 km/s; the car climbs away from the curve of the ground
            S.o.location = (0, 0, -S.r - 260 - 90 * t); S.o.rotation_euler = (.9, -7.8 * t * 4 / S.r - .55, .3); S.car.rotation_euler = (0, -.05 - .015 * t, 0); look(co, (-9. + 1.2 * t, -7.5 + .4 * t, 2.6), (3, 0, .5), 58, (0, 0, 1))
        elif S.k == 'dive':      # coming in: the planet grows ahead (slowed down very much)
            d = 7.2 - 1.42 * t; S.o.location = (S.r * d, S.r * .30, -S.r * .62); S.o.rotation_euler = (.5, .2, 2.4); S.car.rotation_euler = (.0, 0, 0); look(co, (-9.5 + .3 * t, -3.6, 2.7), (3, 0, .9), 56)
        else:      # leaving: the Moon goes by, the burning Earth is 384,400 km behind
            S.o.location = (-150000, 1500, 17000); S.o.rotation_euler = (.4, .2, .6 + .01 * t); u = t / 6.; S.m.location = (-1900 - 1150 * t, 3300 + 60 * t, 250); look(co, (9.4 - .25 * t, -3.5 + .05 * t, 1.75), (-1.2, .45, 1.15), 54)
        co.data.clip_start = .1; co.data.clip_end = 2e6; sc.frame_set(1); sc.render.use_motion_blur = False
FPS_ = 30.
def start(pct, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); [getattr(m, 'MATS', {}).clear() for m in list(sys.modules.values()) if hasattr(m, 'MATS') and isinstance(getattr(m, 'MATS'), dict)]; sc, co = CV.start(pct, spp); r = sc.render; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96; return sc, co, r
def scene(env, pct, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); [getattr(m, 'MATS', {}).clear() for m in list(sys.modules.values()) if hasattr(m, 'MATS') and isinstance(getattr(m, 'MATS'), dict)]; sc, co = CV.start(pct, spp); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96
    return sc, co, (Space if env in ('leave', 'dive', 'moon') else Star if env in SL.ST else Town if env[:2] == 'ct' else Land)(env)
if __name__ == '__main__':
    a, pct, spp = sys.argv[1], sys.argv[2], sys.argv[3]; out = os.environ.get('OUT', H_ + '/../out/fc/f'); os.makedirs(out, exist_ok=True); L = range(F.TOT) if a == 'all' else range(int(os.environ.get('FROM', 0)), F.TOT, int(a[5:])) if a.startswith('every') else range(int(a.split('-')[0]), min(F.TOT, int(a.split('-')[1]) + 1)) if '-' in a else [int(q) for q in a.split(',')]; by = {}; last = None
    ONLY = os.environ.get('ENVS', '').split(',') if os.environ.get('ENVS') else None
    for f in L:
        i, s = F.FR[f]; q = F.S[i]; (ONLY is None or q['env'] in ONLY) and by.setdefault(q['env'], []).append((f, q, s))
    for env, W in by.items():
        for f, q, s in W:
            fn = f'{out}/{f:05d}.jpg'
            if os.path.exists(fn): continue
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            try:
                if env != last: t0 = time.time(); sc, co, S = scene(env, pct, spp); last = env; print('BUILT', env, round(time.time() - t0, 1), flush=True)
                t0 = time.time(); [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; S.draw(sc, co, q, s); sc.render.filepath = fn + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.jpg', fn); print('FRAME', f, q['sc'], env, round(time.time() - t0, 1), flush=True)
            finally: os.path.exists(fn + '.lock') and os.remove(fn + '.lock')
