# thumbnails of #12 and #199: python3 gpu/tkthumb.py S|R FRAME OUT "BIG" ["BIG 2"]  [Z=zoom X0= Y0= AT=top|bottom|left]
import sys, os; sys.path[:0] = ['blender', 'gpu']; K, f, out, *big = sys.argv[1:]; sys.argv[1] = K
import cv2, numpy as np, tkpost as P; from PIL import Image, ImageDraw, ImageFont; E = lambda k, d: type(d)(os.environ.get(k, d))
a = cv2.imread(f) if f.endswith(('jpg', 'png')) else P.raw(int(f)); h, w = a.shape[:2]; z, x0, y0 = E('Z', 1.), E('X0', 0.), E('Y0', 0.); a = a[int(y0 * h):int((y0 + 1 / z) * h), int(x0 * w):int((x0 + 1 / z) * w)]; a = P.grade(cv2.resize(a, (P.W, P.H), interpolation=cv2.INTER_LANCZOS4)).astype('f4') / 255
g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.35, 0, 1) * 1.12; a = np.clip(a + .3 * (a - .45) * (1 - np.abs(2 * a - 1)) * 2, 0, 1); im = Image.fromarray((a * 255).astype('u1')); d = ImageDraw.Draw(im); at = E('AT', 'top'); y = dict(top=70 if K == 'S' else 170, bottom=P.H - 60 - sum([250] * len(big)))[at]
for i, s in enumerate(big):
    z = 300 if K == 'S' else 330
    while d.textlength(s, font=P.FT(z)) > E('MW', P.W * .92): z -= 4
    left = E('AL', 'm'); d.text((dict(m=P.W / 2, l=60, r=P.W - 60)[left], y), s, font=P.FT(z), fill=P.YL if i == len(big) - 1 else P.WT, anchor=left + 't', stroke_width=max(8, z // 13), stroke_fill=P.INK); y += int(z * .92)
im.save(out)
