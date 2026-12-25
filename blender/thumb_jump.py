# #189 thumbnail: the car from the first jump (frame 15) on the tower shot (frame 800).  python3 blender/thumb_jump.py -> out/thumbs/189-car-jump.png
import sys; sys.path[:0] = ['blender', 'cine']; import bpost, cv2, numpy as np, softjump as M
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
M.hud = lambda i: []; fr = lambda f: np.ascontiguousarray(np.asarray(bpost.finish(M, f'out/softjump.f/{f:04d}.exr', f)))
a = fr(15); x0, y0, x1, y1 = 125, 825, 645, 1210; m = np.zeros(a.shape[:2], np.uint8)
O = [(0, 455), (12, 440), (76, 389), (112, 366), (150, 358), (212, 347), (268, 326), (292, 332), (312, 331), (313, 338), (293, 347), (290, 357), (297, 368), (302, 384), (297, 401), (284, 408), (272, 405), (263, 416), (246, 422), (229, 417), (219, 409), (146, 484), (147, 500), (138, 515), (125, 519), (108, 514), (99, 532), (80, 543), (62, 538), (50, 527), (40, 541), (20, 530), (3, 510), (2, 490)]
P = np.array([((2 * X + 20) / 1.3 + 125, (2 * Y - 610) / 1.3 + 825) for X, Y in O], np.int32); cv2.fillPoly(m, [P], 1)
g = a.astype(int); m[(g[..., 1] > g[..., 0] + 12) & (g[..., 1] > g[..., 2] + 25)] = 0; m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((5, 5), np.uint8)); w = np.zeros_like(m); [cv2.circle(w, (int((2 * X + 20) / 1.3 + 125), int((2 * Y - 610) / 1.3 + 825)), 34, 1, -1) for X, Y in ((246, 393), (79, 514))]; m |= w  # drop leaf-green edges, keep the wheels whole
al = cv2.GaussianBlur(m * 255, (0, 0), 1.2)
car = Image.fromarray(np.dstack([a, al])[y0:y1, x0:x1]).resize((int(520 * 1.3), int(385 * 1.3)), Image.LANCZOS)
t = fr(800); im = Image.fromarray(t).convert('RGB'); im = ImageEnhance.Color(im).enhance(1.25); im.paste(car, (-20, 610), car); d = ImageDraw.Draw(im)
def line(s, y, col, size):
    while (F := ImageFont.truetype(bpost.FB, size)).getlength(s) > 940: size -= 4
    d.text((540, y), s, font=F, fill=col, anchor='mt', stroke_width=max(8, size // 14), stroke_fill='#1c1a22'); return y + int(size * .98)
line('JUMP IT?', line('can a car', 120, '#ffffff', 110) + 14, '#ffd23c', 290); im.save('out/thumbs/189-car-jump.png')
s = Image.new('RGB', (760, 960), 'white'); s.paste(im.resize((540, 960)), (0, 0)); s.paste(im.resize((180, 320)), (560, 0)); (s.save(sys.argv[1]), im.crop((0, 600, 700, 1120)).save(sys.argv[1] + '.png')) if len(sys.argv) > 1 else 0
