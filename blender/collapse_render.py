# Blender test, step 2: render the wave + collapse with Cycles. Writes out/bl/f/NNNN.exr (colour + depth)
# Run: /home/user/blender-env/bin/python blender/collapse_render.py 'f0,f1,..' [scale%] [samples]      or  'all' (shared queue: frames that exist are skipped)
import bpy, numpy as np, sys, os, time, math
from mathutils import Matrix, Vector
N, FPS, SPEED = 96, 30, 1.32; V, Y0 = 38., 32.          # playback runs 1.32x the simulated time
D = np.load('out/bl/sim.npz'); M, P = D['M'], D['P']; rng = np.random.default_rng(1)
CUBE = np.array([(a, b, e) for a in (-1, 1) for b in (-1, 1) for e in (-1, 1)]) / 2.; FACES = np.array([(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
def mesh(name, v, f, mat, smooth=False):
    m = bpy.data.meshes.new(name); nf = len(f); k = f.shape[1]; m.vertices.add(len(v)); m.vertices.foreach_set('co', np.asarray(v, 'f4').ravel()); m.loops.add(nf * k); m.loops.foreach_set('vertex_index', f.astype('i4').ravel()); m.polygons.add(nf); m.polygons.foreach_set('loop_start', np.arange(nf, dtype='i4') * k); m.polygons.foreach_set('use_smooth', np.full(nf, smooth)); m.update(calc_edges=True)
    m.materials.append(mat); o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o); return o
def attr(o, name, val, kind='FLOAT'):
    m = o.data; a = m.attributes.get(name) or m.attributes.new(name, kind, 'POINT'); a.data.foreach_set('vector' if kind == 'FLOAT_VECTOR' else 'value', np.asarray(val, 'f4').ravel())
def boxes(name, C, S, mat, tone=None):
    n = len(C); v = (np.asarray(C)[:, None] + CUBE[None] * np.asarray(S)[:, None]).reshape(-1, 3); f = (FACES[None] + (np.arange(n) * 8)[:, None, None]).reshape(-1, 4); o = mesh(name, v, f, mat); attr(o, 'tone', np.repeat(rng.random(n) if tone is None else tone, 8)); return o
# ---- materials
def mat(name): m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF']
def nd(t, kind, **k):
    n = t.nodes.new(kind)
    for a, b in k.items():
        if a.startswith('i_'): n.inputs[a[2:].replace('_', ' ')].default_value = b
        else: setattr(n, a, b)
    return n
def ramp(t, src, stops):
    r = nd(t, 'ShaderNodeValToRGB'); e = r.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for x, (p, c) in zip(e, stops): x.position = p; x.color = (*c, 1)
    t.links.new(src, r.inputs[0]); return r.outputs[0]
def materials():
    T = {}
    m, t, b = mat('concrete'); a = nd(t, 'ShaderNodeAttribute', attribute_name='tone'); g = nd(t, 'ShaderNodeNewGeometry'); n = nd(t, 'ShaderNodeTexNoise', i_Scale=.35, i_Detail=8.); t.links.new(g.outputs['Position'], n.inputs['Vector']); mx = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(a.outputs['Fac'], mx.inputs[0]); mx.inputs[1].default_value = .5; t.links.new(n.outputs[0], mx.inputs[2]); t.links.new(ramp(t, mx.outputs[0], [(.3, (.13, .12, .11)), (1., (.42, .39, .35))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; T['concrete'] = m
    m, t, b = mat('glass'); a = nd(t, 'ShaderNodeAttribute', attribute_name='tone'); t.links.new(ramp(t, a.outputs['Fac'], [(0, (.012, .022, .032)), (.8, (.03, .055, .07)), (.93, (.20, .21, .20)), (1, (.32, .31, .28))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .07; b.inputs['IOR'].default_value = 1.9; T['glass'] = m
    m, t, b = mat('street'); g = nd(t, 'ShaderNodeNewGeometry'); n = nd(t, 'ShaderNodeTexNoise', i_Scale=.15, i_Detail=9.); t.links.new(g.outputs['Position'], n.inputs['Vector']); t.links.new(ramp(t, n.outputs[0], [(.3, (.035, .035, .037)), (.7, (.075, .073, .07))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .55; T['street'] = m
    m, t, b = mat('water'); a = nd(t, 'ShaderNodeAttribute', attribute_name='foam'); r = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); w = nd(t, 'ShaderNodeTexNoise', i_Scale=.11, i_Detail=10., i_Roughness=.68, i_Distortion=1.2); t.links.new(r.outputs['Vector'], w.inputs['Vector']); s = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(w.outputs[0], s.inputs[0]); s.inputs[1].default_value = 1.7; q = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(a.outputs['Fac'], q.inputs[0]); q.inputs[1].default_value = 1.15; q.inputs[2].default_value = -1.05; t.links.new(q.outputs[0], s.inputs[2]); fo = ramp(t, s.outputs[0], [(.24, (0, 0, 0)), (.50, (.30, .30, .30)), (.86, (1, 1, 1))])
    c = nd(t, 'ShaderNodeMix', data_type='RGBA'); t.links.new(fo, c.inputs['Factor']); c.inputs[6].default_value = (.016, .055, .054, 1); c.inputs[7].default_value = (.74, .78, .78, 1); t.links.new(c.outputs[2], b.inputs['Base Color']); ro = nd(t, 'ShaderNodeMapRange'); t.links.new(fo, ro.inputs[0]); ro.inputs[3].default_value = .10; ro.inputs[4].default_value = .85; t.links.new(ro.outputs[0], b.inputs['Roughness']); b.inputs['IOR'].default_value = 1.33
    n2 = nd(t, 'ShaderNodeTexNoise', i_Scale=.6, i_Detail=12., i_Roughness=.74); t.links.new(r.outputs['Vector'], n2.inputs['Vector']); bu = nd(t, 'ShaderNodeBump', i_Strength=.8, i_Distance=1.3); t.links.new(n2.outputs[0], bu.inputs['Height']); t.links.new(bu.outputs[0], b.inputs['Normal']); T['water'] = m
    m, t, b = mat('spray'); b.inputs['Base Color'].default_value = (.86, .88, .88, 1); b.inputs['Roughness'].default_value = .8; b.inputs['Emission Color'].default_value = (.62, .72, .78, 1); b.inputs['Emission Strength'].default_value = .5; T['spray'] = m
    m, t, b = mat('car'); a = nd(t, 'ShaderNodeAttribute', attribute_name='tone'); t.links.new(ramp(t, a.outputs['Fac'], [(0, (.5, .5, .5)), (.3, (.02, .02, .025)), (.5, (.45, .03, .02)), (.7, (.75, .5, .03)), (1, (.05, .12, .3))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .25; T['car'] = m
    m, t, b = mat('tree'); g = nd(t, 'ShaderNodeNewGeometry'); n = nd(t, 'ShaderNodeTexNoise', i_Scale=.6, i_Detail=4.); t.links.new(g.outputs['Position'], n.inputs['Vector']); t.links.new(ramp(t, n.outputs[0], [(.35, (.022, .040, .014)), (.65, (.07, .11, .035))]), b.inputs['Base Color']); b.inputs['Roughness'].default_value = .9; T['tree'] = m
    m, t, b = mat('line'); b.inputs['Base Color'].default_value = (.6, .58, .5, 1); T['line'] = m
    return T
# ---- city: same kit of floor plates, piers and glass as the tower, but solid. Streets run along x and y.
def building(cx, cy, wx, wy, h, style, G):
    fh = 3.8; n = int(h / fh); G['glass'].append(((cx, cy, h / 2), (wx - .7, wy - .7, h)));
    for f in range(n + 1): G['concrete'].append(((cx, cy, f * fh), (wx, wy, .55 if style else .9)))
    st = 3.3 if style else 5.0; th = .35 if style else 1.3
    for a, b, ax in ((wx, wy, 0), (wy, wx, 1)):
        k = max(2, int(round(a / st)))
        for i in range(k + 1):
            q = -a / 2 + i * a / k
            for s in (-1, 1): p = (cx + q, cy + s * (b / 2 - .1), h / 2) if ax == 0 else (cx + s * (b / 2 - .1), cy + q, h / 2); G['concrete'].append((p, (th, .5, h) if ax == 0 else (.5, th, h)))
    G['concrete'].append(((cx, cy, h + 1.2), (wx, wy, 2.4)))
    for _ in range(4): G['concrete'].append(((cx + rng.uniform(-.3, .3) * wx, cy + rng.uniform(-.3, .3) * wy, h + 3.5), (rng.uniform(3, 8), rng.uniform(3, 8), 5)))
def city(T):
    G = {'glass': [], 'concrete': []}
    for ix in range(-7, 8):
        for iy in range(-3, 9):
            if ix == 0 and iy == 0: continue
            if iy < 0 and abs(ix + .7) < 1.2: continue      # open sight line for the camera
            x, y = ix * 46 + (0 if iy == 0 else rng.uniform(-2, 2)), iy * 48; h = rng.uniform(28, 82) * (1 if iy < 3 else 1.25) + (45 if rng.random() < .16 else 0)
            if iy < 0: h = rng.uniform(18, 42)
            building(x, y, rng.uniform(24, 31), rng.uniform(24, 32), h, rng.random() < .5, G)
    for k, L in G.items(): boxes('city_' + k, [a for a, _ in L], [b for _, b in L], T[k])
    C, S = [], []; tn = []
    for i in range(230):
        ax = rng.random() < .5; r = rng.integers(-3, 4); q = rng.uniform(-150, 60); lane = rng.choice([-3.2, 3.2]); p = ((r + .5) * 46 + lane, q) if ax else (q * 1.2 + 40, (rng.integers(-3, 1) + .5) * 48 + lane); s = (1.9, 4.5) if ax else (4.5, 1.9); e = rng.random(); C += [(*p, .75), (*p, 1.4)]; S += [(*s, .9), (s[0] * .8, s[1] * .55, .7)]; tn += [e, .3]
    boxes('cars', C, S, T['car'], np.array(tn))
    L = [((ix + .5) * 46 + o, q, .02) for ix in range(-4, 4) for o in (0,) for q in range(-160, 80, 9)]; boxes('lanes', L, [(.35, 4, .03)] * len(L), T['line']); L = [(q, (iy + .5) * 48, .02) for iy in range(-4, 2) for q in range(-200, 200, 9)]; boxes('lanes2', L, [(4, .35, .03)] * len(L), T['line']); L = [(ix * 46, iy * 48, .1) for ix in range(-7, 8) for iy in range(-4, 9)]; boxes('walks', L, [(33.5, 35.5, .3)] * len(L), T['concrete'])
    Q, RR = [], []
    for ix, iy in ((0, -1), (-1, -1), (0, -2), (-1, -2), (0, -3), (-1, -3)):
        for _ in range(26): c = np.array([ix * 46 + rng.uniform(-14, 14), iy * 48 + rng.uniform(-15, 15), rng.uniform(4.5, 7.5)]); m = 14; cl = rng.normal(0, 1, (m, 3)); cl /= np.linalg.norm(cl, axis=1)[:, None]; a = rng.normal(0, 1, (5200, 3)); a /= np.linalg.norm(a, axis=1)[:, None]; Q.append(c + cl[rng.integers(0, m, 5200)] * [2.2, 2.2, 1.7] + a * 1.5 * rng.uniform(.55, 1.1, (5200, 1))); RR.append(rng.uniform(.05, .15, 5200))
    Q, RR = np.concatenate(Q), np.concatenate(RR); d = bpy.data.pointclouds.new('trees'); d.resize(len(Q)); d.points.foreach_set('co', Q.astype('f4').ravel()); d.attributes.new('radius', 'FLOAT', 'POINT') if 'radius' not in d.attributes else 0; d.attributes['radius'].data.foreach_set('value', RR.astype('f4')); d.materials.append(T['tree']); bpy.context.scene.collection.objects.link(bpy.data.objects.new('trees', d)); L = [(ix * 46, iy * 48, .15) for ix in (0, -1) for iy in (-1, -2, -3)]; boxes('lawn', L, [(29, 31, .4)] * len(L), T['tree']); g = mesh('ground', np.array([(-3000, -3000, 0), (3000, -3000, 0), (3000, 3000, 0), (-3000, 3000, 0)], 'f4'), np.array([[0, 1, 2, 3]]), T['street'])
# ---- noise for the water shape (sums of rotated, warped sine ridges: cheap, smooth, seamless in time)
_w = [(np.array([math.cos(a), math.sin(a)]) / L, ph, sp) for a, L, ph, sp in zip(rng.uniform(0, 6.28, 40), 1 / np.linspace(1 / 26., 1 / 2.4, 40), rng.uniform(0, 6.28, 40), rng.uniform(.6, 2.2, 40))]
def turb(a, b, t, i0, i1, ridge=True):
    s = 0; A = 0
    for i in range(i0, i1):
        k, ph, sp = _w[i]; g = 1 / (1 + .16 * i); q = np.sin(6.283 * (a * k[0] + b * k[1]) + ph + sp * t * 2 + (0 if i < 2 else .8 * np.sin(a * .07 + b * .05 + i))); s = s + g * ((1 - 2 * np.abs(q)) if ridge else q); A += g
    return s / A
NU, NV = 760, 560
def water(T):
    u = np.linspace(-1, 1, NU); X = 330 * np.sign(u) * (.45 * np.abs(u) + .55 * np.abs(u) ** 2.2); v = np.linspace(0, 1, NV); i = np.arange((NV - 1) * (NU - 1)).reshape(NV - 1, NU - 1); a = (np.arange(NV - 1)[:, None] * NU + np.arange(NU - 1)[None]).ravel(); f = np.stack([a, a + 1, a + NU + 1, a + NU], 1); return mesh('water', np.zeros((NU * NV, 3)), f, T['water'], True), X, v
PRO_S = np.array([0, .10, .22, .36, .50, .60, .68, .76, .88, 1.]); PRO_Y = np.array([-26, -12, -4, 1.5, 3.5, 1.5, 2., 14, 70, 420.]); PRO_Z = np.array([0., 5.5, 14, 27, 42, 53, 58.5, 58, 53, 50.])   # cross-section of the bore: toe, steep face, leaning lip, flat back
from numpy import interp
def smooth_profile(s):
    q = np.linspace(-.04, .04, 9)[:, None]; return sum(interp(np.clip(s + e, 0, 1), PRO_S, PRO_Y) for e in q[:, 0]) / 9, sum(interp(np.clip(s + e, 0, 1), PRO_S, PRO_Z) for e in q[:, 0]) / 9
def front(x, t): return Y0 - V * t + 7 * np.sin(x * .021 + .6) + 4 * np.sin(x * .053 + 2) + .0009 * x * x * .35 - 6
def water_at(X, vv, t):
    x = np.broadcast_to(X, (len(vv), len(X))); s = np.broadcast_to(vv[:, None], x.shape); py, pz = smooth_profile(vv); y = front(x, t) + py[:, None]; k = np.clip(pz / 58, 0, 1)[:, None]; hs = 1 + .16 * np.sin(x * .03 + 1.1) + .09 * np.sin(x * .071 + t); z = pz[:, None] * hs
    arc = np.cumsum(np.r_[0, np.hypot(np.diff(py), np.diff(pz))])[:, None] + 9 * t; arc = np.broadcast_to(arc, x.shape); far = np.exp(-np.maximum(0, py[:, None] - 40) / 160)
    big = turb(x, arc, t, 0, 9, False); mid = turb(x, arc, t * 1.4, 4, 18); sm = turb(x, arc, t * 1.7, 18, 40); toe = np.exp(-((vv - .10) / .10) ** 2)[:, None]; lip = np.exp(-((vv - .66) / .09) ** 2)[:, None]
    d = (3.8 * big + 3.4 * mid * (.55 + toe + lip) + 1.15 * sm * (.5 + 1.2 * toe + lip)) * (.30 + .7 * far); ny = np.gradient(pz, vv + 0); nz = -np.gradient(py, vv + 0); L = np.hypot(ny, nz) + 1e-6; y = y - d * (ny / L)[:, None]; z = z - d * (nz / L)[:, None]; z = np.where(vv[:, None] < .015, -1, np.maximum(z, -.5))
    foam = .40 + .75 * toe + .70 * lip + .22 * mid + .20 * big + .15 * np.clip((py[:, None] - 5) / 30, 0, 1) * 1; return np.stack([x, y, z], -1).reshape(-1, 3), foam.ravel(), np.stack([x, arc, np.zeros_like(x) + t * 1.5], -1).reshape(-1, 3)
# ---- spray: ballistic drops thrown from the lip, the toe and the tower as it bursts
def spray_setup():
    n = 260000; t0 = rng.uniform(-2.2, 4.6, n); x = np.where(rng.random(n) < .62, rng.normal(-8, 60, n), rng.uniform(-260, 260, n)); kind = rng.random(n); y = front(x, t0); jet = .5 + .5 * np.sin(x * .19 + 5 * np.sin(x * .043) + t0 * 2.); lipz = 58 * (1 + .16 * np.sin(x * .03 + 1.1) + .09 * np.sin(x * .071 + t0))
    p = np.stack([x, y + np.where(kind < .55, 2 + rng.normal(0, 2, n), -20 + rng.normal(0, 5, n)), np.where(kind < .55, lipz + rng.normal(0, 1.5, n), rng.uniform(1, 9, n))], 1); up = np.where(kind < .55, 4 + 15 * jet * rng.random(n) ** 1.5, 5 + 17 * jet * rng.random(n)); v = np.stack([rng.normal(0, 4, n), -V * rng.uniform(.75, 1.25, n), up], 1)
    b = rng.random(n) < .15; m = b.sum(); a = rng.uniform(-1, 1, m); tb = .38 + rng.gamma(2., .35, m); p[b] = np.stack([a * 17, 14 - 30 * rng.random(m), rng.uniform(2, 52, m)], 1); t0[b] = np.maximum(tb, (26 - p[b][:, 1]) / V); v[b] = np.stack([a * 20 + rng.normal(0, 6, m), -rng.uniform(5, 46, m), rng.gamma(2., 8, m)], 1)
    return t0, p, v, .04 + .12 * rng.random(n) ** 3 + .20 * (rng.random(n) < .015)
SP = spray_setup()
def spray_at(t):
    t0, p, v, r = SP; a = t - t0; ok = (a > 0) & (a < 2.6); k = .55; e = (1 - np.exp(-k * np.maximum(a, 0))) / k; q = p + v * e[:, None]; q[:, 2] -= 9.81 * (np.maximum(a, 0) - e) / k; w = v * np.exp(-k * np.maximum(a, 0))[:, None]; w[:, 2] -= 9.81 * e; ok &= q[:, 2] > 0; return q[ok], w[ok], (r * np.clip(1.3 - a / 2.6, .2, 1) * np.clip(a * 8, 0, 1))[ok]
def tower_at(t):
    f = np.clip(t * FPS, 0, len(M) - 1.001); i = int(f); w = f - i; A = M[i] * (1 - w) + M[i + 1] * w; return A
def shake(u): a = 1.1 * np.exp(-max(0, u - .30) * 1.1) * (u > .30) + .12; return a * np.array([math.sin(u * 31) + .6 * math.sin(u * 47 + 1), 0, math.sin(u * 37 + 2) + .5 * math.sin(u * 53)]) * .5
def camera(u): k = u / (N / FPS); return np.array([-46 - 6 * k, -168 - 14 * k, 30 + 12 * k]) + shake(u) * .5, np.array([2, 0, 63 - 9 * k]) + shake(u)
def main():
    which, pct, spp = sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 100, int(sys.argv[3]) if len(sys.argv) > 3 else 48
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; T = materials(); city(T); wo, X, vv = water(T)
    cam = bpy.data.cameras.new('c'); cam.sensor_fit = 'VERTICAL'; cam.angle = math.radians(56); cam.clip_end = 5000; co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co
    su = bpy.data.lights.new('sun', 'SUN'); su.energy = 5.0; su.angle = .02; su.color = (1, .83, .64); so = bpy.data.objects.new('sun', su); so.rotation_euler = Vector((.62, .55, -.52)).to_track_quat('-Z', 'Y').to_euler(); sc.collection.objects.link(so)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; t = w.node_tree; bg = t.nodes['Background']; tc = nd(t, 'ShaderNodeTexCoord'); se = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Generated'], se.inputs[0]); mp = nd(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 3.2); t.links.new(tc.outputs['Generated'], mp.inputs[0]); cn = nd(t, 'ShaderNodeTexNoise', i_Scale=2.6, i_Detail=9., i_Roughness=.58, i_Distortion=.5); t.links.new(mp.outputs[0], cn.inputs['Vector']); cl = ramp(t, cn.outputs[0], [(.36, (.16, .20, .25)), (.52, (.36, .40, .44)), (.68, (.95, .88, .78))]); hz = ramp(t, se.outputs[2], [(0, (.86, .74, .60)), (.22, (.42, .47, .52)), (1, (.17, .22, .30))]); mi = nd(t, 'ShaderNodeMix', data_type='RGBA'); mi.inputs['Factor'].default_value = .55; t.links.new(hz, mi.inputs[6]); t.links.new(cl, mi.inputs[7]); t.links.new(mi.outputs[2], bg.inputs[0]); bg.inputs[1].default_value = .55
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = 1080, 1920, pct; r.fps = FPS; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.use_persistent_data = False; c = sc.cycles; c.samples = spp; c.use_adaptive_sampling = True; c.adaptive_threshold = .05; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 1; c.caustics_reflective = False; c.caustics_refractive = False
    if os.environ.get('TH'): r.threads_mode = 'FIXED'; r.threads = int(os.environ['TH'])
    sc.view_layers[0].use_pass_z = True; r.image_settings.media_type = 'MULTI_LAYER_IMAGE' if hasattr(r.image_settings, 'media_type') else r.image_settings.media_type; r.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; r.image_settings.color_depth = '16'; r.image_settings.exr_codec = 'ZIP'
    TW = {k: np.where(P[:, 6] == i)[0] for i, k in enumerate(('concrete', 'glass'))}; TO = {k: boxes('tower_' + k, P[ix, :3], P[ix, 3:6], T[k]) for k, ix in TW.items()}; pc = None; out = os.environ.get('OUT', 'out/bl/f'); os.makedirs(out, exist_ok=True)
    fr = range(N) if which == 'all' else [int(x) for x in which.split(',')]
    for i in fr:
        fn = f'{out}/{i:04d}.exr'
        if which == 'all':
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
        t0 = time.time(); u = i / FPS; t = u * SPEED; h = .01
        co_, fo, rs = water_at(X, vv, t); c2, _, _ = water_at(X, vv, t + h); wo.data.vertices.foreach_set('co', co_.astype('f4').ravel()); attr(wo, 'foam', fo); attr(wo, 'rest', rs, 'FLOAT_VECTOR'); vs = SPEED / FPS * FPS   # velocities are per second of playback
        attr(wo, 'velocity', (c2 - co_) / h * vs, 'FLOAT_VECTOR'); wo.data.update()
        A, B = tower_at(t), tower_at(t + h)
        for k, ix in TW.items():
            c0 = CUBE[None] * P[ix, None, 3:6]; a, b = [np.einsum('nij,nkj->nki', Q[ix, :, :3], c0) + Q[ix, None, :, 3] for Q in (A, B)]; o = TO[k]; o.data.vertices.foreach_set('co', a.astype('f4').ravel()); attr(o, 'velocity', (b - a) / h * vs, 'FLOAT_VECTOR'); o.data.update()
        q, vel, rad = spray_at(t)
        if pc: d = pc.data; bpy.data.objects.remove(pc); bpy.data.pointclouds.remove(d)
        d = bpy.data.pointclouds.new('spray'); d.resize(len(q)); d.points.foreach_set('co', q.astype('f4').ravel()); d.attributes.new('radius', 'FLOAT', 'POINT') if 'radius' not in d.attributes else 0; d.attributes['radius'].data.foreach_set('value', rad.astype('f4')); d.attributes.new('velocity', 'FLOAT_VECTOR', 'POINT').data.foreach_set('vector', (vel * vs).astype('f4').ravel()); d.materials.append(T['spray']); pc = bpy.data.objects.new('spray', d); sc.collection.objects.link(pc)
        for g, (e, tg) in ((0, camera(u - .5 / FPS)), (1, camera(u)), (2, camera(u + .5 / FPS))): co.location = e; co.rotation_euler = Vector(tg - e).to_track_quat('-Z', 'Y').to_euler(); co.keyframe_insert('location', frame=i * 2 + g); co.keyframe_insert('rotation_euler', frame=i * 2 + g)
        sc.frame_set(i * 2 + 1); r.filepath = fn; bpy.ops.render.render(write_still=True); co.animation_data_clear(); print('FRAME', i, round(time.time() - t0, 1), 's, spray', len(q), flush=True)
if __name__ == '__main__': main()
