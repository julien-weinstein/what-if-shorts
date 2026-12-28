# Draw #197, the roller coaster.   python rview.py DIR(of coaster_sim.py) HILL OUT f0,f1.. PCT SPP eye:tgt:fov ..      1080 x 1920; also used by rfilm.py
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy, build as B, cview as CV, coaster_sim as C; from bkit import *; from bview import solid2, flat, trees, haze; from cview import start
V = lambda *a: np.array(a, float)
def paint(name, c, rough=.28, coat=.5, metal=0.):      # coaster paint, a little dirty
    m, t, b = mat(name, c, rough, metal, coat=coat); n = noise(t, 1.3, 9., .7); c = np.array(c); t.links.new(ramp(t, n, [(.25, tuple(c * .72)), (.6, tuple(c))]), b.inputs['Base Color']); return m
def pal():
    P = CV.palette(); P.update(body=paint('trainm', (.80, .36, .01), .18, 1.), soft=solid2('seatm', (.02, .02, .025), .1), steel=paint('framem', (.05, .05, .06), .4, 0., .6)); return P
RED = lambda: paint('railred', (.62, .018, .016)); WHT = lambda: paint('colwhite', (.72, .74, .76), .35, .2)
def ring(n): a = np.arange(n) * 2 * np.pi / n; return np.cos(a), np.sin(a)
def sweep(name, P, r, m, n=10, up=None, off=(0, 0)):      # a round tube along a line of points; off = (sideways, up) from it
    P = np.asarray(P, float); T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); b = np.array([0, 1., 0]) - T * T[:, 1:2]; b /= np.linalg.norm(b, axis=1, keepdims=True); u = np.cross(T, b) ; c, s = ring(n); Q = P + b * off[0] + u * off[1]; v = (Q[:, None] + b[:, None] * c[None, :, None] * r + u[:, None] * s[None, :, None] * r).reshape(-1, 3); i = np.arange((len(P) - 1) * n).reshape(-1, n); j = np.roll(i, -1, 1); return mesh(name, v, np.stack([i, j, j + n, i + n], -1).reshape(-1, 4), m, True)
def legs(name, A, D, r, m, n=8):      # straight tubes from A to D
    A, D = np.asarray(A, float), np.asarray(D, float); d = D - A; d /= np.linalg.norm(d, axis=1, keepdims=True); b = np.cross(d, np.where(np.abs(d[:, 1:2]) < .9, (0, 1., 0), (1., 0, 0))); b /= np.linalg.norm(b, axis=1, keepdims=True); u = np.cross(d, b); c, s = ring(n); r = np.broadcast_to(np.asarray(r, float), len(A))[:, None, None]; o = b[:, None] * c[None, :, None] * r + u[:, None] * s[None, :, None] * r; v = np.stack([A[:, None] + o, D[:, None] + o], 1).reshape(-1, 3); k = np.arange(len(A))[:, None] * 2 * n; j = np.arange(n); f = np.stack([j, (j + 1) % n, (j + 1) % n + n, j + n], -1); return mesh(name, v, (k[:, :, None] + f[None]).reshape(-1, 4), m, True)
class Tubes(CV.Parts):      # parts of the simulation drawn as round steel: (part, radius, half length, curvature in the part's own directions)
    def __init__(S, G, L, m, name, n=12, k=5):
        c, s = ring(n); Vv, own, F = [], [], []; o = 0; i = np.arange((k - 1) * n).reshape(-1, n); j = np.roll(i, -1, 1); q = np.stack([i, j, j + n, i + n], -1).reshape(-1, 4)
        for p, r, h, cu, x in L: a = np.linspace(-h, h, k); e = .5 * (a * a - h * h); P = np.c_[a, e * cu[1], e * cu[2]] + x; Vv.append((P[:, None] + np.stack([0 * c, c * r, s * r], -1)[None]).reshape(-1, 3)); own.append(np.full(k * n, p)); F.append(q + o); o += k * n
        S.V = np.concatenate(Vv).astype('f4'); S.own = np.concatenate(own); S.o = mesh(name, S.V, np.concatenate(F), m, True); S.set(G['X'], B.m2q(G['R']))
def shopset():
    sky(40, 235, .085); flat('lawn', solid2('lawnm', (.055, .105, .018), 2.5), -40000, -40000, 40000, 40000, -.02); flat('plaza', paving(), -30, -16, 60, 13, .0); r = np.random.default_rng(8); c = [(.60, .03, .03), (.03, .20, .50), (.75, .40, .02), (.05, .35, .15), (.40, .05, .35)]; [tent(x, y, q, q * 1.15, c[i % 5], i) for i, (x, y, q) in enumerate([(-24, 26, 7), (-4, 27, 5), (18, 25, 7), (38, 28, 8), (34, -28, 7), (62, 22, 6), (66, -10, 7)])]; wheel(52, 62, 24, paint('fwm', (.70, .72, .75), .35)); trees([(x + r.uniform(-4, 4), y + r.uniform(-4, 4), r.uniform(7, 13)) for x in range(-90, 190, 15) for y in (44, 58, 80)] + [(x, y + r.uniform(-3, 3), r.uniform(7, 12)) for x in (90, 104) for y in range(-60, 45, 13)], r); haze(2600.)
def hill(H, xf=-70., rp=None):      # the first hill, from the flat track back to the lift: pulls out of an 80 degree drop
    a = math.radians(80); R = rp or min(.42 * H, 260.); z0 = C.Z0; t = np.linspace(0, a, 60); P = [np.c_[xf - R * np.sin(t), z0 + R * (1 - np.cos(t))]]; z1 = P[0][-1, 1]; Rc = min(.10 * H + 4, 30.); zc = z0 + H - Rc * (1 - math.cos(a)); L = max(0, zc - z1); x1 = P[0][-1, 0] - L / math.tan(a); P.append(np.c_[np.linspace(P[0][-1, 0], x1, 80)[1:], np.linspace(z1, zc, 80)[1:]]); t = np.linspace(a, -math.radians(38), 50)[1:]; P.append(np.c_[x1 - Rc * (math.sin(a) - np.sin(t)), zc + Rc * (np.cos(t) - math.cos(a))]); x2, z2 = P[-1][-1]; n = 60; P.append(np.c_[np.linspace(x2, x2 - (z2 - z0) / math.tan(math.radians(38)), n)[1:], np.linspace(z2, z0, n)[1:]]); Q = np.concatenate(P); return np.c_[Q[:, 0], np.full(len(Q), -C.SH / 2), Q[:, 1]]
def resample(P, d): s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; q = np.linspace(0, s[-1], max(2, int(s[-1] / d))); return np.stack([np.interp(q, s, P[:, i]) for i in range(3)], 1)
def track(P, name, red, wht, big=1., step=2.):      # still track: spine, two rails, ties
    P = resample(P, step); sweep(name + 's', P, .25 * big, red, 12, off=(0, -.55 * big)); [sweep(f'{name}r{s}', P, .06 * big, red, 8, off=(s * .55 * big, 0)) for s in (-1, 1)]; T = np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); u = np.cross(T, (0, 1., 0)) ; y = np.array([0, .55 * big, 0]); u = -u; k = slice(None, None, 1); c = P + u * .5 * big; [legs(f'{name}t{s}', c[k], (P + y * s)[k], .045 * big, red, 6) for s in (-1, 1)]; return P
def supports(P, name, wht, every=14., r=None):      # lattice towers under the high track
    P = resample(P, every); A, D, W = [], [], []
    for p in P:
        z = p[2] - .9
        if z < 1: continue
        w = 1.2 + z * .075; q = max(1, int(z / 11)); rr = r or min(.9, .16 + z * .0011)
        for s in (-1, 1): A.append((p[0], p[1] + s * w, 0)); D.append((p[0], p[1] + s * .25, z)); W.append(rr)
        for i in range(q): h0, h1 = z * i / q, z * (i + 1) / q; a, b = w + (.25 - w) * i / q, w + (.25 - w) * (i + 1) / q; A += [(p[0], p[1] - a, h0), (p[0], p[1] + a, h0)]; D += [(p[0], p[1] + b, h1), (p[0], p[1] - b, h1)]; W += [rr * .45] * 2
    legs(name, A, D, W, wht)
def paving():      # large stone slabs in two tones
    m, t, b = mat('paving', (.4, .35, .28), .8, spec=.25); g = nd(t, 'ShaderNodeNewGeometry'); k = nd(t, 'ShaderNodeTexBrick'); k.inputs['Scale'].default_value = .55; k.inputs['Mortar Size'].default_value = .012; k.inputs['Color1'].default_value = (.40, .34, .27, 1); k.inputs['Color2'].default_value = (.27, .22, .175, 1); k.inputs['Mortar'].default_value = (.12, .11, .10, 1); t.links.new(g.outputs['Position'], k.inputs['Vector']); mx = nd(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1.; t.links.new(k.outputs[0], mx.inputs[6]); t.links.new(ramp(t, noise(t, .9, 10., .7), [(.3, (.62, .62, .62)), (.7, (1, 1, 1))]), mx.inputs[7]); t.links.new(mx.outputs[2], b.inputs['Base Color']); return m
def tent(x, y, r, h, c, i): n = 16; a = np.arange(n) * 2 * np.pi / n; k = np.arange(n); q = np.roll(k, -1); W = np.c_[r * np.cos(a), r * np.sin(a)]; v = np.r_[np.c_[W, 0 * a], np.c_[W, 0 * a + h * .5], np.c_[W * .5, 0 * a + h * .74], [[0, 0, h * 1.15]]] + [x, y, 0]; F = np.concatenate([np.stack([k, q, q + n, k + n], -1), np.stack([k + n, q + n, q + 2 * n, k + 2 * n], -1), np.stack([k + 2 * n, q + 2 * n, 0 * k + 3 * n, 0 * k + 3 * n], -1)]); f = [tuple(dict.fromkeys(t)) for t in F.tolist()]; s = np.tile(k % 2, 3); me = bpy.data.meshes.new(f'tent{i}'); me.from_pydata(v.tolist(), [], f); me.materials.append(paint(f'tc{i}', c, .7, 0.)); me.materials.append(paint(f'tw{i}', (.75, .73, .68), .7, 0.)); me.polygons.foreach_set('material_index', s.astype('i4')); return link(bpy.data.objects.new(f'tent{i}', me))
def wheel(x, y, R, wht):      # Ferris wheel
    a = np.arange(24) * 2 * np.pi / 24; z = R + 5; p = lambda r, d: np.c_[x + r * np.cos(a), np.full(24, y + d), z + r * np.sin(a)]; A, D = [], []
    for d in (-1.6, 1.6): A += [p(R, d), np.tile([x, y + d, z], (24, 1)), p(R * .8, d)]; D += [np.roll(p(R, d), -1, 0), p(R, d), np.roll(p(R * .8, d), -1, 0)]
    A.append(np.array([[x + s * R * .5, y + d * 5, 0] for s in (-1, 1) for d in (-1, 1)])); D.append(np.array([[x, y + d * 2, z] for s in (-1, 1) for d in (-1, 1)])); legs('fw', np.concatenate(A), np.concatenate(D), .16, wht); c = [(.62, .03, .03), (.02, .22, .55), (.80, .45, .02), (.03, .38, .12)]; [boxes(f'gon{j}', p(R, 0)[j::4] - [0, 0, 1.2], [(2., 2.4, 2.1)] * 6, paint(f'gc{j}', c[j])) for j in range(4)]
def park(near=True):
    sky(40, 205, .085); flat('lawn', solid2('lawnm', (.055, .105, .018), 2.5), -40000, -40000, 40000, 40000, -.02); flat('plaza', paving(), -260, -34, 160, -7.5, .0); flat('plaza2', solid2('plaza3', (.40, .35, .28), 1.2), -260, 30, 160, 44, .0); r = np.random.default_rng(8); c = [(.60, .03, .03), (.03, .20, .50), (.75, .40, .02), (.05, .35, .15), (.40, .05, .35)]
    [tent(x, y, q, q * 1.15, c[i % 5], i) for i, (x, y, q) in enumerate([(-52, 52, 7), (-30, 55, 5), (-8, 54, 8), (16, 56, 6), (38, 53, 7), (62, 55, 5), (84, 52, 8), (-76, 54, 6), (-98, 52, 8)])]; wheel(52, 92, 24, paint('fwm', (.70, .72, .75), .35))
    trees([(x + r.uniform(-4, 4), y + r.uniform(-4, 4), r.uniform(7, 13)) for x in range(-250, 190, 17) for y in (72, 90, 118)] + [(x + r.uniform(-3, 3), 24 + r.uniform(-2, 2), r.uniform(5, 8)) for x in (-60, -34, 46, 74, 100)] + [(x + r.uniform(-4, 4), -48 + r.uniform(-6, 3), r.uniform(7, 12)) for x in range(-150, 120, 15)], r)
    P = np.array([(x, 21., 0.) for x in np.arange(-120, 120, 3.)]); legs('fp', P, P + [0, 0, 1.2], .035, paint('fcol', (.05, .20, .10), .5)); [legs(f'fr{h}', [(-120, 21, h)], [(120, 21, h)], .03, paint(f'fc{h}', (.05, .20, .10), .5)) for h in (.5, 1.15)]
    haze(2600.)
class Ride:
    def __init__(S, d, H=None, decor=True):
        S.d = d; G = S.G = dict(np.load(d + '/geo.npz')); S.shop = int(G.get('shop', 0)); C.shop(S.shop); S.nT = int(G.get('nT', len(G['X']))); nt = S.nt = int(G['nt']); P, T, N = C.path(); m = (len(P) - 1) // 10; M = pal(); red, wht = RED(), WHT(); R = G['R']; X = G['X']; po, py = G['po'], G['poly']; hl = [np.ptp(py[po[i]:po[i + 1]], 0)[0] / 2 for i in range(nt)]; sp = np.arange(m) * 4; t = R[sp, :, 0]; ln = np.array([hl[i] * 2 for i in sp]); dT = np.zeros_like(t); dT[1:-1] = (t[2:] - t[:-2]) / (ln[1:-1] + .5 * ln[2:] + .5 * ln[:-2])[:, None]; cu = np.einsum('nji,nj->ni', R[sp], dT)
        L = []; [L.extend([(i * 4, .24, ln[i] / 2 * 1.004, cu[i], (0, 0, 0)), (i * 4 + 1, .06, ln[i] / 2, cu[i], (0, 0, 0)), (i * 4 + 2, .06, ln[i] / 2, cu[i], (0, 0, 0))]) for i in range(m)]; S.T = Tubes(G, L, red, 'rails'); z = (0, 0, 0); S.C = Tubes(G, [(i, .17, hl[i], z, z) for i in range(m * 4, nt)], wht, 'cols', 12, 2)
        S.P = CV.Parts(G, dict(M, steel=red), name='ties', keep=(np.arange(len(X)) < m * 4) & (np.arange(len(X)) % 4 == 3)); S.B = CV.Parts(G, M, name='train', keep=(np.arange(len(X)) >= nt) & (np.arange(len(X)) < S.nT)); K, tr, wh, *_ = C.scene(float(G['x0'])); L = []
        for b, p in wh: a = R[b].T @ (np.array(p) + [0, 0, .05] - X[b]); L.append((b, a))
        S.wb = np.array([b for b, a in L]); S.W = S.discs(L); S.parts = [S.T, S.C, S.P, S.B, S.W]; S.sp = []; S.spk = mat('sparkm', (1, .34, .06), .5, emit=16.)[0]; S.grit = mat('gritm', (.10, .075, .05), .9)[0]
        decor and (shopset() if S.shop else park()); e = P[-1]
        if S.shop: S.store(G, M); track(np.array([[-130., 0, C.Z0], [-76., 0, C.Z0]]), 'hl', red, wht)
        else: S.rest(H, red, wht, e)
        S.nf = int(G['nf']) if 'nf' in G else len([f for f in os.listdir(d) if f[0].isdigit()]); S.slow = float(G['slow'])
        if 'nf' in G: z = np.load(d + '/sparks.npz'); S.sparks = [(int(f), z['p'][34 * i:34 * i + 34], z['v'][34 * i:34 * i + 34], z['l'][34 * i:34 * i + 34]) for i, f in enumerate(z['f'])]
        else: S.track_sparks()
    def rest(S, H, red, wht, e):
        track(np.array([[-70., -C.SH / 2, C.Z0], [-70.01 - (60 if H is None else 0), -C.SH / 2, C.Z0]]) if H is None else hill(H)[:, :], 'hl', red, wht, step=2. if (H or 0) < 700 else 6.); H and supports(hill(H), 'hs', wht, max(9., H / 26.)); x = np.array([[e[0], C.SH / 2, C.Z0], [e[0] + 90, C.SH / 2, C.Z0]]); track(x, 'ex', red, wht); legs('exl', [(q, C.SH / 2, 0) for q in np.arange(e[0] + 4, e[0] + 88, 10)], [(q, C.SH / 2, C.Z0 - .6) for q in np.arange(e[0] + 4, e[0] + 88, 10)], .17, wht)
    def store(S, G, M):      # the gift shop: painted timber, toys in every colour, its sign
        n = np.array(B.NAMES)[G['mat']]; i = np.arange(len(n)); T = CV.palette((.10, .42, .50), (.45, .05, .05)); toy = mat('toy', (.5, .5, .5), .45)[0]; b = toy.node_tree.nodes['Principled BSDF']; a = nd(toy.node_tree, 'ShaderNodeAttribute', attribute_name='pid'); cr = ramp(toy.node_tree, a.outputs['Fac'], [(0, (.75, .03, .05)), (.17, (.85, .40, .01)), (.34, (.80, .68, .04)), (.5, (.06, .45, .10)), (.67, (.03, .20, .65)), (.84, (.75, .12, .40))]); toy.node_tree.links.new(cr, b.inputs['Base Color']); cr.node.color_ramp.interpolation = 'CONSTANT'; T['light'] = toy; S.parts.append(CV.Parts(G, T, name='shop', keep=i >= S.nT))
        c = bpy.data.curves.new('sg', 'FONT'); c.body = 'GIFT SHOP'; c.size = .56; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.extrude = .012; f = os.path.join(H_, '../assets/fonts'); o = link(bpy.data.objects.new('sg', c)); bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); me.materials.clear(); me.materials.append(paint('sgm', (.60, .02, .03))); W = object.__new__(CV.Parts); v = np.array([x.co for x in me.vertices], 'f4'); W.V = v + np.array([0, 0, .04], 'f4'); k = int(G['sign']); W.own = np.full(len(v), k); W.o = link(bpy.data.objects.new('sgn', me)); S.parts.append(W)
    def discs(S, L, r=.13, w=.05, n=18):      # wheels
        c, s = ring(n); Vv, own, F = [], [], []; o = 0; k = np.arange(n); q = np.roll(k, -1)
        for b, a in L: v = np.r_[np.c_[c * r, np.full(n, -w), s * r], np.c_[c * r, np.full(n, w), s * r]] + a; Vv.append(v); own.append(np.full(2 * n, b)); F += [tuple(k[::-1] + o), tuple(k + n + o)] + [tuple(x) for x in np.stack([k, q, q + n, k + n], -1) + o]; o += 2 * n
        W = object.__new__(CV.Parts); W.V = np.concatenate(Vv).astype('f4'); W.own = np.concatenate(own); me = bpy.data.meshes.new('wh'); me.from_pydata(W.V.tolist(), [], F); me.materials.append(mat('tyre', (.02, .02, .02), .4)[0]); W.o = link(bpy.data.objects.new('wh', me)); return W
    def load(S, f): z = np.load(f'{S.d}/{min(max(0, f), S.nf - 1):04d}.npz'); return z
    def track_sparks(S):      # where steel snaps: sparks thrown out, falling and slowed by the air (worked-out paths)
        r = np.random.default_rng(2); G = S.G; mats = G['mat']; st = B.NAMES.index('steel'); k = (mats[G['ja']] == st) & (mats[G['jb']] == st); on0 = None; S.sparks = []
        for f in range(S.nf):
            z = S.load(f); on = np.unpackbits(z['on'])[:len(G['ja'])].astype(bool)
            if on0 is not None:
                for j in np.nonzero(on0 & ~on & k)[0]: a, b = G['ja'][j], G['jb'][j]; n = 34; p = .5 * (z['x'][a] + z['x'][b]); u = .5 * (z['v'][a] + z['v'][b]); sp = 4 + .22 * np.linalg.norm(z['v'][a] - z['v'][b]) + .1 * np.linalg.norm(u); S.sparks.append((f, np.tile(p, (n, 1)) + r.normal(0, .15, (n, 3)), u * .7 + r.normal(0, sp, (n, 3)), r.uniform(.15, .8, n)))
            on0 = on
    def frame(S, f):
        z, y = S.load(f), S.load(f + 1); [p.set(z['x'], z['q'], y['x'], y['q']) for p in S.parts]; [drop(o) for o in S.sp]; S.sp = []; Pp, Vv = [], []; k = 2.2
        for f0, p, v, life in S.sparks:
            t = (f - f0) / 30 / S.slow
            if t < 0 or t > .8: continue
            a = life > t; e = math.exp(-k * t); q = p + v * (1 - e) / k; q[:, 2] -= 9.81 * (t / k - (1 - e) / k ** 2); w = v * e; w[:, 2] -= 9.81 * (1 - e) / k; a &= q[:, 2] > .02; Pp.append(q[a]); Vv.append(w[a] / S.slow)
        if Pp and sum(map(len, Pp)): p = np.concatenate(Pp); S.sp.append(points('sparks', p, np.full(len(p), .022), S.spk, np.concatenate(Vv)))
    def onpath(S, P, s):      # the train standing still on a line of points, front car s metres along it (for the hill, the big loop and space, where nothing breaks)
        if not hasattr(S, 'rx'): z = S.load(0); S.rx, S.rq = z['x'].astype('f8'), z['q']; S.car = np.clip(np.round((float(S.G['x0']) - S.rx[:, 0] + .15) / 3.), 0, 4).astype(int)
        if getattr(S, 'pp', None) is not P: S.pp = P; S.ps = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        at = lambda q: np.array([np.interp(q, S.ps, P[:, i]) for i in range(3)]); out = []
        for q0 in s:
            x, q = S.rx.copy(), S.rq.copy()
            for c in range(5): p = at(q0 - 3 * c); t = at(q0 - 3 * c + 1) - at(q0 - 3 * c - 1); t /= np.linalg.norm(t); b = S.side(p, t); n = np.cross(t, b); R = np.stack([t, b, n], 1); k = (np.arange(len(x)) >= S.nt) & (np.arange(len(x)) < S.nT) & (S.car == c); x[k] = p + (S.rx[k] - [float(S.G['x0']) - 3 * c, -C.SH / 2, C.Z0]) @ R.T; rq = B.m2q(R[None])[0]; u, w = rq[:3], rq[3]; a, d = q[k, :3], q[k, 3:]; q[k] = np.c_[w * a + d * u + np.cross(u, a), w * d[:, 0] - a @ u]
            out += [x, q]
        [w.set(*out) for w in (S.B, S.W)]; p = at(s[0]); t = at(s[0] + 1) - at(s[0] - 1); t /= np.linalg.norm(t); b = S.side(p, t); return p, t, np.cross(t, b)
    def side(S, p, t): b = np.array([0, 1., 0]) - t * t[1]; return b / np.linalg.norm(b)
    def centre(S, f): return S.load(f)['x'][S.nt:].mean(0)
if __name__ == '__main__':
    d, H, out, fr, pct, spp = sys.argv[1:7]; os.makedirs(out, exist_ok=True); t0 = time.time(); sc, co = start(pct, spp); R = Ride(d, float(H) or None); print('built', round(time.time() - t0, 1), flush=True); v = lambda s: tuple(float(a) for a in s.split('/')); cam = [(v(a), v(b), float(c)) for a, b, c in [s.split(':') for s in sys.argv[7:]]]
    for f in [int(x) for x in fr.split(',')]:
        R.frame(f)
        for j, (e, g, fov) in enumerate(cam): t0 = time.time(); aim(co, dict(eye=e, tgt=g, fov=fov), 1); sc.frame_set(1); sc.render.filepath = f'{out}/{f:04d}_{j}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', f, j, round(time.time() - t0, 1), flush=True)
