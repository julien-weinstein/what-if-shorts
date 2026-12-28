# thumbnail of #195: python3 gpu/sh_thumb.py FRAME OUT "small" "BIG" ["BIG 2"]
import sys; sys.path[:0] = ['blender', 'gpu']; import cv2, bpost, sh_post as P; from PIL import Image, ImageDraw, ImageFont
f, out, small, *big = sys.argv[1:]; P.items = lambda *a: []; im = Image.fromarray(P.frame(int(f))); d = ImageDraw.Draw(im)
def line(s, y, col, size):
    while (F := ImageFont.truetype(bpost.FB, size)).getlength(s) > 980: size -= 4
    d.text((540, y), s, font=F, fill=col, anchor='mt', stroke_width=max(8, size // 14), stroke_fill='#1c1a22'); return y + int(size * .98)
y = line(small, 120, '#ffffff', 110) + 10
for s in big: y = line(s, y, '#ffd23c', 250)
im.save(out)
