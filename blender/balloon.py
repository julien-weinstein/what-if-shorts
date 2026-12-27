# "What if a water balloon kept getting BIGGER?" (#191): Blender sets around the simulated water of balloon_sim.py.
#   OUT=dir [DEPTH=1] /home/user/blender-env/bin/python blender/balloon.py f0,f1,..|all PCT SPP
import sys, os, math, time; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'long/any-height', 'long/no-friction']
import numpy as np, bpy; from bkit import *; import softkit as K, jsets as J; from mathutils import Matrix, Vector
import balloon_film as FM; from balloon_film import FPS, SIM, W, Wv
WB = os.environ.get('WB', 'out/wb'); PINK = (.90, .035, .16)
def attn(t, name, out='Vector'): return nd(t, 'ShaderNodeAttribute', attribute_name=name).outputs[out]
def rnoise(t, scale, detail=6., rough=.55, vec='X0'): n = nd(t, 'ShaderNodeTexNoise', i_Scale=scale, i_Detail=detail, i_Roughness=rough); t.links.new(attn(t, vec), n.inputs['Vector']); return n.outputs[0]
def sep(t, v): p = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(v, p.inputs[0]); return p.outputs
def vnorm(X, F): n = np.cross(X[F[:, 1]] - X[F[:, 0]], X[F[:, 2]] - X[F[:, 0]]); N = np.stack([sum(np.bincount(F[:, a], n[:, c], len(X)) for a in range(3)) for c in range(3)], 1); return N / (np.linalg.norm(N, axis=1)[:, None] + 1e-12)
def person(*a, **k):      # bkit.person with rounder limbs: these are seen close up
    import inspect, bkit; q = inspect.getsource(bkit.person); assert 'n = 14' in q and '(1.5, 0, 5)' in q and '9 * n).reshape(9' in q; ns = dict(vars(bkit)); exec(q.replace('n = 14', 'n = 56').replace('(1.5, 0, 5)', '(1.5, 0, 12)').replace('(0, 1.5, 5)', '(0, 1.5, 12)').replace('9 * n).reshape(9', '23 * n).reshape(23'), ns); return ns['person'](*a, **k)
# ---- materials
def rubber():
    m, t, b = mat('latex', PINK, .16, coat=1.); lw = nd(t, 'ShaderNodeLayerWeight'); lw.inputs[0].default_value = .35; t.links.new(J.mixc(t, lw.outputs[1], (.93, .05, .20), (.55, .005, .05)), b.inputs['Base Color']); return m
def water(k):      # clear and glassy when small, deep blue-green when there are metres of it; white where it is churned into foam
    big = {'head': 0., 'car': .15, 'house': .80, 'bowl': 1., 'city': 1.}[k]; h = {'head': .0018, 'car': .0167, 'house': .14, 'bowl': 1.4, 'city': 12.5}[k]; m, t, b = mat('water_' + k, rough=.05); b.inputs['IOR'].default_value = 1.33; L = t.links.new
    n = nd(t, 'ShaderNodeTexNoise', i_Scale=.22 / h, i_Detail=9., i_Roughness=.68); L(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], n.inputs['Vector']); f = attn(t, 'foam', 'Fac'); q = J.mth(t, 'ADD', J.mth(t, 'MULTIPLY', f, 1.5 if big > .5 else .55), J.mth(t, 'SUBTRACT', J.mth(t, 'MULTIPLY', n.outputs[0], 1.6), 1.25)); w = J.mth(t, 'MINIMUM', J.mth(t, 'MAXIMUM', q, 0.), 1.); w = J.mth(t, 'MULTIPLY', w, .95 if big > .5 else .5)
    deep = {'head': (.80, .93, .97), 'car': (.45, .72, .80), 'house': (.045, .16, .19), 'bowl': (.014, .085, .115), 'city': (.012, .07, .105)}[k]; L(J.mixc(t, w, deep, (.86, .90, .92)), b.inputs['Base Color']); L(J.mth(t, 'ADD', J.mth(t, 'MULTIPLY', w, .6), .05 + .05 * big), b.inputs['Roughness']); L(J.mth(t, 'MULTIPLY', J.mth(t, 'SUBTRACT', 1., w), 1 - big), b.inputs['Transmission Weight'])
    n2 = nd(t, 'ShaderNodeTexNoise', i_Scale=.10 / h, i_Detail=7., i_Roughness=.6); L(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], n2.inputs['Vector']); bump(t, b, n2.outputs[0], .10 + .5 * big, h * (1. + 2. * big))
    if big < .5:      # let sunlight through instead of a black shadow
        o = [x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'][0]; s = o.inputs[0].links[0].from_socket; lp = nd(t, 'ShaderNodeLightPath'); tr = nd(t, 'ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (.80, .88, .90, 1); mx = nd(t, 'ShaderNodeMixShader'); L(lp.outputs['Is Shadow Ray'], mx.inputs[0]); L(s, mx.inputs[1]); L(tr.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
    return m
def spray(k):
    if k in ('head', 'car'): m, t, b = mat('drop_' + k, (.88, .95, .98), .04); b.inputs['IOR'].default_value = 1.33; b.inputs['Transmission Weight'].default_value = .75; return m
    return mat('drop_' + k, (.80, .87, .90), .55)[0]
def wetmat(k, x0, x1, y0, y1, h):      # dark, shiny ground wherever the water has been
    m, t, b = mat('wet_' + k, (.012, .014, .015), .12); im = nd(t, 'ShaderNodeTexImage'); im.extension = 'CLIP'; im.interpolation = 'Cubic'; L = t.links.new; L(attn(t, 'uv0'), im.inputs[0]); n = nd(t, 'ShaderNodeTexNoise', i_Scale=.5 / h, i_Detail=5.); L(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], n.inputs['Vector']); a = J.mth(t, 'ADD', im.outputs[0], J.mth(t, 'MULTIPLY', J.mth(t, 'SUBTRACT', n.outputs[0], .5), .7)); r = nd(t, 'ShaderNodeMapRange'); r.inputs[1].default_value = .35; r.inputs[2].default_value = .6; r.inputs[4].default_value = .62; L(a, r.inputs[0]); L(r.outputs[0], b.inputs['Alpha']); return m, im
# ---- the water, the skin and the knot of one balloon
class Balloon:
    def __init__(S, k):
        import balloon_box as BB
        S.k = k; S.dir = f'{WB}/{k}'; S.F = np.load(S.dir + '/skin.npy'); S.mw, S.mr, S.md = water(k), rubber(), spray(k); S.o = []; S.D, S.h, S.box = BB.INFO[k]; S.sp = SIM[k]['sp']; Z = S.load(0); S.top = int(Z['B'][:, 2].argmax()); r = S.D / 2; S.E = np.unique(np.sort(np.concatenate([S.F[:, [0, 1]], S.F[:, [1, 2]], S.F[:, [2, 0]]]), 1), axis=0)
        S.near = S.E[(S.E == S.top).any(1)]; S.l0 = np.linalg.norm(Z['B'][S.near[:, 0]] - Z['B'][S.near[:, 1]], axis=1).mean(); S.knot = lathe('knot', [(.10, -.03), (.05, .03), (.028, .07), (.034, .10), (.030, .125), (.045, .15), (.085, .185), (.095, .19), (.07, .185), (0, .14)], S.mr, 40); S.knot.scale = [r] * 3; S.knot.rotation_mode = 'QUATERNION'
        X, Y = S.box[:2]; q = W(k, np.array([(-X, -Y, .0), (X, -Y, .0), (X, Y, .0), (-X, Y, .0)])); q[:, 2] = {'car': .012, 'house': .02, 'bowl': .15, 'city': .4}.get(k, -5); S.wm, S.wi = wetmat(k, -X, X, -Y, Y, S.h); S.wet = mesh('wet', q, np.array([[0, 1, 2, 3]]), S.wm); attr(S.wet, 'uv0', [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], 'FLOAT_VECTOR'); S.img = None
    def load(S, f): Z = np.load(f'{S.dir}/{f:04d}.npz'); return {n: Z[n] for n in Z.files}
    def put(S, f):      # f = simulated film frame; before 0 the balloon is in free fall
        [drop(o) for o in S.o]; S.o = []; k = S.k; g = 9.81; q = max(0, min(f, SIM[k]['n'] - 1)); Z = S.Z = S.load(q); T = -min(0, f) * S.sp / FPS; up = np.array([0, 0, SIM[k]['V'] * T - .5 * g * T * T]); dv = np.array([0, 0, g * T]); wv = lambda v: (Wv(k, v) * S.sp).astype('f4'); S.sh = up
        B = Z['B'].astype(float); ok = Z['ok']; F = S.F[ok]; whole = f <= 0 or ok.mean() > .995; n = vnorm(B, F) if len(F) else B * 0; B = B + n * S.h * .30 + up
        if len(F): o = mesh('skin', W(k, B), F, S.mr, True); attr(o, 'velocity', wv(Z['BV'] + dv), 'FLOAT_VECTOR'); S.o.append(o)
        tv = (F == S.top).any(); S.knot.hide_render = not tv
        if tv: e = S.near; l = np.linalg.norm(Z['B'][e[:, 0]] - Z['B'][e[:, 1]], axis=1).mean(); S.knot.scale = [S.D / 2 * min(1., max(.3, l / S.l0))] * 3; S.knot.location = W(k, B[S.top]); S.knot.rotation_quaternion = Vector(Wv(k, n[S.top])).to_track_quat('Z', 'Y')
        if not whole:
            o = mesh('water', W(k, Z['P']), Z['F'], S.mw, True); attr(o, 'velocity', wv(Z['v']), 'FLOAT_VECTOR'); attr(o, 'foam', Z['foam']); S.o.append(o)
            if len(Z['D']):
                g_ = np.random.default_rng(4); m = {'head': 1, 'car': 2, 'house': 10, 'bowl': 10, 'city': 8}[k]; up_ = Z['D'][:, 2] > (S.h * 1.2 if k != 'head' else 0); 
                if k == 'head':      # drops lying on the body are a wet shine instead (see Street.put)
                    from mathutils.bvhtree import BVHTree; S.bv = getattr(S, 'bv', None) or BVHTree.FromPolygons(*S.body); up_ &= np.array([S.bv.find_nearest(q_)[3] > .0035 for q_ in Z['D'].tolist()])
                if getattr(S, 'eye', None) is not None: up_ &= np.linalg.norm(W(k, Z['D']) - S.eye, axis=1) > 420      # no blobs in front of the lens
                P = np.repeat(Z['D'][up_], m, 0); P = P + g_.normal(0, S.h * (.8 if m < 3 else 1.3), P.shape); r = S.h * (.25 if m == 1 else .15 if m == 2 else .065) * np.exp(.55 * g_.normal(0, 1, len(P))); o = points('spray', W(k, P), r, S.md, wv(np.repeat(Z['Dv'][up_], m, 0))); S.o.append(o)
        if 'wet' in Z:
            nx, ny = Z['wetn']; w = np.unpackbits(Z['wet'])[:nx * ny].reshape(nx, ny).astype('f4')
            if S.img is None: S.img = bpy.data.images.new('wet_' + k, int(nx), int(ny), float_buffer=True, is_data=True); S.wi.image = S.img
            px = np.ones((ny, nx, 4), 'f4'); px[..., :3] = w.T[..., None]; S.img.pixels.foreach_set(px.ravel()); S.img.update()
    def clear(S): [drop(o) for o in S.o]; S.o = []; S.knot.hide_render = S.wet.hide_render = True
# ---- buildings made of breakable sheets (breaksheet.py)
class Shell:
    def __init__(S, k, mats, th, flip=None):      # mats: one material per kind; th = thickness (0 = single sheet)
        Q = np.load(f'{WB}/{k}_sheet.npz'); S.k = k; S.X0 = Q['X0'].astype(float); T = Q['T'].copy(); S.K = Q['K']; n = np.cross(S.X0[T[:, 1]] - S.X0[T[:, 0]], S.X0[T[:, 2]] - S.X0[T[:, 0]])
        if flip is not None: bad = (n * flip(S.X0[T].mean(1), S.K)).sum(1) < 0; T[bad] = T[bad][:, ::-1]; n[bad] *= -1
        S.T = T; S.N0 = n / (np.linalg.norm(n, axis=1)[:, None] + 1e-12); S.mats = mats; S.th = th; S.o = None; S.box = []; S.sp = SIM[k]['sp']
    def attach(S, C, Z, m, off=0.):      # small boxes (window frames, doors) riding on the sheet
        from scipy.spatial import cKDTree
        v = (np.asarray(C, float)[:, None] + CUBE[None] * np.asarray(Z, float)[:, None]); ce = S.X0[S.T].mean(1); i = np.repeat(cKDTree(ce).query(np.asarray(C, float))[1], 8); a, b, c = [S.X0[S.T[i, q]] for q in range(3)]; M = np.stack([b - a, c - a, S.N0[i]], -1); S.box.append((i, np.linalg.solve(M, (v.reshape(-1, 3) - a)[..., None])[..., 0], m, []))
    def put(S, Z):
        drop(S.o) if S.o else None; X = Z['SX'].astype(float); V = Z['SV'].astype(float); ok = Z['sok']; T = S.T[ok]; u = T.shape[0]; k = S.k
        if S.th:
            n = vnorm(X, T) * S.th / 2; e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); key = np.sort(e, 1); _, inv, ct = np.unique(key[:, 0] * len(X) + key[:, 1], return_inverse=True, return_counts=True); r = np.flatnonzero(ct[inv] == 1); e = e[r]; q = len(X); fi = r % u; F = np.concatenate([T, T[:, ::-1] + q, np.stack([e[:, 1], e[:, 0], e[:, 0] + q], 1), np.stack([e[:, 1], e[:, 0] + q, e[:, 1] + q], 1)]); P = np.concatenate([X + n, X - n]); Kf = S.K[ok]; Kf = np.concatenate([Kf, Kf, Kf[fi], Kf[fi]]); ins = np.concatenate([np.zeros(u), np.ones(u), np.full(2 * len(r), .5)]); N0 = np.concatenate([S.N0[ok], -S.N0[ok], S.N0[ok][fi], S.N0[ok][fi]]); X0 = np.concatenate([S.X0, S.X0]); V = np.concatenate([V, V])
        else: F, P, Kf, ins, N0, X0 = T, X, S.K[ok], np.zeros(u), S.N0[ok], S.X0
        o = S.o = mesh('shell_' + k, W(k, P), F, S.mats[0], False); [o.data.materials.append(m) for m in S.mats[1:]]; o.data.polygons.foreach_set('material_index', Kf.astype('i4')); attr(o, 'velocity', Wv(k, V) * S.sp, 'FLOAT_VECTOR'); attr(o, 'X0', X0, 'FLOAT_VECTOR'); attr(o, 'N0', N0, 'FLOAT_VECTOR', 'FACE'); attr(o, 'ins', ins, 'FLOAT', 'FACE'); V = Z['SV'].astype(float)
        for i, c, m, old in S.box:
            [drop(x) for x in old]; old.clear(); a, b, d = [X[S.T[i, q]] for q in range(3)]; e1, e2 = b - a, d - a; n = np.cross(e1, e2); n /= np.linalg.norm(n, axis=1)[:, None] + 1e-9; v = a + c[:, :1] * e1 + c[:, 1:2] * e2 + c[:, 2:] * n; q = v.reshape(-1, 8, 3); live = ok[i].reshape(-1, 8).all(1) & (np.ptp(q, axis=1).max(1) < 3.2)
            if live.any(): nb = int(live.sum()); vv = V[S.T[i, 0]].reshape(-1, 8, 3)[live]; x = mesh('bits', W(k, q[live].reshape(-1, 3)), (FACES[None] + (np.arange(nb) * 8)[:, None, None]).reshape(-1, 4), m); attr(x, 'velocity', Wv(k, vv.reshape(-1, 3)) * S.sp, 'FLOAT_VECTOR'); old.append(x)
def clad(name, out, inn, core, stripes=0., sc=.8, rough=.8, ax=2):      # outside / inside / broken edge colours, in rest coordinates so the pattern sticks to the pieces
    m, t, b = mat(name, rough=rough); i = attn(t, 'ins', 'Fac'); n = rnoise(t, sc); L = t.links.new; mul = lambda c, q: tuple(x * q for x in c); o = J.mixc(t, n, mul(out, .82), mul(out, 1.15)); w = J.mixc(t, n, mul(inn, .85), mul(inn, 1.1)); c = J.mixc(t, J.mth(t, 'GREATER_THAN', i, .25), o, core); c = J.mixc(t, J.mth(t, 'GREATER_THAN', i, .75), c, w)
    if stripes: f = J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', sep(t, attn(t, 'X0'))[ax], stripes)); d = J.mth(t, 'LESS_THAN', f, .10); c = J.mixc(t, J.mth(t, 'MULTIPLY', d, J.mth(t, 'LESS_THAN', i, .25)), c, mul(out, .45)); bump(t, b, f, .5, stripes * .12)
    L(c, b.inputs['Base Color']); return m
def rest_facade(name, *a, **k):      # jsets.facade, but the windows stick to the wall as it bends and breaks
    import inspect; s = inspect.getsource(J.facade).replace("g.outputs['Position']", "nd(t, 'ShaderNodeAttribute', attribute_name='X0').outputs['Vector']").replace("g.outputs['Normal']", "nd(t, 'ShaderNodeAttribute', attribute_name='N0').outputs['Vector']"); assert "'X0'" in s and "'N0'" in s; ns = dict(vars(J)); exec(s, ns); m = ns['facade'](name, *a, **k); t = m.node_tree; b = [x for x in t.nodes if x.type == 'BSDF_PRINCIPLED'][0]; src = b.inputs['Base Color'].links[0].from_socket; bf = nd(t, 'ShaderNodeNewGeometry').outputs['Backfacing']; t.links.new(J.mixc(t, bf, src, (.16, .15, .14)), b.inputs['Base Color']); return m
# ---- sets
class Street:      # one street for the head, the car and the house
    def __init__(S):
        J.sky(40, 60, .115); g = np.random.default_rng(5); K.build_car(J, '2'); wt = J.M_('paint_w', (.74, .73, .68), .7); am, t, b = mat('asph', rough=.8); t.links.new(ramp(t, noise(t, 1.1, 10., .62), [(.32, (.085, .083, .082)), (.7, (.155, .15, .148))]), b.inputs['Base Color']); lawn, t, b = mat('lawnm', rough=.95); t.links.new(ramp(t, noise(t, .3, 3., .5), [(.3, (.07, .15, .025)), (.7, (.16, .25, .05))]), b.inputs['Base Color'])
        [setattr(o, 'hide_render', True) for L in K.JD for o in L]; [setattr(o, 'hide_render', True) for q in K.CARD.values() for o in q]; [setattr(o, 'hide_render', True) for o in K.BITS]
        boxes('lawn', [(0, 0, -.26)], [(3000, 3000, .5)], lawn); boxes('road', [(0, 0, -.25)], [(8.4, 1200, .505)], am); boxes('dash', [(0, y, .006) for y in np.arange(-200, 300, 4.)], [(.14, 1.9, .006)] * 125, wt); boxes('walk', [(s * 5.5, 0, -.05) for s in (-1, 1)], [(2.4, 1200, .30)] * 2, J.M_('walk', (.46, .44, .40), .9)); boxes('kerb', [(s * 4.26, 0, -.04) for s in (-1, 1)], [(.14, 1200, .31)] * 2, J.M_('kerb', (.62, .60, .55), .8))
        for x, hs in ((-17, (5.6, 9)), (-52, (7, 12)), (-92, (9, 18)), (-140, (12, 30))): J.houses(x, -70, 220, 1, g, hs=hs)
        for y in np.arange(-65, 220, 10.): J.tree((-9.6, y + g.uniform(-1.5, 1.5), 0), g.uniform(4.2, 6.6), g)
        for y in np.arange(-65, 220, 17.): J.tree((-38 + g.uniform(-3, 3), y, 0), g.uniform(5, 8), g); J.tree((-75 + g.uniform(-3, 3), y + 6, 0), g.uniform(5, 8), g)
        boxes('hedge', [(-11.9, y, .5) for y in np.arange(-70, 220, 12.)], [(.9, 8.6, 1.0)] * 25, J.M_('hedge', (.05, .14, .03), .9)); boxes('streets', [(x, 60, .01) for x in (-31, -68, -116)], [(7, 300, .03)] * 3, am); J.hills()
        S.guy = person('guy', J.M_('guy', (.10, .42, .62), .6), (0, 0, 0)); S.guy.location = W('head', (0, 0, 0)); S.guy.rotation_euler = (0, 0, math.pi / 2); S.own = person('own', J.M_('own', (.85, .50, .05), .6), (-5.7, 1.55, .10), yaw=-90, arm=(20, 20)); S.b = {k: Balloon(k) for k in ('head', 'car', 'house') if os.path.exists(f'{WB}/{k}/0000.npz')}; S.car = np.load(f'{WB}/car_car.npz') if os.path.exists(f'{WB}/car_car.npz') else None; S.car = {k: S.car[k] for k in S.car.files} if S.car is not None else None; S.h = None
        if 'head' in S.b: S.b['head'].body = ([v.co.copy() for v in S.guy.data.vertices], [tuple(p.vertices) for p in S.guy.data.polygons])
        if 'house' in S.b: S.house()
    def house(S):
        wall = clad('hwall', (.84, .74, .55), (.52, .60, .52), (.42, .30, .20), .24); gab = clad('hgab', (.84, .74, .55), (.45, .36, .26), (.42, .30, .20), .24); roof = clad('hroof', (.40, .10, .05), (.50, .36, .22), (.35, .22, .12), .30); fl = clad('hfloor', (.45, .30, .17), (.80, .78, .72), (.40, .28, .18), .22, ax=1); inn = clad('hinn', (.70, .55, .42), (.60, .68, .70), (.75, .73, .68))
        def flip(c, k): o = c - [0, 0, 2.5]; o[:, 2] = np.where(k == 3, 4., np.where(k == 4, 9., 0)); o[k == 4, :2] = 0; o[k == 5] = [1, -.9, 0]; o[(k == 0)] *= [0, 1, 0]; o[(k == 1) | (k == 2)] *= [1, 0, 0]; return o
        S.h = Shell('house', [wall, wall, gab, roof, fl, inn], .16, flip); gl = J.M_('dkglass', None); tr = J.M_('trim', (.80, .78, .72), .5); Wn = [(x, -5, z) for x in (-4.3, -1.6, 1.6, 4.3) for z in (1.55, 3.95) if not (x == 1.6 and z < 2)] + [(6, y, z) for y in (-2.8, 2.8) for z in (1.55, 3.95)]; sz = lambda c, a, b_, d: (d, a, b_) if abs(c[0]) > 5.9 else (a, d, b_); of = lambda c, d: (c[0] + d * (c[0] > 5.9), c[1] - d * (c[0] < 5.9), c[2])
        S.h.attach([of(c, .10) for c in Wn], [sz(c, 1.25, 1.35, .05) for c in Wn], gl); S.h.attach([(*of(c, .13)[:2], c[2] + e) for c in Wn for e in (-.74, 0, .74)], [sz(c, 1.55 if e else 1.25, .13 if e else .05, .12) for c in Wn for e in (-1, 0, 1)], tr); S.h.attach([(of(c, .13)[0] + (0 if c[0] > 5.9 else e), of(c, .13)[1] + (e if c[0] > 5.9 else 0), c[2]) for c in Wn for e in (-.68, 0, .68)], [sz(c, .11 if e else .05, 1.45, .12) for c in Wn for e in (-1, 0, 1)], tr); S.h.attach([(1.6, -5.12, 1.1)], [(1.05, .08, 2.15)], J.M_('dr0', (.50, .05, .03), .4, coat=.4)); S.h.attach([(1.6, -5.14, 2.27), (1.02, -5.14, 1.12), (2.18, -5.14, 1.12)], [(1.4, .16, .14), (.13, .16, 2.25), (.13, .16, 2.25)], tr)
        at = W('house', (0, 0, 0)); boxes('path', [(at[0] + 14, at[1] + 1.6, .0)], [(18, 1.5, .05)], J.M_('walk', None)); boxes('slab', [(at[0], at[1], -.1)], [(10.6, 12.6, .24)], J.M_('slab', (.45, .43, .40), .9))
    def put(S, n, k, s, d, f):
        [b.clear() for q, b in S.b.items() if q != k]; b = S.b[k]; b.wet.hide_render = False; b.put(f); S.guy.hide_render = k != 'head'; S.own.hide_render = k != 'car'; gb = [x for x in J.M_('guy', None).node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0]; w_ = FM.sm(f / 25.); gb.inputs['Coat Weight'].default_value = w_; gb.inputs['Coat Roughness'].default_value = .08; gb.inputs['Roughness'].default_value = .6 - .25 * w_; hc = k != 'car'
        for o in [x[0] for x in K.DV] + [c for e, *_ in K.WH for c in e.children]: o.hide_render = hc
        if not hc:
            C = S.car; at = lambda A, t: (lambda q: A[int(q)] * (1 - q % 1) + A[min(int(q) + 1, len(A) - 1)] * (q % 1))(min(max(t / float(C['dt']), 0), len(A) - 1.001)); t = f / FPS * b.sp; e = .5 / FPS * b.sp; R = lambda X: np.stack([-X[..., 1], X[..., 0], X[..., 2]], -1); X = lambda q: R(at(C['X'], q).astype(float))
            def ax(q): A = at(C['AW'], q).copy(); A[:, :3] = R(A[:, :3]); return A
            K.put_car(X(t), (X(t + e) - X(t - e)) * FPS, [(fr, X(t + q), at(C['A'], t + q), ax(t + q), np.array([0, 1., 0])) for fr, q in ((2, -e), (4, e))])
        if S.h:
            if k == 'house': S.h.put(b.Z); S.h.vis = 1
            elif getattr(S.h, 'vis', 1): Z = np.load(f'{WB}/house/0000.npz'); S.h.put({q: Z[q] for q in ('SX', 'SV', 'sok')}); S.h.vis = 0
class Arena:
    def __init__(S):
        J.sky(38, 150, .10); g = np.random.default_rng(5); wt = J.M_('paint_w', (.74, .73, .68), .7); lawn, t, b = mat('lawnm', rough=.95); t.links.new(ramp(t, noise(t, .05, 4., .5), [(.3, (.07, .14, .025)), (.7, (.15, .22, .05))]), b.inputs['Base Color']); am, t, b = mat('asph', rough=.85); t.links.new(ramp(t, noise(t, .3, 8., .6), [(.32, (.10, .098, .096)), (.7, (.165, .16, .155))]), b.inputs['Base Color'])
        boxes('lawn', [(0, 0, -.3)], [(9000, 9000, .5)], lawn); lathe('plaza', [(0, .02), (150, .02), (150, -.3)], J.M_('plz', (.42, .40, .37), .9), 96); gm, t, b = mat('pitch', rough=.95); x = sep(t, nd(t, 'ShaderNodeNewGeometry').outputs['Position']); s = J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', x[1], 13.)), .5); t.links.new(J.mixc(t, s, (.05, .19, .025), (.085, .27, .04)), b.inputs['Base Color'])
        n = 128; a = np.arange(n) * 2 * math.pi / n; mesh('pitch', np.concatenate([[[0, 0, .06]], np.stack([51 * np.sin(a), 64 * np.cos(a), np.full(n, .06)], 1)]), np.array([(0, i + 1, (i + 1) % n + 1) for i in range(n)]), gm); L = [((sx * 34, 0, .1), (.3, 104, .03)) for sx in (-1, 1)] + [((0, y, .1), (68, .3, .03)) for y in (-52, 0, 52)] + [((0, sy * 35.5, .1), (40, .3, .03)) for sy in (-1, 1)] + [((sx * 20, sy * 43.7, .1), (.3, 16.5, .03)) for sx in (-1, 1) for sy in (-1, 1)]; boxes('ln', [c for c, _ in L], [z for _, z in L], wt); lathe('cc', [(9.0, .11), (9.3, .11)], wt, 72)
        boxes('lots', [(0, y, .0) for y in (-205, 205)] + [(x, 0, .0) for x in (-200, 200)], [(260, 60, .1)] * 2 + [(50, 260, .1)] * 2, am); boxes('roads', [(0, 330, .02), (0, -330, .02), (330, 0, .02), (-330, 0, .02)], [(3000, 16, .1)] * 2 + [(16, 3000, .1)] * 2, am); boxes('bay', [(x, y, .06) for y in (-190, -220, 190, 220) for x in np.arange(-126, 128, 3.)], [(.15, 5.2, .02)] * (4 * 85), wt)
        cp = [J.M_(f'cp{i}', c, .3, coat=.6) for i, c in enumerate([(.6, .04, .03), (.75, .75, .73), (.03, .10, .35), (.10, .10, .11), (.45, .47, .5)])]; v = CUBE; body = lambda: None; C = [[] for _ in cp]; Z = [[] for _ in cp]
        for y in (-190, -220, 190, 220):
            for x in np.arange(-124.5, 126, 3.):
                if g.random() < .13: i = g.integers(5); C[i] += [(x, y, .75), (x, y - .2, 1.3)]; Z[i] += [(1.75, 4.3, .8), (1.5, 2.2, .5)]
        [boxes('cars', c, z, m) for c, z, m in zip(C, Z, cp) if c]; [J.tree((r * math.cos(q), r * math.sin(q), 0), g.uniform(8, 13), g) for q, r in zip(np.arange(0, 6.28, .075), g.uniform(292, 312, 84))]; J.far(g, 350, 1500, 900, (14, 70), name='sfar', clear=lambda x, y: abs(abs(x) - 330) < 26 or abs(abs(y) - 330) < 26); J.hills()
        m0, t, b = mat('seats', rough=.6); p = sep(t, attn(t, 'X0')); ang = J.mth(t, 'ARCTAN2', p[0], p[1]); u = J.mth(t, 'FRACT', J.mth(t, 'MULTIPLY', ang, 24 / (2 * math.pi))); aisle = J.mth(t, 'GREATER_THAN', J.mth(t, 'ABSOLUTE', J.mth(t, 'SUBTRACT', u, .5)), .465); row = J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', p[2], .95)), .42); sect = J.mth(t, 'FRACT', J.mth(t, 'MULTIPLY', J.mth(t, 'FLOOR', J.mth(t, 'MULTIPLY', ang, 24 / (2 * math.pi))), .5)); st = J.mixc(t, J.mth(t, 'GREATER_THAN', sect, .25), (.03, .17, .55), (.80, .80, .78)); mid = J.mth(t, 'LESS_THAN', J.mth(t, 'ABSOLUTE', J.mth(t, 'SUBTRACT', p[2], 20.)), .9); c = J.mixc(t, row, st, (.10, .11, .13)); c = J.mixc(t, J.mth(t, 'MAXIMUM', aisle, mid), c, (.52, .51, .49)); i = attn(t, 'ins', 'Fac'); t.links.new(J.mixc(t, J.mth(t, 'GREATER_THAN', i, .25), c, (.40, .38, .35)), b.inputs['Base Color'])
        m1, t, b = mat('swall', rough=.8); p = sep(t, attn(t, 'X0')); ang = J.mth(t, 'ARCTAN2', p[0], p[1]); rib = J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'MULTIPLY', ang, 72 / (2 * math.pi))), .16); band = J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', J.mth(t, 'SUBTRACT', p[2], 4.), 9.)), .36); bc = J.mixc(t, band, (.055, .075, .095), (.03, .17, .55)); c = J.mixc(t, J.mth(t, 'MAXIMUM', rib, J.mth(t, 'GREATER_THAN', p[2], 37.)), bc, (.78, .77, .73)); i = attn(t, 'ins', 'Fac'); t.links.new(J.mixc(t, J.mth(t, 'GREATER_THAN', i, .25), c, (.40, .38, .35)), b.inputs['Base Color']); m2 = clad('sfront', (.75, .74, .70), (.4, .38, .35), (.4, .38, .35))
        S.b = Balloon('bowl'); S.h = Shell('bowl', [m0, m1, m2], 1.1, lambda c, k: np.where((k == 1)[:, None], c * [1, 1, 0], np.where((k == 2)[:, None], -c * [1, 1, 0], np.array([0, 0, 1.]))))
    def put(S, n, k, s, d, f): S.b.put(f); S.h.put(S.b.Z)
class Town:
    def __init__(S):
        import inspect; J.sky(36, 128, .10); g = np.random.default_rng(8); src = inspect.getsource(J.cityground).replace('34.', '62.').replace('935.', '6500.').replace('w=5.', 'w=8.').replace('LESS_THAN\', d, .13', "LESS_THAN', d, .3"); assert '62.' in src and '6500.' in src; ns = dict(vars(J)); exec(src, ns); o = ns['cityground'](); cg = o.data.materials[0]; drop(o); mesh('cg', np.array([(-14000, -14000, 0), (14000, -14000, 0), (14000, 14000, 0), (-14000, 14000, 0)], float), np.array([[0, 1, 2, 3]]), cg)
        ar = [((.55, .48, .40), (.05, .10, .14), 3.4, 3.9, .7, .58), ((.62, .60, .56), (.07, .11, .14), 2.8, 3.9, .6, .55), ((.16, .22, .26), (.10, .20, .26), 2.2, 4., .9, .86), ((.50, .26, .18), (.05, .10, .14), 3.0, 3.8, .5, .55), ((.35, .38, .42), (.06, .10, .15), 3.6, 3.9, .82, .5)]; F = [rest_facade(f'rf{i}', *a) for i, a in enumerate(ar)]; roof = clad('croof', (.36, .35, .33), (.2, .2, .2), (.3, .3, .3), sc=.05); S.b = Balloon('city'); S.h = Shell('city', F + [roof], 0., None)
        c = S.h.X0[S.h.T].mean(1); com = np.zeros((len(S.h.X0), 3)); from scipy.sparse import coo_matrix; from scipy.sparse.csgraph import connected_components; T = S.h.T; nc, l = connected_components(coo_matrix((np.ones(len(T) * 2), (np.r_[T[:, 0], T[:, 1]], np.r_[T[:, 1], T[:, 2]])), (len(S.h.X0),) * 2), False); ce = np.stack([np.bincount(l, S.h.X0[:, a]) / np.bincount(l) for a in range(3)], 1); bad = (S.h.N0 * (c - ce[l[T[:, 0]]])).sum(1) < 0; S.h.T[bad] = S.h.T[bad][:, ::-1]; S.h.N0[bad] *= -1
        fa = [J.facade(f'ff{i}', *a) for i, a in enumerate(ar)]; C = [[] for _ in fa]; Z = [[] for _ in fa]      # the rest of the city, out of the water's reach
        for i in range(-105, 106):
            for j in range(-105, 106):
                x, y = 62. * i, 62. * j; r = math.hypot(x, y)
                if r < 2852 or r > 6400 or g.random() < .12: continue
                hgt = g.uniform(12, 32) + (g.uniform(30, 80) if g.random() < .05 else 0); q = g.integers(5); C[q].append((x, y, hgt / 2)); Z[q].append((*g.uniform(30, 44, 2), hgt))
        [boxes('cf', c, z, m) for c, z, m in zip(C, Z, fa)]; v, f = J._ico(); hm = J.M_('hills', (.09, .15, .12), 1.); [mesh('hill', v * [1300, 1300, 420 + 190 * math.sin(a * 5)] + [8600 * math.cos(a), 8600 * math.sin(a), -60], f, hm, True) for a in np.arange(0, 6.28, .15)]
        # the rooftop: a sunbather with a towel
        R = np.array(FM.ROOF); X = lambda *q: R + q; con = J.M_('deck', (.50, .47, .42), .85); S.roof = [J.bx('rf', X(0, -4, -R[2] / 2 - .1), (26, 22, R[2]), J.facade('ffr', *ar[1])), J.bx('rd', X(0, -4, -.06), (26, 22, .1), con)] + [J.bx('par', X(*c), z, J.M_('par', (.66, .63, .57), .8)) for c, z in (((0, 6.85, .3), (26, .3, .7)), ((-12.85, -4, .3), (.3, 22, .7)), ((12.85, -4, .3), (.3, 22, .7)))]
        S.roof.append(person('fan', J.M_('fan', (.95, .55, .05), .6), X(-.2, 1.2, 0), yaw=0, arm=(14, 62))); tw, t, b = mat('towel', rough=.95); x = sep(t, nd(t, 'ShaderNodeTexCoord').outputs['Object']); t.links.new(J.mixc(t, J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'MULTIPLY', x[2], 5.)), .5), (.92, .90, .86), (.03, .42, .62)), b.inputs['Base Color'])
        u = np.linspace(0, 1, 40); a = np.linspace(-1, 1, 24); U, A = np.meshgrid(u, a, indexing='ij'); z = np.where(U < .5, 1 - U * 2, U * 2 - 1); V = np.stack([.30 + A * .26 + 0 * U, np.where(U < .5, .06, -.06) * np.minimum(1, (1 - z) * 6) + .012 * np.sin(A * 9) * (1 - z), 1.12 - (1 - z) * .62], -1).reshape(-1, 3) + X(-.2, 1.2, 0); i = np.arange(40 * 24).reshape(40, 24); S.roof.append(mesh('tw', V - X(0, 0, 0), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), tw, True)); S.roof[-1].location = X(0, 0, 0)
    def put(S, n, k, s, d, f): S.b.eye = np.array(FM.ROOF) if n == 'roof' else None; S.b.put(f); S.h.put(S.b.Z); [setattr(o, 'hide_render', n != 'roof') for o in S.roof]
ENV = dict(street=Street, arena=Arena, town=Town)
if __name__ == '__main__':
    A = sys.argv; pct = int(A[2]) if len(A) > 2 else 60; spp = int(A[3]) if len(A) > 3 else 12; out = os.environ.get('OUT', 'out/wb/f') + '/'; os.makedirs(out, exist_ok=True); fr = range(FM.N) if A[1] == 'all' else [int(x) for x in A[1].split(',')]; todo = {}; DEP = os.environ.get('DEPTH')
    for f in fr: todo.setdefault(FM.FR[f][1], []).append(f)
    for env, L in todo.items():
        S = None
        for f in L:
            fn = f'{out}{f:04d}.' + ('exr' if DEP else 'jpg')
            if os.path.exists(fn): continue
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            if S is None:
                bpy.ops.wm.read_factory_settings(use_empty=True); getattr(J, 'MATS', {}).clear(); sc, co = setup(pct, spp, bounces=6, blur=.5); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.cycles.denoising_quality = 'FAST'; sc.cycles.transparent_max_bounces = 10; sc.cycles.transmission_bounces = 5; DEP and (setattr(sc.view_layers[0], 'use_pass_z', True), setattr(r.image_settings, 'media_type', 'MULTI_LAYER_IMAGE'), setattr(r.image_settings, 'file_format', 'OPEN_EXR_MULTILAYER'), setattr(r, 'use_motion_blur', False), setattr(sc.cycles, 'use_denoising', False), setattr(sc.cycles, 'use_adaptive_sampling', False), setattr(sc.cycles, 'max_bounces', 0)); S = ENV[env]()
            t0 = time.time(); n, _, k, s, d, sf, _ = FM.FR[f]; [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; S.put(n, k, s, d, sf)
            for q, kf in ((-.5, 2), (.5, 4)): aim(co, FM.cam(f, q), kf)
            for ob in bpy.data.objects:
                if ob.animation_data and ob.animation_data.action: [setattr(kp, 'interpolation', 'LINEAR') for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for kp in fc.keyframe_points]
            co.data.clip_start = .02 if k == 'head' else .1; co.data.clip_end = 30000; sc.frame_set(3); x = fn + '.tmp' + fn[-4:]; r.filepath = x; bpy.ops.render.render(write_still=True); os.replace(x, fn); os.remove(fn + '.lock'); print(f, n, sf, round(time.time() - t0, 1), flush=True)
