"""Contact sheet of drawn frames with their numbers.   python3 gpu/thts.py FOLDER OUT.jpg COLS WIDTH [A B]"""
import sys, glob, cv2, numpy as np; d, o, c, w = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]); a, b = (int(sys.argv[5]), int(sys.argv[6])) if len(sys.argv) > 5 else (0, 99999); I = []
for p in sorted(glob.glob(d + '/?????.jpg')):
    n = int(p[-9:-4])
    if a <= n <= b: x = cv2.resize(cv2.imread(p), (w, w * 9 // 16), interpolation=cv2.INTER_AREA); [cv2.putText(x, str(n), (6, 22), 0, .65, q, k, 16) for q, k in (((0, 0, 0), 4), ((255, 255, 255), 1))]; I.append(x)
I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(o, np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)])); print(len(I))
