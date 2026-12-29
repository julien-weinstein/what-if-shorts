"""Short #200, Can Anything Stop This Steel Ball? Shot list: (seconds, run, first moment, moments per frame (or minus how many times slower than real), camera, camera at the end[, 1 = camera travels with the ball]).   python gpu/bafilm.py lists it"""
SC = [
 ('title', [(2.3, 'b_sky', 6, .75, '-46,-44,4:4,0,34:62', '-44,-42,4:8,0,36:62')]),
 ('brick', [(2.2, 'b_brick', 0, 1., '-24,-34,5:-6.5,0,5:36', '-20,-31,4.6:-1,0,5.5:36'),
            (2.4, 'b_brick', 22, 1., '36,-30,3.2:2,0,5.6:36', '54,-30,3.4:25,0,5.6:40')]),
 ('bunker', [(2.6, 'b_bunk', 4, -10, '-42,-46,10:-1,0,6:36', '-36,-42,9:4,0,6.5:36'),
             (2.8, 'b_bunk', 44, -10, '72,-44,5:24,0,6.5:36', '114,-42,5:84,0,6.5:40')]),
 ('sky', [(2.6, 'b_sky', 10, .6, '-44,-34,6:-10,0,9:48', '-20,-42,6:14,0,14:52'),
          (6.0, 'b_sky', 61, 1., '-92,-150,34:64,0,62:52', '-80,-146,32:66,0,42:52')]),
 ('city', [(1.9, 'b_city', -64, 1., '-24,-58,15:2,40,13:46', '-19,-46,12:2,40,13:46', 1),
           (5.9, 'b_city', 74, 1., '-620,-1700,820:40,-300,0:40', '-520,-1560,740:40,-240,0:40'),
           (2.4, 'b_city', 205, .5, '-60,-2500,560:0,-1500,0:40', '-40,-2300,500:0,-1350,0:40')])]
S = []; a = 0
for nm, sh in SC:
    for q in sh: n = round(q[0] * 30); S.append(dict(sc=nm, a=a, n=n, env=q[1], f0=q[2], rate=q[3], A=q[4], B=q[5], fol=':b' if len(q) > 6 else '')); a += n
TOT = a; FR = [(i, k) for i, q in enumerate(S) for k in range(q['n'])]
if __name__ == '__main__': [print(f"{q['a'] / 30:5.1f} {q['a']:4d} {q['n'] / 30:.1f}s {q['sc']:8s}{q['env']:9s} moments {q['f0']} to {q['f0'] + q['n'] * q['rate']:.0f}") for q in S]; print(TOT, TOT / 30)
