# Sim results as memory-mapped arrays that all render workers share.   python3 long/train/prep.py [NAME ...]  -> out/tn/x/NAME.npy + NAME_i.npz
import numpy as np, os, sys, glob; os.chdir('/home/user/what-if-shorts'); os.makedirs('out/tn/x', exist_ok=True)
for k in sys.argv[1:] or ['car', 'jam', 'house', 'beds', 'jet', 'jelly', 'eiffel', 'eiffel_drop', 'eiffel_still', 'ship', 'train2', 'net', 'pyr100', 'pyr3000']:
    Z = np.load(f'out/tn/{k}.npz', allow_pickle=True); X = Z['X']; I = dict(TR=Z['TR'], fps=Z['fps'], meta=Z['meta'])
    if k.startswith('pyr'):
        P = X[0]; s = float(Z['meta'].item()['pyr']['s']); mv = (np.abs(X[::3] - P).max(2) > .25 * s).any(0); w = 115.2 * (1 - (P[:, 2] / s - .5) * s / 146.6); out = np.maximum(abs(P[:, 0]), abs(P[:, 1])) > w - 2.4 * s; tun = (abs(P[:, 1]) < 8) & (P[:, 2] < 14); keep = mv | out | tun; X = X[:, keep]; I['mv'] = mv[keep]; print(k, 'moved', mv.sum(), 'kept', keep.sum())
    if k in ('net',): I.update(E=Z['E'], I=Z['I'], pin=Z['pin'])
    np.save(f'out/tn/x/{k}.npy', X.astype('f4')); np.savez(f'out/tn/x/{k}_i.npz', **I); print(k, X.shape, flush=True)
