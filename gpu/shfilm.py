# Short #195 "Can a shredder shred a bigger shredder?": shots, sets and frames. 1080x1920, 30 fps, up to the jumbo in real time.
# python gpu/shfilm.py SIMROOT OUT f0,f1|all|K/N PCT SPP     (GPU=1 on the rented card; K/N = share K of N workers).   python3 gpu/shfilm.py  lists the shots
import sys, os, math, numpy as np; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, HERE + '/../blender']; from rigs import rig
FPS = 30; sm = lambda x: (lambda y: y * y * (3 - 2 * y))(min(1., max(0., x)))
def mv(e, e2, g, g2, fov, fov2=None): return lambda u: dict(eye=np.array(e) * (1 - sm(u)) + np.array(e2) * sm(u), tgt=np.array(g) * (1 - sm(u)) + np.array(g2) * sm(u), fov=fov + ((fov2 or fov) - fov) * sm(u))
# (name, seconds, simulation, machine, clock at the start, camera in units of the machine)
SHOTS = [
 ('hook', 3.5, 'car', 1, .10, mv((2.6, -5.0, 5.4), (1.7, -3.4, 4.3), (0, .1, .3), (0, .2, .1), 60, 54)),
 ('tank', 3.0, 'tank', 1, .05, mv((4.6, -8.8, 5.6), (3.3, -6.3, 4.4), (0, 0, 1.0), (0, -.4, .9), 58)),
 ('big1', 1.8, 'jammed', 4, .02, mv((6.6, -10.5, 2.6), (5.2, -8.4, 4.8), (0, 0, .2), (0, 0, .3), 60)),
 ('big2', 3.0, 'jammed', 4, 1.6, mv((1.5, -3.3, 2.5), (1.0, -2.5, 2.1), (0, 0, .5), (0, 0, .2), 54)),
 ('jet1', 1.8, 'jet', 18, .10, mv((6.4, 9.6, 5.8), (5.2, 7.8, 5.0), (0, .4, .1), (0, .3, .1), 60)),
 ('jet2', 2.1, 'jet', 18, 1.4, mv((1.5, -4.0, 2.7), (1.0, -3.2, 2.2), (0, 0, .4), (0, .2, .1), 58)),
 ('ship1', 1.9, 'ship', 45, 1.2, mv((7.5, -9.0, 5.8), (6.4, -7.6, 5.0), (0, .1, .1), (0, 0, .1), 58)),
 ('ship2', 2.3, 'ship', 45, 4.0, mv((-1.6, 4.6, 2.5), (-1.0, 3.3, 1.9), (0, 0, .3), (0, -.2, .1), 58)),
 ('all1', 2.2, 'all_', 180, .4, mv((6.5, -11.5, 2.8), (5.8, -10.3, 5.0), (0, 0, .2), (0, 0, .3), 62)),
 ('all2', 3.6, 'all_', 180, 10.3, mv((2.0, -4.2, 3.7), (1.3, -2.9, 2.7), (0, -.1, .3), (0, .1, .1), 58)),
 ('end', 3.0, 'all_', 180, 26.0, mv((2.0, -4.4, 4.0), (23.8, -45.8, 39.8), (0, 0, .2), (0, .9, -7.0), 58, 60))]
SPD = dict(ship=1.5, all_=4.5); RATE = dict(all_=20)      # the two biggest play faster than life, each at one steady speed
FR = []; A0 = {}
for i, S in enumerate(SHOTS): A0[S[0]] = len(FR) / FPS; FR += [(i, k / FPS, S[4] + k / FPS * SPD.get(S[2], 1.)) for k in range(int(round(S[1] * FPS)))]
N = len(FR); COL = {1: (.50, .20, .008), 4: (.02, .13, .45), 18: (.03, .26, .07), 45: (.40, .02, .014), 180: (.055, .055, .06), 1650: (.42, .17, .008)}
def cam(f): i, s, t = FR[f]; S = SHOTS[i]; c = S[5](s / S[1]); return dict(eye=c['eye'] * S[3], tgt=c['tgt'] * S[3], fov=c['fov'])
def props(q, sim):      # the world around each machine, to show its size
    import bpy; from bkit import mesh, mat, person, skyline, boxes; from shview import mats
    z = rig(str(float(q))).floor; r = np.random.default_rng(int(q)); G = lambda *a, **k: mat(*a, **k)[0]
    def copies(name, X, F, part, M, at, s=1.):      # at = (x, y, yaw)
        o = mesh(name, X * s, F, M[0]); [o.data.materials.append(m) for m in M[1:]]; o.data.polygons.foreach_set('material_index', part[F].max(1).astype('i4')); o.data.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); o.data.set_sharp_from_angle(angle=.6); o.location = (at[0][0], at[0][1], z); o.rotation_euler = (0, 0, at[0][2])
        for x, y, a in at[1:]: p = o.copy(); bpy.context.scene.collection.objects.link(p); p.location = (x, y, z); p.rotation_euler = (0, 0, a)
    sh = [G('s%d' % i, c, .7) for i, c in enumerate([(.55, .05, .04), (.05, .15, .5), (.8, .5, .05), (.08, .35, .12), (.7, .7, .7)])]
    def crowd(P, h=1.75): [person('p%d' % i, sh[i % 5], (x, y, z), a, (r.uniform(8, 30), r.uniform(8, 30) if i % 4 else 150), 5) for i, (x, y, a) in enumerate(P)]
    def load(n): m = np.load(f'{ROOT}/{n}/mesh.npz'); X = m['X'].copy(); X -= [(X[:, 0].min() + X[:, 0].max()) / 2, 0, X[:, 2].min()]; return n, X, m['F'], m['part']
    if q in (1, 4): crowd([(s * r.uniform(5.2, 7.5) * q ** .85, r.uniform(-9, 9) * q ** .7, r.uniform(0, 360)) for s in (-1, 1) for _ in range(9 if q == 1 else 14)])
    if q in (4, 18): n, X, F, p = load('car'); copies('car', X, F, p, mats('car'), [(s * (q * 4.6 + 5 + 6 * k), y, r.normal(0, .06) + 3.14 * (k % 2)) for s in (-1, 1) for k in range(3) for y in np.arange(-60 if q == 4 else -130, 60 if q == 4 else 130, 3.4 if q == 99 else 7.)])
    if q == 18: n, X, F, p = load('jet'); copies('jt', X, F, p, mats('jet'), [(s * 160, y, s * 1.57) for s in (-1, 1) for y in (-170, -90, -10, 70, 150)])
    if q == 4: boxes('bld', [(s * x, y, z + h / 2) for s, x, y, h in ((-1, 70, -20, 12), (1, 75, 30, 9), (-1, 60, 60, 7), (1, 60, -60, 10), (0, 0, 95, 14))], [(26, 40, 12), (30, 36, 9), (22, 30, 7), (24, 30, 10), (70, 24, 14)], G('shed', (.42, .42, .40), .8))
    if q in (18, 45, 180, 1650):
        T = []; w = 6.0 * q if q < 1000 else 9.5 * q; st = {18: 95, 45: 95, 180: 120, 1650: 0}[q]; out = {18: 1650, 45: 1700, 180: 3800, 1650: 0}[q]
        for x in np.arange(-out, out, max(st, 1)) if st else []:
            for y in np.arange(-out, out, st):
                e = 3.6 * q if q > 18 else 260; g = 6.2 * q if q > 18 else 330
                if abs(x) < e and abs(y) < g or r.random() < .12: continue
                d = math.hypot(x, y); h = {18: 14, 45: 50, 180: 170}[q] * r.lognormal(-.2, .5) * (1.3 - .5 * d / out); T.append((x + r.uniform(-8, 8), y + r.uniform(-8, 8), r.uniform(34, 62), r.uniform(34, 62), max(9, h), int(r.random() < .5), z))
        if T: near = [b for b in T if math.hypot(b[0], b[1]) < out * .5]; far = [b for b in T if math.hypot(b[0], b[1]) >= out * .5]; skyline(near, r, 4. if q == 18 else 8.); boxes('far', [(b[0], b[1], z + b[4] / 2) for b in far], [(b[2], b[3], b[4]) for b in far], G('farb', (.36, .35, .34), .7))
if __name__ == '__main__' and len(sys.argv) < 3: print(N, 'frames', round(N / FPS, 1), 's'); [print(f'{A0[s[0]]:6.2f}  {int(A0[s[0]] * FPS + .5):4d}  {s[0]}') for s in SHOTS]
elif __name__ == '__main__':
    import bpy, time; from bkit import *; from shview import stage, Thing, disc
    ROOT, out, fr, pct, spp = sys.argv[1:6]; os.makedirs(out, exist_ok=True); L = [int(x) for x in fr.split(',')] if ',' in fr or fr.isdigit() else list(range(N))
    if '/' in fr: k, n = map(int, fr.split('/')); L = [f for f in range(N) if f % n == k]
    cur = None
    for f in L:
        p = f'{out}/{f:04d}.jpg'; i, s, t = FR[f]; S = SHOTS[i]; key = (S[2], S[3], S[0] == 'end')
        if os.path.exists(p): continue
        t0 = time.time()
        if key != cur:
            cur = key; bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(int(pct), int(spp), bounces=6, blur=.5); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'
            q = S[3]; tt = rig(str(float(q))); R = stage(tt, COL[q]); T = Thing(f'{ROOT}/{S[2]}', q, S[2]); T.hz = RATE.get(S[2], 60); T.nc = {'jammed': 14, 'car': 30, 'tank': 8}.get(S[2], 60) * 60 // T.hz; T.flo = tt.floor; props(q, S[2]); R2 = []; F1 = max(int(x[:4]) for x in os.listdir(f'{ROOT}/{S[2]}') if x[:4].isdigit())
            if key[2]:      # the last machine turns out to stand in the hopper of a far bigger one
                old = set(bpy.data.objects); w0 = bpy.context.scene.world; big = rig('1650'); R2 = stage(big, COL[1650]); bpy.context.scene.world = w0; up = tt.floor - big.R * .98
                [setattr(o, 'location', o.location + Vector((0, 0, up))) for o in bpy.data.objects if o not in old]; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.name.startswith(('ground', 'tg', 'tc', 'far')) and o in old]
        sp = SPD.get(S[2], 1.); hz = RATE.get(S[2], 60); j = min(F1 - 1, int(round(t * hz))); a = T.frame(j, sp * hz / 60); a1 = float(np.load(f'{ROOT}/{S[2]}/{j + 1:04d}.npz')['a']); da = (a1 - a) * sp * hz / 30; a += (t * hz - j) * (a1 - a)
        for RR, aa, d in ((R, a, da), (R2, max(0, s - 1.) ** 2 * .10, max(0, s - 1.) * .2 / 30)):
            for o, sg in RR:
                for k in (0, 2): o.rotation_euler = (0, sg * (aa + (k - 1) * d), 0); o.keyframe_insert('rotation_euler', frame=k)
                for q_ in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(z_, 'interpolation', 'LINEAR') for z_ in q_.keyframe_points]
        sc.frame_set(1); aim(co, cam(f), 1); r.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
