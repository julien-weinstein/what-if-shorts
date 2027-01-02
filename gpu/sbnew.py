"""Sheet of the finished frames of chosen sets, every STEP, with lettering.   FD=folder python3 gpu/sbnew.py OUT.jpg STEP COLS SET SET .."""
import sys; import sbpost as P, cv2, numpy as np, os
c = int(sys.argv[3]); w = 1800 // c; N = [s['i0'] + k for s in P.S if s['set'] in sys.argv[4:] or s['id'] in sys.argv[4:] for k in range(s['n']) if (s['i0'] + k) % int(sys.argv[2]) == 0]; N = [n for n in N if os.path.exists(f'{P.IN}/{n:05d}.jpg')]
ph = P.phrases(); I = [cv2.resize(P.full(n, ph), (w, w * 9 // 16), interpolation=cv2.INTER_AREA) for n in N]; I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[k:k + c]) for k in range(0, len(I), c)])[..., ::-1], [1, 90]); print(len(N), N[:3])
