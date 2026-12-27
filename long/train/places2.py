# More places: Paris, the dock, the snow, the desert net, the mountains and Giza
from places import *
def mls(P, v, k=12, r=5., reg=1e-3):      # weights that carry vertices v along with points P (exact for turning, moving and stretching)
    d, i = cKDTree(P).query(v, k); e = P[i] - v[:, None]; w = np.exp(-d ** 2 / r ** 2) + 1e-4; B = np.concatenate([np.ones((*d.shape, 1)), e / r], 2); M = np.einsum('vki,vk,vkj->vij', B, w, B) + np.diag([0, reg, reg, reg]) * w.sum(1)[:, None, None]; W_ = np.einsum('vi,vki,vk->vk', np.linalg.inv(M)[:, 0], B, w); return i, (W_ / W_.sum(1, keepdims=True)).astype('f4')
class Paris(Place):
    def build(S):
        g = S.g; J.sky(17, -38, .10); land('parkl', (.07, .13, .025), (.13, .19, .045), (.17, .22, .06)); tracks(); C, Z, RC, RZ, K_ = [], [], [], [], []; pal = [(.62, .54, .42), (.68, .61, .50), (.56, .49, .39), (.66, .57, .44)]; fa = [J.facade(f'hs{i}', p, (.05, .07, .09), 2.4, 3.4, .42, .62) for i, p in enumerate(pal)]; rf = M_('zinc', (.17, .20, .24), .45, metal=.3); B = [[[], []] for _ in pal]
        clear = lambda x, y: (abs(y) < 26) or (abs(x) < 115 and -260 < y < 130) or (abs(x) < 60 and y < 0)
        for i in range(-34, 36):
            for j in range(-26, 27):
                x, y = i * 34. + (i // 3) * 12, j * 34. + 10
                if clear(x, y) or g.random() < .06: continue
                h = g.uniform(17, 23); k = int(g.integers(4)); B[k][0].append((x, y, h / 2 - .4)); B[k][1].append((30, 30, h)); RC.append((x, y, h + 1.6)); RZ.append((27, 27, 4.4)); K_.append((x, y, h))
        [boxes('hau', c, z, m) for (c, z), m in zip(B, fa)]; o = boxes('mans', RC, RZ, rf); v = co_(o); q = v.reshape(-1, 8, 3); c = q.mean(1, keepdims=True); t_ = q[..., 2:] > c[..., 2:]; q[..., :2] = np.where(t_, c[..., :2] + (q[..., :2] - c[..., :2]) * .76, q[..., :2]); setco(o, q.reshape(-1, 3)); P = np.array(K_); n = len(P) * 3; q = P[g.integers(0, len(P), n)]; boxes('chim', np.stack([q[:, 0] + g.uniform(-9, 9, n), q[:, 1] + g.uniform(-9, 9, n), q[:, 2] + 4.6], 1), [(1.8, .8, 3)] * n, M_('chm', (.42, .25, .17), .9)); boxes('streetp', [(0, s * 700, -.44) for s in (-1, 1)], [(2700, 1330, .08)] * 2, M_('strp', (.20, .19, .18), .9)); boxes('lawnp', [(0, -65, -.40)], [(210, 386, .1)], bpy.data.materials['parkl'])
        forest(scat(g, 420, (-1100, 1100), (-150, 125), lambda X, Y: (abs(Y) < 17) | (abs(Y) > 25) & (abs(X) > 112) | (abs(X) < 95) & (Y < 45) & (Y > -200)), g, (7, 12), (.10, .15, .03)); ridge('hillA', (.12, .15, .14), 2600, 130, 3, n=110)
        S.k = {}; ir = mat('iron', (.235, .125, .062), .55, metal=.25)[0]
        for k in ('eiffel', 'eiffel_drop', 'eiffel_still'):
            R = sim(k); M = R.meta['eiffel']; X0 = R.x(0).astype(float); w = np.clip(np.sqrt(M['A']) * 4.2, .28, 1.5); b = Beams(k, M['I'], w, ir); L0 = np.linalg.norm(X0[M['I'][:, 0]] - X0[M['I'][:, 1]], axis=1); ok = np.load(f"out/tn/eiffel_ok{dict(eiffel='', eiffel_drop='drop').get(k, '')}.npz")['ok'] if k != 'eiffel_still' else None; S.k[k] = [b, ok, L0, None]
            fl = []
            for z, hw, inn, th in ((58.6, 36.5, 19., 3.4), (117., 21.5, 0., 2.6), (276.6, 7.2, 0., 3.2), (283., 4.2, 0., 5.)):
                cy = (X0[:, 1].min() + X0[:, 1].max()) / 2; n_ = 12; u = np.linspace(-hw, hw, n_ + 1); Bx, Bs = [], []; d = 2 * hw / n_
                for a in range(n_):
                    for c in range(n_):
                        x, y = u[a] + d / 2, u[c] + d / 2
                        if max(abs(x), abs(y)) > inn: Bx.append((x, y + cy, z)); Bs.append((d, d, th))
                Bx, Bs = np.array(Bx), np.array(Bs); vv = (Bx[:, None] + CUBE[None] * Bs[:, None]).reshape(-1, 3); near = np.flatnonzero(abs(X0[:, 2] - z) < (14 if z < 200 else 18)); i, w_ = mls(X0[near], vv, 14, 6. if z < 200 else 9.); fl.append((near[i], w_, vv, len(Bx)))
            S.k[k][3] = fl
        S.deck = M_('edeck', (.30, .17, .09), .6); S.o = []; S.lie = None
    def rest(S):      # the tower laid on its side: two feet and the tip on the ground
        if S.lie: return S.lie
        b, _, L0, fl = S.k['eiffel_still']; X = sim('eiffel_still').x(0).astype(float); X[:, 1] -= (X[:, 1].min() + X[:, 1].max()) / 2; a = math.atan2(62.4 - 1.6, 300.); f = lambda P: (lambda x, y, z: np.stack([x, z * math.cos(a) + (y + 62.4) * -math.sin(a), z * math.sin(a) + (y + 62.4) * math.cos(a)], 1))(P[:, 0], P[:, 1], P[:, 2]); g_ = lambda P: (lambda Q: np.stack([Q[:, 0], Q[:, 1], -Q[:, 2]], 1))(P)
        X = np.stack([X[:, 0], X[:, 2] * math.cos(a) - (62.4 + X[:, 1]) * math.sin(a), X[:, 2] * math.sin(a) * 0 + (62.4 + X[:, 1]) * math.cos(a) - (300 - X[:, 2]) * 0 + X[:, 2] * math.sin(a) - 0], 1) if False else X; Y, Z = 62.4 + X[:, 1], X[:, 2]; yy, zz = Z * math.cos(a) + Y * math.sin(a), Y * math.cos(a) - Z * math.sin(a); X = np.stack([X[:, 0], yy, zz - zz.min()], 1); I = sim('eiffel_still').meta['eiffel']['I']; m = (X[I[:, 0]] + X[I[:, 1]]) / 2; bn = np.arange(20, 270, 4.); lo = np.array([m[abs(m[:, 1] - q) < 5][:, 2].min() for q in bn]); q = bn[lo.argmax()]; print('gap', lo.max(), 'at', q); X[:, 1] -= q; live = np.ones(len(I), bool); P = b.pts(X, live, np.ones(len(I))); F = []; o = 0
        for ix, tm, ff in b.G: n = len(ix); F.append((ff[None] + (np.arange(n) * len(tm))[:, None, None]).reshape(-1, 4) + o); o += n * len(tm)
        S.lie = [mesh('lie', P, np.concatenate(F), b.m, False)]
        for i, w, vv, n in fl: S.lie.append(mesh('lied', np.einsum('vk,vkc->vc', w, X[i]), (FACES[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4), S.deck, False))
        return S.lie
    def go(S, q, t, sp):
        k = q.get('sim'); [drop(o) for o in S.o]; S.o = []; [b[0].show(False) or b[0].__setattr__('o', None) for n, b in S.k.items() if b[0].o and n != k]
        if q.get('lie') or S.lie: [setattr(o, 'hide_render', not q.get('lie')) for o in S.rest()]
        if not k: return
        b, ok, L0, fl = S.k[k]; R = sim(k); f = int(np.clip(t * R.fps, 0, len(R.X) - 1)); lv = ok[min(f, len(ok) - 1)] if ok is not None else None; b.put(t, sp, lv, L0); A, B = R.x(t - sp / 2).astype(float), R.x(t + sp / 2).astype(float)
        for i, w, vv, n in fl:
            p, r = np.einsum('vk,vkc->vc', w, A[i]), np.einsum('vk,vkc->vc', w, B[i]); v = (p + r) / 2; c = v.reshape(n, 8, 3); c0 = vv.reshape(n, 8, 3); st = np.abs(np.linalg.norm(c - c.mean(1, keepdims=True), axis=2) / np.linalg.norm(c0 - c0.mean(1, keepdims=True), axis=2) - 1).max(1) < .45
            if st.any(): m = int(st.sum()); o = mesh('deckp', c[st].reshape(-1, 3), (FACES[None] + (np.arange(m) * 8)[:, None, None]).reshape(-1, 4), S.deck, False); attr(o, 'velocity', ((r - p) * FPS).reshape(n, 8, 3)[st].reshape(-1, 3), 'FLOAT_VECTOR'); S.o.append(o)
class Dock(Place):
    def build(S):
        g = S.g; J.sky(7, 128, .075); m, t, b = mat('quay', rough=.75); x = sep(t, nd(t, 'ShaderNodeNewGeometry').outputs['Position']); jt = mth(t, 'MAXIMUM', *[mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'DIVIDE', x[i], 9.)), .012) for i in (0, 1)]); n1 = noise(t, .12, 9., .62); t.links.new(mixc(t, jt, ramp(t, n1, [(.32, (.17, .16, .145)), (.68, (.31, .295, .27))]), (.06, .06, .06)), b.inputs['Base Color']); t.links.new(ramp(t, n1, [(.38, (.28, .28, .28)), (.55, (.8, .8, .8))]), b.inputs['Roughness']); boxes('quayb', [(0, 0, -3.05)], [(4200, 520, 6)], m); sw, t, b = mat('seaw', (.012, .045, .06), .08); nn = nd(t, 'ShaderNodeTexNoise', i_Scale=.16, i_Detail=8., i_Roughness=.6); t.links.new(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], nn.inputs['Vector']); bump(t, b, nn.outputs[0], .5, .8); boxes('sea', [(0, 0, -4)], [(90000, 90000, 1)], sw); tracks()
        cr = M_('crane', (.75, .34, .03), .5)
        for x, y, r in ((-150, 215, 0), (-60, 225, 0), (110, 222, 0), (230, 215, 0), (190, -225, 1), (-210, -222, 1)):
            s = -1 if r else 1; Bx = [((x + a, y + b_, 22), (1.6, 1.6, 44)) for a in (-9, 9) for b_ in (-11, 11)] + [((x, y + b_, 43), (20, 1.8, 2.4)) for b_ in (-11, 11)] + [((x + a, y, z), (1.4, 23, 1.8)) for a in (-9, 9) for z in (14, 43)] + [((x + a, y + s * 14, 47), (1.2, 84, 2.4)) for a in (-3, 3)] + [((x, y - s * 6, 57), (1.4, 1.4, 22)), ((x, y - s * 20, 49), (8, 11, 5))]; boxes('crane', *[np.array(q, float) for q in zip(*Bx)], cr); cyl((x, y - s * 6, 67), (x, y + s * 52, 48), .22, cr, 8); cyl((x, y - s * 6, 67), (x, y - s * 26, 48), .22, cr, 8)
        cs = [(.50, .07, .04), (.04, .16, .36), (.55, .32, .04), (.07, .28, .17), (.55, .55, .53), (.30, .10, .06)]; A = [[[], []] for _ in cs]
        for x0, y0, nx, ny in ((-330, 60, 16, 5), (-330, -120, 16, 6), (150, 60, 14, 5), (150, -120, 14, 6)):
            for i in range(nx):
                for j in range(ny):
                    for k in range(int(g.integers(1, 5))): c = int(g.integers(6)); A[c][0].append((x0 + i * 13.2, y0 + j * 3.1, 1.25 + 2.6 * k)); A[c][1].append((12.2, 2.44, 2.56))
        [boxes('cont', *a, M_(f'cnt{i}', cs[i], .55)) for i, a in enumerate(A)]; fw = J.facade('wh', (.34, .20, .14), (.45, .30, .12), 6., 7., .5, .45); boxes('whs', [(-560, 90, 8), (-560, -100, 8), (520, 100, 8), (520, -110, 8)], [(200, 50, 17)] * 4, fw); ridge('hillA', (.06, .08, .10), 5200, 420, 3, n=110); lg = M_('lampw', (1., .72, .38), .3, emit=14.); LC = [(x, y, 13.) for x in np.arange(-600, 601, 60) for y in (-18, 18)]; boxes('lp', [(x, y, 6.5) for x, y, _ in LC], [(.22, .22, 13)] * len(LC), M_('sgd', (.02, .02, .022), .5)); boxes('lph', [(x, y - math.copysign(1.2, y), 13.) for x, y, _ in LC], [(.4, 2.2, .16)] * len(LC), lg)
        # the Titanic, drawn finely on the simulated plates
        L = 134.5; hw = lambda y: 14.1 * np.clip(1 - np.abs(y / L) ** np.where(y > 0, 2.6, 3.4), 0, 1) ** np.where(y > 0, .75, .6)
        def surf(f, u, v): U, V_ = np.meshgrid(u, v, indexing='ij'); P = f(U.ravel(), V_.ravel()); I = np.arange(U.size).reshape(U.shape); return P, np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4)
        near = np.sort(np.concatenate([np.linspace(-1, 1, 280) * 134.45, np.arange(-14, 14, .22)])); hm, t, b = mat('hullp', rough=.42, coat=.25); x = sep(t, attn(t, 'X0')); z = x[2]; lt = lambda a, b_: mth(t, 'LESS_THAN', a, b_); ab = lambda a, c: mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', a, c)); A_ = lambda a, b_: mth(t, 'MULTIPLY', a, b_); fr = lambda a, d: mth(t, 'FRACT', mth(t, 'DIVIDE', a, d)); bf = nd(t, 'ShaderNodeNewGeometry').outputs['Backfacing']; rs = noise(t, .5, 8., .65); c = mixc(t, lt(z, 10.4), mixc(t, rs, (.010, .011, .013), (.035, .035, .038)), mixc(t, rs, (.20, .025, .014), (.33, .055, .028))); c = mixc(t, lt(ab(z, 10.5), .16), c, (.8, .8, .76)); c = mixc(t, lt(ab(z, 20.55), .16), c, (.75, .45, .06)); c = mixc(t, mth(t, 'GREATER_THAN', z, 20.95), c, (.80, .79, .74)); pl = mth(t, 'MAXIMUM', lt(fr(z, 1.75), .035), lt(fr(mth(t, 'ADD', x[1], mth(t, 'MULTIPLY', mth(t, 'FLOOR', mth(t, 'DIVIDE', z, 1.75)), 3.3)), 9.), .007)); c = mixc(t, A_(pl, .5), c, (.09, .085, .08))
        ph = None
        for zz in (12.9, 15.4, 17.9): r_ = mth(t, 'SQRT', mth(t, 'ADD', mth(t, 'POWER', ab(z, zz), 2.), mth(t, 'POWER', mth(t, 'MULTIPLY', mth(t, 'SUBTRACT', fr(x[1], 2.6), .5), 2.6), 2.))); q = lt(r_, .26); ph = q if ph is None else mth(t, 'MAXIMUM', ph, q)
        w2 = A_(lt(ab(z, 23.), .55), lt(ab(fr(x[1], 2.6), .5), .20)); ph = A_(mth(t, 'MAXIMUM', ph, w2), lt(ab(x[1], 0.), 118.)); lit = A_(ph, mth(t, 'SUBTRACT', 1., bf)); c = mixc(t, ph, c, (.9, .62, .25)); c = mixc(t, bf, c, (.20, .13, .09)); t.links.new(c, b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (1, .66, .28, 1); t.links.new(A_(lit, 2.2), b.inputs['Emission Strength']); S.B = []; VV, FF, o = [], [], 0
        for s_ in (-1, 1): P, F = surf(lambda y, v: np.stack([s_ * hw(y) * np.clip((v + .4) / 2.6, 0, 1) ** .35, y, v], 1), near, np.linspace(0, 24.95, 100)); VV.append(P); FF.append((F if s_ > 0 else F[:, ::-1]) + o); o += len(P)
        S.B.append(Bound('ship', 'ship', np.concatenate(VV), np.concatenate(FF), np.zeros(sum(map(len, FF)), int), [hm], [0, 5], 1.6)); sm, t, b = mat('supw', rough=.5); x = sep(t, attn(t, 'X0')); z = x[2]; lt = lambda a, b_: mth(t, 'LESS_THAN', a, b_); w = A_(lt(mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', mth(t, 'FRACT', mth(t, 'DIVIDE', mth(t, 'SUBTRACT', z, 25.), 3.1)), .55)), .22), lt(mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', mth(t, 'FRACT', mth(t, 'DIVIDE', mth(t, 'ADD', x[1], x[0]), 2.1)), .5)), .30)); bf = nd(t, 'ShaderNodeNewGeometry').outputs['Backfacing']; c = mixc(t, w, (.82, .81, .76), (.9, .62, .25)); t.links.new(mixc(t, bf, c, (.42, .34, .26)), b.inputs['Base Color']); b.inputs['Emission Color'].default_value = (1, .66, .28, 1); t.links.new(A_(w, mth(t, 'MULTIPLY', mth(t, 'SUBTRACT', 1., bf), 1.8)), b.inputs['Emission Strength']); VV, FF, o = [], [], 0
        for z0, H, y0, y1, w_ in ((25., 3.2, -80, 80, 13.6), (28.2, 3., -72, 76, 12.6)):
            yy = np.unique(np.concatenate([np.linspace(y0, y1, 160), np.arange(-14, 14, .3)])); xx = np.linspace(-w_, w_, 40); zv = np.linspace(z0, z0 + H, 9)
            for s_ in (-1, 1):
                P, F = surf(lambda y, v: np.stack([0 * y + s_ * w_, y, v], 1), yy, zv); VV.append(P); FF.append((F if s_ > 0 else F[:, ::-1]) + o); o += len(P); P, F = surf(lambda x_, v: np.stack([x_, 0 * x_ + (y1 if s_ > 0 else y0), v], 1), xx, zv); VV.append(P); FF.append((F[:, ::-1] if s_ > 0 else F) + o); o += len(P)
        S.B.append(Bound('ship', 'ship', np.concatenate(VV), np.concatenate(FF), np.zeros(sum(map(len, FF)), int), [sm], [4], 1.7)); fm, t, b = mat('fun', rough=.5); z = sep(t, attn(t, 'X0'))[2]; t.links.new(mixc(t, mth(t, 'GREATER_THAN', z, 45.6), (.66, .34, .10), (.018, .018, .02)), b.inputs['Base Color']); VV, FF, o = [], [], 0
        for y in (-42., -14., 14., 42.): P, F = surf(lambda a, z: np.stack([2.9 * np.cos(a), y + 3.7 * np.sin(a) - (z - 31) * .13, z], 1), np.linspace(0, 6.2832, 41), np.linspace(31.2, 50, 30)); VV.append(P); FF.append(F + o); o += len(P)
        S.B.append(Bound('ship', 'ship', np.concatenate(VV), np.concatenate(FF), np.zeros(sum(map(len, FF)), int), [fm], [6], 1.8)); X = sim('ship').x(0).astype(float); wh, dk, bf_ = M_('wht', (.85, .85, .82), .5), M_('sgd', None), M_('mast', (.45, .26, .10), .6); T = []
        for s_ in (-1, 1):
            for y in [*np.arange(-66, -40, 10.5), *np.arange(38, 70, 10.5)]: o = lathe('lb', [(0, -4.4), (.55, -3.6), (1.05, -2), (1.2, 0), (1.05, 2), (.55, 3.6), (0, 4.4)], wh, 20); o.data.transform(Matrix.Translation((s_ * 11.5, y, 32.7)) @ Matrix.Diagonal((1, 1, .8, 1)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')); T.append(o)
        T += [J.bx('dh', (0, y, 32.6), (9, 13, 2.6), wh, .1) for y in (-28, 28, 61)] + [cyl((0, 98, 25), (0, 95, 62), .42, bf_, 14), cyl((0, -98, 25), (0, -101, 58), .40, bf_, 14)] + [cyl((0, 95.3, 60), (0, -100.7, 56), .05, dk, 5), cyl((0, 95.3, 60), (0, 132, 25.5), .05, dk, 5), cyl((0, -100.7, 56), (0, -131, 25.5), .05, dk, 5)] + [J.bx('hat', (0, y, 25.6), (7, 7, 1.2), wh, .1) for y in (108, 90, -92, -110)]
        S.dk = merge(T, 'deckgear'); v = co_(S.dk); M = sim('ship').meta['ship']; near_ = np.unique(M['T'][np.isin(M['K'], [2])]); near_ = near_[X[near_, 2] > 24.5]; i, S.dw = mls(X[near_], v, 10, 4.); S.di = near_[i]; S.dv = v; dm, t, b = mat('teak', rough=.7); xx = attn(t, 'X0'); t.links.new(ramp(t, rnoise(t, 1.2), [(.3, (.42, .27, .14)), (.7, (.56, .39, .22))]), b.inputs['Base Color']); st = clad('stl', (.24, .16, .11), (.24, .16, .11), (.12, .10, .09)); S.sh = Sheet('ship', 'ship', [st, dm, st], .05, None, [1, 2, 3]); T = []; bm = M_('boil', (.115, .075, .055), .45, metal=.7); br = M_('boilr', (.05, .04, .035), .5, metal=.6)
        for i in range(25):
            o = lathe('bo', [(0, -2.72), (1.98, -2.70), (2.06, -2.62), (2.06, 2.62), (1.98, 2.70), (0, 2.72)], bm, 40); r = [lathe('rb', [(2.05, y - .09), (2.13, y - .09), (2.13, y + .09), (2.05, y + .09)], br, 40) for y in (-2.5, -.9, .9, 2.5)] + [lathe('dr', [(0, s * 2.71), (.52, s * 2.71), (.52, s * 2.80), (0, s * 2.81)], br, 20, (a, b_, 0)) for s in (-1, 1) for a, b_ in ((-1., -.75), (1., -.75), (0, -.95))]; o = merge([o] + r, 'bo'); o.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); T.append(o)
        S.bo = Cage('ship', [a for a, _ in sim('ship').meta['boiler']], (4, 5, 4), (3.6, 5.4, 3.6), T)
    def go(S, q, t, sp):
        [b.put(t, sp) for b in S.B]; S.sh.go(t, sp); S.bo.put(t, sp); R = sim('ship'); a, b = R.x(t - sp / 2), R.x(t + sp / 2); p, r = np.einsum('vk,vkc->vc', S.dw, a[S.di]), np.einsum('vk,vkc->vc', S.dw, b[S.di]); setco(S.dk, (p + r) / 2); attr(S.dk, 'velocity', (r - p) * FPS, 'FLOAT_VECTOR')
class Snow(Place):
    def build(S):
        g = S.g; J.sky(15, 150, .10); land('snowg', (.70, .75, .82), (.84, .87, .91), (.90, .92, .95), rough=.8); tracks(bed=((.30, .30, .31), (.72, .75, .79))); near = lambda X, Y: abs(Y) < 34 + 8 * np.sin(X * .013); pines(scat(g, 5200, (-700, 2000), (-420, 420), near), g, (8, 17), 1.); ridge('mtA', (.05, .09, .08), 2400, 420, 5, snow=(.80, .84, .90), n=130, col2=(.28, .33, .37)); ridge('mtB', (.20, .26, .33), 4600, 1250, 8, snow=(.86, .90, .95), n=130, col2=(.38, .44, .52)); R = sim('train2'); X = R.x(0); base = [loco((.90, .55, .02), (.03, .05, .12), 'locoB')] + [wagon(k, c, f'wB{i}') for i, (k, c) in enumerate(CARS)]; r = np.random.default_rng(9); st, T, S.cg = [[], []], [[], []], []
        for i, (a, b, *_) in enumerate(R.meta['cars']):
            lo, hi = X[a:b].min(0), X[a:b].max(0); lc = b - a == 99; src = base[0] if lc else base[1 + int(r.integers(len(CARS)))]; o = link(bpy.data.objects.new(f'b{i}', src.data.copy())); L = 19. if lc else hi[0] - lo[0]; o.data.transform(Matrix.Diagonal((L / (18.6 if lc else 13.7), 1, 1, 1)) @ Matrix.Rotation(math.pi, 4, 'Z')); v = co_(o); v[:, 0] -= L / 2 + (0 if lc else 0); z0, z1 = lo[2], hi[2]; v[:, 2] -= (z0 + z1) / 2; setco(o, v); k = 0 if lc else 1; st[k].append(a); T[k].append(o); S.rs = getattr(S, 'rs', {}); S.rs[k] = tuple(hi - lo)
        [setattr(o, 'hide_render', True) for o in base]; S.cg = [Cage('train2', st[0], (11, 3, 3), S.rs[0], T[0]), Cage('train2', st[1], (8, 3, 3), S.rs[1], T[1])]
    def go(S, q, t, sp):
        R = sim('train2')
        for c in S.cg:
            for o, i, w in c.o: c_ = R.x(t, i[:1])[0].mean(0); far = q.get('near') and abs(c_[0] - R.fr(t)) > q['near']; o.hide_render = bool(far)
        [setattr(c, 'o_', c.o) for c in S.cg]
        for c in S.cg: al = c.o; c.o = [x for x in al if not x[0].hide_render]; c.put(t, sp); c.o = al
class Desert(Place):
    def build(S):
        g = S.g; J.sky(26, 205, .105); land('redd', (.38, .125, .045), (.52, .20, .075), (.60, .28, .12), sc=.012); tracks(-1700, 1500, bed=((.22, .13, .09), (.46, .30, .22))); m = M_('mesa', (.40, .13, .055), .95); m2 = M_('mesab', (.52, .22, .10), .95)
        for i in range(26):
            a = g.uniform(0, 6.28); r = g.uniform(700, 3200); x, y = r * math.cos(a), r * math.sin(a)
            if abs(y) < 220: continue
            R = g.uniform(60, 190); H = g.uniform(50, 170); n = 72; an = np.arange(n) / n * 6.283; w = 1 + .16 * np.sin(an * 3 + g.uniform(0, 6)) + .09 * np.sin(an * 7 + g.uniform(0, 6)) + .05 * np.sin(an * 17 + g.uniform(0, 6)) + g.normal(0, .02, n); V = np.concatenate([np.stack([x + np.cos(an) * R * w * q, y + np.sin(an) * R * w * q, np.full(n, z * H - 1)], 1) for q, z in ((2.1, 0), (1.35, .33), (1.05, .42), (1., .72), (1.04, .74), (.97, 1.), (.0, 1.02))]); I = np.arange(6 * n).reshape(6, n); K_ = np.roll(I, -1, 1); o = mesh('mesa', V, np.stack([I, K_, K_ + n, I + n], -1).reshape(-1, 4), m, False); o.data.materials.append(m2); mi = np.zeros(6 * n, 'i4'); mi[4 * n:5 * n] = 1; o.data.polygons.foreach_set('material_index', mi)
        v = [merge([lathe('ct', [(0, 0), (.16, 0), (.19, 1.2), (.17, 2.6), (.08, 2.9), (0, 2.95)], M_('cact', (.07, .16, .06), .8), 12)] + [lathe('ca', [(0, 0), (.10, 0), (.11, .8), (.05, 1.0), (0, 1.02)], M_('cact', None), 10, (s * .42, 0, z)) for s, z in ((1, 1.2), (-1, 1.5))] + [cyl((0, 0, z), (s * .42, 0, z + .05), .09, M_('cact', None), 8) for s, z in ((1, 1.2), (-1, 1.5))], 'cac'), mesh('shr', J._ico()[0] * (.5, .5, .35) * (1 + .3 * np.sin(J._ico()[0][:, :1] * 9) * np.cos(J._ico()[0][:, 1:2] * 8)), J._ico()[1], M_('shru', (.20, .19, .08), .9), False), mesh('rk', J._ico()[0] * (.6, .45, .35) * (1 + .2 * np.sin(J._ico()[0][:, :1] * 4 + 1)), J._ico()[1], M_('mesa', None), False)]; P = scat(g, 2600, (-800, 700), (-420, 420), lambda X, Y: abs(Y) < 10 + 45 * (abs(X) < 20)); instanced('cact', v, P, g.uniform(.6, 1.9, len(P)), g)
        st = M_('steelt', (.72, .74, .76), .35, metal=.6); rd = M_('sgr', (.75, .02, .01), .4); cc = M_('cnc', (.55, .54, .51), .85)
        for s in (-1, 1):
            Bx = [((a, s * (49 + b), 11), (1.0, 1.0, 23)) for a in (-4, 4) for b in (-4, 4)] + [((0, s * (49 + b), z), (8, .5, .5)) for b in (-4, 4) for z in np.arange(3, 23, 4.)] + [((a, s * 49, z), (.5, 8, .5)) for a in (-4, 4) for z in np.arange(3, 23, 4.)]; boxes('tow', *[np.array(q, float) for q in zip(*Bx)], st)
            for z in np.arange(3, 19, 4.):
                for a in (-4, 4): cyl((a, s * 45, z), (a, s * 53, z + 4), .16, st, 8); cyl((a, s * 53, z), (a, s * 45, z + 4), .16, st, 8)
                for b in (45, 53): cyl((-4, s * b, z), (4, s * b, z + 4), .16, st, 8)
            boxes('towb', [(0, s * 49, 0)], [(15, 15, 2.4)], cc); boxes('towt', [(0, s * 49, 23)], [(10, 10, 1.4)], rd); cyl((0, s * 45.2, 0), (0, s * 45.2, 22), .7, rd, 20); [cyl((26, s * (70 + b), .5), (4, s * (49 + b), 22), .20, st, 8) for b in (-4, 4)]
        R = sim('net'); E = R.Z['E']; X = R.x(0); hor = abs(X[E[:, 0], 2] - X[E[:, 1], 2]) < .01; ed = (X[E[:, 0], 2] > 13.9) & (X[E[:, 1], 2] > 13.9) | (X[E[:, 0], 2] < .5) & (X[E[:, 1], 2] < .5); S.L0 = np.linalg.norm(X[E[:, 0]] - X[E[:, 1]], axis=1); S.N = [Beams('net', E[~ed], np.full((~ed).sum(), .26), M_('rub', (.02, .10, .55), .4, coat=.3), False), Beams('net', E[ed], np.full(ed.sum(), .5), M_('rube', (.92, .32, .02), .4, coat=.3), False)]; S.l = [S.L0[~ed], S.L0[ed]]
    def go(S, q, t, sp): [n.put(t, sp, None, l) for n, l in zip(S.N, S.l)]
# ---- the hill: 4 % slope from x = 0 on, eased in over 120 m
def path(s):
    a = .04
    if s <= -60: return s, 0.
    if s < 60: return s, a / 240 * (s + 60) ** 2
    return s, a * s
def _hill():      # position of the front with time: gravity on the part of the train on the slope plus rolling resistance of 0.0012 of its weight
    x, v, dt = -60., 100 / 3.6, .02; X = [x]; off = np.arange(0, 1500, 10.)
    for _ in range(int(230 / dt)): sl = np.clip((x - off + 60) / 120, 0, 1) * .04; v -= 9.81 * (sl.mean() + math.copysign(.0012, v)) * dt; x += v * dt; X.append(x)
    return np.array(X), dt
_H = []
def hillx(t): _H or _H.append(_hill()); X, dt = _H[0]; return float(np.interp(t / dt, np.arange(len(X)), X)) if t > 0 else -60. + 27.78 * t
class Alps(Place):
    def build(S):
        g = S.g; J.sky(33, 215, .105); y = np.concatenate([-np.geomspace(3400, 3, 90), np.geomspace(3, 3400, 90)]); x = np.arange(-3200, 4600, 26.); X, Y = np.meshgrid(x, y, indexing='ij'); base = np.array([path(a)[1] for a in x])[:, None]; d = np.clip((abs(Y) - 16) / 700, 0, None); n = sum(np.sin(X * a + b) * np.cos(Y * c + e) * h for a, b, c, e, h in [(g.uniform(.5, 1) * f, g.uniform(0, 6), g.uniform(.5, 1) * f, g.uniform(0, 6), .0035 / f) for f in np.geomspace(.002, .05, 16)]); Z = base * np.clip(1.15 - abs(Y) / 2600, .1, 1) - .47 + np.minimum(d, 2.2) ** 1.5 * (75 + 34 * n) + np.clip(d * 6, 0, 1) * n * 5; Z[:, abs(y) < 14] = base - .47; m, t, b = mat('alp', rough=.95); p = nd(t, 'ShaderNodeSeparateXYZ'); ge = nd(t, 'ShaderNodeNewGeometry'); t.links.new(ge.outputs['Normal'], p.inputs[0]); q = ramp(t, noise(t, .02, 7., .6), [(.35, (.055, .13, .02)), (.62, (.13, .22, .04))]); q = mixc(t, mth(t, 'MULTIPLY', ramp(t, noise(t, 1.3, 5.), [(.42, (0, 0, 0)), (.6, (1, 1, 1))]), .4), q, (.21, .28, .07)); t.links.new(mixc(t, mth(t, 'LESS_THAN', p.outputs[2], .72), q, (.17, .165, .15)), b.inputs['Base Color']); I = np.arange(X.size).reshape(X.shape); o = mesh('alps', np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([I[:-1, :-1], I[1:, :-1], I[1:, 1:], I[:-1, 1:]], -1).reshape(-1, 4), m, True)
        from scipy.interpolate import RegularGridInterpolator as RG; f = RG((x, y), Z); n = 9000; X, Y = g.uniform(-1500, 3000, n), g.uniform(-900, 900, n); q = np.sin(X * .011) * np.cos(Y * .013) + .5 * np.sin(X * .031 + 2) ; k = (abs(Y) > 26) & ((q > .1) | (g.random(n) < .05)); P = np.stack([X[k], Y[k], f(np.stack([X[k], Y[k]], 1)) - .2], 1); pines(P, g, (8, 17), 0.); tracks(-1700, 2300, path=path); ridge('mtA', (.08, .13, .08), 5200, 1500, 5, snow=(.82, .86, .92), n=150, col2=(.28, .29, .31)); ridge('mtB', (.18, .24, .32), 8200, 2700, 8, snow=(.88, .91, .96), n=150, col2=(.36, .42, .50))
        S.f = f; hb = [M_('chw', (.72, .66, .55), .9), M_('chr', (.22, .10, .05), .8)]
        for x_, y_ in ((420, 95), (455, 130), (505, 88), (980, -120), (1010, -150), (1660, -82)): z = float(f((x_, y_))); J.bx('ch', (x_, y_, z + 2.4), (11, 9, 6), hb[0]); o = poly('chr', [(-6.6, 5.2), (0, 9.4), (6.6, 5.2), (6.3, 4.9), (-6.3, 4.9)], -5.8, 5.8, hb[1], 0); o.location = (x_, y_, z)
    def put(S, q, t, sp, x): S.tr.show(True); S.tr.put([(2, hillx(t - sp / 2)), (4, hillx(t + sp / 2))], path)
def tumble(D, ax, s):      # rotation matrices: a block that has moved D has turned by about D / s (rolling)
    a = D / s; c, n = np.cos(a), np.sin(a); x, y, z = ax.T; C = 1 - c; return np.stack([np.stack([c + x * x * C, x * y * C - z * n, x * z * C + y * n], 1), np.stack([y * x * C + z * n, c + y * y * C, y * z * C - x * n], 1), np.stack([z * x * C - y * n, z * y * C + x * n, c + z * z * C], 1)], 1)
class Giza(Place):
    def build(S):
        g = S.g; J.sky(31, 236, .11); land('sandg', (.37, .25, .13), (.48, .34, .19), (.56, .41, .24), sc=.012); tracks(-2600, 2600, bed=((.36, .28, .19), (.58, .46, .32))); S.ax = g.normal(size=(1000000, 3)); S.ax /= np.linalg.norm(S.ax, axis=1)[:, None]; m, t, b = mat('lime', rough=.92); a = attn(t, 'tone', 'Fac'); n = noise(t, 1.1, 6., .65); q = mth(t, 'ADD', mth(t, 'MULTIPLY', a, .65), mth(t, 'MULTIPLY', n, .5)); t.links.new(ramp(t, q, [(.18, (.27, .18, .10)), (.5, (.44, .32, .19)), (.85, (.58, .45, .30))]), b.inputs['Base Color']); bump(t, b, n, .4, .15); S.m = m; S.st = {}; S.mo = None
        def pyr(x, y, B, H, n):      # stepped pyramids in the distance
            z = np.arange(n) * H / n; boxes('py2', np.stack([np.full(n, x), np.full(n, y), z + H / n / 2], 1), np.stack([B * (1 - z / H), B * (1 - z / H), np.full(n, H / n)], 1), M_('lime2', (.52, .39, .24), .95))
        pyr(420, 470, 215, 143, 90); pyr(840, 800, 105, 65, 40); [pyr(730 + 60 * i, 900, 40, 26, 14) for i in range(3)]; J.far(g, 1500, 3200, 900, (10, 40), name='cairo', clear=lambda x, y: y < 900); P = scat(g, 1500, (-500, 500), (-400, 400), lambda X, Y: (abs(Y) < 8) | (np.maximum(abs(X), abs(Y)) < 118)); v = [mesh('rk', J._ico()[0] * (.6, .45, .35) * (1 + .2 * np.sin(J._ico()[0][:, :1] * (4 + i) + i)), J._ico()[1], M_('lime2', None), False) for i in range(3)]; instanced('rks', v, P, g.uniform(.3, 1.3, len(P)), g); S.X = None
    def blocks(S, P, s, R=None, vel_=None, ids=None, name='blk'):
        n = len(P); v = CUBE[None] * s * .985; v = np.repeat(v, n, 0) if R is None else np.einsum('nij,kj->nki', R, CUBE * s * .985); V = (P[:, None] + v).reshape(-1, 3); o = mesh(name, V, (FACES[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4), S.m, False); a = o.data.attributes.new('tone', 'FLOAT', 'POINT'); tn = np.modf(np.sin(ids * 12.9898) * 43758.5453)[0] % 1; a.data.foreach_set('value', np.repeat(tn, 8).astype('f4'))
        if vel_ is not None: attr(o, 'velocity', np.repeat(vel_, 8, 0), 'FLOAT_VECTOR')
        return o
    def go(S, q, t, sp):
        S.mo and drop(S.mo); S.mo = None; k = q.get('sim', 'pyr100'); [setattr(o, 'hide_render', True) for o in S.st.values()]; S.pi and setattr(S.pi, 'hide_render', True)
        if k == 'pyrX': return S.big(t, sp)
        R = sim(k); mv = R.Z['mv']; ids = np.arange(len(mv))
        if k not in S.st: S.st[k] = S.blocks(R.x(0)[~mv], 2.35, None, None, ids[~mv], k)
        S.st[k].hide_render = False; I = np.flatnonzero(mv); A, B = R.x(t - sp / 2, I).astype(float), R.x(t + sp / 2, I).astype(float); P = (A + B) / 2; D = np.linalg.norm(P - R.x(0, I), axis=1); D = np.maximum(0, D - .3); S.mo = S.blocks(P, 2.35, tumble(D, S.ax[I], 2.35), (B - A) * FPS, I, 'mov')
    pi = None; _hot = None
    def big(S, t, sp):      # 36,000 km/h: simulated shock for 42 ms, then free flight
        if S.X is None:
            Z = np.load('out/tn/pyrX.npz'); S.X = Z['X']; S.tt = Z['t']; S.V = Z['V'].astype('f4'); S.hot = Z['hot'].astype(float); r = np.random.default_rng(2); L = []
            for i in range(8): u = i / 7; mm = mat(f'xl{i}', tuple(np.array((.27, .18, .10)) * (1 - u) + np.array((.58, .45, .30)) * u), .92)[0]; c = J._ico()[0] if i % 2 else None; o = boxes(f'xb{i}', [(0, 0, 0)], [(1, 1, 1)], mm); v = co_(o) * (1 + r.uniform(-.22, .22, (8, 1))); setco(o, v); L.append(o)
            c = bpy.data.collections.new('xb'); [([w.objects.unlink(o) for w in list(o.users_collection)], c.objects.link(o)) for o in L]; S.pi = instancer('xbi', c); S.ix = r.integers(0, 8, len(S.V)); S.rt = r.uniform(0, 6.28, (len(S.V), 3)); S.dr = r.lognormal(0, .5, len(S.V)); S.fz = None
        T1 = S.tt[-1]
        if t <= T1: q = np.interp(max(t, 0), S.tt, np.arange(len(S.tt))); a = min(int(q), len(S.tt) - 2); P = S.X[a] * (1 - q + a) + S.X[a + 1] * (q - a)
        else: u = t - T1; k = .012 * S.dr[:, None]; P = S.X[-1] + S.V * ((1 - np.exp(-k * u)) / k); P[:, 2] -= 4.905 * u * u; P[:, 2] = np.maximum(P[:, 2], .3)
        sp_ = np.linalg.norm(S.V, axis=1)[:, None]; rot = S.rt + (sp_ * max(0, t - T1) / 60 * S.ax[:len(P)]); S.pi.hide_render = False; pts(S.pi, P, rot if t > T1 else S.rt * 0, np.full(len(P), 1.5) if t < T1 else np.minimum(1.5, 1.5 * S.dr), S.ix)
