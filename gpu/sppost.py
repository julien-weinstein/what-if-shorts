# Captions, grade, sound and MP4 of #198.   python3 gpu/sppost.py still f0,f1 OUT.jpg | part K N | sound | join      (FD = folder with the Blender frames)
import sys, os, math, subprocess, glob; os.chdir(os.path.dirname(os.path.abspath(__file__)) + '/..'); sys.path[:0] = ['blender', 'cine', 'gpu']
import numpy as np, cv2, bpost, spfilm as FM; from spfilm import sm, FPS, N, S, FR, T0
W, H = 1080, 1920; FD = os.environ.get('FD', 'out/sp/f'); WHT, YEL = '#ffffff', '#ffd23c'; OUT = 'videos/198-cargo-ship.mp4'
# shot, from, to (seconds after the shot starts), text, y, size, colour
CAP = [('cold', -1, 1.9, "WHAT IF A CARGO SHIP", 210, 92, WHT), ('cold', -1, 1.9, "DIDN'T STOP?", 350, 158, YEL),
 ('a1', 0, 4.4, '20 km/h', 190, 190, YEL), ('b1', 0, 4.0, '100 km/h', 190, 190, YEL), ('c1', 0, 5.2, '1,000 km/h', 190, 180, YEL),
 ('h1', 0, 4.4, '10,000 km/h', 190, 165, YEL), ('m1', 0, 2.3, '100,000 km/h', 190, 150, YEL), ('m1', .5, 2.3, '= 18 megatons of TNT', 330, 84, WHT),
 ('m2', .4, 2.6, '490 m WAVE', 190, 170, YEL), ('m3', 2.0, 3.4, 'Still not stopping.', 1440, 104, WHT)]
def items(f):
    t = f / FPS; o = []
    for n, a, b, tx, y, z, c in CAP:
        A, B = (T0[n] + a if a >= 0 else -9), T0[n] + b
        if A - .01 <= t < B: d = t - A; o.append((tx, W / 2, y, z, c, sm(d / .07 + .3) * sm((B - t) / .07 + .2), 1 + .12 * math.exp(-max(0, d) * 14)))
    return o
YY, XX = np.mgrid[0:H, 0:W].astype('f4'); VG = (1 - .14 * np.clip(np.hypot((XX / W - .5), (YY / H - .5)) * 1.5 - .4, 0, 1) ** 1.5)[..., None]
def grade(im): x = im.astype('f4') / 255; g = x.mean(2, keepdims=True); x = np.clip(g + (x - g) * 1.28, 0, 1); x = np.clip(x * .76 + .30 * x * x * (3 - 2 * x), 0, 1); return x * VG
def frame(f): im = cv2.imread(f'{FD}/{f:05d}.jpg')[..., ::-1]; im = cv2.resize(im, (W, H), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != W else im; return bpost.text((np.clip(grade(im), 0, 1) * 255).astype('u1').copy(), items(f))
if __name__ == '__main__':
    m = sys.argv[1]
    if m == 'still': CW = int(os.environ.get('CW', 270)); R = [cv2.resize(frame(int(f)), (CW, CW * 16 // 9), interpolation=cv2.INTER_AREA) for f in sys.argv[2].split(',')]; c = int(os.environ.get('COL', 8)); R += [R[0] * 0] * (-len(R) % c); cv2.imwrite(sys.argv[3], np.vstack([np.hstack(R[i:i + c]) for i in range(0, len(R), c)])[..., ::-1])
    if m == 'part': k, n = int(sys.argv[2]), int(sys.argv[3]); a, b = N * k // n, N * (k + 1) // n; p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-pix_fmt', 'yuv420p', '-threads', '1', f'out/sp/p{k:02d}.mp4'], stdin=subprocess.PIPE); [p.stdin.write(frame(f).tobytes()) for f in range(a, b)]; p.stdin.close(); p.wait()
    if m == 'join': open('out/sp/list.txt', 'w').write(''.join(f"file '{os.path.abspath(x)}'\n" for x in sorted(glob.glob('out/sp/p??.mp4')))); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', 'out/sp/list.txt', '-i', 'out/sp/mix.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '256k', '-movflags', '+faststart', OUT], check=True); print(OUT)
