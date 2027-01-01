"""Do pieces spin too fast? For runs with x, q per picture (thsim.py): edge speed from turning, turns a second, against the fastest thing around.   python3 gpu/thspin.py FOLDER .."""
import numpy as np, glob, sys
for d in sys.argv[1:]:
    g = np.load(d + '/geo.npz'); po, P = g['po'], g['poly']; T = g['T']; L = np.array([np.hypot(*P[a:b].T).max() if b > a else 0 for a, b in zip(po, po[1:])]); f = sorted(glob.glob(d + '/[0-9]*.npz')); w, e, v = [], [], []
    for a, b in zip(f[::4], f[1::4]):
        a, b = np.load(a), np.load(b); h = float(b['t'] - a['t']); n = len(L); c = np.clip(np.abs((a['q'][:n] * b['q'][:n]).sum(1)), 0, 1); k = 2 * np.arccos(c) / h; w.append(k / 6.283); e.append(k * L); v.append(np.linalg.norm(b['x'][:n] - a['x'][:n], axis=1) / h)
    w, e, v = map(np.array, (w, e, v)); m = v > 1; print(d, 'turns/s of moving pieces: median %.2f, 99%% %.1f, most %.1f | edge speed 99%% %.0f, most %.0f m/s | speed 99%% %.0f, most %.0f m/s' % (np.median(w[m]), np.percentile(w[m], 99), w[m].max(), np.percentile(e[m], 99), e[m].max(), np.percentile(v[m], 99), v[m].max()))
