"""Our own lightsaber grip: a plain machined tube with ribs, a brass ring and a green crystal window; and the two gloved hands that hold it. The blade leaves it along +z at the origin."""
import math, numpy as np, bpy; from bkit import *; from mathutils import Vector, Matrix
U = lambda v: np.asarray(v, float) / np.linalg.norm(v)
def capsule(a, b, r, r2=None, n=14):
    a, b = np.asarray(a, float), np.asarray(b, float); r2 = r if r2 is None else r2; d = U(b - a); x = U(np.cross(d, [0, 0, 1.] if abs(d[2]) < .9 else [1., 0, 0])); y = np.cross(d, x); R = []
    for c, q, S in ((a, r, np.linspace(-90, 0, 5)), (b, r2, np.linspace(0, 90, 5))):
        for s in S: h = math.radians(s); R.append([c + d * q * math.sin(h) + (x * math.cos(w) + y * math.sin(w)) * q * max(.02, math.cos(h)) for w in np.linspace(0, 2 * math.pi, n, endpoint=False)])
    R = np.array(R); i = np.arange(len(R) * n).reshape(len(R), n); F = [(i[j, k], i[j, (k + 1) % n], i[j + 1, (k + 1) % n], i[j + 1, k]) for j in range(len(R) - 1) for k in range(n)]; return R.reshape(-1, 3), F
def hand(at, side, gm):      # a fist round the grip at height `at` (negative), arm leaving towards the holder (-y) and outwards
    V, F = [], []; R = .0205
    def add(a, b, r, r2=None): v, f = capsule(a, b, r, r2); o = sum(len(q) for q in V); V.append(v); F.extend([tuple(x + o for x in q) for q in f])
    P = lambda deg, rad, z: np.array([side * math.cos(math.radians(deg)) * rad, math.sin(math.radians(deg)) * rad, z])
    for k in range(4):      # fingers: three joints wrapped round the front
        z = at + .032 - .0215 * k; q = R + .0105; A = [P(-20, q + .010, z + .004), P(48, q + .002, z + .001), P(112, q, z), P(168, q - .001, z - .001)]; r = .0112 - .0006 * abs(k - 1)
        for a, b in zip(A[:-1], A[1:]): add(a, b, r)
    T = [P(-64, R + .020, at + .022), P(-116, R + .012, at + .046), P(-176, R + .010, at + .052)]; add(T[0], T[1], .0145, .0125); add(T[1], T[2], .0125, .0105)
    add(P(-28, R + .019, at + .026), P(-28, R + .019, at - .034), .019); add(P(-52, R + .026, at + .024), P(-50, R + .026, at - .030), .021); add(P(-76, R + .020, at + .016), P(-72, R + .020, at - .026), .018)      # back of the hand
    w = np.array([side * .052, -.060, at - .016]); e = np.array([side * .17, -.33, at - .16]); add(P(-50, R + .028, at - .004), w, .029, .030); m = mesh('glove', np.concatenate(V), F, gm, True); q = m.modifiers.new('r', 'REMESH'); q.mode = 'VOXEL'; q.voxel_size = .0032; q = m.modifiers.new('s', 'SMOOTH'); q.iterations = 5; q.factor = .6
    V, F = [], []; d = U(e - w); add(w + d * .004, w + d * .05, .036, .040); add(w + d * .05, e, .040, .056); s = mesh('sleeve', np.concatenate(V), F, SLV[0], True); return [m, s]
SLV = [None]
class Hilt:
    def __init__(S, gloves=True, scale=1.):
        st = mat('hsteel', (.55, .56, .58), .24, 1.)[0]; bl = mat('hblack', (.018, .018, .020), .45)[0]; br = mat('hbrass', (.72, .46, .14), .25, 1.)[0]; em, t, b = mat('hcry', (0, 0, 0), .3, emit=6.); b.inputs['Emission Color'].default_value = (.1, 1., .25, 1); R = .0195; L = .285
        o = [lathe('grip', [(0, -L), (.016, -L), (.020, -L + .006), (.020, -L + .030), (.0175, -L + .034), (.0175, -.075), (.0205, -.070), (.0205, -.045), (.0175, -.041), (.0175, -.028), (.0235, -.018), (.0235, -.002), (.0200, .0), (.0155, -.004), (.0155, -.03), (0, -.03)], st, 48), *[lathe(f'rib{k}', [(.0172, z), (.0200, z + .002), (.0200, z + .0085), (.0172, z + .0105)], bl, 48) for k, z in enumerate(np.arange(-.245, -.085, .0135))], lathe('ring', [(.0204, -.062), (.0222, -.060), (.0222, -.054), (.0204, -.052)], br, 48), lathe('ring2', [(.0174, -.040), (.0188, -.038), (.0188, -.032), (.0174, -.030)], br, 48), lathe('end', [(.0198, -L + .010), (.0212, -L + .012), (.0212, -L + .022), (.0198, -L + .024)], br, 48)]
        bx_ = boxes('switch', [(0, -.0195, -.058)], [(.009, .006, .018)], em); o.append(bx_); SLV[0] = mat('sleeve', (.035, .037, .042), .9, spec=.2)[0]; gm, t, b = mat('gloveb', (.030, .020, .014), .5, spec=.45); bump(t, b, nd(t, 'ShaderNodeTexNoise', i_Scale=420., i_Detail=3.).outputs[0], .25, .0006)
        if gloves: o += hand(-.118, 1, gm) + hand(-.212, -1, gm)
        S.E = link(bpy.data.objects.new('hilt', None)); S.E.rotation_mode = 'QUATERNION'; S.E.scale = (scale,) * 3
        for q in o: q.parent = S.E
        S.o = o
    def put(S, p, d, n, eye):      # z along the blade; the holder's side (-y) towards the eye
        z = U(d); y = np.asarray(p, float) - np.asarray(eye, float) + [0, 0, .62]; y = y - z * (y @ z); y = U(y); x = np.cross(y, z); S.E.location = tuple(p); S.E.rotation_quaternion = Matrix(np.stack([x, y, z], 1).tolist()).to_quaternion()
