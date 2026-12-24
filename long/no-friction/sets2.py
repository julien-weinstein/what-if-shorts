from sets import *; from sets import _ico; from phys import P as PARTS
SKIN = [(.62, .36, .22), (.30, .16, .09), (.74, .50, .36), (.44, .25, .15)]; SH = [(.80, .10, .04), (.05, .25, .45), (.70, .50, .05), (.10, .35, .20), (.45, .10, .35), (.75, .75, .72), (.85, .35, .08), (.12, .40, .42)]
val = lambda y: np.where(np.abs(y) < 9, 0, np.where(np.abs(y) < 25, math.tan(math.radians(10)) * (np.abs(y) - 9) ** 2 / 32, math.tan(math.radians(10)) * (np.abs(y) - 17)))
def strip(name, x0, x1, dz, m, ys=np.linspace(-150, 150, 301), th=0): z = val(ys) + dz; v = np.concatenate([np.stack([np.full_like(ys, x), ys, z], 1) for x in (x0, x1)]); n = len(ys); i = np.arange(n - 1); f = [np.stack([i, i + n, i + n + 1, i + 1], 1)]; 
def road(name, x0, x1, dz, m, ys=None):
    ys = np.linspace(-150, 150, 401) if ys is None else ys; n = len(ys); z = val(ys) + dz; v = np.concatenate([np.stack([np.full(n, x), ys, z], 1) for x in (x0, x1)]); i = np.arange(n - 1); return mesh(name, v, np.stack([i, i + n, i + n + 1, i + 1], 1), m, True)
class Street:
    def __init__(s, _):
        s.T = T = Take('street'); g = np.random.default_rng(4); n = len({q.split('_')[0] for q in T.ix if q[0] == 'p' and '_' in q and '|' not in q}); s.men = [Man(f'p{i}_', pmat(f'pm{i}', RED if i == 0 else SH[(i * 3 + 1) % 8], NAVY if i == 0 else [(.10, .08, .07), (.20, .22, .25), (.05, .08, .16)][i % 3], SKIN[0 if i == 0 else i % 4])) for i in range(n)]; s.S = Set(T, men=s.men)
        a, t, b = mat('asph', rough=.8); t.links.new(ramp(t, noise(t, 1.2, 9., .65), [(.3, (.085, .085, .09)), (.7, (.14, .14, .145))]), b.inputs['Base Color']); road('rd', -6.4, 6.4, 0, a); w = M_('paint_w', (.72, .71, .66), .7); wk = M_('walk', (.44, .42, .39), .9); cb = M_('curb', (.55, .53, .5), .9); [road('wk', *sorted((sx * 6.4, sx * 11)), .0, wk) for sx in (-1, 1)]; [road('cb', *sorted((sx * 6.35, sx * 6.55)), .012, cb) for sx in (-1, 1)]
        for y in np.arange(-148, 148, 5.): road('ds', -.07, .07, .012, w, np.linspace(y, y + 2.2, 4))
        [road('ed', *sorted((sx * 4.35, sx * 4.45)), .012, w) for sx in (-1, 1)]
        for y0 in (-13, 13, -58, 58):
            for x in np.arange(-5.8, 5.9, 1.05): road('zb', x, x + .55, .013, w, np.linspace(y0 - 1.5, y0 + 1.5, 4))
        # rows of houses on both sides, stepping with the hill
        pal = [(.62, .28, .18), (.72, .60, .36), (.34, .46, .48), (.66, .64, .58), (.48, .30, .34), (.40, .50, .34), (.74, .44, .26), (.30, .36, .46)]; HM = [mat(f'h{i}', c, .9)[0] for i, c in enumerate(pal)]; tr = M_('trim', (.80, .78, .72), .5); gl = M_('dkglass', (.012, .018, .025), .06, spec=1.); rf = M_('roof', (.20, .08, .055), .9); dr = [M_(f'dr{i}', c, .4, coat=.4) for i, c in enumerate(((.50, .05, .03), (.03, .14, .26), (.05, .20, .12)))]; WC, WS, TC, TS = [], [], [], []
        for sx in (-1, 1):
            y = -152.
            while y < 150:
                wd = g.uniform(7, 10); h = g.uniform(7, 11.5); yc = y + wd / 2; z0 = float(val(np.array([y, y + wd])).max()); zl = float(val(np.array([y, y + wd])).min()) - 1; x = sx * 14.6; bx('ho', (x, yc, (z0 + h + zl) / 2), (7.2, wd - .1, z0 + h - zl), HM[g.integers(8)]); f = sx * 11.0
                if g.random() < .6: v = np.array([(x - 3.9, y, z0 + h), (x + 3.9, y, z0 + h), (x + 3.9, y + wd, z0 + h), (x - 3.9, y + wd, z0 + h), (x, y, z0 + h + 2.6), (x, y + wd, z0 + h + 2.6)]); mesh('rf', v, np.array([(1, 2, 5, 4), (3, 0, 4, 5)]), rf); mesh('gb', v, np.array([(0, 1, 4), (2, 3, 5)]), HM[g.integers(8)])
                else: TC.append((f, yc, z0 + h)); TS.append((.7, wd, .5))
                k = 3 if wd > 8.4 else 2
                for r in range(int((h - 1) // 2.9)):
                    for j in range(k):
                        yy = y + wd * (j + .5) / k; zz = z0 + 1.75 + 2.9 * r
                        if r == 0 and j == 0: bx('dr', (f + sx * -.03, yy, z0 + 1.1), (.12, 1.05, 2.2), dr[g.integers(3)]); TC.append((f, yy, z0 + 2.3)); TS.append((.22, 1.3, .14)); continue
                        WC.append((f, yy, zz)); WS.append((.10, 1.1, 1.5)); TC += [(f, yy, zz - .82), (f, yy, zz + .82)]; TS += [(.26, 1.4, .12), (.2, 1.3, .12)]
                y += wd
        boxes('wins', WC, WS, gl); boxes('trims', TC, TS, tr); po = M_('pole', (.05, .07, .07), .5, metal=.5)
        for y in np.arange(-136, 140, 17.):
            for sx in (-1, 1):
                z = float(val(y)); lathe('lp', [(0, 0), (.13, 0), (.10, .5), (.055, .6), (.045, 5.2), (0, 5.2)], po, 14, (sx * 10.2, y, z)); bx('la', (sx * 9.6, y, z + 5.2), (1.3, .07, .07), po); bx('lh', (sx * 9.1, y, z + 5.12), (.5, .22, .10), tr, .03)
        for y in np.arange(-128, 132, 17.):
            if g.random() < .75: [tree((sx * 10.0, y + g.uniform(-2, 2), float(val(y))), g.uniform(4.5, 6.5), g) for sx in (-1, 1)]
        for sg in (-1, 1): ground(f'hl{sg}', (.06, .13, .03), (.13, .19, .05), .05, (900, 300), z=float(val(150)) - .3).location = (0, sg * 301, 0)
        [road('side', *sorted((sx * 10.9, sx * 500)), -.12, M_('sidegr', (.09, .16, .04), .95)) for sx in (-1, 1)]
        v, f = _ico(); hm = M_('hills', (.08, .13, .09), 1.)
        for i in range(12): a = i * .55; R_ = 480; mesh('hill', v * [120, 120, g.uniform(45, 80)] + [R_ * math.cos(a), R_ * math.sin(a), 5], f, hm, True)
        sky(40, 64, .11)
    def key(s, t, fr): s.S.key(t, fr)
    def put(s, t, sp): s.S.put(t, sp)
class Pole:   # simulated on a flat floor with tilted gravity (a 7 degree street); the camera is rolled to match
    def __init__(s, _):
        s.T = T = Take('pole'); s.men = [Man('m_', pmat('hero', RED, NAVY))]; s.S = Set(T, men=s.men); a, t, b = mat('asph', rough=.8); t.links.new(ramp(t, noise(t, 1.6, 9., .65), [(.3, (.085, .085, .09)), (.7, (.15, .15, .155))]), b.inputs['Base Color']); bump(t, b, noise(t, 90., 3.), .35, .004); bx('rd', (0, 0, -.5), (13, 160, 1), a); w = M_('paint_w', (.72, .71, .66), .7); [bx('ds', (1.25, y, .003), (.13, 2.2, .006), w) for y in np.arange(-60, 60, 5.)]; wk = M_('walk', (.44, .42, .39), .9); [bx('wk', (sx * 8.3, 0, .06), (3.6, 160, .14), wk, .02) for sx in (-1, 1)]
        po = M_('pole', (.045, .10, .085), .4, metal=.4, coat=.4); lathe('lp', [(0, 0), (.0745, 0), (.0745, 3.6), (.06, 3.7), (.05, 4.6), (0, 4.6)], po, 40); bx('ar', (0, 0, 4.5), (1.5, .06, .06), po); [bx('lh', (sx * .75, 0, 4.4), (.3, .22, .18), M_('trim', (.80, .78, .72), .5), .04) for sx in (-1, 1)]
        g = np.random.default_rng(9); pal = [(.62, .28, .18), (.72, .60, .36), (.34, .46, .48), (.66, .64, .58), (.74, .44, .26)]; WC, WS, TC, TS = [], [], [], []
        for sx in (-1, 1):
            y = -80.
            while y < 80:
                wd = g.uniform(7, 10); h = g.uniform(7, 11); bx('ho', (sx * 13.8, y + wd / 2, h / 2 - 1), (7.2, wd - .1, h + 2), M_(f'q{g.integers(5)}_{0}', pal[g.integers(5)], .9)); f = sx * 10.2
                for r in range(3):
                    for j in range(2): yy, zz = y + wd * (j + .5) / 2, 1.75 + 2.9 * r; WC.append((f, yy, zz)); WS.append((.1, 1.2, 1.5)); TC += [(f, yy, zz - .82), (f, yy, zz + .82)]; TS += [(.26, 1.4, .12), (.2, 1.3, .12)]
                y += wd
        boxes('wins', WC, WS, M_('dkglass', (.012, .018, .025), .06, spec=1.)); boxes('trims', TC, TS, M_('trim', None))
        for y in np.arange(-70, 74, 12.): [tree((sx * 9.2, y, .1), g.uniform(4, 6), g) for sx in (-1, 1)]
        for kd, x, y, r in (('car', -5.4, 7, 0), ('car', 5.4, -8, 180), ('car', -5.4, 22, 0), ('bin', 7.4, 3, 0)): [(setattr(o, 'location', (x, y, .72 if kd == 'car' else .63)), setattr(o, 'rotation_euler', (0, 0, math.radians(r)))) for o in model(kd)] if kd != 'car' else None
        sky(44, 118, .11)
    def key(s, t, fr): pass
    def put(s, t, sp): s.S.put(t, sp)
class House:
    def __init__(s, _):
        s.T = T = Take('house'); g = np.random.default_rng(5); st, t, b = mat('stone', rough=.92); oi = nd(t, 'ShaderNodeObjectInfo'); tc = nd(t, 'ShaderNodeTexCoord'); n = nd(t, 'ShaderNodeTexNoise', i_Scale=7., i_Detail=8.); t.links.new(tc.outputs['Object'], n.inputs['Vector']); mx = nd(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1.; t.links.new(ramp(t, oi.outputs['Random'], [(0, (.46, .40, .32)), (.4, (.62, .56, .46)), (.75, (.52, .50, .47)), (1, (.72, .62, .46))]), mx.inputs[6]); t.links.new(ramp(t, n.outputs[0], [(.3, (.62, .60, .58)), (.7, (1.05, 1.05, 1.05))]), mx.inputs[7]); t.links.new(mx.outputs[2], b.inputs['Base Color']); bump(t, b, n.outputs[0], .5, .02); tm = tint('tile', [(.46, .13, .06), (.55, .18, .08), (.38, .10, .055), (.50, .20, .11)], .8); s.P = []
        S_ = np.load(R + 'out/nf/house_sizes.npz')['s']; 
        for k, i in T.ix.items():
            if k[0] == 's' and k[1:].isdigit(): o = bx(k, (0, 0, 0), S_[int(k[1:])][3:], st, .018, 2)
            elif k.startswith('roof'): o = bx(k, (0, 0, 0), (4.1, 1.92, .06), wood('beam', (.16, .09, .045), (.28, .17, .09), 6.))
            elif k[0] == 't' and '_' in k: o = bx(k, (0, 0, 0), (.4, .31, .028), tm, .006, 2)
            elif k == 'ball|ball': o = model('ball')
            else: continue
            for q in (o if isinstance(o, list) else [o]): q.rotation_mode = 'QUATERNION'; s.P.append((i, q))
        s.ix = [i for i, _ in s.P]; grass(); bx('pt', (0, 6, -.045), (1.2, 9, .1), M_('path', (.40, .36, .30), .95)); [tree((x, y, 0), h, g) for x, y, h in ((-7, -7, 7), (6, -9, 8), (-11, -3, 6), (10, -4, 6.5), (1, -14, 9), (-4, -16, 8), (14, -12, 9), (-15, -10, 9), (17, 2, 8), (-16, 8, 8))]; tf = M_('tuft', (.09, .19, .035), .9); V, F = [], []
        for i in range(5200): r_ = 2.6 + 15 * g.random() ** .8; a = g.uniform(0, 6.28); c = np.array([r_ * math.cos(a), r_ * math.sin(a), -.02]); h, w = g.uniform(.05, .16), g.uniform(0, 3.1); d = np.array([math.cos(w), math.sin(w), 0]) * .012; V += [c - d, c + d, c + [g.normal(0, .03), g.normal(0, .03), h]]; F.append((3 * i, 3 * i + 1, 3 * i + 2))
        mesh('tufts', np.array(V), np.array(F), tf)
        v, f = _ico(); hm = M_('hills', (.08, .13, .09), 1.); [mesh('hill', v * [90, 90, g.uniform(22, 45)] + [300 * math.cos(a), 300 * math.sin(a), 0], f, hm, True) for a in np.arange(0, 6.28, .5)]; sky(38, 40, .11)
    def key(s, t, fr):
        X, Q = s.T.at(t, s.ix)
        for (i, o), x, q in zip(s.P, X, Q): o.location = x; o.rotation_quaternion = q; o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr)
    def put(s, t, sp): pass
class Sand:
    def __init__(s, _):
        s.T = None; z = np.load(R + 'out/nf/sand.npz'); s.X, s.R, s.fps = z['X'], z['R'], float(z['fps']); g = np.random.default_rng(1); m, t, b = mat('grain', rough=.9); at_ = nd(t, 'ShaderNodeAttribute', attribute_name='tone'); t.links.new(ramp(t, at_.outputs['Fac'], [(0, (.40, .22, .09)), (.35, (.66, .43, .20)), (.7, (.78, .56, .30)), (1, (.86, .72, .48))]), b.inputs['Base Color']); s.m = m; s.tone = g.random(len(s.R)); s.o = None
        c, t, b = mat('yard', rough=.45); t.links.new(ramp(t, noise(t, .6, 8.), [(.3, (.24, .27, .28)), (.7, (.34, .37, .37))]), b.inputs['Base Color']); bx('fl', (0, 0, -.5), (60, 60, 1), c); jn = M_('jn', (.12, .13, .13), .9); [bx('j', (q, 0, .0008), (.02, 60, .0016), jn) for q in range(-27, 30, 3)]; [bx('j', (0, q, .0008), (60, .02, .0016), jn) for q in range(-27, 30, 3)]; w = M_('ywall', (.44, .20, .13), .9); [bx('w', c_, z_, w) for c_, z_ in (((0, 16, 1.6), (60, .4, 3.2)), ((-18, 0, 1.6), (.4, 60, 3.2)))]; [tree((x, 19 + g.uniform(0, 5), 0), g.uniform(7, 10), g) for x in range(-24, 26, 5)]; sky(36, 62, .11)
    def at(s, t): f = float(np.clip(t * s.fps, 0, len(s.X) - 1.01)); i = int(f); return s.X[i] * (1 - f + i) + s.X[i + 1] * (f - i)
    def key(s, t, fr): pass
    def put(s, t, sp): drop(s.o); a, b = s.at(t), s.at(t + .005); s.o = points('sand', a, s.R, s.m, (b - a) / .005 * sp * 12, s.tone)
class Fault:   # two sides of the crust as elastic waves: held by friction (strained), then the friction goes and the strain leaves as a wave
    def __init__(s, _):
        s.T = None; s.L, s.c, s.D = 260., 210., 13.; nx = 261; s.xs = np.linspace(0, s.L, nx); dx = s.xs[1]; dt = dx / s.c * .8; u = s.D / 2 * s.xs / s.L; v = np.zeros(nx); s.U = []; s.dt = dt
        for k in range(int(5 / dt)):
            s.U.append(u.copy()); a = np.zeros(nx); a[1:-1] = (u[2:] - 2 * u[1:-1] + u[:-2]); a[0] = 2 * (u[1] - u[0]); v += a * (s.c / dx) ** 2 * dt; v *= 1 - .12 * dt; v[-1] = 0; u = u + v * dt
        s.U = np.array(s.U); g = np.random.default_rng(3); s.obs = []; self = s
        gm, t, b = mat('field', rough=.95); at_ = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); sx = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(at_.outputs['Vector'], sx.inputs[0]); vo = nd(t, 'ShaderNodeTexBrick', i_Scale=.02, i_Mortar_Size=.012, i_Brick_Width=1.3, i_Row_Height=.8); t.links.new(at_.outputs['Vector'], vo.inputs[0]); vo.inputs['Color1'].default_value = (.10, .19, .035, 1); vo.inputs['Color2'].default_value = (.36, .30, .09, 1); vo.inputs['Mortar'].default_value = (.05, .10, .025, 1); wv = nd(t, 'ShaderNodeTexWave', i_Scale=.5, i_Distortion=.4); t.links.new(at_.outputs['Vector'], wv.inputs[0]); mx = nd(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = .45; t.links.new(vo.outputs[0], mx.inputs[6]); t.links.new(ramp(t, wv.outputs[0], [(.2, (.5, .5, .5)), (.8, (1.2, 1.2, 1.2))]), mx.inputs[7]); t.links.new(mx.outputs[2], b.inputs['Base Color'])
        rk, t, b = mat('rock', rough=.95); at_ = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); sp_ = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(at_.outputs['Vector'], sp_.inputs[0]); n = nd(t, 'ShaderNodeTexNoise', i_Scale=.035, i_Detail=8.); t.links.new(at_.outputs['Vector'], n.inputs['Vector']); mu = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(n.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 26; t.links.new(sp_.outputs[2], mu.inputs[2]); fr = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(mu.outputs[0], fr.inputs[0]); fr.inputs[1].default_value = 1 / 95; fr.inputs[2].default_value = .82; t.links.new(ramp(t, fr.outputs[0], [(0, (.16, .11, .09)), (.18, (.34, .22, .15)), (.24, (.52, .38, .24)), (.42, (.40, .20, .12)), (.5, (.60, .47, .32)), (.68, (.30, .24, .20)), (.8, (.50, .30, .17)), (.93, (.20, .13, .07))]), b.inputs['Base Color']); bump(t, b, n.outputs[0], .6, 1.5)
        def add(v, f, m, tone=None, smooth=False): o = mesh('q', v, f, m, smooth); attr(o, 'rest', v, 'FLOAT_VECTOR'); s.obs.append((o, np.asarray(v, float)))
        Y0, Y1, Z = -95., 260., -85.
        for sd in (-1, 1):
            X = sd * np.concatenate([[.0], np.geomspace(.4, 260, 90)]); Y = np.linspace(Y0, Y1, 60); A, B_ = np.meshgrid(X, Y, indexing='ij'); q = np.arange(A.size).reshape(A.shape); f = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); f = f if sd > 0 else f[:, ::-1]; add(np.stack([A.ravel(), B_.ravel(), 0 * A.ravel()], 1), f, gm)
            Zs = np.linspace(Z, 0, 24); A, B_ = np.meshgrid(X, Zs, indexing='ij'); q = np.arange(A.size).reshape(A.shape); f = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); add(np.stack([A.ravel(), 0 * A.ravel() + Y0, B_.ravel()], 1), f if sd > 0 else f[:, ::-1], rk)
            A, B_ = np.meshgrid(Y, Zs, indexing='ij'); f = np.stack([q[:0, :0].ravel()] * 4, -1) if 0 else None; q = np.arange(A.size).reshape(A.shape); f = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); add(np.stack([0 * A.ravel() + sd * .02, A.ravel(), B_.ravel()], 1), f[:, ::-1] if sd > 0 else f, rk)
        def ribbon(y, w, z, m, x0=-259, x1=259, gap=None):
            for sd in (-1, 1): X = sd * np.concatenate([[.03], np.geomspace(.5, 259, 80)]); n_ = len(X); v = np.concatenate([np.stack([X, np.full(n_, y + d), np.full(n_, z)], 1) for d in (-w / 2, w / 2)]); i = np.arange(n_ - 1); f = np.stack([i, i + 1, i + 1 + n_, i + n_], 1); add(v, f if sd > 0 else f[:, ::-1], m)
        asp = M_('asph2', (.10, .10, .105), .85); wh = M_('paint_w', (.72, .71, .66), .7); ribbon(0, 11, .10, asp); ribbon(-4.9, .3, .14, wh); ribbon(4.9, .3, .14, wh); ribbon(.35, .22, .14, M_('yel', (.75, .45, .03), .7)); ribbon(-.35, .22, .14, M_('yel', None)); ribbon(-62, 4, .08, M_('dirt', (.33, .22, .12), .95)); ribbon(96, 7, .09, asp)
        def many(C, S_, m): v = (np.asarray(C)[:, None] + CUBE[None] * np.asarray(S_)[:, None]).reshape(-1, 3); f = (FACES[None] + (np.arange(len(C)) * 8)[:, None, None]).reshape(-1, 4); add(v, f, m)
        fc = [(x, y, 1.0) for y in (-30, 34, 70) for x in np.arange(-255, 256, 3.0) if abs(x) > .5]; many(fc, [(.35, .35, 2.2)] * len(fc), M_('post', (.70, .66, .58), .9)); 
        for y in (-30, 34, 70): [ribbon(y, .30, zz, M_('post', None)) for zz in (1.1, 1.8)]
        v, f = _ico(); s.tr = []
        for y in (17, -17, 52, 118, 140, 165, 190):
            for x in np.arange(-240, 241, 14.) + g.uniform(-3, 3, 35):
                if abs(x) < 5 or g.random() < .25: continue
                h = g.uniform(6, 10); q = v[::1]; o = mesh('t', q * [h * .30, h * .30, h * .42] * (1 + .15 * np.sin(q[:, :1] * 5 + x)), f, M_('tleaf', (.05, .15, .035), .8), True); k = lathe('tk', [(0, -h * .6), (h * .035, -h * .6), (h * .025, 0), (0, 0)], M_('bark', (.12, .075, .045), .9), 8); s.tr.append((o, k, x, y, h))
        s.cars = [(model('car'), x, y, a) for x, y, a in ((-34, -2.7, -90), (46, 2.7, 90), (-92, 2.7, 90), (110, -2.7, -90))]; HM = [M_(f'fh{i}', c, .9) for i, c in enumerate(((.70, .64, .52), (.60, .26, .16), (.42, .52, .54)))]
        for i, (x, y) in enumerate(((-58, 22 + 26), (70, -48), (-120, -46), (130, 56), (38, 84), (-30, 124), (90, 130))): many([(x, y, 3.2)], [(13, 9, 6.4)], HM[i % 3]); rv = np.array([(x - 7.5, y - 5.4, 6.4), (x + 7.5, y - 5.4, 6.4), (x + 7.5, y + 5.4, 6.4), (x - 7.5, y + 5.4, 6.4), (x - 7.5, y, 11), (x + 7.5, y, 11)]); add(rv, np.array([(0, 1, 5, 4), (2, 3, 4, 5)]), M_('roof', (.20, .08, .055), .9)); add(rv, np.array([(0, 4, 3), (1, 2, 5)]), HM[i % 3]); many([(x + q, y - 4.55, 3.6) for q in (-4, 0, 4)], [(1.8, .2, 2.2)] * 3, M_('dkglass', (.012, .018, .025), .06, spec=1.))
        hm = M_('hills', (.09, .14, .10), 1.); [mesh('hill', v * [160, 90, g.uniform(40, 85)] + [q, 330 + g.uniform(0, 60), -8], f, hm, True) for q in range(-420, 421, 105)]; ground('far', (.10, .17, .04), (.22, .24, .07), .02, (3000, 1200), z=-1.).location = (0, 859, 0); sky(40, 215, .11)
    def u(s, x, t):   # sideways shift of the ground at distance x from the fault
        k = float(np.clip(t / s.dt, 0, len(s.U) - 1.01)); i = int(k); U = s.U[i] * (1 - k + i) + s.U[i + 1] * (k - i); return np.sign(x) * np.interp(np.abs(x), s.xs, U)
    def key(s, t, fr):
        for o, k, x, y, h in s.tr:
            d = float(s.u(np.array([x]), t)[0]); lean = float(s.u(np.array([x]), t)[0] - s.u(np.array([x]), t - .28)[0]); a = max(-.5, min(.5, lean * .10)) if t > 0 else 0.
            o.location = (x, y + d - math.sin(a) * h * .62, h * .62 * math.cos(a)); k.location = (x, y + d - math.sin(a) * h * .6, h * .6 * math.cos(a)); o.rotation_euler = k.rotation_euler = (a, 0, 0); [q.keyframe_insert(p, frame=fr) for q in (o, k) for p in ('location', 'rotation_euler')]
        for obs, x, y, a in s.cars:
            for o in obs: o.location = (x, y + float(s.u(np.array([x]), 0)[0]), .82); o.rotation_euler = (0, 0, math.radians(a))
    def put(s, t, sp):
        for o, v in s.obs: a = v.copy(); q = s.u(v[:, 0], t); a[:, 1] += q * (np.where(v[:, 1] < -94.9, 1, 1)); setco(o, a); vel = np.zeros_like(a); vel[:, 1] = (s.u(v[:, 0], t + .01) - q) / .01 * sp * 12; attr(o, 'velocity', vel, 'FLOAT_VECTOR')
class Globe:   # real plate boundaries (Bird 2003, PB2002) lighting up over the NASA-derived Earth map
    def __init__(s, _):
        import cv2; s.T = None; a = np.fromfile(R + 'cine/tex/earth.raw', 'u1').reshape(2048, 4096, 4)[..., :3]; line = np.zeros((2048, 4096), 'u1'); J = json.load(open(R + 'long/no-friction/data/PB2002_boundaries.json'))
        for ft in J['features']:
            G = ft['geometry']; 
            for L in ([G['coordinates']] if G['type'] == 'LineString' else G['coordinates']):
                p = np.array(L, float)[:, :2]; q = np.stack([(p[:, 0] + 180) / 360 * 4096, (90 - p[:, 1]) / 180 * 2048], 1).round().astype('i4')
                for u, w in zip(q, q[1:]):
                    if abs(u[0] - w[0]) < 2000: cv2.line(line, tuple(map(int, u)), tuple(map(int, w)), 255, 9, cv2.LINE_AA)
        def img(n, d, col): im = bpy.data.images.new(n, 4096, 2048, float_buffer=False); im.colorspace_settings.name = col; px = np.ones((2048, 4096, 4), 'f4'); px[..., :3] = (d if d.ndim == 3 else np.repeat(d[..., None], 3, 2))[::-1] / 255.; im.pixels.foreach_set(px.ravel()); im.pack() if 0 else None; return im
        m, t, b = mat('earth', rough=.55); tx = nd(t, 'ShaderNodeTexImage'); tx.image = img('e', a, 'sRGB'); ln = nd(t, 'ShaderNodeTexImage'); ln.image = img('l', cv2.GaussianBlur(line, (0, 0), 2.2), 'Non-Color'); L = t.links.new; L(tx.outputs[0], b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (1, .16, .02, 1); mu = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); L(ln.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 0; L(mu.outputs[0], b.inputs['Emission Strength']); s.mu = mu; bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=256, ring_count=128); s.o = bpy.context.object; s.o.data.materials.append(m); bpy.ops.object.shade_smooth(); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.010, .020, .045, 1); l = bpy.data.lights.new('sun', 'SUN'); l.energy = 4.2; l.angle = .01; lo = link(bpy.data.objects.new('sun', l)); lo.rotation_euler = (math.radians(62), 0, math.radians(28))
    def key(s, t, fr): s.o.rotation_euler = (math.radians(12), 0, math.radians(150 + 16 * t)); s.o.keyframe_insert('rotation_euler', frame=fr)
    def put(s, t, sp): s.mu.inputs[1].default_value = 7. * float(np.clip((t - .25) / .9, 0, 1)) ** 2
ENV = dict(idle=Room, walk=Room, crawl=Room, slide=Room, throw=Room, final=Room, switch=Switch, shelf=Shelf, screw=Screw, yarn=Yarn, shirt=Shirt, hang=Hang, street=Street, pole=Pole, house=House, sand=Sand, fault=Fault, globe=Globe)
