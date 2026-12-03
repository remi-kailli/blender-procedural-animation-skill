"""sheet.py out.png img... : contact sheet with frame labels"""
import sys, cv2, numpy as np, os
ims = [cv2.imread(p) for p in sys.argv[2:]]
w = 960; ims = [cv2.resize(i, (w, int(i.shape[0] * w / i.shape[1]))) for i in ims]
for i, p in zip(ims, sys.argv[2:]): cv2.putText(i, os.path.basename(p), (10, 30), 0, 0.8, (255, 255, 255), 2)
rows = [np.hstack(ims[k:k + 2]) if k + 1 < len(ims) else np.hstack([ims[k], np.zeros_like(ims[k])]) for k in range(0, len(ims), 2)]
cv2.imwrite(sys.argv[1], np.vstack(rows))
