"""Pack the NASA-derived maps (from the npm packages three-globe and globe.gl) into raw RGBA files in tex/.
   python3 mktex.py DIR   where DIR has the unpacked packages tg/ and gg/"""
import sys, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
D = sys.argv[1]; T = D + '/tg/package/example/'; G = D + '/gg/package/example/'
def L(p, s, mode='RGB'): return np.asarray(Image.open(p).convert(mode).resize(s, Image.LANCZOS))
s = (4096, 2048)
day = L(T + 'img/earth-blue-marble.jpg', s); w = L(T + 'img/earth-water.png', s, 'L')
np.dstack([day, w]).tofile('tex/earth.raw')
n = L(T + 'img/earth-night.jpg', s).astype(np.float32); lum = n[..., 0] * .6 + n[..., 1] * .3 + n[..., 2] * .1; lum = np.clip((lum - 26) * 1.35, 0, 255)
c = np.asarray(Image.open(T + 'clouds/clouds.png').convert('RGBA').resize(s, Image.LANCZOS)); c = (c[..., 3].astype(np.float32) * c[..., 0] / 255)
t = L(T + 'img/earth-topology.png', s, 'L')
np.dstack([lum, c, t, t * 0]).astype(np.uint8).tofile('tex/earth2.raw')
m = L(G + 'moon-landing-sites/lunar_surface.jpg', (8192, 4096)); b = L(G + 'moon-landing-sites/lunar_bumpmap.jpg', (8192, 4096), 'L')
np.dstack([m, b]).tofile('tex/moon.raw')
k = L(T + 'img/night-sky.png', s); np.dstack([k, k[..., 0]]).tofile('tex/stars.raw')
print('water', w.mean(), 'cloud', c.mean(), c.max(), 'night', lum.mean())
