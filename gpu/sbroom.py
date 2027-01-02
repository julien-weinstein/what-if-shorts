"""The open-plan living room and kitchen of long-form #20 (4 m blade): one full turn, everything above the blade lets go. Parts for gpu/sbsim.py, set for gpu/sbview.py. You stand at the origin; the room has no ceiling because the camera looks in from above."""
import numpy as np, math
W, D, HW = 7.2, 6.6, 2.7      # room, inner size; height of the walls
def jroom(a, b):
    s = {a, b}
    if 'glass' in s: return (300., 6., .04)
    if 'soft' in s: return (900., 60., .5)
    if 'light' in s: return (40., 2., .3)
    if 'plaster' in s or 'brick' in s: return (5200., 420., .05)
    if s <= {'steel', 'sheet'}: return (2.6e4, 1.5e3, .3)
    return (3.2e3, 160., .25)
def cab(K, x0, x1, y0, y1, z0, z1, mat, t=.03, doors=2, face=-1, ax=1, shelf=2, fill=None, r=None):      # a cupboard: carcass, shelves, doors on one side, things on the shelves
    cx, cy, cz = (x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2; wx, wy, h = x1 - x0, y1 - y0, z1 - z0; B = lambda c, s, m: K.part([(-a, -b) for a, b in ()] or [(-s[0] / 2, -s[1] / 2), (s[0] / 2, -s[1] / 2), (s[0] / 2, s[1] / 2), (-s[0] / 2, s[1] / 2)], s[2], c, (1., 0, 0), (0, 1., 0), m)
    def wallx(x, m): K.part([(-wy / 2, -h / 2), (wy / 2, -h / 2), (wy / 2, h / 2), (-wy / 2, h / 2)], t, (x, cy, cz), (0, 1., 0), (0, 0, 1.), m)
    def wally(y, m, a=x0, b=x1): K.part([(-(b - a) / 2, -h / 2), ((b - a) / 2, -h / 2), ((b - a) / 2, h / 2), (-(b - a) / 2, h / 2)], t, ((a + b) / 2, y, cz), (1., 0, 0), (0, 0, 1.), m)
    for z in np.linspace(z0 + t / 2, z1 - t / 2, shelf + 2): B((cx, cy, z), (wx, wy, t), mat)
    if ax == 1: wallx(x0 + t / 2, mat); wallx(x1 - t / 2, mat); wally(y0 if face > 0 else y1, mat); yd = (y1 if face > 0 else y0) + face * t * .6; [wally(yd, mat, x0 + wx * k / doors + .008, x0 + wx * (k + 1) / doors - .008) for k in range(doors)]
    else: wally(y0 + t / 2, mat); wally(y1 - t / 2, mat); wallx(x0 if face > 0 else x1, mat); xd = (x1 if face > 0 else x0) + face * t * .6; [K.part([(-wy / doors / 2 + .008, -h / 2), (wy / doors / 2 - .008, -h / 2), (wy / doors / 2 - .008, h / 2), (-wy / doors / 2 + .008, h / 2)], t, (xd, y0 + wy * (k + .5) / doors, cz), (0, 1., 0), (0, 0, 1.), mat) for k in range(doors)]
    if fill:
        for z in np.linspace(z0 + t, z1 - t, shelf + 2)[:-1]:
            for _ in range(fill): w = r.uniform(.05, .13); hh = r.uniform(.07, .2); K.box((r.uniform(x0 + .09, x1 - .09), r.uniform(y0 + .09, y1 - .09), z + t / 2 + hh / 2), (w, w * .8, hh), ['soft', 'light', 'white', 'roof', 'body'][r.integers(5)])
def room(K):
    r = np.random.default_rng(9); up = (0, 0, 1.); x1, y1 = W / 2, D / 2
    def wall(ax, at, a, b, holes=()):      # studs are left out: plaster panels on both faces of light blocks, .6 m wide
        n = int(round((b - a) / .6)); e = np.linspace(a, b, n + 1); zz = np.linspace(0, HW, 5)
        for i in range(n):
            for k in range(4):
                u, z = (e[i] + e[i + 1]) / 2, (zz[k] + zz[k + 1]) / 2
                if any(h0 < u < h1 and h2 < z < h3 for h0, h1, h2, h3 in holes): continue
                w, h = e[i + 1] - e[i], zz[1]; c = (at, u, z) if ax == 0 else (u, at, z); K.part([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], .14, c, (0, 1., 0) if ax == 0 else (1., 0, 0), up, 'plaster')
        for h0, h1, h2, h3 in holes:
            o = np.array((at, h0, h2) if ax == 0 else (h0, at, h2), float); K.pane(o, (0, 1., 0) if ax == 0 else (1., 0, 0), up, h1 - h0, h3 - h2, .008, 11)
    wall(1, y1 + .07, -x1, x1, [(-3.0, -1.2, .675, 2.02)]); wall(0, -x1 - .07, -y1, y1, [(-2.1, -.3, .675, 2.02)]); wall(0, x1 + .07, -y1, y1, [(-2.1, .3, .675, 2.02)])      # the near side stays open, like a stage
    for x0_, x1_ in ((-1.05, -.15), (-.15, .75), (1.40, 2.25), (2.25, 2.90)): cab(K, x0_, x1_, y1 - .62, y1 - .02, .08, .88, 'board', fill=2, r=r, shelf=1)      # kitchen along the far wall
    K.box((-.15, y1 - .33, .92), (1.84, .66, .05), 'slab'); K.box((2.16, y1 - .33, .92), (1.52, .66, .05), 'slab'); cab(K, .78, 1.37, y1 - .62, y1 - .02, .05, .88, 'steel', doors=1, shelf=1); K.box((1.075, y1 - .33, .92), (.58, .62, .05), 'roof')
    for x0_, x1_ in ((-1.05, -.15), (-.15, .75), (1.40, 2.25), (2.25, 2.90)): cab(K, x0_, x1_, y1 - .38, y1 - .02, 1.5, 2.25, 'board', fill=4, r=r, shelf=1)
    K.box((1.075, y1 - .25, 1.75), (.6, .46, .1), 'steel'); K.box((1.075, y1 - .18, 2.2), (.28, .28, .8), 'steel')
    cab(K, 2.94, 3.56, y1 - .72, y1 - .02, .05, 1.95, 'sheet', t=.05, doors=1, shelf=4, fill=5, r=r)      # fridge, full
    K.box((.55, 1.15, .93), (2.3, .95, .06), 'slab'); cab(K, -.45, 1.55, .80, 1.50, .05, .90, 'board', doors=3, fill=2, r=r, shelf=1)      # island
    for x in (-.2, .55, 1.3): K.box((x, .35, .68), (.38, .36, .05), 'floor'); [K.box((x + a * .15, .35 + b * .14, .33), (.04, .04, .65), 'steel') for a in (-1, 1) for b in (-1, 1)]; K.box((x, .19, .92), (.36, .03, .42), 'floor')
    for x, c in ((.05, 'body'), (.3, 'light'), (.95, 'white')): K.box((x, 1.2, 1.03), (.12, .12, .14), c)
    K.box((-2.1, -2.5, .24), (2.3, .95, .30), 'soft'); K.box((-2.1, -2.92, .62), (2.3, .22, .62), 'soft'); [K.box((-2.1 + s * 1.2, -2.5, .42), (.22, .95, .55), 'soft') for s in (-1, 1)]; [K.box((-2.1 + s * .52, -2.44, .47), (.98, .75, .16), 'soft') for s in (-1, 1)]      # sofa
    cab(K, -3.0, -1.2, y1 - .46, y1 - .05, .05, .50, 'floor', doors=3, shelf=0); K.box((-2.15, -1.15, .40), (1.2, .65, .05), 'floor'); [K.box((-2.15 + a * .5, -1.15 + b * .25, .19), (.05, .05, .37), 'steel') for a in (-1, 1) for b in (-1, 1)]
    for x0_, y0_ in ((-3.52, .2), (-3.52, 1.15)): cab(K, x0_, x0_ + .34, y0_, y0_ + .92, .05, 2.15, 'floor', doors=1, face=-1, ax=0, shelf=5, fill=0)      # bookshelves with books
    for y0_ in (.2, 1.15):
        for z in np.linspace(.065, 2.135, 7)[:-1]:
            y = y0_ + .05
            while y < y0_ + .84: w = r.uniform(.025, .055); h = r.uniform(.19, .29); K.box((-3.32, y + w / 2, z + .017 + h / 2), (.2, w * .94, h), ['roof', 'body', 'soft', 'white', 'light', 'brick'][r.integers(6)]); y += w
    K.box((2.45, -2.0, .74), (1.9, 1.0, .05), 'floor'); [K.box((2.45 + a * .85, -2.0 + b * .4, .36), (.07, .07, .71), 'floor') for a in (-1, 1) for b in (-1, 1)]      # table and chairs
    for a, b in ((-.45, -.75), (.45, -.75), (-.45, .75), (.45, .75)): x, y = 2.45 + a, -2.0 + b; s = np.sign(b); K.box((x, y, .45), (.42, .42, .04), 'stud'); K.box((x, y + s * .20, .74), (.40, .03, .55), 'stud'); [K.box((x + c * .18, y + d * .18, .22), (.035, .035, .43), 'stud') for c in (-1, 1) for d in (-1, 1)]
    K.box((-3.25, 2.55, .03), (.34, .34, .05), 'steel'); K.box((-3.25, 2.55, .85), (.05, .05, 1.6), 'steel'); K.box((-3.25, 2.55, 1.75), (.42, .42, .34), 'white')
