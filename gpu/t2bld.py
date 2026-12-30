"""Building outlines and heights (Overture Maps, ODbL) round a place of gpu/t2map.py.   python3 gpu/t2bld.py NAME HALFWIDTH_M   -> out/tt/map/NAME_b.npz: P points, O first point of each, H height (0 = unknown), NM names"""
import sys, os; sys.path[:0] = [os.path.dirname(os.path.abspath(__file__))]
import numpy as np, shapely, t2map as T
n, H = sys.argv[1], float(sys.argv[2]); cx, cy = T.xy(*T.A[n][0]); X, Y = np.meshgrid([cx - H, cx + H], [cy - H, cy + H]); lo, la = T.BACK.transform(X, Y); b = lo.min(), lo.max(), la.min(), la.max()
import pyarrow.dataset as ds, pyarrow.fs as fs, pyarrow.compute as pc; from concurrent.futures import ThreadPoolExecutor as TP
F = fs.S3FileSystem(anonymous=True, region='us-west-2', tls_ca_file_path='/root/.ccr/ca-bundle.crt') if 'tls_ca_file_path' in (fs.S3FileSystem.__init__.__doc__ or '') + (fs.S3FileSystem.__doc__ or '') else fs.S3FileSystem(anonymous=True, region='us-west-2')
D = 'overturemaps-us-west-2/release/2026-12-16.0/theme=buildings/type=building'; L = sorted(f.path for f in F.get_file_info(fs.FileSelector(D)) if f.path.endswith('.parquet')); print(len(L), 'files', flush=True); X_, Y_ = pc.field('bbox', 'xmin'), pc.field('bbox', 'ymin'); w = (X_ > b[0]) & (X_ < b[1]) & (Y_ > b[2]) & (Y_ < b[3])
def one(p):
    t = ds.dataset(p, filesystem=F, format='parquet').to_table(columns=['height', 'num_floors', 'names', 'geometry'], filter=w); return [(a['height'], a['num_floors'], (a['names'] or {}).get('primary'), a['geometry']) for a in t.to_pylist()]
r = [q for l in TP(32).map(one, L) for q in l]; print(n, len(r), flush=True)
P, O, Z, N = [], [0], [], []
for h, f, nm, g in r:
    g = shapely.from_wkb(bytes(g)); g = max(g.geoms, key=lambda q: q.area) if g.geom_type != 'Polygon' else g; c = np.array(g.exterior.coords)[:-1]; x, y = T.TO.transform(c[:, 0], c[:, 1]); q = shapely.Polygon(np.c_[x, y]).simplify(1.); c = np.array(q.exterior.coords)[:-1]
    if len(c) < 3 or q.area < 25: continue
    P.append(c); O.append(O[-1] + len(c)); Z.append(h or (f or 0) * 3.6); N.append(nm or '')
np.savez_compressed(f'{T.OUT}/{n}_b.npz', P=np.concatenate(P).astype('f4'), O=np.array(O), H=np.array(Z, 'f4'), NM=np.array(N)); i = np.argsort(Z)[::-1][:8]; print(len(Z), 'known height', np.mean(np.array(Z) > 0).round(3), [(N[j], Z[j]) for j in i])
