# Sets for "jump any height". Coordinates match the collision shapes in sims1.py / sims2.py.
import sys; sys.path[:0] = ['/home/user/what-if-shorts/long/any-height', '/home/user/what-if-shorts/long/no-friction']
from sets import *; from sets import _ico
def ground(name, a, b_, sc, size, rough=.95, z=0., b2=None): m, t, b = mat(name, rough=rough); t.links.new(ramp(t, noise(t, sc * .25, 3., .5), [(.3, a), (.7, b_)]), b.inputs['Base Color']); return boxes(name, [(0, 0, z - .5)], [(*size, 1)], m)   # big plain grounds: no fine bumps, they shimmer from far away
SKINS = [(.62, .36, .22), (.30, .16, .09), (.74, .50, .36), (.44, .25, .15)]; LIME = (.42, .66, .03); YEL = (.86, .42, .02)
def link_(t, a, b): t.links.new(a, b)
def mth(t, op, a, b=None, c=None):
    q = nd(t, 'ShaderNodeMath', operation=op)
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): q.inputs[i].default_value = x
        else: t.links.new(x, q.inputs[i])
    return q.outputs[0]
def mixc(t, f, a, b_, op='MIX'):
    q = nd(t, 'ShaderNodeMix', data_type='RGBA', blend_type=op)
    for i, x in ((0, f), (6, a), (7, b_)):
        if isinstance(x, tuple): q.inputs[i].default_value = (*x, 1)
        elif isinstance(x, (int, float)): q.inputs[i].default_value = x
        else: t.links.new(x, q.inputs[i])
    return q.outputs[2]
def facade(name, wall, glass=(.05, .10, .14), du=3., dz=4., wu=.72, wz=.62, rough=.06, tintv=.5):   # a wall of windows, worked out from position, so any box becomes a building
    if name in MATS: return MATS[name]
    m, t, b = mat(name, rough=.8); g = nd(t, 'ShaderNodeNewGeometry'); p = nd(t, 'ShaderNodeSeparateXYZ'); n = nd(t, 'ShaderNodeSeparateXYZ'); link_(t, g.outputs['Position'], p.inputs[0]); link_(t, g.outputs['Normal'], n.inputs[0]); side = mth(t, 'GREATER_THAN', mth(t, 'ABSOLUTE', n.outputs[0]), .5); u = mth(t, 'ADD', mth(t, 'MULTIPLY', p.outputs[1], side), mth(t, 'MULTIPLY', p.outputs[0], mth(t, 'SUBTRACT', 1., side))); U = mth(t, 'DIVIDE', u, du); Z = mth(t, 'DIVIDE', p.outputs[2], dz)
    fu = mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', mth(t, 'FRACT', U), .5)); fz = mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', mth(t, 'FRACT', Z), .5)); win = mth(t, 'MULTIPLY', mth(t, 'LESS_THAN', fu, wu / 2), mth(t, 'LESS_THAN', fz, wz / 2)); win = mth(t, 'MULTIPLY', win, mth(t, 'LESS_THAN', mth(t, 'ABSOLUTE', n.outputs[2]), .5))
    cb = nd(t, 'ShaderNodeCombineXYZ'); link_(t, mth(t, 'FLOOR', U), cb.inputs[0]); link_(t, mth(t, 'FLOOR', Z), cb.inputs[1]); link_(t, side, cb.inputs[2]); wn = nd(t, 'ShaderNodeTexWhiteNoise'); link_(t, cb.outputs[0], wn.inputs[0]); gl = mixc(t, wn.outputs['Value'], tuple(c * (1 - tintv) for c in glass), tuple(min(1, c * (1 + tintv)) for c in glass)); L = t.links.new
    L(mixc(t, win, wall, gl), b.inputs['Base Color']); L(mth(t, 'ADD', mth(t, 'MULTIPLY', win, rough - .8), .8), b.inputs['Roughness']); L(mth(t, 'ADD', mth(t, 'MULTIPLY', win, .5), .5), b.inputs['Specular IOR Level']); MATS[name] = m; return m
def gmat():   # Gary: crash-test yellow with black joints
    m, t, b = mat('gary', rough=.45, coat=.3); rs = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); x = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(rs.outputs['Vector'], x.inputs[0]); z = x.outputs[2]; bands = None
    for c, h in ((.51, .035), (.10, .02), (.955, .022), (1.475, .022), (1.13, .03), (.89, .016)): k = mth(t, 'LESS_THAN', mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', z, c)), h); k = mth(t, 'MULTIPLY', k, mth(t, 'GREATER_THAN', nd(t, 'ShaderNodeAttribute', attribute_name='arm').outputs['Fac'], .5)) if c in (1.13, .89) else mth(t, 'MULTIPLY', k, mth(t, 'LESS_THAN', nd(t, 'ShaderNodeAttribute', attribute_name='arm').outputs['Fac'], .5)); bands = k if bands is None else mth(t, 'MAXIMUM', bands, k)
    t.links.new(mixc(t, bands, YEL, (.02, .02, .022)), b.inputs['Base Color']); return m
def targets():   # the round black-and-yellow (here white) markers
    out = []; blk, wh = M_('tblk', (.015, .015, .017), .5), M_('twh', (.85, .85, .82), .5)
    def disc(body, c, nrm, r):
        o = []
        for q in range(4):
            a = np.linspace(q * math.pi / 2, (q + 1) * math.pi / 2, 9); n = Vector(nrm).normalized(); R_ = np.array(n.to_track_quat('Z', 'Y').to_matrix()); v = np.concatenate([[[0, 0, 0]], np.stack([r * np.cos(a), r * np.sin(a), 0 * a], 1)]) @ R_.T + np.array(c); o.append(mesh('tg', v, np.array([(0, i, i + 1) for i in range(1, 9)]), blk if q % 2 else wh))
        out.append((body, o))
    disc('head', (.1075, .01, .165), (1, 0, 0), .055); disc('head', (-.1075, .01, .165), (-1, 0, 0), .055); disc('chest', (0, .1385, .13), (0, 1, .0), .062); disc('chest', (0, -.1385, .13), (0, -1, 0), .062); disc('legL', (-.08, 0, -.18), (-1, 0, 0), .045); disc('legR', (.08, 0, -.18), (1, 0, 0), .045); return out
def helmet(col=(.82, .82, .78)):
    a = np.linspace(0, math.pi / 2, 9); o = lathe('helm', [(.122 * math.cos(x), .175 + .118 * math.sin(x)) for x in a] , M_('helm', col, .3, coat=.6), 40); b_ = lathe('brim', [(.120, .172), (.142, .166), (.142, .160), (.112, .160)], MATS['helm'], 40); return [('head', [o, b_])]
def who(k, pre):
    if k == 'gary': return Man(pre, gmat()), targets()
    if k == 'leo': return Man(pre, pmat('leo', LIME, (.05, .055, .07), SKINS[3])), helmet()
    if k == 'aikins': return Man(pre, pmat('aik', (.12, .30, .10), (.10, .22, .09), SKINS[2], (.03, .03, .03))), helmet((.10, .30, .12))
    if k == 'jet': return Man(pre, pmat('jet', (.62, .62, .64), (.05, .05, .06), SKINS[1])), helmet((.7, .08, .04))
    return Man(pre, pmat('hero', RED, NAVY)), []
def solid(o): me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); q = link(bpy.data.objects.new(o.name + 'm', me)); q.matrix_basis = o.matrix_basis.copy(); bpy.data.objects.remove(o); return q   # flat lettering -> mesh, so it can be turned with the thing it is printed on
class Cast:   # people (skins) and rigid things from one or more takes
    def __init__(s, items, T0=None):   # items: (take, prefix, kind, offset)
        s.M = []; s.O = []
        for T, pre, k, off in items:
            m, ex = who(k, pre); s.M.append((m, T, np.array(off, float)))
            for body, obs in ex:
                for o in obs: o.rotation_mode = 'QUATERNION'
                s.O.append((T, T.ix[pre + body], obs, np.array(off, float)))
    def rigid(s, T, body, obs, off=(0, 0, 0)): bpy.context.view_layer.update(); obs = [solid(o) if o.type == 'FONT' else o for o in obs]; [(o.data.transform(o.matrix_basis.copy()), setattr(o, 'matrix_basis', Matrix.Identity(4))) for o in obs]; [setattr(o, 'rotation_mode', 'QUATERNION') for o in obs]; s.O.append((T, T.ix[body], obs, np.array(off, float)))
    def key(s, t, fr):
        for T, i, obs, off in s.O:
            x, q = T.at(t, [i])
            for o in obs: o.location = x[0] + off; o.rotation_quaternion = q[0]; o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr)
    def put(s, t, sp):
        for m, T, off in s.M: a, b = m.verts(T, t), m.verts(T, min(t + .004, (T.n - 1.01) / T.fps)); setco(m.o, a + off); attr(m.o, 'velocity', (b - a) / .004 * sp * 12, 'FLOAT_VECTOR')
ASPH = lambda: ground('asph', (.085, .085, .09), (.15, .15, .155), .9, (900, 900), .85) if 'asph' not in bpy.data.objects else None
PAL = [(.62, .28, .18), (.72, .60, .36), (.34, .46, .48), (.66, .64, .58), (.48, .30, .34), (.40, .50, .34), (.74, .44, .26), (.30, .36, .46)]
def houses(x, y0, y1, face, g, hs=(7, 11), dep=8., skip=()):   # a terrace of houses along y, fronts at x facing `face`
    WC, WS, TC, TS = [], [], [], []; gl = M_('dkglass', (.012, .018, .025), .06, spec=1.); tr = M_('trim', (.80, .78, .72), .5); y = y0
    while y < y1:
        wd = g.uniform(7, 10); h = g.uniform(*hs)
        if any(a - wd < y < b for a, b in skip): y += 1.; continue
        i = g.integers(8); bx('ho', (x - face * dep / 2, y + wd / 2, h / 2), (dep, wd - .1, h), M_(f'pw{i}', PAL[i], .9)); TC.append((x, y + wd / 2, h)); TS.append((.6, wd, .4)); k = 3 if wd > 8.4 else 2
        for r in range(int((h - 1) // 2.9)):
            for j in range(k):
                yy, zz = y + wd * (j + .5) / k, 1.75 + 2.9 * r
                if r == 0 and j == 0: bx('dr', (x + face * .03, yy, 1.1), (.12, 1.05, 2.2), M_(f'dr{i%3}', ((.50, .05, .03), (.03, .14, .26), (.05, .20, .12))[i % 3], .4, coat=.4)); continue
                WC.append((x, yy, zz)); WS.append((.1, 1.1, 1.5)); TC += [(x, yy, zz - .82), (x, yy, zz + .82)]; TS += [(.26, 1.4, .12), (.2, 1.3, .12)]
        y += wd
    boxes('wins', WC, WS, gl); boxes('trims', TC, TS, tr)
def car(x, y, rz, z=.72): [(setattr(o, 'location', (x, y, z)), setattr(o, 'rotation_euler', (0, 0, math.radians(rz)))) for o in model('car')]
def street(g, skipR=(), skipL=(), cars=True, wx=6.4):
    ASPH(); w = M_('paint_w', (.72, .71, .66), .7); wk = M_('walk', (.44, .42, .39), .9); [bx('wk', (sx * (wx + 1.9), 0, .06), (3.8, 220, .14), wk, .02) for sx in (-1, 1)]; [bx('ds', (0, y, .003), (.13, 2.2, .006), w) for y in np.arange(-100, 100, 5.)]; houses(wx + 3.8, -100, 100, -1, g, skip=skipR); houses(-wx - 3.8, -100, 100, 1, g, skip=skipL)
    for y in np.arange(-96, 100, 13.):
        for sx in (-1, 1):
            if not any(a - 3 < y < b + 3 for a, b in (skipR if sx > 0 else skipL)): tree((sx * (wx + 3), y, .1), g.uniform(4.5, 6.5), g)
    if cars: [car(sx * 5.3, y, 0 if sx > 0 else 180) for sx, y in ((1, 14), (-1, 22), (1, 27), (-1, -17), (1, -22), (-1, 34), (1, 41), (-1, -30))]
def far(g, r0=60, r1=300, n=90, hs=(12, 60), lo=0., name='far', clear=None):   # city blocks round about
    P_ = [facade('fa0', (.55, .48, .40), dz=3.6), facade('fa1', (.62, .60, .56), (.07, .11, .14), 2.6, 3.8, .6, .55), facade('fa2', (.16, .22, .26), (.10, .20, .26), 1.8, 4., .9, .86), facade('fa3', (.50, .26, .18), dz=3.4, du=2.6, wu=.5), facade('fa4', (.35, .38, .42), (.06, .10, .15), 3.4, 3.8, .82, .5)]; C = [[] for _ in P_]; S_ = [[] for _ in P_]
    for _ in range(n):
        a = g.uniform(0, 6.283); r = math.sqrt(g.uniform(r0 ** 2, r1 ** 2)); x, y = round(r * math.cos(a) / 34) * 34, round(r * math.sin(a) / 34) * 34
        if math.hypot(x, y) < r0 or (clear and clear(x, y)): continue
        h = g.uniform(*hs) * (1.4 if g.random() < .15 else 1); i = g.integers(5); C[i].append((x + g.uniform(-2, 2), y + g.uniform(-2, 2), h / 2 + lo)); S_[i].append((g.uniform(16, 26), g.uniform(16, 26), h))
    [boxes(name, c, s_, m) for c, s_, m in zip(C, S_, P_) if c]
def cityground(z=0., w=5.):   # streets on the 34 m grid the buildings stand on, a few parks, fields beyond the city
    m, t, b = mat('cityg', rough=.92); p = nd(t, 'ShaderNodeSeparateXYZ'); link_(t, nd(t, 'ShaderNodeNewGeometry').outputs['Position'], p.inputs[0]); C = []; road = None; dash = None
    for i, j in ((0, 1), (1, 0)):
        d = mth(t, 'MULTIPLY', mth(t, 'ABSOLUTE', mth(t, 'SUBTRACT', mth(t, 'FRACT', mth(t, 'DIVIDE', p.outputs[i], 34.)), .5)), 34.); r = mth(t, 'LESS_THAN', d, w); q = mth(t, 'MULTIPLY', mth(t, 'LESS_THAN', d, .13), mth(t, 'LESS_THAN', mth(t, 'FRACT', mth(t, 'DIVIDE', p.outputs[j], 5.)), .45)); road = r if road is None else mth(t, 'MAXIMUM', road, r); dash = q if dash is None else mth(t, 'MAXIMUM', dash, q); C.append(mth(t, 'ROUND', mth(t, 'DIVIDE', p.outputs[i], 34.)))
    cb = nd(t, 'ShaderNodeCombineXYZ'); link_(t, C[0], cb.inputs[0]); link_(t, C[1], cb.inputs[1]); wn = nd(t, 'ShaderNodeTexWhiteNoise'); link_(t, cb.outputs[0], wn.inputs[0]); park = mth(t, 'GREATER_THAN', wn.outputs['Value'], .80); blk = mixc(t, park, mixc(t, wn.outputs['Value'], (.36, .33, .29), (.50, .46, .40)), (.10, .20, .045)); c = mixc(t, dash, mixc(t, road, blk, (.075, .078, .085)), (.70, .69, .64)); R_ = mth(t, 'SQRT', mth(t, 'ADD', mth(t, 'MULTIPLY', p.outputs[0], p.outputs[0]), mth(t, 'MULTIPLY', p.outputs[1], p.outputs[1]))); out = mth(t, 'GREATER_THAN', R_, 935.); fl = ramp(t, noise(t, .004, 3.), [(.35, (.10, .19, .05)), (.5, (.20, .24, .08)), (.65, (.12, .22, .06))]); t.links.new(mixc(t, out, c, fl), b.inputs['Base Color']); return boxes('cityg', [(0, 0, z - .5)], [(5600, 5600, 1)], m)
def hills(): v, f = _ico(); hm = M_('hills', (.09, .15, .12), 1.); [mesh('hill', v * [380, 380, 110 + 60 * math.sin(a * 5)] + [2300 * math.cos(a), 2300 * math.sin(a), -20], f, hm, True) for a in np.arange(0, 6.28, .19)]
class Base:
    T = None; cast = None; hero = 'm_pelvis'
    def key(s, t, fr):
        if s.cast: s.cast.key(t, fr)
        s.key2(t, fr)
    def put(s, t, sp):
        if s.cast: s.cast.put(t, sp)
        s.put2(t, sp)
    def key2(s, t, fr): pass
    def put2(s, t, sp): pass
class Kitchen(Base):
    def __init__(s, take):
        s.T = T = Take(take); s.cast = Cast([(T, 'm_', 'hero', (0, 0, 0))]); w = M_('kwall', (.62, .52, .34), .9); cab = M_('cab', (.10, .26, .27), .45, coat=.2); wd = wood('kw', (.30, .17, .08), (.50, .31, .16), 9.); wh = M_('trim', (.80, .78, .72), .5)
        bx('fl', (0, -2, -.05), (6, 6.4, .1), wood('floor', (.30, .17, .09), (.52, .33, .19), 5., .28, planks=.13)); bx('ce', (0, -2, 2.70), (6, 6.4, .16), M_('ceil', (.78, .77, .74), .95)); bx('wb', (0, 1.15, 1.35), (6, .1, 2.7), w); bx('wl', (-2.95, -2, 1.35), (.1, 6.4, 2.7), w); bx('sh', (.55, .62 + .32, 1.95), (1.5, .32 + .0, .03), wd, .005) if 0 else bx('sh', (.55, .62, 1.95), (1.5, .32, .03), wd, .004); [bx('br', (x, .93, 1.90), (.03, .34, .08), wd) for x in (-.05, 1.15)]
        bx('ct', (.2, .80, .92), (3.8, .64, .04), wd, .006); [bx('cb', (x, .84, .45), (.74, .56, .88), cab, .008) for x in (-1.3, -.55, .2, .95, 1.7)]; [bx('hd', (x + .25, .545, .62), (.02, .02, .2), M_('brass', (.7, .48, .15), .25, metal=1.)) for x in (-1.3, -.55, .2, .95, 1.7)]; [(setattr(o, 'location', (-2.35, .72, .885)), setattr(o, 'rotation_euler', (0, 0, math.pi))) for o in model('fridge')]; c = [o for o in model('mug')]; [setattr(o, 'location', (.75, .60, 2.015)) for o in c]; [setattr(o, 'location', (1.0, .62, 2.09)) for o in model('vase')]; [setattr(o, 'location', (1.05, .72, .945)) for o in model('bowl')]; [setattr(o, 'location', (-.5, .82, 1.07)) for o in model('plant')]
        cer = M_('cer', (.80, .10, .03), .5); k = [bx('c1', (0, 0, 0), (.19, .07, .29), cer, .003), bx('c2', (0, -.0355, .05), (.15, .002, .09), M_('cy', (.90, .66, .08), .5)), bx('c3', (0, -.0355, -.07), (.11, .002, .07), wh)]; txt = text3('CRUNCH', .036, (0, -.0375, .05), (math.pi / 2, 0, 0), M_('ink', (.03, .035, .05), .6), .0004); k.append(txt); s.cast.rigid(T, 'cereal|cereal', k); bx('win', (-1.35, 1.09, 1.72), (1.05, .04, .95), wh, .01); bx('wg', (-1.35, 1.065, 1.72), (.92, .02, .82), M_('wglow', (.55, .78, .95), .4, emit=.9)); [bx('wm', (-1.35, 1.05, 1.72), z, wh) for z in ((.04, .02, .84), (.94, .02, .04))]
        sky(34, 205, .11); l = bpy.data.lights.new('fill', 'AREA'); l.energy = 60; l.size = 2.4; o = link(bpy.data.objects.new('fill', l)); o.location = (1.6, -3.6, 2.3); o.rotation_euler = (math.radians(58), 0, math.radians(20))
class Yard(Base):   # patio with a garden fence: the 1, 2 and 3 metre jumps
    def __init__(s, take):
        g = np.random.default_rng(2); s.two = take == 'two'
        if s.two: A, B = Take('j_t3s'), Take('j_t3b'); s.T = B; s.cast = Cast([(A, 'm_', 'hero', (-1.35, 0, 0)), (B, 'm_', 'hero', (1.35, 0, 0))])
        elif take == 'j_g8':
            s.T = T = Take(take); s.cast = Cast([(T, 'g_', 'gary', (0, 0, 0))]); s.hero = 'g_pelvis'; o = M_('crane', (.85, .50, .03), .4, coat=.4); [bx('cr', p, q, o) for p, q in (((-2.6, 2.6, 5.4), (.3, .3, 10.8)), ((-1.2, 1.2, 10.7), (.2, .2, .2)))]; a = bx('arm', (0, 0, 0), (4.4, .22, .22), o); a.location = (-1.2, 1.2, 10.7); a.rotation_euler = (0, 0, -math.pi / 4); s.sl = bx('sl', (0, 0, 9.9), (.04, .04, 1.7), M_('hk', (.10, .10, .11), .5))
        elif take == 'j_talk': s.T = T = Take(take); s.cast = Cast([(T, 'm_', 'hero', (0, 0, 0)), (T, 'l_', 'leo', (0, 0, 0))])
        else: s.T = T = Take(take); s.cast = Cast([(T, 'm_', 'hero', (0, 0, 0))])
        grass(); con = mat('conc', rough=.85); t, b = con[1:]; t.links.new(ramp(t, noise(t, 1.5, 9.), [(.3, (.34, .33, .31)), (.7, (.48, .47, .44))]), b.inputs['Base Color']); bx('pt', (0, 0, -.25), (9, 7, .5), con[0], .01); jn = M_('jn', (.16, .16, .15), .9); [bx('j', (x, 0, .001), (.02, 7, .002), jn) for x in (-3, 0, 3)]; fw = wood('fence', (.34, .20, .11), (.52, .34, .20), 6., ax=2); C, S_ = [], []
        for x in np.arange(-14, 14, .24): C.append((x, 6.2, .9)); S_.append((.21, .03, 1.8))
        boxes('fc', C, S_, fw); bx('r1', (0, 6.24, .5), (28, .05, .1), fw); bx('r2', (0, 6.24, 1.4), (28, .05, .1), fw); [tree((x, y, 0), h, g) for x, y, h in ((-6, 9, 6.5), (3.5, 9.5, 7.5), (8.5, 8.6, 6), (-11, 11, 8), (13, 12, 8))]; bx('hs', (-1, 20, 4), (9, 7, 8), M_('hsm', PAL[1], .9)); mesh('rf', np.array([(-5.8, 16, 8), (3.8, 16, 8), (3.8, 24, 8), (-5.8, 24, 8), (-5.8, 20, 11.5), (3.8, 20, 11.5)]), np.array([(0, 1, 5, 4), (2, 3, 4, 5)]), M_('roof', (.28, .10, .06), .9)); [bx('w', (x, 16.45, 5.6), (1.1, .1, 1.3), M_('dkglass', (.012, .018, .025), .06, spec=1.)) for x in (-3.6, -1, 1.6)]
        pm = M_('meas', (.80, .78, .72), .5); bx('ms', (-3.6, 1.6, 2.1), (.14, .06, 4.2), pm); [bx('mk', (-3.6, 1.56, z), (.14 if z % 1 else .30, .03, .02 if z % 1 else .04), M_('mred', (.75, .06, .03), .5)) for z in np.arange(.5, 4.2, .5)]; [text3(f'{n} m', .20, (-3.22, 1.56, n), (math.pi / 2, 0, 0), M_('ink2', (.75, .06, .03), .6)) for n in (1, 2, 3, 4)]; v, f = _ico(); hm = M_('hills', (.08, .13, .09), 1.); [mesh('hill', v * [90, 90, g.uniform(16, 32)] + [320 * math.cos(a), 320 * math.sin(a), 0], f, hm, True) for a in np.arange(0, 6.28, .5)]; sky(42, 205, .11)
    def key2(s, t, fr):
        if hasattr(s, 'sl'): s.sl.hide_render = t > 1.2
class Town(Base):
    def __init__(s, take):
        s.T = T = Take(take); s.cast = Cast([(T, 'm_', 'hero', (0, 0, 0))]); g = np.random.default_rng(8); k = take[2:]
        if k in ('roof',):
            street(g, skipR=((-5.2, 5.2),)); m = M_('own', (.70, .66, .55), .9); bx('hm', (13.8, 0, 2.5), (7.2, 9, 5.0), m); [bx('par', c, z, M_('trim', None)) for c, z in (((13.8, 0, 4.86), (7.36, 9.16, .16)),)]; [bx('w', (10.18, y, zz), (.08, 1.3, 1.4), M_('dkglass', None)) for y, zz in ((-2.8, 1.8), (2.8, 1.8), (-2.8, 3.9), (0, 3.9), (2.8, 3.9))]; bx('d', (10.17, 0, 1.23), (.1, 1.1, 2.2), M_('dr0', (.50, .05, .03), .4, coat=.4)); [setattr(o, 'location', (10.0, .9, .3)) for o in model('plant')]; bx('ac', (15.6, 2.6, 5.4), (1.2, 1., .8), M_('ac', (.55, .56, .56), .5), .03); lathe('vent', [(0, 5), (.14, 5), (.14, 5.7), (.2, 5.72), (.2, 5.8), (0, 5.85)], MATS['ac'], 20, (14.6, -2.8, 0)); sky(40, 250, .11)
        elif k in ('bus', 'over'):
            street(g, cars=False); [car(5.3, y, 0) for y in (-12, 13, 20, -21)]; [setattr(o, 'location', (-3.4 if k == 'bus' else -1.2, 0, 1.45)) for o in model('bus')]; sky(44, 150 if k == 'over' else 60, .11)
            if k == 'over': s.crowd = folk(g, [(x, y) for x in (6.9, 7.5, 8.2, -7., -7.8) for y in np.arange(-7, 7.5, .95)], look=(-1.2, 0))
        elif k == 'sign':
            street_sq(g); po = M_('pole', (.10, .12, .13), .5, metal=.5); [bx('p', (x, 3.8, 4.5), (.3, .3, 9.0), po) for x in (-3.4, 0, 3.4)]; bx('cw', (0, 3.4, 8.95), (9, 1.8, .1), po); bd = M_('bd', (.92, .60, .05), .6); bx('bd', (0, 3.95, 11.2), (9, .2, 3.6), bd, .02); text3('JUMP START', 1.05, (0, 3.83, 11.7), (math.pi / 2, 0, 0), M_('ink', (.03, .035, .05), .6)); text3('COFFEE', .95, (0, 3.83, 10.55), (math.pi / 2, 0, 0), M_('mred', (.75, .06, .03), .5)); sky(40, 205, .11)
        elif k == 'church':
            street_sq(g); st = M_('stn', (.56, .50, .42), .9); bx('tw', (0, 4.2, 13), (2.6, 2.6, 26.), st); bx('cap', (0, 4.2, 25.75), (2.9, 2.9, .3), M_('trim', None)); bx('nv', (0, 13, 5), (8, 15, 10), st); mesh('rf', np.array([(-4.6, 5.4, 10), (4.6, 5.4, 10), (4.6, 20.8, 10), (-4.6, 20.8, 10), (0, 5.4, 15.5), (0, 20.8, 15.5)]), np.array([(0, 3, 5, 4), (1, 4, 5, 2), (0, 4, 1, 1)])[:2], M_('slate', (.12, .14, .17), .7)); [bx('lv', (x, y, z), sz, M_('dkglass', None)) for z in (8, 14, 21) for x, y, sz in ((0, 2.88, (.7, .1, 2.2)), (1.32, 4.2, (.1, .7, 2.2)), (-1.32, 4.2, (.1, .7, 2.2)))]; bx('door', (0, 2.86, 1.4), (1.3, .12, 2.8), M_('dr1', (.03, .14, .26), .4)); ck = lathe('clk', [(0, 0), (.8, 0), (.8, .05), (0, .05)], M_('trim', None), 48); ck.location = (0, 2.9, 17.6); ck.rotation_euler = (math.pi / 2, 0, 0); [bx('h', (dx, 2.84, 17.6 + dz), z, M_('ink', (.03, .035, .05), .6)) for dx, dz, z in ((0, .26, (.06, .02, .55)), (.17, 0, (.36, .02, .07)))]; sky(38, 215, .11)
        elif k == 'five':
            street_sq(g, back=False); fm = M_('fiv', (.66, .36, .24), .9); bx('b5', (0, 8.6, 7.5), (14, 11, 15.), fm); [bx('bw', (x, 3.08, 1.6 + 3 * f), (1.5, .1, 1.7), M_('dkglass', None)) for f in range(5) for x in (-5.4, -2.7, 2.7, 5.4)]; [bx('bs', (x, 3.02, .72 + 3 * f), (1.8, .25, .12), M_('trim', None)) for f in range(5) for x in (-5.4, -2.7, 2.7, 5.4)]; bx('co', (0, 3.05, 14.9), (14.2, .3, .3), M_('trim', None)); bx('dd', (0, 3.05, 1.2), (1.5, .12, 2.4), M_('dr2', (.05, .20, .12), .4)); [text3(str(f + 1), 1.0, (0, 3.03, 1.6 + 3 * f if f else 3.0), (math.pi / 2, 0, 0), M_('trim', None)) for f in range(1, 5)]; sky(42, 205, .11)
        hills()
def street_sq(g, back=True):   # an open square with houses round it
    pv = ground('pave', (.36, .34, .31), (.50, .48, .44), .7, (900, 900), .9); houses(26, -40, 60, -1, g); houses(-26, -40, 60, 1, g); [tree((x, y, 0), g.uniform(5, 7.5), g) for x in (-16, 16) for y in (-14, -3, 8, 19, 30)]; far(g, 75, 330, 70, (9, 30))
FOLK = {}
def folk(g, XY, look=(0, 0), z=0., step=None):   # onlookers: standing figures sharing a few meshes
    from bkit import person as pmesh; out = []
    for i in range(6):
        if i not in FOLK or FOLK[i].name not in bpy.data.objects: o = pmesh(f'folk{i}', pmat_simple(i), arm=((12, 14), (150, 150), (14, 150), (60, 62), (10, 24), (165, 20))[i]); FOLK[i] = o; V_ = np.array([v.co for v in o.data.vertices]); attr(o, 'rest', V_, 'FLOAT_VECTOR'); attr(o, 'arm', ((np.abs(V_[:, 0]) > .195) & (V_[:, 2] > .75)).astype('f4')); o.location = (0, 0, -80)
    for x, y in XY:
        src = FOLK[g.integers(6)]; o = src.copy(); o.data = src.data; link(o); o.location = (x, y, z); a = math.atan2(look[1] - y, look[0] - x) - math.pi / 2; o.rotation_euler = (0, 0, a + g.normal(0, .15)); s_ = g.uniform(.9, 1.06); o.scale = (s_, s_, s_); out.append(o)
    return out
def pmat_simple(i): return pmat(f'fk{i}', [(.05, .25, .45), (.70, .50, .05), (.10, .35, .20), (.45, .10, .35), (.75, .75, .72), (.12, .40, .42)][i], [(.10, .08, .07), (.20, .22, .25), (.05, .08, .16)][i % 3], SKINS[i % 4])
