# Draw the bullet film's simulations. python bview.py SIMDIR SCENE OUT f0,f1.. PCT SPP [eye tgt fov]   ; used as a module by bfilm.py
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.path.dirname(os.path.abspath(__file__)) + '/../blender']
import numpy as np, bpy; from bkit import *; bpy.utils.expose_bundled_modules(); import openvdb as vdb
FACE = np.array([[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]])
def solid(name, col, s, rough=.9, kind='', col2=None, spec=.3):      # texture sticks to the piece: 'rest' = where the point was before anything broke, 'uv' = flat coordinates on that face
    m, t, b = mat(name, col, rough, spec=spec); at = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); uv = nd(t, 'ShaderNodeAttribute', attribute_name='uv'); N = lambda sc, d=10., r=.65: (lambda n: (t.links.new(at.outputs['Vector'], n.inputs['Vector']), n.outputs[0])[1])(nd(t, 'ShaderNodeTexNoise', i_Scale=sc / s, i_Detail=d, i_Roughness=r)); c = np.array(col)
    base = ramp(t, N(1.3), [(.3, tuple(c * .66)), (.7, tuple(np.minimum(1, c * 1.28)))]); h = N(26., 12., .75)
    if kind in ('brick', 'tile'):
        w, he, mo = (.225, .075, .010) if kind == 'brick' else (.25, .33, .012); k = nd(t, 'ShaderNodeTexBrick', i_Scale=1., i_Brick_Width=w, i_Row_Height=he, i_Mortar_Size=mo * .5, i_Mortar_Smooth=.1, i_Bias=-.1); k.inputs['Color1'].default_value = (*(c * .72), 1); k.inputs['Color2'].default_value = (*np.minimum(1, c * 1.3), 1); k.inputs['Mortar'].default_value = (*(col2 or (.45, .43, .39)), 1); t.links.new(uv.outputs['Vector'], k.inputs['Vector']); x = nd(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); x.inputs[0].default_value = .7; t.links.new(k.outputs[0], x.inputs[6]); t.links.new(ramp(t, N(1.1), [(.25, (.55, .55, .55)), (.7, (1, 1, 1))]), x.inputs[7]); base = x.outputs[2]
        bump(t, b, k.outputs[1], -.5, .012); t.links.new(base, b.inputs['Base Color']); return m
    if kind == 'win':      # rows of windows, 3.5 m floors
        k = nd(t, 'ShaderNodeTexBrick', i_Scale=1., i_Brick_Width=3., i_Row_Height=3.5, i_Mortar_Size=.55, i_Mortar_Smooth=.02, i_Bias=0., offset=0.); k.inputs['Color1'].default_value = (.03, .045, .06, 1); k.inputs['Color2'].default_value = (.09, .12, .15, 1); k.inputs['Mortar'].default_value = (*c, 1); t.links.new(uv.outputs['Vector'], k.inputs['Vector']); sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(uv.outputs['Vector'], sp.inputs[0]); x = nd(t, 'ShaderNodeMix', data_type='RGBA'); g = nd(t, 'ShaderNodeMath', operation='GREATER_THAN'); g.inputs[1].default_value = .6; t.links.new(sp.outputs[2], g.inputs[0]); t.links.new(g.outputs[0], x.inputs[0]); t.links.new(k.outputs[0], x.inputs[6]); t.links.new(base, x.inputs[7]); base = x.outputs[2]; t.links.new(ramp(t, k.outputs[1], [(0, (.12,) * 3), (1, (.85,) * 3)]), b.inputs['Roughness'])
    if kind == 'mount':      # layered rock, with snow where the slope is gentle (uv z = how level the ground is) and in the cracks
        sp = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(uv.outputs['Vector'], sp.inputs[0]); mp = nd(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.12, .12, 1.); mp.inputs['Rotation'].default_value = (.16, .06, 0); t.links.new(at.outputs['Vector'], mp.inputs[0]); la = nd(t, 'ShaderNodeTexNoise', i_Scale=.011, i_Detail=9., i_Roughness=.72); t.links.new(mp.outputs[0], la.inputs['Vector']); base = ramp(t, la.outputs[0], [(.30, (.035, .032, .032)), (.45, (.10, .088, .078)), (.55, (.055, .05, .048)), (.68, (.20, .165, .125))])
        rn = nd(t, 'ShaderNodeTexNoise', i_Scale=.0042, i_Detail=15., i_Roughness=.68, i_Lacunarity=2.1, i_Distortion=.4); rn.noise_type = 'RIDGED_MULTIFRACTAL'; rn.normalize = True; t.links.new(at.outputs['Vector'], rn.inputs['Vector']); a = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); a.inputs[1].default_value = .62; t.links.new(N(1.6, 15., .78), a.inputs[0]); t.links.new(sp.outputs[2], a.inputs[2]); a2 = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); a2.inputs[1].default_value = -.30; t.links.new(rn.outputs[0], a2.inputs[0]); t.links.new(a.outputs[0], a2.inputs[2]); x = nd(t, 'ShaderNodeMix', data_type='RGBA'); t.links.new(ramp(t, a2.outputs[0], [(.80, (0, 0, 0)), (.86, (1, 1, 1))]), x.inputs[0]); t.links.new(base, x.inputs[6]); x.inputs[7].default_value = (.80, .84, .90, 1); t.links.new(x.outputs[2], b.inputs['Base Color']); b1 = nd(t, 'ShaderNodeBump', i_Strength=.9, i_Distance=95.); t.links.new(rn.outputs[0], b1.inputs['Height']); b2 = nd(t, 'ShaderNodeBump', i_Strength=.8, i_Distance=14.); t.links.new(N(14., 15., .75), b2.inputs['Height']); t.links.new(b1.outputs[0], b2.inputs['Normal']); t.links.new(b2.outputs[0], b.inputs['Normal']); return m
    t.links.new(base, b.inputs['Base Color']); bump(t, b, h if kind != 'mount' else N(7., 14., .72), .7 if kind != 'mount' else 1., .012 * s if kind != 'mount' else 45.); return m
def glass(): m, t, b = mat('glass', (.05, .07, .08), .03, spec=.9); b.inputs['Alpha'].default_value = .45; b.inputs['Transmission Weight'].default_value = 0; return m
WALLS = [(.30, .27, .23), (.17, .19, .22), (.20, .125, .095), (.40, .39, .37)]
def palette(s=1.):      # (outside, inside of the break) for every material number in bsim.py
    C = [((.36, .10, .055), 'brick', .25), ((.40, .39, .37), '', 1.), None, ((.30, .17, .075), '', .4), ((.17, .065, .045), 'tile', .3), ((.74, .71, .65), '', 1.), ((.10, .17, .26), '', .3), ((.17, .15, .135), 'mount', 260.), ((.86, .88, .92), '', 1.), ((.82, .82, .80), '', .5), ((.36, .10, .055), '', .25), *[(c, 'win', 12.) for c in WALLS], ((.68, .64, .56), '', .8), ((.52, .39, .23), '', 5.)]; O = []
    for i, c in enumerate(C):
        if c is None: g = glass(); O += [g, g]; continue
        O += [solid(f'o{i}', c[0], c[2] * s, kind=c[1]), solid(f'i{i}', tuple(np.minimum(.9, np.array(c[0]) * 1.12 + .02)) if c[1] not in ('win', 'mount') else (.36, .34, .32), c[2] * .6 * s)]
    return O
def bullet(R, L, N):
    u = np.linspace(0, 1, 40) ** 2; prof = [(R * math.sqrt(a * (2 - a)), -a * N) for a in u] + [(R, -L * .80), (R * .965, -L * .803), (R * .965, -L * .812), (R, -L * .815), (R, -L * .97), (R * .93, -L), (0, -L)]; cu, t, b = mat('cu', (.72, .33, .14), .2, 1.); n = noise(t, 9. / L, 8., vec='Position'); t.links.new(ramp(t, n, [(.3, (.16,) * 3), (.75, (.34,) * 3)]), b.inputs['Roughness']); o = lathe('bullet', prof, cu, 96); o.rotation_euler = (0, math.pi / 2, 0); [setattr(p, 'use_smooth', True) for p in o.data.polygons]; o.data.set_sharp_from_angle(angle=.5); return o
def fly(o, p, v):
    for k in (2, 0, 1): o.location = p + v * (k - 1); o.keyframe_insert('location', frame=k)
    for a in o.animation_data.action.layers[0].strips[0].channelbags[0].fcurves: [setattr(b, 'interpolation', 'LINEAR') for b in a.keyframe_points]
class Piece:
    def __init__(S, d, sc=1., dust=(.36, .10, .055), vx=1.):
        S.d = d; z = np.load(d + '/geo.npz'); S.V, S.X, S.part, S.Fb = z['V'], z['X'], z['part'], z['Fb']; S.R, S.L, S.N = z['bullet']; S.air = z['air']; S.dt = float(z['dt']); S.M = palette(sc); S.o = S.vo = None; S.vx = vx; m = len(S.X); S.n = int((S.Fb.max() + 1))
        S.bul = bullet(S.R, S.L, S.N)
        v = bpy.data.materials.new('dust'); v.use_nodes = True; t = v.node_tree; t.nodes.clear(); o = nd(t, 'ShaderNodeOutputMaterial'); p = nd(t, 'ShaderNodeVolumePrincipled'); a = nd(t, 'ShaderNodeAttribute', attribute_name='density'); k = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); k.inputs[1].default_value = 3 / (2 * 2600 * 20e-6) * 2 * vx; t.links.new(a.outputs['Fac'], k.inputs[0]); t.links.new(k.outputs[0], p.inputs['Density']); p.inputs['Density Attribute'].default_value = ''; p.inputs['Color'].default_value = (*np.clip(np.array(dust) ** .35, 0, .95), 1); p.inputs['Anisotropy'].default_value = .35; t.links.new(p.outputs[0], o.inputs['Volume']); S.dm = v      # 20 micron powder
        C = S.X[:, None, None] + S.V[:, FACE]; S.rest = C; e1 = C[:, :, 1] - C[:, :, 0]; e2 = C[:, :, 3] - C[:, :, 0]; nn = np.abs(np.cross(e1, e2)); ax = nn.argmax(-1); iu = np.where(ax == 0, 1, 0); iv = np.where(ax == 2, 1, 2); ii = np.arange(4)[None, None]; S.uv = np.stack([np.take_along_axis(C, iu[..., None, None].repeat(4, 2), 3)[..., 0], np.take_along_axis(C, iv[..., None, None].repeat(4, 2), 3)[..., 0], (np.abs(np.cross(e1, e2)[..., 2]) / (np.linalg.norm(nn, axis=-1) + 1e-12))[..., None].repeat(4, 2)], -1).astype('f4')
    def slope(S, f): X = S.X; e = 40.; C = S.rest; g = lambda dx, dy: f(np.stack([C[..., 1] + dy, C[..., 0] + dx], -1)); gx, gy = (g(e, 0) - g(-e, 0)) / 80, (g(0, e) - g(0, -e)) / 80; w = 1 / np.sqrt(1 + gx ** 2 + gy ** 2); S.uv[..., 2] = np.where(S.Fb[..., None] < 0, w, 0); S.nrm = np.stack([-gx * w, -gy * w, w], -1); ev = np.linalg.eigvalsh(np.einsum('nij,nik->njk', S.V, S.V)); S.sliver = ev[:, 2] > 9 * ev[:, 0]
    def pose(S, z): q = z['q'].astype('f4') / 32767; q /= np.linalg.norm(q, axis=1, keepdims=True); return z['x'], q
    def frame(S, f, step=1):      # f below 0: nothing has happened yet, the bullet is still on its way
        wait = min(0, f); f = max(0, f); p = lambda k: f'{S.d}/{k:04d}.npz'; z = np.load(p(f)); al = np.unpackbits(z['al']); x, q = S.pose(z); sh = (S.Fb < 0) | (al[np.maximum(S.Fb, 0)] == 0)
        if hasattr(S, 'nrm'): sh &= ~(S.sliver & (np.linalg.norm(z['x'] - S.X, axis=1) > 80))[:, None]      # long splinters left over from cutting steep cliffs are not drawn once loose
        c, k = np.nonzero(sh); V = S.V[c[:, None], FACE[k]]
        def turn(x, q): u = q[c][:, None, :3]; w = q[c][:, None, 3:]; t = 2 * np.cross(u, V); return x[c][:, None] + V + w * t + np.cross(u, t)
        Y = turn(x, q); n = len(c); drop(S.o); me = bpy.data.meshes.new('pieces'); me.vertices.add(4 * n); me.vertices.foreach_set('co', Y.astype('f4').ravel()); me.loops.add(4 * n); me.loops.foreach_set('vertex_index', np.arange(4 * n, dtype='i4')); me.polygons.add(n); me.polygons.foreach_set('loop_start', np.arange(n, dtype='i4') * 4); me.polygons.foreach_set('material_index', (S.part[c] * 2 + (S.Fb[c, k] >= 0)).astype('i4')); [me.materials.append(m) for m in S.M]; me.update(calc_edges=True); S.o = link(bpy.data.objects.new('pieces', me)); attr(S.o, 'rest', S.rest[c, k], 'FLOAT_VECTOR'); attr(S.o, 'uv', S.uv[c, k], 'FLOAT_VECTOR'); vb = np.zeros(3)
        if os.path.exists(p(f + step)): z2 = np.load(p(f + step)); attr(S.o, 'velocity', (turn(*S.pose(z2)) - Y) * 30., 'FLOAT_VECTOR'); vb = z2['pb'] - z['pb']
        if hasattr(S, 'nrm'):      # the unbroken mountain is shaded as the smooth surface it was cut from
            N = np.cross(Y[:, 1] - Y[:, 0], Y[:, 3] - Y[:, 0]); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9; N = np.repeat(N[:, None], 4, 1); m = S.nrm[c, k]; N *= np.sign((N * m).sum(-1, keepdims=True) + 1e-9); ok = (S.Fb[c, k] < 0) & (np.linalg.norm(x[c] - S.X[c], axis=1) < 60); N[ok] = m[ok]; me.polygons.foreach_set('use_smooth', np.ones(n, bool)); me.normals_split_custom_set(N.reshape(-1, 3))
        if wait: S.o.data.attributes.remove(S.o.data.attributes['velocity']) if 'velocity' in S.o.data.attributes else 0; vb = np.array([850. * S.dt, 0, 0])
        fly(S.bul, z['pb'] + vb * wait, vb)
        drop(S.vo); S.vo = None; d = z['d'].astype('f4') * (float(z['dm']) / 65535)
        for ax in range(3):      # soft edge of the air box
            m = d.shape[ax]; e = np.clip((np.minimum(np.arange(m), m - 1 - np.arange(m)) if ax < 2 else m - 1 - np.arange(m)) / (.07 * m), 0, 1); d = d * (e * e * (3 - 2 * e)).reshape([-1 if q == ax else 1 for q in range(3)]).astype('f4')
        if d.max() > 1e-7: g = vdb.FloatGrid(); g.copyFromArray(d, tolerance=float(d.max()) * 2e-5); g.name = 'density'; g.transform = vdb.createLinearTransform(float(S.air[3])); g.transform.postTranslate(tuple(S.air[:3] + S.air[3] / 2)); g.gridClass = vdb.GridClass.FOG_VOLUME; S.k = getattr(S, 'k', 0) + 1; w = f'/tmp/d{os.getpid()}_{os.path.basename(S.d)}_{f}_{S.k}.vdb'; vdb.write(w, grids=[g]); v = bpy.data.volumes.new('d'); v.filepath = w; v.materials.append(S.dm); S.vo = link(bpy.data.objects.new('d', v)); [os.remove(o) for o in [getattr(S, 'old', '')] if o and os.path.exists(o)]; S.old = w
        return z['pb']
class Metal:      # things made by csim.py, painted as in the shredder film, with flying scraps
    def __init__(S, d, name, q=1., step=1):
        import shview; z = np.load(d + '/mesh.npz'); S.T = shview.Thing(d, q, name); S.d = d; S.R, S.L, S.N = z['bullet']; S.T.flo = float(z['floor']); S.T.nc = 0; S.bul = bullet(S.R, S.L, S.N)
    def frame(S, f, step=1): z = np.load(f'{S.d}/{f:04d}.npz'); p = f'{S.d}/{f + 1:04d}.npz'; vb = np.load(p)['pb'] - z['pb'] if os.path.exists(p) else np.zeros(3); S.T.frame(f, .5); fly(S.bul, z['pb'], vb); return z['pb']
def start(pct, spp, bounces=6):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc, co = setup(int(pct), int(spp), bounces=bounces, blur=.5); r = sc.render; r.resolution_x, r.resolution_y = 1920, 1080; co.data.sensor_fit = 'HORIZONTAL'; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 93; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.cycles.volume_bounces = 5; sc.cycles.volume_biased = True; sc.cycles.volume_step_rate = 1.; sc.cycles.volume_max_steps = 1024; return sc, co
def grass(s=1.): m, t, b = mat('grass', (.10, .16, .04), .95, spec=.15); t.links.new(ramp(t, noise(t, .35 / s, 12., .7), [(.3, (.055, .10, .022)), (.55, (.10, .16, .038)), (.8, (.17, .20, .07))]), b.inputs['Base Color']); bump(t, b, noise(t, 14 / s, 8., .8), .9, .06 * s); return m
def flat(name, m, x0, y0, x1, y1, z=0.): return mesh(name, np.array([[x0, y0, z], [x1, y0, z], [x1, y1, z], [x0, y1, z]], float), np.array([[0, 1, 2, 3]]), m)
SETS = {}
def sets(f): SETS[f.__name__] = f; return f
@sets
def brick(): sky(38, 200, .09); flat('g', solid2('slab', (.24, .235, .22), .25), -900, -900, 900, 900); return dict(dust=(.36, .10, .055), sc=.12, haze=60.)
@sets
def bricks(): return brick()
@sets
def housea(far=0):
    sky(32, 215, .09); flat('g', grass(), -400, -400, 900, 400); r = np.random.default_rng(4); path = solid2('path', (.36, .35, .33), 1.); flat('road', solid2('road', (.055, .055, .06), 1.5), -13, -400, -6.5, 400, .012); flat('p', path, -6.5, -1, 0, 1, .014); hedge = solid2('hedge', (.03, .075, .018), .6)
    boxes('fence', [(-5.9, y, .5) for y in np.arange(-13, 13, .22) if abs(y) > 1.2], [(.04, .12, 1.)] * sum(abs(y) > 1.2 for y in np.arange(-13, 13, .22)), mat('white', (.8, .8, .78), .6)[0]); trees([(x + far * (x > 20), y * (1.5 if far else 1), r.uniform(5, 9)) for x, y in ((40, -34), (-30, -38), (30, 24), (58, -48), (54, 15), (60, -25), (55, 30), (13, 19), (75, 4), (90, -40), (95, 38), (-30, 20), (-34, -14), (120, 0), (130, 60), (140, -55))], r)
    return dict(dust=(.44, .36, .29), sc=1., vx=.3)
@sets
def street(): housea(70); return dict(dust=(.44, .36, .29), sc=1., vx=.35)
def ground_city(X, Y, skip=None, far=True, sd=3):      # streets, and plain buildings out to the horizon
    r = np.random.default_rng(sd); flat('g', solid2('asph', (.085, .085, .088), 60.), -40000, -40000, 40000, 40000, -.05); M = [solid(f'b{i}', c, 12., kind='win') for i, c in enumerate(WALLS)]; P = [[], [], [], []]
    for x in np.arange(X[0], X[1], 66.):
        for y in np.arange(Y[0], Y[1], 66.):
            if skip and skip(x, y) or r.random() < .06: continue
            d = math.hypot(x, y); w = r.uniform(30, 50); P[r.integers(4)].append((x + 26, y + 26, w, r.uniform(30, 50), 12 + r.exponential(16) + 60 * math.exp(-(d / 900) ** 2) * r.random()))
    for i in range(4):
        if P[i]: B = np.array(P[i]); o = boxes(f'far{i}', np.stack([B[:, 0], B[:, 1], B[:, 4] / 2], 1), B[:, 2:5], M[i]); boxuv(o)
def boxuv(o):      # flat coordinates for the window pattern on boxes
    me = o.data; me = o.data; n = len(me.polygons); v = np.zeros(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); l = np.zeros(n * 4, 'i4'); me.loops.foreach_get('vertex_index', l); C = v[l].reshape(n, 4, 3); nn = np.abs(np.cross(C[:, 1] - C[:, 0], C[:, 3] - C[:, 0])); ax = nn.argmax(1); u = np.where((ax == 0)[:, None], C[..., 1], C[..., 0]); w = np.where((ax == 2)[:, None], C[..., 1], C[..., 2]); a = me.attributes.new('uv', 'FLOAT_VECTOR', 'CORNER'); a.data.foreach_set('vector', np.stack([u, w, (ax == 2)[:, None].repeat(4, 1)], -1).astype('f4').ravel()); b = me.attributes.new('rest', 'FLOAT_VECTOR', 'POINT'); b.data.foreach_set('vector', v.ravel())
@sets
def towera(): sky(34, 215, .09, turb=1.2); ground_city((-2600, 3400), (-2600, 2600), lambda x, y: abs(y + 26) < 75 and -200 < x < 330); return dict(dust=(.42, .40, .37), vx=.45, sc=2., haze=4600.)
@sets
def towers(): sky(34, 215, .09, turb=1.2); ground_city((-2600, 3400), (-2600, 2600), lambda x, y: abs(y + 26) < 85 and -260 < x < 700); return dict(dust=(.42, .40, .37), vx=.45, sc=2., haze=4600.)
@sets
def city(): sky(30, 215, .09, turb=1.3); ground_city((-5000, 7000), (-5000, 5000), lambda x, y: -290 < x < 1700 and -690 < y < 660); return dict(dust=(.42, .39, .35), vx=.45, sc=2., haze=7000.)
def land(f, g, M, inn=None, name='land'):
    X, Y = np.meshgrid(g, g, indexing='ij'); Z = f(np.stack([Y, X], -1)); Z0 = Z
    if inn: Z = inn(X, Y, Z)
    n = len(g); i = np.arange(n * n).reshape(n, n); o = mesh(name, np.stack([X, Y, Z], -1).reshape(-1, 3), np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4), M, True); gx, gy = np.gradient(Z0, g[1] - g[0]); attr(o, 'rest', np.stack([X, Y, Z], -1), 'FLOAT_VECTOR'); attr(o, 'uv', np.stack([X, Y, 1 / np.sqrt(1 + gx ** 2 + gy ** 2)], -1), 'FLOAT_VECTOR'); return o
@sets
def everesta():
    from bsim import everest, BASE; sky(30, 235, .085, turb=.35); f = everest(); M = solid('snowrock', (.17, .15, .135), 260., kind='mount'); land(f, np.arange(-9000, 9001, 17.), M, lambda X, Y, Z: np.where((np.hypot(X, Y) < 2700) & (Z - BASE > .48 * 2600), Z - 420, np.where((np.hypot(X, Y) < 2950) & (Z - BASE > .34 * 2600), Z - 22, Z))); land(everest(True), np.arange(-42000, 42001, 120.), M, lambda X, Y, Z: np.where((np.abs(X) < 8800) & (np.abs(Y) < 8800), Z - 1500, Z), 'far'); flat('sea', M, -400000, -400000, 400000, 400000, 3800.); return dict(dust=(.62, .60, .58), sc=1., haze=30000., vx=.012, dem=f)
class Giant:      # the next one: 30 km long, sliding in over the Himalaya (seen with the back to what is left of Everest)
    d, r = np.array([.82, .572, 0]), np.array([.572, -.82, 0])
    def __init__(S): S.b = bullet(3900., 30000., 16500.); S.b.rotation_euler = (0, math.pi / 2, math.atan2(-.82, .572))
    def frame(S, f): fly(S.b, np.array([-2500., -8200., 13500.]) + S.d * 21000 + S.r * (-12300 + 62. * (f - 95)), S.r * 62.)
@sets
def giant(): K = everesta(); return K
@sets
def bunker(): sky(36, 205, .09); flat('g', solid2('dirt', (.20, .17, .13), 1.5), -200, -200, 200, 200); return dict(dust=(.42, .40, .37), sc=.35)
@sets
def temple():
    sky(24, 212, .09); flat('g', solid2('dry', (.27, .22, .13), 6.), -3000, -3000, 3000, 3000); st = solid2('step', (.60, .56, .48), 1.5); [boxes('st%d' % i, [(15, 6.25, -.15 - .3 * i + .15)], [(33.2 + 1.2 * i, 15.4 + 1.2 * i, .3 if i else .29)], st) for i in range(1)]; r = np.random.default_rng(2); trees([(x, y, r.uniform(4, 7)) for x, y in r.uniform((-60, 28), (140, 160), (34, 2))], r, .7); return dict(dust=(.60, .56, .50), vx=.3, sc=1., haze=5000.)
@sets
def pyramid2(): return {**pyramid(), 'vx': .35}
@sets
def pyramid(): sky(28, 210, .09, turb=1.4); m, t, b = mat('sand', (.52, .37, .20), .95, spec=.1); n = noise(t, .012, 10., .6); t.links.new(ramp(t, n, [(.3, (.42, .29, .15)), (.7, (.60, .44, .25))]), b.inputs['Base Color']); bump(t, b, noise(t, .09, 10., .7), .6, 2.5); flat('g', m, -30000, -30000, 30000, 30000); return dict(dust=(.60, .48, .34), sc=2., haze=6500.)
def solid2(name, col, s, rough=.9): m, t, b = mat(name, col, rough, spec=.25); c = np.array(col); t.links.new(ramp(t, noise(t, 1.6 / s, 12., .7), [(.3, tuple(c * .65)), (.7, tuple(np.minimum(1, c * 1.3)))]), b.inputs['Base Color']); bump(t, b, noise(t, 28 / s, 12., .75), .7, .012 * s); return m
def haze(D, col=(.50, .60, .74), e=.62):      # far things fade into the air: every surface seen by the camera is mixed with the sky's glow by its distance
    for m in bpy.data.materials:
        if m.name.startswith('dust') or not m.use_nodes: continue
        t = m.node_tree; o = next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL'); src = o.inputs['Surface'].links[0].from_socket; lp = nd(t, 'ShaderNodeLightPath'); q = nd(t, 'ShaderNodeMath', operation='DIVIDE'); q.inputs[1].default_value = -D; t.links.new(lp.outputs['Ray Length'], q.inputs[0]); x = nd(t, 'ShaderNodeMath', operation='EXPONENT'); t.links.new(q.outputs[0], x.inputs[0]); k = nd(t, 'ShaderNodeMath', operation='SUBTRACT'); k.inputs[0].default_value = 1.; t.links.new(x.outputs[0], k.inputs[1]); c = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); t.links.new(k.outputs[0], c.inputs[0]); t.links.new(lp.outputs['Is Camera Ray'], c.inputs[1]); g = nd(t, 'ShaderNodeEmission', i_Strength=e); g.inputs['Color'].default_value = (*col, 1); mi = nd(t, 'ShaderNodeMixShader'); t.links.new(c.outputs[0], mi.inputs[0]); t.links.new(src, mi.inputs[1]); t.links.new(g.outputs[0], mi.inputs[2]); t.links.new(mi.outputs[0], o.inputs['Surface'])
def trees(P, r, dens=1.):      # crowns made of thousands of leaves
    lm, t, bs = mat('leaf', (.05, .12, .02), .55, spec=.3); t.links.new(ramp(t, tone(t), [(0, (.028, .075, .012)), (.6, (.06, .135, .022)), (1, (.13, .19, .04))]), bs.inputs['Base Color']); tr = solid2('trunk', (.10, .065, .04), .5); proto = []
    for q in range(3):
        V, T = [], []
        for k in range(16):
            a = k * 2.4; ra = .30 * math.sqrt(k / 16); c = np.array([math.cos(a) * ra, math.sin(a) * ra, .66 + .24 * (1 - (ra / .3) ** 2) * r.uniform(.2, 1) - .12 * r.random()]); m = int(700 * dens); d = r.normal(0, 1, (m, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); p = c + d * (r.uniform(.5, 1, m) ** .4)[:, None] * r.uniform(.10, .15); u = r.normal(0, 1, (m, 3)); u /= np.linalg.norm(u, axis=1, keepdims=True); w = np.cross(u, d + .3 * r.normal(0, 1, (m, 3))); w /= np.linalg.norm(w, axis=1, keepdims=True); z = r.uniform(.007, .013, m)[:, None] / dens ** .5; V.append(np.stack([p - u * z, p + w * z * .6, p + u * z, p - w * z * .6], 1)); T.append(np.repeat(np.clip(.5 * r.random(m) + .5 * d[:, 2] + .15, 0, 1), 4))
        V = np.concatenate(V).reshape(-1, 3); o = mesh('crown', V, np.arange(len(V)).reshape(-1, 4), lm); attr(o, 'tone', np.concatenate(T)); u = lathe('trunk', [(.03, 0), (.02, .4), (.008, .8)], tr, 10); proto.append((o, u))
    for i, (x, y, h, *z) in enumerate(P):
        for o in proto[i % 3]:
            n = o if i < 3 else o.copy(); i < 3 or link(n); n.location = (x, y, z[0] if z else 0); n.scale = (h,) * 3; n.rotation_euler = (0, 0, i * 1.7)
@sets
def cara(): sky(36, 205, .09); flat('g', solid2('tarmac', (.075, .075, .08), 1.2), -300, -300, 300, 300); boxes('line', [(x, y, .003) for x in np.arange(-60, 60, 5.2) for y in (-1.7, 1.7)], [(3., .12, .004)] * 48, mat('ln', (.75, .75, .72), .7)[0]); trees([(x, 26 + 4 * math.sin(x), 8 + 2 * math.sin(x * 3)) for x in np.arange(-70, 90, 7.)], np.random.default_rng(1), .7); return dict(metal='car')
@sets
def cars(): return cara()
@sets
def jet(): sky(30, 205, .09); flat('g', solid2('apron', (.26, .26, .25), 8.), -4000, -4000, 4000, 4000); boxes('term', [(0, 170, 8), (-190, 190, 6), (210, 180, 7)], [(150, 40, 16), (90, 40, 12), (110, 40, 14)], mat('tm', (.5, .52, .54), .5)[0]); return dict(metal='jet', q=2., haze=3000.)
if __name__ == '__main__':
    d, name, out, fr, pct, spp = sys.argv[1:7]; os.makedirs(out, exist_ok=True); sc, co = start(pct, spp); K = SETS[name](); P = Metal(d, K['metal'], K.get('q', 1.)) if 'metal' in K else Piece(d, K['sc'], K['dust'], K.get('vx', 1.)); K.get("haze") and haze(K['haze']); K.get('dem') and P.slope(K['dem']); v = lambda s: tuple(float(a) for a in s.split('/')); cam = [(v(a), v(b), float(c)) for a, b, c in [s.split(':') for s in sys.argv[7:]]]
    for i, f in enumerate(int(x) for x in fr.split(',')):
        for j, (e, g, fov) in enumerate(cam): t0 = time.time(); P.frame(f) if j == 0 else 0; aim(co, dict(eye=e, tgt=g, fov=fov), 1); sc.frame_set(1); sc.render.filepath = f'{out}/{j}{f:03d}.jpg'; bpy.ops.render.render(write_still=True); print('FRAME', f, round(time.time() - t0, 1), flush=True)
