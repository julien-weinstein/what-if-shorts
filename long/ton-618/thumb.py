"""Thumbnail: WH=1920x1080 python3 long/ton-618/thumb.py  -> videos/fell-into-ton-618-thumb.jpg (1280x720)"""
import os, sys; os.environ['WH'] = '1920x1080'; R = os.path.dirname(os.path.abspath(__file__)) + '/../../'; sys.path.insert(0, R + 'cine')
from kit3d import *
m = load(R + 'long/ton-618/fell-into-ton-618.py'); s = Shot(); m.view(s, 9, 180, 0, 74, -9, .13, .9, bright=.20, exp=.95, rain=0, star=1.6)
c = s.C; s.C = (c[0], c[1], c[2], nrm(c[3] - c[1] * .30 - c[2] * .02), c[4])   # hole sits right of centre
with ThreadPoolExecutor(2) as p: a, _ = trace(s, s, 1, 6, 3, W, H, p)
im = finish(a, s, 1, 0); x, y, _, _ = s.proj(np.zeros((1, 3)), W, H); x, y = x[0], y[0]
# tiny astronaut in front of the shadow, rim lit by the disc
S = 4; hh = 150; Z = 360; A = Image.new('RGBA', (Z * S, Z * S), (0, 0, 0, 0)); d = ImageDraw.Draw(A); f = lambda a, b: (Z / 2 * S + a * hh * S, (Z / 2 + hh * .48) * S - b * hh * S)
def limb(pts, w, c):
    w = int(w * hh * S); d.line([f(*p) for p in pts], fill=c, width=w, joint='curve'); [d.ellipse([f(*p)[0]-w/2, f(*p)[1]-w/2, f(*p)[0]+w/2, f(*p)[1]+w/2], fill=c) for p in pts]
G, L, Dk = (150, 156, 172, 255), (226, 230, 238, 255), (92, 98, 114, 255)
d.rounded_rectangle([*f(-.25, .80), *f(.25, .36)], int(.07*hh*S), fill=Dk)
limb([(.09, .36), (.20, .18), (.17, -.04)], .15, G); limb([(-.09, .36), (-.24, .22), (-.40, .10)], .15, L); limb([(.15, .68), (.36, .74), (.50, .92)], .125, G); limb([(-.15, .68), (-.36, .62), (-.50, .78)], .125, L)
d.rounded_rectangle([*f(-.18, .77), *f(.18, .30)], int(.10*hh*S), fill=L); d.rounded_rectangle([*f(-.09, .60), *f(.09, .48)], int(.02*hh*S), fill=Dk)
d.ellipse([*f(-.19, 1.10), *f(.19, .72)], fill=L); d.rounded_rectangle([*f(-.13, 1.01), *f(.13, .82)], int(.09*hh*S), fill=(28, 22, 20, 255)); d.arc([*f(-.11, 1.0), *f(.11, .83)], 200, 330, fill=(255, 170, 70, 255), width=int(.03*hh*S))
A = np.asarray(A.rotate(-24, Image.BICUBIC).resize((Z, Z), Image.LANCZOS)).astype(np.float32); al = A[..., 3:4] / 255; yy = np.linspace(0, 1, Z)[:, None, None]; col = A[..., :3] * (np.float32([.62, .66, .80]) * (1 - yy) + np.float32([1.12, .92, .68]) * yy)
X, Y = int(1335 - Z / 2), int(400 - Z / 2); im = im.copy(); im[Y:Y+Z, X:X+Z] = np.clip(im[Y:Y+Z, X:X+Z] * (1 - al) + col * al, 0, 255).astype(np.uint8)
for i, (t, col) in enumerate((('NO', WHT), ('WAY', WHT), ('BACK', ORA))): T = textimg((t,), 270, col); put(im, T, 60 + (T.shape[1] - 2 * (60 + 81)) / 2, 260 + i * 250)
Image.fromarray(im).resize((1280, 720), Image.LANCZOS).save(R + 'videos/fell-into-ton-618-thumb.jpg', quality=93)
