# upright contact sheet: python3 gpu/psh.py DIR OUT.jpg COLS [from to]
import sys, glob, os; from PIL import Image, ImageDraw
d, o, c = sys.argv[1], sys.argv[2], int(sys.argv[3]); a, b = (int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (0, 10 ** 9); L = [f for f in sorted(glob.glob(d + '/*.jpg')) if 'tmp' not in f and a <= int(os.path.basename(f)[:5].split('_')[0]) <= b]
w = min(330, 1900 // c); h = w * 16 // 9; S = Image.new('RGB', (w * c, h * -(-len(L) // c)))
for i, f in enumerate(L): S.paste(Image.open(f).resize((w, h)), (i % c * w, i // c * h)); ImageDraw.Draw(S).text((i % c * w + 6, i // c * h + 4), os.path.basename(f)[:5], fill=(255, 255, 0))
S.save(o, quality=88); print(len(L))
