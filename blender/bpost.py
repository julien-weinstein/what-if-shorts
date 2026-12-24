# Finishing for Blender One-Shot shorts: haze, dust cards, glow, filmic grade, captions, sound. python3 blender/bpost.py NAME SRC OUT.(mp4|jpg) [frames] ; module gives hud(i), cues(), and optionally cards(i), HAZE, EXPO
import numpy as np, cv2, OpenEXR, sys, os, math, subprocess, importlib
from PIL import Image, ImageDraw, ImageFont
sys.path[:0] = ['blender', 'cine']; W, H = 1080, 1920; FB = '/usr/share/fonts/opentype/inter/InterDisplay-Black.otf'
if not os.path.exists(FB): FB = '/usr/share/fonts/opentype/inter/Inter-Black.otf'
def load(fn):
    f = OpenEXR.File(fn); rgb = z = None; cc = {}
    for p in f.parts:
        for k, c in p.channels.items():
            a = c.pixels
            if 'Combined' in k:
                if a.ndim == 3: rgb = a[..., :3]
                else: cc[k[-1]] = a
            elif 'Depth' in k or k.endswith('.Z') or k.endswith('.V'): z = a if a.ndim == 2 else a[..., 0]
    return (rgb if rgb is not None else np.stack([cc[c] for c in 'RGB'], -1)).astype('f4'), z.astype('f4')
def blob(seed, n=160):
    g = np.random.default_rng(seed); s = np.zeros((n, n), 'f4')
    for k, a in ((4, 1), (8, .7), (16, .45), (32, .3), (64, .15)): s += a * cv2.resize(g.random((k, k)).astype('f4'), (n, n), interpolation=cv2.INTER_CUBIC)
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; r = np.hypot(x, y); s = (s - s.min()) / (s.max() - s.min()); return (np.clip(1 - r, 0, 1) ** .8 * np.clip(s * 2.0 - .55 + .7 * (1 - r), 0, 1)).astype('f4')
B = [blob(i) for i in range(12)]; FC = {}
def font(s): s = int(s); FC.setdefault(s, ImageFont.truetype(FB, s)); return FC[s]
def cardpaint(im, z, cam, C):   # C = pos, radius, alpha, colour, id   (soft billows, sorted back to front)
    h, w = im.shape[:2]; e, tg = np.array(cam['eye'], float), np.array(cam['tgt'], float); f = tg - e; f /= np.linalg.norm(f); rt = np.cross(f, [0, 0, 1]); rt /= np.linalg.norm(rt); up = np.cross(rt, f); F = h / 2 / math.tan(math.radians(cam.get('fov', 50) / 2)); p, r, al, col, ids = C; q = p - e; d = q @ f
    for j in np.argsort(-d):
        if d[j] < r[j] * .25 or al[j] < .004: continue
        cx, cy, R = w / 2 + (q[j] @ rt) / d[j] * F, h / 2 - (q[j] @ up) / d[j] * F, r[j] / d[j] * F; x0, x1, y0, y1 = [int(v) for v in (cx - R, cx + R, cy - R, cy + R)]; a0, a1, b0, b1 = max(0, x0), min(w, x1), max(0, y0), min(h, y1)
        if a1 - a0 < 2 or b1 - b0 < 2 or R > 3 * h: continue
        s = 2 * R / 160; th = ids[j] * 1.7; c, si = math.cos(th) * s, math.sin(th) * s; m = cv2.warpAffine(B[int(ids[j]) % 12], np.array([[c, -si, cx - a0 - 80 * (c - si)], [si, c, cy - b0 - 80 * (si + c)]]), (a1 - a0, b1 - b0)); soft = np.clip((z[b0:b1, a0:a1] - d[j] + r[j] * .5) / r[j], 0, 1); k = (m * soft * al[j])[..., None]; g = np.linspace(1.22, .72, y1 - y0 + 1)[b0 - y0:b1 - y0, None, None]; im[b0:b1, a0:a1] = im[b0:b1, a0:a1] * (1 - k) + col[j] * g * k
    return im
def text(im, items):   # items: (text, x, y, size, colour, alpha, scale)
    for s, x, y, size, col, al, sc in items:
        if al <= .01 or not s: continue
        f = font(size * sc); w = f.getlength(s)
        if w > W - 44: f = font(size * sc * (W - 44) / w); w = f.getlength(s)
        a, b = f.getmetrics(); pad = 40; L = Image.new('L', (int(w) + 2 * pad, a + b + 2 * pad)); ImageDraw.Draw(L).text((pad, pad), s, font=f, fill=255); m = np.asarray(L, 'f4') / 255; k = max(5, int(size * .09) | 1); o = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))); sh = cv2.GaussianBlur(o, (0, 0), size * .10) * .55; x0 = int(x - w / 2 - pad); y0 = int(y - (a + b) / 2 - pad); h_, w_ = m.shape; X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(W, x0 + w_), min(H, y0 + h_)
        if X1 <= X0 or Y1 <= Y0: continue
        sl = np.s_[Y0 - y0:Y1 - y0, X0 - x0:X1 - x0]; R = im[Y0:Y1, X0:X1].astype('f4'); c = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)], 'f4'); oa = (np.maximum(o, sh)[sl] * .92 * al)[..., None]; ma = (m[sl] * al)[..., None]; R = R * (1 - oa) + np.array([12, 14, 22], 'f4') * oa; im[Y0:Y1, X0:X1] = (R * (1 - ma) + c * ma).astype('u1')
    return im
def smear(M, fn, i, im, z):   # module SMEAR(i) -> (sigma in frames, depth, top): blends pixels beyond that depth, and all above the fraction `top` of the picture, over neighbouring frames so scenery racing past streaks instead of flickering
    sg, dep, top = M.SMEAR(i) if hasattr(M, 'SMEAR') else (0, 0, 0)
    if sg < .3: return im
    rows = np.arange(z.shape[0])[:, None] < top * z.shape[0]; mk = lambda q: cv2.erode(cv2.medianBlur(((q > dep) | rows).astype('u1'), 9), np.ones((3, 3), 'u1')).astype('f4'); far = cv2.GaussianBlur(mk(z), (0, 0), 2.); acc = im * 1.; wt = np.ones_like(z)
    for k in range(-int(2 * sg + 1), int(2 * sg + 2)):
        f2 = os.path.join(os.path.dirname(fn), f'{i + k:04d}.exr')
        if k == 0 or not os.path.exists(f2): continue
        a, b = load(f2); w = math.exp(-.5 * (k / sg) ** 2) * mk(b); acc += np.nan_to_num(np.clip(a, 0, 30)) * w[..., None]; wt += w
    return im + (acc / wt[..., None] - im) * far[..., None]
def finish(M, fn, i):
    im, z = load(fn); im = np.nan_to_num(np.clip(im, 0, 30)); im = smear(M, fn, i, im, z); h, w = im.shape[:2]; cam = M.camera(i); d0 = float(np.linalg.norm(np.array(cam['tgt'], float) - cam['eye'])); hz = getattr(M, 'HAZE', None); sky = z > 1e6
    if hz:
        e_, t_ = np.array(cam['eye'], float), np.array(cam['tgt'], float); f_ = (t_ - e_) / d0; r_ = np.cross(f_, [0, 0, 1]); r_ /= np.linalg.norm(r_); u_ = np.cross(r_, f_); F_ = h / 2 / math.tan(math.radians(cam.get('fov', 50) / 2)); el = np.maximum(0, (f_[2] - (np.arange(h) - h / 2) / F_ * u_[2]))[:, None]; k = 1 - np.exp(-np.minimum(z, 1e5) / hz[0]); k = np.where(sky, np.exp(-el * 9) * np.ones_like(z) if hz[2] == 'horizon' else hz[2], k * (1 if hz[2] == 'horizon' else .9)); k = cv2.GaussianBlur(k.astype('f4'), (0, 0), .9)[..., None]; im = im * (1 - k) + np.array(hz[1], 'f4') * k
    C = M.cards(i) if hasattr(M, 'cards') else None
    if C is not None and len(C[0]): im = cardpaint(im, cv2.GaussianBlur(cv2.medianBlur(np.minimum(z, 1e6), 5), (0, 0), 1.6), cam, C)
    im = im.astype('f4') * getattr(M, 'EXPO', 1.); s = h / 1920; gl = np.maximum(im - 1., 0); im = im + .22 * cv2.GaussianBlur(gl, (0, 0), 16 * s) + .12 * cv2.GaussianBlur(gl, (0, 0), 60 * s)
    im = (im * (2.51 * im + .03)) / (im * (2.43 * im + .59) + .14); im = np.clip(im, 0, 1) ** (1 / 2.2); L = im.mean(-1, keepdims=True); im = im + (im - L) * getattr(M, 'SAT', .20); y, x = np.mgrid[-1:1:h * 1j, -1:1:w * 1j]; im = im * (1 - .16 * np.clip(x * x * .5 + y * y * .7 - .3, 0, 1))[..., None]; im = (np.clip(im, 0, 1) * 255).astype('u1')
    if (h, w) != (H, W): im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4); b = cv2.GaussianBlur(im, (0, 0), 1.6); im = cv2.addWeighted(im, 1.35, b, -.35, 0)
    return text(np.ascontiguousarray(im), M.hud(i))
if __name__ == '__main__':
    name, src, out = sys.argv[1:4]; M = importlib.import_module(name); fr = [int(x) for x in sys.argv[4].split(',')] if len(sys.argv) > 4 else list(range(M.N))
    if out.endswith('.jpg'): im = np.hstack([cv2.resize(finish(M, f'{src}/{i:04d}.exr', i), (540, 960), interpolation=cv2.INTER_AREA) for i in fr]); cv2.imwrite(out, im[..., ::-1], [1, 90])
    else:
        import multiprocessing as mp, score; global_ = (M, src); D = M.N / 30
        def job(i): return finish(M, f'{src}/{i:04d}.exr', i).tobytes()
        cv2.setNumThreads(1); (M.audio(out + '.wav') if hasattr(M, 'audio') else score.build(M.cues(), D, out + '.wav', getattr(M, 'MUSIC', {}), [0])); P = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -i {out}.wav -c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -c:a aac -aac_coder fast -b:a 256k -shortest -movflags +faststart {out}'.split(), stdin=subprocess.PIPE)
        with mp.get_context('fork').Pool(4) as p:
            for b in p.imap(job, fr, chunksize=2): P.stdin.write(b)
        P.stdin.close(); P.wait();   # aac_coder fast: the default one adds a click when the sound starts loud
        os.unlink(out + '.wav')
