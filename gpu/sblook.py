"""Contact sheet of the thin first look.   python3 gpu/sblook.py FOLDER OUT.jpg COLS SET SET .."""
import sys, os; sys.path.insert(0, 'gpu'); import sbfilm as F, cv2, numpy as np
d, out, c = sys.argv[1], sys.argv[2], int(sys.argv[3]); R = []
for s in F.shots():
    if s['set'] in sys.argv[4:] or s['id'] in sys.argv[4:]: R += [cv2.imread(p) for p in (f"{d}/{s['i0'] + k:05d}.jpg" for k in range(s['n'])) if os.path.exists(p)]
R = [cv2.resize(i, (1800 // c, 1800 // c * 9 // 16)) for i in R]; R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(out, np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])); print(len(R))
