"""In-between pictures of a gas simulation: draw the two saved moments on either side, find how the smoke moved between them, and slide both along that motion.   between(draw, x): draw(j) -> (colour, alpha, shade or None)"""
import numpy as np, cv2
def between(draw, x, n):
    x = min(max(x, 0.), n - 1.); j = int(x); w = x - j
    if w < .02 or j + 1 >= n: return draw(j)
    if w > .98: return draw(j + 1)
    A, B = draw(j), draw(j + 1); H, W = A[1].shape; q = min(1., 640 / W); s = (int(W * q), int(H * q)); g = lambda P: (np.clip((np.log1p(np.maximum(P[0], 0) * 2).mean(-1) * 110 + P[1] * 60), 0, 255)).astype('u1')
    a, b = [cv2.resize(g(P), s, interpolation=cv2.INTER_AREA) for P in (A, B)]
    if a.max() < 3 and b.max() < 3: return tuple(p if p is None else (p * (1 - w) + r * w).astype('f4') for p, r in zip(A, B))
    f = [cv2.resize(cv2.GaussianBlur(cv2.calcOpticalFlowFarneback(p, r, None, .5, 5, 21, 3, 7, 1.5, cv2.OPTFLOW_FARNEBACK_GAUSSIAN), (0, 0), 3), (W, H)) / q for p, r in ((a, b), (b, a))]; y, x_ = np.mgrid[0:H, 0:W].astype('f4')
    m = lambda P, f_, k: [None if p is None else cv2.remap(np.asarray(p, 'f4'), x_ - f_[..., 0] * k, y - f_[..., 1] * k, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE) for p in P]
    A, B = m(A, f[0], w), m(B, f[1], 1 - w); return tuple(None if p is None or r is None else p * (1 - w) + r * w for p, r in zip(A, B))
