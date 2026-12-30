import sys, glob; from PIL import Image, ImageDraw      # python3 gpu/jsh.py DIR OUT.jpg a b step cols
d, o, a, b, st, c = sys.argv[1], sys.argv[2], *map(int, sys.argv[3:7]); L = [f for f in sorted(glob.glob(d + '/?????.jpg')) if a <= int(f[-9:-4]) < b][::st]; w = 1900 // c; h = w * 9 // 16; S = Image.new('RGB', (w * c, h * -(-len(L) // c)))
for i, f in enumerate(L): m = Image.open(f).resize((w, h)); ImageDraw.Draw(m).text((5, 4), f[-9:-4], fill=(255, 255, 0)); S.paste(m, (i % c * w, i // c * h))
S.save(o, quality=88); print(len(L))
