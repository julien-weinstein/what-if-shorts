# The sets. Each has key(t, fr) for rigid things (exact motion blur) and put(t, sp) for bodies and grains. Film units are metres.
from models import *; import json
def sky(elev, rot, strength):   # same sky as the shorts, with pale haze below the horizon instead of black
    import bkit; bkit.sky(elev, rot, strength); t = bpy.context.scene.world.node_tree; bg = t.nodes['Background']; src = bg.inputs[0].links[0].from_socket; tc = nd(t, 'ShaderNodeTexCoord'); z = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], z.inputs[0]); r = nd(t, 'ShaderNodeMapRange'); r.inputs[1].default_value = -.015; r.inputs[2].default_value = .03; t.links.new(z.outputs[2], r.inputs[0]); mx = nd(t, 'ShaderNodeMix', data_type='RGBA'); t.links.new(r.outputs[0], mx.inputs[0]); mx.inputs[6].default_value = (3.6, 4.5, 5.4, 1); t.links.new(src, mx.inputs[7]); t.links.new(mx.outputs[2], bg.inputs[0])
RED, NAVY = (.80, .10, .04), (.035, .06, .16)
def shade(o): [setattr(p, 'use_smooth', True) for p in o.data.polygons]; return o
def text3(s, size, loc, rot, m, ext=.002, font='InterDisplay-Black'): c = bpy.data.curves.new(s, 'FONT'); c.body = s; c.size = size; c.extrude = ext; c.align_x = 'CENTER'; c.align_y = 'CENTER'; c.font = bpy.data.fonts.load(f'/usr/share/fonts/opentype/inter/{font}.otf'); c.materials.append(m); o = link(bpy.data.objects.new(s, c)); o.location = loc; o.rotation_euler = rot; return o
def ground(name, a, b_, sc, size, rough=.95, z=0., b2=None):
    m, t, b = mat(name, rough=rough); t.links.new(ramp(t, noise(t, sc, 9., .62), [(.3, a), (.7, b_)]), b.inputs['Base Color']); bump(t, b, noise(t, sc * 6, 4.), .3, .02); o = boxes(name, [(0, 0, z - .5)], [(*size, 1)], m); return o
def grass(name='grass'): return ground(name, (.055, .12, .022), (.13, .20, .045), .8, (400, 400), z=-.02)
def tree(loc, h, g, big=True):
    lm = M_('tleaf', (.05, .15, .035), .8); o = lathe('tr', [(0, 0), (h * .035, 0), (h * .022, h * .5), (0, h * .5)], M_('bark', (.12, .075, .045), .9), 10, loc); v, f = _ico(); q = v * (1 + .22 * np.sin(v[:, :1] * 5 + g.uniform(0, 6)) * np.cos(v[:, 1:2] * 6 + g.uniform(0, 6)) + .10 * np.sin(v[:, 2:] * 13 + 3 * v[:, :1] * 4)); out = [o]
    for k in range(4 if big else 2): r = h * g.uniform(.20, .30); c = np.array(loc) + [g.normal(0, h * .11), g.normal(0, h * .11), h * g.uniform(.55, .82)]; out.append(mesh('lf', q * r + c, f, lm, True))
    return out
_I = {}
def _ico():
    if not _I: _I['v'], _I['f'] = ico(4)
    return _I['v'], _I['f']
# ---- the room (and the garden outside its door)
class Room:
    def __init__(s, take):
        s.T = T = Take(take); s.men = [Man('m_', pmat('hero', RED, NAVY))]; s.S = Set(T, men=s.men); wall = M_('wall', (.50, .60, .58), .9); trim = M_('trim', (.80, .78, .72), .5); fl = wood('floor', (.26, .13, .06), (.50, .29, .15), 5., .28, planks=.13, ax=1); bx('fl', (0, -.1, -.05), (5.9, 6.4, .1), fl)
        W = [((-2.95, -.1, 1.3), (.1, 6.4, 2.6)), ((-1.80, 3.1, 1.3), (2.30, .14, 2.6)), ((1.80, 3.1, 1.3), (2.30, .14, 2.6)), ((0, 3.1, 2.38), (1.3, .14, .44)), ((0, -3.32, 1.3), (5.9, .1, 2.6))]; [bx('w', c, z, wall) for c, z in W]
        for c, z in (((-2.885, -.1, .06), (.03, 6.4, .12)), ((-1.8, 3.02, .06), (2.3, .03, .12)), ((1.8, 3.02, .06), (2.3, .03, .12)), ((0, -3.26, .06), (5.9, .03, .12)), ((-.69, 3.08, 1.1), (.10, .22, 2.2)), ((.69, 3.08, 1.1), (.10, .22, 2.2)), ((0, 3.08, 2.25), (1.54, .24, .10))): bx('tr', c, z, trim, .006)
        d = bx('door', (0, 0, 0), (1.28, .05, 2.12), M_('doorm', (.62, .30, .05), .4, coat=.4), .008); d.location = (.66 + .10, 3.18 + .62, 1.08); d.rotation_euler = (0, 0, math.radians(78)); k = ball(.03, M_('brass', (.7, .48, .15), .25, metal=1.)); k.location = (.70, 4.32, 1.0)
        for kd, loc, rz in (('sofa', (-2.38, -.55, .30), -90),): [(setattr(o, 'location', loc), setattr(o, 'rotation_euler', (0, 0, math.radians(rz)))) for o in model(kd)]
        bx('shelf', (-2.78, -.4, 1.62), (.24, 1.5, .03), wood('shw', (.22, .11, .05), (.40, .23, .12), 9., ax=1)); g = np.random.default_rng(3)
        y = -1.1
        for i in range(12):
            kd = ('bookA', 'bookC', 'bookB')[i % 3]; w = K[kd][1][0][2][0] * 2
            for o in model(kd): o.location = (-2.78, y + w / 2, 1.635 + K[kd][1][0][2][2]); o.rotation_euler = (0, 0, -math.pi / 2)
            y += w + .003
        for kd, loc in (('plant', (-2.78, .12, 1.775)), ('vase', (-2.78, -.20, 1.765)), ('clock', (-2.78, -.42, 1.745))): [(setattr(o, 'location', loc), setattr(o, 'rotation_euler', (0, 0, -math.pi / 2))) for o in model(kd)]
        for yy, zz, w, h, c in ((1.25, 1.65, .62, .8, (.75, .42, .10)), (2.1, 1.55, .5, .6, (.10, .32, .40)), (-2.35, 1.6, .7, .55, (.55, .14, .08))): bx('fr', (-2.88, yy, zz), (.03, w + .06, h + .06), trim, .005); bx('pic', (-2.862, yy, zz), (.02, w, h), M_(f'p{yy}', c, .8)); q = ball(h * .22, M_(f'q{yy}', tuple(np.clip(np.array(c) * 2.2 + .1, 0, 1)), .8), (.03, 1, 1)); q.location = (-2.853, yy + .05, zz - .05)
        bx('tb', (-2.3, 1.35, .50), (.5, .5, .035), MATS['shw'], .008); [bx('tl', (-2.3 + a * .2, 1.35 + b * .2, .24), (.035, .035, .48), MATS['shw']) for a in (-1, 1) for b in (-1, 1)]
        lathe('lamp', [(0, 0), (.09, 0), (.085, .02), (.018, .04), (.014, .34), (0, .34)], M_('brass', None), 32, (-2.3, 1.35, .52)); lathe('shade', [(.19, .28), (.12, .56), (.118, .56), (.187, .28)], M_('shadem', (.85, .72, .48), .9, emit=.5), 40, (-2.3, 1.35, .52))
        fp = lathe('fpot', [(0, 0), (.15, 0), (.19, .34), (.20, .34), (.20, .30), (.18, .30), (0, .30)], M_('pot', (.60, .27, .15), .8), 40, (-2.4, 2.55, 0)); gg = np.random.default_rng(5); V, F = [], []
        for i in range(46):
            a, e, L = gg.uniform(0, 6.28), gg.uniform(.6, 1.5), gg.uniform(.45, 1.0); D_ = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); sd = np.array([-math.sin(a), math.cos(a), 0]); u = np.linspace(0, 1, 7); C = np.array([-2.4, 2.55, .3]) + np.outer(u * L, D_) - np.outer(u ** 3 * L * .35, [0, 0, 1]); w = (.045 * np.sin(np.pi * u ** .8) + .003)[:, None] * sd; k = 14 * i; V.append(np.concatenate([C + w, C - w])); F += [(k + j, k + j + 1, k + j + 8, k + j + 7) for j in range(6)]
        mesh('fl_', np.concatenate(V), np.array(F), M_('leaf', (.05, .22, .05), .5), True)
        if take in ('idle', 'walk', 'crawl', 'slide'): [setattr(o, 'location', (-1.35, -1.35, .115)) for o in model('melon')]
        # outside
        grass(); bx('porch', (0, 4.6, -.06), (2.6, 2.9, .12), M_('conc', (.42, .40, .37), .9), .01); bx('path', (0, 26, -.055), (2.0, 40, .1), M_('path', (.36, .34, .31), .95)); g = np.random.default_rng(6)
        for y in np.arange(6.5, 40, 1.15):
            for x in (-1.7, 1.7): v, f = _ico(); mesh('hedge', v * [.55, .68, .55] * (1 + .12 * np.sin(v[:, :1] * 7 + y * 3) * np.cos(v[:, 1:2] * 8)) + [x, y, .35], f, M_('hedge', (.045, .15, .035), .9), True)
        for i in range(16): tree((g.choice([-1, 1]) * g.uniform(4.5, 16), g.uniform(8, 45), 0), g.uniform(4, 8), g)
        for x, y, h, c in ((-13, 26, 5.5, (.62, .45, .30)), (12, 34, 6.5, (.55, .60, .62)), (-2, 60, 6, (.66, .58, .44))): bx('hs', (x, y, h / 2), (8, 8, h), M_(f'h{x}', c, .9)); m = mesh('rf', np.array([(x - 4.5, y - 4.5, h), (x + 4.5, y - 4.5, h), (x + 4.5, y + 4.5, h), (x - 4.5, y + 4.5, h), (x - 4.5, y, h + 3), (x + 4.5, y, h + 3)]), np.array([(0, 1, 5, 4), (2, 3, 4, 5)]), M_('roof', (.28, .10, .06), .9)); [bx('wn', (x + q, y - 4.02, h * .55), (1.1, .06, 1.3), M_('dkglass', (.012, .018, .025), .06, spec=1.)) for q in (-2.4, 0, 2.4)]
        sky(46, 128, .11)
    def key(s, t, fr): s.S.key(t, fr)
    def put(s, t, sp): s.S.put(t, sp)
class Switch:
    def __init__(s, _): 
        w, t, b = mat('wallS', rough=.9); t.links.new(ramp(t, noise(t, 30., 6.), [(.3, (.44, .54, .52)), (.7, (.50, .60, .58))]), b.inputs['Base Color']); bx('w', (0, -.05, 1.2), (4, .1, 3), w); pl = M_('plate', (.82, .81, .77), .3, coat=.4); bx('pl', (0, .004, 1.2), (.115, .012, .185), pl, .005); bx('slot', (0, .0095, 1.2), (.026, .004, .056), M_('dark', (.03, .03, .03), .8)); s.l = bx('lev', (0, .021, 0), (.018, .042, .016), pl, .004); s.l.location = (0, .004, 1.2)
        dk = M_('ink', (.03, .035, .05), .6); [text3(q, z_, (0, .0108, 1.2 + y), (math.pi / 2, 0, math.pi), dk, .0004) for q, y, z_ in (('FRICTION', .066, .017), ('ON', .044, .014), ('OFF', -.046, .014))]; [setattr(o, 'location', (0, .0102, z)) for o, z in ((lathe('scr', [(0, 0), (.0042, 0), (.004, .0015), (0, .0018)], M_('chrome', (.6, .6, .6), .25, metal=1.), 20), 1.282), (lathe('scr', [(0, 0), (.0042, 0), (.004, .0015), (0, .0018)], MATS['chrome'], 20), 1.118))]; [setattr(o, 'rotation_euler', (-math.pi / 2, 0, 0)) for o in bpy.data.objects if o.name.startswith('scr')]; sky(38, 38, .11)
        s.T = None
    def key(s, t, fr): u = float(np.clip((t + .03) / .07, 0, 1)); s.l.rotation_euler = (math.radians(26 - 52 * u), 0, 0); s.l.keyframe_insert('rotation_euler', frame=fr)
    def put(s, t, sp): pass
class Shelf:
    def __init__(s, _): s.T = T = Take('shelf'); s.S = Set(T); w = bx('w', (0, -.05, 1.3), (6, .1, 4), M_('wall', (.50, .60, .58), .9)); s.b = bx('bd', (0, .13, -.0125), (1.52, .26, .025), wood('shw', (.22, .11, .05), (.40, .23, .12), 9.), .003); s.b.rotation_mode = 'QUATERNION'; bx('fr', (1.35, .01, 1.9), (.7, .03, .9), M_('trim', (.80, .78, .72), .5), .006); bx('pc', (1.35, .03, 1.9), (.6, .02, .8), M_('pc', (.75, .42, .10), .8)); bx('fl', (0, 2, -.05), (6, 4.2, .1), wood('floor', (.26, .13, .06), (.50, .29, .15), 5., .28, planks=.13)); s.i = T.ix['board']; sky(44, 38, .11)
    def key(s, t, fr): s.S.key(t, fr); x, q = s.T.at(t, [s.i]); s.b.location = x[0]; s.b.rotation_quaternion = q[0]; s.b.keyframe_insert('location', frame=fr); s.b.keyframe_insert('rotation_quaternion', frame=fr)
    def put(s, t, sp): pass
class Screw:   # a loaded screw with frictionless threads: I w' = F lead/2pi. It spins itself out, faster and faster.
    def __init__(s, _):
        s.T = None; bx('w', (0, -.05, 0), (1.2, .1, 1), M_('wall', (.50, .60, .58), .9)); st = M_('steel', (.55, .55, .56), .28, metal=1.); L, r, lead = .058, .0030, .0046; n = 40; tn = L * .86 / lead; k = int(tn * n); a = np.arange(k) * 2 * math.pi / n; y = -L + .004 + a / (2 * math.pi) * lead; rr = r * np.clip((y + L) / .012, .25, 1)
        P = [np.stack([(rr + dr) * np.cos(a), y + dy, (rr + dr) * np.sin(a)], 1) for dr, dy in ((-.0004, -.00125), (.0021, 0), (-.0004, .00125))]; v = np.concatenate(P); i = np.arange(k - 1); f = np.concatenate([np.stack([i + q * k, i + 1 + q * k, i + 1 + (q + 1) * k, i + (q + 1) * k], 1) for q in (0, 1)]); th = mesh('thr', v, f, st, True)
        core = lathe('core', [(0, 0), (.0008, .001), (r * .95, .013), (r * .95, L), (.0072, L + .0008), (.0078, L + .0030), (.0060, L + .0050), (0, L + .0058)], st, 40); core.data.transform(Matrix.Translation((0, -L, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')); s.o = [th, core]; dk = M_('dark', (.03, .03, .03), .8); s.o += [bx('sl1', (0, .0062, 0), (.0100, .0022, .0018), dk), bx('sl2', (0, .0062, 0), (.0018, .0022, .0100), dk)]
        br = M_('brk', (.75, .74, .70), .4, coat=.3); s.br = [bx('b1', (0, -.0022, -.03), (.030, .003, .12), br, .001), bx('b2', (0, .058, -.0885), (.030, .125, .003), br, .001)]; s.sh = [bx('sh', (0, .13, -.076), (.62, .26, .022), wood('shw', (.22, .11, .05), (.40, .23, .12), 14.), .002)]; hole = lathe('hole', [(0, 0), (.0042, 0), (.0042, .0004), (0, .0004)], dk, 24); hole.data.transform(Matrix.Rotation(-math.pi / 2, 4, 'X')); sky(40, 38, .11); s.L, s.lead = L, lead
    def x(s, t): return min(.062 + max(0, t - 9.05) * .9, .00012 * max(0, t - 1.2) ** 3.02) if t < 9.05 else .062 + (t - 9.05) * .5
    def key(s, t, fr):
        u = s.x(t); w = u / s.lead * 2 * math.pi; tip = min(1, u / .058); dz = -2.2 * max(0, t - 9.05) ** 2
        for o in s.o: o.location = (0, u + .003, dz); o.rotation_euler = (0, -w, 0); o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
        for o in s.br + s.sh: o.location = (0, max(0, u) * .9, dz); o.rotation_euler = (-math.radians(5) * tip, 0, 0); o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_euler', frame=fr)
    def put(s, t, sp): pass
class Yarn:
    def __init__(s, _):
        s.T = T = Take('yarn'); g = np.random.default_rng(2); s.f = []; n = max(int(q[1:].split('_')[0]) for q in T.ix if q[0] == 'f' and '_' in q) + 1; m, t, b = mat('cotton', rough=.95); b.inputs['Sheen Weight'].default_value = .6; t.links.new(ramp(t, tone(t), [(0, (.62, .10, .05)), (1, (.86, .24, .13))]), b.inputs['Base Color']); s.ix = np.array([[T.ix[f'f{i}_{j}'] for j in range(7)] for i in range(n)]); s.k = 10; s.n = n; r = 13; N = n * r * s.k; q = np.arange(N).reshape(n, r, s.k); nx = np.roll(q, -1, 2); F = np.stack([q[:, :-1], nx[:, :-1], nx[:, 1:], q[:, 1:]], -1).reshape(-1, 4); s.o = mesh('yarn', np.zeros((N, 3)), F, m, True); attr(s.o, 'tone', np.repeat(g.random(n), r * s.k)); s.rad = np.repeat(g.uniform(.80, 1.12, n) * .0125, r); w, t2, b2 = mat('bk', rough=.9); t2.links.new(ramp(t2, noise(t2, .7, 3.), [(.3, (.10, .20, .24)), (.7, (.20, .34, .38))]), b2.inputs['Base Color']); bx('w', (0, -3.2, 1), (14, .1, 9), w); sky(42, 38, .11)
        s.L = np.linalg.norm(T.X[0][s.ix[0, 1]] - T.X[0][s.ix[0, 0]])
    def verts(s, t):
        X, Q = s.T.at(t, s.ix.ravel()); X = X.reshape(s.n, 7, 3); d = X[:, -1] - X[:, -2]; P = np.concatenate([X, (X[:, -1] + d)[:, None]], 1); u = np.linspace(0, 7, 13); i = np.minimum(u.astype(int), 6); f = (u - i)[None, :, None]; p0, p1, p2, p3 = P[:, np.maximum(i - 1, 0)], P[:, i], P[:, i + 1], P[:, np.minimum(i + 2, 7)]; C = .5 * (2 * p1 + (p2 - p0) * f + (2 * p0 - 5 * p1 + 4 * p2 - p3) * f ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * f ** 3); T_ = np.gradient(C, axis=1); T_ /= np.linalg.norm(T_, axis=-1, keepdims=True); a = np.cross(T_, [0, .3, 1.]); a /= np.linalg.norm(a, axis=-1, keepdims=True); b = np.cross(T_, a); th = np.arange(s.k) * 2 * np.pi / s.k; rad = s.rad.reshape(s.n, 13) * np.r_[.35, np.ones(11), .35]; return (C[:, :, None] + rad[..., None, None] * (np.cos(th)[None, None, :, None] * a[:, :, None] + np.sin(th)[None, None, :, None] * b[:, :, None])).reshape(-1, 3)
    def key(s, t, fr): pass
    def put(s, t, sp): a, b = s.verts(t), s.verts(t + .004); setco(s.o, a); attr(s.o, 'velocity', (b - a) / .004 * sp * 12, 'FLOAT_VECTOR')
class Shirt:   # a shirt made of 60,000 loose fibres on a hanger; each one falls with weight and air drag
    def __init__(s, _):
        s.T = None; S_ = skin(); v, f, z, arm = S_['v'], S_['f'], S_['rest'][:, 2], S_['arm']; g = np.random.default_rng(1); ok = ((arm < .5) & (z > .93) & (z < 1.475)) | ((arm >= .5) & (z > 1.13)); f = f[ok[f].all(1)]; v = v * [1.22, 1.25, 1.05]; A = v[f]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); N = 60000; i = g.choice(len(f), N, p=ar / ar.sum()); a, b = g.random((2, N)); q = a + b > 1; a[q], b[q] = 1 - a[q], 1 - b[q]; T = A[i]; s.P = T[:, 0] + a[:, None] * (T[:, 1] - T[:, 0]) + b[:, None] * (T[:, 2] - T[:, 0]); nr = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); nr /= np.linalg.norm(nr, axis=1, keepdims=True); s.P += nr * g.uniform(.004, .009, (N, 1)); h = np.cross(nr, [0, 0, 1.]); h /= np.linalg.norm(h, axis=1, keepdims=True) + 1e-9; w = g.random(N) < .5; d = np.where(w[:, None], h, np.cross(nr, h)); d += g.normal(0, .06, d.shape); d /= np.linalg.norm(d, axis=1, keepdims=True); s.y = np.arctan2(d[:, 1], d[:, 0]); s.p = np.arcsin(np.clip(-d[:, 2], -1, 1)); s.vt = g.uniform(.45, 1.15, N); s.ph = g.uniform(0, 6.28, (N, 3)); s.sp_ = g.normal(0, 1, (N, 2)); s.t0 = np.maximum(0, .55 * (s.P[:, 2] - .95) / .55 + g.uniform(-.1, .35, N)) * .9; s.w = g.normal(0, 2.4, (N, 2)); s.pile = g.random(N)
        m, t, b = mat('fib', rough=.95); t.links.new(ramp(t, nd(t, 'ShaderNodeObjectInfo').outputs['Random'], [(0, (.60, .08, .04)), (1, (.88, .20, .10))]), b.inputs['Base Color']); th = np.linspace(0, 2 * np.pi, 5, endpoint=False); xs = np.linspace(-.5, .5, 5); V = np.concatenate([np.stack([np.full(5, x), .03 * np.cos(th) + .10 * (x * x - .1), .03 * np.sin(th)], 1) for x in xs]); q = np.arange(20).reshape(4, 5); r = np.roll(q, -1, 1); F = np.stack([q, r, r + 5, q + 5], -1).reshape(-1, 4); s.I = instancer('fib', hidden([(V, F, m, None)], 'fibs')); s.N = N; s.sz = np.stack([g.uniform(.030, .046, N), np.full(N, .046), np.full(N, .046)], 1)
        c = M_('chrome', (.6, .6, .6), .25, metal=1.); hg = wood('hang', (.45, .27, .13), (.66, .44, .24), 12.)
        for sx in (-1, 1): L = .30; o = bx('hg', (0, 0, 0), (L, .012, .022), hg, .005); o.location = (sx * L / 2 * .96, 0, 1.50 * 1.05 - .058); o.rotation_euler = (0, sx * math.radians(17), 0)
        cv = [(0, 1.535), (0, 1.60)] + [(.028 * math.cos(a) , 1.635 + .028 * math.sin(a)) for a in np.linspace(-1.5, 3.3, 14)]; [setattr(o, 'location', o.location) for o in ()]
        for (x0, z0), (x1, z1) in zip(cv, cv[1:]): dd = math.hypot(x1 - x0, z1 - z0); o = lathe('hk', [(0, 0), (.0025, 0), (.0025, dd), (0, dd)], c, 10); o.location = (x0, 0, z0); o.rotation_euler = (0, math.atan2(x1 - x0, z1 - z0), 0)
        o = lathe('rail', [(0, 0), (.0125, 0), (.0125, 5), (0, 5)], c, 24); o.location = (-2.5, 0, 1.649); o.rotation_euler = (0, math.pi / 2, 0); bx('w', (0, -1.4, 1.5), (9, .1, 5), M_('wall', (.50, .60, .58), .9)); bx('fl', (0, 1.5, -.05), (9, 6, .1), wood('floor', (.26, .13, .06), (.50, .29, .15), 5., .28, planks=.13)); sky(44, 38, .11)
    def key(s, t, fr): pass
    def put(s, t, sp):
        u = np.maximum(0, t - s.t0); tau = s.vt / 9.81; fall = s.vt * (u - tau * (1 - np.exp(-u / tau))); H = s.P[:, 2] - .008 - .035 * s.pile * np.exp(-(s.P[:, 0] / .35) ** 2 * 1.5); fz = np.minimum(fall, H); k = fz / H; dr = np.minimum(u, H / s.vt + tau); X = s.P.copy(); X[:, 2] -= fz; g = (1 - np.exp(-dr * 1.2))[:, None]; X[:, :2] += g * (s.sp_ * [.10, .09] + .05 * np.sin(s.ph[:, :2] + dr[:, None] * 2.2)); lie = np.clip((k - .97) / .03, 0, 1); pts(s.I, X, np.stack([0 * u, (s.p + s.w[:, 0] * dr) * (1 - lie), s.y + s.w[:, 1] * dr], 1), s.sz, np.zeros(s.N, int))
class Hang:
    def __init__(s, _): s.T = T = Take('hang'); s.S = Set(T); bx('w', (0, -.06, 1.4), (6, .1, 4), M_('wall', (.50, .60, .58), .9)); bx('tb', (.55, .25, 1.17), (.9, .56, .04), wood('shw', (.22, .11, .05), (.40, .23, .12), 9.), .008); br = M_('brass', (.7, .48, .15), .25, metal=1.); bx('pb', (0, -.002, 1.63), (.03, .008, .075), br, .003); C = np.array([(0, 0, 1.62), (0, .045, 1.6155), (0, .056, 1.618), (0, .062, 1.628), (0, .063, 1.645)]); [(lambda o, a, b: (setattr(o, 'location', a), setattr(o, 'rotation_mode', 'QUATERNION'), setattr(o, 'rotation_quaternion', Vector(b - a).to_track_quat('Z', 'Y'))))(lathe('pg', [(0, 0), (.0058, 0), (.0058, np.linalg.norm(b - a)), (0, np.linalg.norm(b - a))], br, 20), a, b) for a, b in zip(C, C[1:])]; q = ball(.0085, br); q.location = C[-1]; [setattr(ball(.0058, br), 'location', c) for c in C[1:-1]]; bx('fr', (-.55, -.005, 1.75), (.42, .02, .55), M_('trim', (.80, .78, .72), .5), .006); bx('pc', (-.55, .008, 1.75), (.36, .01, .49), M_('pc', (.10, .32, .40), .8)); sky(44, 38, .11)
    def key(s, t, fr): s.S.key(t, fr)
    def put(s, t, sp): pass
