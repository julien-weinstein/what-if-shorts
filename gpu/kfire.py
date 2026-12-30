"""The simulated fuel fire laid into a drawn picture at the right depth.   python3 gpu/kfire.py PICTURE(without .jpg) FIRE.npz OUT.jpg [kap gain]"""
import sys, os; H_ = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H_, H_ + '/../blender']
import numpy as np, cv2, fireview as V, kview as KV
KAP, GAIN = float(os.environ.get('KAP', .6)), float(os.environ.get('GAIN', 1.6))
def fire(im, c, p):      # im: picture (RGB 0-255), c: its .npz with distance and camera
    if not p: return im
    H, W = im.shape[:2]; L = (im.astype('f4') / 255) ** 2.2; z = cv2.resize(cv2.medianBlur(c['z'].astype('f4'), 5), (W, H), interpolation=cv2.INTER_NEAREST); q = np.load(p)
    if min(q['T'].shape) < 8: return im
    f, a, cs = KV.view(p, c['eye'], c['tgt'], float(c['fov']), W, H, KAP, dep=z, gain=GAIN, aT=float(os.environ.get('AT', .2)), aS=float(os.environ.get('AS', .45))); cs = cv2.GaussianBlur(cs, (0, 0), 5); a = cv2.GaussianBlur(a, (0, 0), .7)[..., None]; f = cv2.GaussianBlur(f, (0, 0), .7)
    hot = cv2.resize(np.minimum(np.maximum(f - .6, 0), 2.5), (W // 4, H // 4), interpolation=cv2.INTER_AREA); s = W / 1080; gl = cv2.resize(cv2.GaussianBlur(hot, (0, 0), 5 * s) * .06 + cv2.GaussianBlur(hot, (0, 0), 30 * s) * .05, (W, H))
    F = V.film(f); x = L * (.45 + .55 * cs[..., None]) * (1 - a) + F * np.clip(a / np.maximum(a, .02), 0, 1) + gl * np.float32([1, .75, .5]) * (1 - .6 * F)
    return (np.clip(x, 0, 1) ** (1 / 2.2) * 255).astype('u1')
if __name__ == '__main__':
    im = cv2.imread(sys.argv[1] + '.jpg')[..., ::-1]; im = cv2.resize(im, (1080, 1920), interpolation=cv2.INTER_LANCZOS4); cv2.imwrite(sys.argv[3], fire(im, np.load(sys.argv[1] + '.npz'), sys.argv[2])[..., ::-1], [1, 92])
