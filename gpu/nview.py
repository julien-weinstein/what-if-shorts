"""Draw the tornado film.   python nview.py ROOT SCENE OUT f0,f1.. PCT SPP eye:tgt:fov ..   Everything is drawn at 1 / (R / 60) of its size when the funnel is wider than 60 m (Blender draws tiles in kilometre-sized smoke)."""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy; from bkit import *; from scipy.spatial.transform import Rotation as Ro; from scipy.ndimage import gaussian_filter
import bview as BV, cview as CV, wview as WV, build as B, nsets as NS, funnel as FN; from bview import start, solid2, flat
K = NS.KIND
def rings(prof, n=40):      # closed shape turned round the x axis: prof = [(x, r)]
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.concatenate([np.c_[np.full(n, x), r * np.cos(a), r * np.sin(a)] for x, r in prof]); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(len(prof) - 1) for j in range(n)]; return V, np.array(F)
def capsule(L, R, e=.45): u = np.linspace(0, np.pi / 2, 9); return rings([(-L / 2 - R * e * math.cos(t), R * math.sin(t)) for t in u] + [(L / 2 + R * e * math.cos(t), R * math.sin(t)) for t in u[::-1]])
def bx(c, s): c, s = np.array(c, float), np.array(s, float) / 2; V = np.array([[x, y, z] for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)]) * s + c; return V, BV.FACE
def loft(st, n=26, p=4.):      # car body: stations (x, half width, bottom, top)
    a = np.linspace(0, 2 * np.pi, n, endpoint=False); s, c = np.sin(a), np.cos(a); f = lambda v: np.sign(v) * np.abs(v) ** (2 / p); V = np.concatenate([np.c_[np.full(n, x), w * f(c), (b + t) / 2 + (t - b) / 2 * f(s)] for x, w, b, t in st]); m = len(st); F = [[i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j] for i in range(m - 1) for j in range(n)]; return V, F + [list(range(n))[::-1], [(m - 1) * n + j for j in range(n)]]
def wheel(x, y, r, w): V, F = rings([(-w / 2, .0), (-w / 2, r * .92), (-w * .35, r), (w * .35, r), (w / 2, r * .92), (w / 2, 0)], 24); return np.c_[V[:, 1] + x, V[:, 0] + y, V[:, 2] + r], F
def shape(kind, L, W, H):      # list of (points, faces, material name), centred on the box that stands for it in the simulation
    z = -H / 2; k = K[kind]; o = []
    if k == 'car':
        q = L / 4.4; o.append((*loft([(x * q, w, b, t) for x, w, b, t in ((-2.2, .62, .42, .72), (-2.12, .80, .30, .88), (-1.6, .88, .22, .96), (-.6, .90, .20, .95), (.6, .90, .20, .93), (1.4, .88, .22, .86), (2.0, .80, .28, .74), (2.2, .60, .38, .62))]), 'paint')); o.append((*loft([(x * q, w, b, t) for x, w, b, t in ((-1.95, .62, .90, .95), (-1.35, .70, .90, 1.36), (-.7, .72, .90, 1.45), (.1, .71, .90, 1.42), (.95, .66, .86, .92))]), 'glass'))
        o += [(*bx((-.55 * q, 0, 1.43), (1.25 * q, 1.22, .05)), 'paint')] + [(*wheel(sx * 1.35 * q, sy * .80, .33, .22), 'tyre') for sx in (-1, 1) for sy in (-1, 1)] + [(*bx((2.12 * q, s * .58, .64), (.12, .30, .13)), 'lamp') for s in (-1, 1)] + [(*bx((-2.14 * q, s * .62, .78), (.10, .26, .13)), 'red') for s in (-1, 1)]
    elif k in ('tankcar', 'tanker'):
        r = W * .49; V, F = capsule(L * (.86 if k == 'tankcar' else .74), r); x0 = 0 if k == 'tankcar' else -L * .1; o.append((V + [x0, 0, H - r - .15], F, 'tankw' if k == 'tankcar' else 'steelb')); o.append((*bx((x0, 0, H - .1), (1.2, .9, .3)), 'steelg')); o.append((*bx((0, 0, .95), (L * .98, .5, .28)), 'dark'))
        for x in np.linspace(-.3, .3, 3) * L: V2, F2 = rings([(-.05, r + .02), (.05, r + .02)], 40); o.append((V2 + [x0 + x, 0, H - r - .15], F2, 'steelg'))
        if k == 'tankcar': o += [(*wheel(sx * (L * .36) + d, sy * .75, .46, .14), 'steelg') for sx in (-1, 1) for d in (-.9, .9) for sy in (-1, 1)] + [(*bx((sx * L * .36, sy * .95, .55), (2.4, .12, .3)), 'dark') for sx in (-1, 1) for sy in (-1, 1)]; o.append((*rings([(-1.1, r + .012), (1.1, r + .012)], 40), 'red')); V3 = o[-1][0] + [0, 0, H - r - .15]; o[-1] = (V3, o[-1][1], 'red')
        else: o += [(*loft([(L * .30, 1.18, .5, 2.7), (L * .33, 1.24, .4, 3.0), (L * .44, 1.24, .4, 3.0), (L * .485, 1.2, .4, 2.2), (L * .50, 1.1, .5, 1.9)]), 'cab')] + [(*wheel(x * L, sy * 1.0, .5, .32), 'tyre') for x in (-.42, -.34, -.26, .26, .42) for sy in (-1, 1)]
    elif k == 'boxcar': o += [(*bx((0, 0, 2.55), (L * .97, W, 3.3)), 'rust'), (*bx((0, 0, .85), (L * .98, .6, .3)), 'dark')] + [(*bx((x, s * W / 2, 2.55), (.10, .10, 3.3)), 'rust') for x in np.linspace(-.46, .46, 14) * L for s in (-1, 1)] + [(*wheel(sx * L * .36 + d, sy * .75, .46, .14), 'steelg') for sx in (-1, 1) for d in (-.9, .9) for sy in (-1, 1)]
    elif k == 'bale': V, F = rings([(-W * .5, 0), (-W * .5, H * .47), (-W * .47, H * .5), (W * .47, H * .5), (W * .5, H * .47), (W * .5, 0)], 32); o.append((V + [0, 0, H / 2], F, 'hay'))
    elif k == 'pump': o += [(*bx((0, 0, H * .5), (L * .9, W, H)), 'paintw'), (*bx((0, -W * .5, H * .72), (L * .6, .03, .3)), 'glass'), (*bx((0, 0, H * .95), (L, W * 1.05, .2)), 'red')]
    elif k == 'column':
        V, F = capsule(H - W * .5, W * .5, .5); o.append((np.c_[V[:, 1], V[:, 2], V[:, 0]] + [0, 0, H / 2], F, 'steelb'))
        for q in np.linspace(.15, .92, 7): V, F = rings([(-.06, W * .5), (-.06, W * .5 + 1.), (.06, W * .5 + 1.), (.06, W * .5)], 32); o.append((np.c_[V[:, 1], V[:, 2], V[:, 0]] + [0, 0, H * q], F, 'steelg'))
    else: V, F = capsule(.01, W * .5, 1.); o.append((V + [0, 0, H / 2 + .4], F, 'tankw')); o += [(*bx((math.cos(a) * W * .46, math.sin(a) * W * .46, H * .22), (.5, .5, H * .5)), 'steelg') for a in np.linspace(0, 2 * np.pi, 9)[:-1]]
    return [(np.asarray(V) + [0, 0, z], F, m) for V, F, m in o]
PAINT = [(.42, .03, .025), (.05, .13, .32), (.55, .56, .57), (.035, .037, .04), (.60, .36, .05), (.05, .22, .12), (.70, .70, .68), (.24, .05, .07)]
def mats():
    g = CV.glassy(); return dict(glass=mat('cglass', (.02, .03, .035), .05, spec=.9)[0], tyre=mat('tyre', (.02, .02, .021), .85)[0], lamp=mat('lamp', (.8, .8, .75), .15)[0], red=mat('redp', (.50, .025, .02), .35)[0], tankw=mat('tankw', (.62, .62, .60), .32, spec=.6)[0], steelb=mat('steelb', (.55, .56, .58), .28, .9)[0], steelg=mat('steelg', (.22, .23, .24), .5, .6)[0], dark=mat('dark', (.03, .03, .032), .7)[0], cab=mat('cab', (.45, .04, .03), .25, spec=.6, coat=.6)[0], rust=mat('rustp', (.26, .085, .045), .7)[0], hay=CV.grainy('hay', (.52, .37, .13), w=.05), paintw=mat('paintw', (.7, .7, .69), .4)[0])
class Props:
    def __init__(S, G, root):
        S.pid = G['pid'].astype(int); S.P = G['props']; M = mats(); S.O = []; paints = [mat(f'pt{i}', c, .22, spec=.6, coat=.8)[0] for i, c in enumerate(PAINT)]; S.char = mat('char', (.022, .018, .016), .9)[0]; C = {}
        for j, p in enumerate(S.P):
            key = (*p[:4], j % 8 if K[int(p[0])] == 'car' else 0)
            if key not in C:
                V, F, I, ms, o = [], [], [], [], 0
                for v, f, m in shape(int(p[0]), *p[1:4]): m_ = paints[j % 8] if m == 'paint' else M[m]; ms.append(m_) if m_ not in ms else 0; V.append(v); F += [[o + int(k) for k in q] for q in f]; I += [ms.index(m_)] * len(f); o += len(v)
                me = bpy.data.meshes.new('prop'); me.from_pydata(np.concatenate(V).tolist(), [], F); [me.materials.append(m) for m in ms]; me.polygons.foreach_set('material_index', np.array(I, 'i4')); me.shade_smooth() if hasattr(me, 'shade_smooth') else 0; me.set_sharp_from_angle(angle=.6); C[key] = me
            o = link(bpy.data.objects.new('prop', C[key])); o.parent = root; o.rotation_mode = 'QUATERNION'; S.O.append(o)
        S.burnt = {}
    def set(S, z, y, gone):
        for j, (i, o) in enumerate(zip(S.pid, S.O)):
            o.animation_data_clear()
            for k, a in ((1, z), (2, y)): q = a['q'][i]; o.location = a['x'][i].tolist(); o.rotation_quaternion = (q[3], q[0], q[1], q[2]); o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_quaternion', frame=k)
            if gone[j] and j not in S.burnt:      # burst: black, torn open and crushed
                me = o.data.copy(); v = np.array([a.co for a in me.vertices]); r = np.random.default_rng(j); L, W, H = S.P[j][1:4]; v[:, 2] = np.where(v[:, 2] > 0, v[:, 2] * (.35 + .5 * np.abs(np.sin(v[:, 0] * 5 / L + j))), v[:, 2]); v[:, 1] *= 1 + .35 * np.sin(v[:, 0] * 9 / L + j) * (v[:, 2] > -.1 * H); me.vertices.foreach_set('co', v.ravel().astype('f4')); me.materials.clear(); me.materials.append(S.char); o.data = me; S.burnt[j] = 1
_W = {}
def finer(T, so, i):      # twice the resolution, with small eddies folded in: each point looks up the simulation a little to the side, following a swirling displacement that scrolls upwards
    import warp as wp; D = 'cuda:0' if wp.is_cuda_available() else 'cpu'; n = tuple(2 * k for k in T.shape); o = [wp.zeros(n, dtype=wp.float32, device=D) for _ in range(2)]; wp.launch(fold, n, [wp.array(T, dtype=wp.float32, device=D), wp.array(so, dtype=wp.float32, device=D), FN.cnoise(D, seed=5), FN.cnoise(D, seed=6), FN.cnoise(D, seed=7), i * .12, *o], device=D); return o[0].numpy(), o[1].numpy()
import warp as wp
@wp.func
def tri(a: FN.A3, p: wp.vec3):
    x = wp.clamp(p[0], 0.0, float(a.shape[0]) - 1.01); y = wp.clamp(p[1], 0.0, float(a.shape[1]) - 1.01); z = wp.clamp(p[2], 0.0, float(a.shape[2]) - 1.01); i = int(x); j = int(y); k = int(z); f = x - float(i); g = y - float(j); h = z - float(k)
    return (1.0 - h) * ((1.0 - g) * (a[i, j, k] * (1.0 - f) + a[i + 1, j, k] * f) + g * (a[i, j + 1, k] * (1.0 - f) + a[i + 1, j + 1, k] * f)) + h * ((1.0 - g) * (a[i, j, k + 1] * (1.0 - f) + a[i + 1, j, k + 1] * f) + g * (a[i, j + 1, k + 1] * (1.0 - f) + a[i + 1, j + 1, k + 1] * f))
@wp.kernel
def fold(T: FN.A3, so: FN.A3, A: FN.A3, B_: FN.A3, C: FN.A3, t: wp.float32, oT: FN.A3, oS: FN.A3):
    i, j, k = wp.tid(); p = wp.vec3(float(i), float(j), float(k)) * .5; d = wp.vec3(0.0)
    for q in range(3): s = wp.pow(2.0, float(q)); c = wp.vec3(p[0], p[1], p[2] - t * 8.0) * (.42 * s); d = d + wp.vec3(FN.look(A, c), FN.look(B_, c), FN.look(C, c)) * (3.4 / s)
    oT[i, j, k] = tri(T, p + d); oS[i, j, k] = tri(so, p + d) * wp.clamp(.75 + .5 * d[0], .25, 1.4)
FSOFT, FDEN = float(os.environ.get('FSOFT', 1.)), float(os.environ.get('FDEN', 5.)); FT = float(os.environ.get('FT', .15)); FSOOT = float(os.environ.get('FSOOT', .3))
def turned(T, so, lo, h, k, fl):      # the same simulated fireball seen from another side, so a row of them is not a row of copies
    n = np.array(T.shape); c = np.asarray(lo, float)[:2] + n[:2] * h / 2; T, so = np.rot90(T, k), np.rot90(so, k); T, so = (T[::-1], so[::-1]) if fl else (T, so); m = np.array(T.shape); mid = c if k % 2 == 0 else c[::-1]; return T.copy(), so.copy(), np.array([mid[0] - m[0] * h / 2, mid[1] - m[1] * h / 2, lo[2]])
def torn_slow(T, so, hot, h, D, seed, age):      # flames thin out in tongues towards the edge, where the storm tears at them, instead of ending in a skin
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    r = np.random.default_rng(seed); n = T.shape; N = 0.
    for L, a in ((.22, .5), (.09, .3), (.04, .2)):
        m = [max(2, int(np.ceil(q * h / (L * D))) + 3) for q in n]; g = r.random(m).astype('f4'); N = N + a * zoom_to(g, n)
    d = gaussian_filter(distance_transform_edt(np.pad(hot > .02, ((0, 0), (0, 0), (1, 0))))[:, :, 1:].astype('f4'), 1.) * h / D; e = np.clip((d - .05 * FSOFT * N) / (.05 * FSOFT), 0, 1); dark = np.clip((.52 - N) / .16, 0, 1); old = min(1., age / 2.5)      # dark: cooler patches where smoke covers the flame
    return so * FSOOT * (.10 + .9 * dark * (.25 + .75 * old)) * np.clip(d / .03 + (hot <= .02) * .25, 0, 1), np.maximum(hot, .25 * (hot > .02)) * e * (.35 + 1.1 * N) * (1 - .7 * dark), 900 + np.maximum(T - 900, 260. * (hot > .02)) * (FT + .55 * N)
def zoom_to(g, n):
    from scipy.ndimage import map_coordinates
    G = np.meshgrid(*[np.linspace(.5, m - 1.5, k, dtype='f4') for m, k in zip(g.shape, n)], indexing='ij'); return map_coordinates(g, G, order=1)
@wp.kernel
def tear(T: FN.A3, so: FN.A3, hot: FN.A3, dh: FN.A3, g0: FN.A3, g1: FN.A3, g2: FN.A3, D: wp.float32, h: wp.float32, soft: wp.float32, fs: wp.float32, ft: wp.float32, old: wp.float32, oT: FN.A3, oS: FN.A3, oH: FN.A3):
    i, j, k = wp.tid(); u = wp.vec3(float(i) / float(T.shape[0] - 1), float(j) / float(T.shape[1] - 1), float(k) / float(T.shape[2] - 1)); t = T[i, j, k]; H = hot[i, j, k]; m = 0.0
    if H > 0.02: m = 1.0
    a = wp.vec3(float(g0.shape[0]) - 2.0, float(g0.shape[1]) - 2.0, float(g0.shape[2]) - 2.0); b = wp.vec3(float(g1.shape[0]) - 2.0, float(g1.shape[1]) - 2.0, float(g1.shape[2]) - 2.0); c = wp.vec3(float(g2.shape[0]) - 2.0, float(g2.shape[1]) - 2.0, float(g2.shape[2]) - 2.0); o = wp.vec3(0.5, 0.5, 0.5)
    N = 0.5 * tri(g0, wp.cw_mul(u, a) + o) + 0.3 * tri(g1, wp.cw_mul(u, b) + o) + 0.2 * tri(g2, wp.cw_mul(u, c) + o); d = wp.max(0.0, tri(dh, wp.vec3(float(i) * 0.5, float(j) * 0.5, float(k) * 0.5)) - h / D)
    e = wp.clamp((d - 0.05 * soft * N) / (0.05 * soft), 0.0, 1.0); dark = wp.clamp((0.52 - N) / 0.16, 0.0, 1.0)
    oS[i, j, k] = so[i, j, k] * fs * (0.10 + 0.9 * dark * (0.25 + 0.75 * old)) * wp.clamp(d / 0.03 + (1.0 - m) * 0.25, 0.0, 1.0); oH[i, j, k] = wp.max(H, 0.25 * m) * e * (0.35 + 1.1 * N) * (1.0 - 0.7 * dark); oT[i, j, k] = 900.0 + wp.max(t - 900.0, 260.0 * m) * (ft + 0.55 * N)
def torn(T, so, hot, h, D, seed, age):      # the same as torn_slow, on the graphics card; only the distance to the edge is worked out here, at half the resolution
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    dv = 'cuda:0' if wp.is_cuda_available() else 'cpu'; A = lambda a: wp.array(np.ascontiguousarray(a, dtype='f4'), dtype=wp.float32, device=dv); r = np.random.default_rng(seed); n = T.shape; G = [A(r.random([max(2, int(np.ceil(q * h / (L * D))) + 3) for q in n]).astype('f4')) for L in (.22, .09, .04)]
    d = gaussian_filter(distance_transform_edt(np.pad(hot[::2, ::2, ::2] > .02, ((0, 0), (0, 0), (1, 0))))[:, :, 1:].astype('f4'), .5) * 2 * h / D; O = [wp.zeros(n, dtype=wp.float32, device=dv) for _ in range(3)]
    wp.launch(tear, n, [A(T), A(so), A(hot), A(d), *G, D, h, FSOFT, FSOOT, FT, min(1., age / 2.5), *O], device=dv); return O[1].numpy(), O[2].numpy(), O[0].numpy()
class Fires:      # simulated fireballs (blender/firesim.py ball), one per burst: right size and time for its fuel, carried by the storm's wind
    def __init__(S, d, EV, root): S.d, S.EV = d, EV; S.root = root; S.n = 90; S.D0 = float(os.environ.get('D0', 11.))
    def frame(S, f, fu, sf, wind):
        for ie, e in enumerate(S.EV):
            age = (f - e[0]) / 30.
            if age < 0: continue
            D = 5.8 * min(e[4], 60000. if e[6] == 1 else 1e9) ** (1 / 3); jz = np.random.default_rng(300 + ie).uniform(0, 1, 2) if FSOFT > 0 and e[4] >= 100 else (.45, 0); D *= .75 + .55 * jz[0]; s = D / S.D0; t = age / math.sqrt(s) * 30; i = int(t)
            if i >= S.n - 1 or not os.path.exists(f'{S.d}/{i:04d}.npz'): continue
            T0_, s0_, h0, lo0 = S.load(i); small = e[4] < 100; Rk = np.random.default_rng(100 + ie); kr, fl = int(Rk.integers(4)), bool(Rk.integers(2)); big = not small and FSOFT > 0
            if big: T0_, s0_, lo0 = turned(T0_, s0_, lo0, h0, kr, fl)
            T, so = (T0_, s0_) if small else finer(T0_, s0_, i if not big else i + 13 * kr + 57 * fl); h = h0 * s / (1 if small else 2); p = np.array(e[1:4]) * [1, 1, 0]; p = p + wind(p + [0, 0, .3 * D], age) * [1, 1, .4 + 2.2 * jz[1]] + [0, 0, max(0., e[3] - 1.5 * s)]; lo = (lo0 * s + p) * sf; w = 1. if t < S.n * .7 else max(0., (S.n - 1 - t) / (S.n * .3)); q = sf * s
            k = (T > 900) | (so > so.max() * 3e-3); ax = [np.flatnonzero(k.any(tuple(j for j in range(3) if j != d))) for d in range(3)]
            if not all(len(j) for j in ax): continue
            c = [slice(max(0, j[0] - 1), j[-1] + 2) for j in ax]; T, so = T[tuple(c)], so[tuple(c)]; lo = lo + np.array([j.start for j in c]) * h * sf; hot = np.clip((T - 900) / 900, 0, 1); so, hot, T = torn(T, so, hot, h, D, ie, age) if big else (so, hot, T); z = np.zeros((2, 2, 2), 'f4'); z[0, 0, 0] = 1e-7      # (cropped; the grids it has no use for exist but are empty)
            fu.fog.put(dict(fire=hot * (FDEN if big else 4.) / q * w, temperature=np.where(hot > 0, np.clip(T, 1050, 2300), 0), soot=so * 9. / q * w, cloud=z, dust=z), 'all', h * sf, lo)
    def load(S, i):
        C = S.__dict__.setdefault('C', {})
        if i not in C: a = np.load(f'{S.d}/{i:04d}.npz'); C[i] = (a['T'].astype('f4'), a['so'].astype('f4'), float(a['h']), a['lo'])
        return C[i]
class Scene:
    def __init__(S, root, name):
        S.d = f'{root}/{name}'; S.G = dict(np.load(S.d + '/geo.npz')); S.name = name; F0, F1, R0, R1, S.sp, S.x0, S.y0, S.n, S.fps = [float(q) for q in S.G['storm']]; S.F, S.R = (F0, F1), (R0, R1); S.sf = min(1., 60. / R1); S.root = link(bpy.data.objects.new('root', None)); before = set(bpy.data.objects); S.K = PLACE[name](); bpy.context.scene.view_settings.exposure = float(os.environ.get('EXPO', 0. if name in ('farm',) else .55)); M = CV.palette((.36, .055, .035) if name == 'farm' else (.55, .56, .55), (.20, .20, .21)); M['steel'] = mat('stl', (.36, .37, .38) if name != 'refinery' else (.60, .60, .57), .42, .55)[0]; M['sheet'] = mat('sht', (.52, .54, .55), .38, .6)[0]; M.update(S.K.get('mats', {})); S.parts = CV.Parts(S.G, M, skip=set(S.G['pid'].astype(int).tolist())); S.props = Props(S.G, S.root)
        for o in set(bpy.data.objects) - before: o.parent = o.parent or S.root
        S.root.scale = (S.sf,) * 3; ev = f'{S.d}/events.npy'; S.EV = np.load(ev) if os.path.exists(ev) else []; S.fu = FN.Funnel(WV, S.K.get('dust', (.30, .22, .15))); S.lamp = None; S.roof = os.environ.get('ROOF', '1') == '1'; S.fires = Fires(os.environ.get('BALL', f'{root}/ball'), S.EV, S.root); S.dm = mat('bits', (.10, .075, .05), .9)[0]; S.bits = None
    def fire(S, f): return S.K['fire'](f)
    def frame(S, f, vn=200):
        z = {k: v for k, v in np.load(f'{S.d}/{f:04d}.npz').items()}; p = f'{S.d}/{f + 1:04d}.npz'; y = np.load(p) if os.path.exists(p) else z; S.parts.set(z['x'], z['q'], y['x'], y['q']); S.props.set(z, y, z['gone']); S.city(z, f); cx, cy, R, F, ph = z['c']; S.fu.fog.clear(); drop(S.bits); d, v = z['d'], z['dv'].astype('f4'); k = (d[:, 2] > .12); n = len(d); e_ = getattr(S, 'eye', None)
        if S.name in ('downtown', 'metro'):      # the storm fills up as it eats the city; nothing right in front of the lens
            k &= np.random.default_rng(4).random(n) < np.interp(f, [0, 60, 260], [.04, .12, .75] if S.name == 'downtown' else [.25, .5, 1.])
            if e_ is not None: k &= np.linalg.norm(d - e_, axis=1) > (230. if S.name == 'downtown' else 1100.)
        r = np.random.default_rng(3).lognormal(0, .6, n) * (.045 * (R / 45.) ** .55); S.bits = points('bits', d[k], r[k], S.dm, v[k]) if S.name not in ('downtown', 'metro') else S.chunks(d, k, f); S.bits.parent = S.root
        fi = S.fire(f); lv = np.array([1, 3, 3.5, 5, 7, 9, 12.]); base = np.interp(F, lv, [500, 650, 750, 1500, 2300, 3000, 4000.]) if fi > .05 else np.interp(F, lv, [480, 520, 560, 700, 800, 900, 1000.]); low = np.interp(F, lv, [0, 0, 0, 0, .3, .6, 1.1])
        S.fu.put(F, R, f / S.fps + 40, fi, base, at=(cx * S.sf, cy * S.sf, 0), n=vn, scale=S.sf, flare=float(low), fine=float(np.interp(F, lv, [1, 1, 1, 1.1, 1.3, 1.8, 3.])), top=min(max(base, 6. * R), 7. * R if R < 260 else 1e9), half=None, roof=(max(base, 6. * R) * .97 if S.roof and (R > 260 or base < 7. * R) else 0.))
        if S.pow is not None: q, h, lo = S.pow; S.fu.fog.put(dict(density=q * float(os.environ.get('POW', .55)) / (R * S.sf)), 'dust', h * S.sf, lo * S.sf)
        if fi > .05:      # light thrown on the ground by the near side of the burning column, as bright per square metre as the flames in the picture
            if S.lamp is None: l = bpy.data.lights.new('glow', 'POINT'); l.color = (1., .42, .12); l.use_shadow = True; S.lamp = link(bpy.data.objects.new('glow', l)); S.lamp.visible_camera = False
            q = .55 * R * S.sf; S.lamp.location = (cx * S.sf + .4 * R * S.sf, (cy - 2.1 * R) * S.sf, 1.1 * R * S.sf); S.lamp.data.shadow_soft_size = q; S.lamp.data.energy = float(os.environ.get('GLOW', 3.)) * min(1., fi * 1.4) * 4 * math.pi ** 2 * q * q * 2.
        V = FN.fuj(F) / FN.TOP
        def wind(p, age):      # where a fireball started at p has been carried after 'age' seconds: round with the spin at its radius
            c = np.array([cx - S.sp * age, cy]); q = p[:2] - c; r = np.hypot(*q); x = r / R; w = 2 * V / (1 + x * x) / R * min(1., age / 1.2) * .55 * age; rot = np.array([[math.cos(w), -math.sin(w)], [math.sin(w), math.cos(w)]]) @ q; return np.array([*(rot + [cx, cy] - p[:2]), V * .25 / (1 + x * x) * age])
        S.fires.frame(f, S.fu, S.sf, wind); S.k = dict(cx=cx, cy=cy, R=R, F=F, fire=fi, base=base); return S.k
    def chunks(S, d, k, f):      # pieces of buildings carried round by the storm: broken slabs, turning; three in ten burn
        n = len(d); r = np.random.default_rng(3); L = r.lognormal(math.log(2.6 if S.name == 'downtown' else 7.5), .55, (n, 1)) * np.array([1., .8, .35]) * r.uniform(.6, 1.4, (n, 3)); ax = r.normal(0, 1, (n, 3)); ax /= np.linalg.norm(ax, axis=1, keepdims=True); w = r.uniform(.5, 3., n) / S.fps * f + r.uniform(0, 6.28, n); burn = r.random(n) < .3
        C = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float); P = C[None] * (L[k][:, None] * r.uniform(.6, 1.15, (n, 8, 1))[k]); a, c, s_ = ax[k][:, None], np.cos(w[k])[:, None, None], np.sin(w[k])[:, None, None]; P = P * c + np.cross(a, P) * s_ + a * (a * P).sum(-1, keepdims=True) * (1 - c) + d[k][:, None]
        Q = np.array([[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]); m = int(k.sum()); F = (Q[None] + 8 * np.arange(m)[:, None, None]).reshape(-1, 4)
        if not hasattr(S, 'hot'): S.hot, t, b = mat('hotbit', (.05, .03, .02), .9); ns = nd(t, 'ShaderNodeTexNoise', i_Scale=(.35 if S.name == 'downtown' else .12) / S.sf, i_Detail=4.); mr = nd(t, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .4; mr.inputs['From Max'].default_value = .65; mr.inputs['To Max'].default_value = 1.7; t.links.new(ns.outputs[0], mr.inputs[0]); t.links.new(mr.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1., .17, .015, 1); gc = nd(t, 'ShaderNodeNewGeometry'); t.links.new(gc.outputs['Position'], ns.inputs['Vector'])
        o = mesh('bits', P.reshape(-1, 3), F, S.dm); o.data.materials.append(S.hot); o.data.polygons.foreach_set('material_index', np.repeat(burn[k], 6).astype('i4')); return o
    def city(S, z, f):      # which pieces have been torn off, and the powder and rubble hanging in the air around them
        S.pow = None
        if S.name not in ('downtown', 'metro'): return
        m = np.linalg.norm(z['x'] - S.G['X'], axis=1) > 6.; r = np.random.default_rng(9).random(len(m)); attr(S.parts.o, 'hit', np.where(m, np.where(r < .2, 2., 1.), 0.)[S.parts.own].astype('f4'))
        cx, cy, R = z['c'][:3]; h = R / 26; n = np.array([170, 170, 70]); lo = np.array([cx, cy, 0]) - np.array([85, 85, 0]) * h; V = S.G['M'] / S.G['M'].mean(); g = lambda p, w: np.histogramdd(p, bins=n, range=[(a, a + k * h) for a, k in zip(lo, n)], weights=w)[0].astype('f4')
        a = g(z['x'][m], V[m]) if m.any() else np.zeros(n, 'f4'); b = g(z['d'], None); k = z['d'][:, 2] > 1.; b = g(z['d'][k], None); a = a / max(1., len(V)) * 26000.; b = b / len(z['d']) * 26000.; q = gaussian_filter(a, 1.5) * 1.2 + gaussian_filter(b, 1.8) * .8; e = np.minimum(1, np.minimum(np.arange(170), 169 - np.arange(170)) / 14.); S.pow = (q * e[:, None, None] * e[None, :, None], h, lo)
    def cam(S, eye, tgt, fov): return dict(eye=tuple(S.sf * c for c in eye), tgt=tuple(S.sf * c for c in tgt), fov=fov)
PLACE = {}
def place(f): PLACE[f.__name__] = f; return f
def land(col=(.10, .085, .03), far=60000.): return flat('land', solid2('landm', col, 9.), -far, -far, far, far, -.03)
def dusk(el, rot, s, turb=3.): sky(el, rot, s, turb=turb)
@place
def farm():
    dusk(12, 236, .13); land((.135, .105, .035)); flat('yardg', solid2('dirtm', (.17, .125, .075), 4.), -30, -19, 24, 16, .0); flat('road', solid2('road', (.07, .07, .072), .8), -4000, -33, 4000, -26, .01); r = np.random.default_rng(1); return dict(fire=lambda f: 0.)
@place
def gas():
    dusk(9, 150, .10, 4.); land((.085, .075, .035)); flat('fore', solid2('conc', (.27, .265, .25), 1.2), -26, -15, 26, 24, .0); flat('road', solid2('road', (.06, .06, .062), .8), -4000, -29, 4000, -18, .01); boxes('dash', [(x, -23.5, .02) for x in np.arange(-300, 300, 8.)], [(3., .15, .01)] * 75, mat('ln', (.72, .72, .68), .7)[0]); return dict(fire=lambda f: float(np.clip((f - 74) / 70., 0, 1) ** .6 * .62))
@place
def rail():
    dusk(1.2, -40, .20, 5.); land((.075, .068, .05)); flat('ballast', solid2('ball', (.17, .16, .15), .5), -500, -18, 500, 18, .0); st = mat('railm', (.30, .27, .25), .3, .9)[0]; boxes('rails', [(0, j * 6. + s * .75, .13) for j in range(-2, 3) for s in (-1, 1)], [(1000, .07, .15)] * 10, st); boxes('ties', [(x, j * 6., .04) for j in range(-2, 3) for x in np.arange(-150, 150, .65)], [(.24, 2.6, .12)] * (5 * len(np.arange(-150, 150, .65))), mat('tie', (.09, .065, .045), .9)[0]); return dict(fire=lambda f: float(.62 + .12 * min(1., f / 270)))
@place
def refinery():
    dusk(-1., 60, .5, 3.); land((.06, .055, .045)); flat('pad', solid2('padm', (.13, .125, .115), 6.), -130, -60, 130, 150, .0); return dict(fire=lambda f: float(.74 + .2 * min(1., f / 200)))
def wins(name, c, lit=.10, glass=(.03, .045, .06), w=3.2, h=3.6, em=.8, panel=False):      # tower skin: rows of windows, some of them lit, that stick to each piece
    m, t, b = mat(name, c, .5, spec=.5); at = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(at.outputs['Vector'], sp.inputs[0]); ad = nd(t, 'ShaderNodeMath', operation='ADD'); t.links.new(sp.outputs[0], ad.inputs[0]); t.links.new(sp.outputs[1], ad.inputs[1]); cb = nd(t, 'ShaderNodeCombineXYZ'); t.links.new(sp.outputs[0] if panel else ad.outputs[0], cb.inputs[0]); t.links.new(sp.outputs[1 if panel else 2], cb.inputs[1])      # panel: a wall lying in its own x-y plane
    k = nd(t, 'ShaderNodeTexBrick', i_Scale=1., i_Brick_Width=w, i_Row_Height=h, i_Mortar_Size=.42, i_Mortar_Smooth=.05, i_Bias=0., offset=0.); k.inputs['Color1'].default_value = (0, 0, 0, 1); k.inputs['Color2'].default_value = (1, 1, 1, 1); k.inputs['Mortar'].default_value = (0, 0, 0, 1); t.links.new(cb.outputs[0], k.inputs['Vector']); x = nd(t, 'ShaderNodeMix', data_type='RGBA'); x.inputs[6].default_value = (*glass, 1); x.inputs[7].default_value = (*c, 1); t.links.new(k.outputs[1], x.inputs[0]); t.links.new(x.outputs[2], b.inputs['Base Color'])
    g = nd(t, 'ShaderNodeMath', operation='GREATER_THAN'); g.inputs[1].default_value = 1 - lit; t.links.new(k.outputs[0], g.inputs[0]); ht = nd(t, 'ShaderNodeAttribute', attribute_name='hit'); on = nd(t, 'ShaderNodeMath', operation='LESS_THAN'); on.inputs[1].default_value = .5; t.links.new(ht.outputs['Fac'], on.inputs[0]); e = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); e.inputs[1].default_value = em; t.links.new(g.outputs[0], e.inputs[0]); e2 = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); t.links.new(e.outputs[0], e2.inputs[0]); t.links.new(on.outputs[0], e2.inputs[1])
    # hit: the power is out, and one piece in five burns, in patches ('hit' = 2)
    bn = nd(t, 'ShaderNodeMath', operation='GREATER_THAN'); bn.inputs[1].default_value = 1.5; t.links.new(ht.outputs['Fac'], bn.inputs[0]); ns = nd(t, 'ShaderNodeTexNoise', i_Scale=.16 if w > 5 else .3, i_Detail=5.); t.links.new(at.outputs['Vector'], ns.inputs['Vector']); mr = nd(t, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .47; mr.inputs['From Max'].default_value = .72; mr.inputs['To Max'].default_value = 2.6; t.links.new(ns.outputs[0], mr.inputs[0]); bm = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(mr.outputs[0], bm.inputs[0]); t.links.new(bn.outputs[0], bm.inputs[1]); t.links.new(e2.outputs[0], bm.inputs[2]); cx_ = nd(t, 'ShaderNodeMix', data_type='RGBA'); cx_.inputs[6].default_value = (1., .72, .38, 1); cx_.inputs[7].default_value = (1., .22, .03, 1); t.links.new(bn.outputs[0], cx_.inputs[0]); t.links.new(cx_.outputs[2], b.inputs['Emission Color']); t.links.new(bm.outputs[0], b.inputs['Emission Strength']); return m
@place
def suburb():
    dusk(2.5, 25, .16, 4.); land((.10, .12, .045)); [flat(f'rd{j}', solid2('road', (.06, .06, .062), .8), -3000, y - 4, 3000, y + 4, .01) for j, y in enumerate((-40., 24., 88.))]; return dict(fire=lambda f: float(.6 + .15 * min(1., f / 270)), mats=dict(board=mat('siding', (.55, .55, .50), .7)[0], white=mat('sid2', (.32, .42, .48), .7)[0], roof=mat('shing', (.10, .075, .07), .9)[0]))
def night(): dusk(-1.5, 236, .4)
@place
def downtown(): night(); flat('land', solid2('asph', (.17, .165, .16), 60.), -60000, -60000, 60000, 60000, -.05); return dict(fire=lambda f: .97, mats=dict(slab=wins('w1', (.20, .19, .18)), steel=wins('w2', (.10, .11, .12), .14), brick=wins('w3', (.24, .13, .09), .08)))
def carpet():      # the rest of the city out to the horizon, not reached yet
    r = np.random.default_rng(8); a = r.uniform(0, 2 * np.pi, 26000); d = 4650 + 13000 * r.random(26000) ** 1.4; x, y = np.round(d * np.cos(a) / 150) * 150 + r.choice([-38, 38], 26000), np.round(d * np.sin(a) / 150) * 150 + r.choice([-38, 38], 26000); k = np.hypot(x, y) > 4600; x, y = x[k], y[k]; h = r.lognormal(2.6, .5, len(x)); o = boxes('carpet', np.c_[x, y, h / 2], np.c_[r.uniform(35, 65, (len(x), 2)), h], wins('wc', (.17, .16, .15), .09, w=6, h=6, em=1.)); V = np.zeros(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', V); attr(o, 'rest', V.reshape(-1, 3), 'FLOAT_VECTOR')
@place
def metro(): night(); flat('land', solid2('asph', (.16, .155, .15), 200.), -200000, -200000, 200000, 200000, -.5); carpet(); return dict(fire=lambda f: 1., mats=dict(slab=wins('w1', (.20, .19, .18), .09, w=6, h=6, em=1.), steel=wins('w2', (.10, .11, .12), .12, w=6, h=6, em=1.), brick=wins('w3', (.24, .13, .09), .07, w=6, h=6, em=1.)))
if __name__ == '__main__':
    root, name, out, fr, pct, spp = sys.argv[1:7]; os.makedirs(out, exist_ok=True); sc, co = start(pct, spp); sc.cycles.volume_biased = True; t0 = time.time(); S = Scene(root, name); print('built', round(time.time() - t0, 1), flush=True); v = lambda s: tuple(float(a) for a in s.split('/')); cam = [(v(a), v(b), float(c)) for a, b, c in [s.split(':') for s in sys.argv[7:]]]
    for f in [int(x) for x in fr.split(',')]:
        t0 = time.time(); k = S.frame(f, int(os.environ.get('VN', 200))); t1 = time.time()
        for j, c in enumerate(cam): e = S.cam(*c); aim(co, e, 1); aim(co, e, 2); sc.frame_set(1); sc.render.filepath = f'{out}/{name}_{j}_{f:03d}.jpg'; bpy.ops.render.render(write_still=True)
        print('FRAME', name, f, 'set', round(t1 - t0, 1), 'draw', round(time.time() - t1, 1), {a: round(float(b), 2) for a, b in k.items()}, flush=True)
