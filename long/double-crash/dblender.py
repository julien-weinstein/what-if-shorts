# Test-site scenes for the doubling crash.  blender python dblender.py all [pct] [spp] | FRAMES [pct] [spp]  -> out/dc/f/NNNNN.jpg   (dfilm.py holds the shots)
# Axes here: +y = into the wall (face at y = 0), +x = towards the usual camera side, z up.  Simulation (x, y, z) -> (-y, x, z).
import sys, os, math, time, json; R_ = '/home/user/what-if-shorts/'; os.chdir(R_); sys.path[:0] = [R_ + 'long/double-crash', R_ + 'blender', R_ + 'long/any-height', R_ + 'long/no-friction']; import numpy as np, bpy
from softkit import *; import softkit as K, jsets as J; from pieces import cells
def slabs(name, m, z, x0, x1, y0, y1): return boxes(name, [((x0 + x1) / 2, (y0 + y1) / 2, z - .25)], [(x1 - x0, y1 - y0, .5)], m)
S_TNT = [(3.0 + .9 * i, -127. + .6 * j, .2 + .41 * k) for i in range(4) for j in range(2) for k in range(5)]   # 40 crates of 50 kg = 2 t
rot = lambda P: np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1); FPS = 30; WR_ = .32; V_ = {}
def lat(k):   # bending-metal run
    if k not in V_: Z = np.load(f'out/bl/dbl/{k}.npz'); V_[k] = dict(X=rot(Z['X']), A=Z['A'], W=np.concatenate([rot(Z['AW'][..., :3]), Z['AW'][..., 3:]], -1), dt=float(Z['dt'])); V_[k]['W'][0] = V_[k]['W'][1]
    return V_[k]
def mpm(k):
    if k not in V_:
        Z = np.load(f'out/dc/p{k}.npz'); g = np.random.default_rng(k); D = {a: Z[a] for a in Z.files}; n = len(D['s']); D['C'] = rot(D['C']); D['F'] = rot(D['F']); D['w0'] = g.uniform(0, 6.28, (n, 2)); D['w1'] = g.uniform(-1, 1, (n, 2)) * np.minimum(45, np.linalg.norm(D['v'], axis=1) / np.maximum(D['s'], .03) * .08)[:, None]; D['S'] = np.stack([D['s'] * g.uniform(.6, 1.5, n), D['s'] * g.uniform(.5, 1.1, n), np.maximum(.01, D['s'] * g.uniform(.08, .30, n))], 1)
        if 'B' in D: m = len(D['bv']); D['Q'] = rot(cells()); D['B'], D['G'], D['R'], D['RF'] = rot(D['B']), rot(D['G']), rot(D['R']), rot(D['RF']); a = g.normal(size=(m, 3)); D['ax'] = a / np.linalg.norm(a, axis=1)[:, None]; D['sp'] = np.where(D['mv'], g.uniform(-1, 1, m) * np.minimum(5, .35 * np.linalg.norm(D['bv'], axis=1)), 0); D['rw'] = g.uniform(0, 6.28, (len(D['rs']), 2)); D['r1'] = g.uniform(-14, 14, (len(D['rs']), 2))
        V_[k] = D
    return V_[k]
def along(A, F, dt, t):   # simulated part, then free flight (steps of 10 ms)
    T1 = (len(A) - 1) * dt
    if t < T1: s = max(0, t) / dt; i = min(int(s), len(A) - 2); return A[i] + (A[i + 1] - A[i]) * (s - i)
    s = min((t - T1) / .01, len(F) - 1.001); i = int(s); return F[i] + (F[i + 1] - F[i]) * (s - i)
def conc(name, a, b_, attrn=None, st=False):
    m, t, b = mat(name, rough=.92); src = None
    def nz(sc, det):
        q = noise(t, sc, det, .62)
        if attrn: n = q.node; t.links.new(nd(t, 'ShaderNodeAttribute', attribute_name=attrn).outputs['Vector'], n.inputs['Vector'])
        return q
    c = ramp(t, nz(1.3, 12.), [(.3, a), (.7, b_)])
    if st:   # soot and paint left where the car hit; ST = how much
        global ST
        ST = nd(t, 'ShaderNodeValue'); ST.outputs[0].default_value = 0; p = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(nd(t, 'ShaderNodeAttribute', attribute_name=attrn).outputs['Vector'], p.inputs[0]); d = J.mth(t, 'SQRT', J.mth(t, 'ADD', J.mth(t, 'POWER', J.mth(t, 'MULTIPLY', p.outputs[0], .75), 2.), J.mth(t, 'POWER', J.mth(t, 'SUBTRACT', p.outputs[2], .8), 2.)))
        n1 = nz(2.4, 10.); q = J.mth(t, 'SUBTRACT', J.mth(t, 'MULTIPLY', ST.outputs[0], J.mth(t, 'ADD', .55, J.mth(t, 'MULTIPLY', n1, 1.1))), d); q = J.mth(t, 'MINIMUM', J.mth(t, 'MAXIMUM', J.mth(t, 'MULTIPLY', q, .75), 0.), .92); f2 = J.mth(t, 'LESS_THAN', p.outputs[1], .3); q = J.mth(t, 'MULTIPLY', q, f2); c = J.mixc(t, q, c, ramp(t, nz(5., 8.), [(.35, (.020, .020, .021)), (.62, (.062, .058, .056))]))
    t.links.new(c, b.inputs['Base Color']); bump(t, b, nz(9., 8.), .35, .02); return m
class Site:
    def __init__(S, steel=False):
        global CP; J.sky(27, 222, .085); K.build_car(J, '245789'); S.g = g = np.random.default_rng(5); wt = J.M_('paint_w', (.74, .73, .68), .7)
        am, t, b = mat('asph', rough=.85); t.links.new(ramp(t, noise(t, 1.1, 10., .62), [(.32, (.085, .083, .082)), (.7, (.155, .15, .148))]), b.inputs['Base Color']); ap, t, b = mat('apron', rough=.88); t.links.new(ramp(t, noise(t, .5, 9., .6), [(.3, (.27, .265, .255)), (.7, (.37, .36, .345))]), b.inputs['Base Color'])
        lawn, t, b = mat('lawnm', rough=.95); t.links.new(ramp(t, noise(t, .12, 5., .55), [(.3, (.10, .16, .035)), (.7, (.20, .27, .07))]), b.inputs['Base Color'])
        slabs('lawn', lawn, -.03, -1800, 1800, -1800, 1800); slabs('apr', ap, -.01, -26, 26, -34, 46); slabs('road', am, .0, -4.2, 4.2, -900, 0.); boxes('jo', [(x, 6, -.008) for x in np.arange(-19.5, 26, 6.5)], [(.05, 80, .006)] * 7, J.M_('jn', (.15, .15, .145), .9)); boxes('jo2', [(0, y, -.008) for y in np.arange(-28, 46, 6.5)], [(52, .05, .006)] * 12, J.M_('jn', None))
        boxes('dash', [(0, y, .004) for y in np.arange(-400, -6, 4.)], [(.14, 1.9, .008)] * 99, wt); boxes('edge', [(s * 4.0, -450, .004) for s in (-1, 1)], [(.12, 900, .008)] * 2, wt)
        J.far(g, 420, 1200, 300, (18, 90), name='sfar', clear=lambda x, y: True); J.hills(); [J.tree((g.uniform(-75, -48), y, 0), g.uniform(6, 11), g) for y in np.arange(-190, 150, 11.)]; [J.tree((g.uniform(60, 95), y, 0), g.uniform(6, 11), g) for y in np.arange(-190, 150, 14.)]
        if steel:
            S.wall = [boxes('steel', [(0, 5., 3.5)], [(14, 10, 7)], J.M_('stl10', (.36, .38, .40), .32, metal=1.))]; S.wall += [boxes('rib', [(x, -.03, 3.5) for x in np.arange(-6.8, 7, 1.7)], [(.10, .06, 7)] * 9, J.M_('rb', (.22, .23, .25), .4, metal=1.))]
            S.tnt = [boxes('crate', [(x, y, z) for x, y, z in S_TNT], [(.86, .56, .40)] * len(S_TNT), J.wood('crt', (.30, .17, .07), (.48, .30, .14), 7., .75))]; bev(S.tnt[0], .012, 1); S.tnt += [J.text3('TNT', .26, (x - .0, y - .285, z), (math.pi / 2, 0, 0), J.M_('redt', (.55, .02, .015), .6)) for x, y, z in S_TNT if y < -126.7]
        else:
            CP = rot(cells()); n = len(CP); F = (np.array([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4); o = mesh('wall', CP.reshape(-1, 3), F, conc('conc', (.25, .24, .225), (.40, .385, .36), 'rest', True)); attr(o, 'rest', CP.reshape(-1, 3).astype('f4'), 'FLOAT_VECTOR'); S.wall = [o]; S.stripe = boxes('strp', [(x, -.006, .35) for x in np.arange(-4.7, 4.8, 1.)], [(.5, .012, .7)] * 10, J.M_('hz', (.85, .55, .02), .6)); S.stripe2 = boxes('strk', [(x, -.006, .35) for x in np.arange(-4.2, 4.9, 1.)], [(.5, .012, .7)] * 10, J.M_('hk', (.03, .03, .03), .6))
        rub = conc('rubb', (.34, .33, .31), (.55, .54, .50)); S.M = [bpy.data.materials['cpaint'], J.M_('glb', (.5, .7, .75), .08, spec=1.), J.M_('stl', (.33, .33, .35), .35, metal=1.), J.M_('trm', (.05, .05, .055), .6), J.M_('trm2', (.02, .02, .02), .8)]; S.PC = {}; S.rub = rub; S.RB = None
        S.sit = J.person if 0 else None; K.BODY.hide_render = True; [setattr(o, 'hide_render', True) for o in K.BITS]; S.steel = steel; S.ref = J.model('car') if 0 else None; S.extra = {}
    def pieces(S, k):   # box meshes for the pieces of crash k
        if S.PC.get('k') == k: return
        for o in S.PC.get('o', []): o and bpy.data.objects.remove(o)
        D = mpm(k); S.PC = dict(k=k, o=[]); S.PC['ix'] = [np.nonzero(D['k'] == a)[0] for a in range(5)]
        for a, ix in enumerate(S.PC['ix']): S.PC['o'].append(boxes(f'pc{a}', np.zeros((len(ix), 3)), np.ones((len(ix), 3)), S.M[a]) if len(ix) else None)
        S.PC['o'].append(boxes('rub', np.zeros((len(D['rs']), 3)), np.ones((len(D['rs']), 3)), S.rub) if 'R' in D and len(D['rs']) > 100 else None)
    def put(S, q, t, sp, f3):   # q = shot, t = simulated time, sp = simulated seconds per film frame
        k = q['kmh']; far = np.array([0, 0, -900.]); hide = q.get('nocar'); Yoff = q.get('y0', 0.)
        if k <= 200:
            Z = lat(k); X_ = Z['X']
            def st(key, tt): a = Z[key]; s = min(max(tt, 0) / Z['dt'], len(a) - 1.001); i = int(s); v = a[i] * (1 - (s - i)) + a[i + 1] * (s - i); d = k / 3.6 * min(0, tt); return v + (np.array([0, d, 0]) if key == 'X' else d / WR_ if key == 'A' else 0)
            X = st('X', t).astype(float); vel = (st('X', t + sp / 2) - st('X', t - sp / 2)) * FPS; kf = [(f, st('X', t + d * sp), st('A', t + d * sp), st('W', t), np.array([0, 1., 0])) for f, d in ((2, -.5), (4, .5))]; clip = None
        else:
            v = k / 3.6; Z = lat(200); y = Z['X'][0].copy(); y0 = -.05 - y[:NN, 1].max(); X = (y + [0, y0 + v * t, 0]).astype(float); vel = np.zeros_like(X) + [0, v * sp * FPS, 0]; kf = [(f, X + [0, d * sp * v, 0], Z['A'][0] + v * t / WR_, Z['W'][0], np.array([0, 1., 0])) for f, d in ((2, -.5), (4, .5))]; clip = .02
        gone = hide or (k > 200 and v * t > 4.4); X = X + [0, Yoff, 0]
        if gone: X = X + far; kf = [(f, x + far, a, w, fw) for f, x, a, w, fw in kf]; vel = vel * 0
        elif Yoff: kf = [(f, x + [0, Yoff, 0], a, w, fw) for f, x, a, w, fw in kf]
        K.put_car(X, vel, kf)
        if clip is not None and not gone:      # the crushed front stays at the wall face
            for o, *_ in K.DV: n = len(o.data.vertices); p = np.empty(n * 3, 'f4'); o.data.vertices.foreach_get('co', p); p = p.reshape(-1, 3); c = p[:, 1] > clip; p[c, 1] = clip; setco(o, p); u = np.repeat(np.float32([[0, v * sp * FPS, 0]]), n, 0); u[c] = 0; attr(o, 'velocity', u, 'FLOAT_VECTOR')
            for w, (e, *_) in enumerate(K.WH):
                if X[NN + w, 1] > -.15: e.animation_data_clear(); e.location = far
        if k > 200 and not q.get('intact'):
            S.pieces(k); D = mpm(k); dt = float(D['dt']); P = lambda tt: along(D['C'], D['F'], dt, tt); C = P(t); U = (P(t + sp / 2) - P(t - sp / 2)) * FPS; hit = D['C'][0][:, 1] + v * max(t, 0) > -.12; on = (np.linalg.norm(C - D['C'][0] - [0, v * min(max(t, 0), 9), 0], axis=1) > .22) & (t > 0) & hit; sz = D['S'] * np.where(on, 1, 0)[:, None]
            C = np.where(on[:, None], C, far); w = D['w0'] + D['w1'] * max(0, t)
            for a, ix in enumerate(S.PC['ix']):
                if len(ix): o = S.PC['o'][a]; setco(o, tumble(C[ix], sz[ix], w[ix])); attr(o, 'velocity', np.repeat(U[ix].astype('f4'), 8, 0), 'FLOAT_VECTOR')
            r = S.PC['o'][5]
            if r: P = lambda tt: along(D['R'], D['RF'], float(D['bdt']), tt); C = P(t); U = (P(t + sp / 2) - P(t - sp / 2)) * FPS; on = np.linalg.norm(C - D['R'][0], axis=1) > .10; setco(r, tumble(np.where(on[:, None], C, far), np.stack([D['rs'], D['rs'] * .8, D['rs'] * .6], 1) * on[:, None], D['rw'] + D['r1'] * max(0, t))); attr(r, 'velocity', np.repeat(U.astype('f4'), 8, 0), 'FLOAT_VECTOR')
        elif S.PC.get('o'): [setco(o, np.zeros((len(o.data.vertices), 3)) + far) for o in S.PC['o'] if o]
        if S.steel: [setattr(o, 'hide_render', not q.get('tnt')) for o in S.tnt]
        if not S.steel:
            for o in S.wall: o.hide_render = bool(q.get('nowall'))
            ST.outputs[0].default_value = 0 if k < 200 or t <= 0 or q.get('intact') else {200: .7, 400: 1.6, 800: 2.4, 1600: 3.0, 3200: 2.6, 6400: 3.4}[k] * (1 - math.exp(-t * (k / 3.6) / 3.))
            if k >= 1600 and not q.get('intact'):
                D = mpm(k); P = lambda tt: along(D['B'], D['G'], float(D['bdt']), tt); B = P(t) if t > 0 else D['B'][0] * 0; T1 = len(D['B']) * float(D['bdt']); th = D['sp'] * max(0, min(t, 2.2) - T1); c = D['Q'].mean(1); v0 = D['Q'] - c[:, None]; a = D['ax'][:, None]; cs, sn = np.cos(th)[:, None, None], np.sin(th)[:, None, None]; vr = v0 * cs + np.cross(np.broadcast_to(a, v0.shape), v0) * sn + a * (v0 * a).sum(-1, keepdims=True) * (1 - cs); setco(S.wall[0], vr + (c + B)[:, None]); U = (P(t + sp / 2) - P(t - sp / 2)) * FPS if t > sp else B * 0; attr(S.wall[0], 'velocity', np.repeat(U.astype('f4'), 8, 0), 'FLOAT_VECTOR')
            else: setco(S.wall[0], CP); attr(S.wall[0], 'velocity', np.zeros((len(CP) * 8, 3), 'f4'), 'FLOAT_VECTOR')
            br = k >= 3200 and t > 0 or q.get('nowall'); S.stripe.hide_render = S.stripe2.hide_render = bool(br)
        # judges: q['jd'] = (x, y, turn in degrees), q['up'] = (film second the cards go up, cards)
        jd = q.get('jd'); s = f3; up = q.get('up'); on = bool(up) and s > up[0]; a = sm((s - up[0]) / .14) if on else 0; Rz = Matrix.Rotation(math.radians(jd[2] if jd else 0), 3, 'Z')
        def at(x, y, z): return Vector((jd[0], jd[1], 0)) + Rz @ Vector((x, y, z)) if jd else Vector(far)
        for j in range(3):
            for m in (0, 1): o = K.JD[j][m]; o.hide_render = not jd or m != int(on); o.location = at(0, (j - 1) * 1.12, 0); o.rotation_euler = (0, 0, math.radians(jd[2] if jd else 0))
            for (ch, jj), (b, t_) in K.CARD.items():
                if jj == j: b.hide_render = t_.hide_render = not (on and jd and ch == up[1][j]); b.location = at(.15, (j - 1) * 1.12, 1.45 + a); t_.location = at(.18, (j - 1) * 1.12, 1.45 + a); b.rotation_euler = (0, 0, math.radians(jd[2] if jd else 0)); t_.rotation_euler = (Rz.to_4x4() @ Matrix.Rotation(math.pi / 2, 4, 'Z') @ Matrix.Rotation(math.pi / 2, 4, 'X')).to_euler()
        for o in K.JD[3]: o.hide_render = not jd; o.location = at(.7, 0, 0); o.rotation_euler = (0, 0, math.radians(jd[2] if jd else 0))
class Houses:   # 130 km away: five houses in the shock wave (house_sim.py)
    def __init__(S):
        J.sky(27, 222, .085); S.Z = Z = {a: v for a, v in np.load('out/dc/house.npz').items()}; g = np.random.default_rng(2); lawn, t, b = mat('lawnm', rough=.95); t.links.new(ramp(t, noise(t, .12, 5., .55), [(.3, (.09, .15, .035)), (.7, (.18, .25, .07))]), b.inputs['Base Color']); boxes('lawn', [(0, 0, -.06)], [(3000, 3000, .1)], lawn); am = J.M_('as2', (.10, .10, .102), .9); boxes('rd', [(-13, 0, -.03)], [(7, 3000, .08)], am); boxes('ds', [(-13, y, .012) for y in np.arange(-90, 90, 4.)], [(.13, 1.9, .008)] * 45, J.M_('paint_w', (.74, .73, .68), .7))
        J.hills(); [J.tree((g.uniform(24, 60), y, 0), g.uniform(6, 10), g) for y in np.arange(-70, 90, 9.)]; S.o = []; wc = [(.62, .50, .34), (.30, .40, .46), (.66, .64, .58), (.52, .22, .15), (.42, .47, .33)]
        for h in range(5):
            for k in range(6):
                ix = np.nonzero((Z['h'] == h) & (Z['k'] == k))[0]; m = J.M_(f'w{h}', wc[h], .85) if k < 3 else J.M_('fl', (.45, .33, .20), .8) if k == 3 else J.wood('tile', (.17, .055, .035), (.27, .09, .05), 5., .8, planks=.32) if k == 4 else J.M_('brk', (.38, .13, .08), .9)
                if k == 4 and h: m = bpy.data.materials['tile']
                S.o.append((ix, boxes('hp', np.zeros((len(ix), 3)), np.ones((len(ix), 3)), m)))
        S.w = []; wi = np.nonzero((Z['k'] == 1) | (Z['k'] == 2))[0]; S.w = [(wi, boxes('win', np.zeros((len(wi), 3)), np.ones((len(wi), 3)), J.M_('dkglass', (.012, .018, .025), .06, spec=1.)), .56, 1.25), (wi, boxes('wf', np.zeros((len(wi), 3)), np.ones((len(wi), 3)), J.M_('trim', (.80, .78, .72), .5)), .66, 1.12)]
    def at(S, t): Z = S.Z; s = min(max(t, 0) / float(Z['dt']), len(Z['P']) - 1.001); i = int(s); f = s - i; q0, q1 = Z['Q'][i], Z['Q'][i + 1]; q1 = np.where((q0 * q1).sum(1, keepdims=True) < 0, -q1, q1); q = q0 + (q1 - q0) * f; q /= np.linalg.norm(q, axis=1, keepdims=True); return Z['P'][i] * (1 - f) + Z['P'][i + 1] * f, q
    def put(S, q, t, sp, f3):
        def V(tt):
            P, Q = S.at(tt); w, x, y, z = Q.T; R = np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(-1, 3, 3); return P, R
        def vv(ix, tt, a=1., th=1.): P, R = V(tt); sz = S.Z['S'][ix] * 2; thin = sz == sz.min(1, keepdims=True); sz = sz * np.where(thin, th, a); return np.einsum('nij,nkj->nki', R[ix], CUBE[None] * sz[:, None]) + P[ix][:, None]
        for ix, o, a, th in [(i, o, 1., 1.) for i, o in S.o] + S.w: setco(o, vv(ix, t, a, th)); attr(o, 'velocity', ((vv(ix, t + sp / 2, a, th) - vv(ix, t - sp / 2, a, th)) * FPS).astype('f4'), 'FLOAT_VECTOR')
def sm(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
def scene(env, pct, spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); getattr(J, 'MATS', {}).clear(); sc, co = setup(pct, spp, bounces=3, blur=.5); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; r.fps = FPS; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = float(os.environ.get('EXPO', '-.15')); sc.cycles.denoising_quality = 'FAST'; sc.cycles.denoising_input_passes = 'RGB_ALBEDO'; return sc, co, Houses() if env == 'house' else Site(env == 'steel')
def render(sc, co, S, q, s, fn):
    [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; sp = max(1e-6, (q['tf'](s + .01) - q['tf'](s - .01)) / .02 / FPS); t = q['tf'](s); u = lambda d: min(1., max(0., (s + d / FPS) / q['len'])); S.put(q, t, sp, s)
    for d, fr in ((-.5, 2), (.5, 4)): aim(co, q['cam'](u(d), s + d / FPS), fr)
    for fc in co.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(k, 'interpolation', 'LINEAR') for k in fc.keyframe_points]
    co.data.clip_start = .05; co.data.clip_end = 9000; sc.frame_set(3); sc.render.filepath = fn + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.jpg', fn)
if __name__ == '__main__':
    import dfilm as FM; A = sys.argv; pct = int(A[2]) if len(A) > 2 else 50; spp = int(A[3]) if len(A) > 3 else 3; out = os.environ.get('OUT', 'out/dc/f') + '/'; os.makedirs(out, exist_ok=True); fr = range(FM.TOT) if A[1] == 'all' else [int(x) for x in A[1].split(',')]; last = None; todo = {}
    for f in fr:
        i, s = FM.FR[f]; q = FM.S[i]
        if q['kind'] == 'b' and not (A[1] == 'all' and q.get('two') and (f - q['a']) % 2 and f != q['a'] + q['n'] - 1): todo.setdefault(q.get('env', 'site'), []).append((f, q, s))
    for env, L in todo.items():
        for f, q, s in L:
            fn = f'{out}{f:05d}.jpg'
            if os.path.exists(fn): continue
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            if env != last: t0 = time.time(); sc, co, S = scene(env, pct, spp); last = env; print(env, 'built', round(time.time() - t0, 1), flush=True)
            t0 = time.time(); render(sc, co, S, q, s, fn); os.remove(fn + '.lock'); print(f, q['sc'], round(time.time() - t0, 1), flush=True)
