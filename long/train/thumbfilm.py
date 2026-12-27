# candidate thumbnail views: FILM=thumbfilm OUT=out/tn/th shoot.py 0,1,2 40 8
from tfilm import *; from tfilm import fr as _fr
S = []
def T(env, k, t, cam, **q): S.append(dict(env=env, sc='t', sim=k, t0=t, rate=.02, len=1., cam=cam, front=_fr(k), a=len(S), n=1, **q))
t_ = hit('ship', -23, 0.)[0]
T('dock', 'ship', t_, fix((-50, -13.5, 3.6), None, (-14, 8.5, 10.5), None, 64), sun=222)      # the standoff: the one used
FR = [(i, 0.) for i in range(len(S))]; TOT = len(S)
