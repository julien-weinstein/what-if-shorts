# Sudden jumps and flicker in the drawn frames of the jumbo film, shot by shot: python3 gpu/jscan.py
import sys, os, cv2, numpy as np; sys.path[:0] = ['gpu']; import jfilm as F
for i, q in enumerate(F.S):
    L = [f for f in range(q['a'], q['a'] + q['n']) if os.path.exists(f'out/jj/f/{f:05d}.jpg')]
    if len(L) < 12: print(i, q['env'], 'only', len(L)); continue
    A = np.stack([cv2.resize(cv2.imread(f'out/jj/f/{f:05d}.jpg', 0), (160, 90), interpolation=cv2.INTER_AREA) for f in L]).astype('f4'); D = np.abs(np.diff(A, axis=0)).mean((1, 2)); J = []
    for k in range(len(D)):
        if L[k + 1] - L[k] > 1: continue
        m = np.median(D[max(0, k - 6):k + 7])
        if D[k] > 1.9 * max(.5, m): J.append((L[k + 1], round(float(D[k]), 1), round(float(m), 1)))
    s = np.sign(np.diff(A, axis=0)) * (np.abs(np.diff(A, axis=0)) > 20); r = 0      # flicker: big changes up and down again
    for a in range(0, max(1, len(s) - 28), 8): c = ((s[a:a + 28] > 0).sum(0) >= 3) & ((s[a:a + 28] < 0).sum(0) >= 3); r = max(r, 100 * c.mean())
    print(i, q['sc'], q['env'], f"{q['a']}-{q['a'] + q['n']}", 'missing', q['n'] - len(L), 'motion %.1f' % D.mean(), 'flicker %.1f %%' % r, 'JUMPS' if J else '', J[:6])
