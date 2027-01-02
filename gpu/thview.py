"""Draws stages 1, 3, 4, 5 of long-form #19 (gpu/thsim.py).   blender-env python gpu/thview.py SCENE OUT PCT SPP 'f|ex,ey,ez:tx,ty,tz:FOV[:z]' ..   f = saved moment (may lie between two); a last field z > 0: eye and target travel with the hammer's height by that share"""
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); R_ = H_ + '/../'; sys.path[:0] = [H_, R_ + 'blender', R_ + 'long/no-friction']; os.chdir(R_)
import numpy as np, bpy; from mathutils import Matrix, Vector; from bkit import *; from bview import solid2, flat, trees, haze, vdb; from models import M_, bx; import cview as CV, build as B, fview as FV, herocar as HC
RUNES = (((0, 0, 0, 1), (0, 1, .4, .75), (0, .7, .4, .45)), ((0, 0, 0, 1), (.42, 0, .42, 1), (0, .62, .42, .38)), ((0, 0, .25, 1), (.25, 1, .5, 0)), ((.05, 0, .05, 1), (.05, .9, .45, .62), (.45, .62, .05, .36)), ((.22, 0, .22, 1), (0, .72, .22, 1), (.44, .72, .22, 1)), ((0, 0, 0, 1), (0, 1, .42, .72), (.42, .72, 0, .5), (0, .5, .42, 0)))
def hammer(s=1., glow=.0):      # our own Norse war hammer: head 50 x 28 x 28 cm of dark steel, its middle at the origin, worn bronze bands, runes, handle bound in leather, a ring at the end
    g = bpy.data.objects.new('hammer', None); link(g); st = M_('hsteel', (.20, .205, .215), .34, metal=1.); ed = M_('hedge', (.46, .46, .47), .28, metal=1.); br = M_('hbronze', (.46, .25, .075), .32, metal=1.); le = solid2('hleather', (.075, .032, .014), .03); dk = M_('hdark', (.05, .05, .055), .5, metal=.8); ru, t, b = mat('hrune', (.10, .13, .16), .4, emit=1.); b.inputs['Emission Color'].default_value = (.35, .65, 1., 1); b.inputs['Emission Strength'].default_value = glow; o = []
    bm = bx('hh', (0, 0, 0), (.36, .25, .25), st, .012); o.append(bm)
    for q in (-1, 1): o += [bx('hf', (q * .205, 0, 0), (.09, .28, .28), ed, .022), bx('hb', (q * .145, 0, 0), (.026, .268, .268), br, .006), bx('hb2', (q * .112, 0, 0), (.010, .258, .258), br, .003)]
    for side in (-1, 1):
        for k, R in enumerate(RUNES[:4]):
            for a, c, d, e in R: p, q = np.array([-.092 + k * .050 + a * .075, -.06 + c * .12]), np.array([-.092 + k * .050 + d * .075, -.06 + e * .12]); l = float(np.linalg.norm(q - p)); m = (p + q) / 2; u = bx('hr', (0, 0, 0), (l + .006, .006, .0085), ru, 0); u.location = (m[0] * -side, .1262 * side, m[1]); u.rotation_euler = (0, -math.atan2(q[1] - p[1], (q[0] - p[0]) * -side), 0); o.append(u)
    o += [lathe('hsh', [(.0, .10), (.033, .10), (.030, .5), (.033, .86), (.0, .86)], le, 32), lathe('hco', [(.0, .12), (.05, .12), (.05, .165), (.036, .18), (0, .18)], br, 32), lathe('hpo', [(0, .85), (.04, .85), (.045, .88), (.04, .915), (0, .92)], br, 32)]
    for z in np.arange(.22, .84, .031): w = lathe('hw', [(.0325, -.011), (.0365, 0), (.0325, .011)], le, 24); w.location = (0, 0, z); w.rotation_euler = (.14, .0, 0); o.append(w)
    bpy.ops.mesh.primitive_torus_add(major_radius=.045, minor_radius=.008, location=(0, 0, .962), rotation=(math.pi / 2, 0, 0)); r = bpy.context.object; r.data.materials.append(br); o.append(r)
    for q in o: q.parent = g
    g.scale = (s,) * 3; g.rotation_mode = 'QUATERNION'; return g, b.inputs['Emission Strength']
def carcopies(n, cols=((.02, .10, .42), (.66, .66, .65), (.60, .30, .02), (.42, .02, .02), (.05, .20, .08), (.12, .12, .13), (.42, .40, .36), (.70, .55, .08))):      # the detailed car as n rigid copies, middle of the body at the origin
    import shview as SV; body, wh = HC.car(); parts = [q for q in bpy.data.objects if q.type == 'MESH' and any(m and m.name.startswith('hc_') for m in q.data.materials)]; bpy.context.view_layer.update(); O = []
    for i in range(n):
        e = bpy.data.objects.new(f'car{i}', None); link(e); e.rotation_mode = 'QUATERNION'; p = SV.paint(f'tc{i}', cols[i % len(cols)], 1.)
        for q in parts: d = q.data.copy(); [d.materials.__setitem__(k, p) for k, m in enumerate(d.materials) if m and m.name == 'hc_paint']; c = link(bpy.data.objects.new('cc', d)); c.parent = e; M = q.matrix_world.copy(); c.matrix_parent_inverse = Matrix(); c.matrix_basis = Matrix.Translation((0, 0, -.72)) @ M
        O.append(e)
    for q in [body, *wh, *parts]: q.hide_render = True; q.location = (0, 0, -500)
    return O
def s_table():
    k = FV.SETS['house'](); boxes('slabs', [(x * .9 + .45 * (j % 2), j * .9, -.03 + .004 * ((x * 7 + j * 5) % 3)) for x in range(-4, 5) for j in range(-4, 5)], [(.885, .885, .08)] * 81, solid2('patio', (.40, .37, .33), .35)); [bpy.data.objects.remove(q) for q in list(bpy.data.objects) if q.name.startswith(('road', 'walk'))]; P = k['pal']; P.update(stud=CV.grainy('deckleg', (.46, .30, .16)), floor=CV.grainy('deckb', (.36, .22, .12)), white=mat('china', (.82, .82, .80), .15, coat=.6)[0], soft=solid2('cake', (.52, .30, .13), .03)); return dict(pal=P, haze=900., dust=(.62, .57, .48))
def rock(nm, x0, x1, side, m, seed, top=32.6, deep=34., W=420.):      # one wall of the gorge: a rough cliff that steps outwards on its way down
    r = np.random.default_rng(seed); ny, nz = 420, 60; y = np.linspace(-W, W, ny); u = np.linspace(0, 1, nz); from scipy.ndimage import gaussian_filter as gf; n = sum(gf(r.normal(0, 1, (ny, nz)), s, mode='reflect') * s * a for s, a in ((1, 1.1), (3, 2.2), (8, 4.), (20, 7.))); n -= n[:, :1] * 0; led = np.floor(u * 7 + .8 * gf(r.normal(0, 1, (ny, nz)), 10) * 10) / 7; X = (led * .5 + u * .5) * 11 + n * np.minimum(1, u * 5) * .8; Y, Z = np.meshgrid(y, top - u * deep, indexing='ij'); edge = x0 + 9 * (gf(r.normal(0, 1, ny), 26) * 9) * np.clip((np.abs(y) - 12) / 50, 0, 1); V = np.stack([side * (edge[:, None] - X), Y, Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(ny - 1), np.arange(nz - 1), indexing='ij'); a = (i * nz + j).ravel(); F = np.c_[a, a + nz, a + nz + 1, a + 1]; mesh(nm, V, F if side > 0 else F[:, ::-1], m, True)
    T = np.r_[np.c_[side * edge, y, np.full(ny, top)], np.c_[np.full(ny, side * x1), y, np.full(ny, top)]]; i = np.arange(ny - 1); return T, np.c_[i, i + 1, i + 1 + ny, i + ny]
EF = [None]
def ROCKV(q, m):      # the far ends of the gorge: the same kind of cliff, turned across it
    rock(f'tmp{q}', 395., 9000., q, m, 20 + q, W=90.); o = bpy.data.objects[f'tmp{q}']; V = np.array([v.co for v in o.data.vertices]); EF[0] = np.array([f.vertices[:] for f in o.data.polygons]); bpy.data.objects.remove(o); return V
def s_bridge():
    r = np.random.default_rng(3); sky(36, 205, .085); rm = solid2('cliff', (.33, .25, .19), 2.5); gr = solid2('turf', (.085, .115, .035), 9.); flat('bed', solid2('bed', (.30, .27, .22), 2.2), -60, -9000, 60, 9000, 0.); flat('brook', mat('brook', (.03, .07, .075), .07, spec=.6)[0], -9, -9000, 9, 9000, .12)
    [flat(f'end{q}', gr, -9000, min(q * 418, q * 30000), 9000, max(q * 418, q * 30000), 32.5) for q in (-1, 1)]; [mesh(f'endw{q}', (lambda V: V[:, [1, 0, 2]] * [1, 1, 1])(ROCKV(q, rm)), EF[0], rm, True) for q in (-1, 1)]
    for s in (-1, 1): T, F = rock(f'cl{s}', 47.2, 9000., s, rm, 5 + s); mesh(f'top{s}', T, F if s > 0 else F[:, ::-1], gr); flat(f'rd{s}', solid2('road', (.075, .075, .08), .8), min(s * 48.2, s * 3000), -4.6, max(s * 48.2, s * 3000), 4.6, 34.68); flat(f'em{s}', gr, min(s * 48.2, s * 3000), -9, max(s * 48.2, s * 3000), 9, 34.55); boxes(f'ab{s}', [(s * 52.5, 0, 31.)], [(8.6, 13, 7.1)], solid2('abut', (.42, .40, .37), 1.2)); flat(f'lnn{s}', mat('lnn', (.65, .5, .08), .7)[0], min(s * 48.2, s * 900), -.1, max(s * 48.2, s * 900), .1, 34.7)
    trees([(s * (70 + 260 * r.random() ** 1.3), (1 if r.random() < .5 else -1) * (16 + 330 * r.random()), r.uniform(7, 15), 32.5) for s in (-1, 1) for _ in range(520)] + [(r.uniform(-52, 52), q * (385 - 250 * r.random() ** 2.2), r.uniform(6, 12), .1) for q in (-1, 1) for _ in range(170) if True], r); P = CV.palette(); P.update(steel=solid2('girder', (.13, .24, .17), .9), slab=solid2('deckc', (.22, .215, .205), 1.3), brick=solid2('bearing', (.40, .38, .35), .5), sheet=mat('rail', (.55, .57, .58), .35, .9)[0]); return dict(pal=P, haze=2600., dust=(.55, .50, .42))
def s_tower(): FV.OPEN[0] = 60; return FV.SETS['tower']()
def s_street():
    r = np.random.default_rng(4); sky(34, 215, .085); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('road', solid2('road', (.075, .075, .08), .8), -5.4, -900, 5.4, 900, .012); [flat(f'walk{s}', solid2('walk', (.42, .41, .39), .7), s * 7.0 - 1.4, -900, s * 7.0 + 1.4, 900, .02) for s in (-1, 1)]; boxes('dash', [(0, y, .016) for y in np.arange(-300, 300, 9.)], [(.14, 3.6, .006)] * len(np.arange(-300, 300, 9.)), mat('ln', (.72, .72, .68), .7)[0]); trees([(s * (24 + 5 * r.random()), y, r.uniform(7, 11)) for y in range(-200, 200, 11) for s in (-1, 1)], r); return dict(pal=CV.palette((.80, .74, .58), (.20, .085, .06)), haze=900., dust=(.58, .44, .36))
class Show:
    dust = FV.Show.dust
    def __init__(S, name, run=None):
        S.k = name; S.d = 'out/th/' + (run or name); S.G = dict(np.load(S.d + '/geo.npz')); S.c = int(S.G['car']); S.cars = S.G['cars']; S.K = globals()['s_' + name](); S.P = CV.Parts(S.G, S.K['pal'], skip=(S.c, *S.cars)); S.K.get('haze') and haze(S.K['haze']); S.N = len([q for q in os.listdir(S.d) if q[:4].isdigit()]); S.slow = 1.; S.ham, S.glow = hammer(); S.C = carcopies(len(S.cars)) if len(S.cars) else []; S.tm = np.r_[0, np.cumsum(1 / 30 / S.G['plan'])]; S.L = {}
        FV_ = FV.Show.__init__; S.vo = None; S.nk = 0; v = S.dm = bpy.data.materials.new('dustv'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumePrincipled'); a = nd(t, 'ShaderNodeAttribute', attribute_name='density'); k = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); k.inputs[1].default_value = 57. * S.K.get('dk', 1.); t.links.new(a.outputs['Fac'], k.inputs[0]); t.links.new(k.outputs[0], p.inputs['Density']); p.inputs['Density Attribute'].default_value = ''; p.inputs['Color'].default_value = (*np.clip(np.array(S.K.get('dust', (.55, .52, .47))) ** .35, 0, .95), 1); p.inputs['Anisotropy'].default_value = .3; t.links.new(p.outputs[0], o.inputs['Volume'])
    def ld(S, i):
        i = min(max(i, 0), S.N - 1)
        if i not in S.L: len(S.L) > 5 and S.L.clear(); S.L[i] = dict(np.load(f'{S.d}/{i:04d}.npz'))
        return S.L[i]
    def at(S, f):
        f = min(max(f, 0.), S.N - 1.); i = int(f); u = f - i; a = S.ld(i)
        if u < 1e-3: return a['x'], a['q'], a['car'], a['cq']
        b = S.ld(i + 1); mix = lambda p, q: (lambda s: s / np.linalg.norm(s, axis=-1, keepdims=True))(p * (1 - u) + q * np.sign((p * q).sum(-1, keepdims=True)) * u); return a['x'] * (1 - u) + b['x'] * u, mix(a['q'], b['q']), a['car'] * (1 - u) + b['car'] * u, mix(a['cq'], b['cq'])
    def pose(S, f, rate, glow=0.):
        A, M, Z = [S.at(f + e * rate) for e in (-.5, 0, .5)]; S.P.set(M[0], M[1], M[0] + (Z[0] - A[0]), M[1]); d = lambda o, i: [(setattr(o, 'location', tuple(p)), setattr(o, 'rotation_quaternion', (q[3], q[0], q[1], q[2])), o.keyframe_insert('location', frame=g), o.keyframe_insert('rotation_quaternion', frame=g)) for g, (p, q) in ((0, i(A)), (1, i(M)), (2, i(Z)))]; d(S.ham, lambda w: (w[2], w[3])); [d(o, lambda w, k=k: (w[0][k], w[1][k])) for o, k in zip(S.C, S.cars)]
        for o in (S.ham, *S.C): FV.lin(o)
        S.trees(f, rate) if S.k == 'street' else None; S.glow.default_value = glow; g = min(max(f, 0), S.N - 2); S.dust(int(g), g - int(g)); return M[2]
    def trees(S, f, rate):      # trees the hammer pulls on harder than half their own weight come out of the ground crown first and fall to the ball like everything else: r'' = -GM / r^2
        H = np.array([0., 0., 6.5])
        if not hasattr(S, 'tr'):
            S.tr = []; g = {}; r = np.random.default_rng(3); soil = solid2('soil', (.055, .035, .022), .9); [g.setdefault(tuple(np.round(o.location, 3)), []).append(o) for o in bpy.data.objects if o.name.startswith(('crown', 'trunk'))]
            for loc, O_ in g.items():
                B_ = np.array(loc); h = O_[0].scale[0]; C = B_ + [0, 0, .55 * h]; d = np.linalg.norm(C - H)
                if 6674. / d ** 2 < 5.: continue
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.); k = bpy.context.object; V = np.array([v.co for v in k.data.vertices]); V = V * (1 + .22 * np.sin(V @ r.normal(0, 4, (3, 4)) + r.uniform(0, 6, 4)).mean(1, keepdims=True) * 2) * [.085, .085, .035]; k.data.vertices.foreach_set('co', V.astype('f4').ravel()); k.data.materials.append(soil); k.scale = (h,) * 3
                wait = .25 + 1.1 * (1 - 6674. / d ** 2 / 14.) + r.uniform(0, .25); t, x, v, T, X_ = 0., d, 0., [0.], [d]; end = 4.6 + .62 * h * r.uniform(.8, 1.)
                while x > end: v += 6674. / x ** 2 / 240; x -= v / 240; t += 1 / 240; T.append(t); X_.append(x)
                S.tr.append((O_ + [k], B_, C, h, d, max(.1, wait), np.array(T), np.array(X_), r.uniform(0, 6.28)))
        for O_, B_, C, h, d, wait, T, X_, ro in S.tr:
            for o in O_: o.animation_data_clear(); o.rotation_mode = 'QUATERNION'
            for g, e in ((0, -.5), (1, 0), (2, .5)):
                t = (f + e * rate) / 45; u = (H - C) / d; a = np.clip(t / (wait + .5 * T[-1]), 0, 1) ** 2; x = np.interp(t - wait, T, X_); up = Vector((0, 0, 1)); q = up.rotation_difference(Vector(u)); q = Vector((0, 0, 1)).rotation_difference(Vector(u)).__class__().slerp(q, float(a)); c = H - u * x; p = c - np.array(q @ up) * .55 * h * 1.
                for o in O_: o.rotation_quaternion = q; o.location = tuple(p); o.keyframe_insert('location', frame=g); o.keyframe_insert('rotation_quaternion', frame=g)
            for o in O_: FV.lin(o)
    def cam(S, co, c, h, h1=None):      # h = where the hammer is
        e, t, v, *z = c.split(':'); z = float(z[0]) if z else 0.; e, t = [np.array([float(q) for q in s.split(',')]) for s in (e, t)]; co.animation_data_clear(); o = np.array([0, 0, h[2] * z]); co.location = e + o; co.rotation_mode = 'XYZ'; co.rotation_euler = (Vector(t + o) - Vector(e + o)).to_track_quat('-Z', 'Y').to_euler(); co.data.sensor_fit = 'HORIZONTAL'; co.data.angle = math.radians(float(v))
        if z and h1 is not None: [(setattr(co, 'location', e + o + np.array([0, 0, h1 * z * k])), co.keyframe_insert('location', frame=f)) for f, k in ((0, -.5), (1, 0), (2, .5))]; FV.lin(co)
class Car(FV.Parked):      # stage 2, gpu/thcar.py
    def __init__(S, name='car', run=None): FV.ROOT = 'out/th'; FV.Parked.__init__(S, run or name); S.rip = 1.1; [setattr(o, 'location', (0, 0, -500)) for o in [S.car, *S.wh]]; S.ham, S.glow = hammer(); S.N = S.last() + 1
    def bend(S, k, x):      # a car nobody touches must look untouched: what the mapping loses at rest is added back
        if not hasattr(S, 'co_'): S.co_ = {}
        if k not in S.co_: S.co_[k] = S.C[k][6] - FV.Parked.bend(S, k, S.R0)
        return FV.Parked.bend(S, k, x) + S.co_[k]
    def pose(S, f, rate, glow=0.):
        S.draw(S.nodes(f)[0], S.nodes(f + 1)[0], min(max(f, 0.), S.last())); S.ham.animation_data_clear(); L = lambda t: (lambda t, i: np.load(f'{S.d}/{i:04d}.npz')['car'] * (1 - t + i) + np.load(f'{S.d}/{min(i + 1, S.last()):04d}.npz')['car'] * (t - i))(min(max(t, 0.), S.last()), int(min(max(t, 0.), S.last()))); h = L(f)
        for k, e in ((0, -.5), (1, 0), (2, .5)): S.ham.location = tuple(L(f + e * rate)); S.ham.keyframe_insert('location', frame=k)
        FV.lin(S.ham); S.glow.default_value = glow; return h
Car.cam = Show.cam
def make(n): r = os.environ.get('AS'); return Car(run=r) if n == 'car' else Show(n, r)
def begin(pct, spp): sc, co = CV.start(pct, spp); sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; co.data.clip_start = .05; co.data.clip_end = 40000; return sc, co
if __name__ == '__main__':
    n, out, pct, spp = sys.argv[1:5]; sc, co = begin(pct, spp); t0 = time.time(); S = make(n); print('built', round(time.time() - t0), flush=True)
    for j, a in enumerate(sys.argv[5:]): f, c = a.split('|'); t0 = time.time(); h = S.pose(float(f), 1., 3.); S.cam(co, c, h); sc.frame_set(1); sc.render.filepath = os.path.abspath(f'{out}{j}.jpg'); bpy.ops.render.render(write_still=True); print('SAVED', j, round(time.time() - t0, 1), flush=True)
