"""Contact sheet of drawn frames with their shot names.   python3 gpu/sbsheet.py OUT.jpg [id,id..] env FD=folder COLS"""
import sys, os, cv2, numpy as np; sys.path.insert(0, 'gpu'); import sbfilm as F; D = os.environ.get('FD', 'out/sb/f'); c = int(os.environ.get('COLS', 3)); w = int(os.environ.get('WID', 560)); ids = sys.argv[2].split(',') if len(sys.argv) > 2 else None; I = []
for s in F.shots():
    if ids and s['id'] not in ids and s['scene'] not in ids: continue
    import glob
    for p in sorted(glob.glob(f"{D}/{s['id']}-*.jpg")): k = int(p[-8:-4]); a = cv2.resize(cv2.imread(p), (w, w * 9 // 16), interpolation=cv2.INTER_AREA); cv2.putText(a, f"{s['id']} {k}", (8, 20), 0, .55, (0, 0, 0), 4); cv2.putText(a, f"{s['id']} {k}", (8, 20), 0, .55, (255, 255, 255), 1); I.append(a)
I += [I[0] * 0] * (-len(I) % c); cv2.imwrite(sys.argv[1], np.vstack([np.hstack(I[i:i + c]) for i in range(0, len(I), c)]), [1, 86])
