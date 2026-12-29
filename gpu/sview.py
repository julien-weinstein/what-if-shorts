# Draws the cargo ship scenes (ship.py).   python sview.py ROOT SCENE OUT f0,f1,.. PCT SPP eye:tgt:fov [..]      9:16. Used as a module by the film.
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../blender']
import numpy as np, bpy, warp as wp; from bkit import *; from bview import solid2, flat, haze; import bview as BV, cview as CV, wview as WV, nview as NV, build as B; from scipy.ndimage import gaussian_filter, zoom
def start(pct, spp): sc, co = BV.start(pct, spp); r = sc.render; r.resolution_x, r.resolution_y = 1080, 1920; co.data.sensor_fit = 'VERTICAL'; sc.cycles.volume_biased = True; return sc, co
def hull():      # painted plates: red below the waterline, dark blue above, rust streaks
    m, t, b = mat('hull', (.02, .05, .11), .45, spec=.4); at = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); sp = nd(t, 'ShaderNodeSeparateXYZ'); L = t.links.new; L(at.outputs['Vector'], sp.inputs[0]); mr = nd(t, 'ShaderNodeMath', operation='GREATER_THAN'); mr.inputs[1].default_value = 17.2; L(sp.outputs[2], mr.inputs[0]); mx = nd(t, 'ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (.26, .025, .018, 1); mx.inputs[7].default_value = (.016, .042, .10, 1); L(mr.outputs[0], mx.inputs[0]); n = nd(t, 'ShaderNodeTexNoise', i_Scale=.35, i_Detail=8., i_Roughness=.7); L(at.outputs['Vector'], n.inputs['Vector']); q = nd(t, 'ShaderNodeMapRange'); q.inputs['From Min'].default_value = .56; q.inputs['From Max'].default_value = .72; q.inputs['To Max'].default_value = .55; L(n.outputs[0], q.inputs[0]); m2 = nd(t, 'ShaderNodeMix', data_type='RGBA'); m2.inputs[7].default_value = (.12, .05, .025, 1); L(q.outputs[0], m2.inputs[0]); L(mx.outputs[2], m2.inputs[6]); L(m2.outputs[2], b.inputs['Base Color']); return m
def box_(name, col):      # container: corrugated sides (from the rest position), paint worn a little
    m, t, b = mat(name, col, .5, spec=.35); at = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); w = nd(t, 'ShaderNodeTexWave', i_Scale=1.1); w.bands_direction = 'X'; t.links.new(at.outputs['Vector'], w.inputs['Vector']); bump(t, b, w.outputs[0], .6, .08); n = nd(t, 'ShaderNodeTexNoise', i_Scale=.5, i_Detail=6.); t.links.new(at.outputs['Vector'], n.inputs['Vector']); c = np.array(col); t.links.new(ramp(t, n.outputs[0], [(.3, tuple(c * .7)), (.7, tuple(np.minimum(1, c * 1.2)))]), b.inputs['Base Color']); return m
def water(name='sea', deep=(.006, .045, .062), sc=1.):
    m, t, b = mat(name, deep, .08, spec=.5); L = t.links.new; b.inputs['IOR'].default_value = 1.33; g = nd(t, 'ShaderNodeNewGeometry'); a = nd(t, 'ShaderNodeAttribute', attribute_name='foam'); N = lambda s, d, r=.6: (lambda n: (L(g.outputs['Position'], n.inputs['Vector']), n.outputs[0])[1])(nd(t, 'ShaderNodeTexNoise', i_Scale=s / sc, i_Detail=d, i_Roughness=r)); M = lambda op, x, y: (lambda n: ([L(v, n.inputs[i]) if not isinstance(v, (int, float)) else setattr(n.inputs[i], 'default_value', v) for i, v in enumerate((x, y))], n.outputs[0])[1])(nd(t, 'ShaderNodeMath', operation=op))
    f = M('ADD', M('MULTIPLY', a.outputs['Fac'], 1.7), M('SUBTRACT', M('MULTIPLY', N(.25, 9., .7), 1.5), 1.15)); f = M('MINIMUM', M('MAXIMUM', f, 0.), 1.); mx = nd(t, 'ShaderNodeMix', data_type='RGBA'); mx.inputs[6].default_value = (*deep, 1); mx.inputs[7].default_value = (.80, .85, .87, 1); L(f, mx.inputs[0]); L(mx.outputs[2], b.inputs['Base Color']); L(M('ADD', .08, M('MULTIPLY', f, .6)), b.inputs['Roughness']); bump(t, b, M('ADD', N(.05, 8.), M('MULTIPLY', N(.45, 6.), .14)), .6, 2.6 * sc); return m
class Sea:
    def __init__(S, G, sc=1., land=None, up=2, wild=1., mirror=0, drop_=1.):
        S.lo, S.hi, S.h, S.sea = np.array(G['lo'], float), np.array(G['hi'], float), float(G['h']), float(G['sea']); S.up = up; S.sc = sc; S.wild = wild; S.mirror = mirror; S.dr = drop_; S.m = water(sc=sc); S.o = S.p = None; S.dm = mat('drops', (.86, .90, .92), .6)[0]; S.fog = WV.Fog(1., dust=(.88, .90, .93)); S.rng = np.random.default_rng(1); (x0, y0), (x1, y1) = S.lo[:2] + 2 * S.h, S.hi[:2] - 2 * S.h; f = 60000.; S.land = land; (y0, y1) = (y0 - (y1 - y0) - 4 * S.h, y1 + (y1 - y0) + 4 * S.h) if mirror else (y0, y1); xe = f if land is None else land
        for i, q in enumerate([(-f, -f, x0, f), (x0, -f, min(x1, xe), y0), (x0, y1, min(x1, xe), f)] + ([(x1, -f, f, f)] if land is None else [])): o = flat(f'sea{i}', S.m, q[0], q[1], q[2], q[3], S.sea); attr(o, 'foam', np.zeros(4))
    def frame(S, z, cam=None):
        drop(S.o); drop(S.p); S.o = S.p = None; c = z['c'].astype('f4') / 120; fo = z['fo'].astype('f4') / 255; c = np.concatenate([c, np.zeros((*c.shape[:2], 4), 'f4')], 2); fo = np.concatenate([fo, np.zeros((*fo.shape[:2], 4), 'f4')], 2); h = S.h; n = c.shape; X, Y, Z = [S.lo[i] + (np.arange(n[i]) + .5) * h for i in range(3)]
        if S.mirror: c[:, :4] = c[:, 4:5]; c[:, -8:] = c[:, -9:-8]; fo[:, :4] = fo[:, 4:5]; fo[:, -8:] = fo[:, -9:-8]
        flat0 = np.clip((S.sea - Z) / h + .5, 0, 1); e = np.minimum(np.minimum(np.arange(n[0]), n[0] - 1 - np.arange(n[0]))[:, None] if S.land is None else np.arange(n[0])[:, None], np.minimum(np.arange(n[1]), n[1] - 1 - np.arange(n[1]))[None] + (999 if S.mirror else 0)); w = np.clip((e - 3.5) / 14., 0, 1); w = (w * w * (3 - 2 * w))[..., None]
        k = (X < S.land)[:, None, None] if S.land is not None else 1.; c = gaussian_filter(np.minimum(c, 1.3), .75); c = c * w + flat0 * k * (1 - w); fo = gaussian_filter(fo, 1.) * w; u = S.up
        if u > 1: c, fo = zoom(c, u, order=1, grid_mode=True, mode='nearest'), zoom(fo, u, order=1, grid_mode=True, mode='nearest'); c = gaussian_filter(c, .9)
        d = 'cuda:0' if wp.is_cuda_available() else 'cpu'; g = h / u; mc = wp.MarchingCubes(*c.shape); mc.surface(wp.array(c.astype('f4'), dtype=wp.float32, device=d), .48); V = mc.verts.numpy(); F = mc.indices.numpy().reshape(-1, 3)[:, ::-1]
        if len(V): i = np.clip(np.round(V).astype(int), 0, np.array(c.shape) - 1); f = fo[i[:, 0], i[:, 1], i[:, 2]]; V = V * g + S.lo + g / 2; S.o = mesh('water', V, F, S.m, True); attr(S.o, 'foam', np.clip(f * (.72 if S.dr < .7 else 1.4), 0, 1))
        D, dv = z['d'].astype('f4'), z['dv'].astype('f4'); q = D[:, 2] > S.sea - 40 * S.sc; D, dv = D[q], dv[q]
        if cam is not None and len(D): q = np.linalg.norm(D - cam, axis=1) > 22 * h; D, dv = D[q], dv[q]
        if len(D):
            r = S.rng; m = int(np.clip(2.6e6 * (1.6 if S.dr < 1 else 1) / len(D), 2, 8 if S.mirror else 40)); Q = np.repeat(D, m, 0) + r.normal(0, 1, (len(D) * m, 3)) * h * (.4 + r.exponential(.7, (len(D) * m, 1))); rad = h * .055 * S.dr * np.exp(r.normal(-.2, .5, len(Q))); S.p = points('spray', Q.astype('f4'), rad, S.dm, np.repeat(dv, m, 0))
        if S.fog:
            S.fog.clear()
            if len(D) > 200:
                H = 3 * h; a = D.min(0) - 5 * H; b = D.max(0) + 5 * H; nn = np.minimum(np.ceil((b - a) / H).astype(int), 260); W = np.histogramdd(D, bins=nn, range=[(p, p + k * H) for p, k in zip(a, nn)])[0].astype('f4'); W = gaussian_filter(W, .9) * .5 + gaussian_filter(W, 2.4) * .8; W[:, :, 0] = 0; S.fog.put(dict(density=np.minimum(W * .05 * S.wild, 6.) / H), 'dust', H, a)
PLACE = {}
def place(f): PLACE[f.__name__] = f; return f
def mats(day=True):
    M = CV.palette((.5, .5, .5)); M.update(sheet=hull(), floor=solid2('deckm', (.16, .055, .04), 3.), steel=mat('girder', (.50, .13, .02), .45, .1)[0], slab=solid2('conc', (.40, .39, .37), 6.), stud=solid2('asph', (.09, .09, .095), 3.), white=solid2('whi', (.72, .72, .70), 4.)); M.update({k: box_('c' + k, c) for k, c in dict(board=(.03, .10, .30), roof=(.50, .07, .02), soft=(.03, .22, .10), body=(.42, .42, .40), plaster=(.55, .30, .03)).items()}); return M
def land(z, x0, col=(.15, .145, .14)): flat('land', solid2('landm', col, 40.), x0, -60000, 60000, 60000, z)
def skyline_(x0, z, n=260, seed=3, spread=1500., far=2200.):      # city far behind, still
    r = np.random.default_rng(seed); x = x0 + r.uniform(0, far, n); y = r.uniform(-spread, spread, n); H = np.clip(r.lognormal(math.log(50), .6, n) * (1 + 1.6 * np.exp(-(y / 420) ** 2)), 15, 330); C = np.c_[x, y, z + H / 2]; Sz = np.c_[r.uniform(26, 48, (n, 2)), H]
    for i, (nm, c) in enumerate((('w1', (.34, .35, .36)), ('w2', (.12, .17, .21)), ('w3', (.36, .24, .17)))): k = np.arange(n) % 3 == i; o = boxes('far' + nm, C[k], Sz[k], NV.wins('f' + nm, c, .02, em=.2)); V = np.zeros(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', V); attr(o, 'rest', V.reshape(-1, 3), 'FLOAT_VECTOR')
@place
def pier(): sky(32, 120, .11, turb=1.6); land(20.9, 96.); skyline_(420, 20.9); return dict(haze=9000.)
@place
def bridge(): sky(14, 215, .13, turb=2.5); [flat(f'bank{s}', solid2(f'bk{s}', (.10, .12, .05), 30.), -60000, min(s * 262, s * 60000), 60000, max(s * 262, s * 60000), 40.) for s in (-1, 1)]; return dict(haze=7000.)
@place
def city(): sky(24, 140, .12, turb=2.); flat('street', solid2('asph2', (.13, .13, .135), 12.), 0, -60000, 60000, 60000, -.05); skyline_(1050, 0, 300); return dict(land=0., haze=6500., mats=dict(white=NV.wins('w1', (.46, .45, .42), .03, em=.3, panel=True), glass=NV.wins('w2', (.10, .15, .19), .03, em=.3, panel=True), brick=NV.wins('w3', (.34, .16, .10), .03, em=.3, panel=True)))
CITYM = lambda: dict(white=NV.wins('w1', (.46, .45, .42), .03, em=.3, panel=True), glass=NV.wins('w2', (.10, .15, .19), .03, em=.3, panel=True), brick=NV.wins('w3', (.34, .16, .10), .03, em=.3, panel=True))
@place
def harbour(): sky(17, 150, .12, turb=2.2); flat('street', solid2('asph2', (.13, .13, .135), 12.), 300, -60000, 60000, 60000, -.05); skyline_(860, 0, 300); return dict(land=300., haze=7500., mats=CITYM())
@place
def mega(): sky(26, 118, .125, turb=2.2); flat('street', solid2('asph2', (.13, .13, .135), 12.), -20, -60000, 60000, 60000, -.05); skyline_(985, 0, 2600, spread=3200., far=3800.); return dict(land=-20., haze=11000., sc=3.2, wild=.3, mats=CITYM())
class Scene:
    def __init__(S, root, name):
        S.d = f'{root}/{name}'; S.G = dict(np.load(S.d + '/geo.npz')); S.name = name; S.K = PLACE[name](); M = mats(); M.update(S.K.get('mats', {})); S.sea = Sea(S.G, land=S.K.get('land'), sc=S.K.get('sc', 1.), wild=S.K.get('wild', 1.), up=1 if name == 'mega' else 2, mirror=name == 'mega', drop_=.55 if name == 'mega' else .75); S.parts = CV.Parts(S.G, M) if 'X' in S.G else None; S.eye = None; haze(S.K['haze'], (.55, .64, .76), .55)
    def frame(S, f):
        z = np.load(f'{S.d}/{f:04d}.npz')
        if S.parts: p = f'{S.d}/{f + 1:04d}.npz'; y = np.load(p) if os.path.exists(p) else z; S.parts.set(z['x'], z['q'] / 32767., y['x'], y['q'] / 32767.)
        for o in getattr(S, 'mir', []): bpy.data.objects.remove(o, do_unlink=True)
        S.sea.frame(z, S.eye)
        if S.name == 'mega':      # the coast goes on: mirror images of the water, the spray and the city on both sides
            S.mir = []; L = S.sea.hi[1] - S.sea.lo[1]
            for o in list(bpy.context.scene.collection.all_objects):
                if o.type not in ('MESH', 'VOLUME', 'POINTCLOUD', 'CURVES') or o.name.startswith(('sea', 'street', 'far', 'land')) or o.type == 'VOLUME' and o.name.startswith('haze') or o.hide_render: continue
                if o.type == 'MESH' and max(o.dimensions) > 9000: continue
                for k in (-1, 1): q = o.copy(); q.matrix_world = __import__('mathutils').Matrix(((1, 0, 0, 0), (0, -1, 0, k * L), (0, 0, 1, 0), (0, 0, 0, 1))) @ o.matrix_world; bpy.context.scene.collection.objects.link(q); S.mir.append(q)
if __name__ == '__main__':
    root, name, out, fr, pct, spp = sys.argv[1:7]; os.makedirs(out, exist_ok=True); sc, co = start(pct, spp); t0 = time.time(); S = Scene(root, name); print('built', round(time.time() - t0, 1), flush=True); v = lambda s: tuple(float(a) for a in s.split('/')); cam = [(v(a), v(b), float(c)) for a, b, c in [s.split(':') for s in sys.argv[7:]]]
    for f in [int(x) for x in fr.split(',')]:
        for j, (e, g, fov) in enumerate(cam): t0 = time.time(); S.eye = np.array(e); S.frame(f); t1 = time.time(); aim(co, dict(eye=e, tgt=g, fov=fov), 1); aim(co, dict(eye=e, tgt=g, fov=fov), 2); sc.frame_set(1); sc.render.filepath = f'{out}/{name}_{j}_{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', name, f, 'set', round(t1 - t0, 1), 'draw', round(time.time() - t1, 1), flush=True)
