# Blender sets for the runaway train.  Same axes as the simulations: x along the track (the train runs towards +x), z up, rail top at about z = .2
import sys, os, math, time; R_ = '/home/user/what-if-shorts/'; os.chdir(R_); sys.path[:0] = [R_ + 'long/train', R_ + 'blender', R_ + 'long/any-height', R_ + 'long/no-friction']
import numpy as np, bpy; from bkit import *; import jsets as J, softkit as K, inspect; from mathutils import Matrix, Vector; from scipy.spatial import cKDTree
FPS = 30; WB = 'out/tn/x'; W = lambda k, P: P; Wv = lambda k, V: V; SIM = {}
_s = open('blender/balloon.py').read(); exec(_s[_s.index('def attn('):_s.index('# ---- materials')]); exec(_s[_s.index('class Shell:'):_s.index('# ---- sets')])
M_ = J.M_; mth = J.mth; mixc = J.mixc
class Run:      # a simulation, interpolated in time
    def __init__(S, k): S.X = np.load(f'{WB}/{k}.npy', mmap_mode='r'); Z = np.load(f'{WB}/{k}_i.npz', allow_pickle=True); S.TR = Z['TR'].astype(float); S.fps = float(Z['fps']); S.meta = Z['meta'].item(); S.Z = Z; S.T = (len(S.X) - 1) / S.fps
    def x(S, t, i=slice(None)): q = min(max(t * S.fps, 0), len(S.X) - 1.001); a = int(q); return S.X[a][i] * (1 - q + a) + S.X[a + 1][i] * (q - a)
    def fr(S, t):
        q = t * S.fps
        if q < 0: return S.TR[0, 0] + S.TR[0, 1] * t
        if q > len(S.TR) - 1.001: return S.TR[-1, 0] + S.TR[-1, 1] * (t - (len(S.TR) - 1) / S.fps)
        a = int(q); return S.TR[a, 0] * (1 - q + a) + S.TR[a + 1, 0] * (q - a)
RUN = {}
def sim(k): return RUN.setdefault(k, None) or RUN.__setitem__(k, Run(k)) or RUN[k]
def merge(obs, name):      # many parts -> one object
    bpy.context.view_layer.update(); L = []
    for o in obs:
        q = J.solid(o); q.data.transform(q.matrix_basis); q.matrix_basis = Matrix.Identity(4); L.append(q)
    with bpy.context.temp_override(active_object=L[0], selected_objects=L, selected_editable_objects=L, object=L[0]): bpy.ops.object.join()
    L[0].name = name; return L[0]
def co_(o): v = np.empty(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); return v.reshape(-1, 3).astype(float)
def cyl(p, q, r, m, n=20, name='cy'): p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); o = lathe(name, [(0, 0), (r, 0), (r, L), (0, L)], m, n); bev(o, min(.03, r * .2), 2); o.data.transform(Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); o.data.transform(Matrix.Translation(p)); return o
def poly(name, prof, y0, y1, m, b=.04):      # side outline (x, z) pulled out across the track
    n = len(prof); v = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]; me = bpy.data.meshes.new(name); me.from_pydata(v, [], [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)]); me.materials.append(m); o = link(bpy.data.objects.new(name, me)); import bmesh; q = bmesh.new(); q.from_mesh(me); bmesh.ops.recalc_face_normals(q, faces=q.faces); q.to_mesh(me); q.free(); b and bev(o, b, 3); return o
def bogie(x, dk, st, ax=3, sp=1.7):
    L = [J.bx('bf', (x, s * 1.0, .62), (sp * (ax - 1) + 1.3, .16, .34), dk, .05) for s in (-1, 1)]
    for i in range(ax):
        q = x + (i - (ax - 1) / 2) * sp
        for s in (-1, 1): L.append(cyl((q, s * .66, .55), (q, s * .80, .55), .46, st, 28)); L.append(J.bx('jb', (q, s * 1.02, .55), (.34, .26, .34), dk, .04))
        L.append(cyl((q, -.7, .55), (q, .7, .55), .09, dk, 10))
    return L
def loco(col, col2, name):      # 19 m freight engine, front at x = 0; the outline matches the collision shape in core.nose()
    P = M_('lp' + name, col, .28, coat=.8); Q = M_('lq' + name, col2, .3, coat=.8); dk = M_('undr', (.035, .035, .038), .6); st = M_('whl', (.30, .29, .28), .35, metal=1.); gl = M_('cabgl', (.012, .02, .028), .05, spec=1.); hl = M_('hlamp', (1., .93, .75), .1, emit=9.); L = []
    L.append(poly('nose', [(-.02, .75), (-.02, 1.9), (-.12, 2.5), (-1.3, 2.62), (-1.3, .75)], -1.42, 1.42, P, .10)); L.append(poly('plow', [(.0, .30), (.0, .80), (-.6, .80), (-.35, .30)], -1.50, 1.50, Q, .03)); L.append(J.bx('stripe', (-.66, 0, 1.62), (1.40, 2.90, .34), Q, .06))
    L.append(poly('cab', [(-1.28, 1.2), (-1.28, 2.66), (-1.75, 4.45), (-2.1, 4.72), (-4.6, 4.72), (-4.8, 4.5), (-4.8, 1.2)], -1.58, 1.58, P, .07))
    a = math.atan2(1.79, -.47)
    for y in (-.76, .76): o = J.bx('ws', (0, 0, 0), (.04, 1.26, 1.05), gl, .02); o.data.transform(Matrix.Translation((-1.545, y, 3.62)) @ Matrix.Rotation(-math.atan2(.47, 1.79), 4, 'Y')); L.append(o)
    for s in (-1, 1): L += [J.bx('sw', (-2.75, s * 1.585, 3.55), (1.0, .04, .85), gl, .02), J.bx('sw', (-4.0, s * 1.585, 3.55), (.85, .04, .85), gl, .02), J.bx('dr', (-4.0, s * 1.59, 2.0), (.8, .03, 1.7), Q, .02)]
    L += [cyl((-.05, y, 2.18), (.04, y, 2.18), .13, hl, 20) for y in (-.62, -.32, .32, .62)] + [cyl((-1.9, y, 4.55), (-1.60, y, 4.50), .11, hl, 16) for y in (-.16, .16)]
    L.append(poly('hood', [(-4.8, 1.55), (-4.8, 4.35), (-18.2, 4.35), (-18.5, 4.0), (-18.5, 1.55)], -1.02, 1.02, P, .10)); L.append(J.bx('deck', (-9.6, 0, 1.36), (18.4, 3.06, .30), dk, .04)); L.append(J.bx('hs', (-11.6, 0, 1.95), (13.6, 2.10, .34), Q, .03)); L.append(J.bx('rad', (-16.4, 0, 4.42), (3.6, 2.7, .55), P, .08))
    L += [J.bx('grl', (x, s * 1.03, 3.35), (w, .05, 1.2), dk, .02) for s in (-1, 1) for x, w in ((-6.6, 2.2), (-9.4, 1.6), (-16.4, 3.0))] + [J.bx('dl', (x, s * 1.03, 2.95), (.04, .04, 1.7), dk) for s in (-1, 1) for x in (-10.6, -11.5, -12.4, -13.3, -14.2)]
    for x in (-15.6, -16.9): L.append(cyl((x, 0, 4.66), (x, 0, 4.78), .55, dk, 28))
    L.append(cyl((-11.2, 0, 4.3), (-11.2, 0, 4.62), .30, dk, 20)); L.append(J.bx('tank', (-9.6, 0, .82), (5.2, 2.6, .82), dk, .18)); rl = M_('rail_y', (.85, .82, .75), .4)
    for s in (-1, 1): L += [cyl((-4.9, s * 1.48, 2.45), (-18.6, s * 1.48, 2.45), .022, rl, 8)] + [cyl((x, s * 1.48, 1.5), (x, s * 1.48, 2.45), .022, rl, 8) for x in np.arange(-5.2, -18.7, -1.9)]
    L += bogie(-3.6, dk, st) + bogie(-15.4, dk, st); L.append(J.bx('cp', (.05, 0, .95), (.5, .3, .28), dk, .05)); return merge(L, name)
def wagon(kind, col, name):      # 13.6 m, front end at x = 0
    P = M_('wp' + name, col, .5, coat=.15); dk = M_('undr', None); st = M_('whl', None); L = []
    if kind == 0:      # hopper full of coal
        L.append(poly('hop', [(-.1, 1.5), (-.1, 4.0), (-13.5, 4.0), (-13.5, 1.5), (-11.4, 1.0), (-2.2, 1.0)], -1.48, 1.48, P, .04)); L += [J.bx('rb', (x, s * 1.52, 2.7), (.14, .12, 2.6), P, .02) for s in (-1, 1) for x in np.arange(-.9, -13.4, -1.31)]; L += [J.bx('tr', (-6.8, s * 1.50, 4.02), (13.5, .16, .16), P, .03) for s in (-1, 1)]
        g = np.random.default_rng(3); X, Y = np.meshgrid(np.linspace(-13.3, -.3, 60), np.linspace(-1.42, 1.42, 16), indexing='ij'); Z = 3.95 + .45 * (1 - (Y / 1.45) ** 2) * (.8 + .2 * np.sin(X * 2.1)) + g.normal(0, .035, X.shape); I = np.arange(X.size).reshape(X.shape); L.append(mesh('coal', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4), M_('coal', (.018, .018, .02), .45), False))
    elif kind == 1:      # tank
        o = lathe('tk', [(0, 0), (.6, .02), (1.1, .16), (1.38, .5), (1.42, .9), (1.42, 12.3), (1.38, 12.7), (1.1, 13.04), (.6, 13.18), (0, 13.2)], P, 48); o.data.transform(Matrix.Translation((-.2, 0, 2.72)) @ Matrix.Rotation(-math.pi / 2, 4, 'Y')); L.append(o); L += [J.bx('sill', (-6.8, 0, 1.2), (13.4, 1.2, .3), dk, .03), cyl((-6.8, 0, 4.0), (-6.8, 0, 4.45), .45, P, 24), J.bx('wlk', (-6.8, 0, 4.25), (3.4, 1.2, .06), dk)] + [J.bx('sad', (x, 0, 1.7), (.5, 2.5, .9), dk, .05) for x in (-2, -11.6)] + [J.bx('bnd', (-6.8, s * 1.40, 2.72), (6.4, .06, .5), M_('wht', (.85, .85, .82), .5), .01) for s in (-1, 1)]
    elif kind == 2:      # boxcar
        L.append(J.bx('bxc', (-6.8, 0, 2.75), (13.4, 2.95, 3.0), P, .06)); L += [J.bx('rb', (x, s * 1.49, 2.75), (.09, .07, 2.8), P, .015) for s in (-1, 1) for x in np.arange(-.6, -13.2, -.62) if abs(x + 6.8) > 1.5]; L += [J.bx('dor', (-6.8, s * 1.51, 2.7), (2.7, .08, 2.7), M_('wpd' + name, tuple(.7 * c for c in col), .5), .02) for s in (-1, 1)]; L.append(J.bx('rf', (-6.8, 0, 4.30), (13.5, 2.8, .14), M_('rfs', (.45, .46, .47), .45, metal=.6), .05))
    else:      # containers
        L.append(J.bx('flt', (-6.8, 0, 1.25), (13.5, 2.7, .28), dk, .03)); cs = [col, (.55, .57, .60)]
        for i, x in enumerate((-3.45, -10.15)): c = M_(f'ct{name}{i}', cs[i], .45); L.append(J.bx('cn', (x, 0, 2.75), (6.5, 2.6, 2.7), c, .03)); L += [J.bx('cr', (x + q, s * 1.31, 2.75), (.12, .05, 2.45), c, .01) for s in (-1, 1) for q in np.arange(-2.9, 3., .29)]
    L += bogie(-2.1, dk, st, 2, 1.75) + bogie(-11.5, dk, st, 2, 1.75); L += [J.bx('cp', (x, 0, .95), (.9, .22, .22), dk, .04) for x in (.1, -13.7)]; return merge(L, name)
CARS = [(0, (.16, .17, .19)), (1, (.03, .03, .035)), (2, (.40, .10, .05)), (3, (.02, .16, .40)), (0, (.33, .13, .06)), (2, (.50, .33, .06)), (1, (.62, .62, .60)), (3, (.45, .06, .04))]; NC = 100
OFF = [i * 20.1 for i in range(4)] + [80.4 + (i - 4) * 14.7 for i in range(4, NC)]      # distance of each vehicle's front behind the very front
class Train:
    def __init__(S, col=(.70, .035, .015), col2=(.86, .80, .62), n=NC, name='A'):
        S.base = [loco(col, col2, 'loco' + name)] + [wagon(k, c, f'w{name}{i}') for i, (k, c) in enumerate(CARS)]; g = np.random.default_rng(4); S.o = []; S.kind = [0 if i < 4 else 1 + int(g.integers(len(CARS))) for i in range(n)]
        for i in range(n): o = link(bpy.data.objects.new(f'v{i}', S.base[S.kind[i]].data)); o.rotation_mode = 'XYZ'; S.o.append(o)
        for b in S.base: b.hide_render = True
    def put(S, keys, path=None, flip=False):      # keys = [(scene frame, front x)]
        for i, o in enumerate(S.o):
            for fr, x in keys:
                if path: (xa, za), (xb, zb) = path(x - OFF[i]), path(x - OFF[i] - 13.6); o.location = (xa, 0, za); o.rotation_euler = (0, -math.atan2(za - zb, xa - xb), 0); o.keyframe_insert('rotation_euler', frame=fr)
                else: o.location = (x - OFF[i], 0, 0); o.rotation_euler = (0, 0, 0)
                o.keyframe_insert('location', frame=fr)
    def show(S, on, n=NC): [setattr(o, 'hide_render', not (on and i < n)) for i, o in enumerate(S.o)]
def tracks(x0=-1700, x1=1700, path=None, gap=None, bed=((.17, .155, .14), (.36, .33, .30))):
    st = M_('railst', (.42, .40, .38), .22, metal=1.); m, t, b = mat('ballast', rough=.95); vo = nd(t, 'ShaderNodeTexVoronoi', i_Scale=9.); t.links.new(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], vo.inputs['Vector']); c = mixc(t, mth(t, 'MULTIPLY', noise(t, .7, 4.), .8), ramp(t, vo.outputs['Color'], [(.15, bed[0]), (.85, bed[1])]), (.30, .24, .19)); t.links.new(c, b.inputs['Base Color']); bump(t, b, vo.outputs['Distance'], .9, .06)
    f = path or (lambda s: (s, 0.)); q = np.arange(x0, x1 + 1, 20.) if path else np.array([x0, x1], float); P = np.array([f(s) for s in q]); sec = [(-2.5, -.45), (-1.75, -.02), (1.75, -.02), (2.5, -.45)]; V = np.array([[(x, y, z + dz) for y, dz in sec] for x, z in P]).reshape(-1, 3); I = np.arange(len(V)).reshape(-1, 4); mesh('bed', V, np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)[:, ::-1], m)
    for s_ in (-1, 1): sc_ = [(-.035, .05), (-.035, .22), (.035, .22), (.035, .05)]; V = np.array([[(x, s_ * .75 + y, z + dz) for y, dz in sc_] for x, z in P]).reshape(-1, 3); I = np.arange(len(V)).reshape(-1, 4); mesh('rail', V, np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)[:, ::-1], st)
    s = np.arange(x0, x1, .65); C = np.array([(*f(a),) for a in s]); g = np.random.default_rng(1); boxes('slp', np.stack([C[:, 0], 0 * s, C[:, 1] + .01], 1), [(.24, 2.55, .13)] * len(s), M_('sleeper', (.40, .38, .35), .9))
def instanced(name, objs, P, scl, rng):      # copies of merged objects
    c = bpy.data.collections.new(name)
    for o in objs: [u.objects.unlink(o) for u in list(o.users_collection)]; c.objects.link(o)
    i = instancer(name + 'i', c); n = len(P); pts(i, P, np.stack([0 * scl, 0 * scl, rng.uniform(0, 6.28, n)], 1), scl, rng.integers(0, len(objs), n)); return i
def forest(P, g, h=(5, 10), col=None, name='trees'):
    v0 = [merge(J.tree((0, 0, 0), 1., np.random.default_rng(k)), f'{name}t{k}') for k in range(5)]
    if col: m = M_('leaf' + name, col, .85); [o.material_slots.__getitem__([s.name for s in o.material_slots].index('tleaf')).__setattr__('material', m) for o in v0 if 'tleaf' in [s.name for s in o.material_slots]]
    P = np.asarray(P, float); return instanced(name, v0, P, g.uniform(*h, len(P)), g)
def pines(P, g, h=(7, 14), snow=0., name='pines'):
    gm, t, b = mat('pine' + name, rough=.9); n_ = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(nd(t, 'ShaderNodeNewGeometry').outputs['Normal'], n_.inputs[0]); q = mth(t, 'MULTIPLY', mth(t, 'GREATER_THAN', mth(t, 'ADD', n_.outputs[2], mth(t, 'MULTIPLY', noise(t, 3., 3.), .5)), .72), snow); t.links.new(mixc(t, q, (.025, .075, .035), (.86, .89, .93)), b.inputs['Base Color']); L = []
    for k in range(4):
        r = np.random.default_rng(k); V, F, o = [], [], 0; n = 14
        for i in range(7): z0 = .14 + i * .118; R = .20 * (1 - i / 7.6); a = np.arange(n) / n * 6.283; rr = R * (1 + .28 * np.where(np.arange(n) % 2, 1, -1) * .6 + r.normal(0, .06, n)); V.append(np.r_[np.stack([np.cos(a) * rr, np.sin(a) * rr, z0 + r.normal(0, .008, n) - .03], 1), [[0, 0, z0 + .20]]]); F += [(o + j, o + (j + 1) % n, o + n) for j in range(n)]; o += n + 1
        L.append(merge([mesh('pn', np.concatenate(V), F, gm, False), lathe('trk', [(0, 0), (.018, 0), (.012, .3), (0, .3)], M_('bark', (.12, .075, .045), .9), 8)], f'{name}p{k}'))
    P = np.asarray(P, float); return instanced(name, L, P, g.uniform(*h, len(P)), g)
def land(name, a, b_, c=None, sc=.03, size=60000, z=-.47, rough=.95):      # big ground: large soft patches plus a fine grain near the camera
    m, t, b = mat(name, rough=rough); n1, n2 = noise(t, sc, 5., .55), noise(t, sc * 45, 6., .65); q = ramp(t, n1, [(.35, a), (.62, b_)]); q = mixc(t, mth(t, 'MULTIPLY', ramp(t, n2, [(.38, (0, 0, 0)), (.62, (1, 1, 1))]), .45), q, c or tuple(1.5 * x for x in b_)); t.links.new(q, b.inputs['Base Color']); bump(t, b, n2, .35, .05); return boxes(name, [(0, 0, z - .5)], [(size, size, 1)], m), m
def ridge(name, col, r0, hmax, seed, snow=None, n=150, zb=-5, col2=None):      # mountains all round the horizon
    g = np.random.default_rng(seed); a = np.linspace(0, 2 * np.pi, n * 3, endpoint=False); prof = sum(g.uniform(.3, 1) / k ** .8 * np.sin(a * k * 3 + g.uniform(0, 6.28)) for k in range(1, 28)); prof = (prof - prof.min()) / np.ptp(prof); H = hmax * (.25 + .75 * prof); rows = 14; u = np.linspace(0, 1, rows); V = []
    for q in u: j = g.normal(0, .035, len(a)) * (0 < q < 1); R = r0 * (1 + .30 * q + j * .5); V.append(np.stack([R * np.cos(a), R * np.sin(a), zb + H * np.clip(q ** 1.25 + j, 0, 1.05)], 1))
    V = np.concatenate(V); m_ = len(a); i = np.arange((rows - 1) * m_).reshape(rows - 1, m_); jn = np.roll(i, -1, 1); m, t, b = mat(name, rough=1.); z = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], z.inputs[0]); q = mth(t, 'ADD', mth(t, 'DIVIDE', z.outputs[2], hmax), mth(t, 'MULTIPLY', mth(t, 'SUBTRACT', noise(t, 14 / r0 * 10, 7., .6), .5), .5)); t.links.new(ramp(t, q, [(.10, col), (.45, col2 or tuple(1.35 * c for c in col)), (.62, snow or tuple(1.6 * c for c in col))]), b.inputs['Base Color']); return mesh(name, V, np.stack([i, jn, jn + m_, i + m_], -1).reshape(-1, 4), m, False)
# ---- things that break
def vel(o, a, b, d): attr(o, 'velocity', (b - a) / d, 'FLOAT_VECTOR')
class Cage:      # drawn meshes carried by blocks of simulated points (nx x ny x nz)
    def __init__(S, k, starts, n, rest, tmpl, nm='cage', tint=None):      # tmpl = [(object merged, in block coordinates -.5...5 of the rest size)] one per block (index list)
        S.k = k; S.n = n; I = np.arange(np.prod(n)).reshape(n); S.o = []; S.starts = starts
        for (st, o) in zip(starts, tmpl):
            v = co_(o); q = (v / np.array(rest) + .5) * (np.array(n) - 1); i = np.clip(np.floor(q).astype(int), 0, np.array(n) - 2); f = q - i; ids = np.stack([I[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c] for a in (0, 1) for b in (0, 1) for c in (0, 1)], 1) + st; w = np.stack([(f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2]) for a in (0, 1) for b in (0, 1) for c in (0, 1)], 1); S.o.append((o, ids, w.astype('f4')))
    def put(S, t, sp):
        R = sim(S.k); h = sp / 2; a, b = R.x(t - h), R.x(t + h)
        for o, i, w in S.o: p = np.einsum('vkc,vk->vc', a[i], w); q = np.einsum('vkc,vk->vc', b[i], w); setco(o, (p + q) / 2); attr(o, 'velocity', (q - p) * FPS, 'FLOAT_VECTOR')
    def show(S, on): [setattr(o, 'hide_render', not on) for o, *_ in S.o]
class Bound:      # a fine smooth surface carried by the simulated sheet; it tears where the sheet tears
    def __init__(S, k, key, V, F, mi, mats, kinds, tear=1.55, X0=None):
        M = sim(k).meta[key]; S.k = k; S.i0 = M['i'][0]; T, K_, X = M['T'], M['K'], M['X0']; T = T[np.isin(K_, kinds)]; S.V, S.F, S.mats, S.mi, S.tear = V, np.asarray(F), mats, np.asarray(mi), tear; ce = X[T].mean(1); a, b, c = X[T[:, 0]], X[T[:, 1]], X[T[:, 2]]; e1, e2 = b - a, c - a; n = np.cross(e1, e2); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12; Minv = np.linalg.pinv(np.stack([e1, e2, n], -1)); _, cand = cKDTree(ce).query(V, 8); best = np.full(len(V), 1e9); bi = np.zeros(len(V), int); bc = np.zeros((len(V), 3))
        for j in range(8): q = cand[:, j]; u = np.einsum('vij,vj->vi', Minv[q], V - a[q]); d = np.maximum(0, -u[:, 0]) + np.maximum(0, -u[:, 1]) + np.maximum(0, u[:, 0] + u[:, 1] - 1) + .3 * abs(u[:, 2]); w = d < best; best[w] = d[w]; bi[w] = q[w]; bc[w] = u[w]
        S.t = T[bi]; S.c = bc; S.o = None; S.sm = True; f = S.F; S.L0 = np.stack([np.linalg.norm(V[f[:, i]] - V[f[:, (i + 1) % f.shape[1]]], axis=1) for i in range(f.shape[1])], 1); S.at = V if X0 is None else X0
    def at_(S, X): a, b, c = [X[S.t[:, i] + S.i0] for i in range(3)]; e1, e2 = b - a, c - a; n = np.cross(e1, e2); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; return a + S.c[:, :1] * e1 + S.c[:, 1:2] * e2 + S.c[:, 2:] * n
    def put(S, t, sp):
        S.o and drop(S.o); R = sim(S.k); p, q = S.at_(R.x(t - sp / 2)), S.at_(R.x(t + sp / 2)); V = (p + q) / 2; f = S.F; L = np.stack([np.linalg.norm(V[f[:, i]] - V[f[:, (i + 1) % f.shape[1]]], axis=1) for i in range(f.shape[1])], 1); ok = (L < S.tear * S.L0 + .06).all(1); o = S.o = mesh('bound', V, f[ok], S.mats[0], S.sm); [o.data.materials.append(m) for m in S.mats[1:]]; o.data.polygons.foreach_set('material_index', S.mi[ok].astype('i4')); attr(o, 'velocity', (q - p) * FPS, 'FLOAT_VECTOR'); attr(o, 'X0', S.at, 'FLOAT_VECTOR')
    def show(S, on):
        if not on and S.o: drop(S.o); S.o = None
class Sheet(Shell):      # the simulated sheet itself, with thickness (houses) or as bare plates (decks, bulkheads)
    def __init__(S, k, key, mats, th, flip=None, kinds=None):
        M = sim(k).meta[key]; T, K_ = M['T'], M['K']; q = np.ones(len(T), bool) if kinds is None else np.isin(K_, kinds); np.savez(f'{WB}/{k}{os.getpid()}_sheet.npz', X0=M['X0'], T=T[q], K=K_[q] if kinds is None else np.searchsorted(np.sort(kinds), K_[q])); SIM[f'{k}{os.getpid()}'] = dict(sp=1.); super().__init__(f'{k}{os.getpid()}', mats, th, flip); os.remove(f'{WB}/{k}{os.getpid()}_sheet.npz'); S.k2 = k; S.i = slice(*M['i']); S.E0 = np.stack([np.linalg.norm(S.X0[S.T[:, i]] - S.X0[S.T[:, (i + 1) % 3]], axis=1) for i in range(3)], 1)
    def go(S, t, sp): R = sim(S.k2); a, b = R.x(t - sp / 2, S.i), R.x(t + sp / 2, S.i); X = (a + b) / 2; L = np.stack([np.linalg.norm(X[S.T[:, i]] - X[S.T[:, (i + 1) % 3]], axis=1) for i in range(3)], 1); S.sp = 1.; S.put(dict(SX=X, SV=(b - a) * FPS, sok=(L < 1.5 * S.E0 + .1).all(1)))
    def show(S, on):
        if not on:
            if S.o: drop(S.o); S.o = None
            for b in S.box: [drop(x) for x in b[3]]; b[3].clear()
class Beams:      # straight pieces between simulated points, drawn as lattice girders (or ropes)
    def __init__(S, k, I, w, mat_, girder=True, ok=None):
        S.k = k; S.I = I; S.m = mat_; S.ok = ok; R = sim(k); X = R.x(0); L = np.linalg.norm(X[I[:, 0]] - X[I[:, 1]], axis=1); S.o = None; S.w = w; S.G = []
        if not girder: a = np.arange(6) / 6 * 6.283; t = np.array([[(u, .5 * np.cos(q), .5 * np.sin(q)) for q in a] for u in (0, 1)]).reshape(-1, 3); f = [(i, (i + 1) % 6, (i + 1) % 6 + 6, i + 6) for i in range(6)]; S.G = [(np.arange(len(I)), t, np.array(f))]; S.sm = True
        else:
            S.sm = False; nz = np.clip(np.round(L / (w * 1.15)).astype(int), 1, 9)
            for n in np.unique(nz):
                ix = np.flatnonzero(nz == n); V, F = [], []
                def bar(p, q, r): p, q = np.array(p, float), np.array(q, float); d = q - p; u = np.array([0, -d[2], d[1]]) if abs(d[1]) + abs(d[2]) > 1e-6 else np.array([0, 1., 0]); u = u / np.linalg.norm(u); v = np.array([0, u[2], -u[1]]) if abs(d[1]) + abs(d[2]) < 1e-6 else np.array([1. / 3, 0, 0]) * .25; o = len(V) * 8; V.append([(e + r * (sx * u) + (r * sy * (v if abs(d[1]) + abs(d[2]) < 1e-6 else v))) for e in (p, q) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); F.extend([(o, o + 1, o + 5, o + 4), (o + 1, o + 2, o + 6, o + 5), (o + 2, o + 3, o + 7, o + 6), (o + 3, o, o + 4, o + 7)])
                for y in (-.5, .5):
                    for z in (-.5, .5): bar((0, y * .86, z * .86), (1, y * .86, z * .86), .085)
                for j in range(n):
                    a, b = j / n, (j + 1) / n; s = 1 if j % 2 else -1
                    for y in (-.5, .5): bar((a, y * .9, -.43 * s), (b, y * .9, .43 * s), .045)
                    for z in (-.5, .5): bar((a, -.43 * s, z * .9), (b, .43 * s, z * .9), .045)
                S.G.append((ix, np.array(V).reshape(-1, 3), np.array(F)))
    def pts(S, X, live, thin):
        P = []; a, b = X[S.I[:, 0]], X[S.I[:, 1]]; d = b - a; l = np.linalg.norm(d, axis=1)[:, None] + 1e-9; e = d / l; u = np.cross(e, [0, 0, 1.]); bad = np.linalg.norm(u, axis=1) < .05; u[bad] = np.cross(e[bad], [1., 0, 0]); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(e, u); w = S.w * thin
        for ix, t, f in S.G: q = ix[live[ix]]; P.append((a[q, None] + t[None, :, :1] * d[q, None] + (t[None, :, 1:2] * u[q, None] + t[None, :, 2:] * v[q, None]) * w[q, None, None]).reshape(-1, 3))
        return np.concatenate(P)
    def put(S, t, sp, live=None, L0=None):
        S.o and drop(S.o); R = sim(S.k); p, q = R.x(t - sp / 2), R.x(t + sp / 2); live = np.ones(len(S.I), bool) if live is None else live; thin = 1. if L0 is None else np.sqrt(np.minimum(1, L0 / (np.linalg.norm(p[S.I[:, 0]] - p[S.I[:, 1]], axis=1) + 1e-9))); A, B = S.pts(p, live, thin), S.pts(q, live, thin); F = []; o = 0
        for ix, tm, f in S.G: n = int(live[ix].sum()); F.append((f[None] + (np.arange(n) * len(tm))[:, None, None]).reshape(-1, 4) + o); o += n * len(tm)
        S.o = mesh('beams', (A + B) / 2, np.concatenate(F), S.m, S.sm); attr(S.o, 'velocity', (B - A) * FPS, 'FLOAT_VECTOR')
    def show(S, on):
        if not on and S.o: drop(S.o); S.o = None
