# #188 What if speed bumps kept getting taller?  Same car, 100 km/h, same bump shape (length = 4 x height): 15 cm, 30 cm, 1 m, 3 m, 12 m; then the 12 m one at 300 km/h.
# All motion (car, wheels, dents) comes from tallbump_sim.py: run it first (out/bl/tallbump.npz). Results: 0.1 / 3.8 / 6.6 / 6.9 m up, 12 m = driven over, 300 km/h = ~59 m up, 4 flips, 7 s in the air.
# Car assumed to stay in one crumpled piece; the axles tear off above 200 kN each (they do at 300 km/h). Dust, glass bits and the judges are set dressing.
import numpy as np, math
try: from bkit import *; import bpy
except ImportError: pass
FPS = 30; SET = dict(bounces=3, blur=.7); Z = np.load('out/bl/tallbump.npz'); CG = .52; WR = .32; WB = 1.3; PTS = Z['pts']
# name, height, km/h, [(film s, sim s)...], judges at y, cards, cards go up at sim s
ATT = [('a15', .15, 100, [(0, -.12), (.25, .10), (1.05, .45), (2.1, 1.35)], 24, '111', .75),
       ('b30', .3, 100, [(0, -.30), (.42, .12), (1.05, .42), (2.35, 1.95), (3.5, 4.3), (4.2, 4.85)], 68.8, '777', 4.42),
       ('c100', 1., 100, [(0, -.30), (.42, .12), (.95, .42), (2.65, 2.5), (3.5, 4.1), (4.2, 4.6)], 38.4, '889', 4.05),
       ('d300', 3., 100, [(0, -.30), (.42, .12), (.95, .42), (2.75, 2.55), (3.75, 3.9)], 21.0, '999', 2.9),
       ('e12', 12., 100, [(0, -.50), (.6, .1), (1.25, .45), (4.3, 6.05), (5.5, 7.5)], 36.5, '000', 6.75),
       ('f12', 12., 300, [(0, -1.0), (1.0, -.02), (1.75, .25), (5.6, 6.75), (6.1, 7.12), (7.6, 9.95), (8.9, 11.62)], 175.6, 'XXX', 10.1)]
T0 = np.cumsum([0] + [a[3][-1][0] for a in ATT]); DUR = float(T0[-1]); N = int(round(DUR * FPS))
def seg(t): k = int(np.clip(np.searchsorted(T0, t, 'right') - 1, 0, len(ATT) - 1)); return k, t - T0[k]
def sm_map(k):
    x, y = np.array(ATT[k][3]).T; g = np.arange(-.5, x[-1] + .5, .005); s = np.interp(g, x, np.gradient(y, x) * 0 + 1) * 0; rate = np.diff(y) / np.diff(x); r = rate[np.clip(np.searchsorted(x, g, 'right') - 1, 0, len(rate) - 1)]; w = np.exp(-(np.arange(-24, 25) / 11.) ** 2); r = np.convolve(np.pad(r, 24, 'edge'), w / w.sum(), 'valid'); c = np.cumsum(r) * .005; c0 = np.interp(0, g, c); return g, y[0] + (c - c0)
MAP = [sm_map(k) for k in range(len(ATT))]
def tau(k, u): return float(np.interp(u, *MAP[k]))
def car_(k, q):   # y, z, pitch, wheels [(y, z, angle)] ; before the run starts the car simply drives in at constant speed
    O = Z[ATT[k][0]] if k not in CACHE else CACHE[k]; CACHE[k] = O; v = ATT[k][2] / 3.6; d = v * min(q, 0.); f = lambda c: float(np.interp(max(q, 0), O[:, 0], O[:, c])); return f(1) + d, f(2), f(3), [(f(6) + d, f(7), f(10) + d / WR), (f(8) + d, f(9), f(11) + d / WR)]
CACHE = {}; e3 = lambda x: (lambda u: u * u * (3 - 2 * u))(float(np.clip(x, 0, 1)))
def _cen(k):   # camera follows a smoothed car
    g = np.arange(-.6, ATT[k][3][-1][0] + .6, 1 / 60.); P = np.array([car_(k, tau(k, u))[:2] for u in g]); w = np.exp(-(np.arange(-24, 25) / (9. if k < 5 else 5.)) ** 2); return g, *[np.convolve(np.pad(P[:, c], 24, 'edge'), w / w.sum(), 'valid') for c in (0, 1)]
CEN = [_cen(k) for k in range(len(ATT))]
CUR = [None]   # attempt being rendered, so motion blur never reaches across a cut
def camera(i):
    k, u = seg(i / FPS) if CUR[0] is None else (CUR[0], i / FPS - T0[CUR[0]]); g, cy, cz = CEN[k]; y, z = float(np.interp(u, g, cy)), float(np.interp(u, g, cz)) - CG; q = tau(k, u); end = e3((u - (ATT[k][3][-1][0] - 1.5)) / 1.1); D = 20.; off = 0.; h = 2.2; tz = .9 + .55 * z; ly = 0.
    if k == 0: D = 10.2; off = 4.5 - 3.5 * u / 2; h = 1.1 + .5 * u; tz = .9
    if k == 1: D = 15.5 - 1.5 * end; off = 6. - 5 * u / 4; h = 1.5 + 3. * end; tz = 1.6 + .5 * z
    if k == 2: D = 18.; off = -7 + 7 * u / 4; h = 1.8 + 3.2 * end; tz = 1.8 + .55 * z
    if k == 3: D = 23. - 6 * end; off = 9 - 8 * u / 3.8; h = 3.4 + 1.9 * end; tz = 2.4 + .55 * z - .8 * end
    if k == 4: D = 50. - 30 * e3((u - 3.6) / 1.6); off = 8 - 7 * u / 5.5; h = 6. + .95 * z - 2.2 * end; tz = 4.4 + .45 * z - 2.8 * end; ly = (3. + 6 * (1 - e3((u - .5) / 1.6))) * (1 - end)
    if k == 5:
        fly = e3((q - .1) / .8) * (1 - e3((q - 6.1) / 1.1)); D = 40. * (1 - e3((q + .1) / .7)) + 17.; off = 5 - 4 * end; h = (3.2 + 6 * (1 - e3(q / .7))) * (1 - fly) + (z + 6.5) * fly + 1.8 * end; tz = (1.5 + .5 * z + 2.6 * (1 - e3(q / .7))) * (1 - fly) + (z + .2) * fly
    if k == 5: y_ = y
    sh = 0.
    for ev in EV[k]: p = (q - ev[0]); sh += (.10 if D < 30 else .18) * math.exp(-p * 6) * (p > 0) * ev[1]
    s = np.array([math.sin(u * 43), math.sin(u * 37 + 2), math.sin(u * 51 + 1)]) * sh; return dict(eye=np.array([D, y + off, max(.5, h)]) + s, tgt=np.array([0., y + ly, tz + (.085 * D if k < 5 else .085 * D * (1 - fly))]) + s * .6, fov=50)
def _events(k):   # moments the bodywork crumples: (sim s, strength 0-1, y, z)
    H = Z[ATT[k][0] + 'p'].sum(1); dq = np.diff(H, prepend=H[0]); L = []
    for j in range(1, len(dq)):
        if dq[j] > .02 and (not L or j * .005 - L[-1][0] > .25): t = j * .005; c = car_(k, t); L.append((t, float(np.clip((H[min(j + 25, len(H) - 1)] - H[j - 1]) / 2., .25, 1)), c[0] + (1.6 if t < 1 else 0), max(.3, c[1] - .6)))
    return L
EV = [_events(k) for k in range(len(ATT))]; NB = 40
def strut(p, q_, r, m): p, q_ = np.array(p, float), np.array(q_, float); d = q_ - p; L = np.linalg.norm(d); o = lathe('st', [(0, 0), (r, 0), (r, L), (0, L)], m, 10); o.data.transform(Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); o.data.transform(__import__('mathutils').Matrix.Translation(p)); return o
def dentable(o):   # freeze modifiers and slice into small faces so the crash dents can bend it
    import bmesh, jsets as J; q = J.solid(o) if o.modifiers else o; q.parent = None; bm = bmesh.new(); bm.from_mesh(q.data)
    for ax, st, lim in ((1, .13, 2.2), (2, .11, 1.6), (0, .28, .9)):
        for c in np.arange(-lim, lim, st): n = [0, 0, 0]; n[ax] = 1; p = [0, 0, 0]; p[ax] = c + .013; bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=p, plane_no=n)
    bm.to_mesh(q.data); bm.free()
    return q
def build():
    global BODY, WH, DV, BUMP, BITS, JD, CARD, FOLK
    import sys; sys.path[:0] = ['long/any-height', 'long/no-friction']; import jsets as J; from mathutils import Matrix; J.sky(40, 60, .115); g = np.random.default_rng(5); M_ = J.M_
    J.ground('lawn', (.07, .15, .025), (.16, .25, .05), 1.2, (3000, 3000), z=-.01); am, at_, ab = mat('asph', rough=.8); at_.links.new(ramp(at_, noise(at_, 1.1, 10., .62), [(.32, (.085, .083, .082)), (.7, (.155, .15, .148))]), ab.inputs['Base Color']); boxes('road', [(0, 0, -.25)], [(8.4, 1200, .5)], am)
    wt, wk = M_('paint_w', (.74, .73, .68), .7), M_('walk', (.46, .44, .40), .9); boxes('walk', [(s * 5.5, 0, -.05) for s in (-1, 1)], [(2.4, 1200, .34)] * 2, wk); boxes('kerb', [(s * 4.26, 0, -.04) for s in (-1, 1)], [(.14, 1200, .34)] * 2, M_('kerb', (.62, .60, .55), .8))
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
    A((0, 2.09, .47), (1.0, .06, .16), blk, .03); A((0, 2.12, .60), (.40, .02, .09), al, .01); A((0, -2.12, .60), (.46, .02, .11), wt, .005); A((0, -.1, .30), (1.3, 3.4, .16), blk)
    BODY = link(bpy.data.objects.new('BODY', None)); [setattr(o, 'parent', BODY) for o in B]; WH, RB = [], []
    ty = [(.215, -.095), (.29, -.105), (.312, -.085), (.32, -.05), (.32, .05), (.312, .085), (.29, .105), (.215, .095)]; rm = [(0, -.03), (.03, -.03), (.03, .06), (.0, .06)]
    for y in (WB, -WB):
        for s in (-1, 1):
            e = link(bpy.data.objects.new('W', None)); rot = Matrix.Rotation(math.pi / 2 * s, 4, 'Y'); L = [lathe('ty', ty, rub, 56), lathe('rim', [(.215, -.10), (.225, -.10), (.215, .02), (.205, .085), (.222, .095), (.222, .10), (.20, .10), (.19, .0), (.19, -.10)], al, 48), lathe('hub', [(0, .07), (.05, .07), (.055, .0), (0, .0)], al, 24), lathe('disc', [(0, -.03), (.15, -.03), (.15, -.015), (0, -.015)], pole, 40)]
            for a in range(5): o = J.bx('sp', (0, .12, .055), (.055, .17, .03), al, .01); o.data.transform(Matrix.Rotation(a * 2 * math.pi / 5, 4, 'Z')); L.append(o)
            for a in range(28): o = J.bx('tr', (0, .3205, 0), (.17, .004, .02), M_('groove', (.006, .006, .006), .9)); o.data.transform(Matrix.Rotation(a * 2 * math.pi / 28, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'Y') @ Matrix.Identity(4)); 
            for o in L: o.data.transform(rot); o.parent = e
            WH.append((e, s * .76, y)); RB.append(L[0])
    # crash dents: every body vertex follows the nearby crumple points of the simulation
    nx = np.roll(PTS, -1, 0) - np.roll(PTS, 1, 0); nrm = np.stack([-nx[:, 1], nx[:, 0]], 1); nrm /= np.linalg.norm(nrm, axis=1)[:, None] + 1e-9; DV = []; r_ = np.random.default_rng(8); ph = r_.uniform(0, 6.28, (6, 3)); fq = r_.normal(0, 7., (6, 3))
    for o in list(B):
        q = dentable(o); v = np.empty(len(q.data.vertices) * 3, 'f4'); q.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); q.parent = BODY; d2 = (v[:, None, 1] - PTS[None, :, 0]) ** 2 + (v[:, None, 2] - CG - PTS[None, :, 1]) ** 2; w = np.exp(-d2 / .20 ** 2); w = (w / np.maximum(w.sum(1, keepdims=True), 2.5)).astype('f4'); cr = 1 + .45 * sum(np.sin(v @ f + p[0]) for f, p in zip(fq, ph)) / 2.; DV.append((q, v, w, cr.astype('f4'), nrm))
    # flying bits: paint, trim and glass
    r = np.random.default_rng(3); n = NB * 4; BITS = [boxes(f'bits{j}', np.zeros((n, 3)), np.ones((n, 3)), m) for j, m in enumerate((paint, M_('glassbit', (.55, .75, .80), .08, spec=1.), blk))]
    # three judges and their cards, two bystanders
    JD = []; tb = [J.bx('tab', (0, 0, .74), (.7, 3.5, .06), wt, .01), J.bx('tabf', (.33, 0, .38), (.03, 3.4, .7), M_('cloth', (.05, .25, .55), .8))]; cols = [(.05, .30, .55), (.75, .45, .04), (.45, .10, .40)]
    for j in range(3): JD.append([person(f'jd{j}{s}', M_(f'jm{j}', cols[j], .7), yaw=-90, arm=a) for s, a in ((0, (22, 22)), (1, (168, 168)))])
    JD.append(tb); CARD = {}
    for ch in '01789X':
        for j in range(3): s_ = '10' if ch == 'X' else ch; b = J.bx('cd', (0, 0, 0), (.04, .86, .86), wt, .02); t_ = J.text3(s_, .74 if len(s_) == 1 else .60, (0, 0, 0), (math.pi / 2, 0, math.pi / 2), M_('ink', (.02, .02, .03), .6)); CARD[ch, j] = (b, t_)
    FOLK = [[person(f'fk{j}{s}', M_(f'fm{j}', [(.10, .40, .30), (.65, .15, .12)][j], .7), yaw=-90, arm=a) for s, a in ((0, (15, 15)), (1, (150, 160)))] for j in range(2)]
def frame(i):
    t = i / FPS; k, u = seg(t); CUR[0] = k; q = tau(k, u); n_, h, kmh, mp, jy, cs, tc = ATT[k]; far_ = np.array([0, 0, -500.])
    for o in [BODY] + [e for e, *_ in WH]: o.animation_data_clear()
    for d, fr in ((-.5, i * 2), (.5, i * 2 + 2)):
        y, z, th, W = car_(k, tau(k, u + d / FPS)); BODY.location = (0, y + CG * math.sin(th), z - CG * math.cos(th)); BODY.rotation_euler = (th, 0, 0); BODY.keyframe_insert('location', frame=fr); BODY.keyframe_insert('rotation_euler', frame=fr)
        for (e, x, wy), w in zip(WH, (W[0], W[0], W[1], W[1])):
            tr = Z[n_][-1, 14 + int(wy < 0)]; q_ = tau(k, u + d / FPS); sp = 1.6 * max(0, q_ - tr) if tr > 0 else 0; e.location = (x + math.copysign(min(sp, 3.), x), w[0], w[1]); e.rotation_euler = (-w[2], 0, 0); e.keyframe_insert('location', frame=fr); e.keyframe_insert('rotation_euler', frame=fr)
    for o in [BODY] + [e for e, *_ in WH]:
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    H = Z[n_ + 'p']; pl = H[int(np.clip(q / .005, 0, len(H) - 1))]
    for o, v, w, cr, nrm in DV: d = (w * pl) @ nrm * cr[:, None]; p = v.copy(); p[:, 1:] += d.astype('f4'); setco(o, p)
    for hh, o in BUMP.items(): o.hide_render = hh != h
    up = q > tc
    for j in range(3):
        for s in (0, 1): o = JD[j][s]; o.location = (-5.9, jy + (j - 1) * 1.12, .12); o.hide_render = s != int(up)
        a = e3((q - tc) / .12)
        for (ch, jj), (b, t_) in CARD.items():
            if jj == j: on = up and ch == cs[j]; b.hide_render = t_.hide_render = not on; b.location = (-5.75, jy + (j - 1) * 1.12, 1.5 + 1.05 * a); t_.location = (-5.72, jy + (j - 1) * 1.12, 1.5 + 1.05 * a)
    for o in JD[3]: o.location = (-5.2, jy, .12)
    for j in range(2):
        for s in (0, 1): o = FOLK[j][s]; o.location = (-5.3 - .5 * j, -2 * h - 1.2 - 1.1 * j, .12); o.hide_render = s != int(q > .12 and k > 0)
    for m, o in enumerate(BITS):   # ballistic bits thrown out at each crunch
        P = np.tile(far_, (NB * 4 * 8, 1)).reshape(-1, 8, 3)
        for ei, ev in enumerate(EV[k][:4]):
            p = q - ev[0]
            if not 0 < p < 6: continue
            g = np.random.default_rng(100 * k + 10 * ei + m); n = int(NB * ev[1]); c = car_(k, ev[0]); c2 = car_(k, ev[0] + .03); vy = (c2[0] - c[0]) / .03; v0 = np.stack([g.normal(0, 3.2, n), vy * g.uniform(.3, 1.05, n) + g.normal(0, 2, n), g.uniform(1, 8, n)], 1); x0 = np.stack([g.uniform(-.8, .8, n), ev[2] + g.uniform(-.5, .5, n), ev[3] + g.uniform(0, .5, n)], 1)
            tl = (v0[:, 2] + np.sqrt(v0[:, 2] ** 2 + 19.62 * x0[:, 2])) / 9.81; tt = np.minimum(p, tl); sl = np.clip(p - tl, 0, .5); x = x0 + v0 * tt[:, None]; x[:, 2] = x0[:, 2] + v0[:, 2] * tt - 4.905 * tt ** 2 + .02; x[:, :2] += v0[:, :2] * (sl - sl ** 2)[:, None] * .5
            S = [(.05, .16, .10, .015), (.02, .05, .04, .008), (.04, .14, .05, .02)][m]; s = np.stack([g.uniform(S[0], S[1], n), g.uniform(S[0], S[1], n), np.full(n, S[3])], 1); w = g.normal(0, 14, (n, 3)) * tt[:, None] + g.uniform(0, 6, (n, 3)); w[tt >= tl] = [0, 0, 1]; ca, sa, cb, sb = np.cos(w[:, 0]), np.sin(w[:, 0]), np.cos(w[:, 1]), np.sin(w[:, 1]); L = CUBE[None] * s[:, None]; L = np.stack([L[..., 0] * cb[:, None] + L[..., 2] * sb[:, None], L[..., 1], -L[..., 0] * sb[:, None] + L[..., 2] * cb[:, None]], -1); L = np.stack([L[..., 0], L[..., 1] * ca[:, None] - L[..., 2] * sa[:, None], L[..., 1] * sa[:, None] + L[..., 2] * ca[:, None]], -1); P[ei * NB:ei * NB + n] = L + x[:, None]
        setco(o, P.reshape(-1, 3))
# ---- finishing
EXPO = .54; SAT = .24
def cards(i):
    k, u = seg(i / FPS); q = tau(k, u); P, R, A, C, I = [], [], [], [], []
    for ei, ev in enumerate(EV[k]):
        p = q - ev[0]
        if 0 < p < 1.6:
            g = np.random.default_rng(ei + 7 * k)
            for n in range(int(8 + 14 * ev[1])): a, b = g.uniform(-1, 1), g.uniform(-1, 1); P.append([a * (1 + p * 1.6), ev[2] + b * (1 + p * 2.2), .3 + ev[3] * .6 + g.uniform(0, 1.2) * p]); R.append(.35 + p * g.uniform(.6, 1.3)); A.append(.50 * ev[1] * max(0, 1 - p / 1.6) * min(1, p * 12)); C.append((.74, .71, .66)); I.append(n)
    return (np.array(P), np.array(R), np.array(A), np.array(C), np.array(I)) if P else None
def hud(i):
    t = i / FPS; k, u = seg(t); q = tau(k, u); D = ATT[k][3][-1][0]; L = []; pop = 1 + .25 * max(0, 1 - u * 7); f = lambda a, b, v=9: min(1, max(0, (u - a) * v)) * min(1, max(0, (b - u) * v)); Y, Wt = '#ffd23c', '#ffffff'
    cap = lambda s, a, b, sz=88, c=Wt: L.append((s, 540, 1470, sz, c, f(a, b), 1))
    if k == 0: L += [('What if speed bumps', 540, 215, 84, Wt, 1, 1), ('kept getting', 540, 310, 84, Wt, 1, 1), ('TALLER?', 540, 465, 210, Y, 1, 1)]; cap('normal bump. fine.', 1.0, 9)
    elif k < 5: L += [(f'{ATT[k][1] * 100:.0f} cm' if k == 1 else f'{ATT[k][1]:.0f} m', 540, 270, 230, Y, 1, pop), ('100 km/h', 540, 420, 66, Wt, 1, 1)]
    ut = float(np.interp(ATT[k][6], *MAP[k][::-1]))
    if k == 1: cap('nailed it.', ut, 9)
    if k == 2: cap('ouch.', ut, 9)
    if k == 3: cap('goodbye, warranty', ut - .1, 9)
    if k == 4: cap('oh no...', .25, 1.2); cap("...it's just a hill", 2.1, ut - .2, 96); cap('boooo', ut, 9)
    if k == 5:
        z = max(0, car_(k, q)[1] - CG); th = abs(car_(k, q)[2]) / 2 / math.pi
        if q < .06: L += [('same bump.', 540, 215, 84, Wt, 1, 1), ('300 km/h', 540, 350, 200, Y, 1, pop)]
        elif q > 7.02: L += [('59 m high', 540, 270, 200, Y, 1, 1), ('4 flips', 540, 420, 84, Wt, 1, 1)]
        else: L += [(f'{z:.0f} m up', 540, 270, 200, Y, 1, 1), (f'{int(min(th, 4.01)) if q < 7.05 else 4} flips' if th >= 2 or q > 7 else ('1 flip' if th >= 1 else ''), 540, 420, 84, Wt, 1, 1)]
        cap('perfect 10', ut, 99, 110, Y)
    return L
def cues():
    F = lambda k, q: float(T0[k] + np.interp(q, *MAP[k][::-1])); L = [(0, 'roar', .35, 1.6), (F(0, .22), 'hit', .5, 2), (F(0, .32), 'hit', .4, 2)]
    for k in range(1, 6):
        for ei, ev in enumerate(EV[k]): g_ = (.55 + .6 * ev[1]) * (.45 if k == 4 else 1); L += [(F(k, ev[0]), 'boom' if ei != 1 and k != 4 else 'hit', g_), (F(k, ev[0]) + .02, 'debris', .6 * g_, 1.8)]
        if k != 4: L.append((F(k, .5), 'whoosh', .8, 1.8))
    a = T0[5]; return L + [(T0[4] - .02, 'suck', .5, 1.2), (F(4, 1.5), 'wind', .8, 4.), (a, 'roar', .8, 1.3), (F(5, 0), 'suck', .8, .9), (F(5, .1), 'boom', 1.2), (F(5, 1.2), 'wind', .9, 3.6), (F(5, 7.0), 'suck', .7, 1.6), (F(5, 7.02), 'boom', 1.2), (F(5, 7.05), 'rumble', .7, 2)]
MUSIC = dict(root=40, bpm=132, gain=1.0, silence=[(float(T0[4]) + 1.3, float(T0[5]))])
