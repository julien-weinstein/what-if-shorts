# strobe check: worst count of brightness swings (>= 10 % of white) in any second, per part of the picture; over 6 (3 flashes) on a large area is not allowed
#   python3 blender/flash.py FILE.mp4|FRAME_FOLDER [first last]
import cv2, numpy as np, sys, glob, os
P = sys.argv[1]; a, b = (int(v) for v in sys.argv[2:4]) if len(sys.argv) > 3 else (0, 10 ** 9); M = []
def add(f): M.append(cv2.resize((cv2.cvtColor(f, cv2.COLOR_BGR2GRAY) / 255.) ** 2.2, (18, 32), interpolation=cv2.INTER_AREA))
if os.path.isdir(P): [add(cv2.imread(f)) for f in sorted(glob.glob(P + '/*.jpg')) if a <= int(os.path.basename(f)[:4]) <= b]
else:
    c = cv2.VideoCapture(P); i = 0
    while 1:
        k, f = c.read()
        if not k: break
        if a <= i <= b: add(f)
        i += 1
def swings(x):
    n = []; hi = lo = x[0]; d = 0
    for i, v in enumerate(x):
        hi = max(hi, v); lo = min(lo, v)
        if d <= 0 and v - lo >= .1: n.append(i); d = 1; hi = lo = v
        elif d >= 0 and hi - v >= .1: n.append(i); d = -1; hi = lo = v
        elif d == 1: lo = hi
        elif d == -1: hi = lo
    return n
assert len(swings([(i // 3 % 2) * .5 for i in range(60)])) > 15
M = np.array(M); S = np.zeros(M.shape, bool)
for y in range(32):
    for x in range(18): S[swings(M[:, y, x]), y, x] = 1
c = np.cumsum(np.concatenate([S[:1] * 0, S]).astype(int), 0); W = [((c[min(len(M), i + 30)] - c[i]) > 6).mean() for i in range(len(M))]; i = int(np.argmax(W)); print(f'{P}: {len(M)} frames, worst second starts at frame {i + min(a, 10 ** 8)}: {100 * W[i]:.1f} % of the picture flashes more than 3 times')
