"""Real places for long-form #16 (long/blast): satellite pictures, terrain, buildings, streets.   python3 gpu/nbmap.py pic|dem|bld|road NAME ..   -> out/nb/map
Each place has its own flat map (metres, x east, y north, from its centre). DIR = where the blast travels there (from New York, great circle)."""
import sys, os, math; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_]; os.chdir(H_ + '/..')
import numpy as np, t2map as T; from pyproj import Transformer
NY = (40.7549, -73.9840); V = 686. * 3.6      # km/h, Mach 2
P = dict(nyr=(40.7549, -73.9840), nyx=(40.7549, -73.9840), lev=(40.7259, -73.5143), nyc=(40.735, -73.990), chi=(41.880, -87.632), sfo=(37.8199, -122.4783), par=(48.8584, 2.2945), tun=(60.886, 101.894), giz=(29.9792, 31.1342), tok=(35.6586, 139.7454), dxb=(25.1972, 55.2744), eve=(27.9881, 86.9250), syd=(-33.8568, 151.2153), per=(-31.9535, 115.8570), ia=(40.7570, -93.3188), hkg=(22.2818, 114.1600), kow=(22.3010, 114.1720), sea=(47.6075, -122.3350), fuj=(35.3628, 138.7307), tor=(43.6480, -79.3820))
HALF = dict(fuj=(16000, 10), nyr=(150000, 60), nyx=(520000, 240), eve=(16000, 10), sfo=(9000, 6), tun=(9000, 8)); OUT = 'out/nb/map'
def use(n):
    b = n.split('_')[0]; la, lo = P[b]; A = f'+proj=aeqd +lat_0={la} +lon_0={lo} +R=6371000 +units=m'; T.LAT, T.LON = la, lo; T.TO = Transformer.from_crs('EPSG:4326', A, always_xy=True); T.BACK = Transformer.from_crs(A, 'EPSG:4326', always_xy=True); T.AE = A; T.OUT = OUT; T.A[b] = ((la, lo), *HALF.get(b, (6000, 5))); T.A[b + 'w'] = ((la, lo), 30000, 15); return b
def way(n):      # km from New York, hours, direction of travel on arrival (unit x east, y north)
    a, b = map(math.radians, NY); p, q = map(math.radians, P[n]); d = math.acos(math.sin(a) * math.sin(p) + math.cos(a) * math.cos(p) * math.cos(b - q)); back = math.atan2(math.sin(b - q) * math.cos(a), math.cos(p) * math.sin(a) - math.sin(p) * math.cos(a) * math.cos(b - q)); km = d * 6371; return km, km / V, np.array([-math.sin(back), -math.cos(back)])
def dem(n, z=12):      # Terrain Tiles (AWS open data, terrarium)
    import cv2, urllib.request; (la, lo), H, m = T.A[n]; H = max(H, 16000) if n in ('eve', 'fuj') else H; N = int(2 * H / 20); g = (np.arange(N) + .5) * 20 - H; X, Y = np.meshgrid(g, -g); L, B = T.BACK.transform(X, Y); s = 2 ** z * 256; u = (np.array(L) + 180) / 360 * s; r = np.radians(B); v = (1 - np.arcsinh(np.tan(r)) / np.pi) / 2 * s; a0, b0, a1, b1 = int(u.min() // 256), int(v.min() // 256), int(u.max() // 256), int(v.max() // 256); I = np.zeros(((b1 - b0 + 1) * 256, (a1 - a0 + 1) * 256), 'f4')
    for a in range(a0, a1 + 1):
        for b in range(b0, b1 + 1): q = cv2.imdecode(np.frombuffer(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{a}/{b}.png').read(), 'u1'), 1).astype('f4'); I[(b - b0) * 256:(b - b0 + 1) * 256, (a - a0) * 256:(a - a0 + 1) * 256] = q[..., 2] * 256 + q[..., 1] + q[..., 0] / 256 - 32768
    h = cv2.remap(I, (u - a0 * 256 - .5).astype('f4'), (v - b0 * 256 - .5).astype('f4'), cv2.INTER_CUBIC); np.save(f'{OUT}/{n}_z.npy', h.astype('f4')); print(n, 'height', h.min(), h.max(), h.shape)
if __name__ == '__main__':
    k = sys.argv[1]
    if k == 'way': [print(n, *np.round(way(n)[:2], 2), np.round(way(n)[2], 2)) for n in P]; sys.exit()
    for q in sys.argv[2:]:
        n, _, h = q.partition(':'); b = use(n.rstrip('w') if n.endswith('w') else n)
        if k == 'pic': T.picture(n)
        if k == 'dem': dem(b)
        if k in ('bld', 'road'):      # the older scripts, told where to look
            src = open(f"{H_}/t2{'bld' if k == 'bld' else 'road'}.py").read(); sys.argv = ['x', b, h or '3000']; exec(compile(src, 't2' + k, 'exec'), {'__file__': __file__, '__name__': '__main__'})
