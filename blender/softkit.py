# The soft-body car as a Blender object, flying bits, three judges and their cards (taken from softbump.py, shared by softjump.py).
import numpy as np, math, sys; sys.path[:0] = ['blender', 'long/any-height', 'long/no-friction']; import softcar as SC
from bkit import *; import bpy
from mathutils import Matrix, Vector
WR = .32; WB = 1.3; CAR = SC.build(); NN = CAR['n']; NB = 40
def strut(p, q_, r, m): p, q_ = np.array(p, float), np.array(q_, float); d = q_ - p; L = np.linalg.norm(d); o = lathe('st', [(0, 0), (r, 0), (r, L), (0, L)], m, 10); o.data.transform(Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); o.data.transform(__import__('mathutils').Matrix.Translation(p)); return o
def skinned(o):   # freeze modifiers, slice into small faces, and tie every vertex to the 14 nearest points of the simulated frame
    import bmesh, jsets as J; q = J.solid(o) if o.modifiers else o; q.parent = None; bm = bmesh.new(); bm.from_mesh(q.data)
    for ax, st, lim in ((1, .13, 2.2), (2, .11, 1.6), (0, .28, .9)):
        for c in np.arange(-lim, lim, st): n = [0, 0, 0]; n[ax] = 1; p = [0, 0, 0]; p[ax] = c + .013; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=n)
    bm.to_mesh(q.data); bm.free(); v = np.empty(len(q.data.vertices) * 3, 'f4'); q.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3).astype(float); P = np.stack([-CAR['P'][:NN, 1], CAR['P'][:NN, 0], CAR['P'][:NN, 2]], 1); W = np.zeros((len(v), 14)); ID = np.zeros((len(v), 14), int)
    for a in range(len(v)):    # weights that reproduce any shift, turn or stretch exactly (moving least squares)
        e = P - v[a]; d2 = (e * e).sum(1); i = np.argpartition(d2, 14)[:14]; w = np.exp(-d2[i] / .30 ** 2) + 1e-4; B = np.concatenate([np.ones((14, 1)), e[i]], 1); M = (B * w[:, None]).T @ B + np.diag([0, 1e-3, 1e-3, 1e-3]) * w.sum() * .05; W[a] = np.linalg.solve(M, (B * w[:, None]).T)[0]; W[a] /= W[a].sum(); ID[a] = i
    return q, ID, W.astype('f4')
def build_car(J, chars='0156789X'):
    global BODY, WH, DV, BM, BITS, JD, CARD
    M_ = J.M_; wt, pole = M_('paint_w', (.74, .73, .68), .7), M_('pole', (.10, .11, .12), .4)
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
    for ch in chars:
        for j in range(3): s_ = '10' if ch == 'X' else ch; b = J.bx('cd', (0, 0, 0), (.04, .86, .86), wt, .02); t_ = J.text3(s_, .74 if len(s_) == 1 else .60, (0, 0, 0), (math.pi / 2, 0, math.pi / 2), M_('ink', (.02, .02, .03), .6)); CARD[ch, j] = (b, t_)
def put_car(X, vel, kf, clamp=None):   # X = simulated points; kf = [(scene frame, X, wheel angle, wheel axle, forward)] for the two ends of the film frame
    L = np.linalg.norm(X[BM[:, 0]] - X[BM[:, 1]], axis=1); L0 = CAR['L'][CAR['typ'] == 0]; e = np.abs(L / L0 - 1); sn = np.zeros(NN); cn = np.zeros(NN)
    for a in (0, 1): np.add.at(sn, BM[:, a], e); np.add.at(cn, BM[:, a], 1)
    sn = np.clip(sn / cn - .015, 0, .5)
    for o, ID, W, cr in DV:
        p = (X[ID] * W[..., None]).sum(1) + cr * np.minimum((sn[ID] * np.abs(W)).sum(1), .35)[:, None] * .16
        if clamp is not None: p[:, 2] = np.where(p[:, 1] > clamp, np.maximum(p[:, 2], .006), p[:, 2])
        setco(o, p); attr(o, 'velocity', (vel[ID] * W[..., None]).sum(1).astype('f4'), 'FLOAT_VECTOR')
    for e, *_ in WH: e.animation_data_clear()
    for n, (fr, XX, A, Wx, fw) in enumerate(kf):
        for w, (e, *_) in enumerate(WH):
            le = Vector(Wx[w, :3]).normalized(); f_ = Vector(fw); f_ -= le * f_.dot(le); f_ = f_.normalized() if f_.length > .05 else le.orthogonal().normalized(); M = Matrix((-le, f_, (-le).cross(f_))).transposed(); qn = (M @ Matrix.Rotation(-float(A[w]), 3, 'X')).to_quaternion(); e.rotation_mode = 'QUATERNION'
            if n and qn.dot(e.rotation_quaternion) < 0: qn = -qn
            e.location = XX[NN + w]; e.rotation_quaternion = qn; e.keyframe_insert('location', frame=fr); e.keyframe_insert('rotation_quaternion', frame=fr)
    for e, *_ in WH:
        for fc in e.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
def tumble(x, s, w):   # boxes: centre, size, turn about y then x
    ca, sa, cb, sb = np.cos(w[:, 0]), np.sin(w[:, 0]), np.cos(w[:, 1]), np.sin(w[:, 1]); L = CUBE[None] * s[:, None]; L = np.stack([L[..., 0] * cb[:, None] + L[..., 2] * sb[:, None], L[..., 1], -L[..., 0] * sb[:, None] + L[..., 2] * cb[:, None]], -1); return np.stack([L[..., 0], L[..., 1] * ca[:, None] - L[..., 2] * sa[:, None], L[..., 1] * sa[:, None] + L[..., 2] * ca[:, None]], -1) + x[:, None]
def runner(name, m, ph, h=1.75):   # person() in mid-run, facing +y; ph = 0..1 through one stride
    V, F = [], []; n = 14
    def cap(p, q, r0, r1):
        p, q = np.array(p, float), np.array(q, float); d = q - p; L = np.linalg.norm(d); d /= L; a = np.cross(d, [.9, .3, .2]); a /= np.linalg.norm(a); b = np.cross(d, a); rows = [(p - d * r0 * math.sin(x), r0 * math.cos(x)) for x in np.linspace(1.5, 0, 5)] + [(q + d * r1 * math.sin(x), r1 * math.cos(x)) for x in np.linspace(0, 1.5, 5)]; o = sum(len(z) for z in V); th = np.linspace(0, 2 * np.pi, n, endpoint=False); V.append(np.concatenate([c + r * (np.cos(th)[:, None] * a + np.sin(th)[:, None] * b) for c, r in rows])); i = np.arange(9 * n).reshape(9, n); j = np.roll(i, -1, 1); F.append(np.stack([i, j, j + n, i + n], -1).reshape(-1, 4) + o)
    cap((0, 0, .98), (0, .12, 1.33), .135, .165); cap((0, .19, 1.62), (0, .20, 1.66), .10, .105); cap((0, .14, 1.42), (0, .17, 1.54), .055, .055)
    for sd in (-1, 1):
        a = 2 * math.pi * ph + (0 if sd > 0 else math.pi); th = .75 * math.sin(a); kn = .35 + .75 * max(0, math.cos(a)); k = np.array([sd * .09, .45 * math.sin(th), .93 - .45 * math.cos(th)]); cap((sd * .09, 0, .93), k, .085, .065); cap(k, k + [0, .45 * math.sin(th - kn), -.45 * math.cos(th - kn)], .062, .05)
        w = -.8 * math.sin(a); e = np.array([sd * .24, .12 + .29 * math.sin(w), 1.40 - .29 * math.cos(w)]); cap((sd * .2, .12, 1.40), e, .058, .05); cap(e, e + [-sd * .05, .26 * math.sin(w + 1.5), -.26 * math.cos(w + 1.5)], .048, .042)
    V = np.concatenate(V) * h / 1.775; V[:, 2] -= V[:, 2].min(); return mesh(name, V, np.concatenate(F), m, True)
