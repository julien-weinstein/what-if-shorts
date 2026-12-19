#!/usr/bin/env python3
"""Where the oceans go if Earth stops spinning.

Without rotation the centrifugal potential  Φc = ½ω²R²cos²φ  disappears, so the ocean's equipotential surface changes by
    Δh(φ) = C − (ω²R²/2g)·cos²φ ≈ C − 11.0 km·cos²φ
(the solid planet keeps its equatorial bulge on human timescales; rock doesn't flow back for a very long time).
C is fixed by conserving today's ocean volume over real topography + bathymetry (AWS Terrain Tiles, Terrarium, zoom 3).
Self-attraction of the moved water is ignored (it would deepen the polar oceans a little more). Result -> spinstop.js grid.
"""
import io, sys, math, json, urllib.request, numpy as np
from pathlib import Path
from PIL import Image
Z = 3; N = 2 ** Z; TS = 256
cache = Path(sys.argv[1]) if len(sys.argv) > 1 else Path('tiles'); cache.mkdir(exist_ok=True)
merc = np.zeros((N * TS, N * TS))
for x in range(N):
    for y in range(N):
        f = cache / f'{Z}_{x}_{y}.png'
        if not f.exists(): f.write_bytes(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{Z}/{x}/{y}.png', timeout=60).read())
        a = np.asarray(Image.open(f).convert('RGB')).astype(float)
        merc[y * TS:(y + 1) * TS, x * TS:(x + 1) * TS] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
# reproject to 0.25° equirectangular (1440 x 720, row 0 = 90°N)
W, H = 1440, 720; lat = 90 - (np.arange(H) + 0.5) * 180 / H; lon = -180 + (np.arange(W) + 0.5) * 360 / W
latc = np.clip(lat, -85.05, 85.05); yy = (1 - np.log(np.tan(np.pi / 4 + np.radians(latc) / 2)) / np.pi) / 2 * N * TS
xx = (lon + 180) / 360 * N * TS
z = merc[np.clip(yy.astype(int), 0, N * TS - 1)[:, None], np.clip(xx.astype(int), 0, N * TS - 1)[None, :]]
# beyond ±85°: Arctic Ocean (~-3 to -4 km) / Antarctica (high ice): keep the nearest row (tiles stop at 85.05°)
area = np.cos(np.radians(lat))[:, None] * np.ones((1, W)); A = area.sum()
R = 6.371e6; w = 7.2921e-5; g = 9.81; k = w * w * R * R / (2 * g)       # ≈ 11.0 km
cos2 = (np.cos(np.radians(lat)) ** 2)[:, None]
V0 = (np.maximum(0, 0 - z) * area).sum()                               # today's ocean volume (relative units)
def vol(C): return (np.maximum(0, (C - k * cos2) - z) * area).sum()
lo, hi = -20000, 20000
for _ in range(80):
    mid = (lo + hi) / 2
    if vol(mid) < V0: lo = mid
    else: hi = mid
C = (lo + hi) / 2; S = C - k * cos2                                    # new sea surface (m, relative to today's)
depth = S - z; wet = depth > 0; wet0 = z < 0
frac = lambda m: (m * area).sum() / A
print(f'k = {k/1000:.2f} km; C = {C:.0f} m; new sea surface: equator {S[H//2,0]:.0f} m, 45° {C - k*0.5:.0f} m, poles {C:.0f} m')
print(f'ocean cover: today {frac(wet0)*100:.1f}% -> {frac(wet)*100:.1f}%')
for n, (lo_, la_) in {'New York': (-74, 40.7), 'London': (-0.1, 51.5), 'Paris': (2.35, 48.86), 'Moscow': (37.6, 55.75), 'Tokyo': (139.7, 35.7), 'Chicago': (-87.6, 41.9),
                      'Toronto': (-79.4, 43.7), 'Berlin': (13.4, 52.5), 'Beijing': (116.4, 39.9), 'Singapore': (103.8, 1.35), 'Mumbai': (72.9, 19.1), 'Lagos': (3.4, 6.45),
                      'Sydney': (151.2, -33.9), 'Buenos Aires': (-58.4, -34.6), 'Los Angeles': (-118.2, 34.05), 'Madrid': (-3.7, 40.4), 'Cairo': (31.2, 30.0), 'Quito': (-78.5, -0.2), 'Anchorage': (-149.9, 61.2), 'Oslo': (10.75, 59.9)}.items():
    i = int((90 - la_) / 180 * H); j = int((lo_ + 180) / 360 * W); d = depth[i, j]
    print(f'  {n:13s} lat {la_:6.1f}: ground {z[i,j]:6.0f} m, new sea {S[i,0]:6.0f} m -> {"UNDER %.0f m of water" % d if d > 0 else "dry, %.0f m above the new sea" % -d}')
# equatorial air: the atmosphere's equipotentials shift the same way, so equatorial ground sits ~|S_eq| higher relative to the air
print(f'equator: ground now ~{-S[H//2,0]:.0f} m higher relative to the new sea -> air pressure ~{math.exp(S[H//2,0]/8400)*100:.0f}% of today')
# compact grid for the video: byte = 0 dry land (was land), 1 newly dry seabed, 2 ocean (deep), 3 newly flooded land; plus depth band
cat = np.where(wet, np.where(wet0, 2, 3), np.where(wet0, 1, 0)).astype(np.uint8)
dband = np.clip(depth / 500, 0, 15).astype(np.uint8)                 # 500 m bands (0-7.5 km)
hband = np.clip(-depth / 500, 0, 15).astype(np.uint8)                 # height above new sea, 500 m bands
byte = (cat << 6) | np.where(wet, dband, hband).astype(np.uint8) & 63
import base64
out = Path(sys.argv[2]) if len(sys.argv) > 2 else Path('spinstop.js')
out.write_text("// Oceans of a non-spinning Earth (long/earth-stops-spinning/sim/oceans.py). 0.25° grid 1440x720, row 0 = 90°N.\n"
               "// byte>>6: 0 land (still land), 1 dry seabed (newly exposed), 2 ocean (was ocean), 3 flooded land (newly under water); byte&63: 500 m bands of water depth (wet) or height above the new sea (dry).\n"
               f"const SPIN = {{ w: {W}, h: {H}, seaEq: {S[H//2,0]:.0f}, seaPole: {C:.0f}, b64: '{base64.b64encode(byte.tobytes()).decode()}' }};\n"
               "SPIN.arr = () => SPIN._a || (SPIN._a = Uint8Array.from(atob(SPIN.b64), c => c.charCodeAt(0)));\n"
               "// today's elevation / bathymetry in 100 m steps (int8), for animating the oceans draining poleward\n"
               f"SPIN.zb64 = '{base64.b64encode(np.clip(np.round(z / 100), -127, 127).astype(np.int8).tobytes()).decode()}';\n"
               "SPIN.z = () => SPIN._z || (SPIN._z = new Int8Array(Uint8Array.from(atob(SPIN.zb64), c => c.charCodeAt(0)).buffer));\n")
np.save(cache / 'z.npy', z); print('wrote', out, out.stat().st_size // 1024, 'KB')
