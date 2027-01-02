"""The cruise ship of long-form #20: 240 m, 14 decks, built of plates on keel blocks in a dry dock. x from bow (-120) to stern, y across, z up from the dock floor. Real liners also stand on blocks near their middle; without the other half each side tips over."""
import numpy as np, math
DZ, Z0, SEC = 3.2, 2.0, 12.0; XS = np.linspace(-120, 120, 21); HULL = 7      # decks up to the main deck
def wid(x, k):      # half width at station x, deck k
    f = np.interp(x, [-120, -112, -100, -84, -66, -50, 96, 120], [.2, 3.2, 7.4, 11.8, 15., 16., 16., 14.2]); u = np.clip(k / HULL, 0, 1); low = np.interp(x, [-120, -100, -60, 90, 120], [.5, .62, .9, .94, .72]); return max(.25, f * (low + (1 - low) * u))
def span(k): return (0, 20) if k <= HULL else {8: (2, 20), 9: (3, 19), 10: (3, 19), 11: (4, 18), 12: (4, 17), 13: (5, 16), 14: (5, 15)}[k]      # first and last section of each deck
def jship(a, b):
    s = {a, b}
    if 'glass' in s: return (2.6e4, 2e4, .02)
    if 'soft' in s or 'floor' in s or 'light' in s: return (9e3, 6e3, .2)
    if s <= {'steel', 'sheet', 'body'}: return (5e6, 2.2e6, .25)
    if 'slab' in s: return (1., 1., .01)
    return (4e5, 2.5e5, .12)
def ship(K):
    r = np.random.default_rng(7); up = (0, 0, 1.)
    def deck(i, k, mat, t=.22, out=0.): a, b = XS[i], XS[i + 1]; u, v = wid(a, k) + out, wid(b, k) + out; K.part([(a, -u), (b, -v), (b, v), (a, u)], t, (0, 0, Z0 + k * DZ), (1., 0, 0), (0, 1., 0), mat)
    def wall(p, q, z0, z1, mat, t): p, q = np.asarray(p, float), np.asarray(q, float); l = np.linalg.norm(q - p); K.part([(0, z0), (l, z0), (l, z1), (0, z1)], t, (*p, 0.), (*((q - p) / l), 0), up, mat)
    for k in range(15):
        s0, s1 = span(k); z, z1 = Z0 + k * DZ + .11, Z0 + (k + 1) * DZ - .11
        for i in range(s0, s1):
            a, b = XS[i], XS[i + 1]; o = 1.3 if k > HULL else 0.; deck(i, k, 'body' if k == 0 else 'steel' if k < HULL else 'floor' if k in (HULL, 14) else 'sheet', .3 if k == 0 else .2, o)
            if k == 14: continue
            n0, n1 = span(k + 1)
            if not (n0 <= i < n1): continue      # open deck
            m = 'body' if k < 2 else 'steel' if k < 3 else 'sheet'
            for s in (-1, 1):
                if k < HULL:
                    wall((a, s * wid(a, k + .5)), (b, s * wid(b, k + .5)), z - .1, z1 + .1, 'body' if k < 2 else 'stud', .16)
                    if k > 2 and i > 1:
                        for u in (.3, .7): x = a + (b - a) * u; y = a * 0 + wid(a, k + .5) * (1 - u) + wid(b, k + .5) * u + .11; wall((x - .55, s * y), (x + .55, s * y), z + 1., z + 2., 'glass', .06)
                else:
                    wall((a, s * (wid(a, k) - .35)), (b, s * (wid(b, k) - .35)), z, z1, 'glass', .06); wall((a, s * (wid(a, k) + 1.25)), (b, s * (wid(b, k) + 1.25)), z, z + 1.1, 'sheet', .08)
                    for u in (.25, .5, .75): x = a + (b - a) * u; y = wid(x, k); wall((x, s * (y - .3)), (x, s * (y + 1.2)), z, z1, 'sheet', .10)
            for x in (a + .15,): w = min(wid(a + .2, k), wid(a + .2, k + 1)) - .5; w > .6 and wall((x, -w), (x, w), z, z1, 'steel' if k < 3 else 'white', .12)
            if k > HULL and (i == s0 or i == s1 - 1): x = a - .25 if i == s0 else b + .25; w = min(wid(a, k), wid(b, k)) - 1.2; [wall((x, -w + 2 * w * j / 6 + .15), (x, -w + 2 * w * (j + 1) / 6 - .15), z + .8, z + 2.3, 'glass', .06) for j in range(6)]; i == s1 - 1 and wall((b - .15, -w - .8), (b - .15, w + .8), z, z1, 'white', .12)
            w = min(wid(a, k), wid(b, k))
            if k < 3:      # machinery below
                if 6 < i < 18 and k == 0: K.box(((a + b) / 2, 0, z + 1.5), (7.5, 5.2, 2.9), 'plaster'); K.box(((a + b) / 2, s1 * 0 + 8.5, z + 1.2), (6, 3, 2.3), 'plaster')
            elif w > 7:      # cabins either side of a corridor; the middle has public rooms
                big = (i * 7 + k * 3) % 5 == 0
                for s in (-1, 1): wall((a + .3, s * (w * .55)), (b - .2, s * (w * .55)), z, z1, 'white', .09)
                if not big:
                    x = (a + b) / 2; wall((x, -w * .55 + .1), (x, w * .55 - .1), z, z1, 'white', .09)
                    for dx in (-3., 3.): K.box((x + dx + r.uniform(-.8, .8), r.uniform(-.6, .6), z + .3), (2.1, 3.4, .5), 'soft'); K.box((x + dx + 2.2, r.uniform(-.8, .8), z + .55), (.7, 2.2, 1.0), 'stud' if r.random() < 0 else 'floor')
                else:
                    for dx in (-3.6, 0, 3.6): K.box(((a + b) / 2 + dx, r.uniform(-.5, .5), z + .45), (1.5, 4.2, .8), 'floor')
    for i in (11, 12): x = XS[i] + 6; zt = Z0 + 14 * DZ + .1; [wall((x - 5.5 + 2 * (j % 2 == 0) * 0, s * 2.6), (x + 5.5, s * 2.6), zt, zt + 8, 'brick', .2) for j, s in enumerate((-1, 1))]; [wall((x + e * 5.4, -2.5), (x + e * 5.4, 2.5), zt, zt + 8, 'brick', .2) for e in (-1, 1)]; K.box((x, 0, zt + 8.1), (11, 5.4, .2), 'brick')
    zt = Z0 + 14 * DZ + .1; K.box((XS[7] + 6, 0, zt + .5), (17, 9, .9), 'roof')      # swimming pool (empty: the ship is in dock)
    for i in range(6, 16):      # lifeboats
        for s in (-1, 1): K.box(((XS[i] + XS[i + 1]) / 2, s * (wid(XS[i], 8) + 2.3), Z0 + 8 * DZ + 1.5), (8.5, 2.2, 2.1), 'light')
    for x in np.arange(-96, 112, 8.): K.box((x, 0, .9), (2.4, 9.6, 1.8), 'slab')
