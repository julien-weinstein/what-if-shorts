# The six runs for softbump.py: python softbump_sim.py K -> out/bl/soft/NAME.npz (240 frames/s)
import sys; sys.path.insert(0, 'blender')
import softcar as S; from softcar import *
RUNS = [('a', .15, 100, 2.4, .02), ('b', .3, 100, 7., .02), ('c', 1., 100, 7., .02), ('d', 3., 100, 6.5, .02), ('e', 12., 100, 8., .004), ('f', 12., 300, 12., .02)]
if __name__ == '__main__':
    n, h, kmh, T, yaw = RUNS[int(sys.argv[1])]; c, X, A, E, dt = go(h, kmh, T, fps=240, yaw=yaw); cm, fw, up = pose(c, X); np.savez(f'out/bl/soft/{n}.npz', X=X, A=A, W=S.LAST, dt=dt, cm=cm, fw=fw, up=up); v = np.gradient(cm, dt, axis=0); sp = np.linalg.norm(v, axis=1)
    print(n, h, 'peak', round(float(cm[:, 2].max() - cm[0, 2]), 1)); print('  ', ' '.join(f'{t:.1f}:({cm[k, 0]:.0f},{cm[k, 1]:.1f},{cm[k, 2]:.1f}|{sp[k]:.0f}|u{up[k, 2]:.1f})' for t in np.arange(0, T, .5) for k in [int(t / dt)]), 'wheels on', S.LAST[-1, :, 3], 'y range', cm[:, 1].min().round(1), cm[:, 1].max().round(1))
