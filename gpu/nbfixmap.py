"""Takes the real Golden Gate Bridge out of the satellite pictures (the film has its own) and fills the empty corner with sea. Once only.   nbfixmap.py"""
import numpy as np, os
D = os.path.dirname(os.path.abspath(__file__)) + '/../out/nb/map/'
for f, a, b, w in (('sfo', (1486, 1393), (1513, 1668), 9), ('sfow', (1993, 1955), (2005, 2066), 5)):
    m = np.load(D + f + '.npy'); s = 3 * w; g = m.copy()
    for y in range(a[1], b[1] + 1):
        x = a[0] + (b[0] - a[0]) * (y - a[1]) / (b[1] - a[1]); l, r = int(x - w), int(x + w); u = np.linspace(0, 1, r - l); m[:, y, l:r] = g[:, y, l - s:r - s] * (1 - u) + g[:, y, l + s:r + s] * u
    e = m.sum(0) == 0
    if e.any(): m[:, e] = np.median(m[:, 1700:1800, 700:900].reshape(3, -1), 1)[:, None]
    np.save(D + f + '.tmp.npy', m); os.replace(D + f + '.tmp.npy', D + f + '.npy')
print('DONE')
