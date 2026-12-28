# Draw long-form #10 (wind).   python wview.py ROOT SCENE KMH OUT f0,f1.. PCT SPP eye:tgt:fov ..   ; also used by wfilm.py. 1920 x 1080.
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy; from bkit import *; import bview as BV; from bview import start, solid2, solid, flat, trees, haze, ground_city, boxuv, vdb
import cview as CV, build as B, wind as W_
from scipy.ndimage import gaussian_filter
def bigpal():      # skyscrapers, iron, stone
    P = CV.palette((.86, .72, .34)); g, t, b = mat('sky_glass', (.10, .17, .20), .04, .2, spec=1.); b.inputs['Base Color'].default_value = (.07, .13, .16, 1); P2 = dict(P, light=mat('lightm', (.10, .22, .16), .5)[0], glass=P['glass']); return P2
def stonemat(c=(.62, .50, .33)):      # weathered limestone, streaked in courses
    m = solid2('stone', c, 14.); return m
class Fog:      # volumes: fog where the air is chilled by expanding, dust carried off, glow where it is hot enough to shine
    def __init__(S, sc, dust=(.42, .33, .24), fog=1., dk=1.):
        S.sc = sc; S.k = 0; S.o = []; S.old = []; S.fog = fog; S.dk = dk; S.m = {}
        for n, c, an in (('dust', dust, .3), ('fog', (.95, .96, .98), .5)):
            v = bpy.data.materials.new('dust' + n); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumePrincipled'); p.inputs['Color'].default_value = (*np.clip(np.array(c) ** .4, 0, .97), 1); p.inputs['Density'].default_value = 1.; p.inputs['Density Attribute'].default_value = 'density'; p.inputs['Anisotropy'].default_value = an; t.links.new(p.outputs[0], o.inputs['Volume']); S.m[n] = v
        v = bpy.data.materials.new('dustglow'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); a = nd(t, 'ShaderNodeAttribute', attribute_name='temperature'); bb = nd(t, 'ShaderNodeBlackbody'); t.links.new(a.outputs['Fac'], bb.inputs[0]); e = nd(t, 'ShaderNodeEmission'); t.links.new(bb.outputs[0], e.inputs['Color']); d = nd(t, 'ShaderNodeAttribute', attribute_name='density'); t.links.new(d.outputs['Fac'], e.inputs['Strength']); t.links.new(e.outputs[0], o.inputs['Volume']); S.m['glow'] = v
    def put(S, G, m, h, lo):      # G = {grid name: array}
        gs = []
        for n, a in G.items(): g = vdb.FloatGrid(); g.copyFromArray(a.astype('f4'), tolerance=float(np.abs(a).max()) * 1e-4); g.name = n; g.transform = vdb.createLinearTransform(float(h)); g.transform.postTranslate(tuple(np.asarray(lo, float) + h / 2)); g.gridClass = vdb.GridClass.FOG_VOLUME; gs.append(g)
        S.k += 1; w = f'/tmp/w{os.getpid()}_{S.k}.vdb'; vdb.write(w, grids=gs); v = bpy.data.volumes.new('v'); v.filepath = w; v.materials.append(S.m[m]); S.o.append(link(bpy.data.objects.new('v', v))); S.old.append(w)
    def clear(S): [drop(o) for o in S.o]; [os.path.exists(w) and os.remove(w) for w in S.old]; S.o, S.old = [], []
def edge(d, w=.08):
    for ax in range(3): m = d.shape[ax]; e = np.clip((np.minimum(np.arange(m), m - 1 - np.arange(m)) if ax < 2 else m - 1 - np.arange(m)) / (w * m), 0, 1); d = d * (e * e * (3 - 2 * e)).reshape([-1 if q == ax else 1 for q in range(3)])
    return d
class Scene:
    def __init__(S, root, name, kmh, dust=True):
        S.d = f'{root}/{name}{kmh}'; S.G = dict(np.load(S.d + '/geo.npz')); import wsim; S.c = SCALE[name]; K = SETS[name](); S.K = K; M = bigpal(); M.update(K.get('mats', {})); S.P = CV.Parts(S.G, M); S.U = float(S.G['U']); S.f = None; S.lo, S.hi, S.h = S.c; S.fog = Fog(1., K.get('dust', (.42, .33, .24))); S.dm = mat('specks', K.get('speck', (.30, .22, .14)), .9)[0]; S.sp = None; S.m = K.get('m', 2); S.kg = K.get('dk', 1.); K.get('haze') and haze(K['haze'])
    def frame(S, f):
        z = np.load(f'{S.d}/{f:04d}.npz'); p = f'{S.d}/{f + 1:04d}.npz'; y = np.load(p) if os.path.exists(p) else z; S.P.set(z['x'], z['q'], y['x'], y['q']); S.fog.clear(); drop(S.sp); S.sp = None; lo, hi = np.array(S.lo, float), np.array(S.hi, float); L = hi - lo
        if 'd' in z:
            d, v = z['d'], z['dv'].astype('f4'); k = np.linalg.norm(v, axis=1) > .5; k &= (d[:, 2] > .035 * S.h * 4)
            if S.K.get('specks'): n = S.K['specks']; r = np.random.default_rng(3).lognormal(0, .5, len(d))[:n][k[:n]] * S.K.get('sr', .006); S.sp = points('specks', d[:n][k[:n]], r, S.dm, v[:n][k[:n]])
            q = S.h * 2; n = np.ceil(L / q).astype(int); H, _ = np.histogramdd(d[k], bins=n, range=list(zip(lo, lo + n * q))); H = edge(gaussian_filter(H.astype('f4'), 1.1)); amt = S.kg * min(1., (S.U / 220.)) ** 1.5
            if amt > .01 and H.max() > 0: S.fog.put(dict(density=H * amt / max(1e-6, len(d) / n.prod()) * .022 / max(1., L[2] / 40)), 'dust', q, lo)
        a = f'{S.d}/a{f:04d}.npz'
        if os.path.exists(a):
            A = np.load(a); T, r = A['T'].astype('f4'), A['r'].astype('f4'); q = S.h * S.m; T = np.where(T <= 0, 288., T); st = 288. + S.U ** 2 / 2009.; T = np.minimum(T, st * 1.02); fog = edge(gaussian_filter(np.clip((268. - T) / 45., 0, 1), .7)) * (S.U < 700)
            if fog.max() > .02: S.fog.put(dict(density=fog * S.K.get('fk', .02)), 'fog', q, lo)
            R = W_.hot(T); g = np.where(R > 850, (R / 3000.) ** 4 * np.clip(r / 1.2, .1, 8) ** .5, 0)
            if g.max() > 0 and st > 1000: g = edge(gaussian_filter(g, .6), .04); S.fog.put(dict(density=g * S.K.get('gk', .4), temperature=gaussian_filter(R, .6)), 'glow', q, lo)
SCALE = dict(yard=((-14, -14, 0), (24, 11, 12), .25), tower=((-70, -80, 0), (210, 80, 180), 1.6), city=((-110, -150, 0), (450, 150, 210), 3.), eiffel=((-120, -110, 0), (420, 110, 340), 2.8), pyramid=((-230, -210, 0), (560, 210, 270), 4.))
SETS = {}
def sets(f): SETS[f.__name__] = f; return f
def grey(el=26, rot=215, s=.085, turb=2.5): sky(el, rot, s, turb=turb)
@sets
def yard():
    r = np.random.default_rng(3); sky(30, 200, .075, turb=2.0); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('road', solid2('road', (.075, .075, .08), .8), -600, -19.5, 600, -12.5, .012); boxes('dash', [(x, -16, .016) for x in np.arange(-200, 200, 6.)], [(2.5, .14, .006)] * 67, mat('ln', (.72, .72, .68), .7)[0]); flat('path', solid2('conc', (.40, .39, .37), .5), -.7, -9.2, .7, -3.6, .014)
    CV.neighbours([(-24, 2, 0, 9.0), (24, 1, 0, 8.4), (43, 2, 0, 9.6), (-43, 1, 0, 8.4), (-24, -33, 180, 9.), (0, -34, 180, 9.6), (22, -33, 180, 8.4), (-12, 30, 0, 9.), (12, 31, 0, 9.)], 2); trees([(x, y, r.uniform(6, 10)) for x, y in ((-34, 14), (-12, 15), (13, 16), (33, 14), (52, 15), (-54, 12), (-36, -44), (11, -46), (36, -44), (-11, -47), (0, 46), (-28, 40), (30, 42))], r); CV.tile(98., 82.); CV.lawn(70, lambda x, y: ((y > -12) | (y < -20)) & ~((np.abs(x) < 1.1) & (y < -3) & (y > -9.8)) & ~((np.abs(x) < 4.3) & (np.abs(y) < 3.6))); return dict(haze=700., specks=9000, sr=.007, speck=(.16, .13, .05), dk=.35, dust=(.45, .40, .30))
@sets
def tower(): grey(); ground_city((-1500, 2600), (-1500, 1500), lambda x, y: -420 < x < 620 and -480 < y < 330); return dict(haze=2600., specks=20000, sr=.12, dust=(.50, .46, .40), fk=.03)
@sets
def city(): grey(); ground_city((-2600, 4200), (-2200, 2200), lambda x, y: -140 < x < 330 and -190 < y < 150); return dict(haze=3600., specks=30000, sr=.18, dust=(.50, .45, .38), fk=.03)
@sets
def eiffel(): grey(20); ground_city((-2600, 3600), (-2400, 2400), lambda x, y: -420 < x < 700 and -620 < y < 90); flat('park', solid2('lawnm', (.06, .10, .02), 6.), -420, -600, 760, 88, .02); r = np.random.default_rng(4); trees([(x, s * y + r.uniform(-3, 3), r.uniform(9, 14)) for x in np.arange(-280, 700, 14.) for s in (-1, 1) for y in (84, 96)], r, .6); return dict(haze=3200., specks=20000, sr=.14, mats=dict(steel=mat('iron', (.20, .115, .06), .55, .3)[0]), gk=.05)
@sets
def pyramid(): sky(26, 210, .08, turb=2.); BV.pyramid.__wrapped__() if hasattr(BV.pyramid, '__wrapped__') else None; m = solid2('sand', (.52, .37, .20), 30.); flat('g', m, -30000, -30000, 30000, 30000); return dict(haze=5000., specks=30000, sr=.35, speck=(.45, .33, .18), dust=(.60, .47, .30), dk=2., mats=dict(slab=stonemat()), gk=.02)
if __name__ == '__main__':
    root, name, kmh, out, fr, pct, spp = sys.argv[1:8]; os.makedirs(out, exist_ok=True); sc, co = start(pct, spp); t0 = time.time(); S = Scene(root, name, int(kmh)); print('built', round(time.time() - t0, 1), flush=True); v = lambda s: tuple(float(a) for a in s.split('/')); cam = [(v(a), v(b), float(c)) for a, b, c in [s.split(':') for s in sys.argv[8:]]]
    for f in [int(x) for x in fr.split(',')]:
        for j, (e, g, fov) in enumerate(cam): t0 = time.time(); S.frame(f) if j == 0 else 0; aim(co, dict(eye=e, tgt=g, fov=fov), 1); sc.frame_set(1); sc.render.filepath = f'{out}/{name}{kmh}_{j}_{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', name, f, round(time.time() - t0, 1), flush=True)
