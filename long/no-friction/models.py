# What each thing looks like. Meshes are built round the same origin as the collision shapes in props.py.
from look import *; from props import K, ring
MATS = {}
def M_(name, col, rough=.5, **k):
    if name not in MATS: MATS[name] = mat(name, col, rough, **k)[0]
    return MATS[name]
def tint(name, cols, rough=.4, coat=0., metal=0.):   # colour picked per object
    if name in MATS: return MATS[name]
    m, t, b = mat(name, rough=rough, coat=coat, metal=metal); oi = nd(t, 'ShaderNodeObjectInfo'); r = nd(t, 'ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; e = r.color_ramp.elements
    while len(e) < len(cols): e.new(.5)
    for i, (x, c) in enumerate(zip(e, cols)): x.position = i / len(cols); x.color = (*c, 1)
    t.links.new(oi.outputs['Random'], r.inputs[0]); t.links.new(r.outputs[0], b.inputs['Base Color']); MATS[name] = m; return m
def wood(name, a, b_, sc=9., rough=.45, planks=None, ax=0):
    if name in MATS: return MATS[name]
    m, t, b = mat(name, rough=rough); tc = nd(t, 'ShaderNodeTexCoord'); mp = nd(t, 'ShaderNodeMapping'); s = [sc, sc, sc]; s[ax] = sc * .07; mp.inputs['Scale'].default_value = s; t.links.new(tc.outputs['Object'], mp.inputs[0]); n = nd(t, 'ShaderNodeTexNoise', i_Scale=2.2, i_Detail=7., i_Roughness=.62, i_Distortion=.6); t.links.new(mp.outputs[0], n.inputs['Vector']); c = ramp(t, n.outputs[0], [(.32, a), (.68, b_)])
    if planks:
        sw = nd(t, 'ShaderNodeMapping'); sw.inputs['Rotation'].default_value = (0, 0, math.pi / 2 if ax else 0); t.links.new(tc.outputs['Object'], sw.inputs[0]); br = nd(t, 'ShaderNodeTexBrick', i_Scale=1., i_Mortar_Size=.0022, i_Brick_Width=1.5, i_Row_Height=planks, i_Mortar_Smooth=.1); br.inputs['Color1'].default_value = (.72, .72, .72, 1); br.inputs['Color2'].default_value = (1.12, 1.12, 1.12, 1); br.inputs['Mortar'].default_value = (.25, .22, .2, 1); t.links.new(sw.outputs[0], br.inputs[0]); mx = nd(t, 'ShaderNodeMix', data_type='RGBA', blend_type='MULTIPLY'); mx.inputs[0].default_value = 1; t.links.new(c, mx.inputs[6]); t.links.new(br.outputs[0], mx.inputs[7]); c = mx.outputs[2]
    t.links.new(c, b.inputs['Base Color']); MATS[name] = m; return m
def bx(name, c, s, m, b=0., seg=3): o = boxes(name, [c], [s], m); bev(o, b, seg) if b else 0; return o
def torus(R_, r, m, loc, rot): bpy.ops.mesh.primitive_torus_add(major_radius=R_, minor_radius=r, major_segments=40, minor_segments=14, location=loc, rotation=rot); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); return o
def ball(r, m, sc=(1, 1, 1), n=32): bpy.ops.mesh.primitive_uv_sphere_add(radius=r, segments=n * 2, ring_count=n); o = bpy.context.object; o.data.materials.append(m); bpy.ops.object.shade_smooth(); o.data.transform(Matrix.Diagonal((*sc, 1))); return o
def orange_m():
    if 'orange' not in MATS: m, t, b = mat('orange', (.86, .27, .02), .38, coat=.2); bump(t, b, noise(t, 260., 2., vec='Position') if False else nd(t, 'ShaderNodeTexNoise', i_Scale=90.).outputs[0], .25, .002); MATS['orange'] = m
    return MATS['orange']
def melon_m():
    if 'melon' in MATS: return MATS['melon']
    m, t, b = mat('melon', rough=.28, coat=.3); tc = nd(t, 'ShaderNodeTexCoord'); w = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(tc.outputs['Object'], w.inputs[0]); at = nd(t, 'ShaderNodeMath', operation='ARCTAN2'); t.links.new(w.outputs[0], at.inputs[0]); t.links.new(w.outputs[2], at.inputs[1]); n = nd(t, 'ShaderNodeTexNoise', i_Scale=14., i_Detail=4.); t.links.new(tc.outputs['Object'], n.inputs['Vector']); mu = nd(t, 'ShaderNodeMath', operation='MULTIPLY_ADD'); t.links.new(at.outputs[0], mu.inputs[0]); mu.inputs[1].default_value = 10; ad = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); t.links.new(n.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = 4.; t.links.new(ad.outputs[0], mu.inputs[2]); si = nd(t, 'ShaderNodeMath', operation='SINE'); t.links.new(mu.outputs[0], si.inputs[0]); t.links.new(ramp(t, si.outputs[0], [(.0, (.10, .30, .06)), (.45, (.012, .055, .015))]), b.inputs['Base Color']); MATS['melon'] = m; return m
CARS = [(.55, .03, .02), (.02, .10, .34), (.62, .62, .60), (.03, .03, .035), (.70, .36, .02), (.05, .25, .20), (.30, .31, .33), (.78, .74, .62)]
def model(kind, tag=''):
    o = []; A = lambda *x: o.append(bx(*x)); g = M_('dkglass', (.012, .018, .025), .06, spec=1.); rub = M_('rubber', (.018, .018, .018), .8); chrome = M_('chrome', (.6, .6, .6), .25, metal=1.); white = M_('white', (.80, .79, .76), .35)
    if kind == 'car':
        paint = tint('paint', CARS, .28, coat=.8); prof = [(-2.18, .02, .80), (-2.12, .24, .84), (-1.30, .30, .87), (1.15, .30, .87), (2.08, .18, .82), (2.18, -.05, .80), (2.12, -.42, .80), (-2.12, -.42, .80)]; n = len(prof); v = np.array([(x, y, z) for y, z, w in prof for x in (-w, w)]); f = [(2 * a, 2 * a + 1, 2 * ((a + 1) % n) + 1, 2 * ((a + 1) % n)) for a in range(n)]; tr = [(0, 1, 6, 7), (1, 2, 5, 6), (2, 3, 4, 5)]; f += [(2 * a, 2 * b, 2 * c, 2 * d) for a, b, c, d in tr] + [(2 * d + 1, 2 * c + 1, 2 * b + 1, 2 * a + 1) for a, b, c, d in tr]; b0 = mesh('body', v, np.array(f), paint); bev(b0, .07, 3); o.append(b0)
        v = np.array([(x, y, z) for y, z, w in ((-1.95, .28, .80), (-1.25, .70, .64), (.10, .70, .64), (1.05, .28, .78)) for x in (-w, w)]); cb = mesh('cab', v, np.array([(0, 1, 3, 2), (4, 5, 7, 6), (0, 2, 4, 6), (1, 7, 5, 3), (2, 3, 5, 4)]), g); bev(cb, .04, 2); o.append(cb); A('roof', (0, -.57, .695), (1.22, 1.36, .05), paint, .02)
        for sx in (-1, 1): A('lampr', (sx * .62, -2.17, .08), (.30, .05, .12), M_('tail', (.6, .01, .01), .3)); A('lampf', (sx * .62, 2.13, .04), (.32, .06, .13), M_('head', (.9, .9, .85), .2))
        for sx in (-1, 1):
            for y in (-1.35, 1.38): w = lathe('wheel', [(0, -.1), (.17, -.1), (.20, -.085), (.29, -.09), (.315, -.05), (.315, .05), (.29, .09), (.20, .085), (.17, .1), (0, .1)], rub, 28); w.data.transform(Matrix.Translation((sx * .78, y, -.405)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); o.append(w); h = lathe('hub', [(0, -.105), (.16, -.105), (.16, .105), (0, .105)], chrome, 20); h.data.transform(Matrix.Translation((sx * .78, y, -.405)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); o.append(h)
    elif kind == 'bus':
        p = M_('busp', (.80, .46, .02), .3, coat=.6); A('low', (0, 0, -.55), (2.5, 11.3, 1.3), p, .08); A('win', (0, 0, .55), (2.42, 11.2, 1.0), g); A('top', (0, 0, 1.22), (2.5, 11.3, .5), p, .10)
        for y in np.linspace(-5.2, 5.2, 9):
            for sx in (-1, 1): A('post', (sx * 1.225, y, .55), (.05, .14, 1.0), p)
        for y in (-3.6, 3.8):
            for sx in (-1, 1): w = lathe('bw', [(0, -.14), (.45, -.14), (.48, -.1), (.48, .1), (.45, .14), (0, .14)], rub, 28); w.data.transform(Matrix.Translation((sx * 1.13, y, -1.12)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); o.append(w)
    elif kind == 'melon': o.append(ball(1., melon_m(), (.115, .15, .115)))
    elif kind == 'orange': o.append(ball(.04, orange_m()))
    elif kind == 'bigorange': o.append(ball(.09, orange_m(), n=20))
    elif kind == 'ball':
        m = tint('toyball', [(.75, .05, .04)], .35, .4); o.append(ball(.11, m)); o.append(torus(.1095, .006, white, (0, 0, 0), (0, 0, 0)))
    elif kind == 'mug':
        m = M_('mugm', (.05, .28, .42), .25, coat=.6); o.append(lathe('mug', [(0, -.046), (.036, -.0475), (.041, -.044), (.0435, .044), (.0425, .0475), (.039, .046), (.037, -.036), (0, -.040)], m, 56)); h = torus(.030, .0058, m, (0, 0, 0), (0, 0, 0)); h.data.transform(Matrix.Translation((.045, 0, 0)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); o.append(h)
    elif kind == 'bowl': o.append(lathe('bowl', [(0, 0), (.065, 0), (.07, .004), (.115, .022), (.148, .052), (.164, .092), (.158, .094), (.142, .056), (.108, .030), (.062, .014), (0, .013)], M_('bowlm', (.78, .77, .72), .25, coat=.5), 72))
    elif kind == 'vase': o.append(lathe('vase', [(0, -.12), (.034, -.12), (.05, -.06), (.048, .0), (.022, .07), (.024, .115), (.018, .115), (.016, .07), (0, .06)], M_('vasem', (.55, .16, .08), .3, coat=.5), 48))
    elif kind == 'clock': A('cb', (0, 0, 0), (.18, .06, .20), M_('clk', (.10, .30, .28), .4), .02); d = lathe('cd', [(0, 0), (.072, 0), (.072, .006), (0, .006)], white, 40); d.data.transform(Matrix.Translation((0, .03, 0)) @ Matrix.Rotation(-math.pi / 2, 4, 'X')); o.append(d); A('h1', (0, .038, .022), (.006, .003, .05), rub); A('h2', (.017, .038, 0), (.036, .003, .007), rub)
    elif kind == 'plant':
        o.append(lathe('pot', [(0, -.13), (.05, -.13), (.07, .01), (.074, .01), (.074, -.005), (.066, 0), (0, 0)], M_('pot', (.60, .27, .15), .8), 40)); g_ = np.random.default_rng(1); V, F = [], []
        for i in range(34):
            a, e, L = g_.uniform(0, 6.28), g_.uniform(.35, 1.4), g_.uniform(.10, .2); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); s = np.array([-math.sin(a), math.cos(a), 0]); k = len(V) * 6; V.append(np.array([[0, 0, 0], d * L * .5 + s * .024, d * L * .5 - s * .024, d * L * .8 + s * .016 - [0, 0, .01], d * L * .8 - s * .016 - [0, 0, .01], d * L * 1.02 - [0, 0, .03]])); F += [(k, k + 1, k + 2, k + 2), (k + 1, k + 3, k + 4, k + 2), (k + 3, k + 5, k + 5, k + 4)]
        F = np.array(F); tri = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); tri = tri[(tri[:, 0] != tri[:, 1]) & (tri[:, 1] != tri[:, 2]) & (tri[:, 0] != tri[:, 2])]; o.append(mesh('leaves', np.concatenate(V), tri, M_('leaf', (.05, .22, .05), .5)))
    elif kind.startswith('book'):
        s = {'bookA': (.04, .17, .24), 'bookB': (.03, .15, .21), 'bookC': (.055, .18, .26)}[kind]; m = tint('books', [(.50, .06, .04), (.04, .16, .30), (.62, .42, .08), (.08, .24, .16), (.32, .12, .26), (.70, .66, .55), (.10, .10, .12)], .55); A('cov', (0, 0, 0), s, m, .003, 2); A('pag', (0, -.003, .003), (s[0] - .008, s[1] - .004, s[2]), white); A('band', (0, s[1] / 2, s[2] * .3), (s[0] + .0006, .002, .012), M_('gold', (.7, .5, .15), .3, metal=1.))
    elif kind == 'sofa':
        m = tint('sofam', [(.10, .24, .28), (.48, .16, .08), (.42, .36, .26)], .9)
        for c, s in (((0, .02, -.14), (1.72, .84, .30)), ((0, -.36, .14), (1.95, .20, .56)), ((-.92, 0, .02), (.18, .9, .46)), ((.92, 0, .02), (.18, .9, .46)), ((-.42, .06, .06), (.80, .72, .16)), ((.42, .06, .06), (.80, .72, .16))): A('so', c, s, m, .055, 4)
    elif kind == 'bin': o.append(lathe('bin', [(0, -.5), (.24, -.5), (.28, .38), (.30, .38), (.30, .44), (.12, .49), (0, .5)], M_('binm', (.05, .20, .12), .45), 40))
    elif kind == 'bed': A('mat', (0, 0, .06), (1.5, 2.0, .24), white, .07, 4); A('base', (0, 0, -.15), (1.5, 2.05, .22), wood('bedw', (.20, .10, .05), (.34, .19, .10))); A('hd', (0, 1.0, .3), (1.5, .08, .8), MATS['bedw'], .03); A('bl', (0, -.3, .09), (1.54, 1.38, .22), M_('blanket', (.12, .20, .42), .95), .07, 4); [A('pil', (x, .72, .21), (.56, .34, .13), white, .06, 4) for x in (-.36, .36)]
    elif kind == 'tub': m = M_('tubm', (.85, .85, .84), .12, coat=1.); [A('tb', c, s, m, .03, 4) for c, s in (((0, 0, -.25), (.7, 1.6, .07)), ((-.36, 0, 0), (.08, 1.66, .5)), ((.36, 0, 0), (.08, 1.66, .5)), ((0, .8, 0), (.78, .08, .5)), ((0, -.8, 0), (.78, .08, .5)))]
    elif kind == 'piano': m = M_('pianom', (.012, .010, .010), .12, coat=1.); A('pb', (0, 0, 0), (1.5, .6, 1.2), m, .02); A('pk', (0, .4, -.14), (1.45, .3, .14), m, .015); A('ky', (0, .43, -.055), (1.32, .16, .03), white); [A('bk', (-.62 + .036 * i, .39, -.03), (.014, .09, .025), m) for i in range(35) if i % 7 not in (2, 6)]
    elif kind == 'fridge': m = M_('fr', (.72, .74, .74), .3, metal=.3); A('f1', (0, 0, -.25), (.7, .7, 1.24), m, .03); A('f2', (0, 0, .63), (.7, .7, .48), m, .03); A('fh', (.27, .37, .05), (.03, .04, .5), chrome); A('fh2', (.27, .37, .58), (.03, .04, .26), chrome)
    return o
class Set:   # every simulated thing in one take, sharing meshes between things of the same kind
    def __init__(s, T, skip=(), men=None, seed=0):
        s.T = T; s.P = []; proto = {}
        for n in T.ix:
            if '|' not in n or n in skip: continue
            k = n.split('|')[1]
            if k not in proto: proto[k] = model(k)
            src = proto[k]; obs = []
            for p in src:
                if n.split('|')[1] + '_used' in proto: q = p.copy(); q.data = p.data; link(q)
                else: q = p
                obs.append(q)
            proto[k + '_used'] = 1; s.P.append((T.ix[n], obs)); 
        s.men = men or []; s.ix = [i for i, _ in s.P]
        for _, obs in s.P: [setattr(o, 'rotation_mode', 'QUATERNION') for o in obs]
    def put(s, t, sp):   # pose at film time; sp = simulated seconds per film frame (for exact motion blur)
        for m in s.men: a, b = m.verts(s.T, t), m.verts(s.T, min(t + .004, (s.T.n - 1.01) / s.T.fps)); setco(m.o, a); attr(m.o, 'velocity', (b - a) / .004 * sp * 12, 'FLOAT_VECTOR')
    def key(s, t, fr):
        if not s.P: return
        X, Q = s.T.at(t, s.ix)
        for (i, obs), x, q in zip(s.P, X, Q):
            for o in obs: o.location = x; o.rotation_quaternion = q; o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr)
