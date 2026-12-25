# Custom Shorts thumbnail from a rendered frame, without the video's captions.  python3 blender/thumb.py NAME FRAME OUT.png "small line" "BIG" ["BIG 2"]
import sys, os, importlib;  # ZOOM=x,y,width crops in first
 sys.path[:0] = ['blender', 'cine']; import bpost, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
n, f, out, small, *big = sys.argv[1:]; f = int(f); M = importlib.import_module(n); M.hud = lambda i: []
im = Image.fromarray(np.asarray(bpost.finish(M, f'out/{n}.f/{f:04d}.exr', f))); zx = [int(v) for v in os.environ['ZOOM'].split(',')] if os.environ.get('ZOOM') else None; im = im.crop((zx[0], zx[1], zx[0] + zx[2], zx[1] + zx[2] * 16 // 9)).resize((1080, 1920), Image.LANCZOS) if zx else im; im = ImageEnhance.Color(im).enhance(1.15); d = ImageDraw.Draw(im)
def line(s, y, col, size):
    while (F := ImageFont.truetype(bpost.FB, size)).getlength(s) > 940: size -= 4
    d.text((540, y), s, font=F, fill=col, anchor='mt', stroke_width=max(8, size // 14), stroke_fill='#1c1a22'); return y + int(size * .98)
y = line(small, 150, '#ffffff', 92) + 14
for s in big: y = line(s, y, '#ffd23c', 290)
im.save(out)
