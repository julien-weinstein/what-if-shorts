# finish (grade, smoke, captions) every rendered frame that has no JPEG yet: out/NAME.f/*.exr -> out/NAME.j/*.jpg
import sys, os, glob, importlib; sys.path[:0] = ['blender', 'cine']; import bpost, cv2, numpy as np
n = sys.argv[1]; M = importlib.import_module(n); cv2.setNumThreads(1)
for f in sorted(glob.glob(f'out/{n}.f/????.exr')):
    i = int(os.path.basename(f)[:4]); o = f'out/{n}.j/{i:04d}.jpg'
    if os.path.exists(o) or os.path.getsize(f) == 0: continue
    cv2.imwrite(o + '.tmp.jpg', np.asarray(bpost.finish(M, f, i))[..., ::-1], [1, 95]); os.replace(o + '.tmp.jpg', o)
