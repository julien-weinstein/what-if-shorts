"""Frames of Short #202: picture lit by the simulated fire, distance picture and camera for gpu/kpost.py.   blender-env python gpu/kshoot.py all|every15|a-b|f,f PCT SPP   (OUT=folder, resumable, many at once)
   or a free test: kshoot.py test ENV f PCT SPP OUTNAME CAMERA"""
import sys, os, math, time; os.environ['PORT'] = '1'; os.environ.setdefault('FILM', 'kfilm'); H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy, jshoot as J, kfilm as F; from bkit import *; import fireview as FV
from jstages import STAGE; STAGE['k100']['dk'], STAGE['k30']['dk'], STAGE['k300']['dk'], STAGE['k10']['dk'] = .0010, .0025, .0005, .010; os.chdir(H_ + '/..'); LP = float(os.environ.get('LP', .06)); L_ = []
def calc(p):      # the glowing gas as up to 10 soft lamps: centre, radius, area
    if not p: return []
    z = np.load(p); T, so, h, lo = z['T'], z['so'], float(z['h']), z['lo']; n = 4; q = [slice(0, a // n * n) for a in T.shape]
    if min(T.shape) < 8: return []
    e = np.interp(T[tuple(q)].astype('f4'), FV._T, FV.BB[:, 0]) * np.minimum(1, so[tuple(q)].astype('f4') * h * .5); e = e.reshape(T.shape[0] // n, n, T.shape[1] // n, n, T.shape[2] // n, n).sum((1, 3, 5)); i = np.argwhere(e > .02 * e.max()); w = e[tuple(i.T)]
    if e.max() < .2: return []
    X = lo + (i + .5) * n * h; r = np.random.default_rng(0); m = min(10, len(X)); c = X[r.choice(len(X), m, False, w / w.sum())]; o = []
    for _ in range(12):
        a = ((X[:, None] - c[None]) ** 2).sum(-1).argmin(1); s = np.bincount(a, w, m); c = np.stack([np.bincount(a, w * X[:, j], m) for j in range(3)], 1) / np.maximum(s, 1e-9)[:, None]
    for j in range(m):
        if s[j] > 0: o.append([*map(float, c[j]), max(3., math.sqrt((w[a == j] * ((X[a == j] - c[j]) ** 2).sum(1)).sum() / s[j])), float(s[j] * h ** 3 / 2.5)])
    return o
def lights(p, k, U, key=None):
    [bpy.data.objects.remove(o) for o in L_]; L_.clear(); q = H_ + '/klights.json'; import json
    if key is not None and os.path.exists(q) and not hasattr(lights, 'J'): lights.J = json.load(open(q))
    for x, y, z, R, area in (lights.J[key] if key is not None and key in getattr(lights, 'J', {}) else calc(p)):
        d = bpy.data.lights.new('fire', 'POINT'); d.color = (1., .42, .12); d.shadow_soft_size = R * .8 * k * U; d.energy = LP * 260. * area * (k * U) ** 2; o = bpy.data.objects.new('fire', d); bpy.context.scene.collection.objects.link(o); o.location = np.array([x, y, z + 1.5]) * k * U; o.visible_camera = False; L_.append(o)
def shot(sc, co, A, q, s, out):
    f = q['f0'] + s * q['rate']; r = sc.render; V = A.s; k, U = V.k, V.U; A.draw(sc, co, q, s); lights(F.firefile(q['env'], f), k, U, f"{q['env']}_{f:g}"); sc.frame_set(1); r.motion_blur_shutter = .5 / max(1, q['rate']); r.filepath = os.path.abspath(out + '.tmp.jpg'); bpy.ops.render.render(write_still=True)
    c = (r.use_motion_blur, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.use_adaptive_sampling); im = r.image_settings; o_ = (im.media_type, im.file_format, im.quality); v = [o for o in bpy.data.objects if o.type == 'VOLUME']; [setattr(o, 'hide_render', True) for o in v]; sc.view_layers[0].use_pass_z = True; r.use_motion_blur = False; sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.use_adaptive_sampling = False; im.media_type = 'MULTI_LAYER_IMAGE'; im.file_format = 'OPEN_EXR_MULTILAYER'; r.filepath = os.path.abspath(out + '.tmp.exr'); bpy.ops.render.render(write_still=True)
    r.use_motion_blur, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces, sc.cycles.use_adaptive_sampling = c; im.media_type, im.file_format, im.quality = o_; sc.view_layers[0].use_pass_z = False; [setattr(o, 'hide_render', False) for o in v]
    import OpenEXR; z = next(p.pixels for p in [p for q_ in OpenEXR.File(out + '.tmp.exr').parts for n, p in q_.channels.items() if 'Depth' in n]); z = np.minimum(z.astype('f4') / (k * U), 60000.).astype('f2'); m = np.array(co.matrix_world); e = m[:3, 3] / (k * U); g = e - m[:3, 2]; np.savez_compressed(out + '.tmp.npz', z=z, eye=e, tgt=g, fov=math.degrees(co.data.angle_y if co.data.sensor_fit == 'VERTICAL' else co.data.angle)); os.remove(out + '.tmp.exr'); os.replace(out + '.tmp.npz', out + '.npz'); os.replace(out + '.tmp.jpg', out + '.jpg')
def begin(e, pct, spp):
    from bview import start; bpy.ops.wm.read_factory_settings(use_empty=True); L_.clear(); sc, co = start(pct, spp); sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; return sc, co, J.Ground(e)
if __name__ == '__main__':
    if sys.argv[1] == 'lamps':      # for machines without the fire files
        import json; J_ = {}
        for q in F.S:
            for s in range(q['n']): f = q['f0'] + s * q['rate']; J_.setdefault(f"{q['env']}_{f:g}", [[round(v, 3) for v in o] for o in calc(F.firefile(q['env'], f))])
        json.dump(J_, open(H_ + '/klights.json', 'w'), separators=(',', ':')); print(len(J_)); sys.exit()
    if sys.argv[1] == 'test':
        e, f, pct, spp, out = sys.argv[2:7]; sc, co, A = begin(e, pct, spp)
        for j, c in enumerate(sys.argv[7:]): t0 = time.time(); g, cc = c.split('@') if '@' in c else (f, c); shot(sc, co, A, dict(env=e, f0=float(g), rate=1, n=2, A=cc, B=cc), 0, f'{out}{j}'); open(f'{out}{j}.txt', 'w').write(f'{e} {g}'); print('SAVED', j, round(time.time() - t0, 1), flush=True)
        sys.exit()
    w, pct, spp = sys.argv[1:4]; out = os.environ.get('OUT', 'out/jj/kf'); os.makedirs(out, exist_ok=True); N = range(F.TOT); L = list(N) if w == 'all' else list(N)[int(w[5:]) // 2::int(w[5:])] if w[:5] == 'every' else [int(x) for x in w.split(',')] if '-' not in w else list(range(*map(int, w.split('-')))); A = last = None
    for f in L:
        p = f'{out}/{f:05d}'; i, s = F.FR[f]; q = F.S[i]
        if os.path.exists(p + '.jpg'): continue
        try: os.close(os.open(p + '.lock', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        t0 = time.time()
        if last != q['env']: sc, co, A = begin(q['env'], pct, spp); last = q['env']
        shot(sc, co, A, q, s, p); os.remove(p + '.lock'); print('FRAME', f, q['env'], round(time.time() - t0, 1), flush=True)
