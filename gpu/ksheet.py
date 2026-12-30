# contact sheet of composited frames with captions: python3 gpu/ksheet.py FOLDER OUT.jpg FROM TO COLUMNS
import sys, os, glob; d, out, a, b, c = sys.argv[1:6]; os.environ['FD'] = os.path.abspath(d); out = os.path.abspath(out); sys.path[:0] = ['gpu']; import kpost as K, cv2, numpy as np
P = []
for f in sorted(glob.glob(os.environ['FD'] + '/?????.jpg')):
    n = int(os.path.basename(f)[:5])
    if int(a) <= n < int(b): P.append(cv2.resize(K.letter(K.grade(cv2.imread(f), n), n), (270, 480), interpolation=cv2.INTER_AREA))
c = int(c); P += [P[0] * 0] * (-len(P) % c); cv2.imwrite(out, np.vstack([np.hstack(P[i:i + c]) for i in range(0, len(P), c)])[..., ::-1], [1, 88])
