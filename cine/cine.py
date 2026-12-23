"""cine: photoreal shorts. A short is a Python file with SHOTS = [(name, seconds, fn, sfx)], where fn(s, u, d) fills a Shot at local time u.
   python3 cine/cine.py shorts3d/NAME.py stills 0.1,3,6      -> out/preview/NAME-sheet.jpg
   python3 cine/cine.py shorts3d/NAME.py render              -> videos/NAME.mp4"""
import ctypes as C, numpy as np, cv2, os, sys, math, subprocess, importlib.util, json
from concurrent.futures import ThreadPoolExecutor
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); (W, H), FPS = map(int, os.environ.get('WH', '1080x1920').split('x')), 30   # WH=1920x1080 for long-form
F, I = C.c_float, C.c_int
def st(name, f): return type(name, (C.Structure,), {'_fields_': f})
Cam = st('Cam', [('o', F*3), ('r', F*3), ('u', F*3), ('f', F*3), ('fov', F)])
Body = st('Body', [('c', F*3), ('r', F), ('rot', F*9), ('type', I)] + [(k, F) for k in 'burn cloud night melt crack atmo spin seed'.split()])
Heat = st('Heat', [('p', F*3)] + [(k, F) for k in 'r w ring ringw temp'.split()])
Vol = st('Vol', [('c', F*3), ('a', F*3), ('kind', I)] + [(k, F) for k in 'r0 len ang thick dens temp t seed'.split()])
Light = st('Light', [('p', F*3), ('col', F*3)])
Scene = st('Scene', [('W', I), ('H', I), ('spp', I), ('frame', I), ('c0', Cam), ('c1', Cam), ('sun', F*3), ('sunI', F), ('sunDisc', F), ('nb', I), ('nh', I), ('nv', I), ('nl', I), ('sdf', I), ('smk', F), ('disp', F), ('starI', F), ('time', F),
  ('b', Body*10), ('h', Heat*8), ('v', Vol*6), ('l', Light*4), ('ground', I)] + [(k, F) for k in 'hazeKm seaAmp tsuZ tsuH tsuW cityH cityLit frontZ frontH frontT cloudCov terrAmp skyGain red bhOut bhBright bhTilt bhSpin bhRain bhGlow ice'.split()])
v3 = lambda *a: np.array(a, float)
def nrm(a): a = np.asarray(a, float); return a / max(1e-12, np.linalg.norm(a))
def ss(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t*t*(3-2*t)
def lerp(a, b, t): return a + (b - a) * t
def clamp(x, a=0., b=1.): return max(a, min(b, x))
def rotY(a): c, s = math.cos(a), math.sin(a); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def rotX(a): c, s = math.cos(a), math.sin(a); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def rotZ(a): c, s = math.cos(a), math.sin(a); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])
def facing(lon, lat, d):
    """world->local rotation that puts (lon, lat in degrees) on the side facing world direction d, north roughly up"""
    lo, la = math.radians(lon), math.radians(lat); ln = v3(math.cos(la)*math.sin(lo), math.sin(la), math.cos(la)*math.cos(lo)); le = nrm(np.cross([0, 1, 0], ln)); lu = np.cross(ln, le)
    d = nrm(d); up = v3(0, 1, 0) if abs(d[1]) < .95 else v3(0, 0, -1); we = nrm(np.cross(up, d)); wu = np.cross(d, we); return np.outer(ln, d) + np.outer(le, we) + np.outer(lu, wu)
def shake(t, amp, seed=0): return amp * v3(*[sum(math.sin(t * f * 6.283 + seed + k * 2.1 + f) / (j + 1) for j, f in enumerate((2.3, 4.1, 7.7))) for k in range(3)]) / 1.6

class Shot:
    def __init__(s):
        s.bodies, s.heats, s.vols, s.lights, s.rocks, s.txt, s.k = [], [], [], [], [], [], dict(sunI=3.0, sunDisc=1.0, starI=0.35, hazeKm=14, skyGain=1.0, bhOut=14, bhBright=1.0, bhSpin=1.0)
        s.sun = nrm([-.6, .3, .7]); s.exp = 1.0; s.bloom = 1.0; s.fade = 0.0; s.flash = 0.0; s.sil = None; s.over = None; s.post = None
    def cam(s, o, look, fov=40, roll=0, up=(0, 1, 0)):
        o = np.asarray(o, float); f = nrm(np.asarray(look, float) - o); r = nrm(np.cross(f, up)); u = np.cross(r, f); a = math.radians(roll); s.C = (o, r*math.cos(a) + u*math.sin(a), u*math.cos(a) - r*math.sin(a), f, math.tan(math.radians(fov / 2)))
    def body(s, c, r, type=0, rot=None, burn=0, cloud=1, night=1, melt=0, crack=0, atmo=None, spin=0, seed=0): s.bodies.append((c, r, rot if rot is not None else np.eye(3), type, burn, cloud, night, melt, crack, (1 if type in (0, 2, 3, 5, 6, 7, 9, 10) else 0) if atmo is None else atmo, spin, seed))
    def heat(s, p, r, w=.1, ring=0, ringw=.02, temp=1.3): s.heats.append((p, r, w, ring, ringw, temp))
    def vol(s, c, a, kind=0, r0=0, len=1, ang=.6, thick=.1, dens=5, temp=1.2, t=0, seed=0): s.vols.append((c, nrm(a), kind, r0, len, ang, thick, dens, temp, t, seed))
    def light(s, p, col): s.lights.append((p, col))
    def set(s, **k): s.k.update(k)
    def text(s, lines, y=430, size=120, col='#ffffff', at=0.0, out=99, x=None, align='c'): s.txt.append((tuple(lines) if isinstance(lines, (list, tuple)) else (lines,), y, size, col, at, out, W / 2 if x is None else x, align))
    def pack(s, s1, frame, spp, t, w, h):
        q = Scene(W=w, H=h, spp=spp, frame=frame, nb=len(s.bodies), nh=len(s.heats), nv=len(s.vols), nl=len(s.lights))
        for nm, z in (('c0', s), ('c1', s1)):
            c = getattr(q, nm); c.o[:], c.r[:], c.u[:], c.f[:], c.fov = *[list(map(float, x)) for x in z.C[:4]], z.C[4]
        q.sun[:] = list(nrm(s.sun)); q.time = t
        for a, x in zip(q.b, s.bodies): a.c[:] = list(map(float, x[0])); a.r = x[1]; a.rot[:] = list(map(float, np.asarray(x[2]).ravel())); a.type = x[3]; [setattr(a, k, float(v)) for k, v in zip('burn cloud night melt crack atmo spin seed'.split(), x[4:])]
        for a, x in zip(q.h, s.heats): a.p[:] = list(map(float, x[0])); [setattr(a, k, float(v)) for k, v in zip('r w ring ringw temp'.split(), x[1:])]
        for a, x in zip(q.v, s.vols): a.c[:] = list(map(float, x[0])); a.a[:] = list(map(float, x[1])); a.kind = x[2]; [setattr(a, k, float(v)) for k, v in zip('r0 len ang thick dens temp t seed'.split(), x[3:])]
        for a, x in zip(q.l, s.lights): a.p[:] = list(map(float, x[0])); a.col[:] = list(map(float, x[1]))
        for k, v in s.k.items(): setattr(q, k, type(getattr(q, k))(v))
        return q
    def proj(s, P, w, h):
        o, r, u, f, tf = s.C; d = P - o; z = d @ f; zz = np.maximum(z, 1e-6); return (d @ r / zz / tf + 1) * w / 2, (1 - d @ u / zz / tf * (w / h)) * h / 2, z, w / 2 / tf / zz

LIB = None
def lib():
    global LIB
    if LIB: return LIB
    L = C.CDLL(HERE + '/build/cine.so'); LIB = L; L.keep = []
    for i, (n, w, h) in enumerate((('earth', 4096, 2048), ('earth2', 4096, 2048), ('moon', 8192, 4096), ('stars', 4096, 2048), ('planets', 2048, 5136))):
        a = np.memmap(f'{HERE}/tex/{n}.raw', np.int32, 'r'); L.keep.append(a); L.setTex(i, w, h, a.ctypes.data_as(C.POINTER(C.c_int32)))
    return L
FP = C.POINTER(F)
def trace(s, s1, frame, spp, t, w, h, pool=None):
    L = lib(); q = s.pack(s1, frame, spp, t, w, h); img = np.zeros((h, w, 3), np.float32); dep = np.zeros((h, w), np.float32); pi, pd = img.ctypes.data_as(FP), dep.ctypes.data_as(FP)
    if pool: list(pool.map(lambda y: L.renderRows(C.byref(q), y, min(h, y + 16), pi, pd), range(0, h, 16)))
    else: L.renderRows(C.byref(q), 0, h, pi, pd)
    if s.rocks:
        A = np.concatenate([r[0] for r in s.rocks]); B = np.concatenate([r[0] for r in s1.rocks]); R = np.concatenate([np.broadcast_to(r[1], len(r[0])) for r in s.rocks]); T = np.concatenate([np.broadcast_to(r[2], len(r[0])) for r in s.rocks]); G = np.concatenate([np.broadcast_to(r[3], len(r[0])) for r in s.rocks])
        x0, y0, z, k = s.proj(A, w, h); x1, y1, z1, _ = s1.proj(B, w, h); d = np.linalg.norm(A - s.C[0], axis=1); seed = np.arange(len(A)) * .37 % 97 + 1
        Q = np.stack([x0, y0, x1, y1, R * k, d, T, seed, G], 1).astype(np.float32); ok = (z > 1e-3) & (z1 > 1e-3) & (x0 > -400) & (x0 < w + 400) & (y0 > -400) & (y0 < h + 400) & (R > 0); Q = Q[ok]; Q = np.ascontiguousarray(Q[np.argsort(-Q[:, 5])]); sc = (F*3)(*map(float, nrm(s.sun)))
        L.drawRocks(w, h, pi, pd, len(Q), Q.ctypes.data_as(FP), sc, F(s.k['sunI']))
    return img, dep

# ---------------------------------------------------------------- post
def aces(x): return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1)
_vig = {}
def finish(img, s, frame, u):
    h, w = img.shape[:2]; img = img * s.exp * (1 + s.flash * 4); sc = min(w, h) / 1080
    b = cv2.resize(img, (w // 4, h // 4), interpolation=cv2.INTER_AREA); br = np.maximum(b - .75, 0); acc = np.zeros_like(b)
    for k, (sg, g) in enumerate(((3, .34), (9, .22), (26, .15), (60, .09))): 
        f = 1 if sg < 10 else 4; z = cv2.resize(br, (b.shape[1] // f, b.shape[0] // f), interpolation=cv2.INTER_AREA) if f > 1 else br; z = cv2.GaussianBlur(z, (0, 0), sg * sc / f); acc += (cv2.resize(z, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_LINEAR) if f > 1 else z) * g
    st_ = cv2.GaussianBlur(np.maximum(b - 4, 0), (0, 0), sigmaX=60 * sc, sigmaY=1.2) * v3(.10, .13, .2).astype(np.float32); acc += st_
    img = img + cv2.resize(acc, (w, h), interpolation=cv2.INTER_LINEAR) * s.bloom * .62
    if (w, h) not in _vig: y, x = np.mgrid[0:h, 0:w]; _vig[w, h] = (1 - .34 * np.clip(((x / w - .5)**2 * 1.5 + (y / h - .5)**2) * 2, 0, 1) ** 1.3)[..., None].astype(np.float32)
    img = aces(img * _vig[w, h] * .82); L = img @ np.float32([.3, .59, .11]); img = L[..., None] + (img - L[..., None]) * 1.14
    img = np.clip(img, 0, 1) ** (1 / 2.2); rng = np.random.default_rng(frame); g = rng.standard_normal((h // 2 + 1, w // 2 + 1), np.float32); g = cv2.resize(g, (w, h), interpolation=cv2.INTER_LINEAR); img = img + (g * .017)[..., None]
    if s.fade: img = img * (1 - s.fade)
    return np.clip(img * 255 + .5, 0, 255).astype(np.uint8)
_f = {}
def font(size, wt='Black'):
    k = (int(size), wt)
    if k not in _f: _f[k] = ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{wt}.otf', int(size))
    return _f[k]
_tc = {}
def textimg(lines, size, col):
    """lines: str, or (str, scale, colour). Heavy type with a soft shadow, premultiplied RGBA."""
    key = (lines, size, col)
    if key in _tc: return _tc[key]
    L = [(x, 1, col) if isinstance(x, str) else (x[0], x[1], x[2] if len(x) > 2 else col) for x in lines]; fs = [font(size * k, 'Black' if k > .5 else 'ExtraBold') for _, k, _ in L]; ws = [f.getlength(t) for f, (t, _, _) in zip(fs, L)]
    pad = int(60 + size * .3); w = int(max(ws)) + pad * 2; hs = [size * k * (1.12 if k > .5 else 1.3) for _, k, _ in L]; h = int(sum(hs)) + pad * 2; a = Image.new('RGBA', (w, h), (0, 0, 0, 0)); m = Image.new('L', (w, h), 0); d, dm = ImageDraw.Draw(a), ImageDraw.Draw(m); y = pad
    for (t, k, c), f, wd, hh in zip(L, fs, ws, hs): x = (w - wd) / 2; dm.text((x, y), t, font=f, fill=255, stroke_width=max(2, int(size * k * .05)), stroke_fill=255); d.text((x, y), t, font=f, fill=c); y += hh
    A = np.asarray(a).astype(np.float32) / 255; M = np.asarray(m).astype(np.float32) / 255; sh = np.clip(cv2.GaussianBlur(M, (0, 0), size * .10) * 1.0 + cv2.GaussianBlur(M, (0, 0), size * .03) * .8, 0, 1) * .8
    al = A[..., 3:4]; out = np.dstack([A[..., :3] * al, al + sh[..., None] * (1 - al)]); _tc[key] = out; return out
def put(img, T, cx, cy, sc=1., op=1.):
    if op <= 0: return
    h, w = T.shape[:2]; M = np.float32([[sc, 0, cx - w * sc / 2], [0, sc, cy - h * sc / 2]]); y0, y1 = max(0, int(cy - h*sc/2) - 2), min(img.shape[0], int(cy + h*sc/2) + 3)
    if y1 <= y0: return
    M[1, 2] -= y0; O = cv2.warpAffine(T, M, (img.shape[1], y1 - y0), flags=cv2.INTER_LINEAR if sc > .8 else cv2.INTER_AREA) * op; R = img[y0:y1].astype(np.float32); R = R * (1 - O[..., 3:4]) + O[..., :3] * 255; img[y0:y1] = np.clip(R, 0, 255).astype(np.uint8)
def captions(img, s, u, d):
    for lines, y, size, col, at, out, x, al in s.txt:
        if u < at or u > out: continue
        k = u - at; pop = 1 + .22 * math.exp(-k * 11) * (1 if at > 0 else 0) + .012 * k; op = min(1, k * 14) if at > 0 else 1; op *= min(1, (out - u) * 10) if out < 90 else 1; T = textimg(lines, size, col); tw = T.shape[1] - 2 * (60 + size * .3); mx = min(1, (W - 40) / tw); put(img, T, x, y, min(pop * mx, (W - 16) / tw), op)

def load(p): sp = importlib.util.spec_from_file_location('short', p); m = importlib.util.module_from_spec(sp); sys.path.insert(0, HERE); sp.loader.exec_module(m); return m
def at(m, t):
    a = 0
    for i, sh in enumerate(m.SHOTS):
        if t < a + sh[1] - 1e-6 or i == len(m.SHOTS) - 1: return i, t - a, sh
        a += sh[1]
def frame(m, t, fr, spp=None, scale=1., pool=None):
    i, u, sh = at(m, t); s, s1 = Shot(), Shot(); sh[2](s, u, sh[1]); sh[2](s1, u + .5 / FPS, sh[1]); w, h = int(W * scale) // 8 * 8, int(H * scale) // 8 * 8; rs = getattr(m, 'RES', {}).get(sh[0], 1.0); rw, rh = int(w * rs), int(h * rs)
    img, dep = trace(s, s1, fr, spp or getattr(m, 'SPP', 3), u + i * 7, rw, rh, pool)
    if rs != 1: dep = cv2.resize(dep, (w, h), interpolation=cv2.INTER_NEAREST)
    if rs != 1: img = cv2.resize(img, (w, h), interpolation=cv2.INTER_CUBIC); img = np.maximum(img, 0)
    if s.over: img = s.over(img, dep, fr, u, pool)
    out = finish(img, s, fr, u)
    if (w, h) != (W, H): out = cv2.resize(out, (W, H))
    if s.post: out = s.post(out, u, sh[1])
    captions(out, s, u, sh[1]); return out
def total(m): return sum(x[1] for x in m.SHOTS)
def cues(m):
    a, S = 0, []
    for sh in m.SHOTS: S += [[max(0, a + x[0])] + list(x[1:]) for x in (sh[3] if len(sh) > 3 else [])]; a += sh[1]
    return S
def main():
    p, mode = sys.argv[1], sys.argv[2]; m = load(p); name = os.path.basename(p)[:-3]; D = total(m); os.makedirs(ROOT + '/out/preview', exist_ok=True)
    if mode == 'stills':
        import time; a = sys.argv[3] if len(sys.argv) > 3 else 'mid'; ts = []; c = 0; sc = float(os.environ.get('SC', '.5')); cv2.setNumThreads(4)
        if a == 'mid' or a[0] == 'f': fr = [.5] if a == 'mid' else [float(x) for x in a[1:].split('/')]; 
        for sh in m.SHOTS:
            if a == 'mid' or a[0] == 'f': ts += [c + sh[1] * x for x in fr]
            c += sh[1]
        ts = ts or [float(x) for x in a.split(',')]; im = []
        with ThreadPoolExecutor(4) as pool:
            for t in ts: t0 = time.time(); im.append(frame(m, t, int(t * FPS), int(os.environ.get('SPP', 2)), sc, pool)); print(f'{t:.2f}s {at(m, t)[2][0]} {time.time() - t0:.2f}s', flush=True)
        n = min(len(im), int(os.environ.get('COLS', 5))); tw = int(os.environ.get('TW', 432)); th = tw * H // W; S = Image.new('RGB', (tw * n, th * ((len(im) + n - 1) // n)))
        for k, x in enumerate(im): S.paste(Image.fromarray(x).resize((tw, th), Image.LANCZOS), (k % n * tw, k // n * th))
        S.save(f'{ROOT}/out/preview/{name}-sheet.jpg', quality=92); return
    N = round(D * FPS); nw = int(os.environ.get('NW', 4)); lib(); parts = []; base = f'{ROOT}/out/{name}'
    chunk = 30; jobs = [(k, min(N, k + chunk)) for k in range(0, N, chunk)]; os.makedirs(base + '.d', exist_ok=True)
    pids = []
    import multiprocessing as mp; nxt = mp.Value('i', int(os.environ.get('FROM', 0)))   # shared queue: a free worker takes the next chunk; FROM=25 re-renders only from second 25 on, TO=30 stops before second 30
    for w in range(nw):
        pid = os.fork()
        if pid == 0:
            cv2.setNumThreads(1); ok = 1
            try:
                while True:
                    with nxt.get_lock(): j = nxt.value; nxt.value += 1
                    if j >= min(len(jobs), int(os.environ.get('TO', 10**9))): break
                    a, b = jobs[j]
                    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-threads', '1', '-preset', 'veryfast', '-crf', '12', '-pix_fmt', 'yuv420p', f'{base}.d/{j:04d}.mp4'], stdin=subprocess.PIPE)
                    for f in range(a, b): ff.stdin.write(frame(m, f / FPS, f).tobytes())
                    ff.stdin.close(); ff.wait(); print(f'chunk {j + 1}/{len(jobs)}', flush=True)
                ok = 0
            except Exception: import traceback; traceback.print_exc()
            finally: os._exit(ok)
        pids.append(pid)
    if any([os.waitpid(p, 0)[1] for p in pids]): sys.exit('FAILED')
    open(base + '.txt', 'w').write('\n'.join(f"file '{base}.d/{j:04d}.mp4'" for j in range(len(jobs))))
    sys.path.insert(0, HERE); import score; (m.AUDIO(cues(m), base + '.wav') if hasattr(m, 'AUDIO') else score.build(cues(m), D, base + '.wav', getattr(m, 'MUSIC', {}), [sum(x[1] for x in m.SHOTS[:i]) for i in range(len(m.SHOTS))]))
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', base + '.txt', '-i', base + '.wav', '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-maxrate', '22M', '-bufsize', '30M', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', '-shortest', f'{ROOT}/videos/{name}.mp4'], check=True); print('DONE', flush=True)
if __name__ == '__main__': main()
