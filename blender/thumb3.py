# Thumbnail for #191 onwards, from a rendered frame without its captions.   python3 blender/thumb3.py balloon|washer|tramp FRAME OUT.png "small line" "BIG" ["BIG 2"]      (FD = frame folder, ZOOM = x,y,width in 1080 px)
import sys, os, importlib; sys.path[:0] = ['blender', 'cine']; import numpy as np, bpost; from PIL import Image, ImageDraw, ImageFont, ImageEnhance
n, f, out, small, *big = sys.argv[1:]; P = importlib.import_module(n + '_post'); P.items = lambda *a: []; im = Image.fromarray(P.frame(int(f)))
if os.environ.get('ZOOM'): x, y, w = [int(v) for v in os.environ['ZOOM'].split(',')]; im = im.crop((x, y, x + w, y + w * 16 // 9)).resize((1080, 1920), Image.LANCZOS)
im = ImageEnhance.Color(im).enhance(1.15); d = ImageDraw.Draw(im)
def line(s, y, col, size):
    while (F := ImageFont.truetype(bpost.FB, size)).getlength(s) > 960: size -= 4
    d.text((540, y), s, font=F, fill=col, anchor='mt', stroke_width=max(8, size // 14), stroke_fill='#1c1a22'); return y + int(size * .98)
y = line(small, int(os.environ.get('Y', 150)), '#ffffff', 92) + 14
for s in big: y = line(s, y, '#ffd23c', 290)
im.save(out)
