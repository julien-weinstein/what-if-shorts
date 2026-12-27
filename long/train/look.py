# Quick look at a run: python3 long/train/look.py NAME t0,t1,... [side|top|q] [half-size m] -> out/tn/NAME.jpg
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
Z = np.load(f'out/tn/{sys.argv[1]}.npz', allow_pickle=True); X = Z['X']; T = [float(a) for a in sys.argv[2].split(',')]; C = float(sys.argv[4]) if len(sys.argv) > 4 else None; W = float(sys.argv[3]) if len(sys.argv) > 3 else 12; M = Z['meta'].item(); f, A = plt.subplots(len(T), 2, figsize=(16, 4.2 * len(T)), squeeze=False)
for a, t in zip(A, T):
    i = min(int(t * Z['fps']), len(X) - 1); x = X[i]; fr = Z['TR'][i, 0]
    for q, b, tr in ((a[0], 2, (.28, 4.75)), (a[1], 1, (-1.62, 1.62))):
        q.add_patch(plt.Rectangle((fr - 60, tr[0]), 60 - .6, tr[1] - tr[0], fc='#9cc', ec='k'))
        for k, m in M.items():
            if isinstance(m, dict) and 'K' in m: K = m['K']; F = m['T'] + m['i'][0]; c = x[F].mean(1); q.scatter(c[:, 0], c[:, b], c=K, s=3, cmap='tab10', vmin=0, vmax=9)
        q.scatter(x[:, 0], x[:, b], s=.6, c='k', alpha=.5); q.set_xlim(*((fr - W * .7, fr + W * 1.3) if C is None else (C - W, C + W))); q.set_aspect('equal'); q.set_ylim(*((-.5, W) if b == 2 else (-W / 2, W / 2))); q.set_title(f't {t} v {Z["TR"][i, 1] * 3.6:.2f}')
plt.tight_layout(); plt.savefig(f'out/tn/{sys.argv[1]}.jpg', dpi=55)
