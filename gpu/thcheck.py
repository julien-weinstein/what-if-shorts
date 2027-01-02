# checks the finished film: frame count, frozen pictures, single jumps inside a shot, big flickering areas; contact sheet.   python3 gpu/thcheck.py FILE OUT.jpg
import sys, cv2, numpy as np; sys.path.insert(0, 'gpu'); import thfilm as F
S = F.shots(); c = cv2.VideoCapture(sys.argv[1]); A = []; B = []; W = {q['i0'] + int(q['n'] * u) for q in S for u in (.03, .35, .65, .97)}; n = 0
while 1:
    k, f = c.read()
    if not k: break
    A.append(cv2.resize(f, (96, 54), interpolation=cv2.INTER_AREA).mean(-1) / 255); n in W and B.append(cv2.putText(cv2.resize(f, (320, 180), interpolation=cv2.INTER_AREA), str(n), (4, 174), 0, .4, (255, 255, 255), 1)); n += 1
A = np.stack(A); print('frames', n, 'of', S[-1]['i0'] + S[-1]['n'])
for q in S:
    a = A[q['i0']:q['i0'] + q['n']]; D = np.diff(a, axis=0); m = np.abs(D).mean((1, 2)); r = [(q['i0'] + i + 1, round(float(m[i] / (np.median(m[max(0, i - 6):i + 7]) + 2e-3)), 1)) for i in range(len(m)) if m[i] > 3 * np.median(m[max(0, i - 6):i + 7]) + .006]; fl = float((np.minimum((D > .1).sum(0), (D < -.1).sum(0)) > 2.5 * len(a) / 30).mean())
    if r or fl > .05 or (m < 2e-5).sum() > 3: print(q['id'], 'jumps', r, f'flicker {fl:.0%}', 'frozen', int((m < 2e-5).sum()))
B += [B[0] * 0] * (-len(B) % 8); cv2.imwrite(sys.argv[2], np.vstack([np.hstack(B[i:i + 8]) for i in range(0, len(B), 8)]))
