# Draw long-form #10 (wind).   python wview.py ROOT SCENE KMH OUT f0,f1.. PCT SPP eye:tgt:fov ..   ; also used by wfilm.py. 1920 x 1080.
import sys, os, math, time; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy; from bkit import *; from mathutils import Matrix; import bview as BV; from bview import start, solid2, solid, flat, trees, haze, ground_city, boxuv, vdb
import cview as CV, build as B, wind as W_
from scipy.ndimage import gaussian_filter
def bigpal():      # skyscrapers, iron, stone
    P = CV.palette((.86, .72, .34)); g, t, b = mat('sky_glass', (.10, .17, .20), .04, .2, spec=1.); b.inputs['Base Color'].default_value = (.07, .13, .16, 1); P2 = dict(P, light=mat('lightm', (.10, .22, .16), .5)[0], glass=P['glass']); return P2
def stonemat(c=(.62, .50, .33)):      # weathered limestone, streaked in courses
    m = solid2('stone', c, 14.); return m
VK = [0]      # every volume file needs its own name for the whole run, or Blender draws an old one
class Fog:      # volumes: fog where the air is chilled by expanding, dust carried off, glow where it is hot enough to shine
    def __init__(S, sc, dust=(.42, .33, .24), fog=1., dk=1.):
        S.sc = sc; S.k = 0; S.o = []; S.old = []; S.fog = fog; S.dk = dk; S.m = {}
        for n, c, an in (('dust', dust, .3), ('fog', (.95, .96, .98), .5)):
            v = bpy.data.materials.new('dust' + n); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumePrincipled'); p.inputs['Color'].default_value = (*np.clip(np.array(c) ** .4, 0, .97), 1); p.inputs['Density'].default_value = 1.; p.inputs['Density Attribute'].default_value = 'density'; p.inputs['Anisotropy'].default_value = an; t.links.new(p.outputs[0], o.inputs['Volume']); S.m[n] = v
        v = bpy.data.materials.new('dustglow'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); a = nd(t, 'ShaderNodeAttribute', attribute_name='temperature'); mr = nd(t, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 900.; mr.inputs['From Max'].default_value = 5200.; t.links.new(a.outputs['Fac'], mr.inputs[0]); bb = nd(t, 'ShaderNodeValToRGB'); [setattr(bb.color_ramp.elements[k], q, v) for k, q, v in ((0, 'color', (1., .09, .004, 1)), (1, 'color', (.80, .88, 1., 1)))]; [setattr(bb.color_ramp.elements.new(x), 'color', (*c, 1)) for x, c in ((.20, (1., .22, .015)), (.45, (1., .48, .09)), (.70, (1., .80, .45)))]; t.links.new(mr.outputs[0], bb.inputs[0]); e = nd(t, 'ShaderNodeEmission'); t.links.new(bb.outputs[0], e.inputs['Color']); d = nd(t, 'ShaderNodeAttribute', attribute_name='density'); t.links.new(d.outputs['Fac'], e.inputs['Strength']); t.links.new(e.outputs[0], o.inputs['Volume']); S.m['glow'] = v
    def put(S, G, m, h, lo):      # G = {grid name: array}
        gs = []; w, k = getattr(S, 'reps', None) or (0, 0)
        if w:      # one wide volume: the middle w metres of the box, side by side 2k + 1 times
            n = min(int(round(w / h)), next(iter(G.values())).shape[1]); a0 = (next(iter(G.values())).shape[1] - n) // 2; c = lo[1] + (a0 + n / 2) * h; G = {q: gaussian_filter(np.concatenate([a[:, a0:a0 + n]] * (2 * k + 1), 1), (0, 1.2, 0)) for q, a in G.items()}; lo = np.array([lo[0], c - (k + .5) * n * h, lo[2]])
            y = np.linspace(-1, 1, n * (2 * k + 1)); G = {q: a if q == 'temperature' else a * np.clip((1 - np.abs(y)) / .12, 0, 1)[None, :, None] for q, a in G.items()}
        for n, a in G.items(): g = vdb.FloatGrid(); g.copyFromArray(a.astype('f4'), tolerance=float(np.abs(a).max()) * 1e-4); g.name = n; g.transform = vdb.createLinearTransform(float(h)); g.transform.postTranslate(tuple(np.asarray(lo, float) + h / 2)); g.gridClass = vdb.GridClass.FOG_VOLUME; gs.append(g)
        VK[0] += 1; w = f'/tmp/w{os.getpid()}_{VK[0]}.vdb'; vdb.write(w, grids=gs); v = bpy.data.volumes.new('v'); v.filepath = w; v.materials.append(S.m[m]); S.o.append(link(bpy.data.objects.new('v', v))); S.old.append(w)
    def clear(S): D = {o.data for o in S.o}; [bpy.data.objects.remove(o) for o in S.o]; [bpy.data.volumes.remove(d) for d in D]; [os.path.exists(w) and os.remove(w) for w in S.old]; S.o, S.old = [], []
def edge(d, w0=.08, skip_y=False):
    for ax in (0, 2) if skip_y else (0, 1, 2): w = w0 if ax != 0 else max(w0, .16); m = d.shape[ax]; e = np.clip((np.minimum(np.arange(m), m - 1 - np.arange(m)) if ax < 2 else m - 1 - np.arange(m)) / (w * m), 0, 1); d = d * (e * e * (3 - 2 * e)).reshape([-1 if q == ax else 1 for q in range(3)])
    return d
class Trees:      # a worked-out formula: each tree is a stiff trunk hinged at the ground; drag on the crown against its own weight. Trunks snap above about 42 m/s (150 km/h)
    def __init__(S, P, U):
        S.U = U; S.H = np.array([p[2] for p in P]); k = set(bpy.data.objects.keys()); trees(P, np.random.default_rng(3)); S.O = []; new = [o for o in bpy.data.objects if o.name not in k]
        for i, p in enumerate(P): S.O.append([o for o in new if abs(o.location.x - p[0]) < 1e-3 and abs(o.location.y - p[1]) < 1e-3])
        S.P = [S.run(i, p) for i, p in enumerate(P)]
    def run(S, i, p, N=400):
        h = p[2]; m = 400. * (h / 8) ** 3; A = .4 * h * h; L = .65 * h; I = 1.2 * m * L * L; r = np.random.default_rng(i); th = w = x = u = 0.; free = False; out = []; dt = 1 / 300; lim = r.uniform(38, 46); late = r.uniform(0, .5)
        for n in range(N * 10):
            t = max(0., n * dt - late - p[0] / max(20., S.U)); g = min(1., t / .5); v = S.U * g * g * (3 - 2 * g) * (1 + .12 * math.sin(3.1 * t + i) + .06 * math.sin(7.3 * t + 2 * i)); rel = v - w * L * math.cos(th) - u; F = .6 * .3 * A * rel * abs(rel)
            if not free and v < lim and th < .5: K = 60000. * (h / 8) ** 3; al = (F * L * math.cos(th) - K * th - 2 * .15 * math.sqrt(K * I) * w) / I
            else: free = True; al = (F * L * math.cos(th) + m * 9.81 * L * math.sin(th)) / I
            w += al * dt; th += w * dt
            if th > 1.52: th = 1.52; w = 0.
            if free and th > .4 and S.U > 80: u += (F / m - (4. if th > 1.5 else 0.) * (u > 0)) * dt; x += u * dt
            if n % 10 == 0: out.append((th, x))
        return out
    def frame(S, f):
        for i, L in enumerate(S.O):
            for o in L:
                o.rotation_mode = 'QUATERNION'; o.animation_data_clear(); b = o.get('x0'); b = o['x0'] = o.location.x if b is None else b
                for k in (0, 1, 2): th, x = S.P[i][min(max(0, f + k - 1), len(S.P[i]) - 1)]; o.location.x = b + x; o.location.z = .12 * S.H[i] * math.sin(th); o.rotation_quaternion = (Matrix.Rotation(th, 4, 'Y') @ Matrix.Rotation(i * 1.7, 4, 'Z')).to_quaternion(); o.keyframe_insert('location', frame=k); o.keyframe_insert('rotation_quaternion', frame=k)
class Scene:
    def __init__(S, root, name, kmh, dust=True):
        S.d = f'{root}/{name}{kmh}'; S.G = dict(np.load(S.d + '/geo.npz')); import wsim; S.c = SCALE[name]; KMH[0] = kmh; K = SETS[name](); S.K = K; M = bigpal(); M.update(K.get('mats', {})); S.P = CV.Parts(S.G, M); S.copies(K, M); S.U = float(S.G['U']); S.f = None; S.lo, S.hi, S.h = S.c; S.fog = Fog(1., K.get('dust', (.42, .33, .24))); S.dm = mat('specks', K.get('speck', (.30, .22, .14)), .9)[0]; S.sp = None; S.m = K.get('m', 2); S.kg = K.get('dk', 1.); S.fog.reps = K.get('wide'); S.T = Trees(K['trees'], S.U) if K.get('trees') else None; K.get('haze') and haze(K['haze'], *((.20, .13, .10), .30) if K.get('dusk') else ())
    def copies(S, K, M):      # the same simulation all around: moved, mirrored across the wind (still true), and a few frames later
        S.V = []; R = K.get('reps', []); n = K.get('lags', [2, 5, 9]); col = K.get('cols', [None] * len(n))
        for j, lag in enumerate(n):
            mine = R[j::len(n)]
            if not mine: continue
            P = CV.Parts(S.G, dict(M, **(col[j] if isinstance(col[j], dict) else CV.palette(*col[j]) if col[j] else {})), name=f'copy{j}'); S.V.append((lag, P))
            for i, (x, y, z, m) in enumerate(mine): o = P.o if i == 0 else link(P.o.copy()); o.location = (x, y, z); o.scale = (1, -1 if m else 1, 1)
    def ed(S, a, w=.08): return edge(a, w, skip_y=bool(S.fog.reps))
    def at(S, f): p = f'{S.d}/{f:04d}.npz'; return np.load(p) if os.path.exists(p) else None
    def frame(S, f):
        for lag, P in S.V: a = S.at(max(0, f - lag)); b = S.at(max(0, f - lag + 1)) or a; P.set(a['x'], a['q'], b['x'], b['q'])
        S.T and S.T.frame(f)
        z = np.load(f'{S.d}/{f:04d}.npz'); p = f'{S.d}/{f + 1:04d}.npz'; y = np.load(p) if os.path.exists(p) else z; S.P.set(z['x'], z['q'], y['x'], y['q']); S.fog.clear(); drop(S.sp); S.sp = None; lo, hi = np.array(S.lo, float), np.array(S.hi, float); L = hi - lo
        if 'd' in z:
            d, v = z['d'], z['dv'].astype('f4'); k = np.linalg.norm(v, axis=1) > .5; k &= (d[:, 2] > .035 * S.h * 4)
            if S.K.get('specks'): n = S.K['specks']; r = np.random.default_rng(3).lognormal(0, .5, len(d))[:n][k[:n]] * S.K.get('sr', .006); S.sp = points('specks', d[:n][k[:n]], r, S.dm, v[:n][k[:n]])
            q = S.h * 2; n = np.ceil(L / q).astype(int); H, _ = np.histogramdd(d[k], bins=n, range=list(zip(lo, lo + n * q))); H = S.ed(gaussian_filter(H.astype('f4'), 1.1)); amt = S.kg * min(1., (S.U / 220.)) ** 1.5 * min(1., f / 40.) ** 2
            if amt > .01 and H.max() > 0: S.fog.put(dict(density=H * amt / max(1e-6, len(d) / n.prod()) * .022 / max(1., L[2] / 40)), 'dust', q, lo)
        a = f'{S.d}/a{f:04d}.npz'
        if os.path.exists(a):
            A = np.load(a); T, r = A['T'].astype('f4'), A['r'].astype('f4'); q = S.h * S.m; T = np.where(T <= 0, 288., T); st = 288. + S.U ** 2 / 2009.; T = np.minimum(T, st * 1.02); fog = edge(gaussian_filter(np.clip((268. - T) / 45., 0, 1), .7)) * (S.U < 700)
            if fog.max() > .02: S.fog.put(dict(density=fog * S.K.get('fk', .02)), 'fog', q, lo)
            R = W_.hot(T); g = np.where(R > 850, (R / 3000.) ** 4 * np.clip(r / 1.2, .1, 8) ** .5, 0)
            if g.max() > 0 and st > 1000: g = S.ed(gaussian_filter(g, .6), .04); S.fog.put(dict(density=g * S.K.get('gk', .4), temperature=gaussian_filter(R, .6)), 'glow', q, lo)
SCALE = dict(yard=((-14, -14, 0), (24, 11, 12), .25), tower=((-70, -80, 0), (210, 80, 180), 1.6), city=((-110, -150, 0), (450, 150, 210), 3.), eiffel=((-120, -110, 0), (420, 110, 340), 2.8), pyramid=((-230, -210, 0), (560, 210, 270), 4.))
SETS = {}; KMH = [0]
def sets(f): SETS[f.__name__] = f; return f
def downtown(px, py, nx, ny, sink=0., jit=0.):
    r = np.random.default_rng(5); return [(i * px + r.uniform(-jit, jit), j * py + r.uniform(-jit, jit), -r.uniform(0, 1) * sink * min(1, math.hypot(i, j) / 1.5), (i + j) % 2) for i in range(0, nx + 1) for j in range(-ny, ny + 1) if i or j]
def skin(n, c, rough=.06, metal=.75): m = mat('skin' + n, c, rough, metal)[0]; return dict(glass=m)      # coated office glass
SKINS = lambda: [skin('b', (.05, .16, .26)), skin('z', (.30, .17, .08)), skin('t', (.06, .20, .18)), skin('s', (.34, .38, .42))]
river = lambda x: flat('river', mat('river', (.012, .035, .045), .09, spec=.6)[0], -30000, -30000, x, 30000, .3)
asph = lambda: flat('g', solid2('asph', (.085, .085, .088), 60.), -40000, -40000, 40000, 40000, -.05)
def grey(el=26, rot=215, s=.085, turb=2.5): sky(el, rot, s, turb=turb)
@sets
def yard():
    r = np.random.default_rng(3); sky(30, 200, .075, turb=2.0); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('road', solid2('road', (.075, .075, .08), .8), -600, -19.5, 600, -12.5, .012); boxes('dash', [(x, -16, .016) for x in np.arange(-200, 200, 6.)], [(2.5, .14, .006)] * 67, mat('ln', (.72, .72, .68), .7)[0]); flat('path', solid2('conc', (.40, .39, .37), .5), -.7, -9.2, .7, -3.6, .014)
    X = [(i * 23. + (6 if j else 0), j, k) for k in range(-4, 5) for j in (0, 1) for i in range(-6, 8)]; R = [(x, (-31.5 if j else 0) + k * 78. + .8 * math.sin(x * 7 + k), 0, j) for x, j, k in X if not (j == 0 and k == 0 and abs(x) < 1)]
    T = [(x + r.uniform(-2, 2), y + r.uniform(-2, 2), r.uniform(6, 10)) for k in range(-3, 4) for x in np.arange(-130, 160, 17.) for y in (14. + k * 78, -45. + k * 78)]; [flat(f'rd{k}', solid2('road', (.075, .075, .08), .8), -600, -19.5 + k * 78, 600, -12.5 + k * 78, .012) for k in range(-4, 5) if k]
    CV.lawn(60, lambda x, y: ((y > -12) | (y < -20)) & ~((np.abs(x) < 1.1) & (y < -3) & (y > -9.8)) & ~((np.abs(x) < 4.3) & (np.abs(y) < 3.6))); return dict(haze=700., specks=9000, sr=.007, speck=(.16, .13, .05), dk=.12, dust=(.45, .40, .30), reps=R, trees=T, lags=[1, 3, 5, 8], cols=[((.70, .66, .55), (.13, .12, .125)), ((.42, .52, .46), (.20, .10, .075)), ((.66, .42, .34), (.10, .11, .13)), ((.74, .74, .72), (.20, .10, .075))])
@sets
def tower(): grey(24, 205); asph(); river(-95); return dict(dk=.4, haze=2600., specks=20000, sr=.12, dust=(.50, .46, .40), fk=.03, wide=(100, 5), reps=downtown(104, 100, 7, 8, 80, 9), lags=[2, 6, 11, 14], cols=SKINS(), mats=skin('m', (.05, .15, .20)))
@sets
def city(): (sky(4.5, 235, .05, turb=2.) if KMH[0] > 5000 else grey(16, 205)); asph(); river(-130); return dict(dusk=KMH[0] > 5000, haze=3200., specks=30000, sr=.18, dust=(.50, .45, .38), fk=.03, reps=downtown(330, 240, 3, 4), lags=[2, 5, 8], cols=SKINS()[1:], mats=skin('m', (.05, .15, .20)), gk=.22, wide=(240, 2))
@sets
def eiffel(): grey(24, 200); flat('park', solid2('lawnm', (.10, .085, .045), 9.), -30000, -30000, 30000, 30000, 0); return dict(haze=2600., specks=20000, sr=.14, mats=dict(steel=mat('iron', (.23, .13, .065), .55, .3)[0]), gk=.05, dk=.22)
@sets
def pyramid(): sky(5, 235, .045, turb=2.); flat('g', solid2('sand', (.40, .28, .15), 30.), -30000, -30000, 30000, 30000); return dict(haze=5000., specks=30000, sr=.35, speck=(.45, .33, .18), dust=(.60, .47, .30), dk=.8, dusk=1, mats=dict(slab=stonemat()), gk=.02 if KMH[0] < 20000 else .004)
if __name__ == '__main__':
    root, name, kmh, out, fr, pct, spp = sys.argv[1:8]; os.makedirs(out, exist_ok=True); sc, co = start(pct, spp); t0 = time.time(); S = Scene(root, name, int(kmh)); print('built', round(time.time() - t0, 1), flush=True); v = lambda s: tuple(float(a) for a in s.split('/')); cam = [(v(a), v(b), float(c)) for a, b, c in [s.split(':') for s in sys.argv[8:]]]
    for f in [int(x) for x in fr.split(',')]:
        for j, (e, g, fov) in enumerate(cam): t0 = time.time(); S.frame(f) if j == 0 else 0; aim(co, dict(eye=e, tgt=g, fov=fov), 1); sc.frame_set(1); sc.render.filepath = f'{out}/{name}{kmh}_{j}_{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', name, f, round(time.time() - t0, 1), flush=True)
