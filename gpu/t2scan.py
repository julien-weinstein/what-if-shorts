# Sudden jumps and flicker in the drawn frames of the trains film, shot by shot: python3 gpu/t2scan.py
import sys, os, cv2, numpy as np; sys.path[:0] = ['gpu']; import t2film as F; from concurrent.futures import ThreadPoolExecutor as X
rd = lambda f: cv2.resize(cv2.imread(f'out/tt/full/{f:05d}.jpg', 0), (160, 90), interpolation=cv2.INTER_AREA)
for q in F.shots():
    L = [f for f in range(q['i0'], q['i0'] + q['n']) if os.path.exists(f'out/tt/full/{f:05d}.jpg')]
    if len(L) < 12: print(q['id'], 'only', len(L)); continue
    with X(3) as e: A = np.stack(list(e.map(rd, L))).astype('f4')
    D = np.abs(np.diff(A, axis=0)).mean((1, 2)); J = []
    for k in range(len(D)):
        if L[k + 1] - L[k] > 1: continue
        m = np.median(D[max(0, k - 6):k + 7])
        if D[k] > 1.9 * max(.5, m): J.append((L[k + 1], round(float(D[k]), 1), round(float(m), 1)))
    s = np.sign(np.diff(A, axis=0)) * (np.abs(np.diff(A, axis=0)) > 20); r = 0
    for a in range(0, max(1, len(s) - 28), 8): c = ((s[a:a + 28] > 0).sum(0) >= 3) & ((s[a:a + 28] < 0).sum(0) >= 3); r = max(r, 100 * c.mean())
    if J or r > 8 or len(L) < q['n']: print(q['id'], q['set'], f"{len(L)}/{q['n']}", 'jumps', J[:8], 'flicker %.0f %%' % r)
