# #189: What if a car tried to jump over BIGGER and BIGGER things?  Same car, same 45 degree ramp (lip 3 m up), more speed each time.
# The car's flight, crashes and damage come from the 3D soft-body simulation (softjump_sim.py 0..4 first; the tower: 4 910 1137 '' 113). Every shot plays at normal speed.
# Results: bus 50 km/h, house 66, jumbo 108 (hits the tail fin, drops on the rear wing, rolls off), stadium 222, tallest building 910 (838 m up, 26 s in the air, lands at ~380 km/h).
# Set dressing, not simulated: judges, desk pieces, scorecards, dust, small bits. Things are solid blocks in the simulation, so a real roof or tail would give way more.
# Coordinates here: +y = forward, +x = towards the camera (simulation x -> y, y -> -x).
import sys; sys.path[:0] = ['blender', 'long/any-height', 'long/no-friction']; import numpy as np, math
try: from softkit import *; import softkit as K; import bpy
except ImportError: import softcar as SC; CAR = SC.build(); NN = CAR['n']; NB = 40
FPS = 30; SET = dict(bounces=3, blur=.7); HAZE = None
P0 = CAR['P'] * [1, -1, 1]; FLIP = np.array([((CAR['P'] - p) ** 2).sum(1).argmin() for p in P0])
def _load(n):
    Z = np.load(f'out/bl/jump/{n}.npz'); X, W, A, fw = Z['X'].copy(), Z['W'].copy(), Z['A'].copy(), Z['fw'].copy(); W[0] = W[1]; mb = CAR['M'][:NN] / CAR['M'][:NN].sum(); cm = np.einsum('tnk,n->tk', X[:, :NN], mb)      # body only: torn-off wheels roll away
    if n == 'jumbo': m = np.float32([1, -1, 1]); w = [1, 0, 3, 2]; X = X[:, FLIP] * m; cm = cm * m; fw = fw * m; W = W[:, w] * np.float32([-1, 1, -1, 1]); A = A[:, w]    # mirror image, so the fall is on the camera's side
    r = lambda P: np.stack([-P[..., 1], P[..., 0], P[..., 2]], -1); return dict(X=r(X), A=A, W=np.concatenate([r(W[..., :3]), W[..., 3:]], -1), cm=r(cm).astype(float), fw=r(fw), dt=float(Z['dt']), v=float(Z['v']), sh=float(Z['sh']), sy=float(Z['sy']))
CACHE = {}
def RUN(n):
    if n not in CACHE: CACHE[n] = _load(n)
    return CACHE[n]
def at(n, q, key):   # state at simulation time q; before 0 the car is still coming up the tunnel
    R = RUN(n); a = R[key]; s = min(max(q, 0) / R['dt'], len(a) - 1.001); i = int(s); v = a[i] * (1 - (s - i)) + a[i + 1] * (s - i)
    if q < 0: d = math.hypot(R['v'] / 3.6, 9) * q; v = v + d / .32 if key == 'A' else v + np.array([0, d, d]) * .7071 if key in ('X', 'cm') else v
    return v
def _events(n):   # hard knocks: (time, strength 0-1, lowest point of the car)
    R = RUN(n); dt = R['dt']; v = np.gradient(R['cm'], dt, axis=0); w = int(.05 / dt) + 1; L = []; dv = np.linalg.norm(v[w:] - v[:-w] + [0, 0, 9.81 * w * dt], axis=1)
    for j in range(int(.9 / dt), len(dv) - 1):
        if dv[j] > 2.2 and dv[j] >= dv[max(0, j - w):j + w].max() and (not L or j * dt - L[-1][0] > .3): X = R['X'][j + w // 2][:NN]; L.append((j * dt + .02, float(np.clip(dv[j] / 20., .15, 1)), X[np.argsort(X[:, 2])[:12]].mean(0)))
    return L
EV = {n: _events(n) for n in ('bus', 'house', 'jumbo', 'stadium', 'tower')}; LAND = float(next(e[0] for e in EV['tower'] if e[1] > .9)); PL = at('tower', LAND, 'cm') * [1, 1, 0]; TIP = np.array([-RUN('tower')['sy'], RUN('tower')['sh'], 828.])
RUNT = LAND - 1.55    # the judges start to run
def sm(x): x = min(1., max(0., x)); return x * x * (3 - 2 * x)
_cen = {}
def cen(n, q, s=.09):   # smoothed car position, so the camera does not shake with it
    k = (n, round(q * 240)); 
    if k not in _cen: g = np.linspace(-2.2, 2.2, 15); w = np.exp(-g * g / 2); _cen[k] = (np.array([at(n, q + d * s, 'cm') for d in g]) * w[:, None]).sum(0) / w.sum()
    return _cen[k]
def follow(n, D, h, lead=.3, D1=None, T=9., k=.6, push=2., up=0.):
    def f(q): c = cen(n, q); d = D + ((D1 or D) - D) * sm((q - T + push / 2) / push); return c * [1, 1, k] + [d, d * lead, h * d / D + 1.], c * [1, 1, k] + [0, 1, .6 + .04 * d + up], 50
    return f
def cam_inside(q): c = cen('stadium', q); return np.array([66., 268., 56.]), c * .55 + np.array([0, 150, 34.]) * .45, 60      # from the far rim
def cam_wide(q): return np.array([1500., 960., 260.]), np.array([0., 890., 470.]), 52
def cam_tip(q): c = cen('tower', q); return TIP + [34, 40, -11.], c * .5 + (TIP + [0, 0, -4.]) * .5, 62
def cam_down(q): c = cen('tower', q); return c + [5, -7, 8.], c + [-1.2, 2, -4.], 62
def cam_end(q):
    c = cen('tower', q); u = q - LAND; k = 1 - sm((u + 3.3) / .6) * (1 - sm((u + 1.95) / .45)); e = PL + np.array([11.8, 10.2, 1.7]) * (1 - .22 * sm((u - 1.2) / 2.4)); near = PL + [-1.6, 1.4, 3.1]
    return e, (c * (1 - k) + near * k) if u < 0 else near * (1 - sm((u - .3) / 1.)) + (c * [1, 1, 0] + [0, 1.1, 1.9]) * sm((u - .3) / 1.), 56 - 42 * (1 - k)
# name, set, start, end, camera, scorecards, cards go up at, desk (x, y, z)
SHOTS = [('bus', 'sub', .2, 3.8, follow('bus', 16, 3., up=1.5), '555', 3.2, (-5.9, 28.5, .12)), ('house', 'sub', -.1, 4.8, follow('house', 24, 4.5, .3, 15, 3.4), '777', 4.1, (-5.9, 48.5, .12)),
         ('jumbo', 'air', .15, 7.9, follow('jumbo', 50, 10., .15, 21, 5.4), '222', 7.2, (7.4, 55.1, 0)), ('stadium', 'sta', -.15, 2.5, follow('stadium', 95, 28., .12, k=.74), None, 99, None), ('stadium', 'sta', 3.0, 5.2, cam_inside, None, 99, None), ('stadium', 'sta', 7.2, 10.7, follow('stadium', 34, 9., .1, 21, 9.3, .9, 1.6), '999', 10.0, (-17.5, 360.5, 0)),
         ('tower', 'cty', .0, 1.45, follow('tower', 34, 5., .1, k=1.), None, 99, None), ('tower', 'cty', 4.3, 6.4, cam_wide, None, 99, None), ('tower', 'cty', 10.2, 11.9, cam_tip, None, 99, None), ('tower', 'cty', 15.5, 17.1, cam_down, None, 99, None), ('tower', 'cty', LAND - 3.6, LAND + 3.9, cam_end, None, 99, None)]
_e, _g, _ = cam_end(LAND + 3.9); _f = (_g - _e) * [1, 1, 0]; _f /= np.linalg.norm(_f); CARDAT = _e + _f * 6.2 + np.array([_f[1], -_f[0], 0]) * .80      # where the last scorecard lands: right of the wreck
T0 = np.cumsum([0] + [s[3] - s[2] for s in SHOTS]); DUR = float(T0[-1]); N = int(round(DUR * FPS)); CUR = [None]
def seg(i): t = i / FPS; k = int(np.clip(np.searchsorted(T0, t + 1e-6, 'right') - 1, 0, len(SHOTS) - 1)); return k, float(SHOTS[k][2] + t - T0[k])
def camera(i):
    global HAZE
    k, q = seg(i) if CUR[0] is None else (CUR[0], SHOTS[CUR[0]][2] + i / FPS - T0[CUR[0]]); e, g, fov = SHOTS[k][4](q); e, g = np.array(e, float), np.array(g, float); e[2] = max(e[2], .8); n = SHOTS[k][0]; sh = 0.; HAZE = (6500., (1.18, 1.36, 1.44), 'horizon') if n == 'tower' else (9000., (1.18, 1.36, 1.44), 'horizon') if n == 'stadium' else None
    for ev in EV[n]: p = q - ev[0]; sh += (.55 if n == 'tower' else .14) * math.exp(-p * 5) * (p > 0) * ev[1] if np.linalg.norm(ev[2] - e) < 70 else 0.
    if n == 'tower' and k == 6: sh += .10 * math.exp(-max(0, q) * 2)
    s = np.array([math.sin(q * 43), math.sin(q * 37 + 2), math.sin(q * 51 + 1)]) * sh; return dict(eye=e + s, tgt=g + s * .5, fov=fov)
# ---- sets
PIT = (-2.7, 2.7, -9., -3.)
def slabs(name, m, z, x0, x1, y0, y1, th=.5):   # a floor with a hole for the tunnel
    a, b, c, d = PIT; R = [(x0, x1, y0, c), (x0, x1, d, y1), (x0, a, c, d), (b, x1, c, d)]; return boxes(name, [((p + q) / 2, (r + s) / 2, z - th / 2) for p, q, r, s in R], [(q - p, s - r, th) for p, q, r, s in R], m)
def hexa(name, P, m): return mesh(name, np.array(P, float), np.array([(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]), m)
def loft(name, st, m, n=56):   # round body along y: stations (y, radius, centre height)
    st = np.array(st, float); a = np.linspace(0, 2 * np.pi, n, endpoint=False); v = np.stack([np.outer(st[:, 1], np.cos(a)), np.repeat(st[:, :1], n, 1), st[:, 2:3] + np.outer(st[:, 1], np.sin(a))], -1).reshape(-1, 3); q = np.arange(len(st) * n).reshape(-1, n); w = np.roll(q, -1, 1); return mesh(name, v, np.stack([q[:-1], q[1:], w[1:], w[:-1]], -1).reshape(-1, 4), m, True)
def ramp_set(J, M_):
    m, t, b = mat('rampm', rough=.5); g = nd(t, 'ShaderNodeNewGeometry'); p = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], p.inputs[0]); s = J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', J.mth(t, 'ADD', p.outputs[1], J.mth(t, 'ABSOLUTE', p.outputs[0])), 1.5)), .5); t.links.new(J.mixc(t, s, (.78, .46, .015), (.03, .03, .032)), b.inputs['Base Color'])
    L = 34 * .7071; hexa('ramp', [(-2.2, 0, 3), (2.2, 0, 3), (2.2, -L, 3 - L), (-2.2, -L, 3 - L), (-2.2, .1, 2.75), (2.2, .1, 2.75), (2.2, -L + .1, 2.6 - L), (-2.2, -L + .1, 2.6 - L)], m); y_ = M_('rampy', (.78, .46, .015), .5)
    for s_ in (-1, 1): x = s_ * 2.24; mesh('side', np.array([(x, .06, 2.95), (x, .06, -.1), (x, -3.05, -.1)]), np.array([(0, 1, 2)]), y_); boxes('rail', [(x, -1.5, 1.5)], [(.001, .001, .001)], y_)
    d = M_('pitw', (.10, .10, .105), .9); a, b_, c, e = PIT; boxes('pit', [(a - .25, (c + e) / 2 - 8, -8.02), (b_ + .25, (c + e) / 2 - 8, -8.02), (0, e + .25, -8.02)], [(.5, e - c + 16, 16), (.5, e - c + 16, 16), (6.4, .5, 16)], d); boxes('piter', [(a - .12, (c + e) / 2, .02), (b_ + .12, (c + e) / 2, .02), (0, c - .12, .02)], [(.24, 6.4, .06), (.24, 6.4, .06), (5.6, .24, .06)], y_)
def group(name, fn):   # everything fn makes goes into one collection that can be switched off
    before = set(bpy.data.objects); fn(); c = bpy.data.collections.new(name); bpy.context.scene.collection.children.link(c)
    for o in set(bpy.data.objects) - before:
        if o.instance_type == 'COLLECTION' or o.users_collection and o.users_collection[0] == bpy.context.scene.collection: [u.objects.unlink(o) for u in list(o.users_collection)]; c.objects.link(o)
    SETS[name] = c
SETS = {}
def build():
    global SHARD, RUNNERS, CARD10, CROWD, HEADS, SEAT, HOP
    import jsets as J, inspect; M_ = J.M_; J.sky(40, 60, .115); K.build_car(J, '2579'); g = np.random.default_rng(5); wt = M_('paint_w', (.74, .73, .68), .7); ramp_set(J, M_)
    am, at_, ab = mat('asph', rough=.8); at_.links.new(ramp(at_, noise(at_, 1.1, 10., .62), [(.32, (.085, .083, .082)), (.7, (.155, .15, .148))]), ab.inputs['Base Color'])
    lawn, t, b = mat('lawnm', rough=.95); t.links.new(ramp(t, noise(t, .3, 3., .5), [(.3, (.07, .15, .025)), (.7, (.16, .25, .05))]), b.inputs['Base Color'])
    def road(x=4.2, y1=600., dash=True, y0=-600.): slabs('road', am, .0, -x, x, y0, y1); dash and boxes('dash', [(0, y, .004) for y in np.arange(20, y1, 4.)], [(.14, 1.9, .008)] * len(np.arange(20, y1, 4.)), wt)
    # -- street with houses
    def sub():
        slabs('lawn', lawn, -.01, -1500, 1500, -1500, 1500); road(); wk = M_('walk', (.46, .44, .40), .9); boxes('walk', [(s * 5.5, 0, -.05 if s < 0 else -.16) for s in (-1, 1)], [(2.4, 1200, .34)] * 2, wk); boxes('kerb', [(s * 4.26, 0, -.04 if s < 0 else -.158) for s in (-1, 1)], [(.14, 1200, .34)] * 2, M_('kerb', (.62, .60, .55), .8)); before = set(bpy.data.objects); pole = M_('pole', None)
        J.houses(-17, 0, 120, 1, g, hs=(5.6, 9)); J.houses(-52, 0, 120, 1, g, hs=(7, 12)); J.houses(-92, 0, 120, 1, g, hs=(9, 18)); J.houses(-140, 0, 120, 1, g, hs=(12, 30))
        for y in np.arange(5, 120, 10.): J.tree((-9.6, y + g.uniform(-1.5, 1.5), 0), g.uniform(4.2, 6.6), g)
        for y in np.arange(5, 120, 17.): J.tree((-38 + g.uniform(-3, 3), y, 0), g.uniform(5, 8), g); J.tree((-75 + g.uniform(-3, 3), y + 6, 0), g.uniform(5, 8), g)
        boxes('hedge', [(-11.9, y, .5) for y in np.arange(1.5, 120, 12.)], [(.9, 8.6, 1.0)] * 10, M_('hedge', (.05, .14, .03), .9)); boxes('streets', [(-31, 60, .01), (-68, 60, .01), (-116, 60, .01)], [(7, 120, .03)] * 3, am); c = bpy.data.collections.new('tile')
        for o in set(bpy.data.objects) - before: [q_.objects.unlink(o) for q_ in list(o.users_collection)]; c.objects.link(o)
        for k in range(-2, 3): e = link(bpy.data.objects.new(f'tile{k}', None)); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = (0, k * 120., 0)
        J.hills()
    def bus(): [(setattr(o, 'location', (0, 9.2, 1.62)), setattr(o, 'scale', (1.02, 1.06, 1.))) for o in J.model('bus')]; boxes('busl', [(s * 1.29, 9.2, 1.35) for s in (-1, 1)] + [(s * 1.29, 9.2, .75) for s in (-1, 1)], [(.02, 11.9, .07)] * 4, M_('blk', (.02, .02, .022), .6)); [J.text3('SCHOOL BUS', .34, (s * 1.29, 9.2, 2.86), (math.pi / 2, 0, s * math.pi / 2), M_('ink', (.02, .02, .03), .6)) for s in (1,)]
    def house():
        w = M_('hsw', (.80, .70, .52), .9); tr = M_('trim', (.80, .78, .72), .5); gl = M_('dkglass', (.012, .018, .025), .06, spec=1.); boxes('hb', [(0, 9.5, 2.5)], [(12, 10, 5)], w); mesh('gab', np.array([(s * 6, y, z) for s in (-1, 1) for y, z in ((4.5, 5), (14.5, 5), (9.5, 7.75))]), np.array([(0, 2, 1), (3, 4, 5)]), w); rf = J.wood('tile', (.30, .07, .035), (.46, .13, .06), 5., .7, planks=.32) if hasattr(J, 'wood') else M_('roof', (.38, .10, .05), .8)
        for s in (-1, 1): hexa('roof', [(-6.4, 9.5 - s * 5.4, 4.72), (6.4, 9.5 - s * 5.4, 4.72), (6.4, 9.5, 7.86), (-6.4, 9.5, 7.86), (-6.4, 9.5 - s * 5.4, 4.57), (6.4, 9.5 - s * 5.4, 4.57), (6.4, 9.5, 7.71), (-6.4, 9.5, 7.71)], rf)
        W = [(6.02, 6.4, 1.6), (6.02, 12.6, 1.6), (6.02, 7.2, 4.0), (6.02, 11.8, 4.0)] + [(x, 4.48, z) for x in (-4, -1.4, 1.4, 4) for z in (1.6, 4.0)]; sz = lambda c, a, b_, d: (d, a, b_) if abs(c[0]) > 6 else (a, d, b_); boxes('hw', W, [sz(c, 1.3, 1.35, .1) for c in W], gl); boxes('ht', [(c[0], c[1], c[2] + e) for c in W for e in (-.75, .75)], [sz(c, 1.6, .14, .26) for c in W for e in (0, 1)], tr); boxes('hm', W, [sz(c, .06, 1.35, .14) for c in W], tr)
        J.bx('door', (6.04, 9.5, 1.1), (.12, 1.15, 2.2), M_('dr0', (.50, .05, .03), .4, coat=.4), .02); boxes('step', [(6.5, 9.5, .1)], [(.9, 1.7, .2)], tr); boxes('fr', [(6.05, 9.5, 2.28), (6.05, 8.86, 1.1), (6.05, 10.14, 1.1)], [(.16, 1.5, .14), (.16, .13, 2.3), (.16, .13, 2.3)], tr); boxes('box', [(6.2, y, .84) for y in (6.4, 12.6)], [(.3, 1.4, .2)] * 2, M_('mred', (.75, .06, .03), .5)); [J.model  for _ in ()]
    # -- airport
    def plane(M, blue):
        Y = 5.; body = loft('fus', [(Y + a, r, z) for a, r, z in ((0, .02, 4.35), (.25, .55, 4.4), (.8, 1.05, 4.55), (1.8, 1.65, 4.75), (3.2, 2.25, 4.98), (5, 2.72, 5.18), (7.5, 3., 5.3), (30, 3., 5.3), (51, 3., 5.3), (56, 2.8, 5.55), (61, 2.35, 6.0), (66, 1.65, 6.6), (70, .95, 7.1), (72.6, .35, 7.45), (72.9, .02, 7.5))], M); loft('hump', [(Y + a, r, z) for a, r, z in ((2.2, .05, 6.4), (3.4, 1.05, 6.75), (5, 1.7, 7.15), (7.5, 2.02, 7.5), (17, 2.05, 7.55), (21, 1.7, 7.2), (25, .9, 6.9), (28, .05, 6.7))], M)
        wh = M_('wing', (.62, .63, .65), .4, metal=.2); gl = M_('dkglass', None); w3 = lambda x: math.sqrt(max(0, 9 - (x) ** 2))
        for s in (-1, 1):
            hexa('wing', [(s * 2.4, 24, 4.4), (s * 31, 53.4, 6.0), (s * 31, 57, 6.0), (s * 2.4, 39.5, 4.4), (s * 2.4, 24.5, 3.5), (s * 31, 53.5, 5.85), (s * 31, 56.9, 5.85), (s * 2.4, 39.3, 3.6)], wh); hexa('wl', [(s * 30.8, 53.4, 6.), (s * 31.4, 55.4, 7.7), (s * 31.4, 57, 7.7), (s * 30.8, 57, 6.), (s * 30.65, 53.4, 6.), (s * 31.25, 55.4, 7.7), (s * 31.25, 57, 7.7), (s * 30.65, 57, 6.)], blue)
            hexa('tailp', [(s * .8, 65.6, 7.5), (s * 10.2, 75.0, 8.55), (s * 10.2, 77.9, 8.55), (s * .8, 74.2, 7.5), (s * .8, 65.8, 7.18), (s * 10.2, 75.1, 8.42), (s * 10.2, 77.8, 8.42), (s * .8, 74.1, 7.18)], wh)
            for x, y, z in ((11.5, 30.5, 2.7), (20.5, 40, 3.2)):
                e = lathe('eng', [(0, .5), (1.12, .45), (1.22, .0), (1.34, .25), (1.36, 1.2), (1.2, 3.4), (.95, 4.4), (.8, 4.4), (0, 4.2)], wh, 40); e.data.transform(Matrix.Translation((s * x, y, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')); f = lathe('fan', [(0, .3), (1.1, .42)], M_('blk', (.02, .02, .022), .6), 32); f.data.transform(Matrix.Translation((s * x, y, z)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')); boxes('pyl', [(s * x, y + 4.0, z + 1.4)], [(.3, 4.4, 1.3)], wh)
            boxes('pw', [(s * (w3(.95) + .005), Y + 7.5 + .95 * k, 6.25) for k in range(47)], [(.03, .30, .42)] * 47, gl); boxes('pu', [(s * 2.03, Y + 7 + .95 * k, 7.9) for k in range(11)], [(.03, .30, .40)] * 11, gl); boxes('pd', [(s * (w3(.3) + .006), Y + y, 5.75) for y in (7., 20, 33, 47)], [(.03, 1.1, 1.95)] * 4, M_('pdoor', (.55, .57, .60), .4)); boxes('leg', [(s * 2.6, y, 1.6) for y in (38, 41.5)], [(.3, .3, 3.2)] * 2, wh)
            for y in (37.3, 38.7, 40.8, 42.2): q = lathe('pwh', [(0, -.25), (.62, -.25), (.66, 0), (.62, .25), (0, .25)], M_('rubber', (.018, .018, .018), .8), 28); q.data.transform(Matrix.Translation((s * 2.6, y, .66)) @ Matrix.Rotation(math.pi / 2, 4, 'Y'))
        boxes('nleg', [(0, 12, 1.4)], [(.25, .25, 2.8)], wh); q = lathe('nw', [(0, -.4), (.5, -.4), (.55, 0), (.5, .4), (0, .4)], M_('rubber', None), 28); q.data.transform(Matrix.Translation((0, 12, .55)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); boxes('cock', [(s * .62, Y + 3.55, 7.18) for s in (-1, 1)], [(.95, .5, .42)] * 2, gl)
        hexa('fin', [(.26, 64.6, 8.0), (.26, 76., 8.0), (.14, 76.9, 19.4), (.14, 72.8, 19.4), (-.26, 64.6, 8.0), (-.26, 76., 8.0), (-.14, 76.9, 19.4), (-.14, 72.8, 19.4)], blue)
    def air():
        con, t, b = mat('apron', rough=.85); t.links.new(ramp(t, noise(t, .5, 9., .6), [(.3, (.24, .24, .235)), (.7, (.34, .335, .325))]), b.inputs['Base Color']); slabs('apr', con, 0, -75, 60, -500, 500); boxes('gr', [(-800, 0, -.3), (790, 0, -.3)], [(1450, 3000, .5), (1460, 3000, .5)], lawn); boxes('jo', [(x, 0, .002) for x in np.arange(-67.5, 60, 7.5)] , [(.05, 1000, .004)] * 17, M_('jn', (.13, .13, .125), .9)); boxes('jo2', [(-7.5, y, .002) for y in np.arange(-105, 240, 7.5) if not -10 < y < -2], [(135, .05, .004)] * len([y for y in np.arange(-105, 240, 7.5) if not -10 < y < -2]), M_('jn', None)); boxes('yl', [(0, 190, .005), (-30, 0, .005)], [(.3, 210, .008), (.3, 900, .008)], M_('yline', (.80, .50, .02), .6))
        m, t, b = mat('livery', rough=.28, coat=.6); p = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(nd(t, 'ShaderNodeTexCoord').outputs['Object'], p.inputs[0]); s = J.mth(t, 'LESS_THAN', J.mth(t, 'ABSOLUTE', J.mth(t, 'SUBTRACT', p.outputs[2], 4.75)), .28); s2 = J.mth(t, 'LESS_THAN', p.outputs[2], 3.9); t.links.new(J.mixc(t, s2, J.mixc(t, s, (.82, .82, .80), (.02, .12, .42)), (.42, .44, .47)), b.inputs['Base Color']); before = set(bpy.data.objects); plane(m, M_('blue', (.02, .12, .42), .3, coat=.6)); c = bpy.data.collections.new('jet')
        for o in set(bpy.data.objects) - before: [q_.objects.unlink(o) for q_ in list(o.users_collection)]; c.objects.link(o)
        for loc, rz in (((0, 0, 0), 0), ((-108, 150, 0), 90), ((-108, 235, 0), 90), ((-108, -95, 0), 90)): e = link(bpy.data.objects.new('jet', None)); e.instance_type = 'COLLECTION'; e.instance_collection = c; e.location = loc; e.rotation_euler = (0, 0, math.radians(rz))
        fa = J.facade('term', (.60, .60, .58), (.05, .12, .17), 3., 6., .92, .8); boxes('term', [(-215, 40, 9), (-215, 40, 19)], [(40, 560, 18), (48, 570, 2)], fa); boxes('tw', [(-190, 60, 25), (-190, 60, 53)], [(9, 9, 50), (15, 15, 6)], fa); J.far(g, 420, 1100, 260, (15, 70), name='afar', clear=lambda x, y: x > -300); [J.tree((-160 + g.uniform(-8, 8), y, 0), g.uniform(6, 10), g) for y in np.arange(-300, 420, 26.)]; J.hills(); boxes('cone', [(-22, y, .35) for y in np.arange(-20, 90, 11.)], [(.35, .35, .7)] * 10, M_('cone', (.85, .22, .02), .5))
    # -- stadium: 40 m high, 200 m long, full house
    def sta():
        global CROWD, HEADS, SEAT, HOP
        cy = 125 + RUN('stadium')['sh']; slabs('park', lawn, -.01, -1800, 1800, -1500, 2000); slabs('road', am, 0, -4.2, 4.2, -500, 47); boxes('road2', [(0, 640, -.25)], [(8.4, 790, .5)], am); boxes('dash', [(0, y, .004) for y in np.arange(20, 46, 4.)] + [(0, y, .004) for y in np.arange(250, 600, 4.)], [(.14, 1.9, .008)] * 95, wt); gm, t, b = mat('pitch', rough=.95); x = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], x.inputs[0]); s = J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', x.outputs[1], 13.)), .5); t.links.new(J.mixc(t, s, (.05, .19, .025), (.085, .27, .04)), b.inputs['Base Color'])
        n = 200; th = np.linspace(0, 2 * np.pi, n, endpoint=False); e = np.stack([np.sin(th), np.cos(th)], 1); el = lambda a, b_, z: np.concatenate([e * [b_, a] + [0, cy], np.full((n, 1), z)], 1); V = [np.array([[0, cy, .02]]), el(64, 51, .02)]; mesh('pitch', np.concatenate(V), np.array([(0, i + 1, (i + 1) % n + 1) for i in range(n)]), gm); ln = lambda c, s_: boxes('ln', [c], [s_], wt); [ln((sx * 34, cy, .03), (.14, 104, .02)) for sx in (-1, 1)]; [ln((0, cy + y, .03), (68, .14, .02)) for y in (-52, 0, 52)]; o = lathe('cc', [(9.08, .03), (9.22, .03)], wt, 72); o.location = (0, cy, .01); [ln((0, cy + sy * 35.5, .03), (40, .14, .02)) for sy in (-1, 1)]; [ln((sx * 20, cy + sy * 43.7, .03), (.14, 16.5, .02)) for sx in (-1, 1) for sy in (-1, 1)]; boxes('goal', [(sx * 3.66, cy + sy * 52, 1.22) for sx in (-1, 1) for sy in (-1, 1)] + [(0, cy + sy * 52, 2.44) for sy in (-1, 1)], [(.14, .14, 2.44)] * 4 + [(7.4, .14, .14)] * 2, wt)
        rows = 40; pr = [(0, 0), (0, 3.)]
        for i in range(rows): u, u2 = i / rows, (i + 1) / rows; pr += [(u, 3 + 36 * (i + 1) / rows), (u2, 3 + 36 * (i + 1) / rows)]
        pr += [(1., 40.), (1.012, 40.), (1.012, 0)]; Q = np.concatenate([el(65 + 34 * d, 52 + 37 * d, z) for d, z in pr]); q = np.arange(len(pr) * n).reshape(-1, n); w = np.roll(q, -1, 1); m, t, b = mat('stc', rough=.85); b.inputs['Base Color'].default_value = (.46, .47, .49, 1); mesh('stand', Q, np.stack([q[:-1], w[:-1], w[1:], q[1:]], -1).reshape(-1, 4), m)
        a = np.linspace(0, 2 * np.pi, 72, endpoint=False); C = np.stack([90.4 * np.sin(a), cy + 100.2 * np.cos(a), np.full(72, 20.)], 1); f = np.array([J.Matrix.Rotation(-x_, 3, 'Z') for x_ in a]); v = (np.einsum('nij,kj->nki', f, CUBE * [.7, 1.6, 41.]) + C[:, None]).reshape(-1, 3); mesh('ribs', v, (FACES[None] + (np.arange(72) * 8)[:, None, None]).reshape(-1, 4), M_('rib', (.80, .79, .75), .6)); ring = lambda z, h, r, mm: mesh('ring', np.concatenate([el(100 + r, 90 + r, z), el(100 + r, 90 + r, z + h)]), np.stack([np.arange(n), np.roll(np.arange(n), -1), np.roll(np.arange(n), -1) + n, np.arange(n) + n], 1), mm); [ring(z, 3.0, .15, M_('sg', c, .35)) for z, c in ((6, (.02, .20, .45)), (15, (.70, .10, .04)), (24, (.75, .45, .03)), (33, (.02, .20, .45)))]
        S = []
        for i in range(rows - 1):
            d = (i + .55) / rows; A, B_ = 65 + 34 * d, 52 + 37 * d; per = int(2 * math.pi * math.sqrt((A * A + B_ * B_) / 2) / .72); a = np.linspace(0, 2 * np.pi, per, endpoint=False); a = a[(g.random(per) < .93) & (np.abs((a * 24 / (2 * np.pi)) % 1 - .5) < .465)]; S.append(np.stack([B_ * np.sin(a), cy + A * np.cos(a), np.full(len(a), 3 + 36 * (i + 1) / rows)], 1))
        SEAT = np.concatenate(S); HOP = np.stack([g.uniform(0, 6.28, len(SEAT)), g.random(len(SEAT)), np.arctan2(SEAT[:, 0], SEAT[:, 1] - cy)], 1); print('crowd', len(SEAT), flush=True); cm = [M_(f'cr{i}', c, .85) for i, c in enumerate([(.05, .25, .45), (.70, .50, .05), (.55, .08, .05), (.75, .75, .72), (.10, .30, .18), (.35, .10, .30), (.12, .14, .18), (.80, .35, .08)])]; iv, iff = ico(2); CROWD = instancer('crowd', hidden([(iv * [.23, .17, .42] + [0, 0, .42], iff, c, None) for c in cm], 'cb')); HEADS = instancer('heads', hidden([(iv * .125 + [0, 0, .98], iff, M_(f'sk{i}', c, .7), None) for i, c in enumerate(J.SKINS)], 'ch'))
        for y in np.arange(262, 330, 9.):
            for s_ in (-1, 1): [(setattr(o, 'location', (s_ * 12, y, .72)), setattr(o, 'rotation_euler', (0, 0, math.pi / 2 * s_))) for o in J.model('car')] if s_ > 0 or y < 320 else None
        boxes('lot', [(s_ * 12, 296, -.04) for s_ in (-1, 1)], [(9, 80, .1)] * 2, am); [J.tree((s_ * g.uniform(24, 60), y, 0), g.uniform(6, 10), g) for y in np.arange(255, 480, 13.) for s_ in (-1, )]; [J.tree((g.uniform(-160, -100), y, 0), g.uniform(7, 11), g) for y in np.arange(-60, 300, 15.)]; ex = 0; J.far(g, 330, 1300, 620, (18, 90), name='sfar', clear=lambda x_, y_: x_ > -190); J.hills()
    # -- the city and the 828 m tower
    def cty():
        ns = dict(vars(J)); src = inspect.getsource(J.cityground).replace('935.', '4300.').replace("link_(t, nd(t, 'ShaderNodeNewGeometry').outputs['Position'], p.inputs[0])", "va = nd(t, 'ShaderNodeVectorMath', operation='ADD'); link_(t, nd(t, 'ShaderNodeNewGeometry').outputs['Position'], va.inputs[0]); va.inputs[1].default_value = (17, 0, 0); link_(t, va.outputs[0], p.inputs[0])"); assert 'va = nd' in src and '4300.' in src; exec(src, ns); o = ns['cityground'](); cg = o.data.materials[0]; drop(o); slabs('cg', cg, 0, -7000, 7000, -6000, 9000)
        P_ = [J.facade('fa0', (.55, .48, .40), dz=3.6), J.facade('fa1', (.62, .60, .56), (.07, .11, .14), 2.6, 3.8, .6, .55), J.facade('fa2', (.16, .22, .26), (.10, .20, .26), 1.8, 4., .9, .86), J.facade('fa3', (.50, .26, .18), dz=3.4, du=2.6, wu=.5), J.facade('fa4', (.35, .38, .42), (.06, .10, .15), 3.4, 3.8, .82, .5)]; C = [[] for _ in P_]; S = [[] for _ in P_]
        for i in range(-60, 45):
            for j in range(-30, 105):
                x, y = 17 + 34 * i, 34 * j; dt = math.hypot(x - TIP[0], y - TIP[1]); dl = math.hypot(x - PL[0], y - PL[1])
                if dt < 95 or dl < 62 or g.random() < .10 or (-95 < x < 60 and -60 < y < 190) or (dl < 130 and x > PL[0] and y > PL[1] - 20): continue
                h = g.uniform(9, 26) + 95 * math.exp(-(dt / 420) ** 2) * g.uniform(.2, 1.5) + (g.uniform(20, 50) if g.random() < .08 else 0); h = min(h, 26) if abs(x) < 60 and y < 350 else h; k = g.integers(5); C[k].append((x, y, h / 2)); S[k].append((g.uniform(16, 23), g.uniform(16, 23), h))
        [boxes('cb', c, s, m) for c, s, m in zip(C, S, P_)]; print('buildings', sum(len(c) for c in C), flush=True)
        slabs('park', am, .02, -4.2, 4.2, -400, 60, .1); pk = lathe('pk', [(0, .03), (52, .03), (52, -.2)], lawn, 72, (PL[0], PL[1], 0)); pz = lathe('pz', [(0, .04), (88, .04), (88, -.2)], M_('plz', (.50, .48, .43), .85), 72, (TIP[0], TIP[1], 0))
        for a in np.arange(0, 6.28, .16):
            if not (-.35 < math.atan2(math.sin(a - .7), math.cos(a - .7)) < .35): J.tree((PL[0] + 46 * math.cos(a), PL[1] + 46 * math.sin(a), 0), g.uniform(6, 10), g)
        tw = J.facade('burj', (.55, .60, .64), (.10, .20, .27), 1.6, 4., .90, .78, .06, .3); mt = M_('mast', (.62, .64, .66), .3, metal=.8)
        def wing(w, z0, z1, a, m):   # one rounded wing of the Y-shaped plan
            r = w * .30; L = w - r; f = np.linspace(-math.pi / 2, math.pi / 2, 9); P = [(0, -r)] + [(L + r * math.cos(q_), r * math.sin(q_)) for q_ in f] + [(0, r)]; R = np.array([(p[0] * math.cos(a) - p[1] * math.sin(a), p[0] * math.sin(a) + p[1] * math.cos(a)) for p in P]) + TIP[:2]; n_ = len(P); v = np.concatenate([np.c_[R, np.full(n_, z)] for z in (z0, z1)]); mesh('wg', v, np.array([(i, (i + 1) % n_, (i + 1) % n_ + n_, i + n_) for i in range(n_)]), m); mesh('wt', v[n_:], np.array([list(range(n_))]), mt)
        for w, z0, z1 in ((45, 0, 150), (32, 150, 320), (22, 320, 470), (13, 470, 585)):
            for k in range(3): wing(w, 0, z1 - k * (z1 - z0) / 3.3, .5 + k * 2 * math.pi / 3, tw)
        lathe('core', [(12, 0), (12, 500), (9, 500), (9, 600), (6, 600), (6, 660), (4.4, 662), (4.4, 690), (3., 692), (2.8, 735), (1.9, 737), (1.7, 780), (1.1, 782), (.55, 827), (0, 828)], tw, 28, (TIP[0], TIP[1], 0)).data.materials[0]; lathe('spire', [(4.45, 661), (4.45, 690), (3.05, 692), (2.85, 735), (1.95, 737), (1.75, 780), (1.15, 782), (.6, 827), (0, 828)], mt, 28, (TIP[0], TIP[1], 0)); boxes('bn', [(TIP[0], TIP[1], z) for z in np.arange(695, 800, 7.)], [(r_, r_, .35) for r_ in np.interp(np.arange(695, 800, 7.), [690, 735, 737, 780, 782, 800], [6.3, 5.9, 4.1, 3.8, 2.6, 2.4])], mt)
        v, f = J._ico(); hm = M_('hills', (.09, .15, .12), 1.); [mesh('hill', v * [900, 900, 260 + 120 * math.sin(a_ * 5)] + [6200 * math.cos(a_), 1000 + 6200 * math.sin(a_), -40], f, hm, True) for a_ in np.arange(0, 6.28, .17)]
    for n, f in (('sub', sub), ('air', air), ('sta', sta), ('cty', cty)): group(n, f)
    group('bus', bus); group('house', house)
    global TRAIL, TRT; TRT = np.arange(.05, 7., .01); TRAIL = points('trail', [at('tower', q, 'cm') for q in TRT], np.zeros(len(TRT)), M_('trailm', (.9, .03, .02), .6, emit=1.2))
    n = 150; SHARD = [boxes(f'sh{j}', np.zeros((n, 3)), np.ones((n, 3)), m) for j, m in enumerate((M_('cloth', None), wt, M_('cpaint2', (.72, .035, .02), .3, coat=.6), M_('soil', (.10, .065, .035), .95)))]
    cols = [(.05, .30, .55), (.75, .45, .04), (.45, .10, .40)]; RUNNERS = [[K.runner(f'rn{j}{k}', M_(f'jm{j}', cols[j], .7), k / 10) for k in range(10)] for j in range(3)]; g_ = J.bx('c10', (0, 0, 0), (1.15, .035, .95), wt, .015); t_ = J.text3('10', .74, (0, 0, 0), (math.pi / 2, 0, 0), M_('ink', (.02, .02, .03), .6)); t2 = J.text3('10', .74, (0, 0, 0), (math.pi / 2, 0, math.pi), M_('ink', (.02, .02, .03), .6)); CARD10 = (g_, t_, t2)
def frame(i):
    k, q = seg(i); CUR[0] = k; n, st, qa, qe, _, cs, tc, desk = SHOTS[k]; end = k == len(SHOTS) - 1; far_ = np.array([0, 0, -900.])
    for c, col in SETS.items(): col.hide_render = c not in (st, n)
    vel = (at(n, q + .004, 'X') - at(n, q - .004, 'X')) / .008 * .5; K.put_car(at(n, q, 'X').astype(float), vel, [(i * 2 + 2 * (d > 0), at(n, q + d / FPS, 'X'), at(n, q + d / FPS, 'A'), at(n, q + d / FPS, 'W'), at(n, q + d / FPS, 'fw')) for d in (-.5, .5)], .5)
    if st == 'sta': h = np.where(HOP[:, 1] < .45, .20 * np.maximum(0, np.sin(9 * q + HOP[:, 0])), 0); X = SEAT + np.stack([0 * h, 0 * h, h], 1); r = np.stack([0 * h, 0 * h, -HOP[:, 2]], 1); ix = (HOP[:, 1] * 9973).astype(int); pts(CROWD, X, r, np.ones(len(X)), ix % 8); pts(HEADS, X, r, np.ones(len(X)), ix % 4)
    # judges: at their desk after each jump; under the falling car in the last shot
    J_, up = K.JD, q > tc; u = q - LAND; run = end and q > RUNT; dk = (PL[0] - .2, PL[1], .03) if end else desk; a = sm((q - tc) / .12); yaw = 0.
    for j in range(3):
        for s in (0, 1): o = J_[j][s]; o.hide_render = dk is None or run or s != int(up); o.location = far_ if dk is None else (dk[0], dk[1] + (j - 1) * 1.12, dk[2])
        for (ch, jj), (b, t_) in K.CARD.items():
            if jj == j: b.hide_render = t_.hide_render = not (up and cs and ch == cs[j]); p = (dk or far_); b.location = (p[0] + .15, p[1] + (j - 1) * 1.12, p[2] + 1.45 + 1.0 * a); t_.location = (p[0] + .18, p[1] + (j - 1) * 1.12, p[2] + 1.45 + 1.0 * a)
        d = max(0, q - RUNT); v = np.array([-(.95 - .17 * j) * 5.6, (.30 + .33 * j) * 5.6]); s_ = d - .25 * (1 - math.exp(-d / .25)); ph = int((s_ * 2.0 + .3 * j) * 10) % 10     # they set off, away from the camera and to the right
        for m, o in enumerate(RUNNERS[j]): o.hide_render = not run or m != ph; o.location = (PL[0] - .4 + v[0] * s_, PL[1] + (j - 1) * 1.12 + v[1] * s_, .03); o.rotation_euler = (0, 0, math.atan2(-v[0], v[1]))
    for o in J_[3]: o.hide_render = dk is None or (end and u > 0); o.location = far_ if dk is None else (dk[0] + .7, dk[1], dk[2])
    # small bits off the car at each knock
    for m, o in enumerate(K.BITS):
        P = np.tile(far_, (NB * 64, 1)).reshape(-1, 8, 3)
        for ei, ev in enumerate(EV[n][:6]):
            p = q - ev[0]
            if not 0 < p < 5: continue
            g = np.random.default_rng(100 * k + 10 * ei + m); c = int(NB * ev[1]); v1 = (at(n, ev[0] + .06, 'cm') - at(n, ev[0] + .01, 'cm')) / .05; v0 = np.stack([v1[0] * .8 + g.normal(0, 2.5, c), v1[1] * g.uniform(.3, 1.05, c) + g.normal(0, 2.5, c), g.uniform(0, 6, c)], 1); x0 = ev[2] + np.stack([g.uniform(-.8, .8, c), g.uniform(-.5, .5, c), .1 + g.uniform(0, .5, c)], 1); x, tt, on = ball_(x0, v0, p)
            S = [(.05, .16, .015), (.02, .05, .008), (.04, .14, .02)][m]; s = np.stack([g.uniform(S[0], S[1], c), g.uniform(S[0], S[1], c), np.full(c, S[2])], 1); w = g.normal(0, 14, (c, 3)) * tt[:, None] + g.uniform(0, 6, (c, 3)); w[on] = [0, 0, 1]; P[ei * NB:ei * NB + c] = K.tumble(x, s, w)
        setco(o, P.reshape(-1, 3))
    for m, o in enumerate(SHARD):   # the desk, some car, and earth
        P = np.tile(far_, (1200, 1)).reshape(-1, 8, 3)
        if end and u > 0:
            g = np.random.default_rng(40 + m); c = [55, 26, 45, 150][m]; sp = [9, 9, 10, 8][m]; an = g.uniform(0, 6.28, c); r_ = sp * np.sqrt(g.random(c)); v0 = np.stack([r_ * np.cos(an), r_ * np.sin(an), g.uniform(3, [17, 19, 16, 21][m], c)], 1); x0 = PL + np.stack([g.uniform(-.5, .8, c), g.uniform(-1.8, 1.8, c), g.uniform(.1, 1., c)], 1); x, tt, on = ball_(x0, v0, u); S = [(.08, .6, .03), (.06, .5, .04), (.08, .55, .02), (.06, .30, .14)][m]; s = np.stack([g.uniform(S[0], S[1], c) ** 1.0, g.uniform(S[0], S[1], c) * .6, np.full(c, S[2])], 1); w = g.normal(0, 9, (c, 3)) * tt[:, None] + g.uniform(0, 6, (c, 3)); w[on] = [0, 0, 1]; P[:c] = K.tumble(x, s, w)
        setco(o, P.reshape(-1, 3))
    w = SHOTS[k][4] is cam_wide; TRAIL.hide_render = not w      # the red line behind the car, so it can be seen from 1.5 km away
    if w: TRAIL.data.attributes['radius'].data.foreach_set('value', np.where(TRT < q, 3.4, 0.).astype('f4') + np.where(np.abs(TRT - q) <= .006, 10., 0.).astype('f4')); TRAIL.data.update_tag()
    # one scorecard flutters down and sticks in the grass
    f = max(0, u - 1.0); T_ = 1.75; on = end and u > 1.0; eg = PL + np.array([11.8, 10.2, 1.7]) * .78; dr = CARDAT; w = min(f, T_); z = max(.52, 7.2 - 6.68 * (w / T_)); sw = (1 - sm((f - T_ + .35) / .35)); side = np.array([-.66, .75, 0]); pos = np.array([dr[0], dr[1], z]) + side * (.95 * math.sin(w * 4.4) * sw); yaw = math.atan2(eg[1] - pos[1], eg[0] - pos[0]) + math.pi / 2; ro = .55 * math.cos(w * 4.4) * sw + .10 * (1 - sw); ti = .5 * math.sin(w * 6.1) * sw - .12 * (1 - sw); R = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(ro, 3, 'Y') @ Matrix.Rotation(ti, 3, 'X')
    for m, o in enumerate(CARD10): o.hide_render = not on; o.rotation_euler = (R @ (Matrix.Identity(3) if m == 0 else Matrix.Rotation(math.pi / 2, 3, 'X') if m == 1 else Matrix.Rotation(math.pi, 3, 'Z') @ Matrix.Rotation(math.pi / 2, 3, 'X'))).to_euler(); o.location = Vector(pos) + (R @ Vector((0, [0, -.021, .021][m], 0)))
def ball_(x0, v0, p):   # thrown, falls, slides a little -> position, time in the air, landed
    tl = (v0[:, 2] + np.sqrt(v0[:, 2] ** 2 + 19.62 * np.maximum(x0[:, 2], .02))) / 9.81; tt = np.minimum(p, tl); sl = np.clip(p - tl, 0, .5); x = x0 + v0 * tt[:, None]; x[:, 2] = np.maximum(.03, x0[:, 2] + v0[:, 2] * tt - 4.905 * tt ** 2 + .02); x[:, :2] += v0[:, :2] * (sl - sl ** 2)[:, None] * .5; return x, tt, p >= tl
# ---- finishing
EXPO = .54; SAT = .24
def cards(i):
    k, q = seg(i); n = SHOTS[k][0]; end = k == len(SHOTS) - 1; P, R, A, C, I = [], [], [], [], []
    def puff(x, r, a, c, j): P.append(x); R.append(r); A.append(a); C.append(c); I.append(j)
    if q > .35 and q < 2.4 and k in (0, 1, 2, 3, 6):     # dust blown out of the tunnel
        p = q - .30; g = np.random.default_rng(k)
        for j in range(16): puff([g.uniform(-2, 2) * (1 + p), -2 + g.uniform(-2, 3) * (1 + p), .4 + g.uniform(0, 2.2) * p], .6 + p * g.uniform(.8, 1.6), .42 * max(0, 1 - p / 2) * min(1, p * 8), (.72, .70, .66), j)
    for ei, ev in enumerate(EV[n]):
        p = q - ev[0]; big = end and abs(ev[0] - LAND) < .1; T = 4.2 if big else 1.6
        if 0 < p < T and (ev[2][2] < 1.5):
            g = np.random.default_rng(ei + 7 * k); v1 = (at(n, ev[0] + .06, 'cm') - at(n, ev[0] + .01, 'cm')) / .05; dr = v1[:2] * .25 * (1 - math.exp(-2.5 * p)) / 2.5
            for j in range(150 if big else int(8 + 14 * ev[1])):
                a, b = g.uniform(-1, 1), g.uniform(-1, 1); s = (1 - math.exp(-p * 2.6)) * 5.5 if big else p * 2; puff([ev[2][0] + dr[0] + a * (1 + s), ev[2][1] + dr[1] + b * (1 + s), .25 + g.uniform(0, 5.5 if big else 1.2) * (1 - math.exp(-p * 5) if big else min(p, 1.2)) * (1 - .5 * math.hypot(a, b) * big)], .35 + .8 * big + min(p, 1.5) * g.uniform(.6, 1.3), (.58 * math.exp(-p * .9) if big else .5 * ev[1]) * max(0, 1 - p / T) * min(1, p * 14), (.56, .47, .35) if big else (.74, .71, .66), j)
    return (np.array(P), np.array(R), np.array(A), np.array(C), np.array(I)) if P else None
NAME = dict(house=('A HOUSE', '8 m tall', 66), jumbo=('A JUMBO JET', '19 m tall', 108), stadium=('A STADIUM', '40 m tall', 222), tower=('THE TALLEST BUILDING', 'ON EARTH   828 m', 910))
def hud(i):
    k, q = seg(i); n = SHOTS[k][0]; t0 = SHOTS[k][2]; t1 = SHOTS[k][3]; u = q - t0; L = []; Y, Wt = '#ffd23c', '#ffffff'; f = lambda a, b, v=9: min(1, max(0, (q - a) * v)) * min(1, max(0, (b - q) * v)); cap = lambda s, a, b, sz=88, c=Wt: L.append((s, 540, 1480, sz, c, f(a, b), 1)); first = k in (1, 2, 3, 6); pop = 1 + .25 * max(0, 1 - u * 7) * first
    if k == 0: L += [('What if a car tried to', 540, 200, 82, Wt, 1, 1), ('jump over', 540, 292, 82, Wt, 1, 1), ('BIGGER', 540, 430, 200, Y, 1, 1), ('and BIGGER things?', 540, 575, 92, Wt, 1, 1)]
    elif k < 7 or k < 10: a, b, v = NAME[n]; L += [(a, 540, 235, 150 if n != 'tower' else 92, Y, 1, pop), (f'{b}   {v} km/h' if n != 'tower' else b, 540, 350 if n != 'tower' else 335, 64, Wt, 1, 1)] + ([(f'{v} km/h', 540, 420, 64, Wt, 1, 1)] if n == 'tower' else [])
    if k == 0: cap('easy.', 2.75, 9)
    if k == 1: cap('still easy.', 3.3, 9)
    if k == 2: cap('so close...', 4.0, 6.2); cap('that counts, right?', 7.2, 99)
    if k == 5: cap('stuck the landing', 9.9, 99)
    if k == 8: cap('no way.', 11.35, 99)
    if k == 9: cap('ok, now what?', 15.6, 99)
    if k == 10: cap('uh oh', LAND - 2.9, LAND - 1.9, 120); cap('RUN', LAND - 1.5, LAND - .02, 210, Y); cap('perfect 10', LAND + 2.6, 99, 120, Y)
    return L
def cues():
    F = lambda k, q: float(T0[k] + q - SHOTS[k][2]); L = [(0, 'roar', .5, 1.4), (F(0, .3), 'whoosh', .8, 1.4)]
    for k in (1, 2, 3, 6): L += [(F(k, SHOTS[k][2]), 'roar', .5 + .08 * k, 1.5), (F(k, .3), 'whoosh', .7 + .05 * k, 1.5)]
    L += [(F(6, .28), 'boom', .8)]
    for k in (0, 1, 2, 5, 10):
        for ev in EV[SHOTS[k][0]]:
            if SHOTS[k][2] < ev[0] < SHOTS[k][3] - .1: g = .3 + .85 * ev[1]; L += [(F(k, ev[0]), 'boom' if ev[1] > .8 else 'hit', g * (1.25 if k == 10 else 1))] + ([(F(k, ev[0]) + .02, 'debris', .7 * g, 1.8 + 1.6 * (k == 10))] if ev[1] > .3 else [])
    return L + [(F(4, 3.0), 'roar', .9, 2.6), (F(4, 3.2), 'whoosh', .6, 2.), (float(T0[5]), 'wind', .6, 2.), (float(T0[7]), 'wind', .7, 5.4), (F(8, 11.35), 'whoosh', .9, 1.2), (float(T0[10]), 'heart', .8, 3.), (F(10, LAND - .02), 'suck', .9, 2.6), (F(10, LAND), 'rumble', .8, 3.)]
MUSIC = dict(root=40, bpm=132, gain=1.0, silence=[(float(T0[7]), float(T0[10]) + .2), (float(T0[10]) + 3.5, DUR)])
if __name__ == '__main__': print(DUR, 's', N, 'frames; cuts at', T0.round(2), 'landing', round(LAND, 2), PL.round(1)); [print(n, [(round(e[0], 2), round(e[1], 2), e[2].round(1).tolist()) for e in EV[n]]) for n in EV]
