"""Shot list of Short #201 (falling skyscraper that keeps getting taller).   python3 gpu/tfilm.py lists the shots.
Cameras in 1/70 of the tower's height: eye : target : field of view (upright) : 0 = stands still.  f0 = first simulation step, rate 1 = real time x FAST"""
C = [('t200', 2.6, 330, 1, '-105,95,105:0,38,34:50:0', '-98,100,98:0,46,26:50:0', 'title'),
     ('t200', 2.2, 408, 1, '-62,112,52:0,56,14:52:0', '-58,116,48:0,60,10:52:0', 'one'),
     ('t828', 2.2, 335, 1, '-120,60,40:0,34,38:52:0', '-116,66,38:0,42,28:52:0', 'two'),
     ('t828', 2.8, 401, 1, '70,120,70:0,55,12:54:0', '62,124,64:0,58,8:54:0', 'two'),
     ('t3k', 2.2, 335, 1, '-110,130,60:0,42,34:52:0', '-104,134,56:0,48,24:52:0', 'three'),
     ('t3k', 3.0, 401, 1, '-90,20,85:0,50,10:54:0', '-84,24,78:0,56,6:54:0', 'three'),
     ('t10k', 2.6, 323, 1, '120,125,75:0,40,34:52:0', '114,130,70:0,46,24:52:0', 'four'),
     ('t10k', 4.4, 401, 1, '-110,115,95:0,45,8:54:0', '-122,130,112:0,50,2:54:0', 'four')]
S, FR, a = [], [], 0
for e, sec, f0, r, A, B, sc in C:
    n = round(sec * 30); S.append(dict(env=e, a=a, n=n, f0=f0, rate=r, A=A, B=B, sc=sc)); FR += [(len(S) - 1, s) for s in range(n)]; a += n
TOT = a
if __name__ == '__main__':
    for i, q in enumerate(S): print(i, q['env'], f"{q['a'] / 30:5.1f} s", q['n'], 'frames', q['f0'], '->', q['f0'] + q['n'])
    print(TOT, TOT / 30, 's')
