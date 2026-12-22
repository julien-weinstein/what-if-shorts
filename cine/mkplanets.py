"""Pack planet maps from Ubuntu's stellarium-data package into tex/planets.raw (five 2048x1024 RGBA maps stacked, then a ring strip).
   python3 mkplanets.py TEXTURE_DIR
   Jupiter: James Hastings-Trew, from Cassini data. Saturn and its rings: Bjorn Jonsson. Mars, Mercury, Uranus: JPL / David Seal, public use.
   (Venus is procedural: Stellarium's Venus map is GPL, so it is not used.)"""
import sys, numpy as np, cv2
from PIL import Image
T = sys.argv[1] + '/'; out = []
for n in 'jupiter saturn mars mercury uranus'.split():
    a = np.asarray(Image.open(T + n + '.png').convert('RGB')).astype(np.float32); p = np.concatenate([a[:, -8:], a, a[:, :8]], 1); b = cv2.resize(p, (528 * 4, 1024), interpolation=cv2.INTER_CUBIC)[:, 32:-32]
    out.append(np.dstack([np.clip(b, 0, 255), b.mean(2).clip(0, 255)]).astype(np.uint8))
r = np.asarray(Image.open(T + 'saturn_rings_radial.png').convert('RGBA').resize((2048, 16), Image.BICUBIC)); out.append(r)
np.concatenate(out).tofile('tex/planets.raw'); print('planets', np.concatenate(out).shape, 'ring alpha', r[8, ::200, 3])
