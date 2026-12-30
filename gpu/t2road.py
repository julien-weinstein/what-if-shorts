"""Real streets (Overture Maps, ODbL).   python3 gpu/t2road.py NAME HALFWIDTH_M  -> out/tt/map/NAME_r.npz: S = segments x0,y0,x1,y1,width"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, shapely, t2map as T, pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.compute as pc; from concurrent.futures import ThreadPoolExecutor as TP
n, H = sys.argv[1], float(sys.argv[2]); cx, cy = T.xy(*T.A[n][0]); X, Y = np.meshgrid([cx - H, cx + H], [cy - H, cy + H]); lo, la = T.BACK.transform(X, Y); b = lo.min(), lo.max(), la.min(), la.max(); F = fs.S3FileSystem(anonymous=True, region='us-west-2'); D = 'overturemaps-us-west-2/release/2026-12-16.0/theme=transportation/type=segment'; L = sorted(f.path for f in F.get_file_info(fs.FileSelector(D)) if f.path.endswith('.parquet')); x, y = pc.field('bbox', 'xmin'), pc.field('bbox', 'ymin'); w = (x > b[0]) & (x < b[1]) & (y > b[2]) & (y < b[3])
r = [q for l in TP(32).map(lambda p: ds.dataset(p, filesystem=F, format='parquet').to_table(columns=['class', 'subtype', 'geometry'], filter=w).to_pylist(), L) for q in l]; W = dict(motorway=22., trunk=18., primary=16., secondary=14., tertiary=11., residential=8.5, unclassified=8., service=4.5, living_street=7.); S = []
for q in r:
    k = 3.2 if q['subtype'] == 'rail' else W.get(q['class'])
    if k is None: continue
    c = np.array(shapely.from_wkb(bytes(q['geometry'])).coords); u, v = T.TO.transform(c[:, 0], c[:, 1]); S.append(np.c_[u[:-1], v[:-1], u[1:], v[1:], np.full(len(u) - 1, k), np.full(len(u) - 1, q['subtype'] == 'rail')])
S = np.concatenate(S); S[:, :4] -= [cx, cy, cx, cy]; np.savez_compressed(f'{T.OUT}/{n}_r.npz', S=S.astype('f4')); print(n, len(r), len(S))
