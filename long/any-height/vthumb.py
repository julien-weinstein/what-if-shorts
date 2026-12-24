# Thumbnails for the vertical Shorts: a finished frame with every overlay switched off, plus 2-4 big words.   python vthumb.py
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vfinish as V; from PIL import Image, ImageEnhance, ImageDraw
T = [('183-bag', 'bag', 14.6, '300 m UP', 'WILL HE HIT?', '#ffd23c'), ('184-gary', 'gary', 8.2, 'SORRY,', 'GARY', '#ffd23c'),
     ('185-land', 'land', 28.5, 'SAME JUMP', '60× vs 7×', '#ffd23c'), ('186-tower', 'tower', 25.5, 'JUMP TO', 'THE ROOF', '#ffd23c')]
class Mute:   # swallows every drawing call
    def __getattr__(s, k): return lambda *a, **q: None
def clean(nm, t):
    real = V.ImageDraw.Draw, V.T; V.T = lambda *a, **q: None; V.ImageDraw.Draw = lambda *a, **q: Mute()
    try: return V.frame(nm, int(t * 24)).convert('RGB')
    finally: V.ImageDraw.Draw, V.T = real
for out, nm, t, a, b, col in T:
    im = ImageEnhance.Color(clean(nm, t)).enhance(1.12); d = ImageDraw.Draw(im); y = 150
    for s, c, z in ((a, '#ffffff', 120), (b, col, 300)):
        f = V.F(V.fit(s, z, 940), 'Black'); d.text((540, y), s, font=f, fill=c, anchor='mt', stroke_width=max(9, f.size // 14), stroke_fill='#1c1a22'); y += int(f.size * .98) + 14
    im.save(f'out/thumbs/{out}.png')
