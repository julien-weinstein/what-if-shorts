"""Thumbnail of #13: car over the burning Earth of the film.   python3 gpu/fthumb2.py EARTH.jpg CAR.png OUT.jpg cx,cy,size BIG SMALL"""
import sys, os; sys.path[:0] = ['blender', 'gpu']; import cv2, numpy as np, bpost; from PIL import Image, ImageDraw, ImageFont, ImageFilter
e, c, out, pos, big, small = sys.argv[1:7]; cx, cy, z = map(float, pos.split(',')); E = cv2.imread(e)[..., ::-1]; g = E.max(2) > 45; g = cv2.morphologyEx(g.astype('u1'), cv2.MORPH_OPEN, np.ones((25, 25))); ys, xs = np.nonzero(g); mx, my, d = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2, ys.max() - ys.min(); k = z / d
a = cv2.warpAffine(E, np.float32([[k, 0, cx - k * mx], [0, k, cy - k * my]]), (1920, 1080), flags=cv2.INTER_CUBIC).astype('f4') / 255; C = cv2.imread(c, -1).astype('f4') / 255; al = C[..., 3:]; k = np.clip(C[..., 2::-1] * 1.25, 0, 1); a = np.clip(a * 1.35, 0, 1) * (1 - al) + k * al; m = a.mean(2, keepdims=True); a = np.clip(m + (a - m) * 1.15, 0, 1)
im = Image.fromarray((a * 255).astype('u1')).convert('RGBA')
for y, s, c_, w in ((50, big, '#ffd23c', 860), (0, small, '#ffffff', 860)):
    q = 330
    while ImageDraw.Draw(im).textlength(s, font=ImageFont.truetype(bpost.FB, q)) > w: q -= 4
    y = y or Y; l = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(l).text((60, y), s, font=ImageFont.truetype(bpost.FB, q), fill=c_, anchor='lt', stroke_width=q // 13, stroke_fill='#14121a'); im.alpha_composite(l); Y = y + int(q * .95)
im.convert('RGB').save(out, quality=92)
