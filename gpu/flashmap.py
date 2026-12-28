# which stretches of a film flicker, and what a longer exposure (mean of 2k+1 frames, never across a cut) does about it:  python3 gpu/flashmap.py FILE cut,cut,.. [k ..]
import sys, cv2, numpy as np, importlib.util, os
src = open(os.path.join(os.path.dirname(__file__), '../blender/flash.py')).read(); g = {'np': np}; exec(src[src.index('def swings'):src.index('assert')], g); swings = g['swings']
c = cv2.VideoCapture(sys.argv[1]); I = []
while 1:
    k, f = c.read()
    if not k: break
    I.append(cv2.resize(f, (144, 256) if f.shape[0] > f.shape[1] else (256, 144), interpolation=cv2.INTER_AREA))
I = np.array(I); N = len(I); C = [0] + [int(x) for x in sys.argv[2].split(',')] + [N]
def rate(J):
    M = np.array([cv2.resize((cv2.cvtColor(f.astype('u1'), cv2.COLOR_BGR2GRAY) / 255.) ** 2.2, (18, 32), interpolation=cv2.INTER_AREA) for f in J]); S = np.zeros(M.shape, bool)
    for y in range(32):
        for x in range(18): S[swings(M[:, y, x]), y, x] = 1
    s = np.cumsum(np.concatenate([S[:1] * 0, S]).astype(int), 0); return np.array([((s[min(len(M), i + 30)] - s[i]) > 6).mean() for i in range(len(M))]) * 100
for k in [0] + [int(x) for x in sys.argv[3:]]:
    J = I if not k else np.concatenate([np.array([I[max(a, n - k):min(b, n + k + 1)].mean(0) for n in range(a, b)]) for a, b in zip(C, C[1:]) if b > a]).round()
    r = rate(J); print('k', k, 'worst %.1f' % r.max(), {a: round(float(r[a:b].max()), 1) for a, b in zip(C, C[1:]) if b > a and r[a:b].max() > 8})
