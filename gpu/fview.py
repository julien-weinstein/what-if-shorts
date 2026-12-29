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
@sets
def tower():      # office tower at the end of a straight avenue, others around it
    import wview as WV; sky(30, 215, .085, turb=1.6); flat('g', solid2('asph', (.20, .195, .18), 30.), -30000, -30000, 30000, 30000, -.02); flat('road', solid2('road', (.075, .075, .08), .8), -3000, -7, 3000, 7, .012); boxes('dash', [(x, y, .016) for x in np.arange(-300, 300, 9.) for y in (-3.5, 3.5)], [(4., .16, .006)] * (2 * len(np.arange(-300, 300, 9.))), mat('ln', (.72, .72, .68), .7)[0]); r = np.random.default_rng(11)
    L = [(x + r.uniform(-4, 4), s * (62 + 62 * j) + r.uniform(-3, 3), r.uniform(30, 46), r.uniform(28, 40), r.uniform(45, 170), r.integers(0, 2), 0.) for x in range(-330, 460, 62) for s in (-1, 1) for j in range(4) if not (s < 0 and j < 2 and -200 < x < 60)]; skyline(L, r); trees([(x, s * 11., r.uniform(5, 8)) for x in range(-200, 200, 13) if not -5 < x < 40 for s in (-1, 1)], r)
    P = CV.palette(); P.update(slab=solid2('conc', (.40, .385, .36), 1.6), steel=mat('col', (.16, .15, .15), .6, .5)[0], glass=mat('skin', (.05, .15, .20), .06, .75)[0]); return dict(pal=P, haze=2600., dust=(.55, .52, .47))
@sets
def towers(): return SETS['tower']()
def recolour(G):      # every track its own colour: spare material names stand for paints
    k = np.clip(np.round((G['X'][:, 0] - 4.) / 5.2), 0, 4).astype(int); m = G['mat'] == B.NAMES.index('sheet'); G['mat'] = np.where(m, np.array([B.NAMES.index(q) for q in ('roof', 'brick', 'plaster', 'white', 'soft')])[k], G['mat'])
class Show:
    def __init__(S, name):
        S.k = name; S.d = f'{ROOT}/{name}'; S.G = dict(np.load(S.d + '/geo.npz')); S.c = int(S.G['car']); S.slow = float(S.G['slow']); S.v = float(S.G['kmh']) / 3.6; name == 'train' and recolour(S.G); pl = S.G['plan']; S.tm = np.r_[0, np.cumsum(1 / 30 / pl)]; S.K = SETS[name](); S.P = CV.Parts(S.G, S.K['pal'], skip=(S.c,)); S.car, S.wh = HC.car(); c0 = np.load(S.d + '/0000.npz')['car']; S.x0, S.z0 = float(c0[0]), float(c0[2]); S.K.get('haze') and haze(S.K['haze'])
        for o in [S.car, *S.wh]: o.rotation_mode = 'XYZ'
        S.vo = None; S.nk = 0; v = S.dm = bpy.data.materials.new('dustv'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumePrincipled'); a = nd(t, 'ShaderNodeAttribute', attribute_name='density'); k = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); k.inputs[1].default_value = 57. * S.K.get('dk', 1.); t.links.new(a.outputs['Fac'], k.inputs[0]); t.links.new(k.outputs[0], p.inputs['Density']); p.inputs['Density Attribute'].default_value = ''; p.inputs['Color'].default_value = (*np.clip(np.array(S.K.get('dust', (.55, .52, .47))) ** .35, 0, .95), 1); p.inputs['Anisotropy'].default_value = .3; e = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); e.inputs[1].default_value = .05; t.links.new(k.outputs[0], e.inputs[0]); t.links.new(e.outputs[0], p.inputs['Emission Strength']); p.inputs['Emission Color'].default_value = (.50, .52, .56, 1); t.links.new(p.outputs[0], o.inputs['Volume'])
    def dust(S, f):
        if S.vo: drop(S.vo); S.vo = None
        p = f'{S.d}/d{f:04d}.npz'
        if not os.path.exists(p): return
        z = np.load(p); d = (z['d'].astype('f4') / 255) ** 2 * float(z['m']); h = float(z['h'])
        if d.max() < 1e-6: return
        for ax in range(3): m = d.shape[ax]; i = np.arange(m); e = np.clip((np.minimum(i, m - 1 - i) if ax < 2 else m - 1 - i) / (.08 * m), 0, 1); d = d * (e * e * (3 - 2 * e)).reshape([-1 if q == ax else 1 for q in range(3)]).astype('f4')
        g = vdb.FloatGrid(); g.copyFromArray(d, tolerance=float(d.max()) * 1e-4); g.name = 'density'; g.transform = vdb.createLinearTransform(h); g.transform.postTranslate(tuple(z['lo'] + h / 2)); g.gridClass = vdb.GridClass.FOG_VOLUME; S.nk += 1; w = f'/tmp/fd{os.getpid()}_{S.k}_{f}_{S.nk}.vdb'; vdb.write(w, grids=[g]); v = bpy.data.volumes.new('d'); v.filepath = w; v.materials.append(S.dm); S.vo = link(bpy.data.objects.new('d', v)); [os.remove(o) for o in [getattr(S, 'old', '')] if o and os.path.exists(o)]; S.old = w
    def X(S, g): return S.x0 + S.v * float(np.interp(g, np.arange(len(S.tm)), S.tm)) if g >= 0 else S.x0 + S.v * g * S.tm[1]
    def frame(S, f):
        z = np.load(f'{S.d}/{f:04d}.npz'); p = f'{S.d}/{f + 1:04d}.npz'; y = np.load(p) if os.path.exists(p) else z; S.P.set(z['x'], z['q'], y['x'], y['q'])
        S.dust(f)
        for g in (f - 1, f, f + 1):
            x = S.X(g); S.car.location = (x, 0, S.z0); S.car.keyframe_insert('location', frame=g)
            for w in S.wh: w.rotation_euler.y = x / HC.WR; w.keyframe_insert('rotation_euler', frame=g)
        for o in [S.car, *S.wh]: lin(o)
        return S.X(f)
def lin(o):
    a = o.animation_data.action
    for L in a.layers:
        for s in L.strips:
            for b in s.channelbags:
                for c in b.fcurves:
                    for k in c.keyframe_points: k.interpolation = 'LINEAR'
def aim(co, X, cam, g):      # X = how far the car has come
    e, t, fov, *fl = cam.split(':'); ft = float(fl[1]) if len(fl) > 1 else 1.; fl = float(fl[0]) if fl else 1.; e = np.array([float(q) for q in e.split(',')]); t = np.array([float(q) for q in t.split(',')]); e[0] += X * fl; t[0] += X * ft; co.location = e; co.rotation_euler = (Vector(t) - Vector(e)).to_track_quat('-Z', 'Y').to_euler(); co.data.sensor_fit = 'HORIZONTAL'; co.data.angle = math.radians(float(fov)); [co.keyframe_insert(k, frame=g) for k in ('location', 'rotation_euler')]
if __name__ == '__main__':
    name, out, fr, pct, spp = sys.argv[1:6]; sc, co = CV.start(pct, spp); sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; S = Show(name); os.makedirs(out, exist_ok=True); import time
    for f in [int(q) for q in fr.split(',')]:
        t0 = time.time(); X = S.frame(f)
        for j, cam in enumerate(sys.argv[6:]):
            for g in (f - 1, f, f + 1): aim(co, S.X(g), cam, g)
            lin(co); sc.frame_set(f); sc.render.filepath = f'{out}/{f:04d}_{j}.jpg'; bpy.ops.render.render(write_still=True); print('done', f, j, f'{time.time() - t0:.0f}s', flush=True)
