# contact sheets of rendered film frames with lettering: python3 gpu/bsheet.py FOLDER STEP OUTPREFIX [first last] [COLS]
import sys, os; sys.path[:0] = ['gpu']; import bfinish as F, cv2, numpy as np
d, st, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; a, b = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, F.B.N); c = int(sys.argv[6]) if len(sys.argv) > 6 else 7; V, P = F.voice(); O = []
for n in range(a, b, st):
    if not os.path.exists(f'{d}/{n:05d}.jpg'): continue
    x = cv2.resize(F.letter(F.grade(F.get(n, d)), n, P), (2560 // c, 1440 // c), interpolation=cv2.INTER_AREA); cv2.putText(x, f'{n}', (3, 12), 0, .4, (255, 0, 0), 1); O.append(x)
k = c * 11
for i in range(0, len(O), k): q = O[i:i + k]; q += [q[0] * 0] * (-len(q) % c); cv2.imwrite(f'{out}{i // k}.jpg', np.vstack([np.hstack(q[j:j + c]) for j in range(0, len(q), c)])[..., ::-1], [1, 86])
