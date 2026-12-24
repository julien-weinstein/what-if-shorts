import cv2, numpy as np
def between(a, b):   # the frame halfway between two frames, by optical flow in both directions
    ga, gb = cv2.cvtColor(a, cv2.COLOR_BGR2GRAY), cv2.cvtColor(b, cv2.COLOR_BGR2GRAY); d = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); f, g = d.calc(ga, gb, None), d.calc(gb, ga, None); h, w = ga.shape; X, Y = np.meshgrid(np.arange(w, dtype='f4'), np.arange(h, dtype='f4'))
    wa = lambda im, F, k: cv2.remap(im, X + F[..., 0] * k, Y + F[..., 1] * k, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    A, B = wa(a, g, .5).astype('f4'), wa(b, f, .5).astype('f4'); ca = np.linalg.norm(g + wa(f, g, 1.), axis=2); cb_ = np.linalg.norm(f + wa(g, f, 1.), axis=2); wA = 1 / (1 + cv2.GaussianBlur(ca, (0, 0), 2)); wB = 1 / (1 + cv2.GaussianBlur(cb_, (0, 0), 2)); return np.clip((A * wA[..., None] + B * wB[..., None]) / (wA + wB)[..., None], 0, 255).astype('u1')
