# Sets for the growing microwave.   blender python microwave.py all|f0,f1 [pct] [spp]  -> out/mw/f/NNNN.jpg
import sys, os, math, time; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'long/any-height', 'long/no-friction']; import numpy as np, bpy
from softkit import *; import softkit as K, jsets as J; from jsets2 import tube; import microwave_film as FM; from microwave_film import sm, lerp, FPS
from popcorn import lobes
FAR = np.array([0, 0, -9000.])
def qR(q): w, x, y, z = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(*np.shape(w), 3, 3)
def at(P, dt, t): s = min(max(t / dt, 0), len(P) - 1.001); i = int(s); return P[i] * (1 - (s - i)) + P[i + 1] * (s - i)
def glass(name, a=.16, tint=(.55, .62, .66)):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; o = t.nodes['Material Output']; tr = nd(t, 'ShaderNodeBsdfTransparent', i_Color=(*tint, 1)); g = nd(t, 'ShaderNodeBsdfGlossy', i_Roughness=.04); x = nd(t, 'ShaderNodeMixShader', i_Fac=a * .35); t.links.new(tr.outputs[0], x.inputs[1]); t.links.new(g.outputs[0], x.inputs[2]); t.links.new(x.outputs[0], o.inputs['Surface']); return m
class Oven:
    def __init__(o, S, at_=(0, 0, 0), light=32., mini=False, dk=(.015, .016, .02)):
        o.S = S; W_, H_, D_ = S, S * .58, S * .72; T = lambda n, c: bpy.data.materials.get(n) or c(); sh = J.M_('shell', (.72, .73, .74), .28, metal=.6); dk = J.M_('dark', dk, .15, coat=1.); o.inn = J.M_(f'inn{S}', (.78, .77, .72), .4); inn = o.inn; th = S * .025; cw = W_ * .74; x0 = -W_ / 2; o.root = link(bpy.data.objects.new('oven', None)); o.root.location = at_; L = []; o.L = L; o.door = []
        def A(n, c, s, m, bv=0.): b = J.bx(n, c, s, m, bv, 3); b.parent = o.root; L.append(b); return b
        A('back', (0, D_ / 2 - th / 2, H_ / 2), (W_, th, H_), sh); A('top', (0, 0, H_ - th / 2), (W_, D_, th), sh, th * .4); A('bot', (0, 0, th / 2), (W_, D_, th), sh, th * .4); A('L', (x0 + th / 2, 0, H_ / 2), (th, D_, H_), sh, th * .4); A('R', (x0 + cw + (W_ - cw) / 2, 0, H_ / 2), (W_ - cw, D_, H_ - 2 * th), sh)
        for c, s in (((x0 + cw / 2, D_ / 2 - th * 1.2, H_ / 2), (cw, th * .3, H_ - 2 * th)), ((x0 + th * 1.2, 0, H_ / 2), (th * .3, D_ * .96, H_ - 2 * th)), ((x0 + cw - th * .2, 0, H_ / 2), (th * .3, D_ * .96, H_ - 2 * th)), ((x0 + cw / 2, 0, th * 1.2), (cw, D_ * .96, th * .3)), ((x0 + cw / 2, 0, H_ - th * 1.2), (cw, D_ * .96, th * .3))): A('in', c, s, inn)
        A('panel', (x0 + cw + (W_ - cw) / 2, -D_ / 2 - th * .3, H_ / 2), ((W_ - cw) * .94, th * .6, H_ * .97), dk, th * .3); px = x0 + cw + (W_ - cw) / 2; o.dig = J.text3('0:00', S * .075, (px, -D_ / 2 - th * .7, H_ * .82), (math.pi / 2, 0, 0), bpy.data.materials.get('dig') or mat('dig', (.15, 1., .75), emit=5.)[0], ext=S * .002); o.dig.parent = o.root; L.append(o.dig); btn = J.M_('btn', (.34, .35, .37), .5)
        for i in range(12): A('b', (px + (i % 3 - 1) * S * .062, -D_ / 2 - th * .7, H_ * (.64 - .11 * (i // 3))), (S * .048, th * .3, H_ * .075), btn, th * .1)
        A('start', (px, -D_ / 2 - th * .7, H_ * .16), (S * .17, th * .3, H_ * .09), J.M_('go', (.08, .55, .16), .4), th * .1)
        R = o.R = min(cw, D_) * .43; o.cx = x0 + cw / 2; o.zp = th * 1.6 + R * .027
        if not mini: g = bpy.data.materials.get('plate') or mat('plate', (.75, .88, .92), rough=.08, spec=1., coat=1.)[0]; p = lathe('plate', [(0, 0), (R * .9, 0), (R, R * .05), (R, R * .07), (R * .88, R * .025), (0, R * .025)], g, 96, (o.cx, 0, th * 1.6)); p.parent = o.root; L.append(p)
        o.hinge = link(bpy.data.objects.new('hinge', None)); o.hinge.parent = o.root; o.hinge.location = (x0, -D_ / 2 - th * .5, 0); fr = [((cw / 2, 0, H_ * .935), (cw, th, H_ * .13)), ((cw / 2, 0, H_ * .065), (cw, th, H_ * .13)), ((cw * .055, 0, H_ / 2), (cw * .11, th, H_ * .745)), ((cw * .945, 0, H_ / 2), (cw * .11, th, H_ * .745))]
        o.door = [J.bx('df', c, s, dk, th * .25, 3) for c, s in fr] + [J.bx('hd', (cw * .945, -th * 1.6, H_ / 2), (th * .9, th * .9, H_ * .6), sh, th * .3), J.bx('gl', (cw / 2, 0, H_ / 2), (cw * .8, th * .2, H_ * .76), bpy.data.materials.get('win') or glass('win'))]; o.cw, o.H = cw, H_
        for q in o.door: q.parent = o.hinge
        l = bpy.data.lights.new('l', 'AREA'); l.energy = light * S * S; l.size = S * .3; l.color = (1, .82, .55); o.lamp = link(bpy.data.objects.new('l', l)); o.lamp.parent = o.root; o.lamp.location = (o.cx, -.05 * S, H_ - th * 2.2)
    def swing(o, th): o.hinge.rotation_euler = (0, 0, -th)
    def clock(o, s): s = max(0, int(math.ceil(s))); o.dig.data.body = f'{s // 60}:{s % 60:02d}'
    def hide(o, h): [setattr(x, 'hide_render', h) for x in o.L + o.door + [o.lamp]]
def small(S, on, x=-.05): Z = Oven(S, (x * on, 0, on * .58), 0., True); Z.lamp.hide_render = True; return Z     # the previous oven, left on top of the new one
def keyed(o, loc, rot=None):      # loc, rot = functions of the frame offset -> exact motion blur
    for fr, d in ((2, -.5), (4, .5)): o.location = loc(d); o.keyframe_insert('location', frame=fr); (rot and (setattr(o, 'rotation_euler', rot(d)), o.keyframe_insert('rotation_euler', frame=fr)))
def arcs(g, pts, box, n):      # jagged sparks from metal edges to other metal: P points of each arc
    out = []
    for _ in range(n):
        a = pts[g.integers(len(pts))] + g.normal(0, .03, 3); b = np.array([g.uniform(box[0], box[1]), g.uniform(box[2], box[3]), g.uniform(box[4], box[5])]); k = g.integers(5); b[[0, 0, 1, 2, 2][k]] = [box[0], box[1], box[3], box[5], box[5]][k]
        if np.linalg.norm(b - a) > 2.4: b = a + (b - a) * 2.4 / np.linalg.norm(b - a) if g.random() < .3 else pts[np.argsort(np.linalg.norm(pts - a, axis=1))[g.integers(3, 14)]]
        P = np.array([a, b]); amp = np.linalg.norm(b - a) * .16
        for _k in range(5): m = (P[1:] + P[:-1]) / 2 + g.normal(0, amp, (len(P) - 1, 3)); Q = np.empty((2 * len(P) - 1, 3)); Q[::2] = P; Q[1::2] = m; P = Q; amp *= .52
        out.append(P)
    return out
def yard(far=True):
    J.sky(34, 214, .085); g = np.random.default_rng(5); lawn, t, b = mat('lawnm', rough=.95); t.links.new(ramp(t, noise(t, .12, 5., .55), [(.3, (.10, .17, .035)), (.7, (.21, .29, .07))]), b.inputs['Base Color']); boxes('lawn', [(0, 0, -.30)], [(9000, 9000, .5)], lawn); J.hills(); return g
# ---- the five sets: build once, then put(s) for every frame (s = seconds into the shot)
class Kitchen:
    def __init__(S):
        J.sky(38, 150, .07); w = J.M_('wallp', (.80, .74, .62), .85); tl, t, b = mat('tile', rough=.18, coat=.5); br = nd(t, 'ShaderNodeTexBrick', i_Scale=5., i_Mortar_Size=.012); br.inputs['Color1'].default_value = (.55, .74, .74, 1); br.inputs['Color2'].default_value = (.48, .69, .70, 1); br.inputs['Mortar'].default_value = (.82, .82, .79, 1); tc = nd(t, 'ShaderNodeNewGeometry'); mp = nd(t, 'ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (math.pi / 2, 0, 0); t.links.new(tc.outputs['Position'], mp.inputs[0]); t.links.new(mp.outputs[0], br.inputs['Vector']); t.links.new(br.outputs['Color'], b.inputs['Base Color'])
        top = J.wood('worktop', (.33, .19, .09), (.46, .28, .14), 6., .35); cb = J.M_('cupb', (.10, .30, .42), .45); fl = J.wood('floorw', (.36, .24, .14), (.47, .33, .20), 3., .45, planks=.16); J.bx('wall', (0, .56, .7), (8, .1, 3.6), tl); J.bx('floor', (0, -3, -.97), (12, 9, .1), fl); J.bx('worktop', (0, -.055, -.02), (3.2, 1.13, .04), top, .006); [J.bx('cup', (-1.2 + .8 * i, -.03, -.46), (.775, 1.04, .80), cb, .012) for i in range(4)]; [J.bx('hnd', (-1.2 + .8 * i, -.565, -.13), (.26, .022, .022), J.M_('alu', (.62, .62, .64), .28, metal=1.), .006) for i in range(4)]; J.bx('kick', (0, .0, -.89), (3.1, .95, .1), J.M_('kck', (.05, .05, .055), .7))
        l = bpy.data.lights.new('key', 'AREA'); l.energy = 48; l.size = 1.6; l.color = (1, .95, .88); o = link(bpy.data.objects.new('key', l)); o.location = (-1.9, -2.5, 2.1); o.rotation_euler = (math.radians(52), 0, math.radians(-38))
class Grape(Kitchen):
    def __init__(S):
        super().__init__(); S.o = Oven(FM.SG, light=7.); skin = mat('gskin', (.16, .025, .13), .22, coat=.8)[0]; fl = mat('gflesh', (.50, .56, .20), .25, coat=.6)[0]; S.e = link(bpy.data.objects.new('gr', None)); S.e.location = (S.o.cx, 0, S.o.zp)
        a = np.linspace(-math.pi / 2, 0, 14)
        for sx in (-1, 1):       # half a grape, cut face up: 24 x 18 mm
            h = lathe('gh', [(math.cos(x), math.sin(x)) for x in a] + [(.93, .03)], skin, 48); f = lathe('gf', [(.94, .02), (.90, .045), (.5, .055), (0, .05)], fl, 48)
            for o in (h, f): o.data.transform(Matrix.Diagonal((.0122, .0090, .0085, 1))); o.data.transform(Matrix.Translation((sx * .0121, 0, .0087))); o.parent = S.e; J.shade(o) if hasattr(J, 'shade') else None
        l = bpy.data.lights.new('pl', 'POINT'); l.color = (1, .55, .16); l.shadow_soft_size = .02; S.l = link(bpy.data.objects.new('pl', l)); S.l.visible_glossy = False; S.l.location = (S.o.cx, 0, S.o.zp + .055)
        [J.bx('orn', (.62, .15, .11), (.24, .20, .22), J.M_('tin', (.78, .20, .10), .4), .02), J.bx('orn2', (-.60, .2, .15), (.18, .18, .30), J.M_('tin2', (.86, .62, .14), .4), .03)]
    def put(S, s, d): S.e.rotation_euler = (0, 0, .25 + .10 * s); S.l.data.energy = plasma(s) * 5.; S.o.clock(5 - s if s < 3.2 else 0)
def plasma(s): return (sm((s - 1.15) / .12) * sm((3.15 - s) / .12)) * (.85 + .10 * math.sin(s * 9) + .05 * math.sin(s * 13.7 + 1))
class Corn(Kitchen):
    def __init__(S):
        super().__init__(); glass('win', tint=(.90, .92, .93)); S.o = Oven(FM.SC_, light=9.); small(FM.SG, 1.0); S.Z = {k: v for k, v in np.load('out/mw/corn.npz').items()}; rng = np.random.default_rng(11); vi, fi = ico(3); pm, pt, pb = mat('pop', rough=.75); pt.links.new(ramp(pt, tone(pt), [(0, (.30, .11, .025)), (.08, (.62, .33, .07)), (.30, (.86, .66, .30)), (.55, (.93, .84, .64)), (1, (.95, .91, .80))]), pb.inputs['Base Color']); L = []
        for k in range(6): v, tn = lobes(rng, vi); L.append((v / np.abs(v).max(), fi, pm, tn))
        km, kt, kb = mat('kern', rough=.22, coat=.6); kt.links.new(ramp(kt, tone(kt), [(0, (.80, .62, .34)), (.25, (.86, .40, .035)), (1, (.72, .25, .012))]), kb.inputs['Base Color']); tp = (vi[:, 2] + 1) / 2; L.append((vi * [1, .72, 1] * (.55 + .45 * np.sin(np.clip(tp * 1.75, 0, 1.75)))[:, None], fi, km, tp)); S.C = hidden(L, 'pc'); S.I = instancer('pop', S.C); n = S.Z['X'].shape[1]; S.ix = rng.integers(0, 6, n); S.r0 = rng.uniform(0, 6.28, (n, 3)); S.ra = rng.normal(0, 1, (n, 3)); S.q = rng.uniform(.95, 1.25, n); X = S.Z['X'].astype(float); S.path = np.concatenate([np.zeros((1, n)), np.cumsum(np.minimum(np.linalg.norm(np.diff(X, axis=0), axis=2), .2) * (np.linalg.norm(np.diff(X, axis=0), axis=2) > .004), 0)])
    def put(S, s, d):
        Z = S.Z; t = s + FM.CORN0; dt = float(Z['dt']); X, R, w = at(Z['X'], dt, t).astype(float), at(Z['R'], dt, t).astype(float), at(S.path, dt, t); pop = t >= Z['tp']; X = np.where(np.isfinite(X), X, 0); pts(S.I, X, S.r0 + S.ra * w[:, None] * 16, R * np.where(pop, S.q * 1.12, 1.15), np.where(pop, S.ix, 6)); S.o.swing(float(at(Z['th'], dt, t))); S.o.clock((3.4 - t) * 50 if t < 3.33 else 0)
class Yard:
    def __init__(S):
        g = yard(); S.o = Oven(FM.SK_, light=9.); S.k = small(FM.SC_, FM.SK_, -.28); pv = J.M_('pave', (.42, .40, .37), .9); boxes('pave', [(x, y, -.05) for x in np.arange(-12, 13, 3.) for y in np.arange(-24, 7, 3.)], [(2.95, 2.95, .10)] * (9 * 11), pv); [J.tree((x, y, 0), h, g) for x, y, h in ((-12, 16, 9), (-6, 24, 12), (9, 19, 10), (14, 12, 8), (3, 28, 13), (-17, 9, 8), (18, 20, 11))]; J.hills()
        K.build_car(J, '0'); [setattr(x, 'hide_render', True) for j in K.JD for x in j]; [setattr(x, 'hide_render', True) for b in K.CARD.values() for x in b]; [setattr(b, 'hide_render', True) for b in K.BITS]; Z = np.load('out/mw/car.npz'); S.X = np.stack([-Z['X'][..., 1], Z['X'][..., 0], Z['X'][..., 2]], -1).astype(float); S.A = Z['A'].astype(float); W = Z['AW'][..., :3]; S.W = np.stack([-W[..., 1], W[..., 0], W[..., 2]], -1).astype(float); S.W[0] = S.W[1]; S.dt = float(Z['dt']); D = np.load('out/mw/cardoor.npz'); S.D = D['P'], qR(D['Q']), float(D['dt'])
        S.ps = [person(f'who{i}', J.M_('jm', (.05, .30, .55), .7), at=(0, 0, 0), yaw=y, arm=a) for i, (a, y) in enumerate((((22, 22), 172), ((165, 165), 200)))]; S.arc = None; S.am = mat('arc', (.62, .74, 1.), emit=55.)[0]; l = bpy.data.lights.new('al', 'POINT'); l.color = (.55, .68, 1.); l.shadow_soft_size = .6; S.al = link(bpy.data.objects.new('al', l)); S.al.location = (S.o.cx, -.6, 2.6); l = bpy.data.lights.new('fl', 'POINT'); l.color = (1, .52, .18); l.shadow_soft_size = 1.2; S.fl = link(bpy.data.objects.new('fl', l)); S.fl.visible_glossy = S.fl.visible_camera = False; S.fl.location = (S.o.cx, -3.6, 2.6)
        r = np.random.default_rng(3); n = 260; S.bt = r.uniform(0, 1, n); S.bp = np.stack([S.o.cx + r.normal(0, 1., n), r.uniform(-3, -2, n), r.uniform(.8, 3, n)], 1); a = r.normal(-math.pi / 2, .55, n); v = r.uniform(4, 17, n); S.bv = np.stack([v * np.cos(a), v * np.sin(a), r.uniform(1, 9, n)], 1); S.bs = r.uniform(.05, .24, n)[:, None] * r.uniform(.15, 1, (n, 3)); S.bw = r.normal(0, 9, (n, 2)); S.bi = boxes('fly', np.zeros((n, 3)), np.ones((n, 3)), J.M_('char', (.035, .03, .028), .7)); S.dm = 0
    def bits(S, t):
        q = max(0, t); p, v = S.bp, S.bv; k = 1 / (1 + .10 * q); T = (v[:, 2] + np.sqrt(v[:, 2] ** 2 + 19.62 * (p[:, 2] - .04))) / 9.81; u = np.minimum(q, T); x = p[:, :2] + v[:, :2] * u[:, None] * k + v[:, :2] * (.35 * (1 - np.exp(-np.maximum(0, q - T) * 3)) / 3 * 1.)[:, None]; z = np.where(q < T, p[:, 2] + v[:, 2] * q - 4.905 * q * q, .04); return np.stack([x[:, 0], x[:, 1], z], 1), S.bw * u[:, None]
    def put(S, s, d):
        hook = d < 2.5; t = -(2.2 - s) if hook else s - FM.CAR_T; psi = lambda tt: math.radians(90 + 17 * min(0, tt)); o = S.o; b0 = np.array([o.cx + .35, .0, o.zp + .02])
        def P(tt): a = psi(tt); c, n = math.cos(a), math.sin(a); return np.array([[c, -n, 0], [n, c, 0], [0, 0, 1]])
        def X(tt): return at(S.X, S.dt, tt) @ P(tt).T + b0
        kf = [(f, X(t + q / FPS), at(S.A, S.dt, t + q / FPS), at(S.W, S.dt, t + q / FPS) @ P(t).T, P(t) @ np.array([0, 1., 0])) for f, q in ((2, -.5), (4, .5))]; K.put_car(X(t), (X(t + .5 / FPS) - X(t - .5 / FPS)) * FPS, kf)
        if t > 0 and S.dm == 0:
            S.dm = 1
            for nm in ('cpaint', 'dkglass', 'rubber', 'trimk', 'alu', o.inn.name): b = bpy.data.materials[nm].node_tree.nodes['Principled BSDF']; c = b.inputs['Base Color'].default_value; k = .08 if nm == o.inn.name else .07; b.inputs['Base Color'].default_value = (c[0] * k + .012, c[1] * k + .011, c[2] * k + .010, 1); b.inputs['Roughness'].default_value = .75; b.inputs['Coat Weight'].default_value = 0
        p1, R1, dtd = S.D; o.hinge.animation_data_clear()
        if t <= 0: o.hinge.location = (-o.S / 2, -.36 * o.S - .025 * o.S * .5, 0); o.hinge.rotation_mode = 'XYZ'; o.hinge.rotation_euler = (0, 0, 0)
        else:
            o.hinge.rotation_mode = 'QUATERNION'; lc = Vector((o.cw / 2, 0, o.H / 2))
            for f, q in ((2, -.5), (4, .5)): i = min(max(0, (t + q / FPS) / dtd), len(p1) - 1.01); j = int(i); M = Matrix(R1[j].tolist()); c = p1[j] * (1 - i + j) + p1[j + 1] * (i - j); o.hinge.location = Vector(c) - M @ lc; qn = M.to_quaternion(); (f == 4 and qn.dot(o.hinge.rotation_quaternion) < 0 and qn.negate()); o.hinge.rotation_quaternion = qn; o.hinge.keyframe_insert('location', frame=f); o.hinge.keyframe_insert('rotation_quaternion', frame=f)
        C, w = S.bits(t); setco(S.bi, tumble(C if t > 0 else C + FAR, S.bs, w)); attr(S.bi, 'velocity', np.repeat(((S.bits(t + .5 / FPS)[0] - S.bits(t - .5 / FPS)[0]) * FPS * (t > .02)).astype('f4'), 8, 0), 'FLOAT_VECTOR')
        up = t > .25; [setattr(x, 'location', (5.0, -5.6, 0)) for x in S.ps]; S.ps[0].hide_render = up; S.ps[1].hide_render = not up; o.clock(-t * 20 if t < 0 else 0); o.lamp.hide_render = t > 0
        S.fl.data.energy = 26000 * math.exp(-max(0, t) * 2.2) if t > 0 else 0; on = t < 0 and (hook or s > .45); S.al.data.energy = 420 if on else 0
        if on:
            f = round(s * FPS); V = X(t)[:K.NN]; e = V[(V[:, 2] > o.zp + .25)]; ctr = V.mean(0); r = np.linalg.norm((e - ctr) * [1, 1, 1.4], axis=1); e = e[r > np.percentile(r, 72)]; L = []; nA = 7 if hook else 3 + int(4 * sm(s / 2.2))
            for k in range(nA): g = np.random.default_rng(1000 * k + (f + k * 2) // 5 + (500 if hook else 0)); L += [q + np.random.default_rng(f * 31 + k).normal(0, .018, q.shape) for q in arcs(g, e, (-4.05, 1.95, -2.9, 2.7, o.zp, 4.7), 1)]
            V_, F_ = [], []; m = 0
            for q in L: x = tube(None, q, .028 if not hook else .016, S.am, 5, 'tmp'); v = np.empty(len(x.data.vertices) * 3, 'f4'); x.data.vertices.foreach_get('co', v); fc = np.array([p.vertices[:] for p in x.data.polygons]); V_.append(v.reshape(-1, 3)); F_.append(fc + m); m += len(v) // 3; drop(x)
            drop(S.arc) if S.arc else None; S.arc = mesh('arc', np.concatenate(V_), np.concatenate(F_), S.am)
        elif S.arc: drop(S.arc); S.arc = None
class Field:
    def __init__(S):
        g = yard(); S.o = Oven(FM.SR, light=9.); S.k = small(FM.SK_, FM.SR, -.30); H = FM.SR * .58; o = S.o; wh = mat('rkt', (.86, .86, .84), .3, coat=.5)[0]; bl = J.M_('rkb', (.03, .03, .035), .5); red = mat('rkr', (.75, .06, .03), .3, coat=.5)[0]; al = J.M_('alu', (.62, .62, .64), .28, metal=1.); z = o.zp; x = o.cx; q = []; r = 1.9
        q += [lathe('body', [(0, 5), (r, 5), (r, 55), (r * 1.35, 58), (r * 1.35, 64), (r * 1.1, 67.5), (r * .55, 70), (0, 70.8)], wh, 64, (x, 0, z)), lathe('band', [(r * 1.01, 40), (r * 1.01, 43.5)], bl, 64, (x, 0, z)), lathe('b2', [(r * 1.01, 6), (r * 1.01, 9)], bl, 64, (x, 0, z)), lathe('nose', [(r * 1.36, 58.2), (r * 1.36, 60)], red, 64, (x, 0, z))]
        for a in range(4): t = a * math.pi / 2 + .5; f = J.bx('leg', (0, 0, 0), (.35, 2.6, 11), red, .1); f.location = (x + 2.6 * math.cos(t), 2.6 * math.sin(t), z + 5.4); f.rotation_euler = (0, 0, t + math.pi / 2); q.append(f)
        for a in range(5): t = a * 2 * math.pi / 5; e = lathe('eng', [(.25, 5), (.65, 2.6), (.6, 2.6), (.2, 5)], al, 24, (x + 1.05 * math.cos(t), 1.05 * math.sin(t), z)); q.append(e)
        for o_ in q: J.shade(o_) if hasattr(J, 'shade') and len(o_.data.vertices) > 100 else None
        S.q = q; Z = np.load('out/mw/rocket.npz'); S.P, S.Q, S.Sz, S.dt, S.kd = Z['P'].astype(float), Z['Q'].astype(float), Z['S'], float(Z['dt']), Z['k']; sh = bpy.data.materials['shell']; S.ts = [(np.flatnonzero(c), boxes('tiles', np.zeros((c.sum(), 3)), np.ones((c.sum(), 3)), m)) for c, m in ((S.kd < 5, sh), (S.kd >= 5, bpy.data.materials['dark']))]; S.dead = False
        pv = J.M_('pave', (.42, .40, .37), .9); boxes('pad', [(0, 0, -.04)], [(210, 170, .1)], pv); rd = J.M_('as2', (.10, .10, .102), .9); boxes('road', [(0, -150, -.03)], [(4000, 9, .08)], rd); [J.tree((x, y, 0), h, g, False) for x, y, h in zip(g.uniform(-160, 170, 70), g.uniform(-330, -165, 70), g.uniform(7, 12, 70)) if abs(x - 20 - (y + 430) * .02) > 9 + (y + 430) * .06 or y > -240]; J.far(g, 500, 1300, 120, (8, 26), name='town', clear=lambda x, y: y > 300)
        for i, x in enumerate((-70, -38, 12, 50, 82)): [(setattr(c, 'location', (x, -150 + (2.2 if i % 2 else -2.2), .72)), setattr(c, 'rotation_euler', (0, 0, math.radians(90 if i % 2 else -90)))) for c in J.model('car', str(i))] if i < 3 else None
        S.am = mat('arc', (.62, .74, 1.), emit=60.)[0]; g2 = np.random.default_rng(5); S.arc = tube(None, arcs(g2, np.array([[x_, 0, z_] for x_, z_ in ((o.cx + 1.9, 57.), (o.cx + 1.9, 56.), (o.cx + 2.5, 60.))] * 6), (-70, 35, -40, 40, 3, 80), 1)[0] * [1, 1, 1], .16, S.am, 6); a = np.empty(len(S.arc.data.vertices) * 3, 'f4'); S.arc.data.vertices.foreach_get('co', a); a = a.reshape(-1, 3); c = np.array([o.cx + 2., -1, 58.]); setco(S.arc, c + (a - a.mean(0)) * 5); l = bpy.data.lights.new('fl', 'POINT'); l.color = (1, .55, .2); l.shadow_soft_size = 30; S.fl = link(bpy.data.objects.new('fl', l)); S.fl.visible_glossy = S.fl.visible_camera = False; S.fl.location = (o.cx, -75, 70)
    def put(S, s, d):
        t = s - FM.ROCK_T; b = t >= .0; [setattr(x, 'hide_render', b) for x in S.q]; S.o.hide(b); S.k.hide(b); S.k.lamp.hide_render = True; [setattr(o_, 'hide_render', not b) for _, o_ in S.ts]; S.o.clock(-t * 30 if t < 0 else 0); S.arc.hide_render = not (-.34 < t < 0 and int(s * FPS) % 6 < 5); [setattr(x, 'rotation_euler', x.rotation_euler) for x in S.q]
        def V(tt): q = at(S.Q, S.dt, tt); q /= np.linalg.norm(q, axis=1, keepdims=True); return np.einsum('nij,nkj->nki', qR(q), CUBE[None] * S.Sz[:, None]) + at(S.P, S.dt, tt)[:, None]
        if b:
            v, dv = V(t), ((V(t + .5 / FPS) - V(max(0, t - .5 / FPS))) * FPS).astype('f4')
            for ix, o_ in S.ts: setco(o_, v[ix].reshape(-1, 3)); attr(o_, 'velocity', dv[ix].reshape(-1, 3), 'FLOAT_VECTOR')
        S.fl.data.energy = 1.4e7 * math.exp(-t * .9) if b else 0
class Space:
    def __init__(S):
        w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.012, .014, .022, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 1.; S.o = o = Oven(FM.SM, light=7.); g = np.random.default_rng(2)
        if not os.path.exists('out/mw/moon.jpg'):
            a = np.fromfile('cine/tex/moon.raw', 'u1').reshape(4096, 8192, 4); import PIL.Image as I; I.fromarray(a[..., :3]).resize((4096, 2048), I.LANCZOS).save('out/mw/moon.jpg', quality=95)
        bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=80, radius=1.); S.m = bpy.context.object; [setattr(p, 'use_smooth', True) for p in S.m.data.polygons]; m, t, b = mat('moon', rough=.95, spec=.1); im = nd(t, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath('out/mw/moon.jpg')); tc = nd(t, 'ShaderNodeTexCoord'); t.links.new(tc.outputs['UV'], im.inputs[0]); S.v = nd(t, 'ShaderNodeValue'); S.f = nd(t, 'ShaderNodeValue'); mth = J.mth
        def nz(sc, det, r=.6): n = nd(t, 'ShaderNodeTexNoise', noise_dimensions='4D', i_Scale=sc, i_Detail=det, i_Roughness=r); t.links.new(tc.outputs['Object'], n.inputs['Vector']); t.links.new(S.f.outputs[0], n.inputs['W']); return n.outputs[0]
        lum = nd(t, 'ShaderNodeRGBToBW'); t.links.new(im.outputs[0], lum.inputs[0]); n1, n2 = nz(1.7, 8.), nz(5.5, 6.); h = mth(t, 'ADD', mth(t, 'MULTIPLY', n1, .75), mth(t, 'MULTIPLY', n2, .25)); q = mth(t, 'ADD', mth(t, 'MULTIPLY', S.v.outputs[0], 1.5), mth(t, 'SUBTRACT', mth(t, 'MULTIPLY', h, 1.7), 1.45)); q = mth(t, 'SUBTRACT', q, mth(t, 'MULTIPLY', lum.outputs[0], .25)); heat = mth(t, 'MINIMUM', mth(t, 'MAXIMUM', q, 0.), 1.)
        hs = mth(t, 'MULTIPLY', heat, mth(t, 'ADD', -.55, mth(t, 'MULTIPLY', mth(t, 'ADD', n2, n1), 1.25))); col = ramp(t, hs, [(0, (0, 0, 0)), (.10, (.10, .004, .001)), (.28, (.75, .05, .006)), (.62, (1., .20, .012)), (1., (1., .42, .05))]); t.links.new(col, b.inputs['Emission Color']); t.links.new(mth(t, 'MULTIPLY', heat, .8), b.inputs['Emission Strength']); t.links.new(J.mixc(t, heat, im.outputs[0], (.05, .015, .008)) if not isinstance(im, tuple) else im, b.inputs['Base Color']); S.m.data.materials.append(m); S.m.location = (o.cx, 0, o.zp + 1.0); bump(t, b, lum.outputs[0], .5, .02)
        sm_, t, b = mat('sun', (1, .72, .30), emit=1.); src = ramp(t, noise(t, .9, 7., .6), [(.35, (1., .25, .02)), (.65, (1., .62, .16))]); t.links.new(src, b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.7; bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=4.2, location=(-9.5, 19, 13.5)); u = bpy.context.object; u.data.materials.append(sm_); [setattr(p, 'use_smooth', True) for p in u.data.polygons]
        cb = J.M_('cable', (.88, .88, .86), .5); A, B = np.array([-1.6, 1.62, 1.2]), np.array([-7.6, 15.6, 11.5]); k = np.linspace(0, 1, 60)[:, None]; tube(None, A * (1 - k) + B * k + np.array([-1.5, 1.2, -2.4]) * (np.sin(k * math.pi)), .055, cb, 12, 'cable'); d = nrm_(np.array([-9.5, 19, 13.5]) - B); p = J.bx('plug', (0, 0, 0), (1.3, 1.3, 1.6), cb, .2); p.location = B; p.rotation_euler = Vector(d).to_track_quat('Z', 'Y').to_euler()
        ex = mat('earth', (.10, .24, .55), .5)[0]; et = np.fromfile('cine/tex/earth.raw', 'u1').reshape(2048, 4096, 4)
        if not os.path.exists('out/mw/earth.jpg'): import PIL.Image as I; I.fromarray(et[..., :3]).resize((2048, 1024), I.LANCZOS).save('out/mw/earth.jpg', quality=95)
        m, t, b = mat('earth2', rough=.6); im = nd(t, 'ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath('out/mw/earth.jpg')); t.links.new(im.outputs[0], b.inputs['Base Color']); bpy.ops.mesh.primitive_uv_sphere_add(segments=64, ring_count=32, radius=3.67, location=(-9, 95, 12.5)); u = bpy.context.object; u.data.materials.append(m); u.rotation_euler = (.3, .1, 2.2); [setattr(p, 'use_smooth', True) for p in u.data.polygons]
        n = 1500; a = g.normal(size=(n, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; a[:, 1] = abs(a[:, 1]); points('stars', a * 900, g.uniform(.25, .9, n) * (1 + 1.2 * (g.random(n) < .06)), mat('star', (1, .96, .9), emit=2.4)[0]); l = bpy.data.lights.new('sl', 'SUN'); l.energy = 3.2; l.angle = .03; l.color = (1, .96, .9); q = link(bpy.data.objects.new('sl', l)); q.rotation_euler = (math.radians(58), 0, math.radians(-32)); l = bpy.data.lights.new('gl', 'POINT'); l.color = (1, .42, .10); l.shadow_soft_size = .9; S.g = link(bpy.data.objects.new('gl', l)); S.g.location = (o.cx, -1.5, 1.25)
    def put(S, s, d):
        c0, c1 = FM.COOK0, FM.COOK1; u = min(1, max(0, (s - c0) / (c1 - c0))); S.v.outputs[0].default_value = 1.35 * u; S.f.outputs[0].default_value = s * .10; S.m.rotation_euler = (0, 0, math.radians(200 + 13 * s)); S.o.clock(360 * (1 - u)); S.g.data.energy = 20 * u * u; S.o.swing(1.9 * sm((s - c1 - .35) / 1.1))
def nrm_(v): return v / np.linalg.norm(v)
ENV = dict(grape=Grape, corn=Corn, car=Yard, rocket=Field, moon=Space)
if __name__ == '__main__':
    A = sys.argv; pct = int(A[2]) if len(A) > 2 else 60; spp = int(A[3]) if len(A) > 3 else 12; out = os.environ.get('OUT', 'out/mw/f') + '/'; os.makedirs(out, exist_ok=True); fr = range(FM.N) if A[1] == 'all' else [int(x) for x in A[1].split(',')]; todo = {}
    for f in fr: todo.setdefault(FM.FR[f][1] if FM.FR[f][0] != 'hook' else 'car0', []).append(f)
    for env, L in todo.items():
        S = None
        for f in L:
            fn = f'{out}{f:04d}.' + ('exr' if os.environ.get('DEPTH') else 'jpg')
            if os.path.exists(fn): continue
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            if S is None:
                bpy.ops.wm.read_factory_settings(use_empty=True); getattr(J, 'MATS', {}).clear(); sc, co = setup(pct, spp, bounces=4, blur=.5); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.view_settings.exposure = dict(moon=.1).get(env, 0.); sc.cycles.denoising_quality = 'FAST'; sc.cycles.transparent_max_bounces = 12; DEP = os.environ.get('DEPTH'); DEP and (setattr(sc.view_layers[0], 'use_pass_z', True), setattr(r.image_settings, 'media_type', 'MULTI_LAYER_IMAGE'), setattr(r.image_settings, 'file_format', 'OPEN_EXR_MULTILAYER'), setattr(r, 'use_motion_blur', False), setattr(sc.cycles, 'use_denoising', False), setattr(sc.cycles, 'use_adaptive_sampling', False), setattr(sc.cycles, 'max_bounces', 0)); S = ENV[env.strip('0')]()
            t0 = time.time(); n, _, s, d, cam = FM.FR[f]; [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; S.put(s, d); i0 = FM.A0[n]
            for q, k in ((-.5, 2), (.5, 4)): aim(co, cam(max(0, s + q / FPS), d), k)
            for ob in bpy.data.objects:
                if ob.animation_data and ob.animation_data.action: [setattr(kp, 'interpolation', 'LINEAR') for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for kp in fc.keyframe_points]
            co.data.clip_start = .02 if env in ('grape', 'corn') else .1; co.data.clip_end = 12000; sc.frame_set(3); DEP and [setattr(o, 'hide_render', True) for o in bpy.data.objects if o.name.startswith('gl') and o.type == 'MESH']; x = fn + '.tmp' + fn[-4:]; r.filepath = x; bpy.ops.render.render(write_still=True); os.replace(x, fn); os.remove(fn + '.lock'); print(f, n, round(time.time() - t0, 1), flush=True)
