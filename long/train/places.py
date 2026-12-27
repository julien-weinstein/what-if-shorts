# The places, one class each.  put(q, t, sp, x): q = shot, t = simulated time, sp = simulated seconds per film frame, x = front of the train
from tset import *
from numba import njit
def newset(fn): b = set(bpy.data.objects); fn(); return [o for o in bpy.data.objects if o not in b]
def turned(fn, rz=90, at=(0, 0, 0)):      # build something, then turn it as one
    L = [o for o in newset(fn) if o.parent is None]; e = link(bpy.data.objects.new('piv', None)); [setattr(o, 'parent', e) for o in L]; e.rotation_euler = (0, 0, math.radians(rz)); e.location = at; return e
def scat(g, n, x, y, clear=lambda X, Y: abs(Y) < 12, z=-.45): X, Y = g.uniform(*x, n), g.uniform(*y, n); k = ~clear(X, Y); return np.stack([X[k], Y[k], np.full(k.sum(), z)], 1)
class Place:
    train_ = True; col = {}
    def __init__(S): S.g = np.random.default_rng(5); S.build(); S.tr = Train(**S.col) if S.train_ else None
    def put(S, q, t, sp, x):
        on = not q.get('notrain')
        if S.tr: S.tr.show(on); on and S.tr.put([(2, x(t - sp / 2)), (4, x(t + sp / 2))])
        S.go(q, t if q.get('sim') else -1., sp)
    def go(S, q, t, sp): pass
# ---- cars
class CarSkin:
    def __init__(S):
        K.build_car(J, '2'); [setattr(o, 'hide_render', True) for L in K.JD for o in L]; [setattr(o, 'hide_render', True) for q in K.CARD.values() for o in q]; [setattr(o, 'hide_render', True) for o in K.BITS]; L = [x[0] for x in K.DV]
        for e, x, y in K.WH:
            for c in list(e.children): c.parent = None; c.data.transform(Matrix.Translation((x, y, K.WR))); L.append(c)
        for o in L: o.matrix_basis = Matrix.Identity(4); o.animation_data_clear()
        S.b = merge(L, 'carB'); S.b.hide_render = True; v = co_(S.b); P = np.stack([-K.CAR['P'][:K.NN, 1], K.CAR['P'][:K.NN, 0], K.CAR['P'][:K.NN, 2]], 1); d2, S.id = cKDTree(P).query(v, 14); e = P[S.id] - v[:, None]; w = np.exp(-d2 ** 2 / .30 ** 2) + 1e-4; B = np.concatenate([np.ones((len(v), 14, 1)), e], 2); M = np.einsum('vki,vk,vkj->vij', B, w, B) + np.diag([0, 1e-3, 1e-3, 1e-3]) * (w.sum(1) * .05)[:, None, None]; S.w = np.einsum('vi,vki,vk->vk', np.linalg.inv(M)[:, 0], B, w); S.w /= S.w.sum(1, keepdims=True); S.w = S.w.astype('f4')
        g = np.random.default_rng(8); ph = g.uniform(0, 6.28, (9, 1)); fq = g.normal(0, 11., (9, 3)); S.cr = np.stack([sum(np.sin(v @ fq[3 * a + b] + ph[3 * a + b]) for b in range(3)) / 3 for a in range(3)], 1).astype('f4'); S.pi = [m.material.name for m in S.b.material_slots].index('cpaint'); hm = mat('hid', (0, 0, 0), 1.)[0]; [x for x in hm.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'][0].inputs['Alpha'].default_value = 0.; S.b.data.materials.append(hm); S.hi = len(S.b.data.materials) - 1; ne = len(S.b.data.edges); S.ed = np.empty(ne * 2, 'i4'); S.b.data.edges.foreach_get('vertices', S.ed); S.ed = S.ed.reshape(-1, 2); S.el = np.linalg.norm(v[S.ed[:, 0]] - v[S.ed[:, 1]], axis=1); npo = len(S.b.data.polygons); nl = len(S.b.data.loops); S.le = np.empty(nl, 'i4'); S.b.data.loops.foreach_get('edge_index', S.le); S.ls = np.empty(npo, 'i4'); S.b.data.polygons.foreach_get('loop_start', S.ls); S.mi = np.empty(npo, 'i4'); S.b.data.polygons.foreach_get('material_index', S.mi); I = K.CAR['I'][K.CAR['typ'] == 0]; S.I = I[(I < K.NN).all(1)]; S.L0 = np.linalg.norm(K.CAR['P'][S.I[:, 0]] - K.CAR['P'][S.I[:, 1]], axis=1)
    def make(S, col, k): o = link(bpy.data.objects.new('car', S.b.data.copy())); o.data.materials[S.pi] = M_(f'cp{k}', col, .22, coat=1.); return o
    def put(S, o, R, i0, t, sp):
        A, B = R.x(t - sp / 2, slice(i0, i0 + K.NN)), R.x(t + sp / 2, slice(i0, i0 + K.NN)); X = (A + B) / 2; e = np.abs(np.linalg.norm(X[S.I[:, 0]] - X[S.I[:, 1]], axis=1) / S.L0 - 1); sn = np.zeros(K.NN); cn = np.zeros(K.NN)
        for a in (0, 1): np.add.at(sn, S.I[:, a], e); np.add.at(cn, S.I[:, a], 1)
        sn = np.clip(sn / np.maximum(cn, 1) - .015, 0, .5); f = lambda Y: np.einsum('vk,vkc->vc', S.w, Y[S.id]); p, q = f(A), f(B); c = S.cr * np.minimum((sn[S.id] * np.abs(S.w)).sum(1), .35)[:, None] * .16; v = (p + q) / 2 + c; v[:, 2] = np.maximum(v[:, 2], .02); setco(o, v); attr(o, 'velocity', (q - p) * FPS, 'FLOAT_VECTOR'); L = np.linalg.norm(v[S.ed[:, 0]] - v[S.ed[:, 1]], axis=1) > 1.9 * S.el + .05; bad = np.maximum.reduceat(L[S.le], S.ls); o.data.polygons.foreach_set('material_index', np.where(bad, S.hi, S.mi).astype('i4')); o.data.update()
PAINT = [(.72, .035, .02), (.70, .70, .68), (.03, .10, .32), (.02, .02, .025), (.55, .33, .03), (.30, .32, .34), (.03, .22, .16), (.75, .72, .60)]
def crossing(S, lit=False):
    am = J.ASPH() if 0 else None; m, t, b = mat('road', rough=.85); t.links.new(ramp(t, noise(t, 1.1, 9., .62), [(.32, (.075, .073, .072)), (.7, (.14, .135, .133))]), b.inputs['Base Color']); wt = M_('pw', (.74, .73, .68), .7); gv = M_('verge', (.13, .15, .05), .95); [mesh('verge', np.array([(sx * 3.55, s_ * 3.2, .02), (sx * 3.55, s_ * 400, .02), (sx * 7.4, s_ * 400, -.48), (sx * 7.4, s_ * 3.2, -.48)]), np.array([[0, 1, 2, 3]]), gv) for sx in (-1, 1) for s_ in (-1, 1)]; [mesh('verge2', np.array([(sx * 3.58, s_ * 1.7, .2), (sx * 3.58, s_ * 3.25, .2), (sx * 5.6, s_ * 3.25, -.48), (sx * 5.6, s_ * 1.7, -.3)]), np.array([[0, 1, 2, 3]]), M_('verge3', (.27, .245, .22), .95)) for sx in (-1, 1) for s_ in (-1, 1)]; boxes('road', [(0, s * 203, -.22) for s in (-1, 1)], [(7.2, 401, .5)] * 2, m); boxes('roadx', [(0, 0, .02), (0, 1.9, .02), (0, -1.9, .02)], [(7.2, 1.36, .37), (7.2, 2.2, .37), (7.2, 2.2, .37)], m); boxes('dash', [(0, s * y, .034) for s in (-1, 1) for y in np.arange(8, 400, 5.)], [(.13, 2.2, .006)] * 158, wt); boxes('stop', [(s * 1.75, -s * 5.2, .034) for s in (-1, 1)], [(3.2, .35, .006)] * 2, wt); S.lamps = []
    rd, wh, dk = M_('sgr', (.75, .02, .01), .4), M_('sgw', (.88, .88, .86), .4), M_('sgd', (.02, .02, .022), .5); on = M_('lampr', (1., .03, .01), .2, emit=22. if lit else 5.)
    for s in (-1, 1):
        x, y = s * 4.6, -s * 4.3; cyl((x, y, 0), (x, y, 3.9), .06, wh); J.bx('hd', (x, y - s * .05, 2.55), (1.15, .10, .34), dk, .04)
        for e in (-1, 1): L = cyl((x + e * .38, y - s * .10, 2.55), (x + e * .38, y - s * .16, 2.55), .13, on if e > 0 else dk, 24)
        for a in (-1, 1): o = J.bx('xb', (0, 0, 0), (1.5, .03, .2), wh, .01); o.data.transform(Matrix.Translation((x, y - s * .08, 3.55)) @ Matrix.Rotation(a * math.radians(38), 4, 'Y'))
        n = 11; q = [M_('sgr', None), wh]; [J.bx('arm', (x - s * (.6 + i * .6), y - s * .12, 1.15), (.6, .06, .12), q[i % 2], 0) for i in range(n)]
class Green(Place):
    sky_ = (34, 215, .10); lit = False; road_ = True
    def build(S):
        g = S.g; J.sky(*S.sky_); land('grass', (.045, .10, .018), (.13, .17, .035), (.20, .22, .06)); tracks(); S.road_ and crossing(S, S.lit); near = lambda X, Y: (abs(Y) < 24) | ((abs(X) < 9) & (abs(Y) < 420)); forest(scat(g, 1500, (-900, 1100), (-700, 700), near), g, (6, 13)); forest(np.concatenate([scat(g, 300, (-900, 1000), (60, 110), near), scat(g, 260, (-900, 1000), (-190, -120), near)]), g, (7, 13), name='row'); ridge('hillA', (.05, .11, .05), 2300, 260, 3, n=110, col2=(.09, .15, .08)); ridge('hillB', (.10, .17, .19), 4200, 620, 9, n=110, col2=(.15, .22, .25)); S.more(g)
    def more(S, g):
        boxes('post', [(x, y, .25) for y in (-13, 13) for x in np.arange(-400, 400, 4.)], [(.12, .12, 1.4)] * 400, M_('fence', (.20, .14, .09), .9)); boxes('wire', [(0, y, z) for y in (-13, 13) for z in (.35, .85)], [(800, .02, .03)] * 4, M_('fence', None)); C = S.C = CarSkin(); S.car = C.make(PAINT[0], 0); S.jam = [C.make(PAINT[(i * 5 + i // 7) % 8], (i * 5 + i // 7) % 8) for i in range(40)]
    def go(S, q, t, sp):
        k = q.get('sim'); S.car.hide_render = k != 'car'; [setattr(o, 'hide_render', k != 'jam') for o in S.jam]
        if k == 'car': S.C.put(S.car, sim('car'), 0, t, sp)
        if k == 'jam': [S.C.put(o, sim('jam'), i * K.NN, t, sp) for i, o in enumerate(S.jam)]
class Dusk(Green):
    sky_ = (9.0, 200, .12); lit = True
    def more(S, g):
        super().more(g); L = bpy.data.lights.new('hd', 'SPOT'); L.energy = 60000; L.spot_size = .5; L.color = (1, .9, .7); L.shadow_soft_size = .3; S.L = link(bpy.data.objects.new('hd', L)); S.L.rotation_euler = (math.pi / 2 - .03, 0, -math.pi / 2)
    def put(S, q, t, sp, x):
        super().put(q, t, sp, x)
        if q.get('wait'): S.car.hide_render = False; S.C.put(S.car, sim('car'), 0, -1., 1e-6)
        S.car.location = (1.75, -11.5, 0) if q.get('wait') else (0, 0, 0); S.L.location = (x(t) + .3, 0, 2.3)
class House_(Place):
    def build(S):
        g = S.g; J.sky(24, 250, .11); land('grassh', (.06, .13, .02), (.15, .21, .04), (.22, .26, .07)); tracks(-1700, 1700)
        for x, hs in ((-24, (5.6, 8.)), (-62, (6, 9))): turned(lambda: J.houses(x, -170, 230, 1, g, hs=hs), -90); turned(lambda: J.houses(x - 6, -170, 230, 1, g, hs=hs), 90)
        near = lambda X, Y: (abs(Y) < 13) | ((abs(X) < 15) & (abs(Y) < 14)); forest((lambda Q: Q[~((Q[:, 1] < 0) & (abs(Q[:, 0] - 10) < 62))])(np.concatenate([np.stack([np.arange(-170, 230, 11.) + g.uniform(-2, 2, 37), np.full(37, s * 17.) + g.uniform(-1.5, 1.5, 37), np.full(37, -.45)], 1) for s in (-1, 1)])), g, (4.5, 7.5), (.10, .16, .03)); forest(scat(g, 900, (-800, 800), (-600, 600), lambda X, Y: abs(Y) < 85), g, (6, 12)); ridge('hillA', (.05, .11, .05), 2300, 260, 4, n=110); boxes('hdg', [(x, s * 10.6, .1) for s in (-1, 1) for x in np.arange(-170, 230, 9.)], [(7.6, .8, 1.1)] * 90, M_('hedge', (.045, .12, .025), .9))
        wall = clad('hwall', (.80, .70, .50), (.52, .60, .52), (.42, .30, .20), .24); gab = clad('hgab', (.80, .70, .50), (.45, .36, .26), (.42, .30, .20), .24); roof = clad('hroof', (.36, .09, .05), (.50, .36, .22), (.35, .22, .12), .30); fl = clad('hfloor', (.45, .30, .17), (.80, .78, .72), (.40, .28, .18), .22, ax=1); inn = clad('hinn', (.70, .55, .42), (.60, .68, .70), (.75, .73, .68))
        def flip(c, k): o = c - [0, 0, 2.5]; o[:, 2] = np.where(k == 3, 4., np.where(k == 4, 9., 0)); o[k == 4, :2] = 0; o[k == 5] = [1, -.9, 0]; o[(k == 0)] *= [0, 1, 0]; o[(k == 1) | (k == 2)] *= [1, 0, 0]; return o
        S.h = Sheet('house', 'house', [wall, wall, gab, roof, fl, inn], .16, flip); gl = M_('dkglass', (.012, .018, .025), .06, spec=1.); tr = M_('trim', (.80, .78, .72), .5); Wn = [(x, y, z) for y in (-5, 5) for x in (-4.3, -1.6, 1.6, 4.3) for z in (1.55, 3.95) if not (x == 1.6 and z < 2 and y < 0)] + [(x, y, z) for x in (-6, 6) for y in (-2.8, 2.8) for z in (1.55, 3.95)]; sg = np.sign; ex = lambda c: abs(c[0]) > 5.9; sz = lambda c, a, b_, d: (d, a, b_) if ex(c) else (a, d, b_); of = lambda c, d: (c[0] + d * sg(c[0]) * ex(c), c[1] + d * sg(c[1]) * (not ex(c)), c[2])
        A = S.h.attach; A([of(c, .10) for c in Wn], [sz(c, 1.25, 1.35, .05) for c in Wn], gl); A([(*of(c, .13)[:2], c[2] + e) for c in Wn for e in (-.74, 0, .74)], [sz(c, 1.55 if e else 1.25, .13 if e else .05, .12) for c in Wn for e in (-1, 0, 1)], tr); A([(of(c, .13)[0] + (0 if ex(c) else e), of(c, .13)[1] + (e if ex(c) else 0), c[2]) for c in Wn for e in (-.68, 0, .68)], [sz(c, .11 if e else .05, 1.45, .12) for c in Wn for e in (-1, 0, 1)], tr); A([(1.6, -5.12, 1.1)], [(1.05, .08, 2.15)], M_('dr0', (.50, .05, .03), .4, coat=.4)); A([(1.6, -5.14, 2.27), (1.02, -5.14, 1.12), (2.18, -5.14, 1.12)], [(1.4, .16, .14), (.13, .16, 2.25), (.13, .16, 2.25)], tr)
        cl = [('sofa', (.10, .28, .42)), ('bath', (.86, .86, .84)), ('fridge', (.80, .81, .82)), ('bed1', (.70, .62, .55)), ('bed2', (.55, .20, .16)), ('wardrobe', (.30, .17, .09)), ('stove', (.75, .75, .74))]; rs = [(2.1, .95, .8), (.75, 1.7, .6), (.7, .7, 1.8), (1.6, 2., .5), (1.4, 2., .5), (.6, 1.3, 1.6), (.65, .65, 1.8)]; S.st = [Cage('house', [a], (4, 3, 3), r, [merge([J.bx(n, (0, 0, 0), r, M_('st' + n, c, .5), .07)], n)]) for (a, b), r, (n, c) in zip(sim('house').meta['stuff'], rs, cl)]
    def go(S, q, t, sp): S.h.go(t, sp); [c.put(t, sp) for c in S.st]
class Beds(Place):
    def build(S):
        g = S.g; J.sky(42, 200, .10); land('wheat', (.42, .27, .07), (.60, .42, .13), (.72, .54, .20), sc=.02); tracks(); forest(scat(g, 260, (-900, 1100), (-800, 800), lambda X, Y: abs(Y) < 130), g, (8, 14)); ridge('hillA', (.12, .16, .05), 2300, 200, 6, n=110, col2=(.30, .26, .08)); ridge('hillB', (.10, .17, .20), 4300, 640, 2, n=110)
        X = np.arange(-500, 700, .8); n = 26; P = np.concatenate([np.stack([g.uniform(-160, 190, 26000), s * g.uniform(5.2, 60, 26000), np.full(26000, -.45)], 1) for s in (-1, 1)]); v, F = [], []; r = np.random.default_rng(1)
        for i in range(26): x, y, a = r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(0, 3.1); h = r.uniform(.75, 1.05); o = len(v); w = .014; v += [(x - w * math.cos(a), y - w * math.sin(a), 0), (x + w * math.cos(a), y + w * math.sin(a), 0), (x + .06, y + .05, h), (x + .02, y + .02, h)]; F.append((o, o + 1, o + 2, o + 3))
        instanced('stalk', [mesh('stk', np.array(v), np.array(F), M_('straw', (.66, .47, .15), .8), False)], P, np.full(len(P), 1.), g)
        for x, y in ((-60, 34), (-20, 52), (40, -45), (85, 40), (120, -60), (30, 75)): o = lathe('bale', [(0, -.7), (.85, -.7), (.9, -.6), (.9, .6), (.85, .7), (0, .7)], M_('straw', None), 40); o.data.transform(Matrix.Translation((x, y, .45)) @ Matrix.Rotation(1.4, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X'))
        o = merge([J.bx('mt', (0, 0, 0), (1.40, 2.0, .22), M_('mtw', (.5, .5, .5), .8), .07, 3)], 'mt'); v = co_(o); bpy.data.meshes[o.data.name].calc_loop_triangles(); T = np.array([t.vertices[:] for t in o.data.loop_triangles]); drop(o); S.L = sim('beds').meta['bed']; nb = len(S.L); q = (v / np.array([1.38, 1.98, .19]) + .5) * (2, 2, 1); i = np.clip(np.floor(q).astype(int), 0, (1, 1, 0)); f = q - i; I = np.arange(18).reshape(3, 3, 2); S.w = np.zeros((len(v), 18), 'f4')
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): S.w[np.arange(len(v)), I[i[:, 0] + a, i[:, 1] + b, i[:, 2] + c]] += (f[:, 0] if a else 1 - f[:, 0]) * (f[:, 1] if b else 1 - f[:, 1]) * (f[:, 2] if c else 1 - f[:, 2])
        m, t, b = mat('matt', rough=.85); x = sep(t, attn(t, 'X0')); ed = mth(t, 'GREATER_THAN', mth(t, 'ABSOLUTE', x[2]), .078); st = mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'MULTIPLY', x[0], 7.)), .28); tn = attn(t, 'tint', 'Color'); c = mixc(t, mth(t, 'MULTIPLY', st, .9), (.64, .62, .57), tn); t.links.new(c, b.inputs['Base Color']); S.o = mesh('beds', np.tile(v, (nb, 1)), (T[None] + (np.arange(nb) * len(v))[:, None, None]).reshape(-1, 3), m, True); attr(S.o, 'X0', np.tile(v, (nb, 1)), 'FLOAT_VECTOR'); cs = np.array([(.10, .25, .55), (.55, .10, .12), (.12, .40, .38), (.45, .45, .48), (.60, .38, .08)]); tc = cs[g.integers(0, 5, nb)]; a = S.o.data.attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[np.repeat(tc, len(v), 0), np.ones(nb * len(v))].astype('f4').ravel()); S.i0 = S.L[0][0]
    def go(S, q, t, sp): R = sim('beds'); f = lambda tt: np.einsum('vk,bkc->bvc', S.w, R.x(tt).reshape(-1, 18, 3), optimize=True).reshape(-1, 3); a, b = f(t - sp / 2), f(t + sp / 2); setco(S.o, (a + b) / 2); attr(S.o, 'velocity', (b - a) * FPS, 'FLOAT_VECTOR')
def fuse(y): return np.where(y > 20, 3.25 * np.sqrt(np.clip(1 - ((y - 20) / 12.8) ** 2.2, 0, 1)), np.where(y < -8, 3.25 * np.clip(1 - ((-8 - y) / 32) ** 1.7, .06, 1), 3.25))
def tubef(y, n): r = fuse(y); z = 3.45 + np.where(y < -8, (3.25 - r) * .75, 0); a = np.arange(n) / n * 2 * np.pi; P = np.stack([r[:, None] * np.sin(a), np.repeat(y[:, None], n, 1), z[:, None] + r[:, None] * np.cos(a)], -1); I = np.arange(len(y) * n).reshape(len(y), n); Q = np.roll(I, -1, 1); return P.reshape(-1, 3), np.stack([I[:-1], Q[:-1], Q[1:], I[1:]], -1).reshape(-1, 4)
class Airport(Place):
    def build(S):
        g = S.g; J.sky(48, 150, .10); land('apronl', (.06, .13, .03), (.14, .20, .05)); m, t, b = mat('apr', rough=.8); x = sep(t, nd(t, 'ShaderNodeNewGeometry').outputs['Position']); jt = mth(t, 'MAXIMUM', *[mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'DIVIDE', x[i], 7.5)), .012) for i in (0, 1)]); t.links.new(mixc(t, jt, ramp(t, noise(t, .25, 9., .62), [(.3, (.30, .295, .28)), (.7, (.42, .41, .39))]), (.12, .12, .12)), b.inputs['Base Color']); boxes('ap', [(60, 0, -.30)], [(560, 420, .5)], m); tracks(); yl = M_('yl', (.80, .52, .02), .6); boxes('tl', [(0, s * 110, -.045) for s in (-1, 1)], [(.35, 200, .01)] * 2, yl); boxes('tl2', [(60, y, -.044) for y in (-60, 60)], [(560, .35, .01)] * 2, yl)
        fa = J.facade('term', (.62, .63, .64), (.05, .11, .15), 3.2, 5., .92, .74); boxes('terminal', [(80, 190, 8), (-120, 196, 7)], [(210, 34, 17), (120, 30, 14)], fa); boxes('trf', [(80, 188, 17.2), (-120, 194, 14.6)], [(220, 44, 1.2), (128, 38, 1.2)], M_('wht', (.85, .85, .82), .5)); cyl((-40, 170, 0), (-40, 170, 42), 4.2, M_('cnc', (.55, .54, .51), .85), 32); lathe('ctw', [(0, 42), (6, 42), (8.2, 46), (7.4, 51), (0, 51)], M_('dkglass', (.012, .018, .025), .06, spec=1.), 24, (-40, 170, 0)); lathe('ctr', [(0, 51), (8.4, 51), (8.4, 52), (0, 53)], M_('wht', None), 24, (-40, 170, 0))
        J.far(g, 700, 1700, 200, (15, 70), name='cfar', clear=lambda x, y: abs(y) < 60); forest(scat(g, 700, (-900, 1100), (-700, 700), lambda X, Y: (abs(Y) < 230) & (X > -240) & (X < 360) | (abs(Y) < 20)), g, (6, 12)); ridge('hillB', (.10, .17, .19), 4200, 420, 9, n=110)
        # ---- the 747, drawn finely and carried by the simulated sheet
        def liv():
            m, t, b = mat('livery', rough=.25, coat=.7); x = sep(t, attn(t, 'X0')); z = x[2]; y = x[1]; bf = nd(t, 'ShaderNodeNewGeometry').outputs['Backfacing']; A = lambda *a: mth(t, 'MULTIPLY', *a); lt = lambda a, b_: mth(t, 'LESS_THAN', a, b_); ab = lambda a, c: mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', a, c)); body = lt(ab(y, 0.), 29.5); sd = mth(t, 'GREATER_THAN', mth(t, 'ABSOLUTE', x[0]), 1.2)
            win = A(A(lt(ab(z, 4.35), .17), lt(ab(mth(t, 'FRACT', mth(t, 'DIVIDE', y, .55)), .5), .22)), A(body, sd)); up = A(A(lt(ab(z, 6.05), .15), lt(ab(mth(t, 'FRACT', mth(t, 'DIVIDE', y, .55)), .5), .22)), lt(ab(y, 16.), 8.)); ck = A(lt(ab(z, 5.75), .34), mth(t, 'GREATER_THAN', y, 26.6)); sp = lt(ab(z, 3.55), .30); be = lt(z, 2.1); tl = lt(y, -26.5); c = mixc(t, sp, (.84, .84, .82), (.70, .05, .03)); c = mixc(t, be, c, (.46, .48, .50)); c = mixc(t, tl, c, (.70, .05, .03)); c = mixc(t, mth(t, 'MAXIMUM', mth(t, 'MAXIMUM', win, up), ck), c, (.012, .018, .025)); c = mixc(t, bf, c, (.30, .33, .20)); t.links.new(c, b.inputs['Base Color']); return m
        lv = liv(); al, t, b = mat('alw', rough=.35, metal=.5); t.links.new(mixc(t, nd(t, 'ShaderNodeNewGeometry').outputs['Backfacing'], (.62, .64, .67), (.40, .41, .38)), b.inputs['Base Color']); y = np.r_[np.arange(-39.9, 32., .27), np.linspace(32.05, 32.79, 9)]; V, F = tubef(y, 88); S.B = [Bound('jet', 'jet', V, F, np.zeros(len(F), int), [lv], [0])]; VV, FF, MI, o = [], [], [], 0
        def surf(f, nu, nv): 
            u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv), indexing='ij'); P = f(u.ravel(), v.ravel()); I = np.arange(nu * nv).reshape(nu, nv); return P, np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
        for s_ in (-1, 1):
            for up in (0, 1):
                def f(u, v): ch = 14.5 * (1 - u) + 4. * u; ye = 7 - 24 * u; return np.stack([s_ * (2.6 + 29.5 * u), ye - ch * v, 3.45 - 1.7 + 2.6 * u + (up - .5) * 2 * (.95 * (1 - u) + .18 * u) * np.sqrt(np.clip(np.sin(np.pi * v ** .7), 0, 1))], 1)
                P, Q = surf(f, 110, 46); VV.append(P); FF.append((Q if (up == 1) == (s_ == 1) else Q[:, ::-1]) + o); o += len(P)
        S.B.append(Bound('jet', 'jet', np.concatenate(VV), np.concatenate(FF), np.zeros(sum(map(len, FF)), int), [al], [2, 3])); VV, FF, o = [], [], 0
        for f in [lambda u, v, s_=s_: np.stack([s_ * (.6 + 10 * u), -29 - 6 * u - (7. * (1 - u) + 2.4 * u) * v, 5.05 + 1. * u], 1) for s_ in (-1, 1)] + [lambda u, v: np.stack([0 * u, -25 - 9 * u - (10. * (1 - u) + 4 * u) * v, 5.85 + 10.5 * u], 1)]: P, Q = surf(f, 40, 30); VV.append(P); FF.append(Q + o); o += len(P)
        tm, t, b = mat('tailm', rough=.3, coat=.6); z = sep(t, attn(t, 'X0')); t.links.new(mixc(t, mth(t, 'GREATER_THAN', z[2], 6.1), (.62, .64, .66), (.70, .05, .03)), b.inputs['Base Color']); S.B.append(Bound('jet', 'jet', np.concatenate(VV), np.concatenate(FF), np.zeros(sum(map(len, FF)), int), [tm], [4]))
        S.fl = Sheet('jet', 'jet', [M_('flr', (.10, .14, .24), .9)], 0., None, [1]); nac = [(.0, -2.6), (.55, -2.6), (.75, -1.6), (1.12, -.9), (1.25, .4), (1.22, 1.9), (1.12, 2.55), (1.02, 2.6), (.98, 2.3), (.98, 1.7), (.25, 1.7), (.22, 2.0), (0, 2.25)]; T = []
        for i in range(4): o = lathe('nac', nac, M_('nacm', (.80, .80, .79), .25, coat=.6), 40); d = lathe('fan', [(.24, 1.72), (.97, 1.72)], M_('fanm', (.05, .05, .055), .35, metal=.8), 40); q = merge([o, d], 'nac'); q.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); T.append(q)
        S.en = Cage('jet', [a for a, b in sim('jet').meta['engine']], (4, 7, 4), (2.2, 5.2, 2.2), T)
    def go(S, q, t, sp): [b.put(t, sp) for b in S.B]; S.fl.go(t, sp); S.en.put(t, sp)
class Jelly(Place):
    def build(S):
        from skimage.measure import marching_cubes; S.mc = marching_cubes; g = S.g; J.sky(38, 235, .10); land('grassj', (.05, .14, .02), (.13, .23, .04), (.20, .29, .07)); tracks(); near = lambda X, Y: abs(Y) < 24; forest(scat(g, 900, (-900, 1100), (-700, 700), near), g, (6, 12)); ridge('hillA', (.05, .13, .05), 2000, 300, 13, n=110, col2=(.09, .19, .07)); ridge('hillB', (.10, .17, .22), 4200, 700, 21, n=110, snow=(.8, .83, .88))
        m, t, b = mat('jelly', (.80, .015, .06), .06, coat=1.); b.inputs['IOR'].default_value = 1.36; b.inputs['Transmission Weight'].default_value = .55; b.inputs['Subsurface Weight'].default_value = .0; lw = nd(t, 'ShaderNodeLayerWeight'); lw.inputs[0].default_value = .3; t.links.new(mixc(t, lw.outputs[1], (.90, .03, .10), (.60, .005, .03)), b.inputs['Base Color']); S.m = m; S.o = None; n = (81, 17, 9); I = np.arange(np.prod(n)).reshape(n); S.c = np.stack([I[a:n[0] - 1 + a, b_:n[1] - 1 + b_, c:n[2] - 1 + c].ravel() for a in (0, 1) for b_ in (0, 1) for c in (0, 1)], 1); u = (np.arange(4) + .5) / 4; A = np.stack(np.meshgrid(u, u, u, indexing='ij'), -1).reshape(-1, 3); S.w = np.stack([(A[:, 0] if a else 1 - A[:, 0]) * (A[:, 1] if b_ else 1 - A[:, 1]) * (A[:, 2] if c else 1 - A[:, 2]) for a in (0, 1) for b_ in (0, 1) for c in (0, 1)], 1); S.ed = [(0, 1), (0, 2), (0, 4), (7, 6), (7, 5), (7, 3), (1, 3), (1, 5), (2, 3), (2, 6), (4, 5), (4, 6)]
        boxes('pool', [(25, s * 5.6, -.05) for s in (-1, 1)], [(51, .9, .55)] * 2, M_('tile', (.55, .72, .78), .3)); boxes('poole', [(25, s * 6.6, -.12) for s in (-1, 1)], [(56, 1.6, .5)] * 2, M_('tilew', (.80, .80, .77), .5))
    def go(S, q, t, sp):
        import scipy.ndimage as ndi
        if q.get('notjelly'):
            if S.o: drop(S.o); S.o = None
            return
        R = sim('jelly'); X = R.x(t); d = (R.x(t + .01) - R.x(t - .01)) / .02; C = X[S.c]; ok = np.ones(len(C), bool)
        for a, b in S.ed: ok &= np.linalg.norm(C[:, a] - C[:, b], axis=1) < .625 * 1.95
        P = np.einsum('sk,ckx->csx', S.w, C[ok]).reshape(-1, 3); P = np.concatenate([P, X]); f = R.fr(t); P = P[(P[:, 0] > f - 45) & (abs(P[:, 1]) < 26)]; h = .17; lo = P.min(0) - 1.; lo[2] = -.6; nn = ((P.max(0) + 1. - lo) / h).astype(int); q_ = (P - lo) / h - .5; D = np.zeros(nn, 'f4'); i = np.floor(q_).astype(int); fr = q_ - i
        for a in (0, 1):
            for b in (0, 1):
                for c in (0, 1): np.add.at(D, (i[:, 0] + a, i[:, 1] + b, i[:, 2] + c), ((fr[:, 0] if a else 1 - fr[:, 0]) * (fr[:, 1] if b else 1 - fr[:, 1]) * (fr[:, 2] if c else 1 - fr[:, 2])).astype('f4'))
        D = ndi.gaussian_filter(np.minimum(D * (h / .156) ** 0, 1.6), .9); V, F, *_ = S.mc(D, .42); V = lo + (V + .5) * h
        for _ in range(2): pass
        S.o and drop(S.o); S.o = mesh('jelly', V, F[:, ::-1], S.m, True); k = cKDTree(X).query(V, 4, workers=1)[1]; attr(S.o, 'velocity', d[k].mean(1) * sp * FPS, 'FLOAT_VECTOR')
