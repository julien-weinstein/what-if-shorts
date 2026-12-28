# Sizes of each shredder (m). a = half distance between shafts, R = tooth tip radius, w = disc thickness, n = hooks per disc, L = half length, top = hopper height, floor = ground level
from types import SimpleNamespace as NS
def rig(name):
    r = dict(car=NS(on=1, kc=.08, mu=.6, R=.75, a=.61, hook=.20, w=.16, n=5, Rs=.40, L=4.1, slope=.9, top=1.5, z0=0., floor=-3.))['car']
    q = float(name) if name.replace('.', '').isdigit() else 1.      # a number means: the same machine, that many times bigger
    for k in ('R', 'a', 'hook', 'w', 'Rs', 'L', 'top', 'floor'): setattr(r, k, getattr(r, k) * q)
    return r
