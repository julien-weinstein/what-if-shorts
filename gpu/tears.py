import numpy as np, glob, sys      # how many triangles tear loose in each step, for the sound: python tears.py ROOT OUT.npz
R = {}
for n in ('car', 'tank', 'jammed', 'jet', 'ship', 'all_'): c = [int(np.unpackbits(np.load(f)['al']).sum()) for f in sorted(glob.glob(f'{sys.argv[1]}/{n}/[0-9]*.npz'))]; R[n] = np.maximum(0, -np.diff(c)).astype(float); print(n, len(c), c[0], c[-1])
np.savez(sys.argv[2], **R)
