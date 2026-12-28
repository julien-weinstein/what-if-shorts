# contact sheet of film frames: python3 gpu/nsheet.py DIR A B STEP OUT.jpg COLS WIDTH   and the sudden changes between neighbours
import sys, cv2, glob, numpy as np
d, a, b, st, out, c, w = sys.argv[1], *map(int, sys.argv[2:5]), sys.argv[5], *map(int, sys.argv[6:8]); f = [p for p in sorted(glob.glob(d + '/*.jpg')) if a <= int(p[-9:-4]) < b]; I = []; prev = None; D = []
for i, p in enumerate(f):
    im = cv2.imread(p); g = cv2.resize(im, (96, 54)).astype('f4').mean(2)
    if prev is not None: D.append((abs(g - prev).mean(), int(p[-9:-4])))
    prev = g
    if i % st == 0: t = cv2.resize(im, (w, w * im.shape[0] // im.shape[1]), interpolation=cv2.INTER_AREA); cv2.putText(t, p[-9:-4], (4, 15), 0, .45, (0, 255, 255), 1); I.append(t)
I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(out, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 88]); m = np.median([x for x, _ in D]); print(len(f), 'frames; big changes', [(n, round(float(x), 1)) for x, n in D if x > max(4, 3 * m)])
