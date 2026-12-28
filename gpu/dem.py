# Real heights around Mount Everest from the public terrain tiles (AWS "terrarium"). python3 gpu/dem.py -> out/dem/everest.npz (34 m, +-17 km), out/dem/wide.npz (135 m, +-95 km)
import math, os, urllib.request, numpy as np, io; from PIL import Image; from concurrent.futures import ThreadPoolExecutor
LAT, LON = 27.9881, 86.9250; os.makedirs('out/dem', exist_ok=True)
def grab(z, half, sub):
    n = 2 ** z; X = (LON + 180) / 360 * n; Y = (1 - math.asinh(math.tan(math.radians(LAT))) / math.pi) / 2 * n; x0, y0 = int(X) - half, int(Y) - half; N = 2 * half + 1; T = 256 // sub; H = np.zeros((N * T, N * T), 'f4')
    def g(k): b = urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x0 + k[0]}/{y0 + k[1]}.png', timeout=30).read(); a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(float); return k, (a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768).reshape(T, sub, T, sub).mean((1, 3))
    with ThreadPoolExecutor(10) as e:
        for (i, j), a in e.map(g, [(i, j) for i in range(N) for j in range(N)]): H[j * T:j * T + T, i * T:i * T + T] = a
    return H, 40075016.7 / n / T * math.cos(math.radians(LAT)), (Y - y0) * T, (X - x0) * T
H, res, _, _ = grab(12, 2, 1); c = np.unravel_index(H[400:800, 400:800].argmax(), (400, 400)); np.savez_compressed('out/dem/everest.npz', H=H.round(1), res=res, py=c[0] + 400, px=c[1] + 400)
H, res, py, px = grab(11, 5, 2); np.savez_compressed('out/dem/wide.npz', H=H.round().astype('i2'), res=res, py=py, px=px)
