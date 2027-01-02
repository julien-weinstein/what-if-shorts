"""Finished frames of long-form #18: missing ones, sudden jumps, flicker.   python3 gpu/lzscan.py      (small pictures, before shake and lettering)"""
import sys, os, numpy as np, cv2; sys.path.insert(0, 'gpu'); import sbfilm as F; from concurrent.futures import ProcessPoolExecutor as E
def rd(n): a = cv2.imread(f'out/sb/h/g/{n:05d}.jpg', cv2.IMREAD_REDUCED_COLOR_4); return None if a is None else cv2.resize(a, (96, 54), interpolation=cv2.INTER_AREA).astype('f4') / 255
if __name__ == '__main__':
    S = F.shots(); N = S[-1]['i0'] + S[-1]['n']
    with E(3) as p: A = list(p.map(rd, range(N), chunksize=40))
    print('missing', sum(a is None for a in A))
    for s in S:
        I = list(range(s['i0'], s['i0'] + s['n'])); X = [(n, A[n]) for n in I if A[n] is not None]; d = np.array([np.abs(b[1] - a[1]).mean() if b[0] == a[0] + 1 else np.nan for a, b in zip(X, X[1:])])
        if len(d) < 5: continue
        m = np.array([np.nanmedian(d[max(0, i - 4):i + 5]) for i in range(len(d))]); j = [(X[i + 1][0] - s['i0'], round(float(d[i] / (m[i] + .002)), 1)) for i in range(len(d)) if d[i] > .012 and d[i] > 3.2 * m[i] + .006]
        L = np.stack([x[1].mean(-1) for x in X]); D = np.diff(L, axis=0); up = (D > .1).sum(0); dn = (D < -.1).sum(0); fl = float((np.minimum(up, dn) > 2.5 * len(X) / 30).mean()); lum = L.mean((1, 2)); print(f"{s['id']:11s} motion {np.nanmedian(d):.3f} light {lum.min():.2f}-{lum.max():.2f} flicker {fl * 100:.0f}% jumps {j}")
