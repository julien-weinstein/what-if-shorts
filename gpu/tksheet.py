# contact sheet of stills: python3 gpu/tksheet.py OUT.jpg DIR shot,shot  (three per row; upright ones six per row)
import sys, cv2, glob, numpy as np
R = []
for s in sys.argv[3].split(','):
    I = [cv2.imread(f) for d in sys.argv[2].split(',') for f in sorted(glob.glob(f'out/bt/{d}/{s}/*.jpg'))][-3:]
    if len(I) < 3: print('missing', s, len(I)); continue
    p = I[0].shape[0] > I[0].shape[1]; I = [cv2.resize(i, (360, 640) if p else (640, 360), interpolation=cv2.INTER_AREA) for i in I]; r = np.hstack(I); cv2.putText(r, s, (10, 30), 0, 1, (0, 255, 255), 2); R.append(r)
if all(r.shape[1] == 1080 for r in R): R += [R[0] * 0] * (len(R) % 2); R = [np.hstack(R[i:i + 2]) for i in range(0, len(R), 2)]
cv2.imwrite(sys.argv[1], np.vstack(R))
