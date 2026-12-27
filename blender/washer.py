# "What if your washing machine never stopped speeding up?" (#192): Blender sets around washer_sim.py.
#   OUT=dir /home/user/blender-env/bin/python blender/washer.py f0,f1,..|all PCT SPP
import sys, os, math, time; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'long/any-height', 'long/no-friction']
import numpy as np, bpy; from bkit import *; import jsets as J; from mathutils import Matrix, Vector, Quaternion
import washer_film as FM; from washer_film import FPS, W
import inspect, types
_s = open('blender/balloon.py').read(); _a = _s.index('def person(*a'); _b = _s.index('# ---- materials'); exec(_s[_a:_b])      # rounder people
_a = _s.index('# ---- buildings made of breakable sheets'); _b = _s.index('def rest_facade'); _src = _s[_s.index('def attn('):_s.index('def person(*a')] + _s[_a:_b]; SIM = {}; WB = 'out/wm'; exec(_src)      # Shell, clad, attn, vnorm ...
H3 = np.array([.30, .30, .425]); Z90 = Quaternion((0, 0, 1), math.pi / 2); ZD = .02
def load(k): Z = np.load(f'out/wm/{k}.npz'); return {q: Z[q] for q in Z.files}
def lin(A, q): q = min(max(q, 0), len(A) - 1.001); i = int(q); return A[i] * (1 - q + i) + A[i + 1] * (q - i)
def lq(A, q): q = min(max(q, 0), len(A) - 1.001); i = int(q); a, b = Quaternion(A[i].tolist()), Quaternion(A[i + 1].tolist()); return a.slerp(b, q - i)
def rnd(P, h, r=.028): q = np.clip(P, -(h - r), h - r); d = P - q; l = np.linalg.norm(d, axis=1)[:, None]; return np.where(l > 1e-9, q + r * d / np.maximum(l, 1e-9), P)
def casing_mesh(n=26):      # rounded steel box with a round door hole, as a fine grid that can take dents
    V, F = [], []; o = 0
    for a in range(3):
        for s in (-1, 1):
            u, v = [x for x in range(3) if x != a]; nu, nv = n, n if 2 not in (u, v) else int(n * 1.4); A, B = np.meshgrid(np.linspace(-1, 1, nu + 1), np.linspace(-1, 1, nv + 1), indexing='ij'); P = np.zeros((nu + 1, nv + 1, 3)); P[..., a] = s; P[..., u] = A; P[..., v] = B; i = np.arange((nu + 1) * (nv + 1)).reshape(nu + 1, nv + 1) + o; f = np.stack([i[:-1, :-1], i[1:, :-1], i[1:, 1:], i[:-1, 1:]], -1).reshape(-1, 4); f = f[:, ::-1] if (s > 0) == (a == 1) else f; P = P.reshape(-1, 3) * H3
            if a == 1 and s < 0:
                r = np.hypot(P[:, 0], P[:, 2] - ZD); k = (r < .215) & (r > .17); P[k, 0] *= .205 / r[k]; P[k, 2] = ZD + (P[k, 2] - ZD) * .205 / r[k]; c = P[f - o].mean(1); f = f[np.hypot(c[:, 0], c[:, 2] - ZD) > .185]
            V.append(P); F.append(f); o += len(P)
    return rnd(np.concatenate(V), H3), np.concatenate(F)
def sockmat(name='sock'):
    m, t, b = mat(name, rough=.95); x = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(attn(t, 'q'), x.inputs[0]); s = J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'MULTIPLY', x.outputs[1], 26.)), .5); t.links.new(J.mixc(t, s, (.95, .85, .10), (.85, .06, .30)), b.inputs['Base Color']); return m
class Machine:      # casing, door, panel and drum as one object tree; dents worked out from where the simulated box touches things
    def __init__(S):
        S.V, S.F = casing_mesh(); en = J.M_('enamel', (.86, .87, .88), .22, coat=.7); S.o = mesh('casing', S.V, S.F, en, True); S.E = link(bpy.data.objects.new('mach', None)); S.o.parent = S.E; S.E.rotation_mode = 'QUATERNION'; chrome = J.M_('chrome2', (.72, .73, .75), .16, metal=1.); dk = J.M_('dkp', (.03, .035, .045), .3, coat=.5); L = []
        q = lathe('ring', [(.150, 0), (.155, .028), (.180, .036), (.205, .028), (.215, .004), (.215, -.02)], chrome, 72); q.data.transform(Matrix.Translation((0, -.30, ZD)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); L.append(q)
        gm, t, b = mat('dglass', (.75, .85, .88), .02); b.inputs['Transmission Weight'].default_value = 1.; b.inputs['IOR'].default_value = 1.12; b.inputs['Alpha'].default_value = .30; q = lathe('dgl', [(0, .045), (.06, .042), (.11, .030), (.152, .012)], gm, 64); q.data.transform(Matrix.Translation((0, -.30, ZD)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); L.append(q)
        L.append(J.bx('pan', (.075, -.302, .345), (.40, .012, .085), dk, .004)); L.append(J.bx('drw', (-.21, -.303, .345), (.135, .016, .085), J.M_('drw', (.70, .71, .73), .3), .006)); q = lathe('knob', [(0, .034), (.026, .034), (.030, .0)], chrome, 40); q.data.transform(Matrix.Translation((.045, -.306, .345)) @ Matrix.Rotation(math.pi / 2, 4, 'X')); L.append(q); L.append(J.bx('dsp', (.175, -.309, .345), (.13, .004, .05), J.M_('dsp', (.10, .75, .95), .3, emit=1.6), .002)); S.hd = J.bx('hdl', (.19, -.337, ZD), (.022, .02, .10), chrome, .006); L.append(S.hd)
        L += [lathe('foot', [(0, -.435), (.024, -.435), (.02, -.41), (.02, -.38)], J.M_('rubk', (.03, .03, .03), .8), 20, (x, y, 0)) for x in (-.24, .24) for y in (-.24, .24)]
        for o in L: o.parent = S.E
        S.parts = L; S.D = link(bpy.data.objects.new('drum', None)); S.D.parent = S.E; S.D.location = (0, 0, ZD); S.build_drum(); S.off = {}
        e = np.sort(np.concatenate([S.F[:, [i, (i + 1) % 4]] for i in range(4)]), 1); S.e = np.unique(e, axis=0); S.deg = np.bincount(S.e.ravel(), minlength=len(S.V)) + 1e-9
    def build_drum(S):
        st, t, b = mat('drumst', rough=.30, metal=.9); g = nd(t, 'ShaderNodeTexCoord'); vo = nd(t, 'ShaderNodeTexVoronoi', i_Scale=46.); t.links.new(g.outputs['Object'], vo.inputs['Vector']); t.links.new(J.mixc(t, J.mth(t, 'LESS_THAN', vo.outputs[0], .30), (.66, .67, .69), (.05, .05, .06)), b.inputs['Base Color']); rx = Matrix.Rotation(math.pi / 2, 4, 'X'); L = []
        q = lathe('dr', [(.16, .155), (.25, .150), (.25, -.155), (.0, -.155), (.0, -.150), (.245, -.150), (.245, .145), (.16, .150), (.16, .155)], st, 72); q.data.transform(rx); L.append(q)
        for k in range(3): a = 1.05 + k * 2.094; q = J.bx('rib', (.225, 0, 0), (.05, .27, .035), st, .008); q.data.transform(Matrix.Rotation(a, 4, 'Y')); L.append(q)
        bm, t, b = mat('brick', rough=.95); t.links.new(ramp(t, noise(t, 30., 6., .6, 'Object') if 'Object' in inspect.getsource(noise) else noise(t, 30., 6.), [(.3, (.42, .11, .05)), (.7, (.62, .20, .10))]), b.inputs['Base Color']); L.append(J.bx('brk', (.195, .0, 0), (.075, .215, .105), bm, .006))
        iv, f = ico(3); g = np.random.default_rng(3)
        for a, c in ((1.9, (.05, .30, .60)), (2.7, (.92, .90, .85)), (3.5, (.95, .55, .06)), (4.4, (.10, .50, .35))): v = iv * [.055, .11, .095]; v = v * (1 + .16 * np.sin(v @ g.normal(0, 60, (3, 3)) + g.uniform(0, 6, 3)).sum(1)[:, None]); v[:, 0] += .185; q = mesh('cl', v, f, J.M_(f'cl{a}', c, .95), True); q.data.transform(Matrix.Rotation(a, 4, 'Y')); L.append(q)
        for o in L: o.parent = S.D; o.cycles.motion_steps = 3
        S.dr = L
    def dents(S, k, Z, wall):      # permanent dents at each stored simulation step -> offsets at 30 per second; each shot starts with the dents of the one before
        b = {'bolt': 'fridge', 'wall': 'bolt', 'street': 'wall'}.get(k)
        if b and b not in S.off: S.off[b] = S.dents(b, load(b), b != 'wall')
        off = S.off[b][-1].astype(float) if b else np.zeros_like(S.V); out = []; n = 8; back = .35
        for i in range(len(Z['P'])):
            if i % n == 0: out.append(off.astype('f4').copy())
            R = np.array(Quaternion(Z['Q'][i].tolist()).to_matrix()); X = (S.V + off) @ R.T + Z['P'][i]; v = (X - Xp) / float(Z['dt']) if i else X * 0; Xp = X; p = np.zeros_like(X); p[:, 2] = np.where(v[:, 2] < -1.5, np.clip(-X[:, 2] - .001, 0, .02) * .5, 0)      # only real knocks dent the steel, not standing on it
            if False: p[:, 1] = -np.maximum(0, X[:, 1] - back)
            if p.any():
                q = p @ R; lap = np.zeros_like(q)
                for _ in range(3): lap[:] = 0; np.add.at(lap, S.e[:, 0], q[S.e[:, 1]]); np.add.at(lap, S.e[:, 1], q[S.e[:, 0]]); q = np.where(np.abs(q) > np.abs(lap / S.deg[:, None]) * .92, q, lap / S.deg[:, None] * .92)
                off += q; l = np.linalg.norm(off, axis=1)[:, None]; off *= np.minimum(1, .06 / np.maximum(l, 1e-9))
        return np.array(out)
    def show(S, on): [setattr(o, 'hide_render', not on) for o in S.parts + S.dr + [S.o]]
    def put(S, k, Z, t, sp, at, wall=True):
        S.show(True)
        if k not in S.off: S.off[k] = S.dents(k, Z, wall)
        dt = float(Z['dt']); setco(S.o, S.V + S.off[k][min(int(t * 30 + .01), len(S.off[k]) - 1)]); pv = None
        for fr, e in ((2, -.5), (4, .5)):
            q = (t + e / FPS * sp) / dt; S.E.location = W(lin(Z['P'], q), at); r = Z90 @ lq(Z['Q'], q)
            if pv is not None: r.make_compatible(pv)
            pv = r; S.E.rotation_quaternion = r; S.E.keyframe_insert('location', frame=fr); S.E.keyframe_insert('rotation_quaternion', frame=fr); S.D.rotation_euler = (0, float(lin(Z['A'], q)), 0); S.D.keyframe_insert('rotation_euler', frame=fr)
# ---- the street, with one house of ours on it (its front wall is the simulated one)
class Set:
    def __init__(S):
        J.sky(40, 60, .115); g = np.random.default_rng(5); X0, Y0, _ = FM.HOME; S.g = g; wt = J.M_('paint_w', (.74, .73, .68), .7); am, t, b = mat('asph', rough=.8); t.links.new(ramp(t, noise(t, 1.1, 10., .62), [(.32, (.085, .083, .082)), (.7, (.155, .15, .148))]), b.inputs['Base Color']); lawn, t, b = mat('lawnm', rough=.95); t.links.new(ramp(t, noise(t, .3, 3., .5), [(.3, (.07, .15, .025)), (.7, (.16, .25, .05))]), b.inputs['Base Color']); near = lambda y, r: abs(y - Y0) < r
        boxes('lawn', [(0, 0, -.26)], [(3000, 3000, .5)], lawn); boxes('road', [(0, 0, -.25)], [(8.4, 1200, .505)], am); boxes('dash', [(0, y, .006) for y in np.arange(-200, 300, 4.)], [(.14, 1.9, .006)] * 125, wt); boxes('walk', [(s * 5.5, 0, -.13) for s in (-1, 1)], [(2.4, 1200, .30)] * 2, J.M_('walk', (.46, .44, .40), .9)); boxes('kerb', [(s * 4.26, 0, -.12) for s in (-1, 1)], [(.14, 1200, .31)] * 2, J.M_('kerb', (.62, .60, .55), .8))
        for x, hs in ((-17, (5.6, 9)), (-52, (7, 12)), (-92, (9, 18)), (-140, (12, 30))): J.houses(x, -70, 220, 1, g, hs=hs, skip=((Y0 - 6, Y0 + 6),) if x == -17 else ())
        J.houses(17, -70, 220, -1, g, hs=(5.6, 9)); J.houses(52, -70, 220, -1, g, hs=(7, 13))
        for y in np.arange(-65, 220, 10.):
            if not near(y, 7): J.tree((-9.6, y + g.uniform(-1.5, 1.5), 0), g.uniform(4.2, 6.6), g)
            if not 8 < y + 5 < 34: J.tree((9.6, y + 5 + g.uniform(-1.5, 1.5), 0), g.uniform(4.2, 6.6), g)
        for y in np.arange(-65, 220, 17.): J.tree((-38 + g.uniform(-3, 3), y, 0), g.uniform(5, 8), g)
        for s_ in (-1, 1): boxes('hedge', [(s_ * 11.9, y, .5) for y in np.arange(-70, 220, 12.) if s_ > 0 or not near(y, 9)], [(.9, 8.6, 1.0)] * sum(s_ > 0 or not near(y, 9) for y in np.arange(-70, 220, 12.)), J.M_('hedge', (.05, .14, .03), .9))
        J.hills(); S.room(); S.M = Machine(); S.Z = {k: load(k) for k in ('walk', 'fridge', 'bolt', 'wall', 'street', 'rip', 'sock')}; S.front(); S.rest()
    def at(S, o): o.data.transform(Matrix.Translation(FM.HOME) @ Matrix.Rotation(math.pi / 2, 4, 'Z')); return o
    def room(S):
        A = lambda n, c, z, m, b=0.: S.at(J.bx(n, c, z, m, b)); tl, t, b = mat('tile', rough=.18, coat=.5); p = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(nd(t, 'ShaderNodeNewGeometry').outputs['Position'], p.inputs[0]); f = lambda a, w: J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', a, w)), .035); t.links.new(J.mixc(t, J.mth(t, 'MAXIMUM', f(p.outputs[1], .15), f(p.outputs[2], .15)), (.48, .72, .72), (.80, .80, .77)), b.inputs['Base Color'])
        wall = J.M_('wallp', (.86, .78, .62), .85); fl = J.wood('floorw', (.36, .24, .14), (.47, .33, .20), 3., .45, planks=.16); cb = J.M_('cupb', (.10, .30, .42), .45); top = J.wood('worktop', (.33, .19, .09), (.46, .28, .14), 6., .35); alu = J.M_('alu', (.62, .62, .64), .28, metal=1.)
        A('fl', (.45, -.95, -.045), (3.4, 2.7, .09), fl); A('bk', (.45, .40, .75), (3.4, .1, 1.5), tl); A('bk2', (.45, .40, 3.05), (3.4, .1, 3.1), wall); A('sl', (-1.30, -.95, 2.3), (.1, 2.7, 4.6), wall); A('sr', (2.20, -.95, 2.3), (.1, 2.7, 4.6), wall); S.ce = A('ce', (.45, -.95, 2.80), (3.5, 2.7, .08), J.M_('ceil', (.85, .84, .80), .9))
        for x, w in ((-.80, .9), (.95, 1.2)):
            A('cb', (x, .05, .43), (w - .01, .56, .84), cb, .006); A('wt', (x, .035, .875), (w + .02, .64, .045), top, .006); k = 2; [A('dl', (x + (i - .5) * w / k, -.236, .45), (w / k - .03, .014, .72), cb, .005) for i in range(k)]; [A('hn', (x + (i - .5) * .18, -.255, .72), (.016, .022, .14), alu, .005) for i in range(k)]
        A('win', (1.15, .345, 1.75), (.9, .02, .8), J.M_('winl', (.75, .88, 1.), .3, emit=1.4)); [A('wf', c, z, J.M_('trim', (.80, .78, .72), .5), .004) for c, z in (((1.15, .33, 2.17), (1.02, .05, .07)), ((1.15, .33, 1.33), (1.02, .09, .07)), ((.67, .33, 1.75), (.07, .045, .77)), ((1.63, .33, 1.75), (.07, .045, .77)), ((1.15, .33, 1.75), (.04, .04, .8)))]
        A('shf', (-.72, .24, 1.55), (.9, .22, .03), top, .004); [S.at(lathe('btl', [(0, 0), (.045, 0), (.045, .16), (.02, .20), (.02, .235), (0, .235)], J.M_(f'bt{i}', c, .3, coat=.4), 28, (-1.02 + .15 * i, .23, 1.565))) for i, c in enumerate(((.85, .25, .05), (.10, .45, .75), (.90, .80, .15), (.20, .60, .30)))]; [S.at(J.bx('box', (-.36, .23, 1.665), (.15, .10, .20), J.M_('dbox', (.80, .10, .25), .5), .004))]
        S.at(lathe('pot', [(0, .90), (.06, .90), (.075, 1.02), (.07, 1.02), (.06, .93), (0, .93)], J.M_('potm', (.65, .28, .14), .8), 32, (1.35, .1, 0))); iv, f = J._ico(); S.at(mesh('plant', iv * [.12, .12, .15] * (1 + .25 * np.sin(iv @ np.array([[7, 3, 1], [2, 9, 4], [5, 1, 8.]])).sum(1)[:, None] * .5) + [1.35, .1, 1.14], f, J.M_('plantm', (.07, .24, .05), .8), True))
        S.lamps = []
        for loc, e, z in (((-1.0, -1.5, 2.6), 52, .35), ((1.6, -2.2, 2.4), 12, 1.2)): l = bpy.data.lights.new('l', 'AREA'); l.energy = e; l.size = z; l.color = (1, .94, .86); o = link(bpy.data.objects.new('l', l)); o.location = W(loc, FM.HOME); d = W((0, 0, .5), FM.HOME) - W(loc, FM.HOME); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); S.lamps.append(o)
    def front(S):      # the breakable timber wall, with a door and a window that ride on it
        wall = clad('hwall', (.84, .74, .55), (.80, .72, .58), (.42, .30, .20), .20); SIM['wall'] = dict(sp=.5); FM.SIMAT = FM.HOME; S.h = Shell('wall', [wall], .14, lambda c, k: np.tile([0., -1., 0.], (len(c), 1))); gl = J.M_('dkglass', (.012, .018, .025), .06, spec=1.); tr = J.M_('trim', (.80, .78, .72), .5); y = -2.3; S.h.attach([(-2.2, y - .09, 1.5), (2.75, y - .09, 1.5)], [(1.1, .05, 1.2), (.7, .05, 1.2)], gl); S.h.attach([(x + dx, y - .12, 1.5) for x, w in ((-2.2, 1.1), (2.75, .7)) for dx in (-w / 2 - .05, 0, w / 2 + .05)], [(.10 if q != 1 else .05, .09, 1.17) for _ in range(2) for q in range(3)], tr); S.h.attach([(x, y - .12, 1.5 + dz) for x, w in ((-2.2, 1.1), (2.75, .7)) for dz in (-.65, 0, .65)], [(w + .3 if q != 1 else w, .1, .12 if q != 1 else .05) for w in (1.1, .7) for q in range(3)], tr); S.h.attach([(1.62, y - .11, 1.03)], [(.92, .07, 2.02)], J.M_('dr0', (.50, .05, .03), .4, coat=.4)); S.h.attach([(1.62, y - .13, 2.10), (1.10, y - .13, 1.05), (2.14, y - .13, 1.05)], [(1.2, .13, .13), (.12, .13, 2.1), (.12, .13, 2.1)], tr); S.h.attach([(1.95, y - .17, 1.02)], [(.05, .06, .05)], J.M_('brass', (.80, .55, .15), .25, metal=1.))
        A = lambda n, c, z, m, b=0.: S.at(J.bx(n, c, z, m, b)); w2 = J.M_('hw2', (.80, .70, .52), .85); S.house = [A('s', (sx * 3.5, -.2, 1.4), (.14, 4.2, 2.8), w2) for sx in (-1, 1)] + [A('bk', (0, 1.95, 1.4), (7, .14, 2.8), w2), A('fl2', (0, -.2, 2.95), (7.3, 4.6, .3), tr), A('up', (0, -.2, 4.3), (7.1, 4.3, 2.5), w2)]; r = J.wood('tilew', (.30, .07, .035), (.46, .13, .06), 5., .7, planks=.32)
        v = np.array([(x, y_, z) for x in (-3.9, 3.9) for y_, z in ((-2.8, 5.45), (-.2, 7.3), (2.4, 5.45), (2.4, 5.25), (-.2, 7.1), (-2.8, 5.25))]); f = [(0, 1, 7, 6), (1, 2, 8, 7), (5, 11, 10, 4), (4, 10, 9, 3), (0, 6, 11, 5)]; S.house.append(S.at(mesh('rf', v, np.array(f), r))); S.house.append(S.at(mesh('gb', np.array([(x, y_, z) for x in (-3.55, 3.55) for y_, z in ((-2.35, 5.5), (-.2, 7.05), (1.95, 5.5))]), np.array([(0, 1, 2), (3, 5, 4)]), w2)))
        for x in (-2.2, 0., 2.2): S.house += [A('wn', (x, -2.38, 4.3), (1.1, .08, 1.3), gl)] + [A('wt', (x, -2.42, 4.3 + d), (1.4, .1, .12), tr) for d in (-.7, .7)] + [A('wt', (x + d, -2.42, 4.3), (w_, .09, 1.28), tr) for d, w_ in ((-.6, .1), (0, .05), (.6, .1))]
        S.at(J.bx('pth', (1.62, -6.6, -.0), (1.3, 8.4, .05), J.M_('walk', None))); S.at(J.bx('stp', (1.62, -2.7, .04), (1.5, .7, .10), J.M_('kerb', None)))
    def rest(S):
        fr = J.M_('fridge', (.55, .80, .72), .25, coat=.8); al = J.M_('alu', None); S.fr = [J.bx('f', (0, 0, 0), (.60, .62, 1.70), fr, .05, 5), J.bx('fs', (0, -.313, .35), (.605, .012, .014), J.M_('dkp', None)), J.bx('fh', (.23, -.345, .60), (.03, .04, .34), al, .01), J.bx('fh', (.23, -.345, .08), (.03, .04, .40), al, .01), J.bx('mg', (-.10, -.315, .55), (.09, .008, .11), J.M_('mag', (.95, .85, .2), .7)), J.bx('mg', (.03, -.315, .47), (.06, .008, .06), J.M_('mag2', (.85, .1, .2), .7))]; S.fe = link(bpy.data.objects.new('fre', None)); S.fe.rotation_mode = 'QUATERNION'; [setattr(o, 'parent', S.fe) for o in S.fr]
        S.bolts = []; A = lambda c, z, m: S.bolts.append(S.at(J.bx('br', c, z, m, .003)))
        for x in (-.33, .33):
            for y in (-.22, .22): A((x, y, .008), (.10, .09, .012), al); A((x + (.03 if x > 0 else -.03), y, .026), (.026, .026, .024), al)
        S.br = [J.bx('br', (sx * .305, y, -.36), (.012, .08, .13), al, .003) for sx in (-1, 1) for y in (-.22, .22)]; [setattr(o, 'parent', S.M.E) for o in S.br]
        gb = J.M_('binm', (.06, .30, .12), .55); lid = J.M_('binl', (.04, .20, .08), .5); rb = J.M_('rubk', None); S.bins = []
        for i in range(S.Z['street']['BP'].shape[1]):
            e = link(bpy.data.objects.new('be', None)); e.rotation_mode = 'QUATERNION'; v = np.array([(x * w, y * w, z) for z, w in ((-.50, .80), (.44, 1.)) for x, y in ((-.27, -.29), (.27, -.29), (.27, .29), (-.27, .29))]); b_ = mesh('bin', v, FACES if len(FACES) == 6 and False else np.array([(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]), gb if i % 3 else J.M_('binb', (.05, .16, .42), .55)); bev(b_, .025, 3); L = [b_, J.bx('lid', (0, -.02, .48), (.58, .62, .06), lid, .02), J.bx('lh', (0, .32, .43), (.46, .05, .05), lid, .015)]
            for x in (-.24, .24): q = lathe('bw', [(0, -.03), (.10, -.03), (.10, .03), (0, .03)], rb, 28); q.data.transform(Matrix.Translation((x, .25, -.42)) @ Matrix.Rotation(math.pi / 2, 4, 'Y')); L.append(q)
            for o in L: o.parent = e
            S.bins.append((e, L))
        SIM['rip'] = dict(sp=.05); S.rs = Shell('rip', [clad('enam2', (.86, .87, .88), (.42, .44, .46), (.5, .5, .5), rough=.28)] * 5, .006, lambda c, k: c - [0, 0, .62]); S.rs.attach([(.075, -.302, .965), (-.21, -.303, .965), (.175, -.309, .965), (.045, -.318, .965)], [(.40, .012, .085), (.135, .016, .085), (.13, .010, .05), (.05, .03, .05)], J.M_('dkp', None)); S.rs.box[-1] = (*S.rs.box[-1][:2], J.M_('dkp', None), []); x = S.rs.X0 - [0, 0, .62 + ZD]; S.rim = np.flatnonzero((x[:, 1] < -.29) & (np.hypot(x[:, 0], x[:, 2]) < .30)); S.sm = sockmat(); S.sk = None; S.man = person('man', J.M_('man', (.95, .50, .06), .6), (0, 0, 0), arm=(14, 14)); S.man.rotation_euler = (0, 0, math.pi / 2)
        S.free = link(bpy.data.objects.new('free', None)); S.free.rotation_mode = 'QUATERNION'
    def put(S, n, env, k, s, d, t, sp, at):
        M = S.M; Z = S.Z.get(k); inside = env == 'room'; [setattr(o, 'hide_render', not inside) for o in S.lamps]; vis = lambda L, on: [setattr(o, 'hide_render', not on) for o in L]; vis(S.house, not inside); vis([S.ce], False if inside else True); vis(S.fr, k == 'fridge'); vis(S.bolts, k == 'bolt'); vis(S.br, k == 'bolt'); M.show(False); [vis(L, k in ('street', 'rip', 'sky', 'sock')) for _, L in S.bins]; S.man.hide_render = n not in ('sky', 'sock', 'wall')
        S.man.location = W({'wall': (-2.6, -6.6, 0), 'sky': (-.9, -1.6, 0)}.get(n, (-.45, 1.5, 0)), at); [drop(o) for o in (S.sk, S.rs.o) if o]; S.sk = S.rs.o = None; [([drop(x) for x in b[3]], b[3].clear()) for b in S.rs.box]
        for o in M.dr: o.parent = M.D
        if inside or env == 'home':      # the front wall: whole until its own shot; left out when the camera stands where it is
            if inside:
                if S.h.o: drop(S.h.o); S.h.o = None; [([drop(x) for x in b[3]], b[3].clear()) for b in S.h.box]
            else: q = min(t * 120, len(Z['SX']) - 1.001); S.h.put(dict(SX=lin(Z['SX'], q), SV=lin(Z['SV'], q), sok=np.ones(len(S.h.T), bool)))
        if k in ('walk', 'fridge', 'bolt', 'wall', 'street'): M.put(k, Z, t, sp, at, k != 'wall')
        def key(e, P, Q, dt):
            pv = None
            for fr, h in ((2, -.5), (4, .5)):
                q = (t + h / FPS * sp) / dt; e.location = W(lin(P, q), at); r = Z90 @ lq(Q, q)
                if pv is not None: r.make_compatible(pv)
                pv = r; e.rotation_quaternion = r; e.keyframe_insert('location', frame=fr); e.keyframe_insert('rotation_quaternion', frame=fr)
        if k == 'fridge': key(S.fe, Z['FP'], Z['FQ'], float(Z['dt']))
        B = S.Z['street']
        for i, (e, L) in enumerate(S.bins):
            if k == 'street': key(e, B['BP'][:, i], B['BQ'][:, i], float(B['dt']))
            elif k in ('rip', 'sky', 'sock'): e.location = W(B['BP'][-1, i] - [B['P'][-1, 0] + 6, 0, 0], at); e.rotation_quaternion = Z90 @ Quaternion(B['BQ'][-1, i].tolist())
        if k in ('rip', 'sky'):
            R = S.Z['rip']; tt = max(0., t); q = min(tt / 1e-3, len(R['SX']) - 1.001); S.rs.sp = sp if t > 0 else 0.
            k == 'rip' and S.rs.put(dict(SX=lin(R['SX'], q), SV=lin(R['SV'], q), sok=np.ones(len(S.rs.T), bool)))
            for o in M.dr: o.parent = S.free; o.hide_render = False
            if k == 'rip':      # the door ring and glass keep to the steel round the hole (best rigid fit)
                pv = None; vis(M.parts[:2] + [M.hd], True)
                for fr, h in ((2, -.5), (4, .5)):
                    X = lin(R['SX'], max(0., t + h / FPS * sp) / 1e-3)[S.rim]; A = S.rs.X0[S.rim] - [0, 0, .62]; a, x = A.mean(0), X.mean(0); U, _, Vt = np.linalg.svd((A - a).T @ (X - x)); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))]); Ro = Vt.T @ D @ U.T; r = Z90 @ Matrix(Ro.tolist()).to_quaternion()
                    if pv is not None: r.make_compatible(pv)
                    pv = r; M.E.location = W(x - Ro @ a, at); M.E.rotation_quaternion = r; M.E.keyframe_insert('location', frame=fr); M.E.keyframe_insert('rotation_quaternion', frame=fr)
            pv = None
            for fr, h in ((2, -.5), (4, .5)):      # orientation follows the true spin; in the air it is far too fast to see
                u = max(0., t + h / FPS * sp) / 1e-3; S.free.location = W(lin(R['P'], u) - np.array(Quaternion(lq(R['Q'], u)).to_matrix()) @ np.zeros(3), at); r = Z90 @ lq(R['Q'], u)
                if pv is not None: r.make_compatible(pv)
                pv = r; S.free.rotation_quaternion = r; S.free.keyframe_insert('location', frame=fr); S.free.keyframe_insert('rotation_quaternion', frame=fr)
        if k == 'sock': vis(M.parts[:2] + [M.hd], True); r = Z90 @ Quaternion((0, 0, 1), 2.4) @ Quaternion((1, 0, 0), -math.pi / 2); M.E.rotation_quaternion = r; M.E.location = W((1.02, 1.05, .03), at) - np.array(r.to_matrix()) @ [0, -.30, ZD]
        if k == 'sock': Z = S.Z['sock']; dt = float(Z['dt']); q = t / dt; X = lin(Z['X'], q); V = (lin(Z['X'], q + 1) - lin(Z['X'], q - 1)) / 2 / dt; S.sk = o = mesh('sock', W(X, at), Z['T'], S.sm, True); attr(o, 'velocity', W(V, (0, 0, 0)), 'FLOAT_VECTOR'); attr(o, 'q', np.c_[Z['q'], np.zeros(len(X))], 'FLOAT_VECTOR'); so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = .006; su = o.modifiers.new('u', 'SUBSURF'); su.render_levels = 2; o.scale = (1, 1, 1)
W_ = W
def W(k, P):      # Shell asks with a simulation name; everything else gives the place
    if isinstance(k, str): return W_(P, FM.HOME if k == 'wall' else FM.ROAD)
    return W_(k, P)
def Wv(k, V): return W_(V, (0, 0, 0))
if __name__ == '__main__' and sys.argv[1] == 'dents': bpy.ops.wm.read_factory_settings(use_empty=True); M = Machine(); o = M.dents('street', load('street'), True)[-1]; np.savez('out/wm/dent.npz', V=M.V, off=o); print('deepest dent', np.linalg.norm(o, axis=1).max().round(3), 'mean', np.linalg.norm(o, axis=1).mean().round(4)); sys.exit()
if __name__ == '__main__':
    A = sys.argv; pct = int(A[2]) if len(A) > 2 else 60; spp = int(A[3]) if len(A) > 3 else 12; out = os.environ.get('OUT', 'out/wm/f') + '/'; os.makedirs(out, exist_ok=True); fr = range(FM.N) if A[1] == 'all' else [int(x) for x in A[1].split(',')]; S = None
    for f in fr:
        fn = f'{out}{f:04d}.jpg'
        if os.path.exists(fn): continue
        try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        if S is None: bpy.ops.wm.read_factory_settings(use_empty=True); getattr(J, 'MATS', {}).clear(); sc, co = setup(pct, spp, bounces=6, blur=.5); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.cycles.denoising_quality = 'FAST'; sc.cycles.transparent_max_bounces = 10; S = Set()
        t0 = time.time(); n, env, k, s, d, t, sp, _, at = FM.FR[f]; [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; S.put(n, env, k, s, d, t, sp, at)
        for q, kf in ((-.5, 2), (.5, 4)): aim(co, FM.cam(f, q), kf)
        for ob in bpy.data.objects:
            if ob.animation_data and ob.animation_data.action: [setattr(kp, 'interpolation', 'LINEAR') for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for kp in fc.keyframe_points]
        co.data.clip_start = .05; co.data.clip_end = 12000; sc.view_settings.exposure = -.3 if env == 'room' else 0.; sc.frame_set(3); x = fn + '.tmp.jpg'; r.filepath = x; bpy.ops.render.render(write_still=True); os.replace(x, fn); os.remove(fn + '.lock'); print(f, n, round(t, 3), round(time.time() - t0, 1), flush=True)
