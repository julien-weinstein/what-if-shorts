"""Packs the maps of long-form #16 small enough for GitHub, and unpacks them on a helper.   python3 long/blast/maps.py pack|unpack DIR"""
import sys, os, glob, shutil, numpy as np, cv2; M = 'out/nb/map/'; m, D = sys.argv[1:3]; os.makedirs(D, exist_ok=True); os.makedirs(M, exist_ok=True)
if m == 'pack':
    for f in glob.glob(M + '*.npy'):
        n = os.path.basename(f)[:-4]; a = np.load(f)
        if n.endswith('_z'): np.savez_compressed(f'{D}/{n}.npz', z=np.round(a.astype('f4'), 1).astype('f2')); continue
        cv2.imwrite(f'{D}/{n}.jpg', np.moveaxis(np.clip(a.astype('f4') / 1e4, 0, 1) ** .5 * 255 + .5, 0, -1).clip(0, 255).astype('u1'), [1, 95])
    [shutil.copy(f, D) for f in glob.glob(M + '*_[br].npz')]
else:
    for f in glob.glob(D + '/*.jpg'): a = cv2.imread(f).astype('f4') / 255; np.save(M + os.path.basename(f)[:-4], (np.moveaxis(a * a, -1, 0) * 1e4).astype('f2'))
    for f in glob.glob(D + '/*_z.npz'): np.save(M + os.path.basename(f)[:-4], np.load(f)['z'].astype('f4'))
    [shutil.copy(f, M) for f in glob.glob(D + '/*_[br].npz')]
