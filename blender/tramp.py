# "What if you dropped a jumbo jet on a trampoline?" (#193): Blender sets around tramp_sim.py.
#   OUT=dir /home/user/blender-env/bin/python blender/tramp.py f0,f1,..|all PCT SPP
import sys, os, math, time; os.chdir('/home/user/what-if-shorts'); sys.path[:0] = ['blender', 'long/any-height', 'long/no-friction']
import numpy as np, bpy, bmesh; from bkit import *; import jsets as J; from mathutils import Matrix, Vector, Quaternion
import tramp_film as FM; from tramp_film import FPS
_s = open('blender/balloon.py').read(); exec(_s[_s.index('def attn('):_s.index('# ---- materials')])      # node helpers, rounder people
def lin(A, q): q = min(max(q, 0), len(A) - 1.001); i = int(q); return A[i] * (1 - q + i) + A[i + 1] * (q - i)
def qlerp(A, q): q = min(max(q, 0), len(A) - 1.001); i = int(q); a, b = A[i].astype(float), A[i + 1].astype(float); b = np.where((a * b).sum(-1, keepdims=True) < 0, -b, b); r = a * (1 - q + i) + b * (q - i); return r / np.linalg.norm(r, axis=-1, keepdims=True)
def qR(q): w, x, y, z = np.moveaxis(q, -1, 0); return np.stack([np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y)], -1), np.stack([2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x)], -1), np.stack([2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1)], -2)
def cagemat(name, col, cell, wire, rough=.6, em=0.):      # net: ropes with holes you can see through, in the mat's own coordinates
    m, t, b = mat(name, rough=rough); x = sep(t, attn(t, 'X0')); L = lambda a: J.mth(t, 'LESS_THAN', J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', a, cell)), wire); f = J.mth(t, 'MAXIMUM', L(x[0]), L(x[1])); b.inputs['Base Color'].default_value = (*col, 1); t.links.new(f, b.inputs['Alpha']); return m
class Tramp:
    def __init__(S, k, matm, col, legs):
        S.k = k; Z = FM.Zk(k); R, H, gap = float(Z['R']), float(Z['H']), float(Z['gap']); S.R, S.H, S.gap = R, H, gap; S.mm = matm; S.o = S.s = None; r = R * .021; st = J.M_('frm' + k, col, .3, metal=.0 if max(col) > .3 else .9, coat=.6); a = np.linspace(0, 2 * np.pi, 13)[:-1]
        S.fix = [lathe('frame', [(R + gap + r * math.cos(q), H + r * math.sin(q)) for q in a] + [(R + gap + r, H)], st, 160)]; n = legs; L = []
        for i in range(n):
            q = (i + .5) / n * 2 * np.pi; c = np.array([math.cos(q), math.sin(q), 0]); t = np.array([-c[1], c[0], 0]); o = R + gap
            for sg in (-1, 1): L.append((c * o + [0, 0, H] + t * sg * o * .15, c * o * 1.02 + t * sg * o * .10 + [0, 0, 0]))
            L.append((c * o * 1.02 - t * o * .115 + [0, 0, r * .8], c * o * 1.02 + t * o * .115 + [0, 0, r * .8]))
        V, F = [], []; m = 14
        for a_, b_ in L:
            d = (b_ - a_) / np.linalg.norm(b_ - a_); u = np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0]); u /= np.linalg.norm(u); w = np.cross(d, u); q = np.linspace(0, 2 * np.pi, m, endpoint=False)[:, None]; ring = r * .8 * (np.cos(q) * u + np.sin(q) * w); i = np.arange(m) + sum(len(x) for x in V); V.append(np.concatenate([a_ + ring, b_ + ring])); F.append(np.stack([i, np.roll(i, -1), np.roll(i, -1) + m, i + m], 1))
        S.fix.append(mesh('legs', np.concatenate(V), np.concatenate(F), st, True)); S.spm = J.M_('spring', (.70, .71, .74), .22, metal=1.)
        S.big = R > 50; c = 7; tn = 15 if not S.big else 9; S.u = np.linspace(0, 1, tn * 9); S.tn = tn; S.sr = gap * (.085 if not S.big else .06); S.wr = S.sr * .28
    def drop(S): [drop(o) for o in (S.o, S.s) if o]; S.o = S.s = None
    def show(S, on): [setattr(o, 'hide_render', not on) for o in S.fix]; on or S.drop()
    def coil(S, X, sok):
        Z = FM.Zk(S.k); A = Z['SA'].astype(float); B = X[Z['SN']].astype(float); B = np.where(sok[:, None], B, A - np.c_[A[:, :2] * .02, np.full(len(A), S.gap * .8)]); d = B - A; l = np.linalg.norm(d, axis=1)[:, None]; e = d / l; u = np.cross(e, [0, 0, 1.]); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(e, u); th = S.u * S.tn * 2 * np.pi; env = np.clip(np.minimum(S.u, 1 - S.u) * 14, .05, 1); C = A[:, None] + d[:, None] * S.u[None, :, None] + S.sr * env[None, :, None] * (np.cos(th)[None, :, None] * u[:, None] + np.sin(th)[None, :, None] * w[:, None]); T = np.gradient(C, axis=1); T /= np.linalg.norm(T, axis=2, keepdims=True); N1 = np.cross(T, e[:, None]); N1 /= np.linalg.norm(N1, axis=2, keepdims=True) + 1e-9; N2 = np.cross(T, N1); q = np.arange(5) / 5 * 2 * np.pi; V = (C[:, :, None] + S.wr * (np.cos(q)[None, None, :, None] * N1[:, :, None] + np.sin(q)[None, None, :, None] * N2[:, :, None]))
        return V.reshape(-1, 3)
    def put(S, t, sp):
        S.drop(); S.show(True); Z = FM.Zk(S.k); dt = float(Z['dt']); q = min(max(t, 0) / dt, len(Z['X']) - 1.01); X = lin(Z['X'], q); h = .5; V = (lin(Z['X'], q + h) - lin(Z['X'], q - h)) / (min(q + h, len(Z['X']) - 1.001) - max(q - h, 0)) / dt; ok = Z['ok'][int(q)]; o = S.o = mesh('mat', X, Z['T'][ok], S.mm, True); attr(o, 'velocity', V * sp, 'FLOAT_VECTOR'); attr(o, 'X0', Z['X0'], 'FLOAT_VECTOR')
        if not S.big: so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = S.R * .003
        sok = Z['sok'][int(q)]; P = S.coil(X, sok); P2 = S.coil(X + V * .002, sok); n, m = len(Z['SN']), len(S.u); i = np.arange(n * m * 5).reshape(n, m, 5); r = np.roll(i, -1, 2); S.s = mesh('springs', P, np.stack([i[:, :-1], r[:, :-1], r[:, 1:], i[:, 1:]], -1).reshape(-1, 4), S.spm, True); attr(S.s, 'velocity', (P2 - P) / .002 * sp, 'FLOAT_VECTOR')
class Thing:      # one rigid object on an empty
    def __init__(S, k, objs): S.k = k; S.L = objs; S.e = link(bpy.data.objects.new('e' + k, None)); S.e.rotation_mode = 'QUATERNION'; [setattr(o, 'parent', S.e) for o in objs]
    def show(S, on): [setattr(o, 'hide_render', not on) for o in S.L]
    def put(S, t, sp):
        S.show(True); Z = FM.Zk(S.k); dt = float(Z['dt']); pv = None
        for fr, h in ((2, -.5), (4, .5)):
            q = (t + h / FPS * sp) / dt; S.e.location = lin(Z['bp'][:, 0], q); r = Quaternion(qlerp(Z['bq'][:, 0], q).tolist())
            if pv is not None: r.make_compatible(pv)
            pv = r; S.e.rotation_quaternion = r; S.e.keyframe_insert('location', frame=fr); S.e.keyframe_insert('rotation_quaternion', frame=fr)
class Skin:      # elephant: points blended between the moving body parts
    def __init__(S):
        Q = np.load('out/tr/elephant_skin.npz'); S.Q = {k: Q[k] for k in Q.files}; m, t, b = mat('ele', rough=.85); n = rnoise(t, 1.2, 8.) if 'rnoise' in globals() else noise(t, 1.2, 8.); wr = nd(t, 'ShaderNodeTexVoronoi', i_Scale=16.); t.links.new(attn(t, 'X0'), wr.inputs['Vector']); t.links.new(ramp(t, n, [(.3, (.20, .185, .175)), (.7, (.33, .31, .295))]), b.inputs['Base Color']); bump(t, b, wr.outputs[0], .35, .02); S.m = m; S.tm = J.M_('ivory', (.86, .80, .66), .3, coat=.3); S.em = J.M_('eye', (.01, .01, .01), .08, coat=1.); S.L = []; S.b = S.Q['B']; S.w = S.Q['w'][..., None]
    def show(S, on): [drop(o) for o in S.L]; S.L = []
    def pose(S, q): Z = FM.Zk('elephant'); return qR(qlerp(Z['bq'], q)), lin(Z['bp'], q)
    def put(S, t, sp):
        S.show(False); dt = float(FM.Zk('elephant')['dt']); Q = S.Q; P = []
        for h in (-.02, 0, .02): R, p = S.pose((t + h) / dt); P.append((np.einsum('bij,vbj->vbi', R[S.b], Q['L']) + p[S.b]) * S.w)
        P = [x.sum(1) for x in P]; o = mesh('elephant', P[1], Q['F'], S.m, True); attr(o, 'velocity', (P[2] - P[0]) / .04 * sp, 'FLOAT_VECTOR'); attr(o, 'X0', Q['V'], 'FLOAT_VECTOR'); S.L.append(o); R, p = S.pose(t / dt); hd = int(Q['head']); g = lambda x: (x - Q['headp']) @ R[hd].T + p[hd]; R2, p2 = S.pose((t + .01) / dt); v = lambda x: ((x - Q['headp']) @ R2[hd].T + p2[hd] - g(x)) / .01 * sp
        for tk in Q['tusk'].reshape(-1, 2, 3):
            a, b = tk if tk[0][2] > tk[1][2] else tk[::-1]; n = 14; u = np.linspace(0, 1, n)[:, None]; c = a * (1 - u) + b * u + np.array([.28, 0, .16]) * (u - .35) * u; r = .062 * (1 - u ** 2.2) + .006; q = np.linspace(0, 2 * np.pi, 12, endpoint=False); x = (c[:, None] + r[:, None] * (np.cos(q)[:, None] * [0, 1, 0] + np.sin(q)[:, None] * np.array([.8, 0, .6]))).reshape(-1, 3); i = np.arange(n * 12).reshape(n, 12); w = np.roll(i, -1, 1); o = mesh('tusk', g(x), np.stack([i[:-1], w[:-1], w[1:], i[1:]], -1).reshape(-1, 4), S.tm, True); attr(o, 'velocity', v(x), 'FLOAT_VECTOR'); S.L.append(o)
        iv, f = ico(2)
        for sg in (-1, 1): x = iv * .045 + Q['headp'] + [.42, sg * .40, .20]; o = mesh('eye', g(x), f, S.em, True); attr(o, 'velocity', v(x), 'FLOAT_VECTOR'); S.L.append(o)
class Jet:      # the 747 of softjump.py; its wings follow the bending wing of the simulation
    def __init__(S):
        src = open('blender/softjump.py').read(); a = src.index('    def plane(M, blue):'); b = src.index('    def air():'); body = '\n'.join(l[4:] for l in src[a:b].split('\n')); ns = dict(globals(), M_=J.M_, boxes=boxes, lathe=lathe); h0 = src.index('def hexa('); exec(src[h0:src.index('def ramp_set(')], ns); exec(body, ns); before = set(bpy.data.objects)
        m, t, b = mat('livery', rough=.28, coat=.6); z = sep(t, attn(t, 'X0'))[2]; s = J.mth(t, 'LESS_THAN', J.mth(t, 'ABSOLUTE', J.mth(t, 'SUBTRACT', z, -.55)), .28); s2 = J.mth(t, 'LESS_THAN', z, -1.4); t.links.new(J.mixc(t, s2, J.mixc(t, s, (.82, .82, .80), (.02, .12, .42)), (.42, .44, .47)), b.inputs['Base Color']); ns['plane'](m, J.M_('blue', (.02, .12, .42), .3, coat=.6)); S.P = []
        Z = FM.Zk('jumbo'); S.nm = [str(x) for x in Z['names']]; S.b0 = Z['bp'][0].astype(float); R0 = qR(Z['bq'][0].astype(float)); S.rest = [(R0[0].T @ (S.b0[i] - S.b0[0])) for i in range(len(S.nm))]
        for o in set(bpy.data.objects) - before:
            if o.type != 'MESH': continue
            nm = o.name.split('.')[0]
            if nm in ('leg', 'pwh', 'nleg', 'nw'): drop(o); continue
            if nm in ('wing', 'wl'): bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm, edges=bm.edges, cuts=11, use_grid_fill=True); bm.to_mesh(o.data); bm.free()
            v = np.zeros(len(o.data.vertices) * 3, 'f4'); o.data.vertices.foreach_get('co', v); v = v.reshape(-1, 3); W4 = np.array(o.matrix_basis); v = v @ W4[:3, :3].T + W4[:3, 3]; o.matrix_basis = Matrix.Identity(4); x = np.stack([41.4 - v[:, 1], v[:, 0], v[:, 2] - 5.3], 1); attr(o, 'X0', x, 'FLOAT_VECTOR'); wing = nm in ('wing', 'wl', 'eng', 'fan', 'pyl'); y = x[:, 1] if nm in ('wing', 'wl') else np.full(len(x), x[:, 1].mean() if len(x) else 0.)
            if nm == 'pyl': y = x[:, 1]
            S.P.append((o, x, wing, y))
    def show(S, on): [setattr(o, 'hide_render', not on) for o, *_ in S.P]
    def pose(S, q, x, wing, y):
        Z = FM.Zk('jumbo'); R = qR(qlerp(Z['bq'], q)); p = lin(Z['bp'], q).astype(float); T = lambda i: (x - S.rest[i]) @ R[i].T + p[i]; o = T(0)
        if wing:
            for sd, sg in ((0, 1), (1, -1)):
                for k, at in ((0, 3.), (1, 13.), (2, 23.)): i = S.nm.index(f'w{sd}{k}'); a = np.clip((y * sg - at) / 3. + .5, 0, 1)[:, None]; o = o * (1 - a) + T(i) * a
        return o
    def put(S, t, sp):
        dt = float(FM.Zk('jumbo')['dt']); S.show(True)
        for o, x, wing, y in S.P: a, b, c = [S.pose((t + h) / dt, x, wing, y) for h in (-.03, 0, .03)]; setco(o, b); attr(o, 'velocity', (c - a) / .06 * sp, 'FLOAT_VECTOR')
def ball(): b = J.M_('bowl', (.012, .02, .10), .08, coat=1.); iv, f = ico(5); return [mesh('ball', iv * .109, f, b, True)] + [mesh('hole', ico(2)[0] * .013 + np.array(d) / np.linalg.norm(d) * .100, ico(2)[1], J.M_('hol', (.002, .002, .002), .9), True) for d in ((.3, -1, .9), (-.15, -1, 1.), (.1, -1, .45))]
def piano():
    w = J.M_('pblk', (.012, .010, .010), .10, coat=1.); g = J.M_('gold', (.80, .55, .15), .25, metal=1.); L = [J.bx('p', c, z, w, r) for c, z, r in (((0, .10, 0), (1.48, .36, 1.24), .02), ((0, .09, .635), (1.54, .42, .04), .012), ((0, -.24, -.02), (1.48, .36, .06), .012), ((-.71, -.24, .06), (.05, .36, .18), .015), ((.71, -.24, .06), (.05, .36, .18), .015), ((0, -.11, .085), (1.40, .05, .12), .008), ((-.68, -.36, -.32), (.07, .07, .58), .012), ((.68, -.36, -.32), (.07, .07, .58), .012), ((0, -.09, .36), (.80, .03, .30), .008), ((0, -.33, -.60), (1.44, .12, .05), .01))]
    L.append(J.bx('ky', (0, -.29, .022), (1.32, .22, .028), J.M_('ivk', (.88, .87, .82), .25, coat=.4), .003)); dk = J.M_('kgap', (.05, .05, .05), .6); n = 52; x = (np.arange(1, n) / n - .5) * 1.32; L.append(boxes('gp', [(q, -.29, .0355) for q in x], [(.0022, .22, .002)] * (n - 1), dk)); bl = [i for i in range(1, n) if i % 7 not in (2, 5)]; L.append(boxes('bk', [((i / n - .5) * 1.32, -.255, .043) for i in bl], [(.013, .135, .02)] * len(bl), J.M_('ebk', (.01, .01, .01), .2, coat=.6))); L += [J.bx('pd', (q, -.17, -.52), (.045, .18, .015), g, .004) for q in (-.12, 0, .12)]
    return [o for o in L if o]
def carr(): b = set(bpy.data.objects); J.car(0, 0, 0, z=0.); L = [o for o in bpy.data.objects if o not in b]; return L
class Set:
    def __init__(S):
        S.env = None; S.C = {}; g = np.random.default_rng(6)
        for nm, fn in (('garden', S.garden), ('field', S.field), ('city', S.city)):
            before = set(bpy.data.objects); fn(np.random.default_rng(6)); c = bpy.data.collections.new(nm); bpy.context.scene.collection.children.link(c); S.C[nm] = c
            for o in set(bpy.data.objects) - before: [u.objects.unlink(o) for u in list(o.users_collection) if u == bpy.context.scene.collection]; len(o.users_collection) or c.objects.link(o)
        blk = lambda n, sc, a, b_: S.weave(n, sc, a, b_); m1 = S.weave('matg', .03, (.012, .012, .014), (.035, .035, .04)); m2 = S.weave('mats', .09, (.55, .11, .01), (.80, .22, .02)); m3 = cagemat('net', (.02, .10, .45), 1.6, .42)
        S.T = {}; cols = dict(ball=(m1, (.03, .16, .60), 6), piano=(m1, (.03, .16, .60), 6), car=(m2, (.55, .57, .60), 9), elephant=(m2, (.55, .57, .60), 9), jumbo=(m3, (.85, .62, .03), 20)); S.T = {k: Tramp(k, *v) for k, v in cols.items()}; S.O = dict(ball=Thing('ball', ball()), piano=Thing('piano', piano()), car=Thing('car', carr()), elephant=Skin(), jumbo=Jet()); S.man = person('man', J.M_('man', (.95, .50, .06), .6), (0, 0, 0), arm=(14, 14))
    def weave(S, name, c, a, b_): m, t, b = mat(name, rough=.55); x = sep(t, attn(t, 'X0')); f = lambda q: J.mth(t, 'FRACT', J.mth(t, 'DIVIDE', q, c)); s = J.mth(t, 'LESS_THAN', J.mth(t, 'ABSOLUTE', J.mth(t, 'SUBTRACT', f(x[0]), f(x[1]))), .5); t.links.new(J.mixc(t, s, a, b_), b.inputs['Base Color']); return m
    def lawn(S, sc=.3): m, t, b = mat('lawn' + str(sc), rough=.95); t.links.new(ramp(t, noise(t, sc, 6., .55), [(.3, (.07, .15, .025)), (.7, (.16, .25, .05))]), b.inputs['Base Color']); return m
    def garden(S, g):
        boxes('lw', [(0, 0, -.25)], [(3000, 3000, .5)], S.lawn(.6)); f = J.wood('fence', (.30, .17, .09), (.44, .27, .15), 4., .8, planks=.16); boxes('fc', [(0, 7.5, .95), (-9.5, 0, .95), (9.5, 0, .95)], [(19, .06, 1.9), (.06, 15, 1.9), (.06, 15, 1.9)], f); boxes('fp', [(x, 7.42, 1.0) for x in np.arange(-9.5, 9.6, 1.9)], [(.12, .12, 2.1)] * 11, f)
        g2 = np.random.default_rng(3); J.houses(-19, -40, 60, 1, g2, hs=(5.6, 8)); J.houses(19, -40, 60, -1, g2, hs=(5.6, 8)); boxes('hs', [(0, 21, 2.9)], [(15, 8, 5.8)], J.M_('hw2', (.80, .70, .52), .85)); r = J.wood('tilew', (.30, .07, .035), (.46, .13, .06), 5., .7, planks=.32); mesh('rf', np.array([(x, y, z) for x in (-8, 8) for y, z in ((16.6, 5.7), (21, 8.4), (25.4, 5.7))]), np.array([(0, 3, 4, 1), (1, 4, 5, 2), (0, 1, 2, 2), (3, 5, 4, 4)][:2]), r); mesh('gb', np.array([(x, y, z) for x in (-7.5, 7.5) for y, z in ((17, 5.8), (21, 8.2), (25, 5.8))]), np.array([(0, 2, 1), (3, 4, 5)]), J.M_('hw2', None)); gl = J.M_('dkglass', (.012, .018, .025), .06, spec=1.); tr = J.M_('trim', (.80, .78, .72), .5)
        W = [(x, 16.98, z) for x in (-5, -1.7, 1.7, 5) for z in (1.6, 4.3)]; boxes('w', W, [(1.3, .1, 1.35)] * 8, gl); boxes('wt', [(x, 16.93, z + e) for x, _, z in W for e in (-.72, .72)], [(1.6, .12, .12)] * 16, tr); boxes('wu', [(x + e, 16.93, z) for x, _, z in W for e in (-.7, 0, .7)], [(.1 if e else .05, .11, 1.3) for _ in W for e in (1, 0, 1)], tr)
        [J.tree((x, y, 0), h, g) for x, y, h in ((-7.6, 9.6, 5.5), (6.8, 10.2, 6.5), (-12, 4, 6), (12, 2, 5.5), (0, 33, 9), (-9, 34, 8), (9, 36, 9), (2.5, 12, 4.5))]; J.hills()
    def field(S, g):
        boxes('lw', [(0, 0, -.25)], [(3000, 3000, .5)], S.lawn(.25)); g2 = np.random.default_rng(8)
        for x, s in ((-34, 1), (34, -1)): J.houses(x, -50, 60, s, g2, hs=(6, 10))
        [boxes('bh', [(x, 45, h / 2)], [(9.6, 9, h)], J.M_(f'bh{i % 5}', c, .85)) for i, (x, h, c) in enumerate(zip(np.arange(-45, 46, 9.8), (7, 9, 6.5, 8, 10, 7, 9, 6.6, 8.4, 7.2), [(.62, .28, .20), (.75, .62, .42), (.45, .52, .60), (.70, .45, .45), (.55, .60, .50)] * 2))]; gl = J.M_('dkglass', None); boxes('bw', [(x + e, 40.45, z) for x in np.arange(-45, 46, 9.8) for e in (-3, 0, 3) for z in (1.8, 4.6)], [(1.3, .1, 1.5)] * 60, gl); boxes('bt', [(x + e, 40.4, z - .85) for x in np.arange(-45, 46, 9.8) for e in (-3, 0, 3) for z in (1.8, 4.6)], [(1.6, .2, .14)] * 60, J.M_('trim', None))
        [J.tree((x, 26 + g.uniform(-3, 3), 0), g.uniform(5, 8), g) for x in np.arange(-26, 27, 8.6)]; [J.tree((s * (25 + g.uniform(-2, 2)), y, 0), g.uniform(5, 8), g) for s in (-1, 1) for y in np.arange(-30, 24, 11.)]; J.hills()
    def city(S, g):
        boxes('lw', [(0, 0, -.25)], [(9000, 9000, .5)], S.lawn(.05)); am = J.M_('asphc', (.13, .128, .125), .85); boxes('rd', [(0, -330, .02), (330, 0, .02), (-330, 0, .02), (0, 330, .02)], [(3000, 16, .1), (16, 3000, .1), (16, 3000, .1), (3000, 16, .1)], am); J.far(g, 260, 1500, 950, (14, 75), name='cfar', clear=lambda x, y: abs(abs(x) - 330) < 26 or abs(abs(y) - 330) < 26); [J.tree((r * math.cos(q), r * math.sin(q), 0), g.uniform(8, 14), g) for q, r in zip(np.arange(0, 6.28, .06), g.uniform(120, 215, 105)) if not -1.5 < (q - 6.2832 if q > 3.1416 else q) < -.35]; J.hills()
        cp = [J.M_(f'cp{i}', c, .3, coat=.6) for i, c in enumerate([(.6, .04, .03), (.75, .75, .73), (.03, .10, .35), (.45, .47, .5)])]; P = [(r * math.cos(q), r * math.sin(q)) for q, r in zip(g.uniform(0, 6.28, 120), g.uniform(96, 108, 120))]; [boxes('pk', [(x, y, z) for x, y in P[i::4] for z in (.75, 1.3)], [s for _ in P[i::4] for s in ((4.3, 1.75, .8), (2.2, 1.5, .5))], cp[i]) for i in range(4)]
    def put(S, n, env, k, s, d, t, sp):
        for nm, c in S.C.items(): c.hide_render = nm != env
        for q in S.T: S.T[q].show(False); S.O[q].show(False)
        S.T[k].put(t, sp); S.O[k].put(t, sp); S.man.location = dict(ball=(-2.75, .9, 0), piano=(3.0, 1.0, 0), car=(-7.6, -1.5, 0), elephant=(6.6, -3.2, 0), under=(0, 0, 0)).get(n, (0, 0, 0)); S.man.rotation_euler = (0, 0, dict(under=.3).get(n, 0))
if __name__ == '__main__':
    A = sys.argv; pct = int(A[2]) if len(A) > 2 else 60; spp = int(A[3]) if len(A) > 3 else 12; out = os.environ.get('OUT', 'out/tr/f') + '/'; os.makedirs(out, exist_ok=True); fr = range(FM.N) if A[1] == 'all' else [int(x) for x in A[1].split(',')]; S = None
    for f in fr:
        fn = f'{out}{f:04d}.jpg'
        if os.path.exists(fn): continue
        try: os.close(os.open(fn + '.lock', os.O_CREAT | os.O_EXCL))
        except FileExistsError: continue
        if S is None: bpy.ops.wm.read_factory_settings(use_empty=True); getattr(J, 'MATS', {}).clear(); sc, co = setup(pct, spp, bounces=6, blur=.5); r = sc.render; r.image_settings.media_type = 'IMAGE'; r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 97; sc.view_layers[0].use_pass_z = False; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Punchy'; sc.cycles.denoising_quality = 'FAST'; sc.cycles.transparent_max_bounces = 24; J.sky(38, 150, .11); S = Set()
        t0 = time.time(); n, env, k, s, d, t, sp, _ = FM.FR[f]; [o.animation_data_clear() for o in bpy.data.objects if o.animation_data]; S.put(n, env, k, s, d, t, sp)
        for q, kf in ((-.5, 2), (.5, 4)): aim(co, FM.cam(f, q), kf)
        for ob in bpy.data.objects:
            if ob.animation_data and ob.animation_data.action: [setattr(kp, 'interpolation', 'LINEAR') for fc in ob.animation_data.action.layers[0].strips[0].channelbags[0].fcurves for kp in fc.keyframe_points]
        co.data.clip_start = .05; co.data.clip_end = 12000; sc.view_settings.exposure = (.3 + 1.7 * FM.sm((s - .6) / 1.2) * (1 - FM.sm((s - 2.7) / 1.2))) if n == 'under' else 0.; [setattr(q, 'sun_size', math.radians(float(os.environ.get('SUNA', 40)) if n == 'under' else 1.2)) for q in sc.world.node_tree.nodes if q.bl_idname == 'ShaderNodeTexSky']; sc.frame_set(3); x = fn + '.tmp.jpg'; r.filepath = x; bpy.ops.render.render(write_still=True); os.replace(x, fn); os.remove(fn + '.lock'); print(f, n, round(t, 3), round(time.time() - t0, 1), flush=True)
