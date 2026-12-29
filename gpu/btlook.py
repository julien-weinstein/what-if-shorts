# quick free pictures of a truck simulation: python3 gpu/btlook.py DIR OUT.jpg f,f,f
import sys, cv2, numpy as np
D, out, fr = sys.argv[1], sys.argv[2], [int(q) for q in sys.argv[3].split(',')]; G = np.load(D + '/mesh.npz'); F, X0 = G['F'], G['X']; H = X0[:, 2].max() - X0[:, 2].min(); col = np.array([[40, 40, 210], [200, 180, 150], [70, 70, 70], [45, 45, 45], [90, 90, 110], [190, 190, 190], [220, 240, 250], [60, 60, 60]], float)[G['part'][F[:, 0]]]; I = []
for f in fr:
    Z = np.load(f'{D}/{f:04d}.npz'); x = Z['x'] / H; al = np.unpackbits(Z['al'])[:len(F)] == 1; a = .75; R = np.array([[np.cos(a), np.sin(a), 0], [.22 * np.sin(a), -.22 * np.cos(a), .975], [-np.sin(a), np.cos(a), .22]]); p = x @ R.T; T = p[F[al]]; c = col[al]; n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; sh = .35 + .65 * abs(n @ np.array([.3, .8, .5])); im = np.full((400, 640, 3), 225, 'u1'); im[330:] = 175
    for k in np.argsort(-T[:, :, 2].mean(1)): cv2.fillConvexPoly(im, np.int32(np.c_[320 + 190 * T[k, :, 0], 330 - 190 * T[k, :, 1]]), (c[k] * sh[k]).tolist(), cv2.LINE_AA)
    cv2.putText(im, str(f), (8, 24), 0, .7, (0, 0, 0), 2); I.append(im)
cv2.imwrite(out, np.vstack([np.hstack(I[i:i + 3]) for i in range(0, len(I), 3)]))
