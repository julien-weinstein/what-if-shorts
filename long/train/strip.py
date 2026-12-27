# python3 strip.py DIR a b out.jpg [cols] [w]: contact sheet of the frames a..b, with frame number and scene
import sys, glob, os; sys.path[:0] = ['long/train']; import tfilm as F; from PIL import Image, ImageDraw
d, a, b, o = sys.argv[1:5]; c = int(sys.argv[5]) if len(sys.argv) > 5 else 8; w = int(sys.argv[6]) if len(sys.argv) > 6 else 240; h = w * 9 // 16
L = sorted(f for f in glob.glob(d + '/*.jpg') if 'tmp' not in f and int(a) <= int(os.path.basename(f)[:5]) < int(b)); M = Image.new('RGB', (w * c, h * -(-len(L) // c)))
for i, f in enumerate(L): n = int(os.path.basename(f)[:5]); x = Image.open(f).resize((w, h)); k = F.FR[n][0]; ImageDraw.Draw(x).text((3, 3), f'{n} s{k} {F.S[k]["sc"]}', fill=(255, 255, 0), stroke_width=2, stroke_fill=(0, 0, 0)); M.paste(x, (i % c * w, i // c * h))
M.save(o, quality=85); print(len(L))
