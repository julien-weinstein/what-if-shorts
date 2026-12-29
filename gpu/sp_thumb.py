# thumbnail of #198: python3 gpu/sp_thumb.py FRAME OUT "small" "BIG" ["BIG 2"]
import sys; sys.path[:0] = ['blender', 'gpu']; import cv2, bpost, sppost as P; from PIL import Image, ImageDraw, ImageFont
f, out, small, *big = sys.argv[1:]; P.items = lambda *a: []; import numpy as np; a = P.frame(int(f)).astype('f4') / 255; g = a.mean(2, keepdims=True); a = np.clip(g + (a - g) * 1.35, 0, 1); a = np.clip(a * .72 + .5 * a * a * (3 - 2 * a), 0, 1); im = Image.fromarray((a * 255).astype('u1')); d = ImageDraw.Draw(im)
def line(s, y, col, size):
    while (F := ImageFont.truetype(bpost.FB, size)).getlength(s) > 980: size -= 4
    d.text((540, y), s, font=F, fill=col, anchor='mt', stroke_width=max(8, size // 14), stroke_fill='#1c1a22'); return y + int(size * .98)
y = line(small, 120, '#ffffff', 110) + 10
for s in big: y = line(s, y, '#ffd23c', 250)
im.save(out)
