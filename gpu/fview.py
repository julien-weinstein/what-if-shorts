"""Draw the fast-car film (16:9).   python fview.py SCENE OUT f0,f1.. PCT SPP ex,ey,ez:tx,ty,tz:FOV[:follow]     eye and target are measured from the car; follow 1 = travels with it"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy; from bkit import *; from bview import solid2, flat, trees, haze, vdb; import cview as CV, build as B, herocar as HC
from scipy.ndimage import gaussian_filter
ROOT = os.environ.get('FC', H_ + '/../out/fc'); SETS = {}
def sets(f): SETS[f.__name__] = f; return f
@sets
def house():      # the car comes along a street that ends at this house
    r = np.random.default_rng(3); sky(38, 235, .085); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('road', solid2('road', (.075, .075, .08), .8), -600, -3.4, -7.5, 3.4, .012); [flat(f'walk{s}', solid2('walk', (.42, .41, .39), .7), -600, s * 4.4 - .8, -7.5, s * 4.4 + .8, .02) for s in (-1, 1)]
    N = [(x, s * 13.5, 180 if s > 0 else 0, w) for x, w in ((-14, 9.), (-30, 8.4), (-46, 9.6), (-62, 9.), (18, 8.4), (34, 9.)) for s in (-1, 1)]; CV.neighbours(N, 1); trees([(x + r.uniform(-1.5, 1.5), s * (22 + r.uniform(0, 4)), r.uniform(6, 10)) for x in range(-70, 60, 13) for s in (-1, 1)] + [(26 + r.uniform(-2, 2), y, r.uniform(7, 10)) for y in (-6, 7)], r)
    CV.lawn(45, lambda x, y: ~((x < -7.4) & (np.abs(y) < 5.4)) & ~((np.abs(x) < 3.7) & (np.abs(y) < 4.4))); return dict(pal=CV.palette((.80, .74, .58), (.13, .12, .125)), haze=900., dust=(.62, .57, .48), dk=1.)
@sets
def market():      # car park in front, supermarket in the car's way
    r = np.random.default_rng(5); sky(34, 215, .085); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('lot', solid2('road', (.075, .075, .08), .8), -120, -45, 62, 45, .008); flat('slab', solid2('tilef', (.55, .54, .50), .4), 0, -12, 48, 12, .014)
    boxes('bays', [(x, s * y, .014) for x in np.arange(-100, -8, 2.7) for y in (11., 28.) for s in (-1, 1)], [(.11, 5., .006)] * len([1 for x in np.arange(-100, -8, 2.7) for y in (11., 28.) for s in (-1, 1)]), mat('ln', (.72, .72, .68), .7)[0]); CV.neighbours([(x, s * 62, 180 if s > 0 else 0, 9.) for x in range(-60, 100, 19) for s in (-1, 1)], 3); trees([(x + r.uniform(-2, 2), s * (48 + r.uniform(0, 3)), r.uniform(6, 10)) for x in range(-90, 110, 12) for s in (-1, 1)] + [(72 + r.uniform(-3, 3), y, r.uniform(7, 11)) for y in range(-40, 41, 11)], r)
    P = CV.palette(); P.update(sheet=mat('clad', (.62, .64, .66), .4, .4)[0], steel=mat('frame', (.30, .32, .35), .5, .6)[0], light=solid2('carton', (.62, .36, .12), .3), soft=mat('goods', (.10, .30, .55), .45)[0]); P['white'] = mat('goods2', (.75, .74, .70), .4)[0]; P['floor'] = mat('goods3', (.70, .12, .05), .4)[0]; P['glass'] = CV.glassy(); next(n for n in P['glass'].node_tree.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Alpha'].default_value = .18; lm = mat('tube', (1., .97, .9), .5, emit=9.)[0]; boxes('tubes', [(x, y, 5.02) for x in np.arange(3.5, 47, 4.1) for y in (-8, -3, 3, 8)], [(.22, 3.6, .05)] * (11 * 4), lm); return dict(pal=P, haze=1100.)
def ground(kind=(.052, .098, .018), el=34, rot=215): sky(el, rot, .085); flat('lawn', solid2('lawnm', kind, 2.), -30000, -30000, 30000, 30000)
@sets
def wall():      # test range: one straight road and a wall across it
    r = np.random.default_rng(7); ground((.33, .25, .15), 30, 220); flat('road', solid2('road', (.075, .075, .08), .8), -600, -4, 3000, 4, .012); boxes('dash', [(x, 0, .016) for x in np.arange(-200, 2000, 6.)], [(2.5, .14, .006)] * 367, mat('ln', (.72, .72, .68), .7)[0]); c = solid2('conc', (.40, .385, .36), 1.6)
    boxes('ends', [(2., s * (13.05 + 40), 4.5) for s in (-1, 1)], [(4., 80., 9.)] * 2, c); trees([(x + r.uniform(-9, 9), s * r.uniform(60, 220), r.uniform(4, 8)) for x in range(-100, 400, 22) for s in (-1, 1)], r)
    P = CV.palette(); P.update(slab=c, steel=mat('rebar', (.20, .09, .04), .7, .4)[0]); return dict(pal=P, haze=2200.)
@sets
def train():      # goods yard
    r = np.random.default_rng(8); ground((.20, .18, .15), 32, 215); st = mat('rail', (.42, .40, .38), .3, 1.)[0]; tie = solid2('tie', (.13, .09, .06), .3); T = [4. + k * 5.2 for k in range(5)]
    boxes('rails', [(x + a * .75, 0, .07) for x in T for a in (-1, 1)], [(.07, 900, .14)] * 10, st); boxes('ties', [(x, y, .02) for x in T for y in np.arange(-90, 90, .65)], [(2.5, .25, .05)] * (5 * len(np.arange(-90, 90, .65))), tie); flat('road', solid2('road', (.075, .075, .08), .8), -600, -4.5, 600, 4.5, .012)
    P = CV.palette(); P.update(**{q: solid2('wagon' + q, c, 1.2) for q, c in dict(roof=(.05, .16, .11), brick=(.07, .15, .30), plaster=(.50, .33, .05), white=(.34, .35, .34), soft=(.20, .08, .05)).items()}, steel=mat('under', (.07, .07, .075), .6, .6)[0], light=solid2('carton', (.62, .42, .22), .3), stud=CV.grainy('crate', (.50, .34, .18))); boxes('sheds', [(x, s * 95, 5.) for x in range(-150, 260, 62) for s in (-1, 1)], [(52, 26, 10)] * 14, solid2('shed', (.42, .44, .45), 2.)); return dict(pal=P, haze=1200.)
@sets
def street():
    ground((.30, .29, .28), 48, 200); flat('road', solid2('road', (.075, .075, .08), .8), -900, -3.6, 900, 3.6, .012); [boxes(f'kerb{s}', [(0, s * 3.7, .06)], [(1800, .2, .12)], solid2('kerb', (.45, .44, .42), .4)) for s in (-1, 1)]; boxes('back', [(x * 9. + 4.5, s * 11.6, 4.6) for x in range(9) for s in (-1, 1)], [(8.8, 10., 9.2)] * 18, solid2('back', (.05, .045, .04), 2.)); r = np.random.default_rng(2)
    boxes('more', [(x * 14. + (90 if x >= 0 else 0), s * 11.8, h / 2) for x in list(range(-24, 0)) + list(range(0, 24)) for s, h in ((-1, 9 + (x * 7) % 5), (1, 8 + (x * 5) % 6))], [(13.8, 11., 9 + (x * 7) % 5 if s < 0 else 8 + (x * 5) % 6) for x in list(range(-24, 0)) + list(range(0, 24)) for s in (-1, 1)], solid2('more', (.36, .27, .20), 3.))
    P = CV.palette(); P['glass'] = CV.glassy(); P.update(brick=solid2('fbrick', (.36, .14, .08), .5), plaster=solid2('fplast', (.66, .58, .44), 1.), soft=mat('awn', (.55, .07, .05), .7)[0]); return dict(pal=P, haze=900.)
OPEN = [60]      # how far the row of towers on the camera's side is left out
@sets
def tower():      # office tower at the end of a straight avenue, others around it
    import wview as WV; sky(30, 215, .085, turb=1.6); flat('g', solid2('asph', (.20, .195, .18), 30.), -30000, -30000, 30000, 30000, -.02); flat('road', solid2('road', (.075, .075, .08), .8), -3000, -7, 3000, 7, .012); boxes('dash', [(x, y, .016) for x in np.arange(-300, 300, 9.) for y in (-3.5, 3.5)], [(4., .16, .006)] * (2 * len(np.arange(-300, 300, 9.))), mat('ln', (.72, .72, .68), .7)[0]); r = np.random.default_rng(11)
    L = [(x + r.uniform(-4, 4), s * (62 + 62 * j) + r.uniform(-3, 3), r.uniform(30, 46), r.uniform(28, 40), r.uniform(45, 170), r.integers(0, 2), 0.) for x in range(-330, 460, 62) for s in (-1, 1) for j in range(4) if not (s < 0 and j < 2 and -200 < x < OPEN[0])]; skyline(L, r); trees([(x, s * 11., r.uniform(5, 8)) for x in range(-200, 200, 13) for s in (-1, 1) if not -60 < x < 75], r)
    P = CV.palette(); P.update(slab=solid2('conc', (.40, .385, .36), 1.6), steel=mat('col', (.16, .15, .15), .6, .5)[0], glass=mat('skin', (.05, .15, .20), .06, .75)[0]); return dict(pal=P, haze=2600., dust=(.55, .52, .47))
@sets
def eiffel(): import wview as WV; k = WV.SETS['eiffel'](); P = CV.palette(); P.update(k['mats']); boxes('streets', [(x, s * (150 + 60 * j), h / 2) for x in range(-600, 900, 46) for s in (-1, 1) for j, h in ((0, 22), (1, 25), (2, 21), (3, 26))], [(40, 34, h) for x in range(-600, 900, 46) for s in (-1, 1) for h in (22, 25, 21, 26)], solid2('hauss', (.55, .50, .41), 4.)); flat('road', solid2('road', (.075, .075, .08), .8), -900, -54, 3000, -46, .02); return dict(pal=P, haze=2600., dust=(.55, .52, .47))
@sets
def giza(): import wview as WV; k = WV.SETS['pyramid'](); P = CV.palette(); P.update(k['mats']); [n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'TEX_SKY'][0].sun_elevation = math.radians(20); flat('road', solid2('road', (.10, .09, .08), .8), -3000, -5, 3000, 5, .03); return dict(pal=P, haze=5000., dust=(.70, .56, .38), dk=.22, lit=(.17, (.86, .66, .42)))
@sets
def towers(): return SETS['tower']()
def recolour(G):      # every track its own colour: spare material names stand for paints
    k = np.clip(np.round((G['X'][:, 0] - 4.) / 5.2), 0, 4).astype(int); m = G['mat'] == B.NAMES.index('sheet'); G['mat'] = np.where(m, np.array([B.NAMES.index(q) for q in ('roof', 'brick', 'plaster', 'white', 'soft')])[k], G['mat'])
class Rubble:      # stone blocks that are cracked from the start: once a block is thrown, its irregular pieces drift apart (4 to 14 m/s, slow turns) around the simulated block
    def __init__(S, d, G, m, skip, n=9):
        from scipy.spatial import Voronoi, ConvexHull; r = np.random.default_rng(4); X = G['X']; po, P, T = G['po'], G['poly'], G['T']; S.d = d; S.ids = np.array([i for i in range(len(X)) if i != skip]); TV, TF, TP = [], [], []
        for k in range(12):      # a dozen ways to crack a unit cube, with pieces of very different sizes
            c = r.uniform(-.45, .45, (4, 3)); q = np.clip(np.r_[c, c[r.integers(0, 4, n - 4)] + r.normal(0, .16, (n - 4, 3))], -.47, .47); A = np.concatenate([q] + [q * np.where(np.arange(3) == a, -1, 1) + np.where(np.arange(3) == a, s, 0) for a in range(3) for s in (-1., 1.)]); W = Voronoi(A); V, F, I, o = [], [], [], 0
            for i in range(n): p = W.vertices[W.regions[W.point_region[i]]]; h = ConvexHull(p); t = h.simplices.copy(); f = np.einsum('ij,ij->i', np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]]), h.equations[:, :3]) < 0; t[f] = t[f][:, ::-1]; V.append(p); F.append(t + o); I.append(np.full(len(p), i)); o += len(p)
            TV.append(np.concatenate(V)); TF.append(np.concatenate(F)); TP.append(np.concatenate(I))
        sz = np.array([[*np.ptp(P[po[i]:po[i + 1]], 0), T[i]] for i in S.ids]); k = r.integers(0, 12, len(S.ids)); V, F, own, pc, o = [], [], [], [], 0
        for a, b in enumerate(k): V.append(TV[b] * sz[a]); F.append(TF[b] + o); own.append(np.full(len(TV[b]), a)); pc.append(TP[b] + a * n); o += len(TV[b])
        S.V, S.own, S.pc = np.concatenate(V), np.concatenate(own), np.concatenate(pc); m_ = len(S.ids) * n; cn = np.maximum(1, np.bincount(S.pc, minlength=m_)); S.C = np.stack([np.bincount(S.pc, S.V[:, a], m_) / cn for a in range(3)], 1); S.L = S.V - S.C[S.pc]; S.sz = np.sqrt(np.stack([np.bincount(S.pc, (S.L ** 2).sum(1), m_) / cn], 1))[:, 0]; u = r.normal(0, 1, (m_, 3)); S.u = u / np.linalg.norm(u, axis=1)[:, None] * r.uniform(4, 14, m_)[:, None]; w = r.normal(0, 1, (m_, 3)); S.w = w / np.linalg.norm(w, axis=1)[:, None] * r.uniform(.4, 2.2, m_)[:, None]; S.bo = np.repeat(np.arange(len(S.ids)), n)
        S.o = mesh('rubble', S.V + X[S.ids][S.own], np.concatenate(F), m, False); attr(S.o, 'rest', (S.V + X[S.ids][S.own]).astype('f4'), 'FLOAT_VECTOR'); q = d + '/first.npy'; N = max(int(q_[:4]) for q_ in os.listdir(d) if q_[:4].isdigit() and q_.endswith('.npz')) + 1
        if not os.path.exists(q):
            f0 = np.full(len(X), 1e6)
            for f in range(N): f0[(np.linalg.norm(np.load(f'{d}/{f:04d}.npz')['x'] - X, axis=1) > 1.) & (f0 > 9e5)] = f
            np.save(q + str(os.getpid()) + '.npy', f0); os.replace(q + str(os.getpid()) + '.npy', q)
        S.first = np.load(q)[S.ids]; S.tm = np.r_[0, np.cumsum(1 / 30 / G['plan'])]
    def co(S, x, q, f):
        T = lambda g: np.interp(g, np.arange(len(S.tm)), S.tm); a = np.maximum(0, T(f) - T(np.minimum(S.first, len(S.tm) - 1))); a = np.where(S.first > 9e5, 0, a)[S.bo]; far = 2.4 * (1 - np.exp(-a / 2.4)); x, q = x[S.ids], q[S.ids]; rot = lambda Q, v: v + 2 * np.cross(Q[:, :3], np.cross(Q[:, :3], v) + Q[:, 3:] * v); p = x[S.bo] + rot(q[S.bo], S.C) + S.u * far[:, None]; h = (S.w * a[:, None]) / 2; e = np.linalg.norm(h, axis=1)[:, None] + 1e-9; Q = np.c_[h / e * np.sin(e), np.cos(e)]; low = p[:, 2] < S.sz * .7; y = np.where((a > 0) & low); p[y, 2] = (S.sz * .7)[y]; return p[S.pc] + rot(Q[S.pc], rot(q[S.own], S.L))
    def set(S, x, q, x1, q1, f=0., f1=1.): y = S.co(x, q, f); setco(S.o, y.astype('f4')); attr(S.o, 'velocity', ((S.co(x1, q1, f1) - y) * 30.).astype('f4'), 'FLOAT_VECTOR')
class Show:
    def __init__(S, name):
        S.k = name; S.d = f'{ROOT}/{name}'; S.G = dict(np.load(S.d + '/geo.npz')); S.c = int(S.G['car']); S.slow = float(S.G['slow']); S.v = float(S.G['kmh']) / 3.6; name == 'train' and recolour(S.G); pl = S.G['plan']; S.tm = np.r_[0, np.cumsum(1 / 30 / pl)]; S.K = SETS[name](); S.P = Rubble(S.d, S.G, S.K['pal']['slab'], S.c) if name == 'giza' else CV.Parts(S.G, S.K['pal'], skip=(S.c,)); S.car, S.wh = HC.car(); c0 = np.load(S.d + '/0000.npz')['car']; S.x0, S.z0 = float(c0[0]), float(c0[2]); S.G['cy'] = float(c0[1]); S.K.get('haze') and haze(S.K['haze'])
        for o in [S.car, *S.wh]: o.rotation_mode = 'XYZ'
        S.vo = None; S.nk = 0; v = S.dm = bpy.data.materials.new('dustv'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumePrincipled'); a = nd(t, 'ShaderNodeAttribute', attribute_name='density'); k = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); k.inputs[1].default_value = 57. * S.K.get('dk', 1.); t.links.new(a.outputs['Fac'], k.inputs[0]); t.links.new(k.outputs[0], p.inputs['Density']); p.inputs['Density Attribute'].default_value = ''; p.inputs['Color'].default_value = (*np.clip(np.array(S.K.get('dust', (.55, .52, .47))) ** .35, 0, .95), 1); p.inputs['Anisotropy'].default_value = .3; e = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); e.inputs[1].default_value = S.K.get('lit', (.05, 0))[0]; t.links.new(k.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value = (*(S.K.get('lit') or (0, (.50, .52, .56)))[1], 1); t.links.new(p.outputs[0], o.inputs['Volume'])
    def dust(S, f, u=0.):
        if S.vo: drop(S.vo); S.vo = None
        p = f'{S.d}/d{f:04d}.npz'
        if not os.path.exists(p): return
        z = np.load(p); D_ = lambda z: (z['d'].astype('f4') / 255) ** 2 * float(z['m']); d = D_(z); h = float(z['h']); p1 = f'{S.d}/d{f + 1:04d}.npz'
        if u > .01 and os.path.exists(p1): d = d * (1 - u) + D_(np.load(p1)) * u      # between two saved moments
        if d.max() < 1e-6: return
        for ax in range(3): m = d.shape[ax]; i = np.arange(m); e = np.clip((np.minimum(i, m - 1 - i) if ax < 2 else m - 1 - i) / (.08 * m), 0, 1); d = d * (e * e * (3 - 2 * e)).reshape([-1 if q == ax else 1 for q in range(3)]).astype('f4')
        g = vdb.FloatGrid(); g.copyFromArray(d, tolerance=float(d.max()) * 1e-4); g.name = 'density'; g.transform = vdb.createLinearTransform(h); g.transform.postTranslate(tuple(z['lo'] + h / 2)); g.gridClass = vdb.GridClass.FOG_VOLUME; S.nk += 1; w = f'/tmp/fd{os.getpid()}_{S.k}_{f}_{S.nk}.vdb'; vdb.write(w, grids=[g]); v = bpy.data.volumes.new('d'); v.filepath = w; v.materials.append(S.dm); S.vo = link(bpy.data.objects.new('d', v)); [os.remove(o) for o in [getattr(S, 'old', '')] if o and os.path.exists(o)]; S.old = w
    def X(S, g): return S.x0 + S.v * float(np.interp(g, np.arange(len(S.tm)), S.tm)) if g >= 0 else S.x0 + S.v * g * S.tm[1]
    def frame(S, f):
        z = np.load(f'{S.d}/{f:04d}.npz'); p = f'{S.d}/{f + 1:04d}.npz'; y = np.load(p) if os.path.exists(p) else z; S.P.set(z['x'], z['q'], y['x'], y['q'])
        S.dust(f); return S.roll(f)
    def way(S, x): return S.G['cy'], S.z0, 0.      # where the car is beside and above its line, and how it is tilted
    def pose(S, f, rate):      # sim moment f (can lie between two saved ones, or before the first)
        n = len(S.tm) - 2; L = lambda i: np.load(f'{S.d}/{min(max(i, 0), n + 1):04d}.npz')
        def at(t): t = min(max(t, 0.), n + 1.); i = int(t); a, u = L(i), t - i; b = L(i + 1) if u > .001 else a; q = b['q'] * np.sign((a['q'] * b['q']).sum(1))[:, None]; q = a['q'] * (1 - u) + q * u; return a['x'] * (1 - u) + b['x'] * u, q / np.linalg.norm(q, axis=1)[:, None]
        S.P.set(*at(f), *at(f + rate), *((f, f + rate) if S.k == 'giza' else ())); g = min(max(f, 0), n); S.dust(int(g), g - int(g))
    def film(S, f, rate, g=1):
        S.pose(f, rate)
        for d in (-1, 0, 1): x = S.X(f + d * rate); S.put(x, g + d)
        for o in [S.car, *S.wh]: lin(o)
    def put(S, x, g):
        y, z, a = S.way(x); S.car.location = (x, y, z); S.car.rotation_euler.y = -a; S.car.keyframe_insert('location', frame=g); S.car.keyframe_insert('rotation_euler', frame=g)
        for w in S.wh: w.rotation_euler.y = x / HC.WR; w.keyframe_insert('rotation_euler', frame=g)
    def roll(S, f):
        for g in (f - 1, f, f + 1):
            x = S.X(g); S.car.location = (x, 0, S.z0); S.car.keyframe_insert('location', frame=g)
            for w in S.wh: w.rotation_euler.y = x / HC.WR; w.keyframe_insert('rotation_euler', frame=g)
        for o in [S.car, *S.wh]: lin(o)
        return S.X(f)
class Parked(Show):      # car park: six sheet-metal cars (parked.py), more of the same standing around
    def __init__(S, name='parked'):
        import shview as SV; S.k = name; S.d = f'{ROOT}/{name}'; m = np.load(S.d + '/mesh.npz'); S.F, S.part, S.R0 = m['F'], m['part'], m['X']; S.v = float(m['kmh']) / 3.6; S.slow = float(m['slow']); S.x0 = float(m['x0']); S.z0 = 0.; S.tm = np.arange(400) / 30 / S.slow; r = np.random.default_rng(6)
        ground((.052, .098, .018), 36, 215); flat('lot', solid2('road', (.075, .075, .08), .8), -70, -26, 70, 34, .004); b = np.arange(-60.375, 66, 2.75); w = mat('ln', (.72, .72, .68), .7)[0]; boxes('bays', [(x, y, .008) for x in b for y in (-20., 20.)] + [(x, -.35, .008) for x in b if -2 < x < 17], [(.11, 5., .006)] * (2 * len(b) + sum(-2 < x < 17 for x in b)), w); CV.neighbours([(x, y, 180 if y > 0 else 0, 9.) for x in range(-90, 110, 19) for y in (-48, 56)], 3); trees([(x + r.uniform(-2, 2), y + r.uniform(-1, 1), r.uniform(6, 10)) for x in range(-90, 110, 11) for y in (-31, 40)], r)
        col = [(.02, .10, .42), (.66, .66, .65), (.60, .30, .02), (.05, .20, .08), (.12, .12, .13), (.42, .40, .36)]; S.pt = [SV.paint(f'c{i}', c, 1.) for i, c in enumerate(col)]; S.g, q = S.part // 10, S.part % 10; S.l0 = np.linalg.norm(S.R0[S.F[:, 0]] - S.R0[S.F[:, 1]], axis=1)
        S.car, S.wh = HC.car(); bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); V, F, I, S.ms, n = [], [], [], [], 0      # the detailed body as one mesh; it is bent by the simulated sheet metal it is tied to
        for o in [o for o in bpy.data.objects if o.type == 'MESH' and any(m and m.name.startswith('hc_') for m in o.data.materials)]:
            e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); W = np.array(o.matrix_world); v = np.empty(3 * len(me.vertices), 'f4'); me.vertices.foreach_get('co', v); t = np.empty(3 * len(me.loop_triangles), 'i4'); me.loop_triangles.foreach_get('vertices', t); k = np.empty(len(me.loop_triangles), 'i4'); me.loop_triangles.foreach_get('material_index', k); L = [m for m in o.data.materials]; [S.ms.append(m) for m in L if m not in S.ms]; V.append(v.reshape(-1, 3) @ W[:3, :3].T + W[:3, 3]); F.append(t.reshape(-1, 3) + n); I.append(np.array([S.ms.index(m) for m in L])[np.minimum(k, len(L) - 1)]); n += len(V[-1]); e.to_mesh_clear()
        S.HV, S.HF, S.HI = np.concatenate(V), np.concatenate(F), np.concatenate(I); S.pi = next(i for i, m in enumerate(S.ms) if m.name == 'hc_paint'); S.gi = next(i for i, m in enumerate(S.ms) if m.name == 'hc_glass'); print('car body', len(S.HV), 'points', len(S.HF), 'triangles', flush=True); from scipy.spatial import cKDTree; S.C = []
        for k in range(6):
            N = np.flatnonzero(S.g == k); X = S.R0[N]; c = (X.min(0) + X.max(0)) / 2; e = X[q[N] == 4].mean(0) - c; f = np.array([0, np.sign(e[1]), 0.]); l = np.cross([0, 0, 1.], f); Y = np.stack([f, l, [0, 0, 1.]]); P = S.HV @ Y + [c[0], c[1], 0]; d, j = cKDTree(X).query(P, k=36); w = np.exp(-(d / (d[:, 11:12] + .02)) ** 2); w /= w.sum(1, keepdims=True); cx = np.einsum('nk,nkd->nd', w, X[j]); D = X[j] - cx[:, None]; A = np.einsum('nk,nka,nkb->nab', w, D, D); A += np.eye(3) * (np.trace(A, axis1=1, axis2=2) * .02)[:, None, None]; S.C.append((N, j, w, D, np.linalg.inv(A), P - cx, P))
        for k in range(6):      # the standing ones
            o = S.body(f'still{k}', S.HV, S.HF, k); o.location = (-600, 0, 0)
            for x in b[:-1] + 1.375:
                for y in (-20., 20.):
                    if r.integers(0, 6) == k: c = link(bpy.data.objects.new('p', o.data)); c.location = (x, y, 0); c.rotation_euler.z = math.pi / 2 * (1 if r.random() < .7 else -1)
        S.o = []; haze(900.); S.cr = None; S.gm = mat('crumb', (.55, .72, .70), .1, 0., .8)[0]; S.pn = S.panes()
        for o in [S.car, *S.wh]: o.rotation_mode = 'XYZ'
    def body(S, n, x, F, k, I=None): o = mesh(n, x, F, S.pt[k], True); o.data.materials.clear(); [o.data.materials.append(S.pt[k] if i == S.pi else m) for i, m in enumerate(S.ms)]; o.data.polygons.foreach_set('material_index', (S.HI if I is None else I).astype('i4')); o.data.set_sharp_from_angle(angle=.6); return o
    def bend(S, k, x): N, j, w, D, Ai, r, P = S.C[k]; y = x[N][j]; c = np.einsum('nk,nkd->nd', w, y); B = np.einsum('nk,nka,nkb->nab', w, y - c[:, None], D) @ Ai; return c + np.einsum('nab,nb->na', B, r)
    def E(S, v): return np.stack([np.linalg.norm(v[S.HF[:, i]] - v[S.HF[:, i - 1]], axis=1) for i in range(3)], 1) + 1e-4
    def panes(S):      # when each piece of window breaks: stretched 8 % beyond what it was before the crash; and what its crumbs start with
        q = S.d + '/panes.npz'
        if os.path.exists(q) and os.path.exists(S.d + '/0099.npz') and os.path.getmtime(q) > os.path.getmtime(S.d + '/0099.npz'): z = np.load(q); return z['t'], z['p'], z['v']
        G = np.flatnonzero(S.HI == S.gi); n = 100
        while not os.path.exists(f'{S.d}/{n - 1:04d}.npz'): n -= 1
        t = np.full((6, len(G)), 9999); P, V = np.zeros((6, len(G), 3), 'f4'), np.zeros((6, len(G), 3), 'f4'); X = [np.load(f'{S.d}/{f:04d}.npz')['x'] for f in range(n)]
        for k in range(6):
            e0 = S.E(S.bend(k, X[2]))[G]; old = None
            for f in range(3, n):
                y = S.bend(k, X[f]); m = y[S.HF[G]].mean(1); b = (np.abs(S.E(y)[G] / e0 - 1).max(1) > .08) & (t[k] > 9000) & (f > 4); t[k][b] = f; P[k][b] = m[b]; V[k][b] = ((m - old) * 30 * S.slow)[b] if old is not None else 0; old = m
        np.savez(S.d + f'/panes{os.getpid()}.npz', t=t, p=P, v=V); os.replace(S.d + f'/panes{os.getpid()}.npz', q); return t, P, V
    def crumbs(S, f):
        t, P, V = S.pn; r = np.random.default_rng(1); a, b = np.nonzero(t <= f); drop(S.cr) if S.cr else 0; S.cr = None
        if not len(a): return
        n = 3; R = r.normal(0, 1, (6, t.shape[1], n, 3)); s = ((f - t[a, b]) / 30 / S.slow)[:, None, None]; o = P[a, b][:, None] + R[a, b] * .05; v = (V[a, b] * .75)[:, None] + R[a, b] * [1.3, 1.3, 1.]; q = o + v * s - np.array([0, 0, 4.9]) * s * s; g = (v[..., 2] + np.sqrt(np.maximum(v[..., 2] ** 2 + 19.6 * np.maximum(o[..., 2], .01), 0))) / 9.8; h = np.minimum(s[..., 0], g); q = np.where((s[..., 0] > g)[..., None], np.concatenate([(o + v * h[..., None])[..., :2] + v[..., :2] * (.12 * (1 - np.exp(-(s[..., 0] - h) * 4)))[..., None], np.full(h.shape + (1,), .012)], -1), q)
        S.cr = points('crumbs', q.reshape(-1, 3).astype('f4'), np.full(q.shape[0] * n, .0055, 'f4') * (.5 + r.random(q.shape[0] * n)).astype('f4'), S.gm)
    def dust(S, f):      # the simulated cars themselves
        S.draw(S.nodes(f)[0], S.nodes(f + 1)[0], f)
    def draw(S, x, x1, f):
        S.crumbs(f); [drop(o) for o in S.o]; S.o = []
        for k in range(6):
            y, y1, P = S.bend(k, x), S.bend(k, x1), S.C[k][6]; e = np.abs(S.E(y) / S.E(P) - 1).max(1); keep = np.ones(len(S.HF), bool); keep[S.HI == S.gi] = S.pn[0][k] > f; keep &= e < getattr(S, 'rip', 1e9); w = np.zeros(len(y), 'f4'); np.maximum.at(w, S.HF.ravel(), np.repeat(np.clip(e * 1.0, 0, .8), 3).astype('f4')); o = S.body(f'c{k}', y, S.HF[keep], k, S.HI[keep]); attr(o, 'wear', w); attr(o, 'velocity', ((y1 - y) * 30.).astype('f4'), 'FLOAT_VECTOR'); S.o.append(o)
    def frame(S, f): S.dust(f); return S.roll(f)
    def way(S, x): return 0., 0., 0.
    def last(S):
        if not hasattr(S, 'n_'): S.n_ = max(int(q[:4]) for q in os.listdir(S.d) if q[:4].isdigit() and q.endswith('.npz'))
        return S.n_
    def nodes(S, t): t = min(max(t, 0.), float(S.last())); i = int(t); u = t - i; a = np.load(f'{S.d}/{i:04d}.npz'); return (a['x'], a['al']) if u < .001 else (a['x'] * (1 - u) + np.load(f'{S.d}/{i + 1:04d}.npz')['x'] * u, a['al'])
    def pose(S, f, rate): S.draw(S.nodes(f)[0], S.nodes(f + rate)[0], min(max(f, 0.), S.last()))
class Jet(Parked):      # jumbo jet on a desert airfield; the car leaves a raised ramp and flies through it from nose to tail
    def __init__(S, name='jet'):
        import shview as SV; S.k = name; S.d = f'{ROOT}/{name}'; m = np.load(S.d + '/mesh.npz'); S.F, S.part, S.R0 = m['F'], m['part'], m['X']; S.v = float(m['kmh']) / 3.6; S.slow = float(m['slow']); S.x0 = float(m['x0']); S.zc = float(m['zc']); S.tm = np.arange(400) / 30 / S.slow; r = np.random.default_rng(6); S.xa, S.xb = float(S.R0[:, 0].min()), float(S.R0[:, 0].max())
        ground((.42, .31, .19), 30, 215); c = solid2('apron', (.40, .385, .36), 3.); flat('apron', c, -500, -60, 500, 60, .01); flat('way', solid2('road', (.075, .075, .08), .8), -900, -4, S.xa - 60, 4, .02); x = np.linspace(S.xa - 64, S.xa - 5.5, 40); z = np.array([S.way(q)[1] for q in x]) - .02; n = len(x); V = np.concatenate([np.c_[x, np.full(n, y), z * k + (1 - k) * -.05] for y in (-2.4, 2.4) for k in (1, 0)]); i = np.arange(n - 1); Q = lambda a, b: np.c_[a * n + i, a * n + i + 1, b * n + i + 1, b * n + i]; mesh('ramp', V, np.r_[Q(0, 2), Q(1, 0), Q(2, 3), [[n - 1, 2 * n - 1, 4 * n - 1, 3 * n - 1]]], steel_ramp())
        boxes('hangars', [(q, s * 170, 9.) for q in range(-330, 340, 95) for s in (-1, 1)], [(72, 60, 18)] * 16, solid2('shed', (.45, .47, .48), 60.)); S.M = SV.mats('jet', 1.); S.M = S.M + [S.M[2]] * (10 - len(S.M)); S.l0 = np.linalg.norm(S.R0[S.F[:, 0]] - S.R0[S.F[:, 1]], axis=1); S.o = None; S.al0 = None
        for k, (q, y, a) in enumerate(((-70, -118, .3), (30, -112, -.2), (10, 118, 2.9), (120, 116, 3.3), (-130, 112, 2.7))): o = S.sheet(f'other{k}', S.R0, S.F); o.location = (q, y, 0); o.rotation_euler.z = a
        S.car, S.wh = HC.car(); haze(1400., (.72, .62, .50), .6)
        for o in [S.car, *S.wh]: o.rotation_mode = 'XYZ'
    def way(S, x):
        a, b = S.xa - 62, S.xa - 22; u = min(1., max(0., (x - a) / (b - a))); t = max(0., x - S.xb - 1) / S.v; z = S.zc * u * u * (3 - 2 * u) - 4.9 * t * t; return 0., max(0., z), math.atan(S.zc * 6 * u * (1 - u) / (b - a)) - (min(.06, 9.8 * t / S.v) if z > 0 else 0.)
    def sheet(S, n, x, F): o = mesh(n, x, F, S.M[0], True); [o.data.materials.append(q) for q in S.M[1:]]; o.data.polygons.foreach_set('material_index', np.minimum(S.part[F].max(1) % 100, 9).astype('i4')); o.data.set_sharp_from_angle(angle=.6); return o
    def draw(S, x, x1, f): al = np.unpackbits(np.load(f'{S.d}/{int(f):04d}.npz')['al'])[:len(S.F)] == 1; drop(S.o) if S.o else 0; S.o = S.sheet('jet', x, S.F[al]); w = np.zeros(len(x), 'f4'); d = abs(np.linalg.norm(x[S.F[:, 0]] - x[S.F[:, 1]], axis=1) / S.l0 - 1); np.maximum.at(w, S.F.ravel(), np.repeat(np.where(al, np.clip(d * 1.8, 0, 1), 1.), 3).astype('f4')); attr(S.o, 'wear', w); attr(S.o, 'velocity', ((x1 - x) * 30.).astype('f4'), 'FLOAT_VECTOR')
def steel_ramp(): return mat('ramp', (.50, .36, .06), .5, .3)[0]
def lin(o):
    a = o.animation_data.action
    for L in a.layers:
        for s in L.strips:
            for b in s.channelbags:
                for c in b.fcurves:
                    for k in c.keyframe_points: k.interpolation = 'LINEAR'
def make(name): return dict(parked=Parked, jet=Jet).get(name, Show)(name)
def aim(co, X, cam, g):      # X = how far the car has come
    e, t, fov, *fl = cam.split(':'); ft = float(fl[1]) if len(fl) > 1 else 1.; fl = float(fl[0]) if fl else 1.; e = np.array([float(q) for q in e.split(',')]); t = np.array([float(q) for q in t.split(',')]); e[0] += X * fl; t[0] += X * ft; co.location = e; co.rotation_euler = (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); co.data.sensor_fit = 'HORIZONTAL'; co.data.angle = math.radians(float(fov)); [co.keyframe_insert(k, frame=g) for k in ('location', 'rotation_euler')]
if __name__ == '__main__':
    name, out, fr, pct, spp = sys.argv[1:6]; sc, co = CV.start(pct, spp); sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; S = make(name); os.makedirs(out, exist_ok=True); import time
    for f in [int(q) for q in fr.split(',')]:
        t0 = time.time(); X = S.frame(f)
        for j, cam in enumerate(sys.argv[6:]):
            for g in (f - 1, f, f + 1): aim(co, S.X(g), cam, g)
            lin(co); sc.frame_set(f); sc.render.filepath = f'{out}/{f:04d}_{j}.jpg'; bpy.ops.render.render(write_still=True); print('done', f, j, f'{time.time() - t0:.0f}s', flush=True)
