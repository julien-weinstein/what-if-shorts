"""Shot list of Short #202 (jumbo jet landing with full tanks, bigger each time).   python3 gpu/kfilm.py lists the shots.
(place, seconds, first moment, moments per film frame, camera at start, camera at end, scene, fire folder). Cameras: metres of a normal jumbo from the plane's middle; upright."""
import os
FIRE = dict(k1=('k1', 258, 1), k10=('k10', 70, 2), k30=('k30', 60, 2), k100=('k100', 80, 2), k300=('k300', 180, 2))      # fire folder, moment of its first picture, moments per picture
C = [('k10', 2.6, 140, 2, '-88,150,30:0,-12,26:56', '-84,140,28:0,-14,30:56', 'title'),
     ('k1', 3.4, 262, 1, '-60,96,20:0,4,18:56:0', '-60,96,20:0,4,18:56:0', 'one'),
     ('k10', 2.4, 76, 2, '-88,150,30:0,0,18:56', '-88,150,30:0,-6,24:56', 'two'),
     ('k30', 4.4, 70, 2, '-88,150,30:0,0,24:56', '-88,150,40:0,-6,30:56', 'three'),
     ('k100', 5., 90, 2, '-88,150,30:0,0,24:56', '-88,150,50:0,-6,34:56', 'four')]
S, FR, a = [], [], 0
for e, sec, f0, r, A, B, sc in C:
    n = round(sec * 30); S.append(dict(env=e, a=a, n=n, f0=f0, rate=r, A=A, B=B, sc=sc)); FR += [(len(S) - 1, s) for s in range(n)]; a += n
TOT = a
def firefile(env, f):
    d, f0, r = FIRE[env]; d = os.environ.get('F_' + env, d); i = (f - f0) / r; p = f'out/jj/fire/{d}/{int(round(i)):04d}.npz'; return p if i >= 0 and os.path.exists(p) else None
if __name__ == '__main__':
    for i, q in enumerate(S): print(i, q['env'], f"{q['a'] / 30:5.1f} s", q['n'], 'frames', q['f0'], '->', q['f0'] + q['n'] * q['rate'])
    print(TOT, TOT / 30, 's')
