# python shred.py NAME h SECONDS OUT : drop a thing into the shredder, save every 1/60 s
import sys, time, numpy as np, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from crush import *; import things
from rigs import rig
def tool_of(r): t = Tool(); [setattr(t, k, v) for k, v in vars(r).items()]; return t
if __name__ == '__main__':
    n, h, T, out = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), sys.argv[4]; os.makedirs(out, exist_ok=True); A = getattr(things, n)(h); t = tool_of(rig(os.environ.get('RIG', n))); A['X'][:, 2] += t.R + float(os.environ.get('UP', .1)); A['X'][:, 1] += float(os.environ.get('DY', 0)); A['b'] = np.where(A['T'] == 0, A['b'] * float(os.environ.get('BR', 2.)), A['b']); A['y'] *= np.where(A['T'] == 2, 1, float(os.environ.get('YS', 1.))); A['X'][:, 0] += .05; print('nodes', len(A['M']), 'springs', len(A['I']), 'tris', len(A['F']), 'mass', A['M'].sum().round())
    np.savez(out + '/mesh.npz', F=A['F'], part=A['part'], X=A['X'].astype('f4')); S = Sim(A, t, 130., h); print('dt', S.dt, flush=True); T0 = time.time(); S.x.assign(S.x.numpy()); wt = A['M'].sum() * 9.81
    rate = int(os.environ.get('RATE', 60))      # saved steps per second
    for f in range(int(T * rate) + 1):
        if f: S.run(1 / rate, float(os.environ.get('W0', 1.3)), float(os.environ.get('TQ', 700)) * 1e3, float(os.environ.get('INE', 3000)), vmax=float(os.environ.get('VM', 60)))
        al = S.tris(); X = S.x.numpy(); np.savez(f'{out}/{f:04d}.npz', x=X.astype('f4'), al=np.packbits(al), a=S.a_)
        if f % 40 == 0: v = S.v.numpy(); print(f, f'{time.time() - T0:.0f}s w {S.om:.2f} load {S.load if f else 0:.3g} torn {1 - al.mean():.3f} z {X[:, 2].min():.2f} {np.median(X[:, 2]):.2f} {X[:, 2].max():.2f} vmax {np.linalg.norm(v, axis=1).max():.0f} below {(X[:, 2] < -.7).mean():.2f}', flush=True)
