# Sizes of each shredder (m). a = half distance between shafts, R = tooth tip radius, w = disc thickness, n = hooks per disc, L = half length, top = hopper height, floor = ground level
from types import SimpleNamespace as NS
def rig(name): return dict(car=NS(on=1, kc=.08, mu=.6, R=.62, a=.50, hook=.16, w=.13, n=5, Rs=.34, L=2.6, slope=.9, top=1.35, z0=0., floor=-3.))[name]
