"""#196: the two crashes, on build.py.   python cola_crash.py shed|land OUT    (frame numbers follow path.npy of cola_sim 'big' and 'house')"""
import sys, os, math, time; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]; import numpy as np, build as B, cola_sim as C, warp as wp
SHED = (24.6, -1.0); DECK = .33
def shift(K, n0, d, turn=0.):
    a = math.radians(turn); R = np.array([[math.cos(a), -math.sin(a), 0], [math.sin(a), math.cos(a), 0], [0, 0, 1]])
    for i in range(n0, len(K.X)): K.X[i] = R @ K.X[i] + d; K.Q[i] = R @ K.Q[i]
    K.J = [(j[0], j[1], None if j[2] is None else R @ j[2] + d, *j[3:]) if j[0] >= n0 else j for j in K.J]
def raft(K, z, half, n):      # deck of boards on beams, bottles hanging under it: z = height of the bottles' mouths
    for y in np.linspace(-half[1] + .1, half[1] - .1, 14): K.plank((-half[0], y, z + DECK + .05), (half[0], y, z + DECK + .05), .10, .05, (0, 1, 0), 'stud', 2.4)
    for x in np.arange(-half[0] + .1, half[0], .25): K.plank((x, -half[1], z + DECK + .115), (x, half[1], z + DECK + .115), .24, .025, (0, 0, 1), 'floor', 1.6)
def shed(out):
    P = C.path('big'); f0 = int(np.argmax(P[:, 0] > SHED[0] - 9.)); s = 8.; L, R = .33 * s, .055 * s; K = B.Kit(3); B.house(K, 4.2, 3.2, 2.0, shed=True, pitch=30, inside=False); shift(K, 0, np.array([*SHED, .03]), 90.); ns = len(K.X)
    K.box((SHED[0] + .3, SHED[1] + .5, .45), (.5, .9, .85), 'white'); [K.box((SHED[0] - 1.2 + .5 * i, SHED[1] - 1.0, .3), (.4, .4, .5), 'soft') for i in range(4)]; [K.plank((SHED[0] + 1.3, SHED[1] - .8 + .3 * i, .05), (SHED[0] + 1.45, SHED[1] - .8 + .3 * i, 1.6), .05, .04, (1, 0, 0), 'stud', .9) for i in range(5)]
    p, q, v, w, m = P[f0][:3], P[f0][3:7], P[f0][7:10], P[f0][10:13], P[f0][13]; ax = C.rot(q, np.array([0, 0, 1.])); b = B.cyl(K, p, R * .92, L, ax, 1.); A = K.arrays(); ok = (A['ja'] != b) & (A['jb'] != b); [A.__setitem__(k, A[k][ok]) for k in ('ja', 'jb', 'jp', 'js')]; M = m + .048 * s ** 3; A['M'][b] = M; A['I'][b] = [M * R * R / 2, M * L * L / 12, M * L * L / 12]
    k = A['so'] == b; keep = ~k | (np.hypot(A['s'][:, 1], A['s'][:, 2]) < R * .96); [A.__setitem__(u, A[u][keep]) for u in ('s', 'so', 'w')]; W = B.World(A); W.settle(.3); V = W.v.numpy(); V[b] = v; W.v.assign(V); Y = W.w.numpy(); Y[b] = w; W.w.assign(Y); X = W.x.numpy(); X[b] = p; W.x.assign(X); H = C.history(s, 1 / 1200); at = [f0 / 30]; e = np.zeros((W.n, 3), 'f4'); mr = np.full(W.n, A['M'].astype('f4')) if False else A['M'].astype('f4').copy()
    def act(S, t):
        i = int((at[0] + t - C.S['big']['wait']) * 1200); F = H[i, 0] if i < len(H) else 0.; a = B.wp.quat_rotate(wp.quat(*map(float, S.q.numpy()[b])), wp.vec3(1., 0., 0.)) if F else (0, 0, 0); e[b] = np.array(a) * F; S.ext.assign(e)
    run(W, A, out, f0, 100, act, b)
def land(out):
    c = C.S['house']; P = C.path('house', 40); h = 0; full = []; z0 = c['z']
    f1 = 60 + int(np.argmax(P[60:, 2] < 5.)); K = B.Kit(5); B.house(K, 8.4, 7.0, 2.7, z0=0.); shift(K, 0, np.array([0, 0, DECK + .14])); nh = len(K.X); raft(K, 0., c['half'], c['n']); g = np.stack(np.meshgrid(np.arange(-c['half'][0] + .06, c['half'][0], .1035), np.arange(-c['half'][1] + .06, c['half'][1], .1035), indexing='ij'), -1).reshape(-1, 2); nb0 = len(K.X); r = np.random.default_rng(2); g = g[r.permutation(len(g))[:9000]]
    for x, y in g: K.part([(-.05, 0), (.05, 0), (.05, .31), (-.05, .31)], .1, (x, y, .005), (1, 0, 0), (0, 0, 1), 'body')
    A = K.arrays(); A['M'][nb0:] = .06 * c['n'] / len(g); A['I'][nb0:] = np.maximum(A['I'][nb0:], .002); p, q, v, w = P[f1][:3], P[f1][3:7], P[f1][7:10], P[f1][10:13]; print('parts', len(A['X']), 'joints', len(A['ja']), 'mass t', A['M'].sum() / 1000, 'from', f1, 'tilt', math.degrees(math.acos(C.rot(q, np.array([0, 0, 1.]))[2])), 'v', v, flush=True)
    R = np.stack([C.rot(q, e) for e in np.eye(3)], 1); A['X'] = A['X'] @ R.T + p; A['R'] = R @ A['R']; A['jp'] = A['jp'] @ R.T + p; A['w'] = A['w'] @ R.T + p; W = B.World(A); V = v + np.cross(w, A['X'] - p); W.v.assign(V.astype('f4')); W.w.assign(np.tile(w, (W.n, 1)).astype('f4')); W.soft0 = True; run(W, A, out, f1, 110, None, None)
def run(W, A, out, f0, n, act, b):
    os.makedirs(out, exist_ok=True); np.savez(out + '/geo.npz', f0=f0, b=-1 if b is None else b, **{k: A[k] for k in ('X', 'R', 'mat', 'mem', 'T', 'poly', 'po', 'uv0', 'ja', 'jb', 'jp', 'M')}); t0 = time.time()
    for k in range(n):
        x, q, on = W.state(); np.savez(f'{out}/{f0 + k:04d}.npz', x=x, q=q, on=np.packbits(on.astype(bool)))
        if k % 10 == 0: v = np.linalg.norm(W.v.numpy(), axis=1); print(k, f'{time.time() - t0:.0f}s broken {(on == 0).mean():.3f} fastest {v.max():.1f} energy {W.energy():.0f}', '' if b is None else x[b].round(1), flush=True)
        W.run(1 / 30, act=act)
if __name__ == '__main__': dict(shed=shed, land=land)[sys.argv[1]](sys.argv[2])
