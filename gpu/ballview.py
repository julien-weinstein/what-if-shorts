"""The steel ball Short (#200): sets and drawing.   python gpu/ballview.py SCENE OUT f0,f1 PCT SPP "ex,ey,ez:tx,ty,tz:fov[:follow[:follow]]" ..     (fast.py and strip.py runs made with BALL=5)"""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, bpy, fview as V, cview as CV; from bkit import *; from bview import solid2, flat, trees, haze
R = 5.
def ball(scale=1., hot=0.):      # forged steel: dark scale, bright scratches, two weld seams so that one sees it roll
    m, t, b = mat('ball', (.33, .34, .36), .32, 1.); co = nd(t, 'ShaderNodeTexCoord'); mp = nd(t, 'ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / R / scale,) * 3; t.links.new(co.outputs['Object'], mp.inputs[0])
    def ns(s, d, sc=(1, 1, 1)): q = nd(t, 'ShaderNodeMapping'); q.inputs['Scale'].default_value = sc; t.links.new(mp.outputs[0], q.inputs[0]); n = nd(t, 'ShaderNodeTexNoise'); n.inputs['Scale'].default_value = s; n.inputs['Detail'].default_value = d; t.links.new(q.outputs[0], n.inputs['Vector']); return n.outputs['Fac']
    big, scr = ns(2.2, 9.), ns(9., 6., (1, 14, 1)); t.links.new(ramp(t, big, [(.32, (.10, .095, .09)), (.5, (.24, .24, .25)), (.7, (.42, .43, .45))]), b.inputs['Base Color']); t.links.new(ramp(t, scr, [(.35, (.22,) * 3), (.65, (.55,) * 3)]), b.inputs['Roughness']); bump(t, b, big, .25, .10 * scale)
    if hot: b.inputs['Emission Color'].default_value = (1., .22, .035, 1); b.inputs['Emission Strength'].default_value = hot
    bpy.ops.mesh.primitive_uv_sphere_add(segments=160, ring_count=80, radius=R * scale); o = bpy.context.object; o.data.materials.append(m); o.data.shade_smooth(); s = mat('seam', (.05, .05, .052), .5, 1.)[0]
    for e in ((0, 0, 0), (math.pi / 2, 0, 0)): bpy.ops.mesh.primitive_torus_add(major_radius=R * scale * 1.0, minor_radius=.09 * scale, major_segments=160, minor_segments=8, rotation=e); q = bpy.context.object; q.data.materials.append(s); q.parent = o
    return o
@V.sets
def brick():      # quiet street, the ball rolls over the front lawn
    r = np.random.default_rng(3); sky(36, 225, .085); flat('lawn', solid2('lawnm', (.052, .098, .018), 2.), -30000, -30000, 30000, 30000); flat('road', solid2('road', (.075, .075, .08), .8), -400, -6, -9., 6, .012); [flat(f'walk{s}', solid2('walk', (.42, .41, .39), .7), -400, s * 7.2 - .9, -9., s * 7.2 + .9, .02) for s in (-1, 1)]
    N = [(x, s * (19 + r.uniform(0, 3)), 180 if s > 0 else 0, w) for x, w in ((-22, 9.), (-40, 8.4), (-58, 9.6), (-76, 9.), (2, 9.), (20, 8.4), (38, 9.)) for s in (-1, 1) if s > 0 or x < -30]; CV.neighbours(N, 1); trees([(x + r.uniform(-2, 2), s * (30 + r.uniform(0, 6)), r.uniform(6, 10)) for x in range(-90, 90, 12) for s in (-1, 1) if s > 0] + [(52 + r.uniform(-3, 3), y, r.uniform(7, 11)) for y in range(10, 41, 10)], r); CV.lawn(40, lambda x, y: ~((x < -8.9) & (np.abs(y) < 8.2)) & ~((np.abs(x) < 4.) & (np.abs(y) < 5.)))
    P = CV.palette((.80, .74, .58), (.20, .085, .055)); P['slab'] = solid2('lintel', (.52, .50, .46), .5); P['plaster'] = solid2('plast2', (.74, .72, .66), 1.); P['brick'] = solid2('brk', (.27, .085, .05), .22); return dict(pal=P, haze=900., dust=(.62, .52, .44), dk=.10)
@V.sets
def bunker():      # firing range in the hills
    r = np.random.default_rng(7); V.ground((.30, .24, .15), 32, 220); flat('road', solid2('road', (.11, .10, .09), .8), -900, -6, -1, 6, .012); c = solid2('conc', (.24, .255, .185), 2.2); trees([(x + r.uniform(-9, 9), s * r.uniform(70, 260), r.uniform(4, 9)) for x in range(-160, 420, 14) for s in (-1, 1)], r)
    boxes('blocks', [(-20 + 13 * k, s * 24, 1.1) for k in range(7) for s in (-1, 1)], [(3.4, 1.6, 2.2)] * 14, solid2('conc2', (.40, .385, .36), 1.6)); P = CV.palette(); P.update(slab=c, steel=mat('rebar', (.20, .09, .04), .7, .4)[0]); return dict(pal=P, haze=2200., dk=.010, dust=(.62, .58, .50))
@V.sets
def block():      # the same avenue, a paler building
    V.OPEN[0] = 330; k = V.SETS['tower'](); k['pal'].update(slab=solid2('conc3', (.52, .40, .30), 1.6), glass=mat('skin3', (.10, .24, .30), .08, .7)[0]); return k
def cap():      # air squeezed in front of the ball glows; brightest straight ahead, nothing behind
    m = bpy.data.materials.new('cap'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = nd(t, 'ShaderNodeNewGeometry'); s = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Normal'], s.inputs[0]); r = nd(t, 'ShaderNodeMapRange'); r.inputs[1].default_value = -.15; r.inputs[2].default_value = .95; t.links.new(s.outputs[0], r.inputs[0]); e = nd(t, 'ShaderNodeEmission'); t.links.new(ramp(t, r.outputs[0], [(0, (.8, .10, .01)), (.5, (1., .38, .07)), (1, (1., .80, .48))]), e.inputs[0]); e.inputs[1].default_value = 6.; x = nd(t, 'ShaderNodeMixShader'); t.links.new(r.outputs[0], x.inputs[0]); t.links.new(nd(t, 'ShaderNodeBsdfTransparent').outputs[0], x.inputs[1]); t.links.new(e.outputs[0], x.inputs[2]); o = nd(t, 'ShaderNodeOutputMaterial'); t.links.new(x.outputs[0], o.inputs[0])
    bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=R * 1.05); q = bpy.context.object; q.data.materials.append(m); q.data.shade_smooth(); return q
class Ball(V.Show):      # a fast.py run with the ball in place of the car
    def __init__(S, name, kind):
        keep = V.HC.car; V.HC.car = lambda: (ball(), []); V.SETS[name] = V.SETS[kind]
        try: V.Show.__init__(S, name)
        finally: V.HC.car = keep
        n = len(S.tm) - 1; z = [np.load(f'{S.d}/{i:04d}.npz')['car'] for i in range(n) if os.path.exists(f'{S.d}/{i:04d}.npz')]; S.cx = np.array([q[0] for q in z]); S.z0 = R; S.cap = cap() if name == 'b_block' else None
    def X(S, g):
        n = len(S.cx) - 1
        if g < 0: return S.cx[0] + (S.cx[1] - S.cx[0]) * g
        if g > n: return S.cx[n] + (S.cx[n] - S.cx[n - 1]) * (g - n)
        return float(np.interp(g, np.arange(n + 1), S.cx))
    def put(S, x, g): S.car.location = (x, 0, S.z0); S.car.rotation_euler = (0, x / R, 0); S.car.keyframe_insert('location', frame=g); S.car.keyframe_insert('rotation_euler', frame=g); S.cap and (setattr(S.cap, 'location', (x, 0, S.z0)), S.cap.keyframe_insert('location', frame=g))
class Towers:      # three towers in one line, each a run of its own; the ball reaches each one a little later
    GAP = 62.
    def __init__(S):
        V.OPEN[0] = 330; S.a = Ball('b_sky', 'tower'); K = dict(S.a.K, haze=None); S.ex = []; V.SETS['same'] = lambda: K
        for k, (d, my) in enumerate((('b_sky2', 1), ('b_sky', -1)), 1):
            o = Ball.__new__(Ball); nm = S.a.car; keep = V.HC.car; V.HC.car = lambda: (nm, []); V.SETS[d] = V.SETS['same']; V.Show.__init__(o, d); V.HC.car = keep; o.my = my; o.k = f'{d}_{k}'; o.P.o.location.x = S.GAP * k; o.P.o.scale.y = my; o.nx = k; S.ex.append(o)
        S.tb = [float(np.interp(-34 + S.GAP * k, S.a.cx, S.a.tm[:len(S.a.cx)])) for k in (0, 1, 2)]; S.X = S.a.X
    def film(S, f, rate):
        S.a.film(f, rate); T = lambda g: float(np.interp(g, np.arange(len(S.a.tm)), S.a.tm)); t, t1 = T(f), T(f + rate)
        for o in S.ex:
            G = lambda t: float(np.interp(t, o.tm, np.arange(len(o.tm)))); g, g1 = G(max(0, t - S.tb[o.nx])), G(max(0, t1 - S.tb[o.nx])); o.pose(g, max(1e-4, g1 - g))
            if o.vo: o.vo.location.x = S.GAP * o.nx; o.vo.scale.y = o.my
class City:
    def __init__(S): import stripview as SV; S.V = SV; S.c = SV.City(f'{V.ROOT}/b_city'); S.c.back = 0; S.n = len([q for q in os.listdir(S.c.L) if q[:4].isdigit()])
    def draw(S, co, f, cam): S.c.back = max(0, -f); f = max(0, min(S.n - 2, int(f))); S.c.frame(f); e, g, fv = [[float(q) for q in p.split(',')] for p in cam.split(':')[:3]]; y = (S.c.y0 + S.c.v * (S.c.tt[f] - S.c.back * S.c.tt[0])) if cam.endswith(':b') else 0.; import fshoot as X; X.look(co, (np.array(e) + [0, y, 0]) * S.V.U, (np.array(g) + [0, y, 0]) * S.V.U, fv[0]); co.data.clip_end = 2e5; co.data.clip_start = .01
KIND = dict(b_brick='brick', b_bunk='bunker', b_block='block')
def make(n): return City() if n == 'b_city' else Towers() if n == 'b_sky' else Ball(n, KIND[n])
def cams(a, b, u): u = u * u * (3 - 2 * u) * .6 + u * .4; n = lambda c: [[float(q) for q in p.split(',')] for p in c.split(':')[:3]]; return ':'.join(','.join(f'{x + (y - x) * u:.5f}' for x, y in zip(p, q)) for p, q in zip(n(a), n(b)))
if __name__ == '__main__':      # python gpu/ballview.py all | every15 | f0,f1  PCT SPP     frames of the film (bafilm.py); lock files, so that several can run at once
    import bafilm as F, fshoot as X, time
    a, pct, spp = sys.argv[1:4]; out = os.path.abspath(os.environ.get('OUT', 'out/fc/bf')); os.makedirs(out, exist_ok=True); L = range(F.TOT) if a == 'all' else range(int(os.environ.get('FROM', 0)), F.TOT, int(a[5:])) if a.startswith('every') else [int(q) for q in a.split(',')]; by = {}; ONLY = os.environ.get('ENVS', '').split(',') if os.environ.get('ENVS') else None
    for f in L: i, k = F.FR[f]; q = F.S[i]; (ONLY is None or q['env'] in ONLY) and by.setdefault(q['env'], []).append((f, q, k))
    for env, W in by.items():
        S = None
        for f, q, k in W:
            fn = f'{out}/{f:05d}.jpg'
            if os.path.exists(fn): continue
            try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
            except FileExistsError: continue
            try:
                if S is None: sc, co, _ = X.start(pct, spp); sc.render.resolution_x, sc.render.resolution_y = 1080, 1920; S = make(env)
                t0 = time.time(); [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; tm = np.arange(5000) / 30. if env == 'b_city' else (S.a if env == 'b_sky' else S).tm; at = lambda k: q['f0'] + k * q['rate'] if q['rate'] > 0 else (lambda t: float(np.interp(t, tm, np.arange(len(tm)))))(float(np.interp(q['f0'], np.arange(len(tm)), tm)) + k / 30 / -q['rate']); g = at(k); n = max(1, q['n'] - 1); C = lambda d: cams(q['A'], q['B'], min(1, max(0, (k + d) / n)))
                sc.view_settings.exposure = .55 if env == 'b_sky' and q['f0'] < 50 else 0.
                if env == 'b_city': S.draw(co, round(g), C(0) + q['fol']); sc.frame_set(1); sc.render.use_motion_blur = False
                else:
                    S.film(g, at(k + 1) - g)
                    for d in (-1, 0, 1): V.aim(co, S.X(at(k + d)) if q['fol'] else 0., C(d) + ':1:1', 1 + d)
                    V.lin(co); co.data.clip_start = .05; co.data.clip_end = 40000; sc.frame_set(1); sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = .5
                sc.render.filepath = fn + '.tmp.jpg'; bpy.ops.render.render(write_still=True); os.replace(fn + '.tmp.jpg', fn); print('FRAME', f, env, round(time.time() - t0, 1), flush=True)
            finally: os.path.exists(fn + '.lock') and os.remove(fn + '.lock')
