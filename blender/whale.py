# Blender sets of #194: the whale, its slides, the town and the sea.   OUT=dir TH=1 /home/user/blender-env/bin/python blender/whale.py f0,f1,..|all PCT SPP
import sys, os, math, time; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'long/any-height', 'long/no-friction']
import numpy as np, bpy; from bkit import *; import jsets as J; from jsets import mth, mixc; import balloon as BL; from balloon import attn, sep, rest_facade, clad, person, Shell; import whale_film as FM; from whale_film import R, FPS, SHOTS, FR, N, S0; from mathutils import Matrix, Vector
BL.WB = 'out/wh'; BL.W = lambda k, P: P; BL.Wv = lambda k, V: V; SEA, SAND = 712., 640.; M_ = J.M_; pos = lambda t: sep(t, nd(t, 'ShaderNodeNewGeometry').outputs['Position'])
def tubes(name, P, Q, r, m, n=8):      # many straight pipes as one mesh
    P, Q = np.asarray(P, float), np.asarray(Q, float); r = np.broadcast_to(r, len(P)); d = Q - P; d /= np.linalg.norm(d, axis=1)[:, None]; a = np.cross(d, [.31, .17, .93]); a /= np.linalg.norm(a, axis=1)[:, None]; b = np.cross(d, a); th = np.arange(n) / n * 2 * np.pi; o = a[:, None] * np.cos(th)[None, :, None] + b[:, None] * np.sin(th)[None, :, None]; V = np.concatenate([P[:, None] + o * r[:, None, None], Q[:, None] + o * r[:, None, None], Q[:, None] + o * r[:, None, None] * .02], 1).reshape(-1, 3); i = np.arange(n); j = (i + 1) % n; f = np.concatenate([np.stack([i, j, j + n, i + n], 1), np.stack([i, j, j + n, i + n], 1) + n]); return mesh(name, V, (f[None] + (np.arange(len(P)) * 3 * n)[:, None, None]).reshape(-1, 4), m, True)
# ---- the whale
S_ = np.array([0, .35, 1., 2., 3.2, 4.6, 6, 9, 12, 15, 18, 20.5, 22.3, 23.6]); HW = np.array([.12, .62, 1.02, 1.38, 1.62, 1.80, 1.92, 2.05, 2.0, 1.70, 1.12, .62, .32, .20]); TP = np.array([.05, .30, .52, .72, .90, 1.05, 1.18, 1.45, 1.55, 1.45, 1.10, .78, .55, .34]); BT = np.array([-.25, -.62, -1.0, -1.38, -1.72, -1.95, -2.08, -2.10, -1.90, -1.45, -.85, -.42, -.16, .04])
from scipy.interpolate import PchipInterpolator as PC
class Whale:
    def __init__(S):
        import whale_sim as WS; S.ST = WS.ST; X = WS.WX.reshape(17, 9, 3); S.w0 = np.linalg.norm(X[:, 7] - X[:, 1], axis=1) / 2; S.h0 = np.linalg.norm(X[:, 5] - X[:, 3], axis=1) / 2; S.z0 = X[:, 4, 2]; S.parts = []
        ns, na = 150, 96; s = 23.6 * (np.linspace(0, 1, ns) ** 1.15); hw, tp, bt = [PC(S_, q)(s) for q in (HW, TP, BT)]; a = np.arange(na) / na * 2 * np.pi; e = 2 / 2.25; cy, cz = np.sign(np.sin(a)) * abs(np.sin(a)) ** e, np.sign(np.cos(a)) * abs(np.cos(a)) ** e; V = np.stack([np.repeat(s[:, None], na, 1), hw[:, None] * cy, (tp + bt)[:, None] / 2 + (tp - bt)[:, None] / 2 * cz], -1)
        low = np.clip((-cz - .05) / .35, 0, 1); gr = np.exp(-((s - 6.) / 6.2) ** 4)[:, None] * low; V[..., 2] -= 0; k = .045 * gr * np.cos(a * na / 4) ** 1; V[..., 1] += k * cy * 1.; V[..., 2] += k * cz      # throat grooves
        mouth = np.exp(-((V[..., 2] + .10 + .10 * np.clip(s[:, None] - 1, 0, 9) - .10 * np.clip(s[:, None] - 3.2, 0, 2) * 0) / .05) ** 2) * (s < 4.6)[:, None] * (abs(cy) > .3); V[..., 1] -= .06 * mouth * cy
        V[0] = V[0].mean(0) + (V[0] - V[0].mean(0)) * .02; V[-1] = V[-1].mean(0) + (V[-1] - V[-1].mean(0)) * .02; i = np.arange(ns * na).reshape(ns, na); j = np.roll(i, -1, 1); F = np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4); S.m = m = S.skin(); S.add(V.reshape(-1, 3), F, m, np.stack([V[..., 0], V[..., 1], cz * 1. + 0 * V[..., 0]], -1).reshape(-1, 3), mouth.ravel())
        def fin(root, tip, chord0, chord1, sweep, th, n=26, mm=14, bend=0.):      # flat blade from root to tip; chords along the body
            u = np.linspace(0, 1, n); a = np.arange(2 * mm) / (2 * mm) * 2 * np.pi; root, tip = np.array(root, float), np.array(tip, float); d = (tip - root) / np.linalg.norm(tip - root); nrm = np.cross(d, [1, 0, 0]); nrm /= np.linalg.norm(nrm); P = []
            for q in u: c = (chord0 * (1 - q) + chord1 * q) * math.sqrt(max(1e-4, 1 - q ** 6)); o = root + (tip - root) * q + np.array([sweep * q ** 1.4, 0, 0]) + nrm * bend * math.sin(q * math.pi); P.append(o + np.outer((.5 - .5 * np.cos(a)) * c, [1, 0, 0]) + np.outer(np.sin(a) * th * (1 - .7 * q) * np.sin(np.clip(.5 - .5 * np.cos(a), .02, .98) ** .6 * math.pi), nrm))
            P = np.array(P); i = np.arange(n * 2 * mm).reshape(n, 2 * mm); j = np.roll(i, -1, 1); P = P.reshape(-1, 3); S.add(P, np.stack([i[:-1], i[1:], j[1:], j[:-1]], -1).reshape(-1, 4), m, np.stack([P[:, 0], P[:, 1], np.full(len(P), .35)], -1), np.zeros(len(P)))
        for y in (-1, 1): fin((6.3, 1.72 * y, -1.05), (8.6, 4.1 * y, -1.9), 1.5, .45, .9, .17); fin((22.0, .10 * y, .22), (23.4, 3.35 * y, .40), 2.0, .35, .95, .13)
        fin((18.6, 0, 1.0), (19.5, 0, 1.75), 1.1, .25, .35, .08)
        v, f = ico(3); wm = mat('eyew', (.75, .75, .72), .12, coat=1.)[0]; pm = mat('eyep', (.01, .01, .012), .05, coat=1.)[0]
        for y in (-1, 1): S.add(v * [.17, .07, .13] + [4.55, 1.735 * y, -.42], f, wm, None, None); S.add(v * [.095, .06, .10] + [4.53, 1.775 * y, -.42], f, pm, None, None)
    def skin(S):
        m, t, b = mat('whale', rough=.28, coat=.5); L = t.links.new; q = sep(t, attn(t, 'X0')); n1 = nd(t, 'ShaderNodeTexNoise', i_Scale=1.1, i_Detail=8., i_Roughness=.62); n2 = nd(t, 'ShaderNodeTexNoise', i_Scale=5., i_Detail=4., i_Roughness=.6); [L(attn(t, 'X0'), n.inputs['Vector']) for n in (n1, n2)]
        top = ramp(t, n1.outputs[0], [(.34, (.045, .105, .165)), (.52, (.085, .175, .245)), (.68, (.17, .27, .33))]); bel = mixc(t, n1.outputs[0], (.40, .47, .50), (.62, .66, .66)); k = nd(t, 'ShaderNodeMapRange'); k.inputs[1].default_value = -.15; k.inputs[2].default_value = -.62; L(mth(t, 'ADD', q[2], mth(t, 'MULTIPLY', mth(t, 'SUBTRACT', n1.outputs[0], .5), .5)), k.inputs[0]); c = mixc(t, k.outputs[0], top, bel); sp = mth(t, 'GREATER_THAN', n2.outputs[0], .66); c = mixc(t, mth(t, 'MULTIPLY', sp, .35), c, (.36, .45, .49)); c = mixc(t, mth(t, 'MULTIPLY', attn(t, 'mouth', 'Fac'), .85), c, (.015, .03, .045)); L(c, b.inputs['Base Color']); bump(t, b, n2.outputs[0], .15, .03); return m
    def add(S, V, F, m, X0, mo):
        s = np.clip(V[:, 0], S.ST[0] - .6, 25.5); i = np.clip(np.searchsorted(S.ST, s) - 1, 0, 15); u = (s - S.ST[i]) / (S.ST[i + 1] - S.ST[i]); zc = np.interp(np.clip(s, S.ST[0], S.ST[-1]), S.ST, S.z0); zc = zc; o = mesh('whale', V, F, m, True)
        if X0 is not None: attr(o, 'X0', X0, 'FLOAT_VECTOR'); attr(o, 'mouth', mo)
        S.parts.append((o, i, u, V[:, 0], V[:, 1], V[:, 2] - zc))
    def frames(S, X):
        X = X.reshape(17, 9, 3); C = X[:, 4] * .5 + X[:, [1, 7, 3, 5]].mean(1) * .5; W = (X[:, 7] - X[:, 1]) / 2 / S.w0[:, None]; H = (X[:, 5] - X[:, 3]) / 2 / S.h0[:, None]; W = W * .8 + .2 * W.mean(0)
        T = np.gradient(C, S.ST, axis=0); return C, T, W, H
    def pose(S, X, o):      # smooth curve through the simulated rings (cubic between them)
        C, T, W, H = S.frames(X); _, i, u, s, y, z = o; h = (S.ST[i + 1] - S.ST[i])[:, None]; q = np.clip(u, 0, 1)[:, None]; P = (2 * q ** 3 - 3 * q ** 2 + 1) * C[i] + (q ** 3 - 2 * q ** 2 + q) * h * T[i] + (-2 * q ** 3 + 3 * q ** 2) * C[i + 1] + (q ** 3 - q ** 2) * h * T[i + 1] + (u[:, None] - q) * h * np.where(u[:, None] < 0, T[i], T[i + 1]); w = W[i] * (1 - q) + W[i + 1] * q; k = H[i] * (1 - q) + H[i + 1] * q; k = k / (np.linalg.norm(k, axis=1)[:, None] + 1e-9) * np.clip(np.linalg.norm(k, axis=1)[:, None], .7, 1.25); w = w / (np.linalg.norm(w, axis=1)[:, None] + 1e-9) * np.clip(np.linalg.norm(w, axis=1)[:, None], .8, 1.3); return P + w * y[:, None] + k * z[:, None]
    def put(S, k, t, r):
        r = max(r, 1e-3); q = R(k); a, b = q.whale(t - .5 * r / FPS), q.whale(t + .5 * r / FPS)
        x = q.at(t)[0]; tk = 0. if k == 'small' else 1 - FM.sm((x + 14) / 34.)      # flippers folded and flukes curled while it is in the trough
        for n, o in enumerate(S.parts):
            if tk > 0 and n in (1, 2, 3, 4):
                y, z = o[4], o[5]; g = np.sign(np.mean(y)); d = abs(y) - (1.72 if n in (1, 3) else 1.9); d = np.maximum(d, 0)
                y2, z2 = (g * (np.minimum(abs(y), 1.72) + .12 * d), z + .62 * d) if n in (1, 3) else (g * (np.minimum(abs(y), 1.9) + .55 * d), z + .55 * d); o = (*o[:4], y * (1 - tk) + y2 * tk, z * (1 - tk) + z2 * tk)
            p, u = S.pose(a, o), S.pose(b, o); setco(o[0], (p + u) / 2); attr(o[0], 'velocity', (u - p) * FPS, 'FLOAT_VECTOR')
# ---- the slides
def bigslide(k):
    P = R(k).prof; g = np.random.default_rng(2); O = []; j = np.arange(0, len(P), 2 if len(P) < 1500 else 4); Q = P[j]; th = np.radians(np.linspace(-74, 74, 41)); Rc = 3.0; tz = np.stack([-Q[:, 3], 0 * Q[:, 0], Q[:, 2]], 1); base = np.stack([Q[:, 0], 0 * Q[:, 0], Q[:, 1]], 1)
    def shell(R_, name, m, flip): V = base[:, None] + tz[:, None] * (Rc - R_ * np.cos(th))[None, :, None] + np.array([0, 1, 0])[None, None] * (R_ * np.sin(th))[None, :, None]; i = np.arange(V.shape[0] * 41).reshape(-1, 41); f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); return mesh(name, V.reshape(-1, 3), f[:, ::-1] if flip else f, m, True), V
    im, t, b = mat('chute', rough=.10, coat=1.); q = pos(t); n = nd(t, 'ShaderNodeTexNoise', i_Scale=.9, i_Detail=6., i_Roughness=.6); mp = nd(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.12, 1.6, .12); S_t = mp; t.links.new(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], mp.inputs[0]); t.links.new(mp.outputs[0], n.inputs['Vector']); t.links.new(ramp(t, n.outputs[0], [(.36, (.02, .30, .52)), (.60, (.035, .42, .62)), (.72, (.60, .80, .86))]), b.inputs['Base Color']); bump(t, b, n.outputs[0], .35, .12)
    om = M_('chuteo', (.95, .52, .02), .30, coat=.8); O += [shell(Rc, 'in', im, 0)[0]]; o, V = shell(Rc + .16, 'out', om, 1); O.append(o)
    for e in (0, 40): L = V[:, e] * 1.; O.append(tubes('rail', L[:-1], L[1:], .24, om, 10))
    step = max(4, int(6 / (.5 * (j[1] - j[0])))); rg = V[::step]; O.append(tubes('rings', rg[:, :-1].reshape(-1, 3), rg[:, 1:].reshape(-1, 3), .17, M_('ringm', (.90, .90, .88), .35), 6))
    st = M_('steel', (.80, .82, .84), .38, metal=.3); H = P[0, 1]; A, B, r = [], [], []; dx = max(9., H * .045); xs = np.arange(P[0, 0] + 2, -2, dx)
    for i, x in enumerate(xs):
        z = np.interp(x, P[:, 0], P[:, 1]) - .4
        if z < 1.5: continue
        w = 3.4 + z * .055; r0 = .22 + z * .0016; nl = max(1, int(z / max(9., dx * .9))); zz = np.linspace(0, z, nl + 1); wy = w + (3.0 - w) * zz / z
        for s in (-1, 1): A.append((x, s * wy[0], 0)); B.append((x, s * wy[-1], z)); r.append(r0)
        for a in range(nl):
            A += [(x, -wy[a], zz[a]), (x, wy[a], zz[a]), (x, -wy[a + 1], zz[a + 1])]; B += [(x, wy[a + 1], zz[a + 1]), (x, -wy[a + 1], zz[a + 1]), (x, wy[a + 1], zz[a + 1])]; r += [r0 * .5] * 3
        if i + 1 < len(xs):
            z2 = np.interp(xs[i + 1], P[:, 0], P[:, 1]) - .4
            for a in range(1, nl + 1):
                if zz[a] < z2:
                    v2 = 3.4 + z2 * .055; y2 = v2 + (3.0 - v2) * zz[a] / z2
                    for s in (-1, 1): A.append((x, s * wy[a], zz[a])); B.append((xs[i + 1], s * y2, zz[a])); r.append(r0 * .55); A.append((x, s * wy[a], zz[a])); B.append((xs[i + 1], s * (v2 + (3. - v2) * min(1, zz[a - 1] / z2)), zz[a - 1])); r.append(r0 * .4)
    O.append(tubes('frame', A, B, np.array(r), st, 6)); x0 = P[0, 0]; O.append(boxes('plat', [(x0 - 5, 0, H - .5), (x0 - 10.2, 0, H + 1.)], [(11, 12, .6), (.3, 12, 2.6)], M_('platm', (.62, .64, .66), .7))); w = 6 + H * .045; c4 = [(x0 - 5 + sx * w, sy * w, 0) for sx in (-1, 1) for sy in (-1, 1)]; t4 = [(x0 - 5 + sx * 5, sy * 5.5, H - .6) for sx in (-1, 1) for sy in (-1, 1)]; nl = max(2, int(H / 14)); A, B = [], []
    lv = [[np.array(a) * (1 - u) + np.array(b) * u for a, b in zip(c4, t4)] for u in np.linspace(0, 1, nl + 1)]
    for a in range(nl):
        for p, q in ((0, 1), (1, 3), (3, 2), (2, 0)): A += [lv[a][p], lv[a + 1][p], lv[a][q]]; B += [lv[a + 1][q], lv[a + 1][q], lv[a + 1][p]]
    O += [tubes('tower', c4, t4, .4 + H * .0016, st, 8), tubes('towb', A, B, .16 + H * .0007, st, 6)]; return O
class Small:      # the ordinary slide, as simulated sheets
    def __init__(S):
        M = R('small').meta['slide']; np.savez('out/wh/small%d_sheet.npz' % os.getpid(), X0=M['X0'], T=M['T'], K=M['K']); k = 'small%d' % os.getpid(); BL.SIM[k] = dict(sp=1.); f = lambda n, c: clad(n, c, tuple(x * .8 for x in c), (.8, .8, .78), rough=.25); S.h = Shell(k, [f('sc', (.03, .34, .62)), f('sp', (.92, .16, .06)), f('spo', (.85, .85, .83)), f('sca', (.95, .60, .03))], .05); os.remove(f'out/wh/{k}_sheet.npz'); S.i = slice(*M['i']); S.k = 'small'; S.lim = 1.6; S.T = S.h.T; S.E0 = S.len(S.h.X0)
    def len(S, X): return np.stack([np.linalg.norm(X[S.T[:, i]] - X[S.T[:, (i + 1) % 3]], axis=1) for i in range(3)], 1)
    def put(S, t, r): q = R(S.k); a, b = q.raw(t - .5 * r / FPS, S.i), q.raw(t + .5 * r / FPS, S.i); X = (a + b) / 2; S.h.put(dict(SX=X, SV=(b - a) * FPS, sok=(S.len(X) < S.lim * S.E0 + .1).all(1)))
class Hotel(Small):
    def __init__(S):
        M = R('ramp').meta['hotel']; k = 'hotel%d' % os.getpid(); np.savez(f'out/wh/{k}_sheet.npz', X0=M['X0'], T=M['T'], K=M['K']); BL.SIM[k] = dict(sp=1.); fa = rest_facade('hfa', (.78, .66, .52), (.05, .12, .16), 3.47, 3.6, .62, .60); fb = rest_facade('hfb', (.74, .62, .49), (.05, .12, .16), 6.5, 3.6, .22, .5); con = clad('hro', (.50, .49, .47), (.40, .39, .37), (.45, .43, .40)); fl = clad('hfl', (.52, .42, .33), (.62, .60, .57), (.45, .43, .40)); wa = clad('hwa', (.66, .60, .50), (.66, .60, .50), (.45, .43, .40)); S.h = Shell(k, [fa, fb, con, fl, wa], .30, lambda c, K: np.where((K < 2)[:, None], c - [235., 0, 0], np.array([0, 0, 1.])) * np.where((K == 0)[:, None], [1, 0, 0], np.where((K == 1)[:, None], [0, 1, 0], [1, 1, 1]))); os.remove(f'out/wh/{k}_sheet.npz'); S.i = slice(*M['i']); S.k = 'ramp'; S.lim = 1.35; S.T = S.h.T; S.E0 = S.len(S.h.X0)
# ---- the place
class Place:
    def __init__(S):
        J.sky(36, 148, .11); g = S.g = np.random.default_rng(7); S.t = []; S.w = Whale(); S.sl = {}; S.small = None; S.hot = None; S.o = []; S.ground(); S.town(); S.sea(); S.park(); S.pal(); S.guard = person('guard', M_('guard', (.02, .035, .09), .5), (711.5, -11.5, -1.42), yaw=float(os.environ.get('GY', 25)), arm=(12, 12)); J.MATS.pop('dummy', None)
    def quads(S, name, xs, ys, z, m, skip=()):      # a flat sheet with holes; z may be a function of x
        X, Y = np.meshgrid(xs, ys, indexing='ij'); zf = z if callable(z) else (lambda x: x * 0 + z); V = np.stack([X, Y, zf(X)], -1).reshape(-1, 3); i = np.arange(len(V)).reshape(X.shape); cx = (np.array(xs)[1:] + np.array(xs)[:-1]) / 2; cy = (np.array(ys)[1:] + np.array(ys)[:-1]) / 2; f = [(i[a, b], i[a + 1, b], i[a + 1, b + 1], i[a, b + 1]) for a in range(len(cx)) for b in range(len(cy)) if not any(x0 < cx[a] < x1 and y0 < cy[b] < y1 for x0, x1, y0, y1 in skip)]; return mesh(name, V, np.array(f), m)
    def ground(S):
        import inspect; src = inspect.getsource(J.cityground).replace('34.', '62.').replace('935.', '99999.').replace('w=5.', 'w=7.5').replace("LESS_THAN', d, .13", "LESS_THAN', d, .25"); src = src.replace("mth(t, 'DIVIDE', p.outputs[i], 62.)", "mth(t, 'DIVIDE', mth(t, 'SUBTRACT', p.outputs[i], (235. if i == 0 else 0.)), 62.)"); ns = dict(vars(J)); exec(src, ns); o = ns['cityground'](); cg = o.data.materials[0]; drop(o)
        S.quads('city', [90, 640], [-6000, -130, 130, 6000], 0., cg); S.quads('cityb', [-6000, 90], [-6000, -130], 0., cg); S.quads('cityc', [-6000, 90], [130, 6000], 0., cg)
        lm, t, b = mat('lawn', rough=.95); t.links.new(ramp(t, noise(t, .05, 6., .55), [(.32, (.055, .15, .022)), (.7, (.13, .25, .045))]), b.inputs['Base Color']); S.quads('lawn', [-6000, -40, 90], [-130, -45, 45, 130], 0., lm, [(-40, 90, -45, 45)])
        pm, t, b = mat('pave', rough=.7); q = pos(t); jt = mth(t, 'MAXIMUM', *[mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'DIVIDE', q[i], 1.5)), .03) for i in (0, 1)]); t.links.new(mixc(t, jt, ramp(t, noise(t, .4, 6.), [(.3, (.52, .46, .37)), (.7, (.66, .59, .48))]), (.33, .30, .25)), b.inputs['Base Color']); S.quads('pave', [-40, 1, 51, 90], [-45, -12.5, 12.5, 45], .0, pm, [(1, 51, -12.5, 12.5)])
        tm, t, b = mat('tiles', rough=.15); q = pos(t); jt = mth(t, 'MAXIMUM', mth(t, 'MAXIMUM', *[mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'DIVIDE', q[i], .5)), .06) for i in (0, 1)]), mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'DIVIDE', q[2], .5)), .06)); ln = mth(t, 'MULTIPLY', mth(t, 'LESS_THAN', mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', mth(t, 'FRACT', mth(t, 'DIVIDE', q[1], 2.5)), .5)), .06), mth(t, 'LESS_THAN', q[2], -2.9)); t.links.new(mixc(t, ln, mixc(t, jt, (.10, .48, .60), (.45, .70, .74)), (.02, .06, .16)), b.inputs['Base Color'])
        v = np.array([(1, -12.5, -3), (51, -12.5, -3), (51, 12.5, -3), (1, 12.5, -3), (1, -12.5, 0), (51, -12.5, 0), (51, 12.5, 0), (1, 12.5, 0)], float); mesh('pit', v, np.array([(0, 1, 2, 3), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), tm); boxes('coping', [(26, y, .06) for y in (-12.8, 12.8)] + [(x, 0, .06) for x in (.7, 51.3)], [(51.2, .6, .12)] * 2 + [(.6, 25, .12)] * 2, M_('cop', (.82, .80, .75), .6)); S.hills()
        sm_, t, b = mat('sand', rough=.95); q = pos(t); n1 = noise(t, .9, 9., .62); wet = nd(t, 'ShaderNodeMapRange'); wet.inputs[1].default_value = 698.; wet.inputs[2].default_value = 707.; t.links.new(mth(t, 'ADD', q[0], mth(t, 'MULTIPLY', noise(t, .06, 4.), 9.)), wet.inputs[0]); dry = ramp(t, n1, [(.3, (.62, .50, .33)), (.7, (.78, .66, .47))]); t.links.new(mixc(t, wet.outputs[0], dry, (.30, .235, .15)), b.inputs['Base Color']); r = mth(t, 'SUBTRACT', .95, mth(t, 'MULTIPLY', wet.outputs[0], .7)); t.links.new(r, b.inputs['Roughness']); bump(t, b, noise(t, .7, 9., .7), .6, .18); S.quads('sand', [640, 660, 680, 700, 712, 730, 760, 900], [-6000, -400, -60, 60, 400, 6000], lambda x: np.where(x < SEA, -.02 * (x - SAND), -1.44 - .10 * (x - SEA)), sm_); boxes('prom', [(632, 0, .0)], [(18, 12000, .24)], pm)
    def hills(S): lf, t, b = mat('land', (.14, .21, .10), .95); S.haze(lf, t, b); S.quads('land', [-400000, 636], [-400000, 400000], -3.4, lf); v, f = J._ico(); hm = M_('hills', (.09, .15, .12), 1.); [mesh('hill', v * [1500, 1500, 420 + 190 * math.sin(a * 5)] + [-300 + 6900 * math.cos(a), 6900 * math.sin(a), -60], f, hm, True) for a in np.arange(1.75, 4.55, .16)]
    def town(S):
        g = S.g; ar = [((.66, .58, .47), (.05, .10, .14), 3.4, 3.9, .7, .58), ((.74, .71, .66), (.07, .11, .14), 2.8, 3.9, .6, .55), ((.20, .30, .36), (.10, .22, .30), 2.2, 4., .9, .86), ((.60, .32, .22), (.05, .10, .14), 3.0, 3.8, .5, .55), ((.80, .77, .70), (.06, .12, .18), 3.6, 3.9, .82, .5)]; fa = [J.facade(f'tf{i}', *a) for i, a in enumerate(ar)]; C = [[] for _ in fa]; Z = [[] for _ in fa]; rc, rz = [], []; S.hb = None
        for i in range(-100, 7):
            for j in range(-60, 61):
                x, y = 235. + 62 * i, 62. * j
                if x < 95 and abs(y) < 170: continue
                if (i, j) == (0, 0) or g.random() < .07 or (j == 0 and i > 3): continue
                r = math.hypot((x - 330) / 900, (abs(y) - 420) / 420); h = g.uniform(12, 30) + 120 * math.exp(-r * r) * g.uniform(.15, 1.3) * (abs(y) > 90)
                if abs(y) < 90: h = min(h, 15. if x > 240 else 24.)
                if x > 560: h = min(h, 34.)
                if x > 240 and -150 < y < 90 or (y < -60 and x > 400 and y > -330): h = min(h, 16.)
                k = int(g.integers(5)); w = g.uniform(32, 44, 2); C[k].append((x, y, h / 2)); Z[k].append((*w, h)); m = int(g.integers(1, 4)); rc += [(x + g.uniform(-9, 9), y + g.uniform(-9, 9), h + 1.2) for _ in range(m)]; rz += [(*g.uniform(3, 8, 2), 2.6) for _ in range(m)]
        [boxes('tb', c, z, m) for c, z, m in zip(C, Z, fa)]; boxes('roofs', rc, rz, M_('rf', (.55, .54, .52), .8)); al = [(np.array(c), np.array(z)) for c, z in zip(C, Z)]; c = np.concatenate([a for a, _ in al]); z = np.concatenate([b for _, b in al]); c2 = c * [1, 1, 2]; boxes('rtop', c2 + [0, 0, .1], z * [1.012, 1.012, 0] + [0, 0, .5], M_('rt', (.46, .45, .43), .9)); S.solid = [boxes('hot0', [(235, 0, 21.6)], [(26, 52, 43.2)], J.facade('hot0f', (.78, .66, .52), (.05, .12, .16), 3.47, 3.6, .62, .60))]
        cs = [M_(f'cc{i}', c, .3, coat=.6) for i, c in enumerate([(.6, .04, .03), (.75, .75, .73), (.03, .10, .35), (.10, .10, .11), (.80, .55, .04)])]
        for k, m in enumerate(cs):
            a, b = [], []
            for _ in range(170):
                if g.random() < .5: x, y, s = 204 + 62 * g.integers(-1, 7), g.uniform(-600, 600), (1.8, 4.4)
                else: x, y, s = g.uniform(100, 620), 31 + 62 * g.integers(-9, 9), (4.4, 1.8)
                o = 3.2 * (1 if g.random() < .5 else -1); x, y = (x + o, y) if s[0] < 2 else (x, y + o); a += [(x, y, .75), (x, y, 1.35)]; b += [(*s, .85), (s[0] * (.55 if s[0] > 2 else .85), s[1] * (.55 if s[1] > 2 else .85), .6)]
            boxes('cars', a, b, m)
    def sea(S):
        m, t, b = mat('sea', rough=.07); b.inputs['IOR'].default_value = 1.33; q = pos(t); L = t.links.new; d = nd(t, 'ShaderNodeMapRange'); d.inputs[1].default_value = 712.; d.inputs[2].default_value = 900.; L(q[0], d.inputs[0]); c = ramp(t, d.outputs[0], [(0., (.16, .52, .50)), (.25, (.03, .30, .36)), (1., (.012, .13, .20))]); S.tn = nd(t, 'ShaderNodeValue'); fo = mth(t, 'ADD', mth(t, 'MULTIPLY', noise(t, .045, 5.), 26.), mth(t, 'MULTIPLY', noise(t, .5, 5.), 5.)); e = mth(t, 'SUBTRACT', mth(t, 'ADD', q[0], fo), mth(t, 'ADD', 731., S.tn.outputs[0])); f1 = mth(t, 'LESS_THAN', mth(t, 'ABSOLUTE', e), 2.0); f2 = mth(t, 'LESS_THAN', mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', e, 15.)), .8); f3 = mth(t, 'LESS_THAN', mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', e, 32.)), .6); fm = mth(t, 'MAXIMUM', mth(t, 'MAXIMUM', f1, f2), f3); L(mixc(t, fm, c, (.86, .90, .90)), b.inputs['Base Color']); S.haze(m, t, b); L(mth(t, 'ADD', .07, mth(t, 'MULTIPLY', fm, .6)), b.inputs['Roughness'])
        n = mth(t, 'ADD', noise(t, .05, 8., .6), mth(t, 'MULTIPLY', noise(t, .5, 6., .6), .12)); bump(t, b, n, .55, 2.2); S.seam = m; big = [(-1, -1)]; S.sea1 = [S.quads('sea', [704, 712, 400000], [-400000, 400000], S0, m)]; c = R('sea').at(FM.ts); lo = (R('sea').X[int(FM.ts * 60)].mean(0)[0]); S.box = (lo - 56., lo + 122., -66., 66.); x0, x1, y0, y1 = S.box; S.sea2 = [S.quads('seah', [704, 712, x0, x1, 400000], [-400000, y0, y1, 400000], S0, m, [(x0, x1, y0, y1)])]; S.Z = None
        w, t, b = mat('wat', rough=.07); b.inputs['IOR'].default_value = 1.33; L = t.links.new; f = attn(t, 'foam', 'Fac'); n_ = noise(t, .9, 9., .68); fo = mth(t, 'MINIMUM', mth(t, 'MAXIMUM', mth(t, 'ADD', mth(t, 'MULTIPLY', f, 1.5), mth(t, 'SUBTRACT', mth(t, 'MULTIPLY', n_, 1.6), 1.2)), 0.), 1.); L(mixc(t, fo, (.012, .13, .20), (.88, .92, .93)), b.inputs['Base Color']); L(mth(t, 'ADD', .07, mth(t, 'MULTIPLY', fo, .6)), b.inputs['Roughness']); n = mth(t, 'ADD', noise(t, .05, 8., .6), mth(t, 'MULTIPLY', noise(t, .5, 6., .6), .12)); bump(t, b, n, .55, 2.2)
        p, t, b = mat('pwat', rough=.05); b.inputs['IOR'].default_value = 1.33; L = t.links.new; f = attn(t, 'foam', 'Fac'); n_ = noise(t, 2.6, 8., .66); fo = mth(t, 'MINIMUM', mth(t, 'MAXIMUM', mth(t, 'ADD', mth(t, 'MULTIPLY', f, 1.5), mth(t, 'SUBTRACT', mth(t, 'MULTIPLY', n_, 1.6), 1.2)), 0.), 1.); L(mixc(t, fo, (.05, .46, .58), (.90, .95, .96)), b.inputs['Base Color']); L(mth(t, 'ADD', .05, mth(t, 'MULTIPLY', fo, .5)), b.inputs['Roughness']); L(mth(t, 'MULTIPLY', mth(t, 'SUBTRACT', 1., fo), .55), b.inputs['Transmission Weight']); bump(t, b, noise(t, .9, 6., .6), .25, .18); S.wm = dict(sea=w, pool=p); S.dm = mat('drops', (.90, .95, .97), .5)[0]; S.still = S.quads('pw', np.linspace(1, 51, 5), [-12.5, 12.5], -.3, p)
    def haze(S, m, t, b):      # far water fades into the sky
        o = [x for x in t.nodes if x.type == 'OUTPUT_MATERIAL'][0]; cd = nd(t, 'ShaderNodeCameraData'); f = mth(t, 'SUBTRACT', 1., mth(t, 'EXPONENT', mth(t, 'DIVIDE', cd.outputs['View Distance'], -16000.))); em = nd(t, 'ShaderNodeEmission'); em.inputs[0].default_value = (.60, .67, .73, 1); em.inputs[1].default_value = float(os.environ.get('HZ', 1.9)); mx = nd(t, 'ShaderNodeMixShader'); t.links.new(f, mx.inputs[0]); t.links.new(b.outputs[0], mx.inputs[1]); t.links.new(em.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], o.inputs[0])
    def park(S):
        g = S.g; [J.tree((x, y, 0), g.uniform(8, 13), g) for x, y in [(g.uniform(-560, 80), s * g.uniform(62, 128)) for s in (-1, 1) for _ in range(75)] if not (x > -45 and abs(y) < 60)]; um = [M_('um0', (.92, .20, .08), .6), M_('um1', (.95, .72, .05), .6), M_('um2', (.95, .95, .92), .6)]; wd = M_('wood', (.62, .45, .28), .6); tw = M_('towl', (.93, .92, .88), .9)
        for i, x in enumerate(np.arange(-2, 60, 5.2)):
            for s in (-1, 1): y = s * 19.5; a = (x + g.uniform(-.5, .5), y); lathe('um', [(0, 2.75), (1.0, 2.5), (1.75, 2.05)], um[(i + (s > 0)) % 3], 10, (*a, 0)); tubes('up', [(*a, 0)], [(*a, 2.7)], .04, tw); boxes('lo', [(a[0] + q, y, .32) for q in (-1.1, 1.1)], [(.75, 1.9, .10)] * 2, tw); boxes('lb', [(a[0] + q, y + s * .75, .58) for q in (-1.1, 1.1)], [(.72, .12, .6)] * 2, wd)
        for i in range(170): x, y = g.uniform(648, 684), g.choice([-1, 1]) * g.uniform(34, 900); lathe('bu', [(0, 2.45), (.95, 2.2), (1.6, 1.8)], um[int(g.integers(3))], 10, (x, y, -.02 * (x - 640))); tubes('bp', [(x, y, -1)], [(x, y, 2.2)], .04, tw); boxes('bt', [(x + 1.6, y, -.02 * (x - 638) + .05)], [(1.9, .9, .04)], um[int(g.integers(3))])
    def pal(S):      # palms along the promenade and round the pool
        g = S.g; tk = M_('ptr', (.30, .21, .13), .9); lf = M_('plf', (.06, .20, .035), .7); P = [(622, y) for y in np.arange(-1400, 1401, 21.) if abs(y) > 24] + [(x, s * 30.) for x in np.arange(-30, 85, 12.) for s in (1,)]; A, B, r, V, F = [], [], [], [], []
        for x, y in P:
            h = g.uniform(7.5, 11); lx, ly = g.normal(0, .5, 2); c = np.array([x + lx, y + ly, h]); q = [np.array([x + lx * u ** 2, y + ly * u ** 2, h * u]) for u in np.linspace(0, 1, 5)]; A += q[:-1]; B += q[1:]; r += [.24, .20, .17, .15]
            for a in np.arange(0, 6.28, .48) + g.uniform(0, 1):
                d = np.array([math.cos(a), math.sin(a), 0]); n = np.array([-d[1], d[0], 0]); L_ = g.uniform(2.8, 3.7); up = g.uniform(.3, .9); o = sum(len(v) for v in V); u = np.linspace(0, 1, 6); m_ = c + np.outer(u * L_, d) + np.outer(up * u * 1.6 - 2.6 * u ** 2, [0, 0, 1]); w = .42 * np.sin(np.pi * np.clip(u * .93 + .07, 0, 1)) ** .7; V.append(np.concatenate([m_ - n * w[:, None] - [0, 0, .12], m_, m_ + n * w[:, None] - [0, 0, .12]])); i = np.arange(5) + o; F += [np.stack([i + k, i + k + 1, i + k + 7, i + k + 6], 1) for k in (0, 6)]
        tubes('ptrunk', A, B, np.array(r), tk); mesh('pleaf', np.concatenate(V), np.concatenate(F), lf, True)
    def water(S, k, t):
        [drop(o) for o in S.o]; S.o = []; n = dict(pool=116, sea=110)[k]; f = (t - FM.TW[k]) * FPS; f = int(round(min(max(f, 0), n - 1))); Z = np.load(f'out/wh/w_{k}/{f:04d}.npz'); P = Z['P'].astype(float); T = Z['F']; v = Z['v']; D, Dv = Z['D'], Z['Dv']; g = np.random.default_rng(4)
        if k == 'sea': dz = S0 + .6; x0, x1, y0, y1 = S.box; e = np.minimum(np.minimum(P[:, 0] - x0, x1 - P[:, 0]), np.minimum(P[:, 1] - y0, y1 - P[:, 1])); q = FM.smv(e / 18.); lev = np.median(P[(e < 8) & (P[:, 2] > -3), 2]) if f < 3 else getattr(S, 'lev', -.5); S.lev = lev; up = P[:, 2] > -9; P[:, 2] = np.where(up, S0 + (P[:, 2] - lev) * q, P[:, 2]); ok = (e[T] > -.1).all(1); T = T[ok]; D = D + [0, 0, S0 - lev]
        o = mesh('water', P, T, S.wm[k], True); attr(o, 'velocity', v, 'FLOAT_VECTOR'); attr(o, 'foam', Z['foam']); S.o.append(o); m, h = dict(sea=(48, 1.), pool=(5, .4))[k]
        if k == 'pool' and len(D): q = (D[:, 2] > .45) | ((D[:, 0] > 1) & (D[:, 0] < 51) & (abs(D[:, 1]) < 12.5)); q &= (np.linalg.norm(Dv, axis=1) > 3.4) | (np.linalg.norm(D[:, :2] - R(k).at(t)[:2], axis=1) < 15); D, Dv = D[q], Dv[q]      # crumbs of solver noise along the walls are not splashes
        if k == 'sea' and len(D): q = FM.seadrops(D, Dv, t); D, Dv = D[q], Dv[q]
        if k == 'sea':      # torn water: the coarse lumps shed fine spray all over their surface
            i = np.flatnonzero((P[:, 2] > S0 + 1.6) & (Z['foam'] > .25) & (abs(P[:, 1]) < 40)); i = i[np.argsort(i * 7919 % 100003)][:60000]
            if len(i): c = 30; Q = np.repeat(P[i], c, 0); u = g.normal(0, 1, Q.shape); Q = Q + u * (.35 + .9 * g.random((len(Q), 1)) ** 2) * 1.3; S.o.append(points('mistd', Q, .045 * np.exp(.5 * np.minimum(g.normal(0, 1, len(Q)), 1.6)), S.dm, np.repeat(v[i], c, 0)))
        if len(D): Q = np.repeat(D, m, 0) + g.normal(0, h * 1.3, (len(D) * m, 3)); r = h * (.036 if k == 'sea' else .075) * np.exp(.55 * np.minimum(g.normal(0, 1, len(Q)), 1.6 if k == 'sea' else 9.)); S.o.append(points('spray', Q, r, S.dm, np.repeat(Dv, m, 0)))
    def spray(S, t):      # sand thrown up while the whale skids: each grain flies on a plain ballistic path from where the belly touched
        q = R('beach'); k0 = int(q.when(628.) * 60); A, V = [], []
        for a in range(max(k0, int(t * 60) - 130), int(t * 60)):
            X = q.X[a, :q.n].astype(float); v = (q.X[a + 1, :q.n] - q.X[a, :q.n]).mean(0) * 60; i = np.flatnonzero((X[:, 2] < .55) & (X[:, 0] > 640)); sp = np.hypot(v[0], v[1])
            if not len(i) or sp < 2: continue
            g = np.random.default_rng(a); m = int(min(500, 16 * max(0, sp - 3))); j = g.choice(i, m); d = t - a / 60.; side = np.sign(X[j, 1] - X[:, 1].mean() + g.normal(0, .5, m)); u = np.stack([v[0] * g.uniform(.1, .65, m), side * sp * np.abs(g.normal(0, .16, m)) + v[1] * .4, sp * np.abs(g.normal(.06, .13, m))], 1); p = X[j] + [0, 0, .1] + g.normal(0, .3, (m, 3)) * [1, 1, .2] + u * d - np.array([0, 0, 4.905]) * d * d; ok = p[:, 2] > -.02 * (p[:, 0] - 640) - .04; A.append(p[ok]); V.append(u[ok] - np.array([0, 0, 9.81]) * d)
        if A and sum(map(len, A)): P = np.concatenate(A); S.o.append(points('sandsp', P, .045 * np.exp(.5 * np.random.default_rng(1).normal(0, 1, len(P))), M_('sandg', (.60, .48, .31), .95), np.concatenate(V)))
    def put(S, i, t):
        n, sl, k, d, t0, r, c, w = SHOTS[i]
        if sl == 'small': S.small = S.small or Small(); S.small.put(t, r)
        elif S.small and S.small.h.o: drop(S.small.h.o); S.small.h.o = None
        for q, L in S.sl.items(): [setattr(o, 'hide_render', q != sl) for o in L]
        if sl != 'small' and sl not in S.sl: S.sl[sl] = bigslide(sl)
        hot = sl == 'ramp'; [setattr(o, 'hide_render', hot) for o in S.solid]
        if hot: S.hot = S.hot or Hotel(); S.hot.put(t, r)
        elif S.hot and S.hot.h.o: drop(S.hot.h.o); S.hot.h.o = None
        if w: S.water(k, t)
        else: [drop(o) for o in S.o]; S.o = []; k == 'beach' and S.spray(t)
        sp = k == 'sea' and w; [setattr(o, 'hide_render', bool(sp)) for o in S.sea1]; [setattr(o, 'hide_render', not sp) for o in S.sea2]; S.still.hide_render = k == 'pool'; S.tn.outputs[0].default_value = 3.5 * math.sin(t * .9); S.guard.hide_render = n != 'beach3'; S.w.put(k, t, r)
if __name__ == '__main__':
    A = sys.argv; pct = int(A[2]) if len(A) > 2 else 60; spp = int(A[3]) if len(A) > 3 else 8; out = os.environ.get('OUT', 'out/wh/f') + '/'; os.makedirs(out, exist_ok=True); fr = range(N) if A[1] == 'all' else [int(x) for x in A[1].split(',')]; S = None; fr = sorted(fr, key=lambda f: ('small', 'pool', 'ramp', 'beach', 'sea').index(SHOTS[FR[f][0]][1]))
    for f in fr:
        fn = f'{out}{f:04d}.jpg'
        if os.path.exists(fn): continue
        try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        if S is None:
            t0 = time.time(); bpy.ops.wm.read_factory_settings(use_empty=True); J.MATS.clear(); sc, co = setup(pct, spp, bounces=5, blur=.5); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.cycles.denoising_quality = 'FAST'; sc.cycles.transparent_max_bounces = 6; S = Place(); print('built', round(time.time() - t0, 1), flush=True)
        t0 = time.time(); i, s, t = FR[f]; [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; S.put(i, t)
        for q, kf in ((-.5, 2), (.5, 4)): aim(co, FM.cam(f, q), kf)
        for ob in bpy.data.objects:
            if ob.animation_data and ob.animation_data.action: [setattr(kp, 'interpolation', 'LINEAR') for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for kp in fc.keyframe_points]
        co.data.clip_start = .2; co.data.clip_end = 600000; sc.frame_set(3); x = fn + '.tmp.jpg'; r.filepath = x; bpy.ops.render.render(write_still=True); os.replace(x, fn); os.remove(fn + '.lock'); print(f, SHOTS[i][0], round(time.time() - t0, 1), flush=True)
