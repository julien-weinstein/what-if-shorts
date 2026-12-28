# Draw #196.   python cview.py ROOT SCENE OUT f0,f1.. PCT SPP eye:tgt:fov ..   ; used as a module by cfilm.py. Frames are 1080 x 1920.
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy, warp as wp; from bkit import *; from bview import solid2, flat, grass, trees, haze; import build as B, cola_sim as C, foam as FM
from mathutils import Matrix
def start(pct, spp, bounces=8):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(int(pct), int(spp), bounces=bounces, blur=.5); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 94; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; c = sc.cycles; c.transmission_bounces = 8; c.transparent_max_bounces = 16; c.volume_biased = True; return sc, co
# ---- materials of buildings; 'rest' = place on the part (m, grain along x), 'pid' = random per part
def grainy(name, col, w=.16, rough=.75, paint=None, dirt=.25):
    m, t, b = mat(name, col, rough, spec=.3); a = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); mp = nd(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.06, 1., 1.); t.links.new(a.outputs['Vector'], mp.inputs[0]); n = nd(t, 'ShaderNodeTexNoise', i_Scale=90., i_Detail=8., i_Roughness=.65, i_Distortion=.6); t.links.new(mp.outputs[0], n.inputs['Vector']); c = np.array(col); g = ramp(t, n.outputs[0], [(.32, tuple(c * .55)), (.52, tuple(c)), (.7, tuple(np.minimum(1, c * 1.3)))])
    p = nd(t, 'ShaderNodeAttribute', attribute_name='pid'); hs = nd(t, 'ShaderNodeHueSaturation'); mr = nd(t, 'ShaderNodeMapRange'); mr.inputs['To Min'].default_value = .95 if paint else .78; mr.inputs['To Max'].default_value = 1.03 if paint else 1.15; t.links.new(p.outputs['Fac'], mr.inputs[0]); t.links.new(mr.outputs[0], hs.inputs['Value']); src = g
    if paint:      # painted on the outside face, raw wood where it broke and on the back
        f = nd(t, 'ShaderNodeAttribute', attribute_name='face'); mx = nd(t, 'ShaderNodeMix', data_type='RGBA'); t.links.new(f.outputs['Fac'], mx.inputs[0]); t.links.new(g, mx.inputs[6]); q = nd(t, 'ShaderNodeTexNoise', i_Scale=2.5, i_Detail=9., i_Roughness=.7); t.links.new(a.outputs['Vector'], q.inputs['Vector']); pc = np.array(paint); t.links.new(ramp(t, q.outputs[0], [(.3, tuple(pc * (1 - dirt))), (.65, tuple(pc))]), mx.inputs[7]); src = mx.outputs[2]
    t.links.new(src, hs.inputs['Color']); t.links.new(hs.outputs[0], b.inputs['Base Color']); bump(t, b, n.outputs[0], .35, .002); return m
def glassy(): m, t, b = mat('pane', (.55, .62, .62), .02, spec=.9); b.inputs['Alpha'].default_value = .38; return m
def palette(paint=(.62, .70, .72), roof=(.13, .12, .125)):
    w = (.58, .39, .20); r = solid2('roofm', roof, .12); br = solid2('brickm', (.36, .11, .06), .15); return dict(stud=grainy('studm', w), board=grainy('boardm', w, paint=paint), roof=r, glass=glassy(), brick=br, plaster=solid2('plast', (.72, .70, .66), .5), steel=mat('steelm', (.45, .46, .48), .35, 1.)[0], sheet=mat('sheetm', (.55, .57, .6), .3, 1.)[0], soft=solid2('softm', (.10, .22, .34), .1), white=mat('whitem', (.78, .78, .76), .3)[0], floor=grainy('floorm', (.40, .24, .12)), body=mat('bodym', (.5, .02, .02), .3)[0])
class Parts:      # everything a build.py world is made of, as one mesh whose points move
    def __init__(S, G, M, skip=(), name='parts', keep=None):
        po, P, T, mt = G['po'], G['poly'], G['T'], G['mat']; r = np.random.default_rng(4); V, own, F, FM_, REST, FACE_, PID = [], [], [], [], [], [], []; o = 0; MM = [M.get(n, M['white']) for n in B.NAMES]
        for i in range(len(T)):
            if i in skip or (keep is not None and not keep[i]): continue
            p = P[po[i]:po[i + 1]]; k = len(p); t = T[i] / 2; j = np.arange(k); q = np.roll(j, -1); a = np.c_[p, np.full(k, t)]; b = np.c_[p, np.full(k, -t)]; side = np.stack([b, b[q], a[q], a], 1).reshape(-1, 3); V += [a, b[::-1], side]; own.append(np.full(6 * k, i)); F += [o + j, o + k + j, *(o + 2 * k + 4 * u + np.arange(4) for u in range(k))]; FM_ += [mt[i]] * (k + 2); u0 = np.append(G['uv0'][i], 0) + [0, 0, r.uniform(0, 50)] + np.array([r.uniform(0, 30), r.uniform(0, 9), 0]) * 1.; REST.append(np.concatenate([a, b[::-1], side]) + u0); FACE_.append(np.r_[np.ones(k), np.zeros(5 * k)]); PID.append(np.full(6 * k, r.random())); o += 6 * k
        S.V = np.concatenate(V).astype('f4'); S.own = np.concatenate(own); me = bpy.data.meshes.new(name); me.vertices.add(o); L = np.concatenate(F).astype('i4'); ln = np.array([len(f) for f in F]); me.loops.add(len(L)); me.loops.foreach_set('vertex_index', L); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start', np.r_[0, np.cumsum(ln)[:-1]].astype('i4')); [me.materials.append(m) for m in MM]; me.polygons.foreach_set('material_index', np.array(FM_, 'i4')); S.o = link(bpy.data.objects.new(name, me)); attr(S.o, 'rest', np.concatenate(REST), 'FLOAT_VECTOR'); attr(S.o, 'face', np.concatenate(FACE_)); attr(S.o, 'pid', np.concatenate(PID)); S.set(G['X'], B.m2q(G['R'])); me.update(calc_edges=True); me.validate()
    def co(S, x, q): u, w = q[S.own, :3], q[S.own, 3:]; t = 2 * np.cross(u, S.V); return x[S.own] + S.V + w * t + np.cross(u, t)
    def set(S, x, q, x2=None, q2=None):
        y = S.co(np.asarray(x, 'f4'), np.asarray(q, 'f4')); setco(S.o, y)
        if x2 is not None: attr(S.o, 'velocity', (S.co(np.asarray(x2, 'f4'), np.asarray(q2, 'f4')) - y) * 30., 'FLOAT_VECTOR')
def rigid(P0, p, q): return np.stack([C.rot(q, e) for e in np.eye(3)], 1), p
# ---- the bottle: 2 litre shape, clear plastic, red label, drink inside; local z points from the mouth (z = 0) to the base (z = .33 s)
def bottle(s, name='bot'):
    pr = [(.0109, 0), (.0109, .010), (.0125, .011), (.0125, .015), (.0105, .017), (.0108, .024), (.0165, .036), (.030, .058), (.043, .080), (.051, .100), (.0545, .118), (.055, .130), (.0535, .135), (.0535, .215), (.055, .220), (.0548, .245), (.051, .262), (.0505, .270), (.0545, .285), (.055, .305), (.050, .322), (.036, .3295), (.018, .326), (0, .322)]; p = np.array(pr); z = np.unique(np.concatenate([np.linspace(a, b, 5) for a, b in zip(range(len(p) - 1), range(1, len(p)))])); pr = [(np.interp(u, range(len(p)), p[:, 0]) * s, np.interp(u, range(len(p)), p[:, 1]) * s) for u in z]
    pet, t, b = mat('pet', (.45, .50, .48), .03, spec=.6); b.inputs['Alpha'].default_value = .06; b.inputs['Coat Weight'].default_value = 1.; b.inputs['Coat Roughness'].default_value = .02; E = link(bpy.data.objects.new(name, None)); E.rotation_mode = 'QUATERNION'; o = lathe(name + 'p', pr, pet, 96)
    lab, t, b = mat('label', (.52, .004, .008), .28, coat=.5); g = nd(t, 'ShaderNodeTexCoord'); sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Object'], sp.inputs[0]); mt = lambda op, a, c: (lambda n: ([t.links.new(x, n.inputs[i]) if not isinstance(x, (int, float)) else setattr(n.inputs[i], 'default_value', x) for i, x in enumerate((a, c)) if x is not None], n.outputs[0])[1])(nd(t, 'ShaderNodeMath', operation=op)); an = mt('ARCTAN2', sp.outputs[1], sp.outputs[0]); wv = mt('MULTIPLY', mt('SINE', mt('MULTIPLY', an, 2.), None), .013 * s); d = mt('ABSOLUTE', mt('SUBTRACT', mt('SUBTRACT', sp.outputs[2], .175 * s), wv), None); k = mt('LESS_THAN', d, .0075 * s); mx = nd(t, 'ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (.62, .012, .015, 1); mx.inputs[7].default_value = (.92, .92, .90, 1); t.links.new(k, mx.inputs[0]); t.links.new(mx.outputs[2], b.inputs['Base Color'])
    l = lathe(name + 'l', [(.0541 * s, .1365 * s), (.0541 * s, .2135 * s)], lab, 96); [setattr(x, 'parent', E) for x in (o, l)]; co, t, b = mat('cola', (.028, .006, .002), .06, spec=.6); fm = mat('colaf', (.50, .33, .19), .7)[0]; return dict(E=E, s=s, pr=np.array(pr), cola=co, froth=fm, liq=None, name=name, parts=[o, l])
def fillb(b, frac):      # drink left: sits at the mouth end while thrust or gravity holds it there
    s = b['s']; pr = b['pr'] * [.975, 1]; z = np.linspace(.001 * s, .318 * s, 200); r = np.interp(z, b['pr'][:-6, 1], pr[:-6, 0]); v = np.cumsum(r * r); top = z[min(199, np.searchsorted(v / v[-1], .93 * frac))]; [drop(o) for o in b['liq'] or []]; b['liq'] = None
    if frac < .012: return
    k = z < top; P = [(0, z[0])] + list(zip(r[k], z[k])) + [(0, top)]; L = [lathe(b['name'] + 'c', P, b['cola'], 64)]; R = np.interp(top, z, r); d = min(.03 * s, top * .5); zz = np.linspace(top - d, top + .002 * s, 6); L.append(lathe(b['name'] + 'f', [(0, zz[0])] + [(np.interp(u, z, r) * 1.004, u) for u in zz] + [(0, zz[-1])], b['froth'], 64)); [setattr(o, 'parent', b['E']) for o in L]; b['liq'] = L
def posek(o, P, f, off):      # place with motion for blur; P rows: p, q
    o.animation_data_clear()
    for k, g in ((0, f - 1), (1, f), (2, f + 1)):
        g = min(max(0, g), len(P) - 1); p, q = P[g][:3], P[g][3:7]; o.location = Vector(p) + Vector(C.rot(q, np.array(off))); o.rotation_quaternion = (q[3], q[0], q[1], q[2]); o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_quaternion', frame=k)
    for c in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(x, 'interpolation', 'LINEAR') for x in c.keyframe_points]
# ---- foam: a smooth skin over the thick parts, fine drops for the rest
@wp.kernel
def splat(x: wp.array(dtype=wp.vec3), v: wp.array(dtype=wp.vec3), f: wp.array(dtype=wp.float32), lo: wp.vec3, h: wp.float32, R: wp.float32, g: wp.array3d(dtype=wp.float32), gv: wp.array3d(dtype=wp.vec3), gf: wp.array3d(dtype=wp.float32)):
    n = wp.tid(); p = (x[n] - lo) / h; m = int(wp.ceil(R)); I = int(wp.floor(p[0] + .5)); J = int(wp.floor(p[1] + .5)); K = int(wp.floor(p[2] + .5))
    for i in range(I - m, I + m + 1):
        for j in range(J - m, J + m + 1):
            for k in range(K - m, K + m + 1):
                if i >= 0 and j >= 0 and k >= 0 and i < g.shape[0] and j < g.shape[1] and k < g.shape[2]:
                    q = 1.0 - wp.length_sq(p - wp.vec3(float(i), float(j), float(k))) / (R * R)
                    if q > 0.0: w = q * q * q; wp.atomic_add(g, i, j, k, w); wp.atomic_add(gv, i, j, k, v[n] * w); wp.atomic_add(gf, i, j, k, f[n] * w)
@wp.kernel
def look(x: wp.array(dtype=wp.vec3), lo: wp.vec3, h: wp.float32, g: wp.array3d(dtype=wp.float32), gv: wp.array3d(dtype=wp.vec3), gf: wp.array3d(dtype=wp.float32), a: wp.array(dtype=wp.float32), b: wp.array(dtype=wp.vec3), c: wp.array(dtype=wp.float32)):
    n = wp.tid(); p = (x[n] - lo) / h; i = int(p[0] + .5); j = int(p[1] + .5); k = int(p[2] + .5)
    if i < 0 or j < 0 or k < 0 or i >= g.shape[0] or j >= g.shape[1] or k >= g.shape[2]: a[n] = 0.0; return
    a[n] = g[i, j, k]; w = 1.0 / wp.max(g[i, j, k], 1.0e-6); b[n] = gv[i, j, k] * w; c[n] = gf[i, j, k] * w
def foammat(sc):
    m, t, b = mat('foam', (.72, .52, .33), .55, spec=.35); a = nd(t, 'ShaderNodeAttribute', attribute_name='fo'); t.links.new(ramp(t, a.outputs['Fac'], [(.0, (.10, .035, .012)), (.22, (.24, .11, .045)), (.5, (.56, .36, .19)), (.8, (.80, .62, .42))]), b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value = .35; b.inputs['Subsurface Scale'].default_value = .02 * sc; b.inputs['Subsurface Radius'].default_value = (1., .6, .35); r = nd(t, 'ShaderNodeMapRange'); r.inputs['To Min'].default_value = .06; r.inputs['To Max'].default_value = .6; r.inputs['From Max'].default_value = .5; t.links.new(a.outputs['Fac'], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Roughness']); bump(t, b, noise(t, 55. / sc, 10., .75), .5, .012 * sc); return m
class Foam:
    def __init__(S, d, k): c = C.S[k]; S.d, S.c = d, c; S.h = c['h']; S.g = S.h * .5; S.ps = S.h / c['ppc'] ** (1 / 3); S.sc = {'small': .35, 'person': .8, 'big': 1.2, 'house': 1.2, 'stadium': 14.}[k]; S.m = foammat(S.sc); S.nmax = {'house': 8e6, 'stadium': 14e6}.get(k, 3.2e6); S.cam = None; S.o = S.p = None; S.rng = np.random.default_rng(1)
    def frame(S, f):
        z = np.load(f'{S.d}/{f:04d}.npz'); x, v, fo, ta = z['x'], z['v'].astype('f4'), z['f'].astype('f4') / 255, z['t'].astype('f4'); drop(S.o); drop(S.p); S.o = S.p = None
        if len(x) < 50: return
        dv = 'cuda:0' if wp.is_cuda_available() else 'cpu'; lo = x.min(0) - 4 * S.g; lo[2] = max(lo[2], -4 * S.g); hi = x.max(0) + 4 * S.g; top = S.c['box'][2]; hi[2] = min(hi[2], top + 4 * S.g); n = tuple(int(a) for a in np.ceil((hi - lo) / S.g)); a = lambda q, t: wp.array(q, dtype=t, device=dv); g, gv, gf = wp.zeros(n, dtype=wp.float32, device=dv), wp.zeros(n, dtype=wp.vec3, device=dv), wp.zeros(n, dtype=wp.float32, device=dv); X = a(x, wp.vec3); l = wp.vec3(*map(float, lo)); R = max(1.6, 1.9 * S.ps / S.g); wp.launch(splat, len(x), [X, a(v, wp.vec3), a(fo, wp.float32), l, S.g, R, g, gv, gf], device=dv); full = (S.g / S.ps) ** 3 * 4 * math.pi * R ** 3 * .0508; iso = .42 * full
        def read(y): m = len(y); q = [wp.zeros(m, dtype=t, device=dv) for t in (wp.float32, wp.vec3, wp.float32)]; wp.launch(look, m, [a(y.astype('f4'), wp.vec3), l, S.g, g, gv, gf, *q], device=dv); return [u.numpy() for u in q]
        mc = wp.MarchingCubes(*n); mc.surface(g, iso); V = mc.verts.numpy(); F = mc.indices.numpy().reshape(-1, 3)
        if len(V): V = V * S.g + lo; F = F[:, ::-1]; _, vv, ff = read(V); S.o = mesh('foam', V, F, S.m, True); attr(S.o, 'velocity', vv, 'FLOAT_VECTOR'); attr(S.o, 'fo', ff)
        den = read(x)[0]; k = den < iso * 1.15; y, w, t = x[k], v[k], fo[k]; r = S.rng; m = int(np.clip(S.nmax / max(1, len(y)), 2, 40))
        if S.cam is not None and len(y): u = np.linalg.norm(y - S.cam, axis=1) > 14 * S.ps; y, w, t = y[u], w[u], t[u]      # no giant drops in front of the lens
        if len(y): y = np.repeat(y, m, 0) + (r.normal(0, 1, (len(y) * m, 3)) * S.ps * (.5 + r.exponential(.9, (len(y) * m, 1)))).astype('f4'); y[:, 2] = np.maximum(y[:, 2], .1 * S.ps); rad = S.ps * .62 * m ** (-1 / 3) * np.exp(r.normal(-.45, .45, len(y))); rad = np.where((y[:, 2] < 2.5 * S.ps) & (S.sc < 5), rad * .42, rad); S.p = points('spray', y, np.minimum(rad, S.ps * .5), S.m, np.repeat(w, m, 0)); S.p.data.attributes.new('fo', 'FLOAT', 'POINT').data.foreach_set('value', np.repeat(t, m).astype('f4'))
# ---- places
def neighbours(L, seed=0):      # still copies of the timber house, each with its own colour
    cols = [(.70, .66, .55), (.42, .52, .46), (.66, .42, .34), (.74, .74, .72), (.36, .45, .56)]; rf = [(.13, .12, .125), (.20, .10, .075), (.10, .11, .13)]
    for i, (x, y, yaw, w) in enumerate(L):
        K = B.Kit(seed + i); B.house(K, w, 7., 2.7, inside=False); a = math.radians(yaw); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1.]]); G = dict(X=np.array(K.X) @ R.T + [x, y, 0], R=R @ np.array(K.Q), mat=np.array(K.mat), T=np.array(K.t), poly=np.concatenate(K.poly), po=np.cumsum([0] + [len(p) for p in K.poly]), uv0=np.array(K.uv0)); n = set(bpy.data.materials.keys()); Parts(G, palette(cols[(i + seed) % 5], rf[i % 3]), name=f'nb{i}'); boxes(f'fd{i}', [(x, y, .1)], [(w - .1, 6.9, .2)] if yaw % 180 == 0 else [(6.9, w - .1, .2)], solid2('found', (.4, .39, .37), .5))
def suburb(r, street_y=-17.):
    sky(38, 200, .085); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('road', solid2('road', (.075, .075, .08), .8), -600, street_y - 4, 600, street_y + 4, .012); [flat(f'walk{s}', solid2('walk', (.42, .41, .39), .7), -600, street_y + s * 5.2 - .9, 600, street_y + s * 5.2 + .9, .02) for s in (-1, 1)]; boxes('dash', [(x, street_y, .016) for x in np.arange(-200, 200, 6.)], [(2.5, .14, .006)] * 67, mat('ln', (.72, .72, .68), .7)[0])
def fence(name, a, b, h=1.1, col=(.82, .82, .80)):
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); n = int(L / .16); u = (b - a) / L; P = a + (b - a) * (np.arange(n) + .5)[:, None] / n; sx, sy = (.10, .025) if abs(u[0]) > .5 else (.025, .10); M = grainy('fencew' + name, (.6, .45, .3), paint=None) if col is None else mat('fencep', col, .6)[0]; boxes('fn' + name, [(x, y, h / 2) for x, y in P], [(sx, sy, h * (1 + .0 * i)) for i in range(n)], M); m = (a + b) / 2; boxes('fr' + name, [(m[0], m[1], z) for z in (.3, h - .25)], [(L if abs(u[0]) > .5 else .04, L if abs(u[0]) <= .5 else .04, .08)] * 2, M)
def lawn(R, keep, hmin=.05, hmax=.11, dens=1.):      # real blades: square metres of grass, copied over the ground near the action
    r = np.random.default_rng(6); m, t, b = mat('blade', (.08, .16, .03), .5, spec=.3); t.links.new(ramp(t, tone(t), [(0, (.030, .070, .010)), (.55, (.075, .150, .024)), (.9, (.13, .19, .045)), (1, (.26, .24, .10))]), b.inputs['Base Color']); b.inputs['Subsurface Weight'].default_value = 0.; E = []
    for q in range(4):
        n = int(2600 * dens); p = np.c_[r.uniform(-.5, .5, (n, 2)), np.zeros(n)]; h = r.uniform(hmin, hmax, n)[:, None]; a = r.uniform(0, 2 * np.pi, n); u = np.stack([np.cos(a), np.sin(a), 0 * a], 1); l = np.stack([-u[:, 1], u[:, 0], 0 * a], 1) * r.uniform(-.5, .5, n)[:, None] * h; w = r.uniform(.002, .0042, n)[:, None] / dens ** .5; z = np.array([0, 0, 1.]); V = np.stack([p - u * w, p + u * w, p + l * .45 + z * h * .6 + u * w * .7, p + l * .45 + z * h * .6 - u * w * .7, p + l + z * h], 1).reshape(-1, 3); k = np.arange(n)[:, None] * 5; me = bpy.data.meshes.new('gr'); F = [tuple(x) for x in np.concatenate([k + [0, 1, 2, 3]])] + [tuple(x) for x in k + [3, 2, 4]]; me.from_pydata(V.tolist(), [], F); me.materials.append(m); T = np.repeat(r.random(n), 5).astype('f4'); E.append((me, T))
    c = bpy.data.collections.new('grass'); 
    for i, (me, T) in enumerate(E): o = bpy.data.objects.new(f'gr{i}', me); attr(o, 'tone', T); c.objects.link(o)
    g = np.stack(np.meshgrid(np.arange(-R, R, 1.), np.arange(-R, R, 1.), indexing='ij'), -1).reshape(-1, 2); g = g[(np.hypot(*g.T) < R) & keep(g[:, 0], g[:, 1])]; n = len(g); o = instancer('lawnp', c); pts(o, np.c_[g, np.zeros(n)], np.c_[np.zeros((n, 2)), r.integers(0, 4, n) * np.pi / 2], np.ones(n), r.integers(0, 4, n))
def tile(dx, dy, nx=4, ny=4):      # the same block again and again, to the horizon
    L = [o for o in bpy.context.scene.collection.objects if o.type == 'MESH' and o.name[:2] in ('nb', 'fd', 'cr', 'tr') and not o.name.startswith('trestle')]; R = [o for o in bpy.context.scene.collection.objects if o.name[:4] in ('road', 'walk', 'dash')]
    for j in range(-ny, ny + 1):
        for i in range(-nx, nx + 1):
            for o in (L if (i or j) else []) + (R if j and i == 0 else []): n = o.copy(); n.location = o.location + Vector((i * dx, j * dy, 0)); link(n)
SETS = {}
def sets(f): SETS[f.__name__] = f; return f
offdrive = lambda x, y: ~((np.abs(x) < 4.1) & (y > -12) & (y < 14)) & ((y > -10.8) | (y < -23.8) & (y > -90))
def yard(near=True):
    r = np.random.default_rng(3); suburb(r); neighbours([(-13, 14, 0, 9.0), (3, 17, 0, 8.4), (20, 15, 0, 9.6), (37, 16, 0, 8.4), (-30, 16, 0, 9.), (-14, -31, 180, 9.), (6, -31, 180, 9.6), (26, -31, 180, 8.4)], 1); trees([(x + r.uniform(-2, 2), y + r.uniform(-2, 2), r.uniform(6, 10)) for x, y in ((-5, 25), (12, 27), (29, 26), (-22, 26), (45, 27), (-3, -42), (16, -42), (-24, -42), (36, -42), (11, 9), (-21, 8), (52, 5), (-40, 5), (60, -40), (28, 40), (-10, 44), (8, 50), (-48, 30))], r); tile(90., 78.)
@sets
def small(): yard(); flat('drive', solid2('conc', (.40, .39, .37), .5), -3.2, -11, 3.2, 13, .014); lawn(95, offdrive); return dict(haze=900.)
@sets
def person(): yard(); flat('drive', solid2('conc', (.40, .39, .37), .5), -3.6, -11, 3.6, 13, .014); lawn(95, offdrive); return dict(haze=900.)
@sets
def big(): yard(); flat('drive', solid2('conc', (.40, .39, .37), .5), -3.6, -11, 3.6, 13, .014); lawn(95, offdrive); return dict(haze=900.)
@sets
def house():
    r = np.random.default_rng(3); sky(38, 200, .085); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('road', solid2('road', (.075, .075, .08), .8), -600, -20, 600, -12, .012); neighbours([(-20, 1, 0, 9.0), (20, 0, 0, 8.4), (39, 1, 0, 9.6), (-39, 0, 0, 8.4), (-22, -33, 180, 9.), (0, -33, 180, 9.6), (22, -33, 180, 8.4), (-10, 32, 0, 9.), (12, 33, 0, 9.)], 2); trees([(x, y, r.uniform(6, 10)) for x, y in ((-30, 12), (-10, 16), (11, 17), (30, 13), (50, 14), (-52, 12), (-33, -44), (11, -44), (33, -44), (-11, -45), (0, 46), (-28, 40), (30, 42), (58, -8), (-60, -6))], r); tile(98., 82.); lawn(90, lambda x, y: (y > -11.3) | (y < -20.7)); return dict(haze=900.)
@sets
def stadium():
    sky(32, 205, .085); from bview import ground_city; ground_city((-3300, 3300), (-1500, 4200), lambda x, y: -200 < x < 160 and -190 < y < 130 or abs(x + 26) < 130 and -620 < y < 0 and y > -620, sd=5); flat('park', solid2('parkm', (.10, .10, .105), 4.), -190, -170, 190, 170, -.03); r = np.random.default_rng(9); m, t, b = mat('turf', (.06, .20, .03), .9); g = nd(t, 'ShaderNodeTexCoord'); sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Object'], sp.inputs[0]); w = nd(t, 'ShaderNodeMath', operation='PINGPONG'); w.inputs[1].default_value = 5.5; t.links.new(sp.outputs[0], w.inputs[0]); q = nd(t, 'ShaderNodeMath', operation='GREATER_THAN'); q.inputs[1].default_value = 2.75; t.links.new(w.outputs[0], q.inputs[0]); t.links.new(ramp(t, q.outputs[0], [(0, (.045, .15, .022)), (1, (.075, .22, .035))]), b.inputs['Base Color']); flat('pitch', m, -56, -38, 56, 38, .05); flat('track', solid2('trk', (.38, .12, .07), 3.), -66, -48, 66, 48, .02)
    ln = mat('ln', (.85, .85, .85), .7)[0]; boxes('lines', [(0, 34, .1), (0, -34, .1), (52.5, 0, .1), (-52.5, 0, .1), (0, 0, .1), (36, 0, .1), (-36, 0, .1), *[(s * 44.25, y, .1) for s in (-1, 1) for y in (-20, 20)]], [(105, .4, .06)] * 2 + [(.4, 68, .06)] * 3 + [(.4, 40, .06)] * 2 + [(16.5, .4, .06)] * 4, ln); r = np.random.default_rng(1); cst = solid2('stand', (.46, .45, .43), 3.); SC, SS, SV = [], [], []; n = 44
    def ring(d, z): R = 20 + d; a = np.linspace(0, 2 * np.pi, 200, endpoint=False); return np.stack([np.sign(np.cos(a)) * 42 + R * np.cos(a), np.sign(np.sin(a)) * 24 + R * np.sin(a), np.full(200, z)], 1)
    V = []; 
    for i in range(n): d = i * 50 / n; z = d * .62; V += [ring(d, z), ring(d + 50 / n, z)]
    V += [ring(50, 38.), ring(53, 38.), ring(53, -.4)]; V = np.concatenate(V); i = np.arange(len(V)).reshape(-1, 200); j = np.roll(i, -1, 1); mesh('bowl', V, np.stack([i[:-1], j[:-1], j[1:], i[1:]], -1).reshape(-1, 4), cst)
    for i in range(1, n, 1):
        d = i * 50 / n; P = ring(d + .6, d * .62 + .35); Q = np.roll(P, -1, 0); L = np.linalg.norm(Q - P, axis=1); m = max(1, 1)
        for u in range(3): c = P + (Q - P) * (u + .5) / 3; SC.append(c); SS.append(np.c_[L / 3 * .82]); SV.append(Q - P)
    SC, SS, SV = np.concatenate(SC), np.concatenate(SS)[:, 0], np.concatenate(SV); ang = np.arctan2(SV[:, 1], SV[:, 0]); e = np.stack([np.cos(ang), np.sin(ang), 0 * ang], 1); f = np.stack([-np.sin(ang), np.cos(ang), 0 * ang], 1); k = SS > .3; V = (SC[k, None] + CUBE[None, :, :1] * (SS[k, None, None] * e[k, None]) + CUBE[None, :, 1:2] * .5 * f[k, None] + CUBE[None, :, 2:] * [0, 0, .5]).reshape(-1, 3); st, t, b = mat('seat', (.05, .13, .42), .4); t.links.new(ramp(t, tone(t), [(0, (.04, .10, .34)), (.7, (.06, .16, .48)), (.93, (.75, .75, .75)), (1, (.8, .8, .8))]), b.inputs['Base Color']); o = mesh('seats', V, (FACES[None] + (np.arange(k.sum()) * 8)[:, None, None]).reshape(-1, 4), st); attr(o, 'tone', np.repeat(r.random(k.sum()), 8))
    g = np.array([(x, y) for x in np.arange(-180, 181, 3.) for y in np.concatenate([np.arange(-162, -98, 12.8), np.arange(100, 165, 12.8)]) if r.random() < .72]); n = len(g); boxes('cars', np.c_[g, np.full(n, .65)], np.tile([1.9, 4.5, .8], (n, 1)), [mat(f'car{i}', c, .25, .3, coat=.8)[0] for i, c in enumerate([(.7, .7, .7), (.03, .03, .035), (.35, .02, .02), (.05, .12, .3), (.3, .3, .32)])][0] if False else mat('carm', (.45, .45, .47), .25, .3, coat=.8)[0]); boxes('cabs', np.c_[g, np.full(n, 1.25)], np.tile([1.65, 2.3, .55], (n, 1)), mat('cabm', (.03, .035, .04), .1)[0])
    trees([(x + r.uniform(-3, 3), y, r.uniform(9, 15)) for y in (-178, 176, -93, 94) for x in np.arange(-185, 186, 17.)] + [(x, y + r.uniform(-3, 3), r.uniform(9, 15)) for x in (-196, 196) for y in np.arange(-170, 171, 17.)], r, .6)
    x = [(-72, -52), (72, -52), (-72, 52), (72, 52)]; lm = mat('mast', (.5, .5, .52), .4, 1.)[0]; boxes('mast', [(a * 1.45, b * 1.5, 32) for a, b in x], [(1.6, 1.6, 64)] * 4, lm); boxes('lamp', [(a * 1.45, b * 1.5, 66) for a, b in x], [(11, 11, 6)] * 4, mat('lp', (.8, .8, .78), .3)[0]); return dict(haze=4200.)
class Show:      # one scene: place, bottle or house, foam, crash
    def __init__(S, root, k):
        S.k = k; S.root = root; K = SETS[k](); c = C.S[k]; S.P = np.load(f'{root}/{k}/path.npy'); S.foam = Foam(f'{root}/{k}', k); S.w = S.b = None; s = c['s']; S.L = .33 * s
        if k == 'house':
            S.G = dict(np.load(f'{root}/land/geo.npz')); S.b = None; S.f0 = int(S.G['f0']); body = S.G['mat'] == B.NAMES.index('body'); S.W = Parts(S.G, palette((.86, .72, .34)), keep=~body); S.nb = np.nonzero(body)[0]; z = np.load(f'{root}/land/{S.f0:04d}.npz'); p, q = S.P[S.f0][:3], S.P[S.f0][3:7]; R = np.stack([C.rot(q, e) for e in np.eye(3)], 1); S.rx = (S.G['X'] - p) @ R; S.rR = R.T @ S.G['R']; v, f = bottle_low(); S.src = hidden([(v, f, lowmat(), None)], 'lb'); S.inst = instancer('bots', S.src); g = np.stack(np.meshgrid(np.arange(-7.2, 7.3, .1035), np.arange(-7.2, 7.3, .1035), indexing='ij'), -1).reshape(-1, 2); S.gb = np.c_[g, np.full(len(g), .16)]; boxes('trestle', [(a * 6.8, b * 6.8, .3) for a in (-1, 1) for b in (-1, 1)], [(.5, .5, .62)] * 4, solid2('blk', (.45, .44, .42), .3))
        else:
            S.b = bottle(s)
            if k != 'stadium': m = mat('standm', (.75, .08, .03), .35)[0]; R = .02 * s; z = c['z']; boxes('leg', [(a * .034 * s, b * .034 * s, (z + .04 * s) / 2) for a in (-1, 1) for b in (-1, 1)], [(.006 * s, .006 * s, z + .04 * s)] * 4, m); lathe('ringm', [(.026 * s, z + .034 * s), (.046 * s, z + .034 * s), (.046 * s, z + .042 * s), (.026 * s, z + .042 * s), (.026 * s, z + .034 * s)], m, 40)
            else: m = mat('truss', (.55, .56, .58), .4, 1.)[0]; boxes('leg', [(a * 40, b * 40, 45) for a in (-1, 1) for b in (-1, 1)], [(5, 5, 90)] * 4, m); boxes('beam', [(0, b * 40, 86) for b in (-1, 1)] + [(a * 40, 0, 86) for a in (-1, 1)], [(85, 5, 6)] * 2 + [(5, 85, 6)] * 2, m); boxes('beam2', [(0, b * 40, 45) for b in (-1, 1)] + [(a * 40, 0, 45) for a in (-1, 1)], [(85, 2, 2)] * 2 + [(2, 85, 2)] * 2, m)
        if k == 'big': S.G = dict(np.load(f'{root}/shed/geo.npz')); S.f0 = int(S.G['f0']); S.bi = int(S.G['b']); S.W = Parts(S.G, palette((.40, .16, .10), (.16, .15, .14)), skip=(S.bi,)); S.rx = S.G['X']
        K.get('haze') and haze(K['haze'])
    def world(S, d, f):
        a = lambda g: np.load(f'{S.root}/{d}/{g:04d}.npz'); z = a(f); p = f'{S.root}/{d}/{f + 1:04d}.npz'; y = a(f + 1) if os.path.exists(p) else z; return z['x'], z['q'], y['x'], y['q']
    def frame(S, f):
        P = S.P; g = min(f, len(P) - 1); S.foam.frame(min(f, len(P) - 1)); c = C.S[S.k]
        if S.k == 'big' and f >= S.f0:
            x, q, x2, q2 = S.world('shed', f); S.W.set(x, q, x2, q2); T = []      # the bottle is now part 'bi' of the crash; its long side is local x there
            for xx, qq in ((x, q), (x, q), (x2, q2)): T.append(np.r_[xx[S.bi], C.qmul(qq[S.bi], np.array([0, math.sin(math.pi / 4), 0, math.cos(math.pi / 4)]))])
            T[0] = T[1] * 2 - T[2]; T[0][3:] = T[1][3:]; posek(S.b['E'], np.array(T), 1, (0, 0, -S.L / 2)); fillb(S.b, P[g][13] / (2 * c['s'] ** 3))
        elif S.b: posek(S.b['E'], P, f, (0, 0, -S.L / 2)); fillb(S.b, P[g][13] / (2 * c['s'] ** 3))
        else:
            if f >= S.f0: x, q, x2, q2 = S.world('land', f); S.W.set(x, q, x2, q2); n = S.nb; pts(S.inst, x[n], euler(q[n]), np.ones(len(n)), np.zeros(len(n)))
            else:
                o = []
                for h in (f, f + 1): p, q = P[h][:3], P[h][3:7]; R = np.stack([C.rot(q, e) for e in np.eye(3)], 1); o += [S.rx @ R.T + p, B.m2q(R @ S.rR)]
                S.W.set(*o); p, q = P[f][:3], P[f][3:7]; R = np.stack([C.rot(q, e) for e in np.eye(3)], 1); n = len(S.gb); pts(S.inst, S.gb @ R.T + p, np.tile(euler(q[None])[0], (n, 1)), np.ones(n), np.zeros(n))
def euler(q): from scipy.spatial.transform import Rotation as Ro; return Ro.from_quat(q).as_euler('xyz')
def bottle_low(): p = np.array([(.011, -.16), (.012, -.13), (.05, -.07), (.054, -.03), (.054, .05), (.052, .15), (.03, .165), (0, .16)]); n = 10; a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.stack([np.outer(p[:, 0], np.cos(a)), np.outer(p[:, 0], np.sin(a)), np.repeat(p[:, 1:2], n, 1)], -1).reshape(-1, 3); i = np.arange((len(p) - 1) * n).reshape(-1, n); j = np.roll(i, -1, 1); return v, np.stack([i, j, j + n, i + n], -1).reshape(-1, 4)
def lowmat(): m, t, b = mat('lowb', (.12, .03, .012), .1, spec=.6, coat=.6); g = nd(t, 'ShaderNodeTexCoord'); sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Object'], sp.inputs[0]); r = ramp(t, sp.outputs[2], [(0, (.62, .44, .27)), (.0001, (.62, .44, .27)), (.049, (.52, .004, .008))]); t.links.new(r, b.inputs['Base Color']); return m
if __name__ == '__main__':
    root, k, out, fr, pct, spp = sys.argv[1:7]; os.makedirs(out, exist_ok=True); sc, co = start(pct, spp); t0 = time.time(); S = Show(root, k); print('built', round(time.time() - t0, 1), flush=True); v = lambda s: tuple(float(a) for a in s.split('/')); cam = [(v(a), v(b), float(c)) for a, b, c in [s.split(':') for s in sys.argv[7:]]]
    for f in [int(x) for x in fr.split(',')]:
        for j, (e, g, fov) in enumerate(cam): t0 = time.time(); S.foam.cam = np.array(e); S.frame(f); aim(co, dict(eye=e, tgt=g, fov=fov), 1); sc.frame_set(1); sc.render.filepath = f'{out}/{k}{j}_{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', k, f, round(time.time() - t0, 1), flush=True)
