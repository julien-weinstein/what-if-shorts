# #187 What if you hit a speed bump at 1,000 km/h?  One unbroken shot beside one car: 30, 100, 250, 500, 1000 km/h over the same standard hump (3.7 m x 10 cm).
# Motion comes from speedbump_sim.py (springs, dampers, tyres). Body lifts 6.5 / 7.2 / 5.7 / 3.8 / 3.3 cm: past ~100 km/h the hump is gone before the car can rise.
# Tyres: tread at 278 m/s on a 0.32 m wheel pulls v^2/r = 241,000 m/s2 = 24,600 g; the fastest road tyres give up below 500 km/h. (The car is assumed to hold together.)
# After the tyres go: friction 0.5 on the rims + air drag (Cd.A 0.65, 1200 kg) -> 2,785 m, 29 s.
import numpy as np, math, os
try: from bkit import *; import bpy
except ImportError: pass
FPS = 30; DUR = 19.6; N = int(DUR * FPS); SET = dict(bounces=3, blur=1.0); TILE = 120.; Z = np.load('out/bl/speedbump.npz')
KM = [30, 100, 250, 500, 1000]; TB = [1.35, 4.05, 6.55, 9.05, 11.75]; LIFT = [6.5, 7.2, 5.7, 3.8, 3.3]; T_BANG = 12.75; T_END = 18.5; WR = .32; WB = 1.3
# ---- film clock: real speed v (m/s) and how fast the road passes on film u (m per film second); slow motion = u / v
_t = np.arange(0, DUR + 1, 1 / 600.); _kt, _kv, _ku = [0], [30], [6.5]
for a, (tb, k) in enumerate(zip(TB, KM)):
    _kt += [tb - .75, tb + .85]; _kv += [k, k]; _ku += [6., 6.]
    if a < 4: _kt.append((tb + .85 + TB[a + 1] - .75) / 2); _kv.append((k * KM[a + 1]) ** .5); _ku.append([26, 55, 80, 110][a])
_kt.append(99); _kv.append(1000); _ku.append(6.)
def _sm(y, w): k = np.exp(-(np.arange(-w, w + 1) / (w / 2.2)) ** 2); return np.convolve(np.pad(y, w, 'edge'), k / k.sum(), 'valid')
VK = _sm(np.exp(np.interp(_t, _kt, np.log(_kv))), 90); U = _sm(np.interp(_t, _kt, _ku), 110); SL = Z['slide']
Y = np.cumsum(U) / 600.; _ib = int(T_BANG * 600); q = np.clip((_t - T_BANG) / (T_END - T_BANG), 0, 1); TAU = SL[-1, 0] * (np.clip((q - .10) / .90, 0, 1) ** 1.7 * (1 - .0) if True else 0)
_e = (T_END - _t[_ib:]) ; TAU[:] = 0; _r = np.interp(_t, [T_BANG, T_BANG + .75, T_BANG + 1.9, T_END - 1.3, T_END], [.022, .022, 9., 9., 1.6]); _r[(_t < T_BANG) | (_t > T_END)] = 0; TAU = np.cumsum(_r) / 600.; TAU *= SL[-1, 0] / TAU[-1]
YB = [float(np.interp(tb, _t, Y)) for tb in TB]; _s = _t > T_BANG; Y[_s] = Y[_ib] + np.interp(TAU[_s], SL[:, 0], SL[:, 1]); VK[_s] = np.interp(TAU[_s], SL[:, 0], SL[:, 2]) * 3.6
YB.append(9e9); YEND = Y[-1]; Y0 = 62. - YEND % TILE          # the car stops 62 m into a tile
f1 = lambda a: (lambda t: float(np.interp(t, _t, a))); yy, vk, tau = f1(Y), f1(VK), f1(TAU); shift = lambda y: math.floor((y + Y0) / TILE) * TILE - Y0
def state(t):    # car y, body z, pitch, wheel z front / rear
    y = yy(t); k = int(np.argmin([abs(y - (b if y < b - 5 else b + 1e-3)) if y >= b - 6 else 1e9 for b in YB[:5]])) if y >= YB[0] - 6 else 0
    k = max([i for i in range(5) if y >= YB[i] - 3.9] or [0]); O = Z[f's{KM[k]}']; O = O[:-1]; s = np.clip(y - YB[k], -3.99, O[-1, 1]); z, th, a, b = [float(np.interp(s, O[:, 1], O[:, c])) for c in (2, 3, 4, 5)]
    d = tau(t); drop_ = -min(.115, .5 * 9.81 * d * d) if t > T_BANG else 0.; return y, z + drop_, th, a + drop_, b + drop_
KF = [None]; SG = (1., 1.6)
def camera(f):
    t = f / FPS; y = yy(t); K = shift(yy(f / FPS)) if KF[0] is None else KF[0]; e = lambda x: (lambda u: u * u * (3 - 2 * u))(float(np.clip(x, 0, 1)))
    a = math.radians(np.interp(t, [0, 3, 6, 9, 11.8, 13.4, 15.5, 18.4, 20], [34, 30, 45, 36, 52, 54, 40, 30, 28])); a = math.radians(sum(np.interp(t + o, [0, 3, 6, 9, 11.8, 13.4, 15.5, 18.4, 20], [34, 30, 45, 36, 52, 54, 40, 30, 28]) for o in np.linspace(-.8, .8, 9)) / 9)
    R = sum(np.interp(t + o, [0, 10, 11.5, 13.6, 15, 18, 20], [8.7, 8.7, 8.3, 8.3, 9.8, 9.2, 9.0]) for o in np.linspace(-.6, .6, 9)) / 9; h = .95 + .25 * math.sin(t * .5) + .9 * e((t - 13.6) / 1.5)
    q = t - T_BANG; sh = .035 * math.exp(-q * 3) * (q > 0) + .012 * (T_BANG + 1 < t < T_END - .6); s = np.array([math.sin(t * 43), math.sin(t * 37 + 2), math.sin(t * 51 + 1)]) * sh
    c = np.array([0, y - K, .95]); return dict(eye=c + np.array([R * math.sin(a), R * math.cos(a), h - .55]) + s, tgt=c + np.array([0, 0, .80]) + s, fov=50)
def strut(p, q_, r, m): p, q_ = np.array(p, float), np.array(q_, float); d = q_ - p; L = np.linalg.norm(d); o = lathe('st', [(0, 0), (r, 0), (r, L), (0, L)], m, 10); o.data.transform(Vector(d).to_track_quat('Z', 'Y').to_matrix().to_4x4()); o.data.transform(__import__('mathutils').Matrix.Translation(p)); return o
def build():
    global BODY, WH, RB, BUMPS, SPK, CH, SIGN, SCN
    import sys; sys.path[:0] = ['long/any-height', 'long/no-friction']; import jsets as J; from mathutils import Matrix; J.sky(38, 150, .115); g = np.random.default_rng(5); M_ = J.M_
    J.ground('lawn', (.07, .15, .025), (.16, .25, .05), 1.2, (900, 900), z=-.01); am, at_, ab = mat('asph', rough=.8); at_.links.new(ramp(at_, noise(at_, 1.1, 10., .62), [(.32, (.085, .083, .082)), (.7, (.155, .15, .148))]), ab.inputs['Base Color']); boxes('road', [(0, 0, -.25)], [(8.4, 900, .5)], am)
    wt, wk = M_('paint_w', (.74, .73, .68), .7), M_('walk', (.46, .44, .40), .9); boxes('walk', [(s * 5.5, 0, -.05) for s in (-1, 1)], [(2.4, 900, .34)] * 2, wk); boxes('kerb', [(s * 4.26, 0, -.04) for s in (-1, 1)], [(.14, 900, .34)] * 2, M_('kerb', (.62, .60, .55), .8))
    boxes('dash', [(0, y, .004) for y in np.arange(-240, 360, 4.)], [(.14, 1.9, .008)] * 150, wt)
    # one 120 m street, repeated three times
    before = set(bpy.data.objects); J.houses(-17, 0, 120, 1, g, hs=(5.6, 9)); 
    for y in np.arange(5, 120, 10.): J.tree((-8.6, y + g.uniform(-1.5, 1.5), 0), g.uniform(4.2, 6.6), g)
    boxes('hedge', [(-11.5, y, .5) for y in np.arange(1.5, 120, 12.)], [(.9, 8.6, 1.0)] * 10, M_('hedge', (.05, .14, .03), .9)); boxes('fence', [(-10.4, y, .45) for y in np.arange(.4, 120, .8)], [(.05, .5, .9)] * 150, wt); pole = M_('pole', (.10, .11, .12), .4)
    boxes('lamp', [(-6.2, y, 2.6) for y in np.arange(12, 120, 30.)] + [(-5.5, y, 5.2) for y in np.arange(12, 120, 30.)], [(.1, .1, 5.2)] * 4 + [(1.5, .12, .1)] * 4, pole)
    J.houses(17, 0, 120, -1, g, hs=(5.6, 9)); [J.tree((8.8, y + g.uniform(-1.5, 1.5), 0), g.uniform(4.2, 6.6), g) for y in np.arange(9, 120, 15.)]
    c = bpy.data.collections.new('tile'); 
    for o in set(bpy.data.objects) - before: [q_.objects.unlink(o) for q_ in list(o.users_collection)]; c.objects.link(o)
    for k in range(-2, 4): e = link(bpy.data.objects.new(f'tile{k}', None)); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = (0, k * TILE, 0)
    # the hump: true arc, 3.7 m x 10 cm, yellow with black chevrons
    x = np.linspace(-1.85, 1.85, 41); R_ = 3.7 ** 2 / .8 + .05; z = np.sqrt(np.maximum(0, R_ ** 2 - x ** 2)) - (R_ - .1); n = 41; v = np.concatenate([np.stack([np.full(n, s * 4.18), x, z + .004], 1) for s in (-1, 1)]); i = np.arange(n - 1); BUMPS = []
    bm, bt, bb = mat('bump', rough=.6); gg = nd(bt, 'ShaderNodeTexCoord'); sp = nd(bt, 'ShaderNodeSeparateXYZ'); bt.links.new(gg.outputs['Object'], sp.inputs[0]); st = J.mth(bt, 'LESS_THAN', J.mth(bt, 'FRACT', J.mth(bt, 'ADD', J.mth(bt, 'DIVIDE', sp.outputs[0], 1.05), J.mth(bt, 'MULTIPLY', J.mth(bt, 'ABSOLUTE', sp.outputs[1]), .42))), .5); bt.links.new(J.mixc(bt, st, (.03, .03, .032), (.86, .55, .02)), bb.inputs['Base Color'])
    BUMPS = [mesh(f'hump{k}', v, np.stack([i, i + n, i + n + 1, i + 1], 1)[:, ::-1], bm, True) for k in range(5)]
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
    # flying tread: pieces leave along the tyre's edge at the speed they had
    r = np.random.default_rng(2); nc = 220; w = r.integers(0, 4, nc); ph = r.uniform(0, 2 * np.pi, nc); CH = dict(w=w, ph=ph, x=np.array([a[1] for a in WH])[w] + r.uniform(-.08, .08, nc), y=np.array([a[2] for a in WH])[w], s=np.stack([r.uniform(.03, .16, nc), r.uniform(.03, .20, nc), r.uniform(.008, .025, nc)], 1), vx=r.normal(0, 5, nc) + np.sign(np.array([a[1] for a in WH])[w]) * r.uniform(0, 16, nc), k=r.uniform(.5, 1., nc), sp=r.normal(0, 1, (nc, 3)))
    CH['o'] = boxes('chunks', np.zeros((nc, 3)), CH['s'], rub); sm = mat('spark', (1., .48, .10), emit=28.)[0]; SPK = boxes('sparks', np.zeros((260, 3)), np.ones((260, 3)), sm)
    # the school sign, a zebra crossing, a cone
    SCN = []; P = lambda o, loc: SCN.append((o, np.array(loc, float))); P(J.bx('post', (0, 0, 1.3), (.07, .07, 2.6), al), (-4.9, -5.6, 0)); P(J.bx('pl', (0, .05, 2.25), (.95, .03, 1.25), wt, .01), (-4.9, -5.6, 0))
    def tx(s_, size, zz, m_): o = J.text3(s_, size, (0, 0, 0), (math.pi / 2, 0, math.pi), m_); P(o, (-4.9, -5.6 + .16, zz * 1.6))
    tx('SCHOOL', .20, 2.70, blk); tx('20', .56, 2.30, M_('sgr', (.7, .02, .02), .5)); tx('km/h', .17, 1.86, blk); [P(J.bx('zb', (0, 0, .006), (.5, 2.6, .008), wt), (xx, 4.6, 0)) for xx in np.arange(-3.7, 4, .95)]
def frame(i):
    t = i / FPS; K = KF[0] = shift(yy(t)); far_ = np.array([0, 0, -500.])
    for d, fr in ((-.5, i * 2), (.5, i * 2 + 2)):
        y, z, th, wf, wr = state((i + d) / FPS); y -= K; BODY.location = (0, y, z); BODY.rotation_euler = (th, 0, 0); BODY.keyframe_insert('location', frame=fr); BODY.keyframe_insert('rotation_euler', frame=fr)
        for (e, x, wy), zz in zip(WH, (wf, wf, wr, wr)):
            ang = -min(yy((i + d) / FPS), yy(T_BANG)) / WR; e.location = (x, y + wy, WR + zz); e.rotation_euler = (ang, 0, 0); e.keyframe_insert('location', frame=fr); e.keyframe_insert('rotation_euler', frame=fr)
    for o in [BODY] + [e for e, *_ in WH]:
        for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    for b, o in zip(YB, BUMPS): o.location = (0, b - K, 0)
    for o, l in SCN: o.location = l + [0, YEND - K, 0]; o.scale = (SG[int(l[0] < -4.8)],) * 3
    for o in RB: o.hide_render = t > T_BANG
    c = CH; q = tau(t)
    if t > T_BANG and q < 3.5:
        v = 277.8; x = c['x'] + c['vx'] * q; vt = np.stack([np.zeros(len(x)), v * (1 + c['k'] * np.cos(c['ph'] + np.pi)), v * c['k'] * np.sin(c['ph'])], 1); vt[:, 2] = np.where(vt[:, 2] < 0, -.35 * vt[:, 2], vt[:, 2]); a = c['ph']; p = np.stack([x, yy(T_BANG) - K + c['y'] + WR * np.sin(a) + vt[:, 1] * q, np.maximum(.02, WR + WR * np.cos(a) * .9 + vt[:, 2] * q - 4.905 * q * q)], 1)
        w = c['sp'] * (q * 160) + c['ph'][:, None]; cx, sx, cy, sy = np.cos(w[:, 0]), np.sin(w[:, 0]), np.cos(w[:, 1]), np.sin(w[:, 1]); L = CUBE[None] * c['s'][:, None]; L = np.stack([L[..., 0] * cy[:, None] + L[..., 2] * sy[:, None], L[..., 1], -L[..., 0] * sy[:, None] + L[..., 2] * cy[:, None]], -1); L = np.stack([L[..., 0], L[..., 1] * cx[:, None] - L[..., 2] * sx[:, None], L[..., 1] * sx[:, None] + L[..., 2] * cx[:, None]], -1); setco(c['o'], (L + p[:, None]).reshape(-1, 3))
    else: setco(c['o'], np.tile(far_, (len(c['x']) * 8, 1)))
    s_on = T_BANG + .75 < t < T_END - .12
    if s_on:
        g = np.random.default_rng(i); n = 260; w = g.integers(0, 4, n); m = int(n * min(1, vk(t) / 260 + .12)); L = g.uniform(.05, .5, n) * min(1, vk(t) / 200 + .2); d = np.stack([g.normal(0, .22, n), -np.ones(n), np.abs(g.normal(0, .22, n)) + .02], 1); d /= np.linalg.norm(d, axis=1)[:, None]; dist = g.exponential(.9, n)
        p = np.stack([np.array([a[1] for a in WH])[w], yy(t) - K + np.array([a[2] for a in WH])[w], np.full(n, .02)], 1) + d * dist[:, None]; u1 = np.cross(d, [1., 0, 0]); u1 /= np.linalg.norm(u1, axis=1)[:, None]; u2 = np.cross(d, u1); th = .007; V = p[:, None] + CUBE[None, :, 1:2] * (d * L[:, None])[:, None] + CUBE[None, :, 0:1] * u1[:, None] * th + CUBE[None, :, 2:3] * u2[:, None] * th; V[m:] = far_; setco(SPK, V.reshape(-1, 3))
    else: setco(SPK, np.tile(far_, (260 * 8, 1)))
# ---- finishing
EXPO = .60; SAT = .24
def SMEAR(i): u = min(np.clip((i - 402) / 10, 0, 1), np.clip((528 - i) / 26, 0, 1)); return 2.6 * float(u), 15., .5   # long exposure on the houses during the slide
def cards(i):    # tyre smoke at the bang, dust while sliding
    t = i / FPS; K = shift(yy(t)); KF[0] = None; P, R, A, C, I = [], [], [], [], []
    if t > T_BANG:
        g = np.random.default_rng(3); q = t - T_BANG
        for n in range(26):
            if q < 1.3: a = g.uniform(0, 6.28); P.append([(-1) ** n * .85 + math.copysign(.5, (-1) ** n) * q * g.uniform(.3, 1.4), yy(t) - K + (WB if n % 4 < 2 else -WB) + math.cos(a) * q * 1.1 - q * .4, .25 + abs(math.sin(a)) * q * 1.1]); R.append(.18 + q * g.uniform(.4, .9)); A.append(.55 * max(0, 1 - q / 1.3) * min(1, q * 9)); C.append((.75, .74, .72)); I.append(n)
        for n in range(22):
            if q > .8 and t < T_END + 1: back = g.uniform(.5, 7.); P.append([g.uniform(-.9, .9), yy(t) - K - 1.5 - back, .25 + back * .16]); R.append(.35 + back * .22); A.append(.30 * min(1, vk(t) / 150 + .12) * max(0, 1 - max(0, t - T_END))); C.append((.72, .70, .67)); I.append(n + i // 2)
    return (np.array(P), np.array(R), np.array(A), np.array(C), np.array(I)) if P else None
def hud(i):
    t = i / FPS; L = []; f = lambda a, b, v=7: min(1, max(0, (t - a) * v)) * min(1, max(0, (b - t) * v)); a = min(1, max(0, (2.6 - t) * 6)); L += [('What if you hit a', 540, 215, 78, '#ffffff', a, 1), ('SPEED BUMP', 540, 325, 170, '#ffd23c', a, 1), ('at 1,000 km/h?', 540, 440, 96, '#ffffff', a, 1)]
    if 2.6 < t < T_BANG + 1.1: v = vk(t); v = round(v) if v < 100 else round(v / 5) * 5; L.append((f'{v:,} km/h', 540, 255, 176, '#ffd23c', f(2.6, T_BANG + 1.1), 1))
    for k, (tb, l) in enumerate(zip(TB, LIFT)):
        if k: L.append((f'car lifts {l} cm', 540, 390, 78, '#ffffff', f(tb + .15, tb + 1.15 if k < 4 else T_BANG - .05), 1)); L.append((f'slow motion', 540, 480, 46, '#ffffff', .85 * f(tb - .6, tb + .9), 1))
    L.append(('faster = smoother?!', 540, 1440, 78, '#ffffff', f(9.4, 11.0), 1)); L.append(('the bump? fine.', 540, 1440, 84, '#ffffff', f(12.05, T_BANG - .02, 12), 1)); L.append(('the TYRES? not fine.', 540, 1440, 90, '#ffd23c', f(T_BANG + .12, T_BANG + 2.0), 1)); L.append(('spinning at 24,600 g', 540, 390, 74, '#ffffff', f(T_BANG + .25, T_BANG + 1.1), 1))
    if t > T_BANG + 1.1: d = np.interp(tau(t), SL[:, 0], SL[:, 1]); L += [('still sliding' if t < T_END else 'stopped after', 540, 165, 66, '#ffffff', f(T_BANG + 1.1, 99), 1), (f'{round(float(d)):,} m', 540, 290, 184, '#ffd23c', f(T_BANG + 1.1, 99), 1), (f'{vk(t):,.0f} km/h', 540, 420, 66, '#ffffff', f(T_BANG + 1.1, T_END), 1)]
    return L
def cues():
    L = [(0, 'wind', .5, 3)]
    for k, tb in enumerate(TB): L += [(tb - .30, 'hit', .35 + .12 * k, 2), (tb + .05, 'hit', .25 + .1 * k, 2)] + ([(tb + .75, 'whoosh', .5 + .15 * k, 1.5), (tb + .9, 'roar', .2 + .1 * k, 1.8)] if k < 4 else [])
    return L + [(TB[4] - .35, 'suck', .6, 1.6), (T_BANG, 'boom', 1.1), (T_BANG, 'debris', .9, 2.5), (T_BANG + .8, 'roar', .9, 5.), (T_BANG + .8, 'debris', .9, 4.8), (T_BANG + .9, 'rumble', .8, 5), (T_END - .1, 'hit', .4)]
MUSIC = dict(root=40, bpm=128, gain=1.0, silence=[(TB[4] - .2, T_BANG)])
