# height of solid water in the tsunami run, at some distances from the shore: python gpu/wavetop.py DIR
import sys, numpy as np; d = sys.argv[1]; G = np.load(d + '/geo.npz'); lo, h = G['lo'], float(G['h'])
for f in range(0, 301, 20):
    c = np.load(f'{d}/{f:04d}.npz')['c']; r = []
    for x in (-600, -300, -100, 100, 300, 500): i = int((x - lo[0]) / h); m = (c[i, 10:-10] > 60); z = np.where(m.any(1), m.shape[1] - 1 - m[:, ::-1].argmax(1), 0); r.append(round(float(np.median(z)) * h + float(lo[2])))
    print('TOP', f, r, flush=True)
