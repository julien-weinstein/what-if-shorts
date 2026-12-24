# Renderer kit for the no-friction long-form: draws the recorded physics (out/nf/*.npz) with Blender Cycles, 16:9. Bodies are real objects moved per frame (fast, exact motion blur).
import sys, os, math, time; R = '/home/user/what-if-shorts/'; sys.path[:0] = [R + 'blender', R + 'long/no-friction']; os.chdir(R)
from bkit import *; from phys import P; from mathutils import Quaternion, Matrix; import skimage.measure as sk
# ---- smooth person: skin wrapped once round the capsules, then bent by the bodies (linear blend skinning)
_S = {}
def skin():
    if 'v' in _S: return _S
    names = list(P); org0 = np.array([P[k][1] for k in names], float); B_ = [np.eye(4) for _ in names]     # wrap the skin in a star pose (arms and legs apart) so nothing fuses, then undo it
    def turn(i, c, a): m = np.eye(4); ca, sa = math.cos(a), math.sin(a); m[:3, :3] = [[ca, 0, sa], [0, 1, 0], [-sa, 0, ca]]; m[:3, 3] = c - m[:3, :3] @ c; B_[i] = m
    for k, sd in (('L', 1), ('R', -1)):
        for part, j, a in (('arm', 'arm', 62), ('fore', 'arm', 62), ('leg', 'leg', 13), ('shin', 'leg', 13), ('foot', 'leg', 13)): turn(names.index(part + k), org0[names.index(j + k)], math.radians(a * sd))
    ap = lambda i, p: B_[i][:3, :3] @ np.array(p, float) + B_[i][:3, 3]
    caps = [(i, ap(i, p), ap(i, q), r) for i, k in enumerate(names) for p, q, r in P[k][2]]; org = np.array([ap(i, org0[i]) for i in range(len(names))])
    def dist(X):   # signed distance to every part
        D = np.full((len(names), len(X)), 9.)
        for i, p, q, r in caps: u = q - p; t = np.clip(((X - p) @ u) / max(u @ u, 1e-9), 0, 1); D[i] = np.minimum(D[i], np.linalg.norm(X - p - t[:, None] * u, axis=1) - r)
        return D
    h = .0125; lo = np.array([-.86, -.22, -.03]); n = np.array([138, 40, 148]); g = np.stack(np.meshgrid(*[lo[a] + h * np.arange(n[a]) for a in range(3)], indexing='ij'), -1).reshape(-1, 3); D = dist(g)
    # smooth union, but arms and legs only melt into their neighbours
    k = .022; f = -k * np.log(np.exp(-np.clip(D, -1, 1) / k).sum(0)); v, fc, *_ = sk.marching_cubes(f.reshape(n), 0, spacing=(h,) * 3); v = v + lo; fc = fc[:, ::-1]
    W = np.exp(-dist(v) / .016); par = [names.index(P[k_][0]) if P[k_][0] else -1 for k_ in names]; top = W.argmax(0)
    ok = np.zeros_like(W, bool)
    for i in range(len(names)):
        for j in range(len(names)): ok[i, top == j] |= (i == j) or par[i] == j or par[j] == i
    W = W * ok; W /= W.sum(0); inv = [np.linalg.inv(b) for b in B_]; rest = sum(W[i][:, None] * (v @ inv[i][:3, :3].T + inv[i][:3, 3]) for i in range(len(names))); isarm = W[[names.index(q) for q in ('armL', 'foreL', 'armR', 'foreR')]].sum(0)
    _S.update(v=v, f=fc, W=W, org=org, names=names, inv=np.array([b[:3, :3] for b in inv]), rest=rest, arm=isarm); return _S
def qmat(q): w, x, y, z = np.moveaxis(np.asarray(q, float), -1, 0); return np.stack([1 - 2 * (y * y + z * z), 2 * (x * y - w * z), 2 * (x * z + w * y), 2 * (x * y + w * z), 1 - 2 * (x * x + z * z), 2 * (y * z - w * x), 2 * (x * z - w * y), 2 * (y * z + w * x), 1 - 2 * (x * x + y * y)], -1).reshape(*np.shape(q)[:-1], 3, 3)
def pmat(name, shirt=(.80, .10, .04), pants=(.035, .06, .16), skinc=(.62, .36, .22), shoes=(.75, .75, .72)):
    m, t, b = mat(name, rough=.55); rs = nd(t, 'ShaderNodeAttribute', attribute_name='rest'); x = nd(t, 'ShaderNodeSeparateXYZ'); t.links.new(rs.outputs['Vector'], x.inputs[0]); L = t.links.new
    def step(sock, at): q = nd(t, 'ShaderNodeMath', operation='GREATER_THAN'); L(sock, q.inputs[0]); q.inputs[1].default_value = at; return q.outputs[0]
    def mix(fac, a, c): q = nd(t, 'ShaderNodeMix', data_type='RGBA'); L(fac, q.inputs[0]); [L(s, q.inputs[i]) if not isinstance(s, tuple) else setattr(q.inputs[i], 'default_value', (*s, 1)) for i, s in ((6, a), (7, c))]; return q.outputs[2]
    arm = step(nd(t, 'ShaderNodeAttribute', attribute_name='arm').outputs['Fac'], .5); z = x.outputs[2]
    body = mix(step(z, .085), shoes, pants); body = mix(step(z, .955), body, shirt); body = mix(step(z, 1.475), body, skinc); arms = mix(step(z, 1.10), skinc, shirt); L(mix(arm, body, arms), b.inputs['Base Color']); return m
class Man:
    def __init__(s, pre, m): S = skin(); s.S = S; s.pre = pre; s.o = mesh(pre, S['v'], S['f'], m, True); attr(s.o, 'rest', S['rest'], 'FLOAT_VECTOR'); attr(s.o, 'arm', S['arm']); s.ix = None
    def verts(s, rec, t):
        S = s.S; s.ix = s.ix or [rec.ix[s.pre + n] for n in S['names']]; X, Q = rec.at(t, s.ix); R_ = qmat(Q); R_ = R_ @ S['inv']; Y = np.einsum('kij,nkj->nki', R_, S['v'][:, None] - S['org'][None]) + X[None]; return np.einsum('kn,nki->ni', S['W'], Y)
    def put(s, rec, t, h=1 / 240): a, b = s.verts(rec, t), s.verts(rec, t + h); setco(s.o, a); attr(s.o, 'velocity', (b - a) / h * SPEED[0] / FPS[0] * FPS[0], 'FLOAT_VECTOR')
FPS = [24]; SPEED = [1.]
class Take:   # one recorded simulation
    def __init__(s, name):
        z = np.load(R + 'out/nf/' + name + '.npz', allow_pickle=True); s.X, s.Q, s.fps = z['X'], z['Q'], float(z['fps']); s.z = z; s.ix = {n: i for i, n in enumerate(z['names'])}; s.n = len(s.X)
    def at(s, t, ix=slice(None)):
        f = np.clip(t * s.fps, 0, s.n - 1.001); i = int(f); u = f - i; q0, q1 = s.Q[i][ix], s.Q[i + 1][ix]; q1 = np.where((q0 * q1).sum(-1, keepdims=True) < 0, -q1, q1); q = q0 * (1 - u) + q1 * u; return s.X[i][ix] * (1 - u) + s.X[i + 1][ix] * u, q / np.linalg.norm(q, axis=-1, keepdims=True)
class Obj:    # a rigid body drawn by one or more meshes built round the body's origin
    def __init__(s, body, obs): s.b, s.obs = body, obs
    def key(s, rec, t, fr):
        x, q = rec.at(t, [rec.ix[s.b]])
        for o in s.obs: o.rotation_mode = 'QUATERNION'; o.location = x[0]; o.rotation_quaternion = q[0]; o.keyframe_insert('location', frame=fr); o.keyframe_insert('rotation_quaternion', frame=fr)
def wide(pct, spp, **k): sc, co = setup(pct, spp, **k); sc.render.resolution_x, sc.render.resolution_y = 1920, 1080; sc.render.fps = 24; return sc, co
