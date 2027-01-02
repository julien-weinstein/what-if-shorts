"""Real relief for the landscape scenes of long-form #20 (Terrain Tiles).   python3 gpu/sbmaps.py alps|canyon|florida   -> out/sb/m_NAME.npy (metres, float32; row 0 = north)
Flat map round (lat, lon): azimuthal, 2 x half km wide, N pixels."""
import sys, os, math, urllib.request; import numpy as np, cv2; from concurrent.futures import ThreadPoolExecutor; R = 6371.; H_ = os.path.dirname(os.path.abspath(__file__)); os.chdir(H_ + '/..')
M = dict(alps=(46.45, 7.95, 95., 3200, 11), canyon=(36.14, -112.10, 20., 3600, 13), florida=(28.3, -82.6, 480., 3200, 9))
def inv(x, y, LA, LO): r = np.hypot(x, y) + 1e-9; c = r / R; a = math.radians(LA); return np.degrees(np.arcsin(np.cos(c) * math.sin(a) + y * np.sin(c) * math.cos(a) / r)), LO + np.degrees(np.arctan2(x * np.sin(c), r * math.cos(a) * np.cos(c) - y * math.sin(a) * np.sin(c)))
def fwd(la, lo, LA, LO): la, lo, a = np.radians(la), np.radians(lo - LO), math.radians(LA); c = np.arccos(np.clip(math.sin(a) * np.sin(la) + math.cos(a) * np.cos(la) * np.cos(lo), -1, 1)); k = c / np.maximum(np.sin(c), 1e-9); return R * k * np.cos(la) * np.sin(lo), R * k * (math.cos(a) * np.sin(la) - math.sin(a) * np.cos(la) * np.cos(lo))
def get(name):
    f = f'out/sb/m_{name}.npy'
    if os.path.exists(f): return np.load(f)
    LA, LO, H, N, z = M[name]; g = (np.arange(N) + .5) * 2 * H / N - H; X, Y = np.meshgrid(g, -g); la, lo = inv(X, Y, LA, LO); s = 2 ** z * 256; u = (lo + 180) / 360 * s; v = (1 - np.arcsinh(np.tan(np.radians(la))) / np.pi) / 2 * s; a0, b0, a1, b1 = int(u.min() // 256), int(v.min() // 256), int(u.max() // 256), int(v.max() // 256); I = np.zeros(((b1 - b0 + 1) * 256, (a1 - a0 + 1) * 256), 'f4')
    def one(q):
        a, b = q
        for k in range(4):
            try: t = cv2.imdecode(np.frombuffer(urllib.request.urlopen(f'https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{a}/{b}.png', timeout=40).read(), 'u1'), 1).astype('f4'); break
            except Exception: t = None
        I[(b - b0) * 256:(b - b0 + 1) * 256, (a - a0) * 256:(a - a0 + 1) * 256] = t[..., 2] * 256 + t[..., 1] + t[..., 0] / 256 - 32768
    Q = [(a, b) for a in range(a0, a1 + 1) for b in range(b0, b1 + 1)]; list(ThreadPoolExecutor(16).map(one, Q)); h = cv2.remap(I, (u - a0 * 256 - .5).astype('f4'), (v - b0 * 256 - .5).astype('f4'), cv2.INTER_CUBIC); np.save(f, h); print(name, len(Q), 'tiles', h.min(), h.max(), flush=True); return h
if __name__ == '__main__': get(sys.argv[1])
