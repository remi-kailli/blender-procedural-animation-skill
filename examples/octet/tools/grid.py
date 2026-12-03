"""grid.py out.png cols w f1 f2 ... (paths) : labelled grid contact sheet"""
import sys, cv2, numpy as np, os
out, cols, w = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); ps = sys.argv[4:]
ims = []
for p in ps:
    i = cv2.imread(p); i = cv2.resize(i, (w, int(i.shape[0] * w / i.shape[1])))
    cv2.putText(i, os.path.basename(p)[:-4], (6, 22), 0, 0.6, (255, 255, 255), 2); ims.append(i)
while len(ims) % cols: ims.append(np.zeros_like(ims[0]))
cv2.imwrite(out, np.vstack([np.hstack(ims[k:k + cols]) for k in range(0, len(ims), cols)]))
