from jsets import *; from sets import _ico
def tube(o, P, r, m, n=8, name='wire', vel=None):   # a rope through points P (rebuilt every frame)
    P = np.asarray(P, float); d = np.gradient(P, axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9; a = np.cross(d, [.31, .87, .12]); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a); th = np.arange(n) * 2 * np.pi / n; v = (P[:, None] + r * (np.cos(th)[None, :, None] * a[:, None] + np.sin(th)[None, :, None] * b[:, None])).reshape(-1, 3)
    if o is None or len(o.data.vertices) != len(v): drop(o); q = np.arange(len(P) * n).reshape(-1, n); w = np.roll(q, -1, 1); o = mesh(name, v, np.stack([q[:-1], w[:-1], w[1:], q[1:]], -1).reshape(-1, 4), m, True)
    else: setco(o, v)
    return o
class Soft:   # the air bag or the net: a surface pushed down round whoever is in it
    def __init__(s, T, pre, half, top, sig, n=64, net=False, m=None):
        s.T, s.half, s.top, s.sig, s.net = T, half, top, sig, net; s.ix = [T.ix[pre + k] for k in P]; u = np.linspace(-1, 1, n); s.n = n; X, Y = np.meshgrid(u, u, indexing='ij'); s.X, s.Y = X.ravel(), Y.ravel()
        s.edge = np.clip((1 - np.maximum(np.abs(s.X), np.abs(s.Y))) / .10, 0, 1); q = np.arange(n * n).reshape(n, n); s.F = np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4); s.o = None; s.m = m; s.rest = np.stack([s.X * half, s.Y * half, 0 * s.X], 1)
    def z(s, t):
        x, _ = s.T.at(t, s.ix); dep = np.clip(s.top - (x[:, 2] - .12), 0, s.top * .92 if not s.net else 99); ok = (np.abs(x[:, 0]) < s.half) & (np.abs(x[:, 1]) < s.half); dep = dep * ok; r2 = (s.X[:, None] * s.half - x[None, :, 0]) ** 2 + (s.Y[:, None] * s.half - x[None, :, 1]) ** 2
        if s.net: r = np.sqrt(r2); e = np.maximum(np.abs(s.X), np.abs(s.Y)); d = (dep[None] * np.clip(1 - (np.sqrt(r2 + .5) - .7) / s.half, 0, 1) ** 1.25).max(1) * np.clip((1 - e) / .06, 0, 1) ** .6; return s.top - d - .9 * (1 - s.X ** 2) * (1 - s.Y ** 2)
        d = (dep[None] * np.exp(-r2 / (2 * s.sig ** 2))).max(1); vol = d.mean(); return (s.top + .9 * vol) * (1 - (1 - s.edge) ** 2 * .22) - d * (.15 + .85 * s.edge) + .05 * np.sin(s.X * 22) * np.sin(s.Y * 22) * s.edge
    def put(s, t, sp):
        a, b = s.z(t), s.z(t + .005); co = np.stack([s.X * s.half, s.Y * s.half, a], 1)
        if s.o is None: s.o = mesh('soft', co, s.F, s.m, True); attr(s.o, 'rest', s.rest, 'FLOAT_VECTOR'); (s.net and wire_mod(s.o))
        else: setco(s.o, co)
        v = np.zeros_like(co); v[:, 2] = (b - a) / .005 * sp * 12; attr(s.o, 'velocity', v, 'FLOAT_VECTOR')
        if not s.net:   # side walls follow the rim
            n = s.n; q = np.arange(n * n).reshape(n, n); rim = np.concatenate([q[:, 0], q[-1, 1:], q[::-1, -1][1:], q[0, ::-1][1:]]); R_ = co[rim]; k = 9; f = np.linspace(0, 1, k); out = R_.copy(); out[:, 2] = 0; nx = np.sign(np.round(R_[:, :2] / (s.half * .9999))) ; W = np.stack([np.concatenate([R_[:, :2] + nx * (.42 * math.sin(math.pi * u) + .05 * math.sin(6 * math.pi * u)), R_[:, 2:] * u], 1) for u in f]); m_ = len(rim); g = np.arange(k * m_).reshape(k, m_); F = np.stack([g[:-1, :-1], g[:-1, 1:], g[1:, 1:], g[1:, :-1]], -1).reshape(-1, 4)
            if not hasattr(s, 'w'): s.w = mesh('side', W.reshape(-1, 3), F, s.sm, True)
            else: setco(s.w, W.reshape(-1, 3))
def wire_mod(o): m = o.modifiers.new('w', 'WIREFRAME'); m.thickness = .05; m.use_even_offset = False
def bag_m():
    m, t, b = mat('bag', rough=.55, coat=.1); at_ = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); x = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(at_.outputs['Vector'], x.inputs[0]); r = mth(t, 'SQRT', mth(t, 'ADD', mth(t, 'MULTIPLY', x.outputs[0], x.outputs[0]), mth(t, 'MULTIPLY', x.outputs[1], x.outputs[1]))); ring = mth(t, 'MULTIPLY', mth(t, 'LESS_THAN', r, 4.2), mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'DIVIDE', r, 1.4)), .5)); t.links.new(mixc(t, ring, (.03, .16, .46), (.86, .52, .03)), b.inputs['Base Color']); s, t2, b2 = mat('bags', (.86, .52, .03), .55, coat=.1); return m, s
def heli():
    p = M_('hp', (.70, .06, .03), .3, coat=.7); g = M_('dkglass', (.012, .018, .025), .06, spec=1.); k = M_('hk', (.10, .10, .11), .5); o = [ball(1., p, (1.0, 2.1, 1.05)), bx('b', (0, -3.6, .35), (.34, 4.6, .34), p, .1), bx('f', (0, -5.7, .95), (.08, .8, 1.3), p, .03), bx('m', (0, 0, 1.2), (.22, .22, .7), k)]; w = ball(1., g, (.93, 1.5, .8)); w.data.transform(Matrix.Translation((0, .75, .16))); o.append(w); [o.append(bx('sk', (sx * .95, .1, -1.35), (.09, 3.2, .09), k, .02)) for sx in (-1, 1)]; [o.append(bx('st', (sx * .85, y, -1.0), (.06, .06, .7), k)) for sx in (-1, 1) for y in (-.8, 1.)]; rot = [bx('r1', (0, 0, 1.6), (.26, 10.4, .03), k), bx('r2', (0, 0, 1.6), (10.4, .26, .03), k)]; return o, rot
class Frozen(Take):
    def at(s, t, *a, **k): return super().at((s.n - 2) / s.fps, *a, **k)
class Arena(Base):
    clock = 0.
    def __init__(s, take):
        s.k = k = take[2:]; s.T = T = Take(take); g = np.random.default_rng(3); pre = 'g_' if k == 'drop' else 'm_'; items = [(T, 'm_', 'jet' if k == 'jet' else 'hero', (0, 0, 0))] if k != 'drop' else [(T, 'g_', 'gary', (0, 0, 0))]
        if k == 'no': s.D = Frozen('j_drop'); items = [(T, 'm_', 'hero', (1.5, -7, 0)), (T, 'l_', 'leo', (1.5, -7, 0)), (s.D, 'g_', 'gary', (0, 0, 0))]
        if k == 'strap': items.append((T, 'g_', 'gary', (0, 0, 0)))
        s.cast = Cast(items); s.hero = pre + 'pelvis'
        gm, t, b = mat('pitch', rough=.95); ge = nd(t, 'ShaderNodeNewGeometry'); x = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(ge.outputs['Position'], x.inputs[0]); st = mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'DIVIDE', x.outputs[1], 9.)), .5); t.links.new(mixc(t, st, (.055, .16, .025), (.085, .22, .04)), b.inputs['Base Color']); bx('pt', (0, 0, -.5), (150, 116, 1), gm); cityground(-.05); wl = M_('ln', (.8, .8, .78), .7)
        n = 220; ro = lathe('l1', [(17.9, .004), (18.1, .004)], wl, 96); A, B_ = 66, 50; rows = 24; th = np.linspace(0, 2 * np.pi, n, endpoint=False); e = np.stack([np.sign(np.cos(th)) * np.abs(np.cos(th)) ** .75, np.sign(np.sin(th)) * np.abs(np.sin(th)) ** .75], 1); V = []; prof = [(0, 0), (0, 1.2)]
        for i in range(rows): prof += [(1 + i * .95, 1.2 + i * .62), (1.95 + i * .95, 1.2 + i * .62)]
        prof += [(1 + rows * .95, 1.2 + rows * .62 + 4), (3 + rows * .95, 1.2 + rows * .62 + 4), (3 + rows * .95, 0)]; V = np.concatenate([np.concatenate([e * [A + d, B_ + d], np.full((n, 1), z)], 1) for d, z in prof]); q = np.arange(len(prof) * n).reshape(-1, n); w = np.roll(q, -1, 1); mesh('stand', V, np.stack([q[:-1], w[:-1], w[1:], q[1:]], -1).reshape(-1, 4), M_('stc', (.42, .43, .45), .85)); C = []
        for i in range(rows):
            d, z = 1.45 + i * .95, 1.2 + i * .62; per = int(2 * math.pi * (A + B_) / 2 / .62); a = np.linspace(0, 2 * np.pi, per, endpoint=False); a = a[g.random(per) < .90]; xy = np.stack([np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .75 * (A + d), np.sign(np.sin(a)) * np.abs(np.sin(a)) ** .75 * (B_ + d)], 1); C.append(np.concatenate([xy, np.full((len(xy), 1), z)], 1))
        C = np.concatenate(C); cm = tint('crowd', [(.05, .25, .45), (.70, .50, .05), (.55, .08, .05), (.75, .75, .72), (.10, .30, .18), (.35, .10, .30), (.12, .14, .18), (.80, .35, .08)], .85); sm = tint('cskin', SKINS, .7); iv, iff = ico(2); body = (iv * [.23, .17, .42] + [0, 0, .42], iff, cm, None); head = (iv * .125 + [0, 0, .98], iff, sm, None); s.I = instancer('crowd', hidden([body], 'cb')); s.J = instancer('heads', hidden([head], 'ch')); s.C = C; s.g = g.uniform(0, 6.28, len(C)); s.jm = g.random(len(C)); print('crowd', len(C))
        s.bag = None
        if k in ('bag30', 'bag60', 'drop', 'jet', 'no'): s.bag = Soft(T, pre, 7., 5., 1.25 if k != 'drop' else 1.2); s.bag.m, s.bag.sm = bag_m()
        if k == 'drop': s.hl, s.rot = heli(); s.sl = bx('sl', (0, -1.2, 300.7), (.05, .05, 1.2), M_('hk', (.10, .10, .11), .5))
        if k in ('drop', 'no'): c = [bx('ck', (0, 0, 0), (3.8, .06, 1.7), M_('ckw', (.84, .86, .80), .5), .01)]; c.append(bx('ckb', (0, -.032, 0), (3.6, .004, 1.5), M_('ckg', (.55, .72, .58), .6))); c.append(text3('$1,000,000', .52, (0, -.036, .08), (math.pi / 2, 0, 0), M_('ink', (.03, .035, .05), .6))); c.append(text3('PAY TO: YOU', .20, (-.75, -.036, .52), (math.pi / 2, 0, 0), M_('ink', None))); c += [bx('lg', (sx * 1.2, .34, -.30), (.06, .30, 1.4), M_('trim', (.80, .78, .72), .5)) for sx in (-1, 1)]; [o.data.transform(Matrix.Translation((sx * 1.2, .25, -.35)) @ Matrix.Rotation(math.radians(18), 4, 'X') @ Matrix.Translation((-sx * 1.2, -.25, .35))) or o.data.transform(Matrix.Identity(4)) for o, sx in zip(c[-2:], (-1, 1))]; s.cast.rigid(T if k == 'drop' else s.D, 'cheque|cheque', c)
        if k == 'homer': s.bl = ball(.055, M_('bb', (.85, .84, .80), .6)); s.bl2 = torus(.0555, .004, M_('mred', (.75, .06, .03), .5), (0, 0, 0), (0, 0, 0)); s.bl2.parent = s.bl
        if k == 'jet': jp = M_('jp', (.70, .70, .72), .3, metal=.8); o = [lathe('jt', [(0, -.28), (.05, -.28), (.09, -.2), (.09, .2), (.05, .28), (0, .30)], jp, 24) for _ in range(2)]; [q.data.transform(Matrix.Translation((sx * .11, -.24, .12))) for q, sx in zip(o, (-1, 1))]; s.fl = [lathe('fl', [(0, -.95), (.03, -.6), (.055, -.32), (0, -.28)], M_('fire', (1., .42, .06), .5, emit=14.), 16) for _ in range(2)]; [q.data.transform(Matrix.Translation((sx * .11, -.24, .12))) for q, sx in zip(s.fl, (-1, 1))]; s.cast.rigid(T, 'm_chest', o + s.fl)
        far(g, 150, 900, 420, (14, 60)); far(g, 135, 920, 1500, (6, 15)); hills(); sky(38, 230, .11); s.kk = 0
    def key2(s, t, fr):
        if s.k == 'drop':
            x = np.array([max(0, t - 2) * 1.5, -1.2 - max(0, t - 2.) * 6, 301.6 + .15 * math.sin(t)])
            for o in s.hl + s.rot: o.location = x; o.keyframe_insert('location', frame=fr)
            for o in s.rot: o.rotation_euler = (0, 0, s.clock * 39 + (fr - 3) * .4); o.keyframe_insert('rotation_euler', frame=fr)
            s.sl.hide_render = t > .03
        if s.k == 'homer':
            ta = float(s.T.z['ta']); hand = lambda q: (lambda x, r: x[0] + np.array(Quaternion(r[0]).to_matrix()) @ np.array([0, .02, -.37]))(*s.T.at(q, [s.T.ix['m_foreL']])); u = t - ta - .05; p = hand(t) if u > 0 else hand(ta + .05) + np.array([-5, 27., -9.]) * u + [0, 0, -4.9 * u * u]; s.bl.location = p; s.bl.keyframe_insert('location', frame=fr)
    def put2(s, t, sp):
        if s.bag: s.bag.put(t, sp)
        hop = np.where(s.jm < .35, .16 * np.maximum(0, np.sin(7.5 * t / max(.25, sp * 24) * .55 + s.g)), 0) if s.k != 'drop' else 0 * s.jm; X = s.C + np.stack([0 * hop, 0 * hop, hop], 1); r = np.zeros_like(X); o = np.ones_like(X); z = np.zeros(len(X), int); pts(s.I, X, r, o, z); pts(s.J, X, r, o, z)
class Court(Base):
    def __init__(s, take):
        s.T = T = Take(take); s.cast = Cast([(T, 'm_', 'hero', (0, 0, 0))]); g = np.random.default_rng(5); c, t, b = mat('court', rough=.6); t.links.new(ramp(t, noise(t, 1., 8.), [(.3, (.10, .24, .36)), (.7, (.13, .29, .42))]), b.inputs['Base Color']); ASPH(); bx('ct', (0, -4, -.24), (15, 14, .5), c, .01); w = M_('ln', (.8, .8, .78), .7); [bx('l', p, q, w) for p, q in (((-2.45, -.9, .012), (.06, 5.8, .004)), ((2.45, -.9, .012), (.06, 5.8, .004)), ((0, -3.8, .012), (4.9, .06, .004)), ((0, 2.0, .012), (14, .06, .004)))]; o = lathe('3p', [(6.2, .012), (6.26, .012)], w, 96); o.location = (0, 1.1, 0)
        po = M_('pole', (.10, .12, .13), .5, metal=.5); bx('p', (0, 2.6, 1.9), (.2, .2, 3.8), po); bx('a', (0, 2.1, 3.5), (.14, 1.1, .14), po); bx('bb', (0, 1.53, 3.45), (1.8, .04, 1.05), M_('bbd', (.80, .82, .84), .2, coat=.5), .005); [bx('sq', p, q, M_('mred', (.75, .06, .03), .5)) for p, q in (((0, 1.505, 3.60), (.62, .006, .05)), ((0, 1.505, 3.15), (.62, .006, .05)), ((-.29, 1.505, 3.37), (.05, .006, .5)), ((.29, 1.505, 3.37), (.05, .006, .5)))]; torus(.23, .011, M_('rim', (.85, .20, .02), .35, coat=.4), (0, 1.12, 3.05), (0, 0, 0)); V, F = [], []
        for i in range(12):
            for d in (1, -1):
                pth = [(.23 * (1 - .42 * u) * math.cos(i * math.pi / 6 + d * u * .8), 1.12 + .23 * (1 - .42 * u) * math.sin(i * math.pi / 6 + d * u * .8), 3.04 - .42 * u) for u in np.linspace(0, 1, 6)]; tube(None, pth, .004, M_('net', (.85, .85, .83), .8), 5)
        bl = [ball(.12, M_('bbo', (.72, .25, .05), .7))] + [torus(.1205, .0022, M_('ink', (.03, .035, .05), .6), (0, 0, 0), r) for r in ((0, 0, 0), (math.pi / 2, 0, 0), (0, math.pi / 2, 0))]
        for q in bl[1:]: q.data.transform(Matrix(q.matrix_basis.to_3x3().to_4x4())); q.rotation_euler = (0, 0, 0)
        s.cast.rigid(T, 'ball|bball', bl); folk(g, [(x, y) for x in (-6.2, -5.5, 5.5, 6.2, 6.8, -6.9) for y in np.arange(-6, 2, .85)], look=(0, 0)); fc = M_('pole', None); [bx('fp', (x, 5, 1.5), (.07, .07, 3), fc) for x in np.arange(-12, 13, 2.)]; [bx('fr', (0, 5, z), (24, .04, .04), fc) for z in (.2, 1.1, 2., 2.95)]; houses(26, -30, 40, -1, g); houses(-26, -30, 40, 1, g); [tree((x, 9 + g.uniform(-1, 3), 0), g.uniform(6, 9), g) for x in np.arange(-20, 21, 5.5)]; far(g, 70, 300, 60, (12, 40)); hills(); sky(38, 215, .11)
class City(Base):   # the 233 m tower at the origin (36 x 36 m), street on its -y side
    def __init__(s, take):
        s.k = k = take[2:]; g = np.random.default_rng(12); s.T = T = Take(take); s.w = {}; s.off = np.zeros(3); it = []; ppl = {n.split('_')[0] + '_' for n in T.ix if n.endswith('_pelvis')}
        if k == 'cold': s.off = np.array([-52., -66., 0])
        if k == 't1': s.off = np.array([1.5, -34., .1])
        if k == 'steps': s.off = np.array([.07, -31.21, .1])
        if 'm_' in ppl: it.append((T, 'm_', 'hero', s.off))
        if 'l_' in ppl: it.append((T, 'l_', 'leo', s.off)); 
        s.hero = 'm_pelvis' if 'm_' in ppl else 'l_pelvis'; s.C1 = None
        if k in ('go', 'low'): s.C1 = Take('j_cr1'); it.append((s.C1, 'l_', 'leo', (0, 0, 0)))
        s.cast = Cast(it); tw = facade('tower', (.60, .64, .66), (.035, .16, .22), 1.8, 233 / 58, .90, .80, .05, .35); bx('tw', (0, 0, 116.5), (36, 36, 233), tw); rf = M_('rf', (.40, .40, .39), .95); bx('rt', (0, 0, 233.0), (35.9, 35.9, .06), rf); hut = M_('hut', (.62, .60, .55), .9); bx('hu', (6, 2, 234.6), (4.5, 5, 3.2), hut, .02); bx('hd', (6, -.53, 234.1), (1.1, .08, 2.1), M_('dr1', (.03, .14, .26), .4)); [bx('ac', (x, y, 233.9), (2.4, 1.8, 1.7), M_('ac', (.55, .56, .56), .5), .04) for x, y in ((-9, 3), (-9, 7), (-5.5, 5), (12, 9), (12, -6))]; [lathe('fan', [(0, .01), (.6, .01), (.6, .06), (0, .06)], M_('hk', (.10, .10, .11), .5), 32, (x, y, 234.76)) for x, y in ((-9, 3), (-9, 7), (-5.5, 5), (12, 9), (12, -6))]; pt = M_('trim', (.80, .78, .72), .5); [bx('pp', p, q, pt) for p, q in (((0, 17.9, 233.1), (36, .2, .22)), ((17.9, 0, 233.1), (.2, 36, .22)), ((-17.9, 0, 233.1), (.2, 36, .22)))]; lathe('ant', [(0, 236), (.12, 236), (.05, 252), (0, 252)], pt, 12, (6, 2, 0)); bx('rl', (-1.7, -17.0, 233.35), (.5, .35, .7), M_('mred', (.75, .06, .03), .5), .03)
        cityground(); pv = M_('plz', (.46, .44, .40), .85); bx('pl', (0, -27, .02), (70, 24, .16), pv, .02); bx('pl2', (0, 14, .02), (70, 58, .16), pv, .02); w = M_('paint_w', (.72, .71, .66), .7); [bx('zb', (x, y, .012), (.55, 6, .012), w) for y in () for x in ()]; [bx('zb', (x, -52, .012), (4, .6, .014), w) for x in ()]
        far(g, 70, 900, 520, (24, 95), clear=lambda x, y: (abs(y + 52) < 24) or (abs(x) < 26 and y < 40 and y > -70) or (abs(x + 52) < 20 and abs(y + 66) < 20) or (k == 't1' and y < -60 and abs(x + (y + 38) * .295) < 30)); far(g, 70, 920, 1500, (7, 17), clear=lambda x, y: (abs(y + 52) < 24) or (abs(x) < 26 and y < 40 and y > -70) or (abs(x + 52) < 20 and abs(y + 66) < 20) or (k == 't1' and y < -60 and abs(x + (y + 38) * .295) < 30)); [car(x, -51 + sy * 2.6, 90 if sy > 0 else -90, .72) for x, sy in ((-26, 1), (-12, -1), (9, 1), (22, -1), (38, 1), (-48, -1), (55, -1), (-70, 1))]; [tree((x, y, .1), g.uniform(5, 7.5), g) for y in (-36.5,) for x in np.arange(-32, 34, 8.) if x > 8 or k not in ('go', 'steps', 'low')]; v, f = _ico(); hills()
        if k in ('go', 'low', 'cr1', 'cr2', 'sit'):
            po = M_('dav', (.80, .50, .04), .4); 
            for x in (-1.7, 1.7): bx('dv', (x, -17.6, 233.8), (.14, .14, 1.6), po); bx('dv2', (x, -18.1, 234.6), (.12, 1.5, .12), po); bx('dv3', (x, -16.6, 233.2), (.5, 1.6, .3), M_('ac', None))
            if k != 'sit':
                cp = M_('crp', (.62, .63, .64), .4, metal=.6); yl = M_('dav', None); c = [bx('c0', (0, 0, 0), (3.6, .8, .08), cp, .01)] + [bx('c1', (0, sy * .38, z), (3.6, .04, .04), yl, .008) for sy in (-1, 1) for z in (.55, 1.05)] + [bx('c2', (sx * 1.78, sy * .38, .55), (.05, .05, 1.1), yl) for sx in (-1, 1) for sy in (-1, 1)] + [bx('c3', (sx * 1.7, 0, 1.08), (.06, .8, .06), yl) for sx in (-1, 1)] + [bx('kick', (0, -.4, .12), (3.6, .02, .18), M_('mred', None)), bx('bkt', (-.9, .1, .2), (.26, .26, .30), M_('bkt', (.05, .25, .45), .5), .03)]; s.ct = s.C1 or T; s.cast.rigid(s.ct, 'cradle|cradle', c)
        if k in ('cold', 't1', 'steps'): sky(34, 215, .11)
        elif k == 'sit': sky(16, 235, .11)
        else: sky(24, 215, .10)
    def put2(s, t, sp):
        if s.k not in ('go', 'low', 'cr1', 'cr2'): return
        T = s.ct; x, q = T.at(t, [T.ix['cradle|cradle']]); Rm = np.array(Quaternion(q[0]).to_matrix()); st = M_('steel', (.35, .35, .36), .35, metal=1.); sn = [float(T.z['t_snap']), float(T.z['t_snap2'])]; sn[1] = sn[1] if sn[1] > 0 else 1e9
        for i, sx in enumerate((-1, 1)):
            a = np.array([sx * 1.7, -18.72, 234.6]); b = x[0] + Rm @ np.array([sx * 1.7, 0, 1.1]); dt = t - sn[i]
            if dt < 0: P_ = np.linspace(a, b, 12)
            else:   # a broken cable: the top end recoils and swings in the wind, the lower end trails from the platform
                u = np.linspace(0, 1, 24)[:, None]; L = 3.2; sw = .5 * math.exp(-dt * .25) * math.sin(3.1 * dt); P_ = a + u * [L * sw * 1.0, 0, -L] + np.stack([.35 * np.sin(9 * u[:, 0] + 7 * dt) * u[:, 0] * math.exp(-dt * .5), 0 * u[:, 0], 0 * u[:, 0]], 1)
            s.w[i] = tube(s.w.get(i), P_, .016, st)
        if s.k == 'cr2':
            N = int(T.z['N']); ix = [T.ix[f'r{i}'] for i in range(N)]; X, Q = T.at(t, ix); sg = np.array([1 if i % 2 == 0 else -1 for i in range(N)]); P_ = X.copy(); e = X[-1] + np.array(Quaternion(Q[-1]).to_matrix()) @ np.array([sg[-1] * .81, 0, -.02]); P_ = np.concatenate([P_, [e]]); u = float(np.clip((t - sn[1]) / .5, 0, 1)); cx, cq = T.at(t, [T.ix['l_chest']]); hook = cx[0] + np.array(Quaternion(cq[0]).to_matrix()) @ np.array([0, .12, .10]); c = float(np.clip((t - float(T.z['t_clip'])) / .4, 0, 1)); L = np.linspace(P_[0], hook, len(P_)); P_ = P_ + (hook - P_[-1]) * np.linspace(0, 1, len(P_))[:, None] ** 3 * c; P_ = P_ * (1 - u) + L * u; s.w['r'] = tube(s.w.get('r'), P_, .02, M_('ropem', (.90, .22, .03), .7))
class Desert(Base):
    def __init__(s, take):
        s.T = T = Take(take); s.cast = Cast([(T, 'm_', 'aikins', (0, 0, 0))]); ground('des', (.36, .20, .11), (.55, .36, .20), .02, (6000, 6000), .95); s.bag = Soft(T, 'm_', 15., 60., 3., n=46, net=True, m=M_('netm', (.86, .86, .84), .6)); po = M_('crane', (.85, .50, .03), .4, coat=.4)
        for a in (-1, 1):
            for b in (-1, 1): bx('m', (a * 16.5, b * 16.5, 33), (1.0, 1.0, 66), po); bx('ba', (a * 16.5, b * 16.5, 1), (5, 5, 2), M_('hk', (.10, .10, .11), .5)); tube(None, np.linspace((a * 16.5, b * 16.5, 65.5), (a * 15, b * 15, 60), 4), .06, M_('steel', (.35, .35, .36), .35, metal=1.))
        g = np.random.default_rng(2); v, f = _ico(); rm = M_('rockr', (.42, .20, .11), .95); [mesh('mesa', v * [g.uniform(60, 170), g.uniform(60, 170), g.uniform(50, 130)] * (1 + .10 * np.sin(v[:, :1] * 9) * np.cos(v[:, 1:2] * 8)) + [r * math.cos(a), r * math.sin(a), -8], f, rm, True) for a, r in zip(g.uniform(0, 6.28, 34), g.uniform(420, 1500, 34))]; [mesh('bush', v * g.uniform(.4, 1.3) * [1, 1, .7] + [g.uniform(-160, 160), g.uniform(-160, 160), .2], f, M_('bush', (.16, .20, .08), .95), True) for _ in range(120)]; [car(x, y, r, .72) for x, y, r in ((-24, -26, 20), (-20, -30, 80), (28, 22, 130))]; sky(38, 215, .11)
    def put2(s, t, sp): s.bag.put(t, sp)
class Gorge(Base):
    def __init__(s, take):
        s.T = T = Take(take); s.cast = Cast([(T, 'm_', 'aikins', (0, 0, 0))]); rk, t, b = mat('rock', rough=.95); n = noise(t, .22, 9., .62); t.links.new(ramp(t, n, [(.25, (.10, .10, .095)), (.5, (.27, .26, .23)), (.75, (.42, .40, .35))]), b.inputs['Base Color']); bump(t, b, noise(t, .8, 6.), .6, .3); g = np.random.default_rng(1); a = np.linspace(.05, math.pi - .05, 150); z = np.linspace(-9, 75, 80); A, Z = np.meshgrid(a, z, indexing='ij'); r = 13 + 4 * np.sin(3 * A + 1) + 1.6 * np.sin(11 * A + .12 * Z) + 1.2 * np.sin(.35 * Z + 5 * A) + .05 * Z + .7 * np.sin(23 * A - .5 * Z); X = r * np.cos(A); Y = r * np.sin(A) - 6.; mk = np.abs(X) < 2.6; Y = np.where(mk & (Y > 0), np.maximum(Y, 5.), Y); Y = np.where((np.abs(X) > 4) | (Y > 0), Y, Y); q = np.arange(A.size).reshape(A.shape); mesh('cliff', np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1), np.stack([q[:-1, :-1], q[1:, :-1], q[1:, 1:], q[:-1, 1:]], -1).reshape(-1, 4), rk, True); bx('plt', (0, 2.6, 58.4 - 1.05), (2.2, 3.6, .3), M_('stc', (.42, .43, .45), .85)); bx('top', (0, 30, 72), (120, 44, 6), M_('gtop', (.07, .16, .035), .95)); w, t, b = mat('water', (.012, .10, .10), .06, spec=.8); bump(t, b, noise(t, 1.6, 4.), .35, .10); bx('wa', (0, -40, -.5), (160, 160, 1), w); fo = M_('foam', (.80, .86, .88), .9); iv, iff = ico(2); s.B = instancer('bub', hidden([(iv, iff, fo, None)], 'bubs')); N = 5200; rr = 4.6 * np.sqrt(g.random(N)); aa = g.uniform(0, 6.283, N); s.bx = np.stack([rr * np.cos(aa), rr * np.sin(aa)], 1); s.ph = g.uniform(0, 6.28, N); s.sz = g.uniform(.03, .13, N); M = 5200; s.sv = np.stack([g.normal(0, 2.6, M), g.normal(0, 2.6, M), np.abs(g.normal(0, 1, M)) * 8 + 1.5], 1); s.ss = g.uniform(.012, .04, M)
        P_ = np.linspace(-.2, .2, 2); fm = M_('fall', (.72, .80, .84), .7); C = [(5.5 + g.normal(0, .5), 4.6 + g.normal(0, .3), zz) for zz in np.arange(0, 58, .16)]; 0 and boxes('fall', C, [(g.uniform(.4, 1.2), .3, g.uniform(.6, 1.6)) for _ in C], fm); [tree((x, 12 + g.uniform(0, 6), 75), g.uniform(5, 9), g) for x in np.arange(-24, 25, 5.)]; sky(52, 200, .12); s.hit = float(T.z['hit'])
    def put2(s, t, sp):
        z = .02 + .05 * np.sin(9 * t + s.ph); X = np.concatenate([s.bx, z[:, None]], 1); S_ = s.sz.copy(); u = t - s.hit
        if u > 0: Y = s.sv * u + [0, 0, 0] - np.array([0, 0, 4.9 * u * u]); ok = Y[:, 2] > -.1; X = np.concatenate([X, Y[ok]]); S_ = np.concatenate([S_, s.ss[ok]])
        pts(s.B, X, np.zeros_like(X), np.repeat(S_[:, None], 3, 1), np.zeros(len(X), int))
class Stairs(Base):
    def __init__(s, take):
        s.T = T = Take(take); s.cast = Cast([(T, 'm_', 'hero', (0, 0, 0)), (T, 'l_', 'leo', (0, 0, 0))]); R0, R1 = 1.15, 2.35; n = 26; con = M_('stp', (.62, .60, .55), .85); V, F = [], []; k = 0
        for i in range(n * 17):
            a0 = -i * 2 * math.pi / n - .12; a1 = a0 - 2 * math.pi / n * 1.04; zt = 60 - 4 * (i + .5) / n - .01; c = [(r * math.cos(a), r * math.sin(a), z) for z in (zt - .20, zt) for r, a in ((R0, a0), (R1, a0), (R1, a1), (R0, a1))]; V += c; F += [(k + p, k + q, k + r, k + w) for p, q, r, w in ((0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0))]; k += 8
        mesh('steps', np.array(V), np.array(F), con); a = np.linspace(0, 2 * math.pi * 17, 1100); rl = M_('dav', (.80, .50, .04), .4); tube(None, np.stack([R0 * np.cos(-a - .1), R0 * np.sin(-a - .1), 61.0 - 4 * a / (2 * math.pi)], 1), .028, rl, 10); C = [(R0 * math.cos(-x), R0 * math.sin(-x), 60.5 - 4 * x / (2 * math.pi)) for x in np.arange(0, 2 * math.pi * 17, .30)]; boxes('bal', C, [(.018, .018, .98)] * len(C), M_('hk', (.10, .10, .11), .5)); w = lathe('wall', [(R1, -12), (R1, 66)], M_('wst', (.52, .60, .58), .9), 80); fl = bx('bot', (0, 0, -8.2), (6, 6, .2), M_('plz', (.46, .44, .40), .85)); 
        for i in range(17): l = bpy.data.lights.new('l', 'POINT'); l.energy = 95; l.color = (1, .86, .66); l.shadow_soft_size = .25; o = link(bpy.data.objects.new('l', l)); aa = -i * 1.9 - .8; o.location = (2.1 * math.cos(aa), 2.1 * math.sin(aa), 62.4 - i * 4.); q = ball(.11, M_('lampg', (1, .86, .62), .5, emit=6.)); q.location = o.location
        w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.35, .42, .5, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
class Bench(Base):
    def __init__(s, take):
        s.T = T = Take(take); gb = take == 'j_gbench'; s.cast = Cast([(T, 'l_', 'leo', (0, 0, 0)), (T, 'g_', 'gary', (0, 0, 0))] if gb else [(T, 'm_', 'hero', (0, 0, 0))]); s.hero = 'l_pelvis' if gb else 'm_pelvis'; g = np.random.default_rng(4); street_sq(g); w = wood('bw', (.28, .14, .06), (.46, .27, .14), 7.); k = M_('hk', (.10, .10, .11), .5); [bx('s', (0, y, .455), (1.9, .11, .05), w, .008) for y in (-.06, .08, .22)]; [bx('b', (0, .36 + .03 * i, .62 + .16 * i), (1.9, .04, .12), w, .008) for i in range(3)]; [bx('l', (x, .12, .22), (.06, .5, .44), k) for x in (-.8, .8)]; [bx('l2', (x, .40, .65), (.05, .05, .5), k) for x in (-.8, .8)]; bx('jr', (1.6, .1, .5), (.5, .4, 1.0), M_('mred', (.75, .06, .03), .5), .03); sky(24, 250, .11)
ENV = {}
for k in 't1 t2 t3s t3b talk g8 two'.split(): ENV['y_' + k] = (Yard, 'two' if k == 'two' else 'j_' + k)
for k in 'roof bus over sign church five'.split(): ENV[k] = (Town, 'j_' + k)
for k in 'bag30 bag60 strap drop homer jet'.split(): ENV[k] = (Arena, 'j_' + k)
for k in 'cold go low cr1 cr2 sit steps'.split(): ENV[k] = (City, 'j_' + k)
ENV.update(gbench=(Bench, 'j_gbench'), no=(Arena, 'j_no'), ceil=(Kitchen, 'j_ceil'), hoop=(Court, 'j_hoop'), net=(Desert, 'j_net'), water=(Gorge, 'j_water'), stairs=(Stairs, 'j_stairs'), bench=(Bench, 'j_bench'), last=(City, 'j_t1'))
