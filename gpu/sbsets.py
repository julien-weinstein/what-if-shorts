"""Places of long-form #20 (metres)."""
import sys, os, math; import numpy as np, bpy, cview as CV; from bkit import *; from bview import solid2, flat, trees, haze; from models import M_, bx
def crane(x, y, z0, h, span, r, col=(.72, .33, .04)):      # a gantry crane over the dock: legs, girder, cab
    m = solid2('crane', col, 1.5); C, S = [], []
    for s in (-1, 1):
        for d in (-9, 9): C.append((x + d, y + s * span, z0 + h / 2)); S.append((1.8, 2.6, h))
        C.append((x, y + s * span, z0 + h * .55)); S.append((18, 1.2, 1.4)); C.append((x, y + s * span, z0 + 2.)); S.append((24, 2.6, 2.2))
    for d in (-4, 4): C.append((x + d, y, z0 + h + 3)); S.append((2.6, 2 * span + 26, 6.5))
    C.append((x, y + 14, z0 + h - 1)); S.append((6, 6, 5)); boxes(f'crane{x}', C, S, m); boxes(f'cb{x}', [(x, y + 14, z0 + h * .6)], [(.25, .25, h * .7)], M_('cable', (.05, .05, .05), .5))
def dock():
    r = np.random.default_rng(5); sky(41, 232, .085, turb=1.5); con = solid2('dockc', (.27, .265, .25), 9.); flat('floor', con, -190, -78, 190, 78, 0.); g = solid2('yard', (.20, .195, .185), 6.)
    for s in (-1, 1): boxes(f'dw{s}', [(0, s * (78 + 2 * j), 7 - 1.5 * 0 + (-7 + (2 + 3 * j) / 2)) for j in range(5)], [(380, 2, 2 + 3 * j) for j in range(5)], con); flat(f'yd{s}', g, -20000, min(s * 86, s * 20000), 20000, max(s * 86, s * 20000), 14.)
    boxes('dwe', [(s * 191, 0, 7) for s in (-1, 1)], [(2, 172, 14)] * 2, con); [flat(f'ye{s}', g, min(s * 192, s * 20000), -86, max(s * 192, s * 20000), 86, 14.) for s in (-1, 1)]; [boxes(f'gr{q}', [(x, q * 30, .012) for x in range(-180, 181, 20)], [(.3, 90, .02)] * 19, M_('joint', (.10, .10, .10), .8)) for q in (-1, 1)]
    [crane(x, 0, 14., 84., 97., r, c) for x, c in ((-250., (.70, .30, .04)), (176., (.10, .25, .42)))]
    C, S, k = [], [], 0      # sheds, containers, stacked plates; a town behind
    for s in (-1, 1):
        for j in range(9): C.append((-420 + j * 105 + r.uniform(-9, 9), s * r.uniform(165, 190), 14 + 9)); S.append((r.uniform(60, 88), r.uniform(36, 50), 18))
    boxes('shed', C, S, solid2('shedm', (.36, .40, .42), 4.)); cols = ((.45, .09, .05), (.07, .18, .33), (.62, .42, .06), (.12, .28, .14), (.55, .55, .53))
    for c, q in enumerate(cols): n = 120; P = np.c_[r.choice([-1, 1], n) * (105 + 12.5 * r.integers(0, 1, n)) * 0 + np.round(r.uniform(-330, 330, n) / 13) * 13, r.choice([-1, 1], n) * (116 + 2.7 * r.integers(0, 8, n)), 14 + 1.3 + 2.6 * r.integers(0, 3, n)]; boxes(f'con{c}', P, [(12.2, 2.4, 2.6)] * n, solid2(f'cont{c}', q, 1.))
    n = 900; P = np.c_[r.uniform(-5000, 5000, n), r.choice([-1, 1], n) * r.uniform(420, 5000, n)]; h = r.lognormal(2.7, .5, n); boxes('town', np.c_[P, 14 + h / 2], np.c_[r.uniform(14, 40, (n, 2)), h], solid2('townm', (.42, .38, .34), 8.)); trees([(*(r.uniform(-900, 900), r.choice([-1, 1]) * r.uniform(215, 800)), r.uniform(9, 16), 14.) for _ in range(300)], r)
    P = CV.palette(); P.update(body=solid2('antif', (.34, .035, .025), 3.), stud=solid2('navy', (.018, .045, .11), 4., .4), sheet=mat('hullw', (.80, .81, .82), .35, coat=.3)[0], steel=solid2('plate', (.20, .21, .22), 1.5), white=mat('bulk', (.74, .71, .64), .6)[0], floor=solid2('teak', (.42, .25, .12), .6), soft=solid2('beds', (.10, .30, .42), .5), plaster=solid2('engine', (.42, .44, .18), .8), light=mat('boat', (.95, .28, .03), .35)[0], brick=mat('funnel', (.80, .10, .05), .35, coat=.4)[0], slab=solid2('block', (.38, .36, .33), .6), roof=mat('pool', (.05, .42, .55), .2)[0]); return dict(pal=P, haze=5200., light=60.)
SETS = dict(ship=dock)
