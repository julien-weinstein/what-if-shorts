"""Puts pictures side by side for looking at them: python3 gpu/thsheet.py OUT.jpg COLUMNS WIDTH a.jpg b.jpg .."""
import sys, cv2, numpy as np
o, c, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); I = [cv2.imread(p) for p in sys.argv[4:]]; h = w * 9 // 16; I = [cv2.resize(i, (w, h), interpolation=cv2.INTER_AREA) if i is not None else np.zeros((h, w, 3), 'u1') for i in I]; I += [np.zeros((h, w, 3), 'u1')] * (-len(I) % c); cv2.imwrite(o, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)]), [1, 88])
