"""Places of long-form #20 (metres)."""
import sys, os, math; import numpy as np, bpy, cview as CV; from bkit import *; from bview import solid2, flat, trees, haze; from models import M_, bx
def crane(x, y, z0, h, span, r, col=(.72, .33, .04)):      # a gantry crane over the dock: legs, girder, cab
    m = solid2('crane', col, 1.5); C, S = [], []
    for s in (-1, 1):
        for d in (-9, 9): C.append((x + d, y + s * span, z0 + h / 2)); S.append((1.8, 2.6, h))
        C.append((x, y + s * span, z0 + h * .55)); S.append((18, 1.2, 1.4)); C.append((x, y + s * span, z0 + 2.)); S.append((24, 2.6, 2.2))
    for d in (-4, 4): C.append((x + d, y, z0 + h + 3)); S.append((2.6, 2 * span + 26, 6.5))
    C.append((x, y + 14, z0 + h - 1)); S.append((6, 6, 5)); boxes(f'crane{x}', C, S, m); boxes(f'cb{x}', [(x, y + 14, z0 + h * .6)], [(.25, .25, h * .7)], M_('cable', (.05, .05, .05), .5))
def dock():
    r = np.random.default_rng(5); sky(41, 232, .085, turb=1.5); con = solid2('dockc', (.27, .265, .25), 9.); flat('floor', con, -190, -78, 190, 78, 0.); g = solid2('yard', (.20, .195, .185), 6.)
    for s in (-1, 1): boxes(f'dw{s}', [(0, s * (78 + 2 * j), 7 - 1.5 * 0 + (-7 + (2 + 3 * j) / 2)) for j in range(5)], [(380, 2, 2 + 3 * j) for j in range(5)], con); flat(f'yd{s}', g, -20000, min(s * 86, s * 20000), 20000, max(s * 86, s * 20000), 14.)
    boxes('dwe', [(s * 191, 0, 7) for s in (-1, 1)], [(2, 172, 14)] * 2, con); [flat(f'ye{s}', g, min(s * 192, s * 20000), -86, max(s * 192, s * 20000), 86, 14.) for s in (-1, 1)]; [boxes(f'gr{q}', [(x, q * 30, .012) for x in range(-180, 181, 20)], [(.3, 90, .02)] * 19, M_('joint', (.10, .10, .10), .8)) for q in (-1, 1)]
    [crane(x, 0, 14., 84., 97., r, c) for x, c in ((-250., (.70, .30, .04)), (176., (.10, .25, .42)))]
    C, S, k = [], [], 0      # sheds, containers, stacked plates; a town behind
    for s in (-1, 1):
        for j in range(9): C.append((-420 + j * 105 + r.uniform(-9, 9), s * r.uniform(165, 190), 14 + 9)); S.append((r.uniform(60, 88), r.uniform(36, 50), 18))
    boxes('shed', C, S, solid2('shedm', (.36, .40, .42), 4.)); cols = ((.45, .09, .05), (.07, .18, .33), (.62, .42, .06), (.12, .28, .14), (.55, .55, .53))
    for c, q in enumerate(cols): n = 120; P = np.c_[r.choice([-1, 1], n) * (105 + 12.5 * r.integers(0, 1, n)) * 0 + np.round(r.uniform(-330, 330, n) / 13) * 13, r.choice([-1, 1], n) * (116 + 2.7 * r.integers(0, 8, n)), 14 + 1.3 + 2.6 * r.integers(0, 3, n)]; boxes(f'con{c}', P, [(12.2, 2.4, 2.6)] * n, solid2(f'cont{c}', q, 1.))
    n = 900; P = np.c_[r.uniform(-5000, 5000, n), r.choice([-1, 1], n) * r.uniform(420, 5000, n)]; h = r.lognormal(2.7, .5, n); boxes('town', np.c_[P, 14 + h / 2], np.c_[r.uniform(14, 40, (n, 2)), h], solid2('townm', (.42, .38, .34), 8.)); trees([(*(r.uniform(-900, 900), r.choice([-1, 1]) * r.uniform(215, 800)), r.uniform(9, 16), 14.) for _ in range(300)], r)
    P = CV.palette(); P.update(body=solid2('antif', (.34, .035, .025), 3.), stud=solid2('navy', (.018, .045, .11), 4., .4), sheet=mat('hullw', (.80, .81, .82), .35, coat=.3)[0], steel=solid2('plate', (.20, .21, .22), 1.5), white=mat('bulk', (.74, .71, .64), .6)[0], floor=solid2('teak', (.42, .25, .12), .6), soft=solid2('beds', (.10, .30, .42), .5), plaster=solid2('engine', (.42, .44, .18), .8), light=mat('boat', (.95, .28, .03), .35)[0], brick=mat('funnel', (.80, .10, .05), .35, coat=.4)[0], slab=solid2('block', (.38, .36, .33), .6), glass=mat('shipg', (.012, .022, .035), .30, spec=.25)[0], roof=mat('pool', (.05, .42, .55), .2)[0]); return dict(pal=P, haze=5200., light=60.)
def room():      # seen from above through the missing ceiling, in a garden
    sky(46, 218, .10, turb=1.6); fm, t, b = mat('parq', rough=.35, coat=.2); gp = nd(t, 'ShaderNodeNewGeometry'); br = nd(t, 'ShaderNodeTexBrick', i_Scale=1., i_Brick_Width=1.3, i_Row_Height=.14, i_Mortar_Size=.003); t.links.new(gp.outputs['Position'], br.inputs['Vector']); br.inputs['Color1'].default_value = (.44, .25, .11, 1); br.inputs['Color2'].default_value = (.30, .16, .07, 1); br.inputs['Mortar'].default_value = (.08, .04, .02, 1); t.links.new(br.outputs[0], b.inputs['Base Color']); flat('parq', fm, -3.6, -3.3, 3.6, 3.3, .001); flat('lawn', solid2('lawnr', (.055, .105, .02), 1.5), -400, -400, 400, 400, -.05); flat('patio', solid2('patio', (.34, .32, .29), .8), -5.4, -5.1, 5.4, 5.1, -.02); flat('rug', solid2('rug', (.42, .10, .07), .25), -3.3, -1.9, -.9, -.5, .008); r = np.random.default_rng(4); trees([(math.cos(a) * d, math.sin(a) * d, r.uniform(5, 9)) for a, d in zip(r.uniform(0, 6.28, 34), r.uniform(13, 40, 34))], r)
    P = CV.palette(); M1 = lambda n, c, ro=.4, **k: mat(n, c, ro, **k)[0]; P.update(plaster=M1('wallp', (.50, .47, .41), .8), board=M1('cabm', (.10, .24, .30), .35), sheet=M1('fridge', (.45, .46, .48), .25, metal=.9), steel=M1('stl', (.50, .51, .53), .28, metal=1.), slab=solid2('marble', (.55, .54, .52), .25, .25), roof=M1('blk', (.03, .03, .035), .15, coat=.5), soft=M1('sofa', (.10, .26, .46), .9), floor=CV.grainy('oak', (.50, .31, .15)), stud=CV.grainy('oak2', (.62, .42, .22)), light=M1('yelw', (.85, .52, .05), .4), body=M1('redb', (.62, .05, .04), .4), white=M1('wht', (.62, .62, .60), .4), brick=M1('grnb', (.10, .36, .16), .5)); return dict(pal=P, light=9.)
def lattice(dims, m, r=.07):      # box of steel angles: four chords along the longest side, zigzags between them
    import sbfair_rod as R; a = int(np.argmax(dims)); b, c = [k for k in range(3) if k != a]; h = np.array(dims) / 2; n = max(1, int(round(dims[a] / max(dims[b], dims[c]) * .9))); O = []; P = lambda u, i, j: np.array([{a: -h[a] + 2 * h[a] * u, b: i * (h[b] - r), c: j * (h[c] - r)}[k] for k in range(3)])
    for i, j in ((-1, -1), (-1, 1), (1, 1), (1, -1)): O.append(R.rod(P(0, i, j), P(1, i, j), r, m, 6))
    for (i, j), (k, l) in (((-1, -1), (-1, 1)), ((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1))):
        for q in range(n): O.append(R.rod(P(q / n, i, j), P((q + 1) / n, k, l) if q % 2 == 0 else P((q + 1) / n, k, l), r * .6, m, 5)); O.append(R.rod(P(q / n, i, j), P(q / n, k, l), r * .6, m, 5))
    return O
def cranes(c, col, mat_soft, sign=None, mat_sign=None):      # lattice boxes riding on the plain boxes of the simulation
    import sbcut as C, sbjam as J, build as B; from scipy.spatial.transform import Rotation as R3; from mathutils import Matrix; G = c.G; L = []; hot = mat('hotcr', (.06, .04, .035), .6, emit=3.)[0]; hot.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (1., .18, .02, 1); ms = B.NAMES.index('soft'); cut = {}
    for k, (a, b) in enumerate(zip(G['o_ch'], G['o_lo'])): cut[int(a)] = cut[int(b)] = k
    po, oo = G['po'], G['o_po']
    for i in np.flatnonzero(G['mat'] == ms):
        k = cut.get(int(i)); P, T, X, R = (G['poly'][po[i]:po[i + 1]], G['T'][i], G['X'][i], G['R'][i]) if k is None else (G['o_poly'][oo[k]:oo[k + 1]], G['o_T'][k], G['o_X'][k], G['o_R'][k]); d = [*np.ptp(P, 0), T]; O = lattice(d, col); bpy.context.view_layer.update(); M = [C.baked(o) for o in O]; [bpy.data.objects.remove(o) for o in O]
        if k is not None:      # only what is on this side of the cut, in the frame of this part
            n = R.T @ c.nn; p = R.T @ (c.piv - X); sd = 0 if G['side'][i] > 0 else 1; M = [w for w in (C.split(m, p, n, c.th, hot)[sd] for m in M) if w]; off = R.T @ (G['X'][i] - X)
            for m in M: m.transform(Matrix.Translation(Vector(-off)))
        if M: L.append((link(bpy.data.objects.new('lat', J.joined('lat', M, (0, 0, 0)))), int(i)))
    return L
from mathutils import Vector
def site():
    import sbjam as J, build as B; r = np.random.default_rng(6); sky(37, 222, .085, turb=1.8); g, t, b = mat('mud', rough=.95, spec=.1); t.links.new(ramp(t, noise(t, .12, 12., .7), [(.3, (.20, .145, .095)), (.55, (.29, .22, .15)), (.8, (.36, .30, .22))]), b.inputs['Base Color']); bump(t, b, noise(t, .8, 10., .7), .5, .12); flat('mud', g, -75, -95, 75, 62, 0.); flat('town0', solid2('tarm', (.10, .10, .10), 3.), -9000, -9000, 9000, 9000, -.06)
    C, S = [], []; wn = mat('bwin', (.05, .08, .10), .12, spec=.8)[0]; W_, V_ = [], []      # streets of blocks around the site, windows on the fronts
    for i in range(-16, 17):
        for j in range(-6, 26):
            x, y = i * 46. + r.uniform(-3, 3), j * 46.
            if abs(x) < 92 and -140 < y < 84 or y < -60 and abs(x) < 60: continue
            h = r.lognormal(3.0, .45); w, d = r.uniform(24, 34, 2); C.append((x, y, h / 2)); S.append((w, d, h))
            if abs(x) < 420 and y < 520:
                for z in np.arange(2.2, h - 1.6, 3.4): W_ += [(x, y - d / 2, z)]; V_ += [(w * .9, .25, 1.5)]; W_.append((x - np.sign(x or 1) * w / 2, y, z)); V_.append((.25, d * .9, 1.5))
    C, S = np.array(C), np.array(S); q = r.integers(0, 4, len(C)); [boxes(f'blk{k}', C[q == k], S[q == k], solid2(f'bm{k}', ((.50, .44, .36), (.36, .20, .14), (.44, .46, .48), (.60, .56, .48))[k], 3.)) for k in range(4)]; boxes('bwin', W_, V_, wn)
    hoard = mat('hoard', (.05, .20, .42), .5)[0]; boxes('hoard', [(s * 72, -15, 1.3) for s in (-1, 1)] + [(0, 60, 1.3)], [(.2, 150, 2.6)] * 2 + [(144, .2, 2.6)], hoard); cn = [mat(f'cabn{k}', c, .5)[0] for k, c in enumerate(((.70, .68, .62), (.72, .38, .04)))]
    boxes('cabins', [(-46, -20 + 7 * k, 1.4 + 2.8 * (k % 2)) for k in range(6)] + [(-46, -20 + 7 * k, 1.4) for k in range(6)], [(12, 3., 2.7)] * 12, cn[0]); boxes('skip', [(40, -28 + 9 * k, .8) for k in range(4)], [(5.5, 2.4, 1.6)] * 4, cn[1]); boxes('loos', [(-30 + 1.6 * k, -41, 1.15) for k in range(6)], [(1.2, 1.2, 2.3)] * 6, mat('loo', (.03, .28, .46), .4)[0]); boxes('bricks', [(30 + 2. * (k % 5), 18 + 2.2 * (k // 5), .6) for k in range(15)], [(1.3, 1.3, 1.2)] * 15, solid2('bp', (.42, .15, .08), .3)); boxes('pipes', [(-28, 20 + .6 * k, .3) for k in range(8)], [(9, .5, .5)] * 8, solid2('pp', (.45, .44, .42), .5)); trees([(r.choice([-1, 1]) * r.uniform(78, 88), r.uniform(-90, 60), r.uniform(6, 10)) for _ in range(30)], r)
    P = CV.palette(); hid = mat('hid', (0, 0, 0), .5)[0]; hid.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.; P.update(soft=hid, steel=solid2('girder', (.38, .10, .045), 1.2), slab=solid2('deckc', (.50, .48, .44), 2.), glass=mat('facade', (.05, .13, .17), .12, spec=.8)[0], white=mat('bill', (.86, .84, .78), .4)[0], stud=solid2('bpost', (.30, .30, .31), .5))
    def after(c):
        G = c.G; L = cranes(c, mat('crany', (.86, .50, .02), .4)[0], hid); i = int(np.flatnonzero(G['mat'] == B.NAMES.index('white'))[0]); T_ = J.text('GRAND OPENING\nTHIS FRIDAY!', 1.75, (0, 0, 0), (0, 0, 0), mat('billr', (.66, .03, .02), .5)[0]); T_.data.align_y = 'CENTER'; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(T_.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(T_); me.transform(__import__('mathutils').Matrix.Translation((0, 0, .15 if G['R'][i][1, 2] < 0 else -.15))); L.append((link(bpy.data.objects.new('bt', me)), i)); return L
    return dict(pal=P, haze=2600., light=40., after=after, dust=(.010, (.66, .60, .52)))
def power():      # dusk; the town's lights hang on this plant
    r = np.random.default_rng(6); sky(5.5, 250, .055, turb=3.); g, t, b = mat('field', rough=.95, spec=.1); t.links.new(ramp(t, noise(t, .012, 12., .7), [(.3, (.05, .075, .02)), (.5, (.09, .11, .035)), (.7, (.15, .13, .06))]), b.inputs['Base Color']); flat('fld', g, -30000, -30000, 30000, 30000, -.05); flat('yard', solid2('yardp', (.20, .195, .185), 9.), -170, -110, 190, 190, 0.)
    n = 2600; P_ = np.c_[r.normal(0, 1500, n), 900 + r.gamma(2., 620, n)]; h = r.lognormal(2.45, .5, n) + 2; S_ = np.c_[r.uniform(12, 30, (n, 2)), h]; boxes('town', np.c_[P_, h / 2], S_, solid2('townp', (.24, .22, .21), 8.)); W, V_, tl = [], [], []
    for (x, y), (w, d, hh) in zip(P_, S_):
        m = int(min(8, 1 + w * hh / 45)); W += [(x + w * (.5 - u) * .9, y - d / 2 - .2, 1.5 + (hh - 2.5) * v) for u, v in r.random((m, 2))]; V_ += [(3.2, .3, 2.2)] * m; tl += [min(1., (y - 800) / 3400) + r.uniform(0, .05)] * m
    m, t, b = mat('lit', (.02, .02, .02), .5, emit=1.); a = nd(t, 'ShaderNodeAttribute', attribute_name='tone'); now = nd(t, 'ShaderNodeValue'); q = nd(t, 'ShaderNodeMath', operation='GREATER_THAN'); t.links.new(a.outputs['Fac'], q.inputs[0]); t.links.new(now.outputs[0], q.inputs[1]); q2 = nd(t, 'ShaderNodeMath', operation='MULTIPLY'); t.links.new(q.outputs[0], q2.inputs[0]); q2.inputs[1].default_value = 11.; b.inputs['Emission Color'].default_value = (1., .58, .20, 1); t.links.new(q2.outputs[0], b.inputs['Emission Strength']); W, V_, tl = np.array(W), np.array(V_), np.array(tl); K_ = 16; o = np.clip((tl * K_).astype(int), 0, K_ - 1)
    boxes('win', W, V_, m, tone=tl.astype('f4')); road = np.array([(x, y, 7.) for y in np.arange(240, 860, 30.) for x in (-96., -88.)] + [(x, 236, 7.) for x in np.arange(-1500, 1500, 30.)]); boxes('sl', road, [(1.6, 1.6, .9)] * len(road), m, tone=np.full(len(road), .02, 'f4'))
    bl = solid2('hall', (.34, .36, .38), 5.); boxes('hall', [(-30, 128, 24), (48, 132, 17), (120, 110, 9)], [(70, 46, 48), (80, 40, 34), (44, 60, 18)], bl); hw = np.array([(x, 128 - 23.3, z) for x in np.arange(-60, 1, 7.) for z in (9, 20, 31, 41)] + [(x, 111.8, z) for x in np.arange(14, 84, 7.) for z in (8, 18, 27)]); boxes('hallw', hw, [(4., .3, 4.)] * len(hw), m, tone=np.full(len(hw), .001, 'f4')); P = []      # pylons
    st = M_('pyl', (.22, .23, .24), .5); import sbfair_rod as R
    for k in range(9):
        x, y = 150 + 75 * k, 200 + 150 * k; tp = 46
        for sx in (-1, 1):
            for sy in (-1, 1): R.rod((x + 4.5 * sx, y + 4.5 * sy, 0), (x + .7 * sx, y + .7 * sy, tp), .22, st, 5)
        for z in (26, 34, 42): boxes(f'pa{k}{z}', [(x, y, z)], [(20 - (z - 26) * .5, .8, .8)], st)
    trees([(r.choice([-1, 1]) * r.uniform(230, 900), r.uniform(-120, 800), r.uniform(10, 18)) for _ in range(260)], r)
    fl = mat('flood', (0, 0, 0), .5, emit=1.)[0]; L_ = []      # floodlights at the foot of the towers
    for x, y in ((-62, 0), (64, 12)):
        for a in (-2.4, -1.57, -.74): l = bpy.data.lights.new('fl', 'SPOT'); l.energy = 3.5e5; l.color = (1., .78, .5); l.spot_size = 1.5; l.shadow_soft_size = 2.; o = link(bpy.data.objects.new('fl', l)); q = np.array([x + 92 * math.cos(a), y + 92 * math.sin(a), 2.]); o.location = q; o.rotation_euler = Vector((x - q[0], y - q[1], 62)).to_track_quat('-Z', 'Y').to_euler(); L_.append(l)
    T1 = 4.2
    def tick(s): u = max(0., s - T1); now.outputs[0].default_value = -1. if s < T1 else u / 2.6; [setattr(l, 'energy', 3.5e5 if s < T1 else 0.) for l in L_]
    P = CV.palette(); P.update(slab=solid2('ctw', (.52, .50, .46), 6.), brick=solid2('chim', (.48, .33, .27), 4.)); return dict(pal=P, haze=7000., light=70., tick=tick, dust=(.0016, (.62, .57, .50)))
SETS = dict(ship=dock, room=room, site=site, power=power)
