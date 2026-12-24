# #181 What if friction disappeared?  One unbroken chase down a San Francisco hill, off the pier and into the bay. Rigid-body physics, friction 0.
# Steepest SF blocks (Filbert, 22nd St) are 31.5% = 17.5 deg. With no friction a = g sin(17.5) = 2.95 m/s2 whatever the mass: a bus and an orange speed up together.
# Dropping ~60 m gives v = sqrt(2 g h) = 34 m/s = 77 mph (air drag ignored). Without friction screws, nails and knots let go too.
import numpy as np, math, sys, os
FACES_S = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
try: from bkit import *; import bpy
except ImportError: pass
FPS, N = 30, 510; SET = dict(bounces=3, blur=.4); SLOPE = math.tan(math.radians(17.5))
YB = [(-40, 0), (8, 0), (78, 1), (92, 0), (162, 1), (176, 0), (232, 1), (330, 0)]    # (y end, sloped?)
def zs(y):   # street height: three steep blocks with flat cross streets, then the waterfront
    y = np.asarray(y, float); z = np.zeros_like(y); p = -400.
    for e, s in YB: z = z - s * SLOPE * np.clip(y - p, 0, e - p); p = e
    return z
def zsm(y): return sum(zs(np.asarray(y) + o) for o in np.linspace(-2.2, 2.2, 7)) / 7
PIER = 292.; WATER = float(zs(300)) - 4.2; HWALL = 10.4
NP = 26
def layout():   # kind, x, y, z above street, yaw, mass, extents
    g = np.random.default_rng(8); L = []
    L.append(('hero', 0., 3., .95, 0, 75, (0, 5., 0)))
    L.append(('cable', 0., 17., 1.75, 0, 7000, (0, 5.0, 0)))
    for s in (-1, 1):
        for y in np.arange(-10, 226, 7.4):
            if any(a - 1 < y < b + 1 for a, b in ((78, 92), (162, 176))) or g.random() < .16: continue
            L.append(('car', s * 5.9, y + g.uniform(-.6, .6), .80, 0, 1400, (0, 0, 0)))
    for y, x, v in ((52, 2.4, 5), (74, -2.3, 5), (118, 2.6, 4), (150, -2.4, 4), (206, 2.2, 3)): L.append(('car', x, y, .8, g.uniform(-.2, .2), 1400, (0, v, 0)))
    L.append(('bus', -2.6, -13, 1.75, 0, 11000, (0, 4.5, 0)))
    for i in range(NP): L.append(('person', g.uniform(-9.4, 9.4), g.uniform(8, 220) if i > 7 else g.uniform(6, 34), 1.05, g.uniform(-1, 1), 75, (g.uniform(-.8, .8), g.uniform(0, 2.5), 0)))
    for y in np.arange(16, 230, 13.): 
        for s in (-1, 1): L.append(('bin', s * 8.6, y, .62, 0, 22, (0, 0, 0)))
    for k in range(6):    # fruit stands at the bottom
        cx, cy = (-1) ** k * (2.2 + 2.2 * (k % 3)), 243 + 6.5 * (k // 2) + k
        for i in range(4):
            for j in range(2):
                for h in range(3): L.append(('crate', cx + (i - 1.5) * .82, cy + (j - .5) * .62, .24 + .46 * h, 0, 9, (0, 0, 0)))
    for k in range(230): L.append(('orange', g.uniform(-1.6, 1.6), 22 + g.uniform(-1.2, 1.2) + (k % 3) * 60, 3.6 + g.random() * 1.0 if k % 3 == 0 else .9 + g.random() * .9, 0, .2, (0, 2, 0)))
    return L
SZ = dict(car=(1.82, 4.4, 1.42), bus=(2.6, 11.5, 3.1), cable=(2.4, 8.2, 3.2), bin=(.6, .6, 1.05), crate=(.8, .6, .44), orange=(.12, .12, .12), person=(1.5, .36, 1.8), hero=(1.5, .36, 1.8))
def sim():
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.fps = FPS; F = 590; sc.frame_end = F; L = layout(); obs = []; dm = bpy.data.materials.new('d')
    sts = []; K = [-60.]; [K.extend([e - 1.6, e + 1.6]) if e < 300 else None for e, _ in YB]; K.append(PIER)
    for a_, b_ in zip(K[:-1], K[1:]):      # smooth slabs, so nothing snags on seams
        za, zb = float(zs(a_)), float(zs(b_)); sts.append(mesh('st', np.array([(x, y, z) for x in (-14, 14) for y, z in ((a_, za - 6), (b_, zb - 6), (a_, za), (b_, zb))]), FACES_S, dm))
    walls = [boxes(f'w{s}', [(s * (HWALL + .5), 120, -30)], [(1, 420, 140)], dm) for s in (-1, 1)] + [boxes('bk', [(0, -34, 0)], [(24, 1, 30)], dm), boxes('sea', [(0, 420, WATER - 5.6)], [(400, 250, 10)], dm)]
    for k, x, yy, h, yaw, m, vel in L:
        s = SZ[k]; z0 = float(zsm(yy)); sl = math.atan(float(zsm(yy + .5) - zsm(yy - .5)))
        if k in ('person', 'hero'): o = person('p', dm, arm=(70, 65), leg=16); o.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -.9)))
        elif k == 'orange': bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.06); o = bpy.context.object
        else: o = boxes('o', [(0, 0, 0)], [s], dm)
        o.location = (x, yy, z0 + h + .03); o.rotation_euler = (sl + (.25 if k == 'person' else 0), 0, yaw); obs.append((o, m, k, vel))
    bpy.ops.rigidbody.world_add(); rw = sc.rigidbody_world; rw.substeps_per_frame = 10; rw.solver_iterations = 10; rw.point_cache.frame_end = F
    def add(A, kind): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in A]; bpy.context.view_layer.objects.active = A[0]; bpy.ops.rigidbody.objects_add(type=kind)
    add(sts + walls, 'PASSIVE'); add([o for o, *_ in obs], 'ACTIVE')
    for w in sts + walls: w.rigid_body.collision_shape = 'CONVEX_HULL'; w.rigid_body.friction = 0; w.rigid_body.restitution = .15; w.rigid_body.use_margin = True; w.rigid_body.collision_margin = .02
    for o, m, k, vel in obs:
        r = o.rigid_body; r.mass = m; r.friction = 0; r.restitution = .5 if k == 'orange' else .30; r.linear_damping = 0; r.angular_damping = .12; r.collision_shape = {'person': 'CONVEX_HULL', 'hero': 'CONVEX_HULL', 'orange': 'SPHERE'}.get(k, 'BOX'); r.use_margin = True; r.collision_margin = .02
        # a starting speed: moved by hand for the first frames, then let go
        if any(vel): 
            r.kinematic = True; o.keyframe_insert('location', frame=1); e = o.location.copy(); o.location.x += vel[0] * 3 / FPS; o.location.y += vel[1] * 3 / FPS; o.location.z = e.z + float(zsm(o.location.y) - zsm(e.y)); o.keyframe_insert('location', frame=4); r.keyframe_insert('kinematic', frame=3); r.kinematic = False; r.keyframe_insert('kinematic', frame=4)
            for fc in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
                if fc.data_path == 'location':
                    for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    M = np.zeros((F, len(obs), 3, 4), 'f4')
    for f in range(1, F + 1):
        sc.frame_set(f); M[f - 1] = [np.array(o.matrix_world)[:3] for o, *_ in obs]
        if f % 60 == 0 or f == 5: h = M[f - 1, 0, :, 3]; print(f, 'hero', h.round(1), 'v', round(float(np.linalg.norm(M[f - 1, 0, :, 3] - M[f - 2, 0, :, 3]) * FPS), 1), 'cable', M[f - 1, 1, :, 3].round(1), flush=True)
    np.savez_compressed('out/bl/friction.npz', M=M)
# ---- picture
PLAY = 1.12; M = np.load('out/bl/friction.npz')['M'] if os.path.exists('out/bl/friction.npz') else None; LAY = layout()
def at(t):       # matrices at film time t (starts a few frames in, already moving)
    f = np.clip(t * FPS * PLAY + 6, 0, len(M) - 1.001); i = int(f); w = f - i; return M[i] * (1 - w) + M[i + 1] * w
if M is not None:
    _t = np.arange(-20, N + 40) / FPS; _hy = np.array([at(max(0, u))[0, 1, 3] for u in _t]); _hx = np.array([at(max(0, u))[0, 0, 3] for u in _t]); _w = np.exp(-(np.arange(-20, 21) / 11.) ** 2); _w /= _w.sum(); _p = lambda a: np.convolve(np.pad(a, 20, 'edge'), _w, 'valid'); HY, HX = _p(_hy), _p(_hx); HV = np.gradient(_hy, 1 / FPS / 1.) / PLAY
def camera(f):
    t = f / FPS; y, x = np.interp(t, _t, HY), np.interp(t, _t, HX); k = float(np.clip((t - 13.6) / 2.4, 0, 1)); k = k * k * (3 - 2 * k); b = 6.4 + .8 * math.sin(t * .5); sm = lambda q: (lambda u: u * u * (3 - 2 * u))(float(np.clip(q, 0, 1))); up = 3.3 * sm((t - 6.7) / 1.05) * sm((10.4 - t) / 1.2);     # up and over the tumbling cable car
    cy = min(y - b, PIER - 9 + 0 * k); hh = 3.0 + 1.0 * math.sin(t * .42 + 1.2) + 2.6 * k + up; g = lambda q: float(np.mean([zsm(q + o) for o in np.linspace(-7, 7, 9)])); e = np.array([x * .45 + 1.1 * math.sin(t * .55), cy, g(cy) + hh]); ty = min(cy + 13, PIER + 9); tg = np.array([x * .55, ty, g(min(ty, PIER)) + 1.6 - 1.5 * k + .35 * up]); v = np.interp(t, _t, HV); sh = .0022 * v * np.array([math.sin(t * 37), 0, math.sin(t * 43 + 1)]) * (1 - k); return dict(eye=e + sh, tgt=tg + sh * .5, fov=66, roll=2.2 * math.sin(t * .8))
def model(kind, i, g):    # list of (material, verts, faces) round the body's own centre, matching the physics box
    bx = lambda c, s: (CUBE * s + c, FACES); cat = lambda P: (np.concatenate([p[0] for p in P]), np.concatenate([p[1] + 8 * k for k, p in enumerate(P)]))
    if kind == 'car':
        body = np.array([(x, y, z) for y, z, w in ((-2.2, .55, .80), (-2.18, .95, .82), (-1.35, 1.0, .84), (1.0, .98, .84), (2.12, .82, .80), (2.2, .5, .76), (2.1, .25, .8), (-2.1, .25, .8)) for x in (-w, w)]) - [0, 0, .71]; n = 8; f = [(2 * a, 2 * a + 1, 2 * ((a + 1) % n) + 1, 2 * ((a + 1) % n)) for a in range(n)] + [(2 * a, 2 * b, 2 * c, 2 * d) for a, b, c, d in ((0, 1, 2, 7), (2, 3, 6, 7), (3, 4, 5, 6))] + [(2 * d + 1, 2 * c + 1, 2 * b + 1, 2 * a + 1) for a, b, c, d in ((0, 1, 2, 7), (2, 3, 6, 7), (3, 4, 5, 6))]
        cab = np.array([(x, y, z) for y, z, w in ((-1.75, 1.0, .80), (-1.15, 1.42, .64), (.05, 1.42, .64), (.95, .98, .78)) for x in (-w, w)]) - [0, 0, .71]; cf = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 2, 4, 6), (1, 7, 5, 3)]; roof = bx((0, -.55, .725), (1.24, 1.22, .05)); W = []
        th = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        for sx in (-1, 1):
            for yy in (-1.35, 1.38): o = 17 * 0; W.append(np.concatenate([np.stack([np.full(16, sx * a), yy + .33 * np.cos(th), .33 - .71 + .33 * np.sin(th)], 1) for a in (.66, .88)] + [[[sx * .88, yy, -.38]]]))
        wf = np.concatenate([[(a, (a + 1) % 16, (a + 1) % 16 + 16, a + 16) for a in range(16)], [(a + 16, (a + 1) % 16 + 16, 32, 32) for a in range(16)]]); lamps = cat([bx((sx * .62, -2.2, .12), (.34, .05, .14)) for sx in (-1, 1)])
        return [('paint', body, np.array(f)), ('glass', cab, np.array(cf)), ('paint', *roof), ('rubber', np.concatenate(W), np.concatenate([wf + 33 * k for k in range(4)])), ('red', *lamps)]
    if kind == 'bus': return [('busc', *cat([bx((0, 0, -.75), (2.6, 11.5, 1.2)), bx((0, 0, 1.2), (2.6, 11.5, .7))])), ('glass', *bx((0, 0, .35), (2.5, 11.4, 1.1))), ('rubber', *cat([bx((x, y, -1.2), (.3, 1, .8)) for x in (-1.2, 1.2) for y in (-3.6, 3.8)])), ('red', *cat([bx((x, -5.76, -.6), (.3, .04, .3)) for x in (-1, 1)]))]
    if kind == 'cable':
        P = [bx((0, 0, -1.05), (2.3, 8.2, .5)), bx((0, 0, 1.5), (2.4, 8.2, .16))]; post = [bx((x, y, .2), (.09, .09, 2.5)) for x in (-1.1, 1.1) for y in np.linspace(-4, 4, 8)]; return [('cred', *cat([P[0], bx((0, -4.05, -.35), (2.2, .1, .95)), bx((0, 1.6, -.3), (2.2, 4, 1.)), bx((0, 0, 1.3), (2.42, 8.22, .28))])), ('cream', *cat([P[1], bx((0, 0, 1.68), (1.3, 7.4, .24))] + post)), ('glass', *bx((0, 1.6, .7), (2.05, 3.9, .95))), ('wood', *cat([bx((x, -2, -.55), (.5, 3.4, .1)) for x in (-.7, .7)])),
            ('rubber', *cat([bx((0, 0, -1.31), (1.9, 7.6, .05)), bx((0, 0, -1.37), (.22, 7.4, .12))] + [bx((x, yy + dy, -1.36), (.16, .56, .34)) for x in (-.72, .72) for yy in (-2.6, 2.6) for dy in (-.55, .55)] + [bx((x, yy + dy, -1.36), (.16, .34, .56)) for x in (-.72, .72) for yy in (-2.6, 2.6) for dy in (-.55, .55)])),
            ('cream', *cat([bx((0, yy + dy, -1.38), (1.5, .11, .11)) for yy in (-2.6, 2.6) for dy in (-.55, .55)] + [bx((0, yy, -1.36), (1.9, .14, .08)) for yy in (-3.6, -1.3, 0, 1.3, 3.6)]))]
    if kind == 'bin': 
        th = np.linspace(0, 2 * np.pi, 18, endpoint=False); r = [(.25, -.52), (.29, .40), (.31, .40), (.31, .50), (.05, .53)]; v = np.concatenate([np.stack([a * np.cos(th), a * np.sin(th), np.full(18, z)], 1) for a, z in r]); f = np.concatenate([[(k * 18 + a, k * 18 + (a + 1) % 18, k * 18 + 18 + (a + 1) % 18, k * 18 + 18 + a) for a in range(18)] for k in range(4)]); return [('bin', v, f)]
    if kind == 'crate': return [('wood', *cat([bx((0, 0, -.2), (.78, .58, .03))] + [bx((s * .39, 0, z), (.03, .6, .11)) for s in (-1, 1) for z in (-.14, 0, .14)] + [bx((0, s * .29, z), (.8, .03, .11)) for s in (-1, 1) for z in (-.14, 0, .14)])), ('fruit', *cat([bx((x, y, .08), (.17, .17, .17)) for x in (-.27, -.09, .09, .27) for y in (-.17, 0, .17)]))]
    if kind == 'orange': return [('fruit', *OR)]
    return [('hero' if kind == 'hero' else 'cloth', PV[i % 6], PF)]
def houses(rng, B):       # stepped pastel Victorians with bays, cornices, windows, doors
    y = -40.
    while y < 236:
        for s in (-1, 1):
            if any(a < y + 3.8 < b for a, b in ((78, 92), (162, 176))): continue
            w = 7.4; yc = y + w / 2; z0 = float(zs(y)) + .2; h = rng.uniform(9.5, 13); c = rng.random(); X = s * (10.6 + 5); f = s * 10.6
            zb = float(zs(y + w)) - 2; B['house'].append(((X, yc, (z0 + h + zb) / 2), (10, w - .06, z0 + h - zb), c)); B['trim'] += [((f - s * .15, yc, z0 + h - .1), (.9, w, .45), 0), ((f, yc, z0 + h - .75), (.5, w - .2, .25), 0), ((f, yc, z0 + 3.4), (.3, w - .1, .22), 0)]
            bw = 3.3; by = yc + 1.3; bh = h - 4.4; B['house'].append(((f - s * .55, by, z0 + 3.5 + bh / 2), (1.3, bw, bh), c)); B['trim'].append(((f - s * .6, by, z0 + 3.5 + bh), (1.6, bw + .3, .3), 0))
            for k in range(int(bh // 3.1)):
                zz = z0 + 5 + 3.1 * k; [B['glass'].append(((f - s * 1.2, by + o, zz), (.06, .95, 1.75), 0)) for o in (-.85, .85)]; [B['trim'].append(((f - s * 1.215, by + o, zz + e), (.09, 1.2, .14), 0)) for o in (-.85, .85) for e in (-.95, .95)]; B['glass'].append(((f - s * .02, yc - 1.9, zz), (.06, 1.1, 1.75), 0)); B['trim'] += [((f - s * .04, yc - 1.9, zz + e), (.12, 1.4, .16), 0) for e in (-.95, .95)]
            B['door'].append(((f - s * .02, yc + 1.4, z0 + 1.35), (.1, 2.7, 2.5), rng.random())); B['glass'].append(((f - s * .02, yc - 1.9, z0 + 1.7), (.08, 1.0, 1.4), 0)); [B['trim'].append(((f - s * (.3 + .3 * k), yc - 1.9, z0 + .9 - .25 * k - .3), (.35, 1.4, .25), 0)) for k in range(3)]
        y += 7.4
def build():
    global OB, GRP, PV, PF, OR, PL
    rng = np.random.default_rng(4); s_ = sky(33, 205, .115, True); T = {}
    def tn(name, stops, **k): m, t, b = mat(name, **k); t.links.new(ramp(t, tone(t), stops), b.inputs['Base Color']); T[name] = m
    tn('house', [(0, (.62, .22, .20)), (.16, (.75, .52, .18)), (.32, (.20, .42, .46)), (.48, (.70, .62, .50)), (.64, (.28, .40, .22)), (.80, (.62, .38, .46)), (1, (.24, .28, .50))], rough=.8); tn('paint', [(0, (.65, .65, .66)), (.18, (.03, .03, .035)), (.34, (.55, .03, .025)), (.5, (.03, .16, .42)), (.66, (.70, .42, .03)), (.82, (.05, .28, .16)), (1, (.55, .55, .52))], rough=.25, coat=.8); tn('cloth', [(0, (.10, .30, .60)), (.25, (.70, .45, .05)), (.5, (.12, .42, .22)), (.75, (.50, .16, .42)), (1, (.75, .75, .72))], rough=.8); tn('door', [(0, (.30, .07, .05)), (.5, (.12, .16, .22)), (1, (.38, .24, .12))], rough=.5)
    for n_, c, r, x in (('trim', (.80, .77, .70), .7, {}), ('glass', (.02, .03, .04), .07, {}), ('rubber', (.015, .015, .016), .7, {}), ('red', (.75, .02, .015), .3, dict(emit=1.2)), ('busc', (.78, .30, .03), .35, dict(coat=.5)), ('cred', (.42, .025, .02), .35, dict(coat=.6)), ('cream', (.80, .66, .40), .5, {}), ('wood', (.42, .24, .10), .7, {}), ('bin', (.06, .22, .13), .5, {}), ('fruit', (.92, .30, .015), .5, {}), ('hero', (.85, .05, .035), .6, {}), ('walk', (.40, .39, .37), .9, {}), ('line', (.75, .72, .62), .7, {}), ('gg', (.62, .09, .035), .6, {})): T[n_] = mat(n_, c, r, **x)[0]
    B = {k: [] for k in ('house', 'trim', 'glass', 'door')}; houses(rng, B)
    for k, L in B.items(): boxes('h_' + k, [a for a, *_ in L], [b for _, b, _ in L], T[k], np.array([c for *_, c in L]))
    am, at_, ab = mat('asph', rough=.75); n1 = noise(at_, .6, 12., .62); at_.links.new(ramp(at_, n1, [(.32, (.075, .073, .072)), (.7, (.15, .145, .14))]), ab.inputs['Base Color']); y = np.r_[np.arange(-60, PIER, 1.), PIER]; n = len(y); i = np.arange(n - 1); strip = lambda nm, x0, x1, dz, m, y=y, n=n, i=i: mesh(nm, np.concatenate([np.stack([np.full(n, x), y, zs(y) + dz], 1) for x in (x0, x1)]), np.stack([i, i + n, i + n + 1, i + 1], 1), m, True)
    strip('road', -11, 11, -.02, am); yy = y[y < 238]; m_ = len(yy); j = np.arange(m_ - 1)
    for s in (-1, 1): strip('walk', *sorted((s * 7.4, s * 10.7)), .13, T['walk'], yy, m_, j); strip('kerb', *sorted((s * 7.3, s * 7.42)), .10, T['trim'], yy, m_, j)
    steel = mat('steel', (.45, .45, .46), .3, 1.)[0]; [strip('rail', x - .06, x + .06, .004, steel) for x in (-3.0, -1.9, -2.45, 1.9, 3.0, 2.45)]; D = [q for q in np.arange(-38, 236, 3.2) if not any(a < q < b for a, b in ((78, 92), (162, 176)))]; sl = [math.atan(float(zs(q + .5) - zs(q - .5))) for q in D]; V = []
    for q, a in zip(D, sl): c = CUBE * [.13, 1.7, .012]; V.append(np.stack([c[:, 0], q + c[:, 1] * math.cos(a) - c[:, 2] * math.sin(a), float(zs(q)) + .005 + c[:, 1] * math.sin(a) + c[:, 2] * math.cos(a)], 1))
    mesh('dash', np.concatenate(V), np.concatenate([FACES + 8 * k for k in range(len(V))]), T['line']); zc = lambda a: float(zs(a)); boxes('zebra', [(x, q, zc(q) + .004) for q in (79.6, 90.4, 163.6, 174.4, 236) for x in np.arange(-6.6, 7, 1.1)], [(.55, 2.2, .012)] * 65, T['line'])
    # pier, bay, far hills and the bridge
    zP = zc(PIER); boxes('piles', [(x, q, zP - 4) for x in (-13, -5, 5, 13) for q in np.arange(246, PIER, 7)], [(.6, .6, 8)] * 28, T['wood']); boxes('edge', [(0, PIER, zP - .25), (0, 266, zP - .5)], [(60, .5, .5), (60, 52, .8)], T['wood']); wm, wt, wb = mat('sea', (.012, .075, .095), .08); bump(wt, wb, noise(wt, .35, 7., .6), .55, .6); mesh('sea', np.array([(-6000, 240, WATER), (6000, 240, WATER), (6000, 14000, WATER), (-6000, 14000, WATER)], 'f4'), np.array([[0, 1, 2, 3]]), wm)
    hm, ht, hb = mat('hill', rough=.95); ht.links.new(ramp(ht, noise(ht, .004, 9., .6), [(.35, (.07, .10, .035)), (.65, (.22, .18, .08))]), hb.inputs['Base Color']); gx = np.linspace(-5200, 5200, 160); gy = np.linspace(3600, 6200, 40); X, Y = np.meshgrid(gx, gy); Z = 380 * np.exp(-((Y - 5200) / 700) ** 2) * (.55 + .3 * np.sin(X * .0013 + 1) + .2 * np.sin(X * .0037) + .08 * np.sin(X * .011 + Y * .004)); ii = (np.arange(39)[:, None] * 160 + np.arange(159)[None]).ravel(); mesh('hills', np.stack([X, Y, Z + WATER - 20], -1).reshape(-1, 3), np.stack([ii, ii + 1, ii + 161, ii + 160], 1), hm, True)
    gc, gs = [], []; by = 2300.; w0 = WATER
    for tx in (-520, 480):
        for s in (-14, 14): gc.append((tx, by + s, w0 + 113)); gs.append((13, 9, 227))
        for h in (75, 120, 165, 210): gc.append((tx, by, w0 + h)); gs.append((10, 28, 10))
    gc.append((-20, by, w0 + 70)); gs.append((3000, 28, 9)); xs = np.arange(-1500, 1460, 20.); cz = lambda x: np.where(np.abs(x + 20) < 500, 78 + 146 * ((x + 20) / 500) ** 2, np.maximum(75, 224 - 150 * (np.abs(x + 20) - 500) / 480))
    for x in xs: gc.append((x, by, w0 + (75 + float(cz(x))) / 2)); gs.append((1.6, 1.6, max(1, float(cz(x)) - 75))); q = float(cz(x + 20) - cz(x)); [gc.append((x + 5 + 10 * k, by, w0 + float(cz(x)) + q * (.25 + .5 * k))) or gs.append((11, 3.4, 3.4 + abs(q) * .5)) for k in (0, 1)]
    boxes('bridge', gc, gs, T['gg'])
    # street trees and awnings
    tm, tt, tb = mat('tree', rough=.9); tt.links.new(ramp(tt, noise(tt, 1.5, 4.), [(.35, (.022, .05, .012)), (.65, (.085, .15, .035))]), tb.inputs['Base Color']); A, R_, TK = [], [], []
    for q in np.arange(-6, 232, 14.8):
        for s in (-1, 1):
            if any(a - 2 < q < b + 2 for a, b in ((78, 92), (162, 176))): continue
            z = zc(q) + 4.3; e = rng.normal(0, 1, (2600, 3)); e /= np.linalg.norm(e, axis=1)[:, None]; cl = rng.normal(0, .75, (9, 3)); A.append(np.array([s * 9.3, q, z]) + cl[rng.integers(0, 9, 2600)] * [.8, 1, .7] + e * .85 * rng.uniform(.6, 1.1, (2600, 1))); R_.append(rng.uniform(.05, .13, 2600)); TK.append((s * 9.3, q, z - 2.1))
    points('trees', np.concatenate(A), np.concatenate(R_), tm); boxes('tk', TK, [(.2, .2, 4.4)] * len(TK), T['wood'])
    # moving things: one mesh per material, moved with numpy so motion blur is exact
    o = [person(f'x{k}', T['cloth'], arm=a, leg=l) for k, (a, l) in enumerate([((150, 145), 24), ((95, 120), 18), ((60, 150), 28), ((130, 80), 14), ((100, 95), 30), ((155, 60), 20)])]; PV = [np.array([v.co for v in q.data.vertices]) - [0, 0, .9] for q in o]; PF = np.array([p.vertices[:] for p in o[0].data.polygons]); [drop(q) for q in o]
    v, f = ico(2); OR = (v * .062, np.concatenate([f, f[:, 2:]], 1)); G = {}
    for k, (kind, *_) in enumerate(LAY):
        c = rng.random()
        for m_, v, f in model(kind, k, rng): G.setdefault(m_, []).append((k, np.asarray(v, float), np.asarray(f), c))
    GRP = {}
    for m_, L in G.items():
        off = np.cumsum([0] + [len(v) for _, v, *_ in L]); V = np.concatenate([v for _, v, *_ in L]); F = np.concatenate([f + o_ for (_, _, f, _), o_ in zip(L, off)]); ob = mesh('mv_' + m_, V, F, T[m_], m_ in ('cloth', 'hero', 'fruit')); attr(ob, 'tone', np.concatenate([np.full(len(v), c) for _, v, _, c in L])); GRP[m_] = (ob, np.concatenate([np.full(len(v), k) for k, v, *_ in L]), V)
    # nails let go: boards and trim drop off the houses as we pass
    global PC; g = np.random.default_rng(12); n = 420; q = g.uniform(30, 235, n); s = g.choice([-1, 1], n); PC = dict(x=s * g.uniform(9.3, 10.3, n), y=q, z=zs(q) + g.uniform(4, 12, n), s=np.stack([g.uniform(.05, .1, n), g.uniform(.8, 3., n), g.uniform(.14, .3, n)], 1), t=np.interp(q - g.uniform(14, 42, n), HY[:N], _t[:N]), w=g.uniform(-4, 4, (n, 3)), sx=-s * g.uniform(.4, 3.2, n), n=n); PL = boxes('boards', np.zeros((n, 3)), PC['s'], T['trim'])
def board(t):
    q = np.maximum(t - PC['t'], 0) * 1.12; g0 = zs(PC['y']) + .12; tf = np.sqrt(np.maximum(PC['z'] - g0, 0) / 4.9); fall = np.minimum(q, tf); sl = np.maximum(q - tf, 0); y = PC['y'] + .5 * 2.9 * sl ** 2; x = PC['x'] + PC['sx'] * np.minimum(q, 3.2); z = np.where(q < tf, PC['z'] - 4.9 * q * q, zs(y) + .12); a = PC['w'] * fall[:, None] + np.array([0, 0, .6]) * PC['w'][:, 2:3] * sl[:, None] * .4; c, s = np.cos(a), np.sin(a); v = CUBE[None] * PC['s'][:, None]; X, Y, Z = v[..., 0], v[..., 1], v[..., 2]; Y, Z = Y * c[:, :1] - Z * s[:, :1], Y * s[:, :1] + Z * c[:, :1]; X, Y = X * c[:, 2:] - Y * s[:, 2:], X * s[:, 2:] + Y * c[:, 2:]; hide = (t < PC['t']) | (y > PIER); return np.stack([X + x[:, None], Y + y[:, None], Z + np.where(hide, -400, z)[:, None]], -1).reshape(-1, 3)
def frame(i):
    t = i / FPS; h = .008; A, B = at(t), at(t + h)
    e = camera(i)['eye']; bad = np.zeros(len(LAY), bool)
    for k, (kind, *_) in enumerate(LAY): q = A[k, :, :3].T @ (e - A[k, :, 3]); bad[k] = np.all(np.abs(q) < np.array(SZ[kind]) / 2 + (.55 if kind not in ('orange', 'crate') else .75))
    A[bad, :, 3] -= [0, 0, 500]; B[bad, :, 3] -= [0, 0, 500]
    for ob, k, V in GRP.values(): a, b = [np.einsum('nij,nj->ni', Q[k, :, :3], V) + Q[k, :, 3] for Q in (A, B)]; setco(ob, a); attr(ob, 'velocity', (b - a) / h, 'FLOAT_VECTOR')
    a = board(t); setco(PL, a); attr(PL, 'velocity', np.clip((board(t + h) - a) / h, -40, 40), 'FLOAT_VECTOR')
# ---- finishing
HAZE = (4600., (.78, .98, 1.20), 'horizon'); EXPO = .56; SAT = .26
def hud(i):
    t = i / FPS; L = []; a = min(1, max(0, (2.6 - t) * 6)); L += [('What if', 540, 235, 66, '#ffffff', a, 1), ('FRICTION', 540, 335, 160, '#ffd23c', a, 1), ('disappeared?', 540, 445, 84, '#ffffff', a, 1)]
    if t > 2.6: v = max(0, np.interp(t, _t, np.convolve(HV, _w, 'same'))) * 2.237; k = min(1, (t - 2.6) * 6); L += [(f'{v:.0f} MPH', 540, 265, 160, '#ffd23c', k, 1)]
    for a, b, s in ((2.8, 5.2, 'shoes: useless'), (5.4, 7.8, 'brakes: useless'), (8.0, 10.6, 'nails and screws: letting go'), (10.8, 13.4, 'a bus and an orange: same speed'), (13.8, 17.2, 'and nothing ever stops')):
        if a < t < b: L.append((s, 540, 390, 62, '#ffffff', min(1, (t - a) * 7) * min(1, (b - t) * 7), 1))
    return L
def _spl():
    if M is None: return []
    out = []; ts = np.arange(0, N) / FPS; Z = np.array([at(u)[:, :, 3] for u in ts])
    for k, (kind, *_) in enumerate(LAY):
        w = np.where((Z[:, k, 2] < WATER + .5) & (Z[:, k, 1] > PIER))[0]
        if len(w): out.append((ts[w[0]], *Z[w[0], k, :2], {'car': 1.5, 'bus': 2.6, 'cable': 2.6, 'orange': .18, 'crate': .5, 'bin': .5}.get(kind, .8)))
    return out
SPL = _spl()
def cards(i):
    t = i / FPS; P, R, A, C, I = [], [], [], [], []
    for n, (t0, x, y, s) in enumerate(SPL):
        q = t - t0
        if 0 < q < 1.5: g = np.random.default_rng(n); m = 14 if s > .4 else 3; vx, vy, vz = g.normal(0, 2.2, m) * s, g.normal(1, 2, m) * s, g.uniform(3, 8.5, m) * s ** .6; P.append(np.stack([x + vx * q, y + vy * q, np.maximum(WATER + vz * q - 4.9 * q * q, WATER)], 1)); R.append(s * (.35 + 1.1 * q) * g.uniform(.6, 1.3, m)); A.append(np.full(m, .75 * (1 - q / 1.5))); C.append(np.tile([1.5, 1.65, 1.7], (m, 1))); I.append(np.arange(m) + n)
    return tuple(np.concatenate(v) for v in (P, R, A, C, I)) if P else None
def cues(): return [(0, 'whoosh', 1.0), (0, 'rumble', .7, 5), (0, 'wind', .9, 6), (2.6, 'hit', .45), (5.4, 'hit', .5), (4.5, 'roar', .5, 6), (8, 'debris', 1.0, 5), (8, 'hit', .6), (10.8, 'hit', .5), (6, 'wind', 1.2, 10.5), (9.5, 'rumble', .8, 6)] + [(t0, 'hit' if s > 1 else 'whoosh', .5 if s > 1 else .2) for t0, _, _, s in SPL if s > .6][:12]
MUSIC = dict(root=38, bpm=132, gain=1.1)
if __name__ == '__main__' and sys.argv[1:] == ['sim']: sim()
