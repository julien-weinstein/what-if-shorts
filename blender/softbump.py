# #188 v2: What if speed bumps kept getting taller?  Same car, 100 km/h, same bump shape (length = 4 x height): 15 cm, 30 cm, 1 m, 3 m, 12 m; then the 12 m one at 300 km/h.
# Everything the car does comes from the 3D soft-body simulation (softcar.py, tested on known crashes): run softbump_sim.py 0..5 first. Every attempt plays at normal speed, start to finish.
# Results: 0.1 / 1.4 / 7.5 / 8.2 m up, 12 m = driven over, 300 km/h = ~50 m up. Dust, glass bits and the judges are set dressing.
import numpy as np, math, sys; sys.path[:0] = ['blender']; import softcar as SC
try: from bkit import *; import bpy
except ImportError: pass
FPS = 30; SET = dict(bounces=3, blur=.7); CG = .52; WR = .32; WB = 1.3; CAR = SC.build(); NN = CAR['n']
# name, height, km/h, sim start, sim end, cards, cards go up at sim s, judges (x, y) relative to the car at the end
ATT = [('a', .15, 100, -.22, 1.45, '111', .75), ('b', .3, 100, -.25, 5.0, '556', 4.2), ('c', 1., 100, -.30, 4.75, '788', 3.75), ('d', 3., 100, -.30, 5.35, '998', 4.75), ('e', 12., 100, -.35, 6.7, '000', 6.0), ('f', 12., 300, -.65, 9.3, 'XXX', 8.1)]
T0 = np.cumsum([0] + [a[4] - a[3] for a in ATT]); DUR = float(T0[-1]); N = int(round(DUR * FPS))
def seg(t): k = int(np.clip(np.searchsorted(T0, t, 'right') - 1, 0, len(ATT) - 1)); return k, t - T0[k]
def tau(k, u): return ATT[k][3] + u     # real time, always
def _load(k): Z = np.load(f'out/bl/soft/{ATT[k][0]}.npz'); w = lambda P: np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1); return dict(X=w(Z['X']), A=Z['A'], W=np.concatenate([w(Z['W'][..., :3]), Z['W'][..., 3:]], -1), dt=float(Z['dt']), cm=w(Z['cm']), up=w(Z['up']), fw=w(Z['fw']))
def at(k, q, key):   # state at sim time q; before the run starts the car simply drives in at constant speed
    R = RUN(k); a = R[key]; s = min(max(q, 0) / R['dt'], len(a) - 1.001); i = int(s); v = a[i] * (1 - (s - i)) + a[i + 1] * (s - i); d = ATT[k][2] / 3.6 * min(q, 0.); return v + d / WR if key == 'A' else v + np.array([0, d, 0]) if key in ('X', 'cm') else v
def RUN(k):
    if k not in CACHE: CACHE[k] = _load(k)
    return CACHE[k]
CACHE = {}; e3 = lambda x: (lambda u: u * u * (3 - 2 * u))(float(np.clip(x, 0, 1)))
def _cen(k):   # camera follows a smoothed car
    g = np.arange(-.8, ATT[k][4] - ATT[k][3] + .8, 1 / 60.); P = np.array([at(k, tau(k, u), 'cm') for u in g]); m = 24; w = np.exp(-(np.arange(-m, m + 1) / (10. if k < 5 else 5.)) ** 2); return g, np.stack([np.convolve(np.pad(P[:, c], m, 'edge'), w / w.sum(), 'valid') for c in range(3)], 1)
CEN = [_cen(k) for k in range(len(ATT))]
CUR = [None]   # attempt being rendered, so motion blur never reaches across a cut
def camera(i):
    k, u = seg(i / FPS) if CUR[0] is None else (CUR[0], i / FPS - T0[CUR[0]]); g, C = CEN[k]; x, y, z = [float(np.interp(u, g, C[:, c])) for c in range(3)]; z -= CG; q = tau(k, u); D_ = ATT[k][4] - ATT[k][3]; end = e3((u - (D_ - 1.7)) / 1.2); p = u / D_; fly = 0.; ly = 0.
    if k == 0: D = 10.2; off = 4.5 - 3.5 * p; h = 1.1 + .5 * p; tz = .9
    if k == 1: D = 13.5 - 1. * end; off = 5. - 4 * p; h = 1.5 + 2.6 * e3((q - 2.) / 2.); tz = .9 + .6 * z
    if k == 2: D = 16. - 2 * end; off = -6 + 7 * p; h = 2.0 + 2.6 * end + .25 * z; tz = 1.2 + .7 * z
    if k == 3: D = 20. - 6 * end; off = 8 - 7 * p; h = 3.0 + 1.5 * end + .3 * z; tz = 1.5 + .7 * z - .3 * end
    if k == 4: D = 48. - 30 * e3((q - 4.6) / 1.5); off = 8 - 7 * p; h = 6. + .95 * z - 2.2 * end; tz = 4.4 + .45 * z - 3. * end; ly = (3. + 6 * (1 - e3((u - .5) / 1.6))) * (1 - e3((q - 4.8) / 1.2))
    if k == 5: fly = e3((q - .1) / .8) * (1 - e3((q - 5.2) / 1.2)); D = 36. * (1 - e3((q + .1) / .7)) + 14.; off = 5 - 4 * end; h = (3.4 + 6 * (1 - e3(q / .7))) * (1 - fly) + (z + 5.5) * fly + 1. * end; tz = (1.2 + (.5 if q < 2 else .97) * z + 2.6 * (1 - e3(q / .7))) * (1 - fly) + (z + .2) * fly
    sh = 0.
    for ev in EV[k]: p = (q - ev[0]); sh += (.10 if D < 30 else .18) * math.exp(-p * 6) * (p > 0) * ev[1]
    s = np.array([math.sin(u * 43), math.sin(u * 37 + 2), math.sin(u * 51 + 1)]) * sh; return dict(eye=np.array([x + D, y + off, max(.5, h)]) + s, tgt=np.array([x, y + ly, tz + (.085 * D if k < 5 else .085 * D * (1 - fly))]) + s * .6, fov=50)
def _events(k):   # hard knocks: (sim s, strength 0-1, point touching the ground)
    R = RUN(k); dt = R['dt']; v = np.gradient(R['cm'], dt, axis=0); w = int(.05 / dt); L = []
    dv = np.linalg.norm(v[w:] - v[:-w] + np.array([0, 0, 9.81 * .05]), axis=1)
    for j in range(1, len(dv) - 1):
        if dv[j] > 2.2 and dv[j] >= dv[max(0, j - w):j + w].max() and (not L or j * dt + .02 - L[-1][0] > .3): X = R['X'][j + w // 2][:NN]; n = X[np.argsort(X[:, 2] - .15 * X[:, 1] * (j * dt < .4))[:12]].mean(0); L.append((j * dt + .01, float(np.clip(dv[j] / 13., .2, 1)), n))
    return L
EV = [_events(k) for k in range(len(ATT))]; NB = 40
def strut(p, q_, r, m): p, q_ = np.array(p, float), np.array(q_, float); d = q_ - p; L = np.linalg.norm(d); o = lathe('st', [(0, 0), (r, 0), (r, L), (0, L)], m, 10); o.data.transform(Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); o.data.transform(__import__('mathutils').Matrix.Translation(p)); return o
def skinned(o):   # freeze modifiers, slice into small faces, and tie every vertex to the 14 nearest points of the simulated frame
    import bmesh, jsets as J; q = J.solid(o) if o.modifiers else o; q.parent = None; bm = bmesh.new(); bm.from_mesh(q.data)
    for ax, st, lim in ((1, .13, 2.2), (2, .11, 1.6), (0, .28, .9)):
        for c in np.arange(-lim, lim, st): n = [0, 0, 0]; n[ax] = 1; p = [0, 0, 0]; p[ax] = c + .013; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=n)
    bm.to_mesh(q.data); bm.free(); v = np.empty(len(q.data.vertices) * 3, 'f4'); q.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); P = np.stack([-CAR['P'][:NN, 1], CAR['P'][:NN, 0], CAR['P'][:NN, 2]], 1); W = np.zeros((len(v), 14)); ID = np.zeros((len(v), 14), int)
    for a in range(len(v)):    # weights that reproduce any shift, turn or stretch exactly (moving least squares)
        e = P - v[a]; d2 = (e * e).sum(1); i = np.argpartition(d2, 14)[:14]; w = np.exp(-d2[i] / .30 ** 2) + 1e-4; B = np.concatenate([np.ones((14, 1)), e[i]], 1); M = (B * w[:, None]).T @ B + np.diag([0, 1e-3, 1e-3, 1e-3]) * w.sum() * .05; W[a] = np.linalg.solve(M, (B * w[:, None]).T)[0]; W[a] /= W[a].sum(); ID[a] = i
    return q, ID, W.astype('f4')
def build():
    global BODY, WH, DV, BM, BUMP, BITS, JD, CARD, FOLK
    import sys; sys.path[:0] = ['long/any-height', 'long/no-friction']; import jsets as J; from mathutils import Matrix; J.sky(40, 60, .115); g = np.random.default_rng(5); M_ = J.M_
    J.ground('lawn', (.07, .15, .025), (.16, .25, .05), 1.2, (3000, 3000), z=-.01); am, at_, ab = mat('asph', rough=.8); at_.links.new(ramp(at_, noise(at_, 1.1, 10., .62), [(.32, (.085, .083, .082)), (.7, (.155, .15, .148))]), ab.inputs['Base Color']); boxes('road', [(0, 0, -.25)], [(8.4, 1200, .5)], am)
    wt, wk = M_('paint_w', (.74, .73, .68), .7), M_('walk', (.46, .44, .40), .9); boxes('walk', [(s * 5.5, 0, -.05 if s < 0 else -.16) for s in (-1, 1)], [(2.4, 1200, .34)] * 2, wk); boxes('kerb', [(s * 4.26, 0, -.04 if s < 0 else -.158) for s in (-1, 1)], [(.14, 1200, .34)] * 2, M_('kerb', (.62, .60, .55), .8))
    boxes('dash', [(0, y, .004) for y in np.arange(-240, 360, 4.)], [(.14, 1.9, .008)] * 150, wt); before = set(bpy.data.objects)
    J.houses(-17, 0, 120, 1, g, hs=(5.6, 9)); J.houses(-52, 0, 120, 1, g, hs=(7, 12)); J.houses(-92, 0, 120, 1, g, hs=(9, 18)); J.houses(-140, 0, 120, 1, g, hs=(12, 30)); pole = M_('pole', (.10, .11, .12), .4)
    for y in np.arange(5, 120, 10.): J.tree((-9.6, y + g.uniform(-1.5, 1.5), 0), g.uniform(4.2, 6.6), g)
    for y in np.arange(5, 120, 17.): J.tree((-38 + g.uniform(-3, 3), y, 0), g.uniform(5, 8), g); J.tree((-75 + g.uniform(-3, 3), y + 6, 0), g.uniform(5, 8), g)
    boxes('hedge', [(-11.9, y, .5) for y in np.arange(1.5, 120, 12.)], [(.9, 8.6, 1.0)] * 10, M_('hedge', (.05, .14, .03), .9)); boxes('lamp', [(-6.6, y, 2.6) for y in np.arange(12, 120, 30.)] + [(-5.9, y, 5.2) for y in np.arange(12, 120, 30.)], [(.1, .1, 5.2)] * 4 + [(1.5, .12, .1)] * 4, pole)
    boxes('streets', [(-31, 60, .01), (-68, 60, .01), (-116, 60, .01)], [(7, 120, .03)] * 3, am); c = bpy.data.collections.new('tile')
    for o in set(bpy.data.objects) - before: [q_.objects.unlink(o) for q_ in list(o.users_collection)]; c.objects.link(o)
    for k in range(-3, 4): e = link(bpy.data.objects.new(f'tile{k}', None)); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = (0, k * 120., 0)
    J.hills(); BUMP = {}
    for h in sorted({a[1] for a in ATT}):   # cosine bump, solid sides, yellow and black
        L = 4 * h; y = np.linspace(-L / 2, L / 2, 81); z = h * np.cos(np.pi * y / L); n = 81; v = np.concatenate([np.stack([np.full(n, s * 4.18), y, zz + .004], 1) for s in (-1, 1) for zz in (z, z * 0 - .02)]); i = np.arange(n - 1); F = lambda a, b: np.stack([a + i, a + i + 1, b + i + 1, b + i], 1)
        bm, bt, bb = mat(f'bump{h}', rough=.55); gg = nd(bt, 'ShaderNodeTexCoord'); sp = nd(bt, 'ShaderNodeSeparateXYZ'); bt.links.new(gg.outputs['Object'], sp.inputs[0]); per = max(.5, min(4.2, h * 1.6)); st = J.mth(bt, 'LESS_THAN', J.mth(bt, 'FRACT', J.mth(bt, 'DIVIDE', J.mth(bt, 'ADD', sp.outputs[1], J.mth(bt, 'ADD', J.mth(bt, 'MULTIPLY', sp.outputs[2], .5), J.mth(bt, 'MULTIPLY', J.mth(bt, 'ABSOLUTE', sp.outputs[0]), .5))), per)), .42)
        bt.links.new(J.mixc(bt, st, (.74, .44, .015), (.03, .03, .032)), bb.inputs['Base Color']); BUMP[h] = mesh(f'bmp{h}', v, np.concatenate([F(0, 2 * n), F(n, 0), F(2 * n, 3 * n)]), bm)
    # ---- the car (nose towards +y, z = 0 is the road)
    paint = mat('cpaint', (.72, .035, .02), .22, coat=1.)[0]; gl = M_('dkglass', (.012, .018, .025), .06, spec=1.); rub = M_('rubber', (.018, .018, .018), .8); al = M_('alu', (.62, .62, .64), .28, metal=1.); blk = M_('trimk', (.02, .02, .022), .5); B = []
    prof = [(-2.02, .30, .82), (-2.12, .52, .86), (-2.08, .90, .86), (-1.96, 1.00, .82), (.95, .99, .83), (1.72, .84, .82), (2.02, .70, .80), (2.10, .48, .82), (2.02, .27, .78), (0, .22, .80)]; n = len(prof); v = np.array([(s * w, y, z) for y, z, w in prof for s in (-1, 1)]); fs = [(2 * a, 2 * a + 1, 2 * ((a + 1) % n) + 1, 2 * ((a + 1) % n)) for a in range(n)]
    m = bpy.data.meshes.new('cb'); m.from_pydata([tuple(p) for p in v], [], [tuple(int(j) for j in reversed(f)) for f in fs] + [tuple(2 * a for a in range(n)), tuple(2 * a + 1 for a in reversed(range(n)))]); m.materials.append(paint); body = link(bpy.data.objects.new('cb', m)); import bmesh; bmm = bmesh.new(); bmm.from_mesh(m); bmesh.ops.recalc_face_normals(bmm, faces=bmm.faces); bmm.to_mesh(m); bmm.free()
    bev(body, .085, 5); body.modifiers['b'].harden_normals = True
    for s in (-1, 1):
        for y in (-WB, WB): cut = lathe('cut', [(0, -.32), (.395, -.32), (.395, .32), (0, .32)], blk, 48); cut.data.transform(Matrix.Translation((s * .80, y, .335)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); bo = body.modifiers.new('x', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'; cut.hide_render = cut.hide_viewport = True
    B.append(body); cab = [(-1.98, .97, .77), (-1.62, 1.44, .62), (.02, 1.47, .62), (.98, .96, .77)]; v = np.array([(s * w, y, z) for y, z, w in cab for s in (-1, 1)]); o = mesh('cab', v, np.array([(0, 1, 3, 2), (4, 5, 7, 6), (0, 2, 4, 6), (1, 7, 5, 3), (2, 3, 5, 4)]), gl); bev(o, .05, 3); B.append(o)
    A = lambda c_, s_, m_, b_=0., seg=3: B.append(J.bx('p', c_, s_, m_, b_, seg)); A((0, -.80, 1.47), (1.22, 1.72, .07), paint, .03)
    for s in (-1, 1):
        for p, q_ in (((s * .775, .98, .97), (s * .625, .03, 1.455)), ((s * .775, -1.97, .97), (s * .625, -1.60, 1.43)), ((s * .765, -.55, .97), (s * .63, -.55, 1.45)), ((s * .625, .03, 1.455), (s * .625, -1.6, 1.44))): B.append(strut(p, q_, .035, paint if p[1] != -.55 else blk))
        A((s * .60, 2.06, .66), (.36, .10, .15), M_('head', (.95, .95, .9), .1, emit=1.5), .04); A((s * .62, -2.09, .78), (.34, .08, .16), M_('tail', (.65, .01, .01), .2, emit=.6), .03); A((s * .93, .62, 1.03), (.20, .12, .13), paint, .04); A((s * .865, -.75, .80), (.03, .17, .035), al, .01)
        for y in (.42, -.55, -1.42 + .2): A((s * .862, y, .66), (.012, .012, .50), blk)
        A((s * .83, 0, .30), (.10, 1.75, .12), blk, .03)
    A((0, 2.09, .47), (1.0, .06, .16), blk, .03); A((0, 2.12, .60), (.40, .02, .09), al, .01); A((0, -2.12, .60), (.46, .02, .11), wt, .005); A((0, -.1, .265), (1.3, 3.4, .17), blk)
    BODY = link(bpy.data.objects.new('BODY', None)); [setattr(o, 'parent', BODY) for o in B]; WH, RB = [], []
    ty = [(.215, -.095), (.29, -.105), (.312, -.085), (.32, -.05), (.32, .05), (.312, .085), (.29, .105), (.215, .095)]; rm = [(0, -.03), (.03, -.03), (.03, .06), (.0, .06)]
    for y in (WB, -WB):
        for s in (-1, 1):
            e = link(bpy.data.objects.new('W', None)); rot = Matrix.Rotation(math.pi / 2 * s, 4, 'Y'); L = [lathe('ty', ty, rub, 56), lathe('rim', [(.215, -.10), (.225, -.10), (.215, .02), (.205, .085), (.222, .095), (.222, .10), (.20, .10), (.19, .0), (.19, -.10)], al, 48), lathe('hub', [(0, .07), (.05, .07), (.055, .0), (0, .0)], al, 24), lathe('disc', [(0, -.03), (.15, -.03), (.15, -.015), (0, -.015)], pole, 40)]
            for a in range(5): o = J.bx('sp', (0, .12, .055), (.055, .17, .03), al, .01); o.data.transform(Matrix.Rotation(a * 2 * math.pi / 5, 4, 'Z')); L.append(o)
            for a in range(28): o = J.bx('tr', (0, .3205, 0), (.17, .004, .02), M_('groove', (.006, .006, .006), .9)); o.data.transform(Matrix.Rotation(a * 2 * math.pi / 28, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Identity(4)); 
            for o in L: o.data.transform(rot); o.parent = e
            WH.append((e, s * .76, y)); RB.append(L[0])
    DV = []; r_ = np.random.default_rng(8); ph = r_.uniform(0, 6.28, (9, 1)); fq = r_.normal(0, 11., (9, 3))
    for o in list(B):
        q, ID, W = skinned(o); v = np.empty(len(q.data.vertices) * 3, 'f4'); q.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); DV.append((q, ID, W, np.stack([sum(np.sin(v @ fq[3 * a + b] + ph[3 * a + b]) for b in range(3)) / 3 for a in range(3)], 1).astype('f4')))
    BODY.hide_render = True
    BM = CAR['I'][CAR['typ'] == 0]
    # flying bits: paint, trim and glass
    r = np.random.default_rng(3); n = NB * 8; BITS = [boxes(f'bits{j}', np.zeros((n, 3)), np.ones((n, 3)), m) for j, m in enumerate((paint, M_('glassbit', (.55, .75, .80), .08, spec=1.), blk))]
    # three judges and their cards, two bystanders
    JD = []; tb = [J.bx('tab', (0, 0, .74), (.7, 3.5, .06), wt, .01), J.bx('tabf', (.33, 0, .38), (.03, 3.4, .7), M_('cloth', (.05, .25, .55), .8))]; cols = [(.05, .30, .55), (.75, .45, .04), (.45, .10, .40)]
    for j in range(3): JD.append([person(f'jd{j}{s}', M_(f'jm{j}', cols[j], .7), yaw=-90, arm=a) for s, a in ((0, (22, 22)), (1, (168, 168)))])
    JD.append(tb); CARD = {}
    for ch in '0156789X':
        for j in range(3): s_ = '10' if ch == 'X' else ch; b = J.bx('cd', (0, 0, 0), (.04, .86, .86), wt, .02); t_ = J.text3(s_, .74 if len(s_) == 1 else .60, (0, 0, 0), (math.pi / 2, 0, math.pi / 2), M_('ink', (.02, .02, .03), .6)); CARD[ch, j] = (b, t_)
    FOLK = [[person(f'fk{j}{s}', M_(f'fm{j}', [(.10, .40, .30), (.65, .15, .12)][j], .7), yaw=-90, arm=a) for s, a in ((0, (15, 15)), (1, (150, 160)))] for j in range(2)]
WMAP = (0, 1, 2, 3)
def SPIN(k, w, le):   # a forward direction square to the axle, following the car
    from mathutils import Vector; f = Vector(at(k, tau(k, 0) if CURQ[0] is None else CURQ[0], 'fw')); f -= le * f.dot(le); return f.normalized() if f.length > .05 else le.orthogonal().normalized()
CURQ = [None]
def frame(i):
    from mathutils import Matrix, Vector; t = i / FPS; k, u = seg(t); CUR[0] = k; q = tau(k, u); n_, h, kmh, qa, qe, cs, tc = ATT[k]; CURQ[0] = q; far_ = np.array([0, 0, -500.]); R = RUN(k)
    X = at(k, q, 'X'); X2 = at(k, q + .004, 'X'); X1 = at(k, q - .004, 'X'); vel = (X2 - X1) / .008 * .5      # half: a film frame is two scene frames
    L = np.linalg.norm(X[BM[:, 0]] - X[BM[:, 1]], axis=1); L0 = CAR['L'][CAR['typ'] == 0]; e = np.abs(L / L0 - 1); sn = np.zeros(NN); cn = np.zeros(NN); np.add.at(sn, BM[:, 0], e); np.add.at(sn, BM[:, 1], e); np.add.at(cn, BM[:, 0], 1); np.add.at(cn, BM[:, 1], 1); sn = np.clip(sn / cn - .015, 0, .5)    # how crumpled the metal is around each point
    for o, ID, W, cr in DV: p = (X[ID] * W[..., None]).sum(1) + cr * np.minimum((sn[ID] * np.abs(W)).sum(1), .35)[:, None] * .16; p[:, 2] = np.where(np.abs(p[:, 1]) > 2 * h, np.maximum(p[:, 2], .006), p[:, 2]); setco(o, p); attr(o, 'velocity', (vel[ID] * W[..., None]).sum(1).astype('f4'), 'FLOAT_VECTOR')
    for e, *_ in WH: e.animation_data_clear()
    for d, fr in ((-.5, i * 2), (.5, i * 2 + 2)):
        XX, A, Wx = at(k, q + d / FPS, 'X'), at(k, q + d / FPS, 'A'), at(k, q + d / FPS, 'W')
        for (e, xx, wy), w in zip(WH, WMAP):
            le = Vector(Wx[w, :3]).normalized(); a = le.cross(Vector((0, 0, 1))); a = a.normalized() if a.length > .05 else Vector((0, 1, 0)); f_ = SPIN(k, w, le); M = Matrix((-le, f_, (-le).cross(f_))).transposed(); rot = M @ Matrix.Rotation(-float(A[w]), 3, 'X'); e.rotation_mode = 'QUATERNION'; qn = rot.to_quaternion()
            if d > 0 and qn.dot(e.rotation_quaternion) < 0: qn = -qn
            e.location = XX[NN + w]; e.rotation_quaternion = qn; e.keyframe_insert('location', frame=fr); e.keyframe_insert('rotation_quaternion', frame=fr)
    for e, *_ in WH:
        for fc in e.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    for hh, o in BUMP.items(): o.hide_render = hh != h
    up = q > tc; ce = at(k, qe - .05, 'cm'); lawn = ce[0] > 5; jx, jy, jz = (ce[0] - 5.2, ce[1] + 1.6, .0) if lawn else (-5.9, ce[1] + 1.5, .12)
    for j in range(3):
        for s in (0, 1): o = JD[j][s]; o.location = (jx, jy + (j - 1) * 1.12, jz); o.hide_render = s != int(up)
        a = e3((q - tc) / .12)
        for (ch, jj), (b, t_) in CARD.items():
            if jj == j: on = up and ch == cs[j]; b.hide_render = t_.hide_render = not on; b.location = (jx + .15, jy + (j - 1) * 1.12, 1.5 + 1.05 * a); t_.location = (jx + .18, jy + (j - 1) * 1.12, 1.5 + 1.05 * a)
    for o in JD[3]: o.location = (jx + .7, jy, jz)
    for j in range(2):
        for s in (0, 1): o = FOLK[j][s]; o.location = (-5.3 - .5 * j, -2 * h - 1.2 - 1.1 * j, .12); o.hide_render = s != int(q > .12 and k > 0)
    for m, o in enumerate(BITS):   # ballistic bits thrown out at each crunch
        P = np.tile(far_, (NB * 8 * 8, 1)).reshape(-1, 8, 3)
        for ei, ev in enumerate(EV[k][:4] + [e for e in EV[k][1:2] * 4 if k == 5]):   # the 50 m fall throws five times as much
            p = q - ev[0]
            if not 0 < p < 6: continue
            g = np.random.default_rng(100 * k + 10 * ei + m); n = int(NB * ev[1]); c = at(k, ev[0], 'cm'); c2 = at(k, ev[0] + .05, 'cm'); vx, vy = (c2 - c)[:2] / .05; v0 = np.stack([vx * .8 + g.normal(0, 3.2, n), vy * g.uniform(.3, 1.05, n) + g.normal(0, 2, n), g.uniform(1, 8, n)], 1); x0 = ev[2] + np.stack([g.uniform(-.8, .8, n), g.uniform(-.5, .5, n), .1 + g.uniform(0, .5, n)], 1)
            tl = (v0[:, 2] + np.sqrt(v0[:, 2] ** 2 + 19.62 * x0[:, 2])) / 9.81; tt = np.minimum(p, tl); sl = np.clip(p - tl, 0, .5); x = x0 + v0 * tt[:, None]; x[:, 2] = x0[:, 2] + v0[:, 2] * tt - 4.905 * tt ** 2 + .02; x[:, :2] += v0[:, :2] * (sl - sl ** 2)[:, None] * .5
            S = [(.05, .16, .10, .015), (.02, .05, .04, .008), (.04, .14, .05, .02)][m]; s = np.stack([g.uniform(S[0], S[1], n), g.uniform(S[0], S[1], n), np.full(n, S[3])], 1); w = g.normal(0, 14, (n, 3)) * tt[:, None] + g.uniform(0, 6, (n, 3)); w[tt >= tl] = [0, 0, 1]; ca, sa, cb, sb = np.cos(w[:, 0]), np.sin(w[:, 0]), np.cos(w[:, 1]), np.sin(w[:, 1]); L = CUBE[None] * s[:, None]; L = np.stack([L[..., 0] * cb[:, None] + L[..., 2] * sb[:, None], L[..., 1], -L[..., 0] * sb[:, None] + L[..., 2] * cb[:, None]], -1); L = np.stack([L[..., 0], L[..., 1] * ca[:, None] - L[..., 2] * sa[:, None], L[..., 1] * sa[:, None] + L[..., 2] * ca[:, None]], -1); P[ei * NB:ei * NB + n] = L + x[:, None]
        setco(o, P.reshape(-1, 3))
# ---- finishing
EXPO = .54; SAT = .24
def cards(i):
    k, u = seg(i / FPS); q = tau(k, u); P, R, A, C, I = [], [], [], [], []
    for ei, ev in enumerate(EV[k]):
        p = q - ev[0]; big = k == 5 and ei == 1; a_, b_ = at(k, ev[0], 'cm'), at(k, ev[0] + .05, 'cm'); dr = (b_ - a_)[1] / .05 * .25 * (1 - math.exp(-2.5 * max(0, p))) / 2.5   # dust is dragged along a little
        if 0 < p < 1.6:
            g = np.random.default_rng(ei + 7 * k)
            for n in range(64 if big else int(8 + 14 * ev[1])): a, b = g.uniform(-1, 1), g.uniform(-1, 1); P.append([ev[2][0] + a * (1 + p * 1.6), ev[2][1] + dr + b * (1 + p * (5 if big else 2.2)), .25 + ev[2][2] * .8 + g.uniform(0, 2.4 if big else 1.2) * p]); R.append(.35 + .25 * big + p * g.uniform(.6, 1.3)); A.append((.62 if big else .50) * ev[1] * max(0, 1 - p / 1.6) * min(1, p * 12)); C.append((.74, .71, .66)); I.append(n)
    return (np.array(P), np.array(R), np.array(A), np.array(C), np.array(I)) if P else None
def hud(i):
    t = i / FPS; k, u = seg(t); q = tau(k, u); L = []; pop = 1 + .25 * max(0, 1 - u * 7); f = lambda a, b, v=9: min(1, max(0, (u - a) * v)) * min(1, max(0, (b - u) * v)); Y, Wt = '#ffd23c', '#ffffff'
    cap = lambda s, a, b, sz=88, c=Wt: L.append((s, 540, 1470, sz, c, f(a, b), 1))
    if k == 0: L += [('What if speed bumps', 540, 215, 84, Wt, 1, 1), ('kept getting', 540, 310, 84, Wt, 1, 1), ('TALLER?', 540, 465, 210, Y, 1, 1)]; cap('normal bump. fine.', 1.0, 9)
    elif k < 5: L += [(f'{ATT[k][1] * 100:.0f} cm' if k == 1 else f'{ATT[k][1]:.0f} m', 540, 270, 230, Y, 1, pop), ('100 km/h', 540, 420, 66, Wt, 1, 1)]
    ut = ATT[k][6] - ATT[k][3]
    if k == 1: cap('...wheeee', 2.2, ut - .15); cap('parked it.', ut, 9)
    if k == 2: cap('ouch.', ut, 9)
    if k == 3: cap('goodbye, warranty', ut - .1, 9)
    if k == 4: cap('oh no...', .2, 1.3); cap("...it's just a hill", 2.6, ut - .2, 96); cap('boooo', ut, 9)
    if k == 5:
        z = max(0, at(k, q, 'cm')[2] - CG); top = round(float(RUN(5)['cm'][:, 2].max()) - CG)
        if q < .04: L += [('same bump.', 540, 215, 84, Wt, 1, 1), ('300 km/h', 540, 350, 200, Y, 1, pop)]
        elif q < 6.45: L += [(f'{z:.0f} m up', 540, 270, 200, Y, 1, 1)]
        else: L += [(f'{top} m high', 540, 270, 200, Y, 1, 1)]
        cap('perfect 10', ut, 99, 110, Y)
    return L
def cues():
    F = lambda k, q: float(T0[k] + q - ATT[k][3]); L = [(0, 'roar', .35, 1.6), (F(0, .22), 'hit', .5, 2), (F(0, .32), 'hit', .4, 2)]
    for k in range(1, 6):
        for ei, ev in enumerate(e for e in EV[k] if e[0] < ATT[k][4] - .1): g_ = (.35 + .8 * ev[1]) * (.5 if k == 4 else 1); L += [(F(k, ev[0]), 'boom' if ev[1] > .45 and k != 4 else 'hit', g_)] + ([(F(k, ev[0]) + .02, 'debris', .7 * g_, 1.8)] if ev[1] > .3 else [])
        if k not in (4,): L.append((F(k, .35), 'whoosh', .8, 1.8))
    a = float(T0[5]); return L + [(F(1, 2.0), 'roar', .5, 3.), (float(T0[4]) - .02, 'suck', .5, 1.2), (F(4, 1.0), 'wind', .8, 5.), (a, 'roar', .8, 1.0), (F(5, 0), 'suck', .8, .6), (F(5, .05), 'boom', 1.2), (F(5, .9), 'wind', .9, 5.2), (F(5, 6.48), 'suck', .7, 1.6), (F(5, 6.5), 'boom', 1.2), (F(5, 6.5), 'rumble', .7, 2)]
MUSIC = dict(root=40, bpm=132, gain=1.0, silence=[(float(T0[4]) + 1.0, float(T0[5]))])
