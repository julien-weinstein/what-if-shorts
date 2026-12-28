# Draw saved shredder frames: python shview.py SIMDIR OUT f0,f1|all PCT SPP [cam]   (GPU=1 on the rented card)
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../blender']
import numpy as np, math, time, glob, bpy; from bkit import *; from rigs import rig
def disc(t, w):      # one hooked cutter as a closed solid, same outline as prof() in crush.py, axis along y
    k = 24 * t.n; th = np.arange(k) / k * 2 * math.pi; p = (th * t.n / (2 * math.pi)) % 1; r = t.R - t.hook * (1 - p) ** 2; q = np.stack([r * np.sin(th), r * np.cos(th)], 1); V = [np.stack([q[:, 0], np.full(k, s * w / 2), q[:, 1]], 1) for s in (-1, 1)]; V = np.concatenate(V + [[[0, -w / 2, 0], [0, w / 2, 0]]]); i = np.arange(k); j = (i + 1) % k
    return V, np.concatenate([np.stack([i, j, j + k], 1), np.stack([i, j + k, i + k], 1), np.stack([j, i, np.full(k, 2 * k)], 1), np.stack([i + k, j + k, np.full(k, 2 * k + 1)], 1)])
def steel(name, col, sc, rust=.0, rough=.35, metal=1.):
    m, t, b = mat(name, col, rough, metal); n = noise(t, 3.2 / sc, 10., .65); c = ramp(t, n, [(.35, col), (.62, tuple(np.array(col) * .55)), (.78, (.16, .07, .03) if rust else tuple(np.array(col) * .4))]); t.links.new(c, b.inputs['Base Color']); r = ramp(t, noise(t, 9. / sc, 8.), [(.3, (rough,) * 3), (.8, (min(1, rough + .3),) * 3)]); t.links.new(r, b.inputs['Roughness']); bump(t, b, noise(t, 40. / sc, 5.), .15, .01 * sc); return m
def paint(name, col, sc=1.):      # car paint: shiny outside, bare torn metal where the sheet was stretched (attribute 'wear')
    m, t, b = mat(name, col, .25, 0., coat=.6); w = tone(t, 'wear'); n = noise(t, 28. / sc, 6.); a = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(w, a.inputs[0]); a.inputs[1].default_value = 1.6; t.links.new(n, a.inputs[2]); f = ramp(t, a.outputs[0], [(.95, (0, 0, 0)), (1.05, (1, 1, 1))]); x = nd(t, 'ShaderNodeMix', data_type='RGBA'); t.links.new(f, x.inputs[0]); x.inputs[6].default_value = (*col, 1); x.inputs[7].default_value = (.42, .42, .43, 1); t.links.new(x.outputs[2], b.inputs['Base Color']); t.links.new(f, b.inputs['Metallic']); return m
def stage(t, col=(.50, .20, .008)):
    W = t.a + t.R; s = t.R / .75; sky(42, 150, .085); g = steel('floor', (.13, .125, .12), 4 * s, 0, .85, 0.); mesh('ground', np.array([[-900, -900, t.floor], [900, -900, t.floor], [900, 900, t.floor], [-900, 900, t.floor]], float) * [s, s, 1], np.array([[0, 1, 2], [0, 2, 3]]), g)
    y = steel('body', col, s, 1, .5, 0.); dk = steel('dark', (.10, .10, .11), s, 0, .5, .6); hw = W * 1.0 + .02 * s; L = t.L; T = t.top; th = .08 * s
    for q in (-1, 1):      # sloping hopper walls and end plates
        z = np.array([-t.R, t.R * .3, T]); x = q * (hw + np.maximum(0, z - t.R * .3) * t.slope); V, F = [], []
        for k, d in enumerate((0, th)): V += [(x[i] + q * d, y_, z[i]) for i in range(3) for y_ in (-L - th, L + th)]
        F = [(0, 1, 3), (0, 3, 2), (2, 3, 5), (2, 5, 4), (6, 9, 7), (6, 8, 9), (8, 11, 9), (8, 10, 11), (4, 5, 11), (4, 11, 10), (0, 2, 8), (0, 8, 6), (2, 4, 10), (2, 10, 8), (1, 7, 9), (1, 9, 3), (3, 9, 11), (3, 11, 5)]; mesh('wall', np.array(V, float), np.array(F), y)
        x2 = hw + (T - t.R * .3) * t.slope; P = [(-hw, -t.R), (hw, -t.R), (hw, t.R * .3), (x2, T), (-x2, T), (-hw, t.R * .3)]; V = [(a, q * (L + d), b) for d in (0, th) for a, b in P]; F = [(0, i, i + 1) for i in range(1, 5)] + [(6, i + 7, i + 6) for i in range(1, 5)] + [(i, (i + 1) % 6, 6 + i) for i in range(6)] + [((i + 1) % 6, 6 + (i + 1) % 6, 6 + i) for i in range(6)]; mesh('end', np.array(V, float), np.array(F), y)
    x2 = hw + (T - t.R * .3) * t.slope + th; C, Z = [], []
    for q in (-1, 1): C += [(q * x2, 0, T), (0, q * (L + th), T)]; Z += [(.16 * s, 2 * L + .4 * s, .16 * s), (2 * x2 + .16 * s, .16 * s, .16 * s)]; C += [(q * (hw + .5 * s), a * L * .92, (t.floor + t.R * .3) / 2) for a in (-1, 1)]; Z += [(.28 * s, .28 * s, t.R * .3 - t.floor)] * 2; C += [(q * (hw + .16 * s), 0, -t.R * .8), (q * t.a, L + .55 * s, 0)]; Z += [(.3 * s, 2 * L + .5 * s, .34 * s), (.8 * s, .9 * s, 1.0 * s)]
    bev(boxes('frame', np.array(C), np.array(Z), dk), .02 * s)
    st = steel('cut', (.52, .52, .54), .5 * s, 0, .28); V, F = disc(t, t.w * .93); R = []; n = int(2 * t.L / t.w)
    for k in range(2):
        A, B, c = [], [], 0; ys = np.arange(-int(t.L / t.w) - 1, int(t.L / t.w) + 2)
        for u in ys:
            if (u - k) % 2 == 0 and abs((u + .5) * t.w) < t.L: a = 0.; A.append(V + [0, (u + .5) * t.w, 0]); B.append(F + c); c += len(V)
        o = mesh('rot', np.concatenate(A), np.concatenate(B), st); sg = 1 - 2 * k; o.scale = (sg, 1, 1); o.location = (-t.a * sg, 0, t.z0); bev(o, .006 * s, 1); m = 28; a = np.arange(m) / m * 6.2832; V2 = np.array([(t.Rs * math.cos(q), y_, t.Rs * math.sin(q)) for y_ in (-t.L, t.L) for q in a]); i = np.arange(m); j = (i + 1) % m; mesh('sh', V2, np.concatenate([np.stack([i, j, j + m], 1), np.stack([i, j + m, i + m], 1)]), dk, True).location = (-t.a * sg, 0, t.z0); R.append((o, sg))
    return R
def mats(name, sc=1.):      # one material per part number (see gpu/things.py)
    P = lambda i, c: paint(f'p{name}{i}', c, sc); G = lambda: mat('gl', (.03, .045, .05), .05, 0., .9)[0]; dk = lambda: mat('dk', (.035, .035, .04), .7)[0]; en = lambda: steel('en', (.33, .33, .34), .3 * sc, 1, .45); st = lambda: steel('st', (.5, .5, .52), .5 * sc, 1, .32); og = (.12, .16, .045)
    if name in ('tank', 'jammed'): T = [P(0, og), dk(), steel('trk', (.10, .095, .09), .3 * sc, 1, .55), dk(), en(), steel('whl', (.10, .125, .05), .3 * sc, 0, .5)]
    if name == 'tank': return T
    M = [P(0, (.62, .24, .008)), dk(), steel('fr', (.10, .10, .11), sc, 0, .5), dk(), en(), st()]
    if name == 'jammed': return M + [dk()] * 4 + T
    if name == 'jet': return [P(0, (.80, .81, .83)), G(), dk(), dk(), en(), steel('eng', (.60, .61, .64), .5 * sc, 0, .3), P(6, (.02, .12, .55))]
    if name == 'ship': return [P(0, (.02, .07, .22)), P(1, (.45, .03, .02)), P(2, (.20, .24, .22)), P(3, (.82, .82, .80)), en()] + [P(5 + i, c) for i, c in enumerate([(.55, .03, .02), (.02, .20, .50), (.70, .32, .02), (.05, .32, .14), (.60, .60, .58)])]
    if name == 'all_': return sum([[P(i, c)] + M[1:] + [dk()] * 4 for i, c in enumerate(((.45, .02, .015), (.03, .26, .07), (.02, .13, .45)))], [])
    return [P(0, (.62, .012, .01)), G(), dk(), mat('ty', (.018, .018, .018), .85)[0], en(), steel('rim', (.62, .62, .64), .3 * sc, 0, .3), mat('lamp', (.9, .85, .7), .1, 0., .9)[0]]
class Thing:
    def __init__(S, d, sc=1., name='car'): S.d = d; z = np.load(d + '/mesh.npz'); S.F, S.part, S.X = z['F'], z['part'], z['X']; S.M = mats(name, sc); S.o = S.co = None; S.dead = {}; S.q = sc; S.hz = 60; S.nc = 60; S.flo = -1e9; S.l0 = np.linalg.norm(S.X[S.F[:, 0]] - S.X[S.F[:, 1]], axis=1); S.wear = np.zeros(len(S.X), 'f4')
    def frame(S, f, sp=1.):
        z = np.load(f'{S.d}/{f:04d}.npz'); al = np.unpackbits(z['al'])[:len(S.F)] == 1; x = z['x']; F = S.F[al]; drop(S.o); me = bpy.data.meshes.new('thing'); me.vertices.add(len(x)); me.vertices.foreach_set('co', x.ravel()); me.loops.add(3 * len(F)); me.loops.foreach_set('vertex_index', F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.arange(len(F)) * 3); me.polygons.foreach_set('material_index', S.part[F].max(1).astype('i4')); [me.materials.append(m) for m in S.M]; me.update(calc_edges=True); me.polygons.foreach_set('use_smooth', np.ones(len(F), bool)); me.set_sharp_from_angle(angle=.6); S.o = link(bpy.data.objects.new('thing', me))
        e = abs(np.linalg.norm(x[S.F[:, 0]] - x[S.F[:, 1]], axis=1) / S.l0 - 1); w = np.zeros(len(x), 'f4'); np.maximum.at(w, S.F.ravel(), np.repeat(np.where(al, np.clip(e * 2.2, 0, 1), 1.), 3).astype('f4')); S.wear = w; attr(S.o, 'wear', w); p = f'{S.d}/{f + 1:04d}.npz'
        if os.path.exists(p): attr(S.o, 'velocity', ((np.load(p)['x'] - x) * 60. * sp).astype('f4'), 'FLOAT_VECTOR')
        S.chips(f, x, al); return float(z['a']) if 'a' in z.files else 0.
    def chips(S, f, x, al):      # scraps: a share of the pieces that tear loose fly off and fall, from where the simulation tore them
        hz, q = S.hz, S.q; n = int(.75 * math.sqrt(q) ** .6 * hz); P, C = [], []; prev = al
        for k in range(f, max(0, f - n), -1):
            if k not in S.dead:
                a, b = (np.unpackbits(np.load(f'{S.d}/{j:04d}.npz')['al'])[:len(S.F)] == 1 for j in (k - 1, k)); d = np.flatnonzero(a & ~b); r = np.random.default_rng(k); d = r.choice(d, min(len(d), S.nc), replace=False); X = np.load(f'{S.d}/{k:04d}.npz')['x'][S.F[d]] if len(d) else np.zeros((0, 3, 3)); m = X.mean(1); S.dead[k] = (d, m, S.X[S.F[d]] - S.X[S.F[d]].mean(1, keepdims=True), r.normal(0, 1, (len(d), 3)) * [1.3, 1.3, .9] + [0, 0, 2.6], r.normal(0, 5, (len(d), 3)))
            d, m, T, v, w = S.dead[k]
            if not len(d): continue
            t = (f - k) / hz; ok = m[:, 2] > -.2 * q; p = m + v * math.sqrt(q) * t - [0, 0, 4.9 * t * t]; p[:, 2] = np.maximum(p[:, 2], S.flo); ang = w * t / math.sqrt(q) * 2; c, s = np.cos(ang), np.sin(ang); Q = T * 1.5; y, z_ = Q[..., 1] * c[:, :1] - Q[..., 2] * s[:, :1], Q[..., 1] * s[:, :1] + Q[..., 2] * c[:, :1]; u, z_ = Q[..., 0] * c[:, 1:2] - z_ * s[:, 1:2], Q[..., 0] * s[:, 1:2] + z_ * c[:, 1:2]; P.append((p[:, None] + np.stack([u, y, z_], -1))[ok]); C.append(S.part[S.F[d]].max(1)[ok])
        drop(S.co); S.co = None
        if P and sum(map(len, P)): V = np.concatenate(P).reshape(-1, 3); S.co = mesh('chips', V, np.arange(len(V)).reshape(-1, 3), S.M[0]); [S.co.data.materials.append(m) for m in S.M[1:]]; S.co.data.polygons.foreach_set('material_index', np.concatenate(C).astype('i4')); attr(S.co, 'wear', np.random.default_rng(1).random(len(V)).astype('f4') * .6)
CAM = dict(a=dict(eye=(3.0, -6.2, 5.6), tgt=(0, -.2, .3), fov=62), top=dict(eye=(.9, -2.6, 4.9), tgt=(0, .1, -.2), fov=58), low=dict(eye=(4.6, -4.2, -2.1), tgt=(0, 0, -1.3), fov=52))
if __name__ == '__main__':
    d, out, fr, pct, spp = sys.argv[1:6]; cam = sys.argv[6] if len(sys.argv) > 6 else 'a'; os.makedirs(out, exist_ok=True); bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(int(pct), int(spp), bounces=6, blur=.5); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.cycles.use_denoising = True
    n = os.environ.get('RIG', 'car'); t = rig(n); COL = {'4': (.015, .10, .38), '18': (.02, .20, .055), '45': (.34, .018, .012), '120': (.05, .05, .055)}; R = stage(t, COL.get(n, (.50, .20, .008))); T = Thing(d, t.R / .75, os.environ.get('THING', 'car')); k = t.R / .75; c = {a: (tuple(q * k for q in b) if a != 'fov' else b) for a, b in CAM[cam].items()}
    for f in ([int(x) for x in fr.split(',')] if fr != 'all' else range(len(glob.glob(d + '/[0-9]*.npz')))):
        p = f'{out}/{f:04d}.jpg'
        if os.path.exists(p): continue
        t0 = time.time(); a = T.frame(f)
        for o, sg in R: o.rotation_euler = (0, sg * a, 0)
        sc.frame_set(1); aim(co, c, 1); r.filepath = p; bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
