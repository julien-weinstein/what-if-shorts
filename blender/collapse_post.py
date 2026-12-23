# Blender test, step 3: haze, mist, dust, glow and grade on top of the Cycles frames -> video frames.  python3 blender/collapse_post.py SRC_DIR OUT.(mp4|jpg) [frames]
import numpy as np, cv2, OpenEXR, sys, os, math, subprocess
sys.path.insert(0, 'blender'); N, FPS, SPEED, V, Y0 = 96, 30, 1.32, 38., 32.
def load(fn):
    ch = OpenEXR.File(fn).parts[0].channels if len(OpenEXR.File(fn).parts) == 1 else {k: v for p in OpenEXR.File(fn).parts for k, v in p.channels.items()}; rgb = z = None; cc = {}
    for k, c in ch.items():
        p = c.pixels
        if 'Combined' in k: 
            if p.ndim == 3: rgb = p[..., :3]
            else: cc[k[-1]] = p
        elif 'Depth' in k or k.endswith('.Z') or k.endswith('.V'): z = p if p.ndim == 2 else p[..., 0]
    return (rgb if rgb is not None else np.stack([cc[c] for c in 'RGB'], -1)).astype('f4'), z.astype('f4')
def shake(u): a = 1.1 * np.exp(-max(0, u - .30) * 1.1) * (u > .30) + .12; return a * np.array([math.sin(u * 31) + .6 * math.sin(u * 47 + 1), 0, math.sin(u * 37 + 2) + .5 * math.sin(u * 53)]) * .5
def camera(u): k = u / (N / FPS); return np.array([-46 - 6 * k, -168 - 14 * k, 30 + 12 * k]) + shake(u) * .5, np.array([2, 0, 63 - 9 * k]) + shake(u)
def front(x, t): return Y0 - V * t + 7 * np.sin(x * .021 + .6) + 4 * np.sin(x * .053 + 2) + .000315 * x * x - 6
def blob(seed, n=128):
    g = np.random.default_rng(seed); s = np.zeros((n, n), 'f4')
    for k, a in ((4, 1), (8, .6), (16, .35), (32, .2)): s += a * cv2.resize(g.random((k, k)).astype('f4'), (n, n), interpolation=cv2.INTER_CUBIC)
    y, x = np.mgrid[-1:1:n * 1j, -1:1:n * 1j]; r = np.hypot(x, y); s = (s - s.min()) / (s.max() - s.min()); return (np.clip(1 - r, 0, 1) ** 1.1 * np.clip(s * 1.7 - .35 + .5 * (1 - r), 0, 1)).astype('f4')
B = [blob(i) for i in range(12)]; g = np.random.default_rng(3); K = 1500
CT, CX, CK, CS = g.uniform(-2.5, 4.6, K), g.uniform(-230, 230, K), g.random(K), g.random(K); near = g.random(K) < .3; CX[near] = g.normal(0, 14, near.sum()); HIT = near
def cards(t):
    a = t - CT; y0 = front(CX, CT); lip = CK < .6; drift = np.where(lip, 26., 30.); p = np.stack([CX + (CS - .5) * 14 * a, y0 + np.where(lip, 5, -20) - drift * a, np.where(lip, 60 + 8 * np.sin(CX * .19 + 5 * np.sin(CX * .043) + CT * 2) + 9 * a - 5 * a * a, 7 + 9 * a)], 1); r = (5 + 9 * CS) + 11 * a; al = .30 * np.clip(a * 4, 0, 1) * np.clip(1 - a / 2.4, 0, 1); col = np.tile([.62, .67, .69], (K, 1)); m = HIT & (CT > .75)
    p[m, 1] = 4 - 22 * a[m] - 14 * CS[m]; p[m, 2] = 8 + 62 * CK[m] - 14 * a[m] * (1 - CS[m]); col[m] = np.where(CS[m, None] < .5, [.36, .33, .29], [.62, .66, .67]); al[HIT & (CT <= .75)] *= .3; k = (a > 0) & (a < 2.4) & (p[:, 2] > -4); return p[k], r[k], al[k], col[k], np.arange(K)[k]
def finish(fn, i):
    im, z = load(fn); H, W = im.shape[:2]; u = i / FPS; t = u * SPEED; e, tg = camera(u); f = tg - e; f /= np.linalg.norm(f); rt = np.cross(f, [0, 0, 1]); rt /= np.linalg.norm(rt); up = np.cross(rt, f); F = H / 2 / math.tan(math.radians(28)); im = np.minimum(im, 12); z = np.minimum(z, 4000); sky = z > 3000
    yy = (np.arange(H) - H / 2) / F; el = (f[2] - yy * up[2])[:, None]; hz = np.array([.40, .42, .43]); hw = e[2] + el * np.minimum(z, 900); den = .0008 * np.exp(-np.clip(hw, 0, 300) / 90); fog = (1 - np.exp(-den * z))[..., None] * np.where(sky, .8, 1)[..., None]; im = im * (1 - fog) + hz * fog
    z = cv2.GaussianBlur(cv2.medianBlur(z, 5), (0, 0), 2.2 * H / 1920); p, r, al, col, ids = cards(t); q = p - e; d = q @ f; o = np.argsort(-d)
    for j in o:
        if d[j] < 12: continue
        cx, cy, R = W / 2 + (q[j] @ rt) / d[j] * F, H / 2 - (q[j] @ up) / d[j] * F, r[j] / d[j] * F; x0, x1, y0, y1 = [int(v) for v in (cx - R, cx + R, cy - R, cy + R)]; a0, a1, b0, b1 = max(0, x0), min(W, x1), max(0, y0), min(H, y1)
        if a1 - a0 < 2 or b1 - b0 < 2 or R > H: continue
        s = 2 * R / 128; th = ids[j] * 1.7 + u * .4 * (1 if ids[j] % 2 else -1); c, si = math.cos(th) * s, math.sin(th) * s; A = np.array([[c, -si, cx - a0 - 64 * (c - si)], [si, c, cy - b0 - 64 * (si + c)]], 'f8'); m = cv2.warpAffine(B[ids[j] % 12], A, (a1 - a0, b1 - b0), flags=cv2.INTER_LINEAR); soft = np.clip((z[b0:b1, a0:a1] - d[j] + r[j] * .5) / (r[j] * 1.), 0, 1); k = (m * soft * al[j])[..., None]; im[b0:b1, a0:a1] = im[b0:b1, a0:a1] * (1 - k) + col[j] * np.linspace(1.12, .85, y1 - y0 + 1)[b0 - y0:b1 - y0, None, None] * k
    im = im.astype('f4'); s = H / 1920; gl = np.maximum(im - .9, 0); im = im + .25 * cv2.GaussianBlur(gl, (0, 0), 14 * s) + .15 * cv2.GaussianBlur(gl, (0, 0), 50 * s)
    im = im * .95; im = (im * (2.51 * im + .03)) / (im * (2.43 * im + .59) + .14); im = np.clip(im, 0, 1) ** (1 / 2.2); im = np.clip(im, 0, 1); L = im.mean(-1, keepdims=True); im = im + (im - L) * .18 + (L - .5) * np.array([.05, .01, -.05]); y, x = np.mgrid[-1:1:H * 1j, -1:1:W * 1j]; im = im * (1 - .20 * np.clip(x * x * .5 + y * y * .7 - .25, 0, 1))[..., None]; im = im + np.random.default_rng(i).normal(0, .010, (H, W, 1)); return (np.clip(im, 0, 1) * 255).astype('u1')
if __name__ == '__main__':
    src, out = sys.argv[1:3]; fr = [int(x) for x in sys.argv[3].split(',')] if len(sys.argv) > 3 else range(N)
    if out.endswith('.jpg'): cv2.imwrite(out, np.hstack([finish(f'{src}/{i:04d}.exr', i) for i in fr])[..., ::-1], [1, 92])
    else:
        P = None
        for i in fr:
            a = finish(f'{src}/{i:04d}.exr', i)
            if P is None: P = subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {a.shape[1]}x{a.shape[0]} -r {FPS} -i - -vf scale=1080:1920:flags=lanczos -c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -movflags +faststart {out}'.split(), stdin=subprocess.PIPE)
            P.stdin.write(a.tobytes())
        P.stdin.close(); P.wait()
