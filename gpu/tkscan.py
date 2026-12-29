# single frames that differ much more than their neighbours, and flicker, inside each shot: python3 gpu/tkscan.py S|R
import sys, os, cv2, numpy as np; from multiprocessing import Pool; K = sys.argv[1]; sys.path.insert(0, 'gpu'); import tkpost as P; cv2.setNumThreads(1)
def rd(f):
    im = P.raw(f) if any(os.path.exists(f'{d}/{P.FR[f][0]}/{P.FR[f][1]:04d}.jpg') for d in (P.FD, P.FD + '2')) else None
    return None if im is None else cv2.resize(im, (96, 54) if K == 'S' else (54, 96), interpolation=cv2.INTER_AREA).astype('f4').mean(2)
if __name__ == '__main__':
    with Pool(4) as p: I = p.map(rd, range(P.N), 32)
    print('missing', sum(i is None for i in I), 'of', P.N)
    for n, t in P.T0.items():
        a = round(t * 30); b = a + round(P.DUR[n] * 30); X = [x for x in I[a:b] if x is not None]
        if len(X) < b - a: continue
        X = np.array(X); d = np.abs(np.diff(X, axis=0)).mean((1, 2)); m = np.array([np.median(d[max(0, i - 5):i + 6]) for i in range(len(d))]); s = [(a + i + 1, round(float(d[i] / m[i]), 1)) for i in range(len(d)) if d[i] > 1.8 * m[i] and d[i] > 2]
        e = np.diff(X, axis=0); fl = ((e[1:] * e[:-1] < 0) & (np.minimum(abs(e[1:]), abs(e[:-1])) > 14)).mean(); print(n, 'spikes', s or '-', f'flicker {fl:.1%}  mean {X.mean():.0f}')
