# contact sheet: python sheet.py DIR OUT.jpg COLS WIDTH
import sys, cv2, glob, numpy as np
f = sorted(glob.glob(sys.argv[1] + '/*.jpg')); c, w = int(sys.argv[3]), int(sys.argv[4]); I = []
for p in f: a = cv2.imread(p); a = cv2.resize(a, (w, w * a.shape[0] // a.shape[1]), interpolation=cv2.INTER_AREA); cv2.putText(a, p[-8:-4], (6, 20), 0, .6, (0, 255, 255), 2); I.append(a)
I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 88])
