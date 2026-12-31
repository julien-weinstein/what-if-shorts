"""Real ground for long-form #15: cloud-free Sentinel-2 pictures (ESA WorldCover 2021 composite, CC BY 4.0) and building outlines with heights (Overture Maps, ODbL).
   python3 gpu/t2map.py NAME        -> out/tt/map/NAME.jpg (north up)      python3 gpu/t2map.py bld NAME  -> out/tt/map/NAME_b.npz
Everything lies on one flat map centred on the place where the trains meet: x east, y north, metres (azimuthal equidistant)."""
import sys, os, numpy as np; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..')
LAT, LON = 41.5185, -80.7560; AE = f'+proj=aeqd +lat_0={LAT} +lon_0={LON} +R=6371000 +units=m'; OUT = 'out/tt/map'
from pyproj import Transformer; TO = Transformer.from_crs('EPSG:4326', AE, always_xy=True); BACK = Transformer.from_crs(AE, 'EPSG:4326', always_xy=True)
xy = lambda lat, lon: np.array(TO.transform(lon, lat))
P = dict(chicago=(41.8789, -87.6359), newyork=(40.7527, -73.9772), cleveland=(41.4993, -81.6944), pittsburgh=(40.4406, -79.9959), columbus=(39.9612, -82.9988), cincinnati=(39.1031, -84.5120), toledo=(41.6528, -83.5379), akron=(41.0814, -81.5190), youngstown=(41.0998, -80.6495), detroit=(42.3314, -83.0458), buffalo=(42.8864, -78.8784), erie=(42.1292, -80.0851), warren=(41.2376, -80.8184), orwell=(41.5350, -80.8681))
# centre (lat, lon), half width m, metres a pixel
A = dict(site=((LAT, LON), 6000, 5), county=((LAT, LON), 40000, 20), region=((LAT, LON), 150000, 60), ohio=((LAT, LON), 520000, 240), east=((LAT, LON), 950000, 950), cle=(P['cleveland'], 6000, 5), nyc=((40.752, -73.985), 6000, 5), chi=((41.880, -87.632), 6000, 5), clew=(P['cleveland'], 30000, 15), nycw=((40.752, -73.985), 30000, 15), orw=(P['orwell'], 6000, 5), chiw=((41.880, -87.632), 30000, 15))
def picture(n):
    import rasterio; from rasterio.warp import reproject, Resampling; from rasterio.transform import from_origin; from PIL import Image
    c, H, m = A[n]; cx, cy = xy(*c); N = int(2 * H / m); T = from_origin(cx - H, cy + H, m, m); acc = np.zeros((3, N, N), 'f4'); g = np.linspace(-H, H, 60); X, Y = np.meshgrid(cx + g, cy + g); lo, la = BACK.transform(X, Y)
    os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR', CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif', GDAL_HTTP_MAX_RETRY='4', GDAL_CACHEMAX='150', CURL_CA_BUNDLE='/root/.ccr/ca-bundle.crt'); t = sorted({(int(a // 1), int(o // 1)) for a, o in zip(la.ravel(), lo.ravel())}); print(n, N, 'px, tiles', len(t), flush=True)
    from concurrent.futures import ThreadPoolExecutor as TP
    import threading; lock = threading.Lock()
    pk = f'{OUT}/{n}.part.npz'; done = set()
    if os.path.exists(pk): q = np.load(pk); acc[:] = q['a']; done = {tuple(v) for v in q['d'].tolist()}      # goes on after a stop
    def one(z):
        if z in done: return
        a, o = z
        k = f"{'N' if a >= 0 else 'S'}{abs(a):02d}{'W' if o < 0 else 'E'}{abs(o):03d}"; u = f'https://esa-worldcover-s2.s3.eu-central-1.amazonaws.com/rgbnir/2021/{k[:3]}/ESA_WorldCover_10m_2021_v200_{k}_S2RGBNIR.tif'
        try:
            with rasterio.open(u) as s:
                if m >= 500:      # coarse maps: take the small copy inside the file, then turn that
                    f_ = int(m / 20); h_, w_ = s.height // f_, s.width // f_; q = s.read([1, 2, 3], out_shape=(3, h_, w_)).astype('f4'); d = np.zeros((3, N, N), 'f4'); reproject(q, d, src_transform=s.transform * s.transform.scale(s.width / w_, s.height / h_), src_crs=s.crs, dst_transform=T, dst_crs=AE, resampling=Resampling.average, src_nodata=0, dst_nodata=0)
                    with lock: k_ = d.sum(0) > 0; acc[:, k_] = d[:, k_]; done.add(z); len(done) % 40 == 0 and print(len(done), flush=True)
                    return
                ov = max(1, int(m / 10)); w = [s.width // ov, s.height // ov]
                from rasterio.vrt import WarpedVRT
                with WarpedVRT(s, crs=AE, transform=T, width=N, height=N, resampling=Resampling.cubic if m < 15 else Resampling.average, nodata=0) as v: q = v.read([1, 2, 3], out_shape=(3, N, N)).astype('f4')
                with lock: k_ = q.sum(0) > 0; acc[:, k_] = q[:, k_]      # merged at once: keeping every tile filled the memory
                with lock:
                    done.add(z)
                    if len(done) % 40 == 0: np.savez(pk, a=acc, d=np.array(sorted(done)))
        except Exception as e: '404' in str(e) and done.add(z); print(k, "none", str(e)[:80], flush=True)
    list(TP(8 if m >= 500 else 5).map(one, t))
    print('cover', float((acc[0] > 0).mean()))
    np.save(f'{OUT}/{n}.npy', acc.astype('f2')); x = np.clip(acc / 10000 / .26, 0, 1) ** (1 / 1.9); Image.fromarray((np.moveaxis(x, 0, -1) * 255).astype('u1')).save(f'{OUT}/{n}.jpg', quality=93)
def bld(n):
    import duckdb; c, H, m = A[n]; H = float(sys.argv[3]) if len(sys.argv) > 3 else H; cx, cy = xy(*c); X, Y = np.meshgrid([cx - H, cx + H], [cy - H, cy + H]); lo, la = BACK.transform(X, Y); b = lo.min(), lo.max(), la.min(), la.max(); d = duckdb.connect(); d.execute("install httpfs; load httpfs; install spatial; load spatial; set s3_region='us-west-2'; set threads=8; set ca_cert_file='/root/.ccr/ca-bundle.crt'")
    r = d.execute(f"select height, num_floors, names.primary, ST_AsWKB(geometry) from read_parquet('https://overturemaps-us-west-2.s3.us-west-2.amazonaws.com/release/2026-12-16.0/theme=buildings/type=building/*') where bbox.xmin between {b[0]} and {b[1]} and bbox.ymin between {b[2]} and {b[3]}").fetchall(); print(n, len(r)); return r
if __name__ == '__main__': [picture(a) for a in sys.argv[1:]]
