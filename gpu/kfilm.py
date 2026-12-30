"""Shot list of Short #202 (jumbo jet landing with full tanks, bigger each time).   python3 gpu/kfilm.py lists the shots.
(place, seconds, first moment, moments per film frame, camera at start, camera at end, scene, fire folder). Cameras: metres of a normal jumbo from the plane's middle; upright."""
import os
FIRE = dict(k1=('k1', 258, 1), k10=('k10', 70, 2), k30=('k30', 60, 2), k100=('k100', 80, 2), k300=('k300', 180, 2))      # fire folder, moment of its first picture, moments per picture
C = [('k100', 2.4, 130, 2, '58,88,50:0,2,14:58', '68,100,54:0,-8,22:58', 'title'),
     ('k1', 3.0, 240, 1, '-56,-84,42:0,12,10:58', '-104,-160,74:0,4,24:58', 'one'),
     ('k10', 4.0, 56, 2, '-58,86,40:0,2,8:56', '-72,112,48:0,-20,24:60', 'two'),
     ('k30', 4.4, 50, 2, '56,84,56:0,4,8:56', '66,108,60:0,-6,18:58', 'three'),
     ('k100', 5., 70, 2, '-60,90,52:0,2,10:57', '-84,124,62:0,-26,30:60', 'four'),
     ('k300', 4.6, 170, 2, '-52,88,38:0,2,9:58', '-72,122,48:0,-14,38:62', 'five')]
S, FR, a = [], [], 0
for e, sec, f0, r, A, B, sc in C:
    n = round(sec * 30); S.append(dict(env=e, a=a, n=n, f0=f0, rate=r, A=A, B=B, sc=sc)); FR += [(len(S) - 1, s) for s in range(n)]; a += n
TOT = a
def firefile(env, f):
    d, f0, r = FIRE[env]; d = os.environ.get('F_' + env, d); i = (f - f0) / r; p = f'out/jj/fire/{d}/{int(round(i)):04d}.npz'; return p if i >= 0 and os.path.exists(p) else None
if __name__ == '__main__':
    for i, q in enumerate(S): print(i, q['env'], f"{q['a'] / 30:5.1f} s", q['n'], 'frames', q['f0'], '->', q['f0'] + q['n'] * q['rate'])
    print(TOT, TOT / 30, 's')
