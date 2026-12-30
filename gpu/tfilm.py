"""Shot list of Short #201 (falling skyscraper that keeps getting taller).   python3 gpu/tfilm.py lists the shots.
Cameras in 1/70 of the tower's height: eye : target : field of view (upright) : 0 = stands still.  f0 = first simulation step, rate 1 = real time x FAST"""
C = [('t200', 2.8, 324, 1, '62,-14,70:0,27,24:58:0', '58,-14,66:0,29,18:58:0', 'title'),
     ('t200', 2.0, 405, 1, '50,79,90:0,33,14:58:0', '47,77,84:0,35,10:58:0', 'one'),
     ('t828', 2.4, 338, 1, '67,9,70:0,26,24:58:0', '64,7,66:0,30,18:58:0', 'two'),
     ('t828', 2.6, 406, 1, '14,101,84:0,33,12:58:0', '12,97,74:0,36,8:58:0', 'two'),
     ('t3k', 2.4, 374, 1, '64,-22,46:0,26,26:58:0', '58,-18,44:0,29,20:58:0', 'three'),
     ('t3k', 2.8, 442, 1, '27,97,66:0,34,12:58:0', '25,94,58:0,35,8:58:0', 'three'),
     ('t10k', 2.8, 404, 1, '66,-26,46:0,25,28:58:0', '58,-20,46:0,28,22:58:0', 'four'),
     ('t10k', 3.0, 474, 1, '34,100,48:0,38,16:58:0', '31,106,50:0,42,6:58:0', 'four'),
     ('t10k', 2.2, 546, 1, '48,-8,44:0,40,5:58:0', '56,-18,58:0,38,3:58:0', 'four')]
S, FR, a = [], [], 0
for e, sec, f0, r, A, B, sc in C:
    n = round(sec * 30); S.append(dict(env=e, a=a, n=n, f0=f0, rate=r, A=A, B=B, sc=sc)); FR += [(len(S) - 1, s) for s in range(n)]; a += n
TOT = a
if __name__ == '__main__':
    for i, q in enumerate(S): print(i, q['env'], f"{q['a'] / 30:5.1f} s", q['n'], 'frames', q['f0'], '->', q['f0'] + q['n'])
    print(TOT, TOT / 30, 's')
