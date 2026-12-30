# composite test pictures side by side: python3 gpu/ksee.py OUT.jpg WIDTH base0 base1 ..   (each base.txt says 'env moment')
import sys, os; sys.path[:0] = ['gpu', 'blender']; import cv2, numpy as np, kfire, kfilm as F
P = []
for b in sys.argv[3:]:
    e, f = open(b + '.txt').read().split(); im = cv2.resize(cv2.imread(b + '.jpg')[..., ::-1], (720, 1280), interpolation=cv2.INTER_LANCZOS4); w = int(sys.argv[2]); P.append(cv2.resize(kfire.fire(im, np.load(b + '.npz'), F.firefile(e, float(f))), (w, w * 16 // 9), interpolation=cv2.INTER_AREA))
cv2.imwrite(sys.argv[1], np.hstack(P)[..., ::-1], [1, 90])
