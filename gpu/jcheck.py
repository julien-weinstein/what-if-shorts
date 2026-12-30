# Final check of a finished film: python3 gpu/jcheck.py FILE SHOTLIST OUTPREFIX      length, black and frozen frames, sudden jumps, three pictures per shot
import cv2, numpy as np, sys; sys.path[:0] = ['gpu']; F = __import__(sys.argv[2]); c = cv2.VideoCapture(sys.argv[1]); W = set(); P = []; D = [0]; p = None; n = Z = 0
for q in F.S: W |= {q['a'] + 4, q['a'] + q['n'] // 2, q['a'] + q['n'] - 5}
while 1:
    k, a = c.read()
    if not k: break
    g = cv2.resize(cv2.cvtColor(a, 6), (240, 135)).astype('f4'); Z += g.mean() < 4
    if p is not None: D.append(abs(g - p).mean())
    p = g
    if n in W: P.append((n, cv2.resize(a, (480, 270), interpolation=cv2.INTER_AREA)))
    n += 1
D = np.array(D); cuts = [q['a'] for q in F.S]; print(n, 'of', F.TOT, 'black', Z, 'frozen', int((D[1:] < .02).sum()), 'jumps', [(i, round(float(D[i]), 1)) for i in range(2, n - 2) if i not in cuts and D[i] > 2.2 * max(.6, np.median(D[max(0, i - 6):i + 7]))])
for k in range(0, len(P), 48):
    Q = P[k:k + 48]; S = np.zeros((270 * ((len(Q) + 3) // 4), 1920, 3), 'u1')
    for j, (f, a) in enumerate(Q): cv2.putText(a, str(f), (4, 262), 0, .5, (0, 255, 255), 1); S[j // 4 * 270:j // 4 * 270 + 270, j % 4 * 480:j % 4 * 480 + 480] = a
    cv2.imwrite(f'{sys.argv[3]}{k // 48}.jpg', cv2.resize(S, None, fx=.8, fy=.8, interpolation=cv2.INTER_AREA))
