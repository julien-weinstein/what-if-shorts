"""Sudden picture changes in drawn frames that are not planned cuts, and flicker.   python3 gpu/fscan.py car|ball"""
import sys, os; H0 = os.path.dirname(os.path.abspath(__file__)); os.chdir(H0 + '/..'); sys.path[:0] = [H0]
import numpy as np, cv2; from concurrent.futures import ProcessPoolExecutor
ball = sys.argv[1:] == ['ball']
if ball: import bafilm as F; D = 'out/fc/bf'
else: import ffilm as F; D = 'out/fc/f'
def get(f): p = f'{D}/{f:05d}.jpg'; return cv2.resize(cv2.imread(p, cv2.IMREAD_REDUCED_COLOR_4), (96, 54) if not ball else (54, 96), interpolation=cv2.INTER_AREA).astype('f4') if os.path.exists(p) else None
if __name__ == '__main__':
    with ProcessPoolExecutor(2) as P: I = list(P.map(get, range(F.TOT), chunksize=40))
    cut = {q['a'] for q in F.S}; d = np.full(F.TOT, np.nan); dk = [i for i, x in enumerate(I) if x is not None and x.mean() < 2]
    for f in range(1, F.TOT):
        if I[f] is not None and I[f - 1] is not None and f not in cut: d[f] = np.abs(I[f] - I[f - 1]).mean()
    print('missing', sum(x is None for x in I), 'black', dk[:9])
    for f in range(2, F.TOT - 1):
        w = np.r_[d[max(0, f - 6):f], d[f + 1:f + 7]]; w = w[~np.isnan(w)]
        if len(w) > 3 and d[f] > 3 and d[f] > 3 * np.median(w): q = F.S[F.FR[f][0]]; print('jump', f, q['sc'], q['env'], 'moment', round(q['f0'] + F.FR[f][1] * q['rate'], 1), f'{d[f]:.1f} against {np.median(w):.1f}')
    L = np.array([x.mean((1, 2)) if False else (x.mean() if x is not None else np.nan) for x in I]); s = np.diff(L); fl = [f for f in range(1, len(s)) if s[f] * s[f - 1] < 0 and min(abs(s[f]), abs(s[f - 1])) > 6]; print('brightness flips', len(fl), fl[:20])
