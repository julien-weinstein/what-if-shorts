import numpy as np, sys      # how much the gun bends: height of the muzzle above the line of the hull, cm
d = sys.argv[1]; m = np.load(d + '/mesh.npz'); X = m['X']; g = np.where(X[:, 1] > X[:, 1].max() - .1)[0]; t = np.where((X[:, 1] < 1.2) & (X[:, 1] > .2) & (X[:, 2] > X[:, 2].max() - .5))[0]; b = np.where((X[:, 1] < -1.) & (X[:, 1] > -1.6) & (X[:, 2] > X[:, 2].max() - .5))[0]
r = []
for f in range(0, 200, 4): x = np.load(f'{d}/{f:04d}.npz')['x']; p, q, s = x[g].mean(0), x[t].mean(0), x[b].mean(0); k = (q[2] - s[2]) / (q[1] - s[1]); r.append((p[2] - q[2] - k * (p[1] - q[1])) * 100)
r = np.array(r); print('muzzle off line, cm:', (r - r[0]).round(0).astype(int))
