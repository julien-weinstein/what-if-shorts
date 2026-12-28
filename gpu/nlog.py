# when things happen in a tornado simulation: python nlog.py ROOT SCENE   (every 15 frames: funnel x, R, F, share of parts moved > 2 m, share higher than 10 m, props up, bursts so far)
import sys, numpy as np, os
d = f'{sys.argv[1]}/{sys.argv[2]}'; G = np.load(d + '/geo.npz'); ev = np.load(d + '/events.npy') if os.path.exists(d + '/events.npy') else []; n = int(G['storm'][7]); X = G['X']
print(sys.argv[2], 'frames', n, 'events', [int(e[0]) for e in ev] if len(ev) else [])
for f in range(0, n, 15):
    z = np.load(f'{d}/{f:04d}.npz'); m = np.linalg.norm(z['x'] - X, axis=1); print(f"LOG {sys.argv[2]} {f:4d} x {z['c'][0]:7.0f} R {z['c'][2]:5.0f} F {z['c'][3]:4.1f} moved {(m > 2).mean():.2f} up10 {((z['x'][:, 2] > X[:, 2] + 10)).mean():.2f} top {z['x'][:, 2].max():5.0f}")
